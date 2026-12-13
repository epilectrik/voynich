#!/usr/bin/env python3
"""PHASE_819 arm B (C2022 leg 3): ByT5-small bits per byte on real lines against the same lines word-shuffled
(PRE_REGISTRATION §4, §5).

Library only (no work at import; torch, transformers and the PHASE_691 modules are imported inside functions).
- Scoring: PHASE_691's compute_byt5_bpc (phases/PHASE_691_VOYNICH_CHARLM/scripts/byt5_probe.py, imported unedited):
  the source is a single pad token, the line is the teacher-forced decoder target, and the score is the mean decoder
  cross-entropy over the line's bytes and EOS, in bits. One line per forward pass, as PHASE_691.
- Model: google/byt5-small from the local Hugging Face cache (downloaded anonymously if absent: token=False, telemetry
  off). CUDA if available, else CPU with 4 threads. float32 (PHASE_691 loaded float16 on CUDA).
- G0 uses PHASE_691's own samplers (code_lm_probe.voynich_lines, shuffled_voynich).
"""
import os
import random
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
    [P691 / 'results' / 'predictions' / 'byt5_probe.json']

MODEL = 'google/byt5-small'
DTYPE = 'float32'
MAX_LENGTH = 512
N_B = 300
MINW, MAXW = 5, 30
NBOOT_B = 5000
SEED_B = 819_300
SEED_SANITY = 819_400
G0_N = 50
G0_REF = {'real': 6.96077815118911, 'shuffled': 6.649133480247079}  # PHASE_691 byt5_probe.json (C2022: 6.96, 6.65)
G0_TOL = 0.2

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


def model_commit():
    """Commit hash of the cached google/byt5-small snapshot (refs/main), or None."""
    try:
        from huggingface_hub.constants import HF_HUB_CACHE
        p = Path(HF_HUB_CACHE) / ('models--' + MODEL.replace('/', '--')) / 'refs' / 'main'
        return p.read_text().strip() if p.exists() else None
    except Exception:
        return None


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
        if log and (i + 1) % 100 == 0:
            log(f"    {label} {i + 1}/{len(texts)} ({time.time() - t0:.0f} s)")
    return out, ns, time.time() - t0


def letter_shuffle_text(text, rng):
    """Within-line letter shuffle of a space-separated line (word lengths kept)."""
    words = text.split(' ')
    letters = [c for w in words for c in w]
    rng.shuffle(letters)
    it = iter(letters)
    return ' '.join(''.join(next(it) for _ in w) for w in words)


def eligible(lines):
    return [(i, r) for i, r in enumerate(lines) if r['split'] in ('test', 'val') and MINW <= len(r['words']) <= MAXW]


def sample_lines(lines, n, seed):
    el = eligible(lines)
    rng = random.Random(seed)
    pick = rng.sample(range(len(el)), min(n, len(el)))
    return [{'idx': el[j][0], 'unit': el[j][1]['unit'], 'split': el[j][1]['split'], 'words': list(el[j][1]['words'])}
            for j in pick], len(el)


def add_conditions(sample, seed):
    """within: the line's own words in a uniform random order (PRIMARY; same bytes). across: the pooled words of the
    sample, shuffled and cut to each line's word count (secondary)."""
    rng = random.Random(seed)
    for s in sample:
        w = list(s['words'])
        rng.shuffle(w)
        s['within'] = w
    pool = [w for s in sample for w in s['words']]
    rng.shuffle(pool)
    pos = 0
    for s in sample:
        k = len(s['words'])
        s['across'] = pool[pos:pos + k]
        pos += k
    return sample


def delta_stats(d, rng, nboot=NBOOT_B):
    from scipy.stats import wilcoxon
    d = np.asarray(d, dtype=float)
    draws = rng.integers(0, len(d), size=(nboot, len(d)))
    m = d[draws].mean(axis=1)
    try:
        w = wilcoxon(d)
        wp, ws = float(w.pvalue), float(w.statistic)
    except ValueError:
        wp = ws = None
    return {'mean': float(d.mean()), 'ci': [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))],
            'sd': float(d.std(ddof=1)) if len(d) > 1 else None, 'n': int(len(d)), 'n_pos': int((d > 0).sum()),
            'n_neg': int((d < 0).sum()), 'n_zero': int((d == 0).sum()), 'wilcoxon_p': wp, 'wilcoxon_stat': ws,
            'nboot': nboot}


def run_corpus(model, tok, device, name, lines, n=N_B, seed=SEED_B, log=print):
    sample, n_el = sample_lines(lines, n, name_seed(seed, name))
    add_conditions(sample, name_seed(seed + 1, name))
    texts = {c: [' '.join(s[c]) for s in sample] for c in ('words', 'within', 'across')}
    sc = {}
    secs = 0.0
    for c in ('words', 'within', 'across'):
        b, nb, t = score_texts(model, tok, texts[c], device, log, f'{name} {c}')
        sc[c] = (b, nb)
        secs += t
    real, wit, acr = (np.array(sc[c][0], dtype=float) for c in ('words', 'within', 'across'))
    if sc['words'][1] != sc['within'][1]:
        raise AssertionError('within-line shuffle changed byte counts')
    rng = np.random.default_rng(name_seed(seed + 2, name))
    res = {'corpus': name, 'n_eligible': n_el, 'n': len(sample),
           'within_identical_strings': int(sum(texts['words'][i] == texts['within'][i] for i in range(len(sample)))),
           'bpc_real_mean': float(real.mean()), 'bpc_within_mean': float(wit.mean()), 'bpc_across_mean': float(acr.mean()),
           'bytes_mean': float(np.mean(sc['words'][1])), 'words_mean': float(np.mean([len(s['words']) for s in sample])),
           'delta_within': delta_stats(real - wit, rng), 'delta_across': delta_stats(real - acr, rng),
           'seconds': secs, 'passes': 3 * len(sample),
           'lines': [{'idx': s['idx'], 'unit': s['unit'], 'n_words': len(s['words']), 'n_bytes': sc['words'][1][i],
                      'bpc_real': sc['words'][0][i], 'bpc_within': sc['within'][0][i], 'bpc_across': sc['across'][0][i]}
                     for i, s in enumerate(sample)]}
    dw, da = res['delta_within'], res['delta_across']
    log(f"  {name:<11s} n {res['n']} (of {n_el})  bpc real {res['bpc_real_mean']:.3f} within {res['bpc_within_mean']:.3f} "
        f"across {res['bpc_across_mean']:.3f}  delta(within) {dw['mean']:+.3f} [{dw['ci'][0]:+.3f}, {dw['ci'][1]:+.3f}] "
        f"Wilcoxon p {dw['wilcoxon_p']}  delta(across) {da['mean']:+.3f}  ({secs:.0f} s)")
    return res


def g0(model, tok, device, n=G0_N, transform_seed=None, log=print):
    """Instrument check: PHASE_691's own Voynich comparison with its own samplers. transform_seed (smoke only) letter-
    shuffles every sampled line first, so no real line is scored."""
    from scipy.stats import mannwhitneyu
    _, CP = p691()
    real, shuf = CP.voynich_lines(n), CP.shuffled_voynich(n)
    if transform_seed is not None:
        rng = random.Random(transform_seed)
        real = [letter_shuffle_text(t, rng) for t in real]
        shuf = [letter_shuffle_text(t, rng) for t in shuf]
    br, _, t1 = score_texts(model, tok, real, device)
    bs, _, t2 = score_texts(model, tok, shuf, device)
    br = [x for x in br if x is not None]
    bs = [x for x in bs if x is not None]
    mr, ms = float(np.mean(br)), float(np.mean(bs))
    res = {'n': n, 'real_mean': mr, 'shuffled_mean': ms, 'difference': mr - ms,
           'ref': G0_REF, 'tol': G0_TOL, 'abs_err_real': abs(mr - G0_REF['real']),
           'abs_err_shuffled': abs(ms - G0_REF['shuffled']),
           'passes': bool(abs(mr - G0_REF['real']) <= G0_TOL and abs(ms - G0_REF['shuffled']) <= G0_TOL),
           'same_sign_difference': bool((mr - ms) * (G0_REF['real'] - G0_REF['shuffled']) > 0),
           'mannwhitney_p': float(mannwhitneyu(br, bs, alternative='two-sided').pvalue),
           'real_bytes_mean': float(np.mean([len(t.encode()) for t in real])),
           'shuffled_bytes_mean': float(np.mean([len(t.encode()) for t in shuf])),
           'seconds': t1 + t2, 'passes_count': len(real) + len(shuf), 'smoke_transform': transform_seed is not None}
    log(f"  G0 ({'letter-shuffled sampler lines: smoke' if transform_seed is not None else 'PHASE_691 samplers'}): "
        f"real {mr:.3f} (ref {G0_REF['real']:.2f}), shuffled {ms:.3f} (ref {G0_REF['shuffled']:.2f}), difference "
        f"{mr - ms:+.3f}; within {G0_TOL}: {res['passes']}; MWU p {res['mannwhitney_p']:.4f}; bytes "
        f"{res['real_bytes_mean']:.0f} vs {res['shuffled_bytes_mean']:.0f}")
    return res


def call_b(res, nl_names, voy='VOY-ALL'):
    """PRE_REGISTRATION §4.6 on delta_within."""
    v = res[voy]['delta_within']
    nl = {n: res[n]['delta_within'] for n in nl_names}
    nl_max = max(nl, key=lambda n: nl[n]['mean'])
    holds = v['mean'] > 0 and v['ci'][0] > 0 and all(d['mean'] < 0 and d['ci'][1] < 0 for d in nl.values())
    fails = v['ci'][0] <= 0 or v['mean'] <= nl[nl_max]['mean']
    return {'call': 'HOLDS' if holds else ('FAILS' if fails else 'PARTIAL'),
            'voynich_delta': v['mean'], 'voynich_ci': v['ci'], 'nl_max_delta': nl[nl_max]['mean'],
            'nl_max_corpus': nl_max, 'nl_not_below_zero': sorted(n for n, d in nl.items() if not d['ci'][1] < 0),
            'nl_delta': {n: d['mean'] for n, d in nl.items()}, 'nl_ci': {n: d['ci'] for n, d in nl.items()}}


def sanity_set(seed=SEED_SANITY, n_per=5):
    """Gate B strings (synthetic; no corpus text): repeated-word strings, random a-z-and-space strings (as PHASE_691's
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
    out['order_ok'] = bool(m[0] < m[1] < m[2])
    log(f"  gate B sanity: repeated-word {m[0]:.3f} < random letters {m[1]:.3f} < random printable {m[2]:.3f}: "
        f"{out['order_ok']}")
    return out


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

