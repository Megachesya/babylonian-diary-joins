# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Step d. Combined ranking of all ordered (left, right) pairs: text score of the best shift,
plus the text score of the other side at a shift consistent with a rigid object, plus 1.5 x sky score.
A second run with the sky shuffled between the right-hand records gives the background.
Outputs: output/ranking.csv (total >= CUTOFF), output/ranking_full.pkl, output/shuffled_totals.npy
"""
import collections
import csv
import json
import pickle
import time

import numpy as np

from common import out

CUTOFF = 5.0
SKY_WEIGHT, SKY_CAP = 1.5, 3.6
OP = {'o': 'r', 'r': 'o'}


def main():
    t0 = time.time()
    np.seterr(all='ignore')
    meta, SKY = pickle.load(open(out('sky_match.pkl'), 'rb'))
    R = np.load(out('seams.npy'))
    A, B = json.load(open(out('pieces.json')))
    ch = collections.defaultdict(lambda: collections.defaultdict(list))
    for i, (id_, c, s) in enumerate(meta):
        ch[id_][s].append(i)
    la = collections.defaultdict(list)
    rb = collections.defaultdict(list)
    for i, a in enumerate(A):
        la[a[0]].append((i, a[1], a[3]))
    for j, b in enumerate(B):
        rb[b[0]].append((j, b[1], b[3]))

    def sky(x, sx, y, sy):
        a = ch[x].get(sx) or ch[x].get('f') if sx != 'f' else ch[x].get('f') or sum(ch[x].values(), [])
        b = ch[y].get(sy) or ch[y].get('f') if sy != 'f' else ch[y].get('f') or sum(ch[y].values(), [])
        if not a:
            a = sum(ch[x].values(), [])
        if not b:
            b = sum(ch[y].values(), [])
        if not a or not b:
            return 0.
        return float(SKY[np.ix_(a, b)].max())
    best1 = R.max(2)
    arg1 = R.argmax(2) - 100

    def run(shuffle=None):
        res = []
        for x in list(la):
            for y in rb:
                if x == y:
                    continue
                yy = y if shuffle is None else shuffle[y]
                bst = None
                for i, sx, nx in la[x]:
                    for j, sy, ny in rb[y]:
                        v = best1[i, j]
                        if v < -50:
                            continue
                        sh = int(arg1[i, j])
                        tot = v
                        o2 = None
                        if sx in 'or' and sy in 'or':
                            # the other side must agree on the shift (rigid object);
                            # obverse and reverse may be swapped by the editor only together
                            for i2, sx2, nx2 in la[x]:
                                if sx2 != OP[sx]:
                                    continue
                                for j2, sy2, ny2 in rb[y]:
                                    if sy2 != OP[sy]:
                                        continue
                                    p1 = nx - ny - sh
                                    p2 = nx2 - ny2 - sh
                                    lo, hi = min(p1, p2) - 3, max(p1, p2) + 3
                                    seg = R[i2, j2, max(0, lo + 100):max(0, hi + 101)]
                                    if len(seg) and seg.max() > -50:
                                        q = float(seg.max()) - np.log10(max(1, hi - lo + 1)) * .5
                                        if o2 is None or q > o2[0]:
                                            o2 = (q, sx2 + sy2, int(seg.argmax()) + lo)
                            if o2:
                                tot = v + o2[0]
                        if sx + sy in ('or', 'ro'):
                            tot -= 1.
                        k = sky(x, sx, yy, sy)
                        t = tot + SKY_WEIGHT * min(k, SKY_CAP)
                        if bst is None or t > bst[0]:
                            bst = (t, x, y, float(v), k, sx + sy, sh, o2)
                if bst:
                    res.append(bst)
        return res
    o = run()
    o.sort(key=lambda z: -z[0])
    pickle.dump(o, open(out('ranking_full.pkl'), 'wb'))
    with open(out('ranking.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rank', 'left', 'right', 'side', 'shift', 'text_score', 'sky_score', 'total', 'main_side_text', 'other_side', 'other_side_shift', 'other_side_text'])
        for k, z in enumerate(o):
            t, x, y, v, sk, side, sh, o2 = z
            if t < CUTOFF:
                break
            w.writerow([k + 1, x, y, side, sh, round(float(t) - SKY_WEIGHT * min(sk, SKY_CAP), 2), round(sk, 2), round(float(t), 2), round(v, 2),
                        o2[1] if o2 else '', o2[2] if o2 else '', round(float(o2[0]), 2) if o2 else ''])
    n_csv = sum(z[0] >= CUTOFF for z in o)
    ids = sorted(rb)
    rng = np.random.default_rng(5)
    p = rng.permutation(len(ids))
    sf = {a: ids[k] for a, k in zip(ids, p)}
    nv = np.sort([z[0] for z in run(sf)])[::-1]
    np.save(out('shuffled_totals.npy'), np.asarray(nv, dtype=np.float32))
    print(f'ranking: {len(o)} ordered pairs, {n_csv} with total >= {CUTOFF} written to ranking.csv, {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
