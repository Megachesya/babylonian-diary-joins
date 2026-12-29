# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Step g: "narrative order". At a given shift the two pieces must read as ONE account: nights
and days run forward and are not repeated, and the month-end summary keeps the fixed order of
the diaries (barley, dates, mustard, cress, sesame, wool; Jupiter, Venus, Mercury, Saturn, Mars;
river level; events; ruling). The 5000 best candidates (order + sky + text) are then checked
with "sky across the break".
Output: output/ranking_narrative.csv
"""
import collections
import csv
import json
import pickle
import re
import sys
import time
from multiprocessing import Pool

import numpy as np

import line_dating as ld
from across_break import dz
from common import THREADS, in_adart4, out, records
from diary_parser import clean
from line_ruler import getrows

LIMIT = 5000
MIN_SKY = 0.0
TOK = [('B', r'\bbarley\b', .05), ('B', r'\bdates\b', .10), ('B', r'\bmustard\b', .15), ('B', r'\bcress\b', .20), ('B', r'\bsesame\b', .25), ('B', r'\bwool\b', .30), ('B', r'for 1 she?k|1 shekel', .35), ('B', r'at that time', .40),
       ('P', r'\bjupiter\b', .42), ('P', r'\bvenus\b', .46), ('P', r'\bmercury\b', .50), ('P', r'\bsaturn\b', .55), ('P', r'\bmars\b', .60), ('B', r'(?:were|was) not visible|not visible', .64), ('B', r'river level|gauge|receded|\brose\b', .70)]


def toks(L):
    """For every line: [(time, kind)]; months are counted along the way."""
    res = []
    off = 0
    prev = 0
    summ = False
    for r in L:
        v = r['v']
        full = r['full']
        o = []
        it = []
        for m in re.finditer(r'(night of the |around the |from the |until the |to the |on the |the |, )?(?<![~≥+\d])(\d{1,2})(?:st|nd|rd|th)(\?)?', v):
            p = (m[1] or '').strip()
            n = int(m[2])
            if not 1 <= n <= 30 or p in ('around the', 'from the', 'until the', 'to the', 'on the') or m[3]:
                continue
            if re.search(r'(first|last) appearance on the $|appearance on $', v[max(0, m.start() - 25):m.start(2)]):
                continue
            it.append((m.start(), 'N' if p == 'night of the' or 'ght of the' in v[max(0, m.start() - 14):m.start() + 14] else 'D', n))
        price = re.search(r'equivalent|at that time|s[uū]t|p[aā]n\b|\bkur|river level|gauge|not visible|mina', full) is not None
        nightly = 'night' in full or 'sunrise' in full
        if price:
            for c, pat, pos in TOK:
                for m in re.finditer(pat, v):
                    if c == 'P' and not re.search(r'was in|were in|reached|not visible|appearance|in the (beginning|middle|end)', full):
                        continue
                    if c == 'B' and pos == .70 and nightly and 'na (gauge)' not in full and 'river' not in full:
                        continue
                    it.append((m.start(), 'S', pos))
                    if c == 'P':
                        break
        it.sort()
        sm_start = min([p for p, k, _ in it if k == 'S'], default=None)
        for p, k, x in it:
            if k == 'S':
                o.append((off * 40 + 32 + x, 'S'))
                summ = True
                continue
            if sm_start is not None and p > sm_start:
                continue
            if summ:
                if k == 'N' or (not price and x <= 12):
                    off += 1
                    prev = 0
                    summ = False
                else:
                    continue
            if x < prev - 12 and prev > 18 and x <= 9:
                off += 1
                prev = 0
            o.append((off * 40 + x + (0 if k == 'N' else .5), k))
            prev = max(prev, x)
        res.append(o)
        if r['rule']:
            res[-1].append((off * 40 + 39, 'R'))
            off += 1
            prev = 0
            summ = False
    return res


TC = {}


def T_(id_, s):
    if (id_, s) not in TC:
        z = [x for x in getrows(id_) if x[0] == s]
        L = []
        for lab, t, v, a in (z[0][1] if z else []):
            if lab == 'RULE':
                if L:
                    L[-1]['rule'] = True
                else:
                    L.append(dict(lab='0', v='', full='', rule=True))
            else:
                L.append(dict(lab=lab, v=clean(v) if v else '', full=clean(t) if t else '', rule=False))
        TC[(id_, s)] = (L, toks(L))
    return TC[(id_, s)]


def score(TA, TB, s, dm):
    """Shift s; the right piece is dm months later in its own count."""
    n, m = len(TA), len(TB)
    sc = 0
    good = 0
    bad = 0
    seq = []
    for i in range(max(0, s) - 1, min(n, m + s) + 1):
        for ow, T, j in ((0, TA, i), (1, TB, i - s)):
            if 0 <= j < len(T):
                for t, k in T[j]:
                    seq.append((t + 40 * dm * ow, k, ow, i))
    # rulings must be in the same line
    ra = {i for t, k, ow, i in seq if k == 'R' and ow == 0}
    rb = {i for t, k, ow, i in seq if k == 'R' and ow == 1}
    seq2 = [x for x in seq if x[1] != 'R']
    for a, b in zip(seq2, seq2[1:]):
        if a[2] == b[2]:
            continue
        d = b[0] - a[0]
        gap = b[3] - a[3]
        summ = a[1] == 'S' and b[1] == 'S'
        if summ:
            if int(a[0] // 40) == int(b[0] // 40):
                if d > 0.001:
                    sc += .7 if d < .25 else .35
                    good += 1
                elif d > -.001:
                    if a[0] % 40 > 32.65:
                        pass                # river level may repeat
                    else:
                        sc -= .6
                        bad += 1
                else:
                    sc -= 1.1
                    bad += 1
            else:
                sc -= 1
                bad += 1
        else:
            if d <= 0:
                sc -= 1.2 if d < 0 else 1.4
                bad += 1
            elif d <= 1.01:
                sc += .75
                good += 1
            elif d <= 2.6:
                sc += .6
                good += 1
            elif d <= 4.1 + gap:
                sc += .25
                good += 1
            else:
                sc -= .5 if d < 9 else 1.
    for i in ra | rb:
        lo, hi = max(0, s), min(n, m + s) - 1
        if not (lo <= i <= hi):
            continue
        if i in ra and i in rb:
            sc += 1.2
            good += 1
        else:
            sc -= 1.
    return (sc, good, bad)


def best(p, sp, q, sq, k=3):
    A = T_(p, sp)[1]
    B = T_(q, sq)[1]
    R = []
    if len(A) < 3 or len(B) < 3:
        return []
    for s in range(-len(B) + 3, len(A) - 2):
        for dm in (0, -1, 1, -2, 2):
            c = score(A, B, s, dm)
            R.append((round(c[0] - .5 * abs(dm), 2), s, dm, c[1], c[2]))
    R.sort(reverse=True)
    o = []
    seen = set()
    for r in R:
        if r[1] in seen:
            continue
        seen.add(r[1])
        o.append(r)
        if len(o) >= k:
            break
    return o


G = {}


def scan(x):
    """All partners of one undated piece."""
    D, S, ix, ids, pg = G['D'], G['S'], G['ix'], G['ids'], G['pg']
    res = []
    for y in ids:
        if y == x or (y in pg and y < x):
            continue
        sk = float(S[np.ix_(ix[x], ix[y])].max()) if ix.get(x) and ix.get(y) else 0.
        if sk < MIN_SKY:
            continue
        for sx in dict.fromkeys(r[0] for r in getrows(x)):
            for sy in dict.fromkeys(r[0] for r in getrows(y)):
                if sx != sy and 'f' not in (sx, sy):
                    continue
                for p, sp, q, sq in ((x, sx, y, sy), (y, sy, x, sx)):
                    for b in best(p, sp, q, sq, 1):
                        if b[0] >= 2.4:
                            res.append([p, q, sp + sq, b[1], b[0], b[2], b[3], b[4], round(sk, 2)])
    return res


def check(item):
    v, r, tx = item
    p, q, sd, s = r[:4]
    try:
        z = dz(p, q, sd, s)
        nb = [dz(p, q, sd, s + e)[0] for e in (-2, -1, 1, 2)] if z[0] > .5 else [0]
        return [round(v + 1.2 * min(float(z[0]), 6), 2)] + r + [tx, round(float(z[0]), 2), round(float(max(nb)), 2), z[1]]
    except Exception as e:
        print('error', p, q, repr(e), file=sys.stderr)
        return None


def main():
    t0 = time.time()
    ld.setup()
    D = ld.G['D']
    recs = records()
    pg = {i for i, d in recs.items() if in_adart4(d) or not re.search(r'ADART|no\. -', d['description'])}
    meta, S = pickle.load(open(out('sky_match.pkl'), 'rb'))
    ix = collections.defaultdict(list)
    for i, (id_, c, s) in enumerate(meta):
        ix[id_].append(i)
    ids = sorted(i for i in D if D[i]['tr'])
    G.update(D=D, S=S, ix=dict(ix), ids=ids, pg=pg)
    U = [i for i in ids if i in pg]
    with Pool(THREADS) as p:
        R = [r for part in p.map(scan, U, chunksize=2) for r in part]
    print(f'narrative order: {len(U)} undated pieces scanned, {len(R)} candidates, {time.time() - t0:.0f} s', flush=True)
    C = []
    for r in R:
        p_, q, sd, s, v, dm, g, b, sk = r
        tx = ld.txt(p_, sd[0], q, sd[1], s)
        C.append((v - .5 * b + .6 * min(sk, 3.9) + .35 * max(-3, min(tx, 9)), r, round(tx, 2)))
    C.sort(key=lambda z: -z[0])
    with Pool(THREADS) as p:
        res = [r for r in p.map(check, C[:LIMIT], chunksize=8) if r]
    best_ = {}
    for r in res:
        k = tuple(sorted(r[1:3]))
        if k not in best_ or r[0] > best_[k][0]:
            best_[k] = r
    L = sorted(best_.values(), key=lambda r: -r[0])
    with open(out('ranking_narrative.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rank', 'left', 'right', 'side', 'shift', 'total', 'order_score', 'sky_score', 'text_score', 'dZ', 'best_neighbour_dZ', 'month_julian_astronomical'])
        for k, r in enumerate(L, 1):
            w.writerow([k, r[1], r[2], r[3], r[4], r[0], r[5], r[9], r[10], r[11], r[12], r[13]])
    print(f'narrative order: {len(L)} pairs in ranking_narrative.csv, {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
