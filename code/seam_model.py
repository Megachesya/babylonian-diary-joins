# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Text-seam model: a sign bigram/trigram model learnt from the corpus plus a table of
day-number differences across an artificial break. Only preserved signs are used.
Importing this module builds the model (about 10-20 s)."""
import collections
import random

import numba as nb
import numpy as np
from numba import types
from numba.typed import Dict

from common import records
from signs import days, load, norm

# Records of the tablet used to develop the method; kept out of model training.
OUT_OF_TRAINING = {'BM.36622', 'BM.36684', 'BM.34792', 'BM.37169', 'BM.37454'}
random.seed(1)
rng = np.random.default_rng(1)
F = load(records())


def vis(l):
    return [(t if v else '?') for t, v in l['S']]


cnt = collections.Counter()
for f in F:
    if f['k'] in OUT_OF_TRAINING:
        continue
    for l in f['L']:
        cnt.update(norm(t) for t in vis(l))
V = ['?'] + [t for t, c in cnt.most_common() if c >= 4 and t != '?'] + ['RARE']
ix = {t: i for i, t in enumerate(V)}
nV = len(V)


def enc(l):
    return [ix.get(norm(t), nV - 1) for t in vis(l)]


class LM:
    def __init__(s, excl):
        c2 = np.zeros((nV, nV))
        s.c3 = collections.Counter()
        for f in F:
            if f['k'] in OUT_OF_TRAINING or f['k'] in excl:
                continue
            run = []
            for i, l in enumerate(f['L']):
                e = enc(l)
                if l['sb']:
                    run = []
                for t in e + ([0] if l['eb'] else []):
                    if t == 0:
                        run = []
                        continue
                    if run:
                        c2[run[-1], t] += 1
                    if len(run) > 1:
                        s.c3[(run[-2], run[-1], t)] += 1
                    run.append(t)
        s.c2 = c2
        u = c2.sum(0) + 0.5
        u[0] = 1e-9
        s.u = u / u.sum()
        r = c2.sum(1)
        k = 5.
        s.P = (c2 + k * s.u[None, :]) / (r[:, None] + k)
        M = s.P.copy()
        s.G = [s.P / s.u[None, :]]
        for g in range(3):
            M = M @ s.P
            s.G.append(M / s.u[None, :])


# weights of adjacent / 1-3 lost signs: inside a line, at a line turn, and with unknown line ends
WI = (.4, .25, .2, .15)
WW = (.85, .05, .05, .05)
WB = (.25, .25, .25, .25)


def trim(e):
    while e and e[0] == 0:
        e = e[1:]
    while e and e[-1] == 0:
        e = e[:-1]
    return e


def piece(lines):
    """One side of a fragment: first and last signs and day numbers of each line."""
    P = []
    for l in lines:
        e = enc(l)
        e2 = trim(e)
        d = [x for _, x in days(l['S'])]
        lead0 = bool(l['S']) and l['S'][0][1] and norm(l['S'][0][0]) == '?'
        tail0 = bool(l['S']) and l['S'][-1][1] and norm(l['S'][-1][0]) == '?'
        P.append(dict(st=[] if lead0 else e2[:2], en=[] if tail0 else e2[-2:], d0=d[0] if d else -1, d1=d[-1] if d else -1, sb=l['sb'], eb=l['eb'], n=len(e2)))
    return P


def brk(L):
    """Artificial break: the fracture wanders like a random walk and 0-3 signs are lost."""
    A = []
    B = []
    f = rng.uniform(.38, .52)
    for l in L:
        S = l['S']
        n = len(S)
        f = min(.68, max(.22, f + rng.normal(0, .05)))
        k = max(1, min(n - 2, int(round(f * n))))
        g = int(rng.choice(4, p=WI))
        A.append(dict(S=S[:k], sb=l['sb'], eb=True))
        B.append(dict(S=S[k + g:], sb=True, eb=l['eb']))
    return A, B


def seq(A, B, s):
    """Neighbouring day marks from different pieces: (distance in half-lines, day difference)."""
    r = []
    prev = None
    for i in range(min(0, s), max(len(A), len(B) + s)):
        for ow, P, j in ((0, A, i), (1, B, i - s)):
            if 0 <= j < len(P) and P[j]['d0'] > 0:
                pos = 2 * i + ow
                if prev and prev[0] != ow and pos - prev[2] <= 3:
                    r.append((pos - prev[2], P[j]['d0'] - prev[1]))
                prev = (ow, P[j]['d1'], pos)
    return r


def learnT():
    """log10 ratio table of day differences: true shift versus random shift."""
    H = np.ones((4, 61)) * .05
    H0 = np.ones((4, 61)) * .05
    pcs = []
    for f in F:
        if f['k'] in OUT_OF_TRAINING:
            continue
        L = [l for l in f['L']]
        if len(L) < 8 or np.mean([sum(v for _, v in l['S'])for l in L]) < 14:
            continue
        A, B = brk(L)
        A = piece(A)
        B = piece(B)
        pcs.append((A, B))
        for h, d in seq(A, B, 0):
            H[h, max(-30, min(30, d)) + 30] += 1
    for _ in range(20000):
        a = pcs[rng.integers(len(pcs))][0]
        b = pcs[rng.integers(len(pcs))][1]
        s = int(rng.integers(-len(b) + 6, max(-len(b) + 7, len(a) - 6)))
        for h, d in seq(a, b, s):
            H0[h, max(-30, min(30, d)) + 30] += 1
    H = np.array([np.convolve(h, [.1, .8, .1], 'same') for h in H])
    H0 = np.array([np.convolve(h, [.2, .6, .2], 'same') for h in H0])
    H /= H.sum(1, keepdims=True)
    H0 /= H0.sum(1, keepdims=True)
    return np.log10(.95 * H / H0 + .05), len(pcs)


T, ntr = learnT()


def pack(P):
    n = len(P)
    a = np.zeros((n, 8), np.int64)
    for i, p in enumerate(P):
        st = p['st']
        en = p['en']
        a[i] = [st[0] if st else 0, st[1] if len(st) > 1 else 0, en[-1] if en else 0, en[-2] if len(en) > 1 else 0, p['d0'], p['d1'], int(p['sb']), int(p['eb'])]
    return a


def packLM(lm):
    d = Dict.empty(types.int64, types.float64)
    for (a, b, c), v in lm.c3.items():
        d[(a * nV + b) * nV + c] = v
    return lm.P, lm.u, np.stack(lm.G), lm.c2, d


@nb.njit
def p3(P, c2, d, a, b, c, nV):
    k = (a * nV + b) * nV + c
    v = d[k] if k in d else 0.
    return (v + 3 * P[b, c]) / (c2[a, b] + 3)


@nb.njit
def lr(P, u, G, c2, d, nV, a2, a, b, b2, w):
    """log10 likelihood ratio that sign b follows sign a."""
    if a == 0 or b == 0:
        return 0.
    l0 = G[0, a, b]
    if a2:
        l0 = p3(P, c2, d, a2, a, b, nV) / u[b]
    if b2:
        l0 *= p3(P, c2, d, a, b, b2, nV) / P[b, b2]
    x = w[0] * l0 + w[1] * G[1, a, b] + w[2] * G[2, a, b] + w[3] * G[3, a, b]
    return np.log10(.1 + .9 * x)


wi = np.array(WI)
ww = np.array(WW)
wb = np.array(WB)


@nb.njit
def best(A, B, P, u, G, c2, d, nV, T, minov, wi, ww, wb):
    """Best line shift of left piece A against right piece B: (score, shift, day part, second score)."""
    n, m = len(A), len(B)
    W = np.zeros((n, m))
    X = np.zeros((n, m))
    for i in range(n):
        for j in range(m):
            if A[i, 7] and B[j, 6]:
                W[i, j] = lr(P, u, G, c2, d, nV, A[i, 3], A[i, 2], B[j, 0], B[j, 1], wi)
            X[i, j] = lr(P, u, G, c2, d, nV, B[j, 3], B[j, 2], A[i, 0], A[i, 1], wb if (B[j, 7] or A[i, 6]) else ww)
    bs = -99.
    bi = 0
    bd = 0.
    sec = -99.
    for s in range(-m + minov, n - minov + 1):
        t = 0.
        for i in range(n):
            j = i - s
            if 0 <= j < m:
                t += W[i, j]
            j = i - 1 - s
            if 0 <= j < m:
                t += X[i, j]
        dd = 0.
        po = -1
        pd = 0
        pp = 0
        for i in range(min(0, s), max(n, m + s)):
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
                    dd += T[pos - pp, max(-30, min(30, x0 - pd)) + 30]
                po = ow
                pd = x1
                pp = pos
        t += dd
        if t > bs:
            sec = bs
            bs = t
            bi = s
            bd = dd
        elif t > sec:
            sec = t
    return bs, bi, bd, sec


@nb.njit(parallel=True)
def matrix(AO, AA, BO, BB, P, u, G, c2, d, nV, T, wi, ww, wb):
    na, nb_ = len(AO) - 1, len(BO) - 1
    R = np.full((na, nb_, 2), -99.)
    for a in nb.prange(na):
        for b in range(nb_):
            r = best(AA[AO[a]:AO[a + 1]], BB[BO[b]:BO[b + 1]], P, u, G, c2, d, nV, T, 6, wi, ww, wb)
            R[a, b, 0] = r[0]
            R[a, b, 1] = r[1]
    return R


def cat(L):
    o = np.cumsum([0] + [len(x) for x in L])
    return o.astype(np.int64), np.concatenate(L)
