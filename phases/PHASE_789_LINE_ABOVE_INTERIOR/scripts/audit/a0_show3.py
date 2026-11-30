import json
from pathlib import Path
r = json.load(open(Path(__file__).resolve().parent / 'a3_controls_out.json'))
for name, o in r.items():
    print('==', name, 'paras', o['paragraphs'], 'lines', o['lines'], 'words/line %.1f' % o['mean_words_per_line'])
    for s, q in o['v_test'].items():
        print('  V', s, 'z %+.2f p %.4f over/shuf %.3f else/shuf %.3f count %d vs %.1f' % (q['z'], q['p'], q['overhead_vs_shuffle'], q['elsewhere_vs_shuffle'], q['overhead_count'], q['overhead_null_count']))
    for k, (z, p) in o['guards_z_p_GWU'].items():
        print('  guard', k, 'z', ['%+.2f' % x for x in z], 'p', ['%.4f' % x for x in p])
    for d, q in o['profile_obs_over_null'].items():
        print('  d %2s pairs %6d  G %.3f W %.3f U %s  W obs/null %s' % (d, q['pairs'], q['G'] or 0, q['W'] or 0, ('%.3f' % q['U']) if q['U'] else None, q['W_obs_null']))
