# Control-only check: where does P_hat fall in the certification NEG/CROSS runs? (no B, no F)
import json, sys, collections
rows = json.load(open(sys.argv[1], encoding='utf-8'))
for arm, (lo, hi) in (('UP', (5, 40)), ('UF', (5, 120))):
    ph = [r['res'][arm]['P_hat'] for r in rows.values() if r['kind'] in ('NEG', 'CROSS')]
    n = len(ph)
    top = sum(p == hi for p in ph); top_dec = sum(p > hi - (hi - lo + 1) / 10 for p in ph)
    T = sorted(r['res'][arm]['T'] for r in rows.values() if r['kind'] in ('NEG', 'CROSS'))
    print(arm, 'n', n, 'P_hat==max', top, 'P_hat in top 10% of range', top_dec, 'expected uniform top10%', round(n/10, 1))
    print(arm, 'T quantiles (min, median, 95%, max):', round(T[0], 2), round(T[n//2], 2), round(T[int(0.95*n)], 2), round(T[-1], 2))
    # parity reference recompute
    def pc(z):
        Ps = range(lo, lo + len(z)); o = [v for P, v in zip(Ps, z) if P % 2]; e = [v for P, v in zip(Ps, z) if not P % 2]
        return sum(o)/len(o) - sum(e)/len(e)
    c = [pc(r['res'][arm]['z']) for r in rows.values() if r['kind'] in ('NEG', 'CROSS')]
    import statistics as st
    print(arm, 'parity mean sd min max', round(st.mean(c), 3), round(st.stdev(c), 3), round(min(c), 2), round(max(c), 2))
