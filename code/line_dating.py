# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Step f, part 1. For pairs from step d with sky score >= 1.3: propose line shifts with the
"line ruler" (dated lines of both pieces must interleave), for both left/right orders.
Output: output/line_dating.jsonl
"""
import collections
import json
import pickle
import sys
import time
from multiprocessing import Pool

import numpy as np

from common import THREADS, out
from dating import NM, label
from line_ruler import getrows, marks, shifts

MIN_SKY = 1.3
G = {}


def setup():
    """Load posteriors, sky chunk list and text seam scores (also used by step g)."""
    D = pickle.load(open(out('months.pkl'), 'rb'))
    meta, _ = pickle.load(open(out('sky_match.pkl'), 'rb'))
    ch = collections.defaultdict(list)
    for i, (id_, c, s) in enumerate(meta):
        ch[id_].append((c, s))
    Rr = np.load(out('seams.npy'), mmap_mode='r')
    RA, RB = json.load(open(out('pieces.json')))
    ia = {(a[0], a[1]): i for i, a in reversed(list(enumerate(RA)))}
    ib = {(b[0], b[1]): i for i, b in reversed(list(enumerate(RB)))}
    G.update(D=D, ch=ch, Rr=Rr, ia=ia, ib=ib)


def first(id_, side):
    """Index of the first chunk (month) on a side."""
    ch = G['ch']
    for c, s in ch[id_]:
        if s == side:
            return c
    return ch[id_][0][0]


def txt(x, sx, y, sy, s):
    """Text seam score (step c) of x|y at shift s."""
    i = G['ia'].get((x, sx))
    j = G['ib'].get((y, sy))
    if i is None or j is None or abs(s) > 100:
        return 0.
    v = float(G['Rr'][i, j, s + 100])
    return v if v > -50 else 0.


def months(x, cx, y, cy):
    """Best common month and month offset of the first chunks of two sides."""
    a = G['D'][x]['P'][cx]
    b = G['D'][y]['P'][cy]
    r = []
    for dm in range(-7, 8):
        q = a[max(0, -dm):NM - max(0, dm)] * b[max(0, dm):NM - max(0, -dm)]
        w = {0: 1, 1: .5, -1: .5}.get(dm, .2)
        m = int(q.argmax())
        r.append((float(q.sum()) * w * NM, dm, m + max(0, -dm)))
    r.sort(reverse=True)
    return r[:2]


def evalpair(x, y):
    best = None

    def sides(i):
        return list(dict.fromkeys(r[0] for r in getrows(i)))
    for sx in sides(x):
        for sy in sides(y):
            if sx != sy and 'f' not in (sx, sy):
                continue
            cx, cy = first(x, sx), first(y, sy)
            for w, dm, M in months(x, cx, y, cy):
                if w < 5:
                    continue
                try:
                    LX = marks(x, sx, M)
                    LY = marks(y, sy, min(NM - 1, max(0, M + dm)))
                except ZeroDivisionError:
                    continue
                if not LX or not LY:
                    continue
                LX, LY = LX[0], LY[0]
                for (p, LP, q, LQ, d) in ((x, LX, y, LY, dm), (y, LY, x, LX, -dm)):
                    sp, sq = (sx, sy) if p == x else (sy, sx)
                    CC = sorted([(t - 1.2 * abs(e), s, c, bad, d + e) for e in (0, -1, 1) for t, s, c, bad in shifts(LP, LQ, d + e)[:4]], reverse=True)[:5]
                    for t, s, c, bad, dd_ in CC:
                        if c < 3:
                            continue
                        tx = max(txt(p, sp, q, sq, s), -3)
                        o2 = None
                        # the other side
                        if sp == sq and sp in 'or':
                            z = 'r' if sp == 'o' else 'o'
                            cp, cq = first(p, z), first(q, z)
                            if cp is not None and cq is not None:
                                ww = months(p, cp, q, cq)[0]
                                Mp = ww[2]
                                Mq = max(0, min(NM - 1, ww[2] + ww[1]))
                                r2 = ww[1]
                            if ww[0] > 1:
                                try:
                                    A2 = marks(p, z, Mp)[0]
                                    B2 = marks(q, z, Mq)[0]
                                    p1 = len(LP) - len(LQ) - s
                                    p2 = len(A2) - len(B2) - s
                                    lo, hi = min(p1, p2) - 3, max(p1, p2) + 3
                                    for t2, s2, c2, b2 in [(t2 - 1.2 * abs(e), s2, c2, b2) for e in (0, -1, 1) for t2, s2, c2, b2 in shifts(A2, B2, r2 + e, lo, hi)]:
                                        v = t2 + .5 * max(-3, txt(p, z, q, z, s2))
                                        if o2 is None or v > o2[0]:
                                            o2 = (v, t2, s2, c2, b2, r2)
                                except Exception:
                                    pass
                        tot = t + .5 * tx + (o2[0] if o2 else 0) + min(np.log10(max(w, 1)), 3.6) * .5
                        if best is None or tot > best[0]:
                            best = (tot, p, q, sp + sq, s, round(t, 2), c, int(bad), round(tx, 2), d, o2 and tuple(round(float(u), 2) for u in o2), label(M), round(np.log10(w), 2))
    return best


def work(pair):
    try:
        b = evalpair(*pair)
    except Exception as e:
        b = None
        print('error', pair, repr(e), file=sys.stderr)
    return b and json.dumps(b, default=float)


def main():
    t0 = time.time()
    setup()
    full = pickle.load(open(out('ranking_full.pkl'), 'rb'))
    pairs = sorted({tuple(sorted(z[1:3])) for z in full if z[4] >= MIN_SKY})
    del full
    n = 0
    with Pool(THREADS) as p, open(out('line_dating.jsonl'), 'w') as f:
        for line in p.map(work, pairs, chunksize=4):
            if line:
                f.write(line + '\n')
                n += 1
    print(f'line dating: {len(pairs)} pairs checked, {n} with a shift proposal, {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
