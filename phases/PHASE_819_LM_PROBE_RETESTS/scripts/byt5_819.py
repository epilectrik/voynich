#!/usr/bin/env python3
"""PHASE_819 arm B, v2: does real Voynich word order score worse than its own shuffle under ByT5-small, against plain
NL (positive controls) and enciphered NL (familiarity controls)? (PRE_REGISTRATION §4, §5)

Library only (no work at import; torch, transformers and the PHASE_691 modules are imported inside functions).
- Scoring: PHASE_691's compute_byt5_bpc (byt5_probe.py, imported unedited): a single pad token as the source, the line
  as the teacher-forced decoder target, mean decoder cross-entropy over the line's bytes and EOS, in bits. One line per
  forward pass. Model google/byt5-small from the local cache (downloaded anonymously if absent), float32; CUDA if
  available, else CPU with 4 threads.
- Conditions per line: real; within (3 uniform word permutations of the line, averaged: PRIMARY); rotation (one
  non-identity rotation: edge placement changes, junctions kept; descriptive); across (pooled words cut to the line's
  word count; descriptive, not byte-matched). Enciphered NL: the same lines and permutations under a fixed seeded
  derangement of a-z per corpus (real and within only).
- Intervals: unit (folio or block) bootstrap for the call; line bootstrap and Wilcoxon descriptive.
- G0 (pre-lock, cal819): PHASE_691's own samplers (code_lm_probe.voynich_lines, shuffled_voynich); aggregates only.
"""
import hashlib
import os
import random
import string
import sys
import time
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PHD = HERE.parent
ROOT = PHD.parents[1]
P691 = ROOT / 'phases' / 'PHASE_691_VOYNICH_CHARLM'
P691S = P691 / 'scripts'
P691_INPUTS = [P691S / 'byt5_probe.py', P691S / 'code_lm_probe.py'] + \
    [P691 / 'data' / f'corpus_{s}.jsonl' for s in ('train', 'val', 'test')] + \
    [P691 / 'data' / d / f'corpus_{s}.jsonl' for d in ('lang_latin', 'lang_english') for s in ('train', 'val', 'test')] + \
    [P691 / 'results' / 'predictions' / 'byt5_probe.json']

MODEL = 'google/byt5-small'
DTYPE = 'float32'
MAX_LENGTH = 512
N_B = 300
MINW, MAXW = 5, 30
N_WITHIN = 3
NBOOT_B = 5000
MIN_POS_CONTROLS = 4
SEED_B = 819_300
SEED_SANITY = 819_400
SEED_CIPHER = 819_800
SEED_ENC_SMOKE = 819_850
G0_N = 50
# PHASE_691 byt5_probe.json (C2022: 6.96, 6.65); SDs are numpy's population SD, as byt5_probe.py computes them
G0_REF = {'real_mean': 6.96077815118911, 'shuffled_mean': 6.649133480247079,
          'real_sd': 0.5201458902651995, 'shuffled_sd': 0.33243882642247835}
G0_TOL = 0.05
LETTERS = string.ascii_lowercase

_P691 = None


def p691():
    """PHASE_691's byt5_probe and code_lm_probe, imported unedited (they insert their own folder in sys.path; it is
    removed again after the import)."""
    global _P691
    if _P691 is None:
        sys.path.insert(0, str(P691S))
        try:
            import byt5_probe
            import code_lm_probe
        finally:
            sys.path[:] = [p for p in sys.path if p != str(P691S)]
        _P691 = (byt5_probe, code_lm_probe)
    return _P691


def name_seed(base, name):
    return base + zlib.crc32(name.encode()) % 100_000


def setup_device():
    import torch
    if torch.cuda.is_available():
        return 'cuda'
    torch.set_num_threads(4)
    return 'cpu'


def _snapshot_dir():
    try:
        from huggingface_hub.constants import HF_HUB_CACHE
        base = Path(HF_HUB_CACHE) / ('models--' + MODEL.replace('/', '--'))
        ref = base / 'refs' / 'main'
        if not ref.exists():
            return None, None
        commit = ref.read_text().strip()
        return commit, base / 'snapshots' / commit
    except Exception:
        return None, None


def model_commit():
    return _snapshot_dir()[0]


def model_files_sha256():
    """sha256 of every file in the cached snapshot (weights included; design audit D19)."""
    commit, snap = _snapshot_dir()
    if snap is None or not snap.exists():
        return {}
    out = {}
    for p in sorted(snap.iterdir()):
        h = hashlib.sha256()
        with open(p.resolve(), 'rb') as f:
            for chunk in iter(lambda: f.read(1 << 22), b''):
                h.update(chunk)
        out[p.name] = h.hexdigest()
    return out


def env_fingerprint():
    import numpy
    import scipy
    import torch
    import transformers
    return (f"python {sys.version.split()[0]}; numpy {numpy.__version__}; scipy {scipy.__version__}; "
            f"torch {torch.__version__}; transformers {transformers.__version__}; model {MODEL}@{model_commit()}")


def load_model(device, dtype=DTYPE):
    os.environ.setdefault('HF_HUB_DISABLE_TELEMETRY', '1')
    os.environ.setdefault('HF_HUB_DISABLE_IMPLICIT_TOKEN', '1')
    import torch
    from transformers import AutoTokenizer, T5ForConditionalGeneration
    td = getattr(torch, dtype)
    try:
        tok = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
        model = T5ForConditionalGeneration.from_pretrained(MODEL, torch_dtype=td, local_files_only=True)
        source = 'cache'
    except OSError:
        tok = AutoTokenizer.from_pretrained(MODEL, token=False)
        model = T5ForConditionalGeneration.from_pretrained(MODEL, torch_dtype=td, token=False)
        source = 'download'
    model = model.to(device)
    model.eval()
    info = {'model': MODEL, 'commit': model_commit(), 'dtype': dtype, 'device': device, 'source': source,
            'n_params': int(sum(p.numel() for p in model.parameters()))}
    return model, tok, info


def score_texts(model, tok, texts, device, log=None, label=''):
    """compute_byt5_bpc per text (PHASE_691's function); returns (bpc list, byte counts, seconds)."""
    BP, _ = p691()
    t0 = time.time()
    out, ns = [], []
    for i, t in enumerate(texts):
        bpc, n = BP.compute_byt5_bpc(model, tok, t, device, MAX_LENGTH)
        out.append(bpc)
        ns.append(n)
        if log and (i + 1) % 300 == 0:
            log(f"    {label} {i + 1}/{len(texts)} ({time.time() - t0:.0f} s)")
    return out, ns, time.time() - t0


def letter_shuffle_text(text, rng):
    """Within-line letter shuffle of a space-separated line (word lengths kept): smoke data."""
    words = text.split(' ')
    letters = [c for w in words for c in w]
    rng.shuffle(letters)
    it = iter(letters)
    return ' '.join(''.join(next(it) for _ in w) for w in words)


def cipher_for(name, seed=SEED_CIPHER):
    """A fixed seeded derangement of a-z (no letter maps to itself) for one corpus."""
    rng = random.Random(name_seed(seed, name))
    while True:
        p = list(LETTERS)
        rng.shuffle(p)
        if all(a != b for a, b in zip(LETTERS, p)):
            return dict(zip(LETTERS, p))


def encipher(text, key):
    return ''.join(key.get(c, c) for c in text)


def decipher(text, key):
    inv = {v: k for k, v in key.items()}
    return ''.join(inv.get(c, c) for c in text)


def eligible(lines):
    return [(i, r) for i, r in enumerate(lines) if r['split'] in ('test', 'val') and MINW <= len(r['words']) <= MAXW]


def sample_lines(lines, n, seed):
    el = eligible(lines)
    rng = random.Random(seed)
    pick = rng.sample(range(len(el)), min(n, len(el)))
    return [{'idx': el[j][0], 'unit': el[j][1]['unit'], 'split': el[j][1]['split'], 'words': list(el[j][1]['words'])}
            for j in pick], len(el)


def add_conditions(sample, seed):
    """within: N_WITHIN uniform permutations of the line's words (identity not re-drawn). rot: one rotation by
    k ~ U{1..n-1}. across: the pooled words, shuffled and cut to each line's word count."""
    rng = random.Random(seed)
    for s in sample:
        ws = []
        for _ in range(N_WITHIN):
            w = list(s['words'])
            rng.shuffle(w)
            ws.append(w)
        s['within'] = ws
        k = rng.randint(1, len(s['words']) - 1)
        s['rot'] = s['words'][k:] + s['words'][:k]
    pool = [w for s in sample for w in s['words']]
    rng.shuffle(pool)
    pos = 0
    for s in sample:
        k = len(s['words'])
        s['across'] = pool[pos:pos + k]
        pos += k
    return sample


def boot_stats(d, units, rng, nboot=NBOOT_B):
    """Mean of d with a unit bootstrap (the call's interval: line-weighted mean of resampled units), a line bootstrap
    and a Wilcoxon signed-rank test (descriptive). Returns (stats, unit-bootstrap draws)."""
    from scipy.stats import wilcoxon
    d = np.asarray(d, dtype=float)
    uu = sorted(set(units))
    ix = {u: i for i, u in enumerate(uu)}
    S = np.zeros((len(uu), 2))
    for u, x in zip(units, d):
        S[ix[u]] += (x, 1.0)
    du = rng.integers(0, len(uu), size=(nboot, len(uu)))
    D = S[du].sum(axis=1)
    mu = D[:, 0] / D[:, 1]
    dl = rng.integers(0, len(d), size=(nboot, len(d)))
    ml = d[dl].mean(axis=1)
    try:
        w = wilcoxon(d)
        wp = float(w.pvalue)
    except ValueError:
        wp = None
    return ({'mean': float(d.mean()), 'ci_unit': [float(np.percentile(mu, 2.5)), float(np.percentile(mu, 97.5))],
             'ci_line': [float(np.percentile(ml, 2.5)), float(np.percentile(ml, 97.5))], 'units': len(uu),
             'n': int(len(d)), 'n_pos': int((d > 0).sum()), 'n_neg': int((d < 0).sum()), 'n_zero': int((d == 0).sum()),
             'wilcoxon_p': wp, 'nboot': nboot}, mu)


def run_corpus(model, tok, device, name, lines, n=N_B, seed=SEED_B, enciphered=False, log=print):
    """Score one corpus (and, for NL, its enciphered form on the same lines and permutations)."""
    sample, n_el = sample_lines(lines, n, name_seed(seed, name))
    add_conditions(sample, name_seed(seed + 1, name))
    units = [s['unit'] for s in sample]
    texts = {'real': [' '.join(s['words']) for s in sample], 'rot': [' '.join(s['rot']) for s in sample],
             'across': [' '.join(s['across']) for s in sample]}
    for j in range(N_WITHIN):
        texts[f'within{j}'] = [' '.join(s['within'][j]) for s in sample]
    key = cipher_for(name) if enciphered else None
    if enciphered:
        for c in ['real'] + [f'within{j}' for j in range(N_WITHIN)]:
            texts['enc_' + c] = [encipher(t, key) for t in texts[c]]
    sc, secs = {}, 0.0
    for c, tx in texts.items():
        b, nb, t = score_texts(model, tok, tx, device, log, f'{name} {c}')
        sc[c] = (np.array(b, dtype=float), nb)
        secs += t
    for c in [f'within{j}' for j in range(N_WITHIN)] + ['rot']:
        if sc[c][1] != sc['real'][1]:
            raise AssertionError(f'{c} changed byte counts')
    real = sc['real'][0]
    within = np.mean([sc[f'within{j}'][0] for j in range(N_WITHIN)], axis=0)
    rng = np.random.default_rng(name_seed(seed + 2, name))
    res = {'corpus': name, 'n_eligible': n_el, 'n': len(sample), 'units': len(set(units)),
           'within_identical_strings': int(sum(texts['real'][i] == texts[f'within{j}'][i]
                                               for i in range(len(sample)) for j in range(N_WITHIN))),
           'bpc_real_mean': float(real.mean()), 'bpc_within_mean': float(within.mean()),
           'bpc_rot_mean': float(sc['rot'][0].mean()), 'bpc_across_mean': float(sc['across'][0].mean()),
           'bytes_mean': float(np.mean(sc['real'][1])), 'words_mean': float(np.mean([len(s['words']) for s in sample])),
           'seconds': secs, 'passes': sum(len(v) for v in texts.values())}
    boots = {}
    res['delta_within'], boots['within'] = boot_stats(real - within, units, rng)
    res['delta_rot'], boots['rot'] = boot_stats(real - sc['rot'][0], units, rng)
    res['delta_across'], boots['across'] = boot_stats(real - sc['across'][0], units, rng)
    if enciphered:
        er = sc['enc_real'][0]
        ew = np.mean([sc[f'enc_within{j}'][0] for j in range(N_WITHIN)], axis=0)
        res['enc_bpc_real_mean'] = float(er.mean())
        res['enc_bpc_within_mean'] = float(ew.mean())
        res['enc_delta_within'], boots['enc_within'] = boot_stats(er - ew, units, rng)
        res['cipher'] = ''.join(key[c] for c in LETTERS)
    res['lines'] = [{'idx': s['idx'], 'unit': s['unit'], 'n_words': len(s['words']), 'n_bytes': sc['real'][1][i],
                     'bpc_real': float(real[i]), 'bpc_within': [float(sc[f'within{j}'][0][i]) for j in range(N_WITHIN)],
                     'bpc_rot': float(sc['rot'][0][i]), 'bpc_across': float(sc['across'][0][i]),
                     **({'enc_bpc_real': float(sc['enc_real'][0][i]),
                         'enc_bpc_within': [float(sc[f'enc_within{j}'][0][i]) for j in range(N_WITHIN)]}
                        if enciphered else {})}
                    for i, s in enumerate(sample)]
    dw = res['delta_within']
    log(f"  {name:<11s} n {res['n']} ({res['units']} units)  delta(within) {dw['mean']:+.3f} "
        f"[{dw['ci_unit'][0]:+.3f}, {dw['ci_unit'][1]:+.3f}]  delta(rot) {res['delta_rot']['mean']:+.3f}  "
        f"delta(across) {res['delta_across']['mean']:+.3f}"
        + (f"  enciphered delta(within) {res['enc_delta_within']['mean']:+.3f} "
           f"[{res['enc_delta_within']['ci_unit'][0]:+.3f}, {res['enc_delta_within']['ci_unit'][1]:+.3f}]"
           if enciphered else '') + f"  ({secs:.0f} s)")
    return res, boots


def _pair(a, b, ab, bb):
    d = np.asarray(ab) - np.asarray(bb)
    return {'diff': float(a - b), 'ci': [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]}


def call_b(res, boots, nl_names, voy='VOY-ALL'):
    """PRE_REGISTRATION §4.6. res/boots: corpus -> run_corpus outputs (NL corpora scored with enciphered=True)."""
    v = res[voy]['delta_within']
    pos = {n: bool(res[n]['delta_within']['ci_unit'][1] < 0) for n in nl_names}
    n_pos = sum(pos.values())
    enc = {n: res[n]['enc_delta_within'] for n in nl_names}
    enc_max = max(nl_names, key=lambda n: enc[n]['mean'])
    pairs_enc = {n: _pair(v['mean'], enc[n]['mean'], boots[voy]['within'], boots[n]['enc_within']) for n in nl_names}
    pairs_nl = {n: _pair(v['mean'], res[n]['delta_within']['mean'], boots[voy]['within'], boots[n]['within'])
                for n in nl_names}
    if n_pos < MIN_POS_CONTROLS:
        call = 'DESCRIPTIVE (positive controls)'
    elif v['ci_unit'][0] <= 0 or v['mean'] <= enc[enc_max]['mean']:
        call = 'FAILS'
    elif all(p['ci'][0] > 0 for p in pairs_enc.values()):
        call = 'HOLDS'
    else:
        call = 'PARTIAL'
    dr = res[voy]['delta_rot']['mean']
    return {'call': call, 'positive_controls': pos, 'n_positive_controls': n_pos, 'min_positive_controls':
            MIN_POS_CONTROLS, 'voynich_delta': v['mean'], 'voynich_ci_unit': v['ci_unit'],
            'voynich_below_zero': bool(v['ci_unit'][1] < 0), 'enc_max_delta': enc[enc_max]['mean'],
            'enc_max_corpus': enc_max, 'pairs_vs_enciphered': pairs_enc,
            'pairs_not_separated': sorted(n for n, p in pairs_enc.items() if p['ci'][0] <= 0),
            'pairs_vs_plain_nl': pairs_nl, 'voynich_delta_rot': dr,
            'edge_placement_route_named': bool(not abs(dr) < 0.5 * v['mean']) if v['mean'] > 0 else None}


def g0(model, tok, device, n=G0_N, transform_seed=None, log=print):
    """Gate B2: PHASE_691's comparison with its own samplers; aggregates only (means, SDs, n; no line values).
    transform_seed (smoke only) letter-shuffles every sampled line first, so no real line is scored."""
    _, CP = p691()
    real, shuf = CP.voynich_lines(n), CP.shuffled_voynich(n)
    if transform_seed is not None:
        rng = random.Random(transform_seed)
        real = [letter_shuffle_text(t, rng) for t in real]
        shuf = [letter_shuffle_text(t, rng) for t in shuf]
    br, _, t1 = score_texts(model, tok, real, device)
    bs, _, t2 = score_texts(model, tok, shuf, device)
    br = np.array([x for x in br if x is not None])
    bs = np.array([x for x in bs if x is not None])
    agg = {'real_mean': float(br.mean()), 'shuffled_mean': float(bs.mean()), 'real_sd': float(np.std(br)),
           'shuffled_sd': float(np.std(bs))}
    err = {k: abs(agg[k] - G0_REF[k]) for k in agg}
    res = {'n_real': int(len(br)), 'n_shuffled': int(len(bs)), **agg, 'ref': G0_REF, 'tol': G0_TOL, 'abs_err': err,
           'passes': bool(all(e <= G0_TOL for e in err.values())), 'seconds': t1 + t2,
           'smoke_transform': transform_seed is not None}
    log(f"  G0 ({'letter-shuffled sampler lines: smoke' if transform_seed is not None else 'PHASE_691 samplers'}): "
        f"means {agg['real_mean']:.3f} / {agg['shuffled_mean']:.3f} (ref 6.961 / 6.649), SDs {agg['real_sd']:.3f} / "
        f"{agg['shuffled_sd']:.3f} (ref 0.520 / 0.332); all within {G0_TOL}: {res['passes']}")
    return res


def sanity_set(seed=SEED_SANITY, n_per=5):
    """Gate B1 strings (synthetic; no corpus text): repeated-word strings, random a-z-and-space strings (as PHASE_691's
    random_chars), random printable-ASCII strings. Expected order of mean bpc: repeated < letters < printable."""
    rng = random.Random(seed)
    words = ['water', 'stone', 'herba', 'ignis', 'salt', 'oleum', 'fire', 'aqua']
    rep = [' '.join([rng.choice(words)] * rng.randint(8, 15)) for _ in range(n_per)]
    let = [''.join(rng.choice('abcdefghijklmnopqrstuvwxyz ') for _ in range(rng.randint(60, 150))) for _ in range(n_per)]
    prn = [''.join(chr(rng.randint(32, 126)) for _ in range(rng.randint(60, 150))) for _ in range(n_per)]
    return {'repeated_word': rep, 'random_letters': let, 'random_printable': prn}


def gate_sanity(model, tok, device, n_per=5, log=print):
    groups = sanity_set(n_per=n_per)
    out = {}
    for g, texts in groups.items():
        b, nb, t = score_texts(model, tok, texts, device)
        out[g] = {'mean': float(np.mean(b)), 'values': b, 'bytes': nb, 'seconds': t}
    m = [out[g]['mean'] for g in ('repeated_word', 'random_letters', 'random_printable')]
    out['passes'] = bool(m[0] < m[1] < m[2])
    log(f"  gate B1 sanity: repeated-word {m[0]:.3f} < random letters {m[1]:.3f} < random printable {m[2]:.3f}: "
        f"{out['passes']}")
    return out


def gate_enciphered_smoke(model, tok, device, corpora, n=10, log=print):
    """Gate B3: the enciphered-control pipeline on letter-shuffled lines of each NL corpus (corpora: name -> lines).
    Passes iff, for every corpus, the key is a derangement of a-z, deciphering restores every string, enciphered
    strings keep the plain byte counts in every condition, and every bpc is finite."""
    out = {}
    for name, lines in corpora.items():
        rng = random.Random(name_seed(SEED_ENC_SMOKE, name))
        sample, _ = sample_lines(lines, n, name_seed(SEED_ENC_SMOKE + 1, name))
        for s in sample:
            s['words'] = letter_shuffle_text(' '.join(s['words']), rng).split(' ')
        add_conditions(sample, name_seed(SEED_ENC_SMOKE + 2, name))
        key = cipher_for(name)
        plain = [' '.join(s['words']) for s in sample] + [' '.join(w) for s in sample for w in s['within']]
        enc = [encipher(t, key) for t in plain]
        b, nb, t = score_texts(model, tok, enc, device)
        checks = {'derangement': bool(sorted(key) == list(LETTERS) and sorted(key.values()) == list(LETTERS)
                                      and all(k != v for k, v in key.items())),
                  'round_trip': bool(all(decipher(e, key) == p for e, p in zip(enc, plain))),
                  'bytes_kept': bool(nb == [len(p.encode()) for p in plain]),
                  'finite': bool(all(x is not None and np.isfinite(x) for x in b))}
        out[name] = {**checks, 'passes': bool(all(checks.values())), 'strings': len(enc), 'seconds': t}
    out_all = bool(all(v['passes'] for v in out.values()))
    log(f"  gate B3 enciphered-control smoke (letter-shuffled lines, {n} per corpus): "
        + ', '.join(f"{k} {'ok' if v['passes'] else 'FAIL'}" for k, v in out.items()) + f" -> {out_all}")
    return {'corpora': out, 'passes': out_all}


def mem_snapshot():
    import psutil
    mi = psutil.Process().memory_info()
    d = {'rss_mb': mi.rss / 2 ** 20}
    if getattr(mi, 'peak_wset', None):
        d['peak_rss_mb'] = mi.peak_wset / 2 ** 20
    if 'torch' in sys.modules:
        import torch
        if torch.cuda.is_available():
            d['cuda_peak_alloc_mb'] = torch.cuda.max_memory_allocated() / 2 ** 20
            d['cuda_peak_reserved_mb'] = torch.cuda.max_memory_reserved() / 2 ** 20
    return {k: round(v, 1) for k, v in d.items()}


def release_memory():
    """Call after the caller has dropped its model references."""
    import gc
    gc.collect()
    if 'torch' in sys.modules:
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
