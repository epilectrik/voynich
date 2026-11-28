"""Structure-only check of the PHASE_783 loci: number, mark, kind, word count, unreadable count, clock/comment tags.
Prints NO word forms. Comments are printed only if they look like clock positions or contain no EVA-like token."""
import re, sys
sys.path.insert(0, r'C:\git\epilectrik\voynich\phases\PHASE_783_DIAGRAM_SET_ALIGNMENT\scripts')
import dia783 as d

CLOCK = re.compile(r'^\d{1,2}:\d{2}$')
for fam, (K, specs) in d.FAMILIES.items():
    for name, folio, lo, hi, mode in specs:
        print(f'== {name} {folio} {lo}-{hi} {mode}')
        rows = []
        for num, mark, kind, body in d._loci(folio):
            if not lo - 2 <= num <= hi + 2:
                continue
            comments = re.findall(r'<!([^>]*)>', body)
            tags = []
            for c in comments:
                tags.append(c if CLOCK.match(c.strip()) else f'<comment len={len(c)} alpha_words={len(re.findall(r"[A-Za-z]+", c))}>')
            ws = d.split_words(body)
            nq = sum(('?' in w) for w in ws)
            inr = 'IN ' if lo <= num <= hi else 'out'
            rows.append((inr, num, mark + kind, len(ws), nq, ' '.join(tags)))
        for r in rows:
            print('  %s %3d %-5s words=%d unread=%d %s' % r)
