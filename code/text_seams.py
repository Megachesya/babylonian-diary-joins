# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Step c. Sky match of all chunk pairs and text-seam score of all left x right pieces at
every line shift from -100 to +100. Needs about 4 GB of memory.
Outputs: output/sky_match.pkl, output/seams.npy (about 1.5-2 GB), output/pieces.json
"""
import collections
import json
import pickle
import time

import numba as nb
import numpy as np

import seam_model as sm
from common import out

SK = {'obverse': 'o', 'reverse': 'r'}
MINOV = 5       # minimum number of overlapping lines


@nb.njit
def allsh(A, B, P, u, G, c2, d, nV, T, minov, wi, ww, wb):
    """Seam score of left piece A and right piece B at every shift (index shift+100)."""
    n, m = len(A), len(B)
    W = np.zeros((n, m))
    X = np.zeros((n, m))
    for i in range(n):
        for j in range(m):
            if A[i, 7] and B[j, 6]:
                W[i, j] = sm.lr(P, u, G, c2, d, nV, A[i, 3], A[i, 2], B[j, 0], B[j, 1], wi)          # inside a line
            X[i, j] = sm.lr(P, u, G, c2, d, nV, B[j, 3], B[j, 2], A[i, 0], A[i, 1], wb if (B[j, 7] or A[i, 6]) else ww)   # line turn
    res = np.full(201, -99.)
    for s in range(-m + minov, n - minov + 1):
        if s < -100 or s > 100:
            continue
        t = 0.
        for i in range(n):
            j = i - s
            if 0 <= j < m:
                t += W[i, j]
            j = i - 1 - s
            if 0 <= j < m:
                t += X[i, j]
        po = -1
        pd = 0
        pp = 0
        for i in range(min(0, s), max(n, m + s)):          # order of day numbers
            for ow in range(2):
                j = i if ow == 0 else i - s
                if ow == 0:
                    if not (0 <= j < n) or A[j, 4] <= 0:
                        continue
                    x0, x1 = A[j, 4], A[j, 5]
                else:
                    if not (0 <= j < m) or B[j, 4] <= 0:
                        continue
                    x0, x1 = B[j, 4], B[j, 5]
                pos = 2 * i + ow
                if po >= 0 and po != ow and pos - pp <= 3:
                    t += T[pos - pp, max(-30, min(30, x0 - pd)) + 30]
                po = ow
                pd = x1
                pp = pos
        res[s + 100] = t
    return res


@nb.njit(parallel=True)
def alls(AO, AA, BO, BB, P, u, G, c2, d, nV, T, wi, ww, wb):
    na, nb_ = len(AO) - 1, len(BO) - 1
    R = np.full((na, nb_, 201), np.float32(-99.), np.float32)
    for a in nb.prange(na):
        for b in range(nb_):
            R[a, b] = allsh(AA[AO[a]:AO[a + 1]], BB[BO[b]:BO[b + 1]], P, u, G, c2, d, nV, T, MINOV, wi, ww, wb).astype(np.float32)
    return R


def can_be_left(L):
    return len(L) >= 5 and np.mean([l['eb'] for l in L]) >= .45      # lines mostly broken at the right


def can_be_right(L):
    return len(L) >= 5 and np.mean([l['sb'] for l in L]) >= .45      # lines mostly broken at the left


def main():
    t0 = time.time()
    D = pickle.load(open(out('months.pkl'), 'rb'))
    # --- sky: all chunks against all chunks
    rows = []
    meta = []
    for id_, o in D.items():
        if o.get('P') is None:
            continue
        for i, c in enumerate(o['ch']):
            rows.append(o['P'][i])
            meta.append((id_, i, SK.get(c[0].split('|')[0].split()[0], 'f')))
    P = np.array(rows, dtype=np.float32)
    P /= P.sum(1, keepdims=True)
    P = .97 * P + .03 / P.shape[1]
    S0 = P @ P.T * P.shape[1]                  # "same month" versus "independent months"
    SKY = np.log10(S0)
    pickle.dump((meta, SKY.astype(np.float32)), open(out('sky_match.pkl'), 'wb'))
    print(f'sky: {len(rows)} chunks compared pairwise, {time.time() - t0:.0f} s', flush=True)
    del S0, SKY, P
    # --- text: every shift
    Lb = [f for f in sm.F if can_be_left(f['L'])]
    Rb = [f for f in sm.F if can_be_right(f['L'])]
    print(f'text: {len(Lb)} left pieces x {len(Rb)} right pieces, {sm.nV} signs in the model', flush=True)
    AO, AA = sm.cat([sm.pack(sm.piece(f['L'])) for f in Lb])
    BO, BB = sm.cat([sm.pack(sm.piece(f['L'])) for f in Rb])
    lm = sm.packLM(sm.LM(set()))
    R = alls(AO, AA, BO, BB, *lm, sm.nV, sm.T, sm.wi, sm.ww, sm.wb)
    np.save(out('seams.npy'), R)
    json.dump([[(f['k'], f['side'], f['b'], len(f['L'])) for f in Lb], [(f['k'], f['side'], f['b'], len(f['L'])) for f in Rb]], open(out('pieces.json'), 'w'))
    print(f'text seams done {R.shape}, {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
