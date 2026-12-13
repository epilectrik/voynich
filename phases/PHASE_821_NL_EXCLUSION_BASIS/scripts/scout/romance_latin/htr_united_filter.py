"""List HTR-United catalogue entries in Romance languages / Latin, medieval-early modern, manuscript.

Usage: python -I htr_united_filter.py <htr-united.yml>
Scouting only (PHASE_821); reads untrusted YAML with safe_load.
"""
import sys
import yaml

ROMANCE_LAT = {'lat', 'fro', 'frm', 'fra', 'fre', 'spa', 'osp', 'cat', 'ita', 'oci', 'pro', 'por', 'glg',
               'ron', 'xno', 'roa', 'arg', 'lad', 'frc', 'ast', 'nap', 'vec', 'scn'}


def main(path):
    with open(path, encoding='utf-8') as fh:
        data = yaml.safe_load(fh)
    rows = []
    for e in data:
        langs = set(e.get('language') or [])
        if not langs & ROMANCE_LAT:
            continue
        t = e.get('time') or {}
        try:
            na = int(str(t.get('notAfter', '9999'))[:4])
            nb = int(str(t.get('notBefore', '0'))[:4])
        except ValueError:
            na, nb = 9999, 0
        if nb > 1650:
            continue
        vol = '; '.join(f"{v.get('count')} {v.get('metric')}" for v in (e.get('volume') or []))
        lic = (e.get('license') or {}).get('name') if isinstance(e.get('license'), dict) else e.get('license')
        if isinstance(e.get('license'), list):
            lic = ', '.join(str(x.get('name')) for x in e['license'])
        rows.append((nb, na, e.get('title'), sorted(langs), e.get('script-type'), e.get('format'), vol, lic,
                     e.get('url'), str(e.get('transcription-guidelines', ''))[:120],
                     (e.get('hands') or {}).get('count')))
    rows.sort(key=lambda r: (r[0], r[1]))
    for r in rows:
        print(f"{r[0]}-{r[1]} | {r[2]} | {','.join(r[3])} | {r[4]} | {r[5]} | {r[6]} | {r[7]} | hands={r[10]} | {r[8]} | guide={r[9]}")
    print(len(rows), 'entries')


if __name__ == '__main__':
    main(sys.argv[1])
