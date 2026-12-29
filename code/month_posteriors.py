# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Step b. Probability of every lunar month for every chunk of every fragment,
from the preserved astronomical entries (forward-backward over consecutive chunks).
Diaries with a published year get a prior around that year.
Output: output/months.pkl
"""
import os
import pickle
import time
from multiprocessing import Pool

import numpy as np

from common import THREADS, out, publication_year, in_adart4, records
from dating import NM, OFFP, chunk, mY
from diary_parser import parse


def one(item):
    id_, d = item
    T = publication_year(d)
    o = dict(U=in_adart4(d), T=T, ch=None, desc=d['description'], tr='#tr.en' in d['atf'])
    if o['tr']:
        try:
            ch = parse(d['atf'])
            ch = [c for c in ch if c['ev'] or c['mon'] or c.get('summary')]
            C = [chunk(c) for c in ch]
            if C and sum(x[1] for x in C):
                K = len(C)
                pri = np.zeros(NM)
                if T is not None:
                    msk = (T - .05 <= mY) & (mY < T + 1.40)      # the Babylonian year starts in spring
                    pri = np.where(msk, 0, -12.)

                def step(acc, off, back):
                    t = np.full((len(off), NM), -60.)
                    for j, (oo, p) in enumerate(off.items()):
                        if back:
                            t[j, :NM - oo] = np.log(p) + acc[oo:]
                        else:
                            t[j, oo:] = np.log(p) + acc[:NM - oo]
                    return np.logaddexp.reduce(t, axis=0)
                offs = [None] + [OFFP.get(c['sep'], {0: .5, 1: .5}) for c in ch[1:]]
                L = [c[0] + pri for c in C]
                B = [None] * K
                B[K - 1] = np.zeros(NM)
                for i in range(K - 2, -1, -1):
                    B[i] = step(L[i + 1] + B[i + 1], offs[i + 1], True)
                Fw = [np.zeros(NM)]
                for i in range(1, K):
                    Fw.append(step(L[i - 1] + Fw[i - 1], offs[i], False))
                P = []
                for i in range(K):
                    x = L[i] + Fw[i] + B[i]
                    x = np.exp(x - np.logaddexp.reduce(x))
                    P.append(x.astype(np.float32))
                o['P'] = np.array(P)
                o['ne'] = [x[1] for x in C]
                o['ch'] = [(c['surf'], c['sep'], c['mon'], [z[1] for z in c['days']]) for c in ch]
        except Exception as e:
            o['err'] = repr(e)
    return id_, o


def main():
    t0 = time.time()
    with Pool(THREADS) as p:
        res = dict(p.map(one, list(records().items()), chunksize=8))
    pickle.dump(res, open(out('months.pkl'), 'wb'))
    n = sum(o.get('P') is not None for o in res.values())
    e = sum('err' in o for o in res.values())
    print(f'month posteriors: {len(res)} records, {n} with at least one datable entry, {e} parse errors, {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
