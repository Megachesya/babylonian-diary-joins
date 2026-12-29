# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Written distances against the computed sky for the proposed joins.

Reads code/sky_checks_input.csv and output/sky.npz (step a), prints a table and writes
output/sky_checks.csv. One cubit = 2.2 degrees. x: along the ecliptic, + = behind (east of) the
reference, - = in front of it; y: ecliptic latitude, + = above (north of) it. Evening = 1.2 hours
after sunset, morning = 1.2 hours before sunrise at Babylon; the Moon moves about 2.5 cubits in
12 hours, so differences of up to about one cubit are normal. 'axis' says which of the two
components the tablet gives. Months begin with the computed first visibility of the crescent;
the real month may have begun a day earlier or later. 'day_shift' = -1 for month VIII of join 1: the
program's crescent criterion gives the evening of 2 November 374 BC (a borderline case); the written
nights fit a beginning on 1 November, and the parallel tablet BM 34792 (obv. 11') says that month VIII
began on the 30th day of the month before. 'counted' = no: alternative readings, left out of the
summary. The entries are a selection made by us (preserved distances near the break), not a random
sample.
Run after step a:  python code/check_sky.py
"""
import csv
import os

from common import CODE, out
from dating import A, CUB, ang, label, ms, NM, star

BODY = {'Moon': 1, 'Mercury': 2, 'Venus': 3, 'Mars': 4, 'Jupiter': 5, 'Saturn': 6}
LAB = [label(m) for m in range(NM)]


def daynum(s):
    y, m, d = s.rsplit('-', 2)
    return int(y) * 365.25 + int(m) * 30.44 + int(d)


NUM = [daynum(s) for s in LAB]
rows = list(csv.DictReader(open(os.path.join(CODE, 'sky_checks_input.csv'), encoding='utf-8')))
res = []
for r in rows:
    want = daynum(r['month_begins_near'])
    m = min(range(NM), key=lambda k: abs(NUM[k] - want))
    i = ms[m] + int(r['night']) - 1 + int(r['day_shift'])
    t = 1 if r['part'] == 'morning' else 0
    lon, lat = A[i, t, BODY[r['body']], :2]
    if r['reference'] in BODY:
        rl, rb = A[i, t, BODY[r['reference']], :2]
    else:
        g, c = r['reference'].split()
        s = star(g, c)
        rl, rb = s[0][i], s[1][i]
    x, y = float(ang(lon - rl)) / CUB, float(lat - rb) / CUB
    w = float(r['written_cubits']) if r['written_cubits'] else None
    val = x if r['axis'] == 'x' else y
    res.append({**r, 'month_begins_computed': LAB[m], 'computed_x_cubits': round(x, 2), 'computed_y_cubits': round(y, 2),
                'difference_cubits': '' if w is None else round(val - w, 2)})
with open(out('sky_checks.csv'), 'w', encoding='utf-8', newline='') as f:
    q = csv.DictWriter(f, list(res[0]))
    q.writeheader()
    q.writerows(res)
for r in res:
    print(f"{r['join_no']:>2} {r['month_begins_computed']:>11} night {r['night']:>2} {r['part']:<7} {r['body']:<6} - {r['reference']:<8}"
          f" x {r['computed_x_cubits']:+6.2f}  y {r['computed_y_cubits']:+6.2f}  difference {str(r['difference_cubits']):>5} | {r['written']}")
d = [abs(r['difference_cubits']) for r in res if r['difference_cubits'] != '' and r['counted'] == 'yes']
print(f"{len(d)} written distances; median difference {sorted(d)[len(d) // 2]:.2f} cubits; above 1.5 cubits: {sum(v > 1.5 for v in d)}")
