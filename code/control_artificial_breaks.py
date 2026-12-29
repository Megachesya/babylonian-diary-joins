# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Step h. Controls.
Positive: well preserved passages are cut by the program (wandering fracture, 0-3 signs lost,
9 common lines); the sign model is retrained without the source tablets (4 folds). How often is
the true shift recovered, and where does the true partner rank? (text score only)
Negative: distribution of the same total score when the sky is shuffled between records, and
for pairs of dated diaries from different years.
Output: output/control.csv
"""
import csv
import pickle
import time

import numpy as np

import seam_model as sm
from common import out, publication_year, records

REPS, COMMON_LINES, MIN_SIGNS = 3, 9, 16


def is_left(L):
    return len(L) >= 6 and np.mean([l['eb'] for l in L]) >= .6


def is_right(L):
    return len(L) >= 6 and np.mean([l['sb'] for l in L]) >= .6


def runs(f, thr):
    """Stretches of at least COMMON_LINES well preserved lines."""
    r = []
    cur = []
    for l in f['L']:
        n = sum(v for _, v in l['S'])
        if n >= thr and sum(1 for t, v in l['S'] if not v) <= .25 * len(l['S']):
            cur.append(l)
        else:
            if len(cur) >= COMMON_LINES:
                r.append(cur)
            cur = []
    if len(cur) >= COMMON_LINES:
        r.append(cur)
    return r


def positive():
    Lb = [f for f in sm.F if is_left(f['L'])]
    Rb = [f for f in sm.F if is_right(f['L'])]
    AO, AA = sm.cat([sm.pack(sm.piece(f['L'])) for f in Lb])
    BO, BB = sm.cat([sm.pack(sm.piece(f['L'])) for f in Rb])
    src = [(f, r) for f in sm.F if f['k'] not in sm.OUT_OF_TRAINING for r in runs(f, MIN_SIGNS)]
    ks = sorted({f['k'] for f, _ in src})
    fold = {k: i % 4 for i, k in enumerate(ks)}
    res = []
    args = (sm.nV, sm.T)
    w = (sm.wi, sm.ww, sm.wb)
    for q in range(4):
        m = sm.packLM(sm.LM({k for k in ks if fold[k] == q}))
        for f, r in src:
            if fold[f['k']] != q:
                continue
            for rep in range(REPS):
                i0 = int(sm.rng.integers(0, len(r) - COMMON_LINES + 1))
                A, B = sm.brk(r[i0:i0 + COMMON_LINES])
                # extra lines above the left piece and below the right piece, if the block has them
                up = sm.brk(r[max(0, i0 - 8):i0])[0] if i0 > 0 else []
                dn = sm.brk(r[i0 + 9:i0 + 14])[1] if len(r) > i0 + 9 else []
                a = sm.pack(sm.piece(up + A))
                b = sm.pack(sm.piece(B + dn))
                t = sm.best(a, b, *m, *args, 6, *w)
                ro = sm.matrix(np.array([0, len(a)]), a, BO, BB, *m, *args, *w)[0, :, 0]
                rr = sm.matrix(AO, AA, np.array([0, len(b)]), b, *m, *args, *w)[:, 0, 0]
                mk = np.array([g['k'] != f['k'] for g in Rb])
                ml = np.array([g['k'] != f['k'] for g in Lb])
                res.append((f['k'], float(t[0]), t[1] == len(up), int((ro[mk] >= t[0]).sum()) + 1, int((rr[ml] >= t[0]).sum()) + 1))
    return res, len(ks), len(Rb), len(Lb)


def quantiles(rows, name, v):
    v = np.asarray(v, dtype=float)
    rows.append((name, 'pairs', len(v)))
    for tag, q in (('median', 50), ('q99', 99), ('q99.9', 99.9), ('max', 100)):
        rows.append((name, tag, round(float(np.percentile(v, q)), 2)))
    for thr in (8, 10, 15):
        rows.append((name, f'share with total >= {thr}', f'{(v >= thr).mean():.6f}'))


def main():
    t0 = time.time()
    res, n_tab, n_r, n_l = positive()
    rows = []
    P = 'positive: artificial breaks'
    rows += [(P, 'cases', len(res)), (P, 'source tablets', n_tab), (P, 'right candidates', n_r), (P, 'left candidates', n_l),
             (P, 'share true shift is the best shift', round(float(np.mean([r[2] for r in res])), 3))]
    for side, col in (('right', 3), ('left', 4)):
        for k in (1, 10, 100):
            rows.append((P, f'share true {side} partner in top {k} (true shift found)', round(float(np.mean([r[2] and r[col] <= k for r in res])), 3)))
    full = pickle.load(open(out('ranking_full.pkl'), 'rb'))
    quantiles(rows, 'all pairs, real sky', [z[0] for z in full])
    quantiles(rows, 'negative: sky shuffled between records', np.load(out('shuffled_totals.npy')))
    Y = {i: publication_year(d) for i, d in records().items()}
    quantiles(rows, 'negative: dated diaries of different years', [z[0] for z in full if Y[z[1]] is not None and Y[z[2]] is not None and abs(Y[z[1]] - Y[z[2]]) >= 2])
    with open(out('control.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['control', 'measure', 'value'])
        w.writerows(rows)
    for r in rows:
        print(f'{r[0]:45} {r[1]:55} {r[2]}')
    print(f'controls done, {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
