# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Step e. Where do the proposed joins, the rejected pairs and the few recorded relations stand
in the rankings? Nothing is tuned here: the table shows whatever the steps produced.
Also looks up any pair:  python check_known.py BM.45947 BM.35598
Output: output/check_known.csv
"""
import collections
import csv
import json
import os
import pickle
import sys

import numpy as np

from common import CODE, out, records


def pairs():
    with open(os.path.join(CODE, 'proposed_joins.csv'), encoding='utf-8') as f:
        return list(csv.DictReader(l for l in f if not l.startswith('#')))


def load_csv(name):
    if not os.path.exists(out(name)):
        return []
    return [(r['left'], r['right'], r['side'], int(r['shift'])) for r in csv.DictReader(open(out(name)))]


class Ranking:
    """A sorted list of candidates (left, right, side, shift, ...)."""

    def __init__(self, rows):
        self.rows = rows
        self.pos = {}
        self.left = collections.defaultdict(int)
        self.right = collections.defaultdict(int)
        for k, r in enumerate(rows, 1):
            x, y = r[0], r[1]
            self.left[x] += 1
            self.right[y] += 1
            self.pos.setdefault((x, y), (k, self.left[x], self.right[y], r))

    def find(self, x, y, either):
        c = [self.pos[p] for p in ([(x, y), (y, x)] if either else [(x, y)]) if p in self.pos]
        return min(c, key=lambda z: z[0]) if c else None


def parse_expected(s, reverse=False):
    res = []
    for part in filter(None, s.split(';')):
        sd, sh = part.split(':')
        res.append((sd[::-1], -int(sh)) if reverse else (sd, int(sh)))
    return res


def fmt(lst):
    return ' '.join(f'{sd}{sh:+d}' for sd, sh in lst)


def main():
    full = pickle.load(open(out('ranking_full.pkl'), 'rb'))
    # (left, right, side, shift, other side, other shift, total)
    d = Ranking([(z[1], z[2], z[5], z[6], z[7][1] if z[7] else None, z[7][2] if z[7] else None, z[0]) for z in full])
    f = Ranking(load_csv('ranking_across_break.csv'))
    g = Ranking(load_csv('ranking_narrative.csv'))
    A, B = json.load(open(out('pieces.json')))
    can_l = {a[0] for a in A}
    can_r = {b[0] for b in B}
    todo = pairs()
    if len(sys.argv) == 3:
        todo = [dict(left=sys.argv[1], right=sys.argv[2], status='query', expected='', either_order='yes')]
        for p in pairs():
            if {p['left'], p['right']} == set(sys.argv[1:]):
                todo[0].update(expected=p['expected'])
    table = []
    notes = []
    bg = float(np.percentile(np.load(out('shuffled_totals.npy')), 99.9))
    for p in todo:
        x, y, either = p['left'], p['right'], p['either_order'] == 'yes'
        if x not in records() or y not in records():
            print('not in the corpus:', x, y)
            continue
        row = dict(left=x, right=y, status=p['status'], expected=fmt(parse_expected(p['expected'])))
        hit = d.find(x, y, either)
        if hit:
            k, kl, kr, r = hit
            found = [(r[2], r[3])] + ([(r[4], r[5])] if r[4] else [])
            exp = parse_expected(p['expected'], reverse=(r[0] != x))
            match = '' if not exp else ('yes' if found[0] in exp else ('other side' if len(found) > 1 and found[1] in exp else 'no'))
            rev = r[0] != x
            row.update(d_rank=k, d_rank_for_left=kl, d_rank_for_right=kr, d_found=fmt(found) + ('*' if rev else ''), d_shift_ok=match, d_total=round(float(r[6]), 2))
            if rev and (x, y) in d.pos:
                k2, kl2, kr2, r2 = d.pos[(x, y)]
                notes.append(f'{x} {y}: in the order as listed, ranking d has it at {k2}/{kl2}/{kr2} with {r2[2]}{r2[3]:+d}')
        else:
            why = [w for w, c in ((f'{x} not usable as left piece', x not in can_l), (f'{y} not usable as right piece', y not in can_r)) if c]
            row.update(d_rank='not scored', d_found='; '.join(why) or 'no common scorable shift')
        for tag, rk in (('f', f), ('g', g)):
            hit = rk.find(x, y, either)
            if hit:
                k, kl, kr, r = hit
                exp = parse_expected(p['expected'], reverse=(r[0] != x))
                row.update({f'{tag}_rank': k, f'{tag}_rank_for_left': kl, f'{tag}_rank_for_right': kr, f'{tag}_found': f'{r[2]}{r[3]:+d}' + ('*' if r[0] != x else ''),
                            f'{tag}_shift_ok': '' if not exp else ('yes' if (r[2], r[3]) in exp else 'no')})
            else:
                row[f'{tag}_rank'] = 'absent'
        table.append(row)
    cols = ['left', 'right', 'status', 'expected', 'd_rank', 'd_rank_for_left', 'd_rank_for_right', 'd_found', 'd_shift_ok', 'd_total',
            'f_rank', 'f_rank_for_left', 'f_rank_for_right', 'f_found', 'f_shift_ok', 'g_rank', 'g_rank_for_left', 'g_rank_for_right', 'g_found', 'g_shift_ok']
    if len(sys.argv) == 3:
        for row in table:
            for c in cols:
                print(f'{c:18} {row.get(c, "")}')
        return
    with open(out('check_known.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(table)
    print(f'\nRankings: d = text + sky ({len(d.rows)} ordered pairs), f = sky across the break ({len(f.rows)}), g = narrative order ({len(g.rows)})')
    print('Each cell: overall rank / rank of the right piece among candidates for the left / rank of the left among candidates for the right.')
    print(f'{"left":10} {"right":10} {"status":20} {"expected":11} | {"d: ranks":20} {"found":12} {"ok":10} | {"f: ranks":14} {"found":6} {"ok":3} | {"g: ranks":14} {"found":6} {"ok"}')

    def cell(row, t):
        if not isinstance(row.get(t + '_rank'), int):
            return row.get(t + '_rank', '')
        return f"{row[t + '_rank']}/{row[t + '_rank_for_left']}/{row[t + '_rank_for_right']}"
    for r in table:
        print(f"{r['left']:10} {r['right']:10} {r['status']:20} {r['expected']:11} | {cell(r, 'd'):20} {r.get('d_found', '') if isinstance(r.get('d_rank'), int) else '-':12} {r.get('d_shift_ok', ''):10} | "
              f"{cell(r, 'f'):14} {r.get('f_found', ''):6} {r.get('f_shift_ok', ''):3} | {cell(r, 'g'):14} {r.get('g_found', ''):6} {r.get('g_shift_ok', '')}")
    print("* = ranked with the two pieces in the opposite left/right order; side and shift are then given for that order.")
    for n in notes:
        print('  ' + n)
    for r in table:
        if r.get('d_rank') == 'not scored':
            print(f"  {r['left']} {r['right']}: not scored in ranking d ({r['d_found']})")
    for status in ('proposed', 'rejected'):
        T = [r for r in table if r['status'] == status]
        print(f'\nSUMMARY, {status} pairs (n = {len(T)}):')

        def count(t, cond):
            return sum(isinstance(r.get(t + '_rank'), int) and cond(r) for r in T)
        for t, name in (('d', 'text + sky'), ('f', 'sky across the break'), ('g', 'narrative order')):
            print(f'  {name:22} listed {count(t, lambda r: True):2}   top 50 overall {count(t, lambda r: r[t + "_rank"] <= 50):2}   top 500 overall {count(t, lambda r: r[t + "_rank"] <= 500):2}   '
                  f'first for left {count(t, lambda r: r[t + "_rank_for_left"] == 1):2}   first for right {count(t, lambda r: r[t + "_rank_for_right"] == 1):2}   '
                  f'first both ways {count(t, lambda r: r[t + "_rank_for_left"] == 1 and r[t + "_rank_for_right"] == 1):2}   listed with expected shift {count(t, lambda r: r.get(t + "_shift_ok") in ("yes", "other side")):2}')
        for label_, cond in (('top 50 overall in at least one ranking', lambda r, t: r[t + '_rank'] <= 50),
                             ('top 500 overall in at least one ranking', lambda r, t: r[t + '_rank'] <= 500),
                             ('first for one of its two partners in at least one ranking', lambda r, t: 1 in (r[t + '_rank_for_left'], r[t + '_rank_for_right']))):
            n = sum(any(isinstance(r.get(t + '_rank'), int) and cond(r, t) for t in 'dfg') for r in T)
            print(f'  {label_}: {n} of {len(T)}')
        n = sum(isinstance(r.get('d_rank'), int) and r['d_total'] > bg for r in T)
        print(f'  total score (ranking d) above the 99.9th percentile of the shuffled-sky background ({bg:.2f}): {n} of {len(T)}')
    print('\nCaution: the proposed pairs were chosen with the help of these rankings, so their ranks are not an independent test of them.')


if __name__ == '__main__':
    main()
