# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Step f, part 2: "sky across the break". Join the preserved translation of the left and the
right line at a given shift and date the combined text again. A true join puts the day number
of one piece together with the star and distance of the other, so
dZ = log10 Z(joined) - log10 Z(left) - log10 Z(right) rises.
Applied to the 900 best proposals of line_dating.py; the list keeps pairs with at least one
piece published as undated (ADART IV).
Output: output/ranking_across_break.csv
"""
import collections
import csv
import json
import re
import sys
import time
from multiprocessing import Pool

import numpy as np

import dating
from common import THREADS, in_adart4, out, records
from dating import NM, OFFP, chunk, label
from diary_parser import parse
from line_ruler import getrows

TOP = 900
_nightly = dating.nightly
_NC = collections.OrderedDict()


def _cached(e):
    k = repr((e['k'], e.get('body'), e.get('rel'), e.get('tgt'), e.get('am'), e.get('ex'), e.get('ey'), e.get('part'), e.get('sg'), e.get('zp'), e.get('ph'), e.get('w'), e.get('v')))
    if k in _NC:
        _NC.move_to_end(k)
        return _NC[k]
    r = _nightly(e)
    r = None if r is None else r.astype(np.float32)
    _NC[k] = r
    if len(_NC) > 2200:
        _NC.popitem(last=False)
    return r


dating.nightly = _cached


def Z(atf):
    """(log10 evidence, best month, number of entries) of a text."""
    ch = parse(atf)
    ch = [c for c in ch if c['ev'] or c['mon'] or c.get('summary')]
    C = [chunk(c) for c in ch]
    if not C or sum(n for _, n in C) == 0:
        return 0., None, 0
    acc = C[-1][0]
    for k in range(len(C) - 1, 0, -1):
        off = OFFP.get(ch[k]['sep'], {0: .5, 1: .5})
        t = np.full((len(off), NM), -60.)
        for j, (o, p) in enumerate(off.items()):
            t[j, :NM - o] = np.log(p) + acc[o:]
        acc = C[k - 1][0] + np.logaddexp.reduce(t, axis=0)
    return float(np.logaddexp.reduce(acc) - np.log(NM)) / np.log(10), label(int(acc.argmax())), sum(n for _, n in C)


def side(id_, s):
    r = [z for z in getrows(id_) if z[0] == s]
    o = []
    for x in (r[0][1] if r else []):
        if x[0] == 'RULE':
            if o:
                o[-1][1] = True
        else:
            o.append([x[2] if x[2].strip() else '…', False])
    return o


def atf(rows, name):
    s = '@' + name + '\n'
    for i, (t, ru) in enumerate(rows):
        s += f"{i + 1}. x\n#tr.en: {t}\n" + ('$ single ruling\n' if ru else '')
    return s


def merge(A, B, s):
    o = []
    for i in range(min(0, s), max(len(A), len(B) + s)):
        a = A[i] if 0 <= i < len(A) else ['[…]', False]
        j = i - s
        b = B[j] if 0 <= j < len(B) else ['[…]', False]
        o.append([a[0] + ' ' + b[0], a[1] or b[1]])
    return o


ZC = {}


def zside(id_, s):
    if (id_, s) not in ZC:
        ZC[(id_, s)] = Z(atf(side(id_, s), 'obverse'))
    return ZC[(id_, s)]


def dz(p, q, sd, s):
    A, B = side(p, sd[0]), side(q, sd[1])
    z = Z(atf(merge(A, B, s), 'obverse'))
    a = zside(p, sd[0])
    b = zside(q, sd[1])
    return z[0] - a[0] - b[0], z[1], a[0], b[0], z[2]


def work(r):
    try:
        d = dz(r[1], r[2], r[3], r[4])
        nb = max(dz(r[1], r[2], r[3], r[4] + e)[0] for e in (-3, 3))
        d2 = None
        if r[10] and r[3] in ('oo', 'rr'):
            z = 'rr' if r[3] == 'oo' else 'oo'
            d2 = dz(r[1], r[2], z, int(r[10][2]))
        return r + [[round(d[0], 2), d[1], round(d[2], 1), round(d[3], 1), d[4], round(nb, 2)], d2 and [round(d2[0], 2), d2[1]]]
    except Exception as e:
        print('error', r[1], r[2], repr(e), file=sys.stderr)
        return None


def main():
    t0 = time.time()
    R = [json.loads(l) for l in open(out('line_dating.jsonl'))]
    R.sort(key=lambda r: -r[0])
    with Pool(THREADS) as p:
        res = [r for r in p.map(work, R[:TOP], chunksize=4) if r]
    und = {i for i, d in records().items() if in_adart4(d)}
    res = [r for r in res if r[1] in und or r[2] in und]
    scored = [(r[13][0] + (max(-3, r[14][0]) if r[14] else 0), r) for r in res]
    scored.sort(key=lambda z: -(z[0] + .25 * z[1][0]))
    with open(out('ranking_across_break.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rank', 'left', 'right', 'side', 'shift', 'dZ', 'dZ_other_side', 'best_neighbour_dZ', 'line_ruler_score', 'total', 'month_julian_astronomical'])
        for k, (s, r) in enumerate(scored, 1):
            w.writerow([k, r[1], r[2], r[3], r[4], r[13][0], r[14][0] if r[14] else '', r[13][5], round(r[0], 2), round(s + .25 * r[0], 2), r[13][1]])
    print(f'sky across the break: {len(R[:TOP])} proposals re-dated, {len(scored)} in ranking_across_break.csv, {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
