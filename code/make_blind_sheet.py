# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Blind test sheet. Needs output/sky.npz and output/months.pkl (steps a, b).
Two forms, each mixing, in an identical layout without museum numbers or dates:
  T  proposed pairs at the proposed shift;
  S  4 proposed pairs of the other form with the line shift moved by 1-3 lines (false);
  F  8 pairs of one piece of a proposed pair of the other form with a FOREIGN dated piece whose
     entries fit the same month and whose day order fits best ("hard" false pairs);
  K  4 well preserved dated tablets cut by the program (true joins).
The sky of the proposed month is printed for every pair alike. The key goes to a separate file:
give only the forms to the reader and keep the key sealed until the answers are in.
The seed is fixed, so the sheet is reproducible.
Outputs: output/blind/form1.txt, form2.txt, KEY_sealed.json

Note: this is the procedure used during the research, applied to the current list of proposed
pairs; it does not reproduce the earlier sheet, which was built from an earlier list.
"""
import argparse
import json
import os
import pickle
import random
import re
import sys
from multiprocessing import Pool

import numpy as np

from check_known import pairs
from common import THREADS, out, publication_year, records
from dating import NM, chunk, label
from diary_parser import parse
from line_ruler import getrows
from narrative_order import best
from pair_display import LAB, cl, lines_of, show, sky_of_month

SN = {'obverse': 'o', 'reverse': 'r'}
N_SHIFTED, N_FOREIGN, N_CUT = 4, 8, 4


def one_record(item):
    """Per-chunk fit of one dated record to each proposed month."""
    id_, d, idx = item
    T = publication_year(d)
    try:
        ch = [c for c in parse(d['atf']) if c['ev'] or c['mon'] or c.get('summary')]
        r = []
        for c in ch:
            a, n = chunk(c)
            if n == 0:
                continue
            z = np.logaddexp.reduce(a) - np.log(NM)
            r.append((c['surf'], {m: float(max(a[max(0, i - 1):i + 2]) - z) / np.log(10) for m, i in idx.items()}))
        return id_, (float(T), r)
    except Exception as e:
        print('skipped', id_, repr(e), file=sys.stderr)
        return id_, None


def likelihoods(months):
    """Dated records: how well do the entries (without the year) fit each proposed month."""
    idx = {m: LAB[m] for m in months}
    todo = [(id_, d, idx) for id_, d in records().items() if '#tr.en' in d['atf'] and publication_year(d) is not None]
    with Pool(THREADS) as p:
        return {id_: r for id_, r in p.map(one_record, todo, chunksize=4) if r}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, default=20261224)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    D = pickle.load(open(out('months.pkl'), 'rb'))

    PP = []
    for p in pairs():
        if p['status'] != 'proposed':
            continue
        a, b = p['left'], p['right']
        sd, s = p['expected'].split(';')[0].split(':')
        m = p['month']
        if not m:
            x, y = D[a].get('P'), D[b].get('P')
            if x is None or y is None:
                print('no month for', a, b, '- left out', file=sys.stderr)
                continue
            m = label(int(max((x[i] * y[j] for i in range(len(x)) for j in range(len(y))), key=np.max).argmax()))
        PP.append((a, b, sd, int(s), m))
    LR = likelihoods(sorted({p[4] for p in PP}))

    def lrs(id_, sd, m):
        r = [x[1][m] for x in LR[id_][1] if SN.get(x[0].split('|')[0].split()[0], 'f') == sd]
        return max(r) if r else -9

    def broken(id_, sd, edge):
        L = lines_of(id_, sd)
        if len(L) < 5:
            return 0
        if edge == 'l':
            return np.mean([bool(re.match(r'^(\[|\.\.\.|…|\S*\])', x[2].strip())) for x in L])
        return np.mean([bool(re.search(r'(\]|\.\.\.|…|\[\S*)$', x[2].strip())) for x in L])

    used = set(x for p in PP for x in p[:2])

    def foreign(p, keep):
        a, b, sd, s, m = p
        T0 = -int(m.split('-')[1]) if m.startswith('-') else int(m.split('-')[0])
        res = []
        for id_, (T, r) in LR.items():
            if id_ in used or abs(T - T0) < 1.6:
                continue
            for z in dict.fromkeys(x[0] for x in getrows(id_)):
                v = lrs(id_, z, m)
                if v < .6 or broken(id_, z, 'l' if keep == 'L' else 'r') < .6:
                    continue
                q = (a, sd[0], id_, z) if keep == 'L' else (id_, z, b, sd[1])
                for r_ in best(*q, 1):
                    n, mm = len(lines_of(q[0], q[1])), len(lines_of(q[2], q[3]))
                    ov = min(n, mm + r_[1]) - max(0, r_[1])
                    if ov < 4 or r_[3] < 3:
                        continue
                    res.append((r_[0] - .5 * r_[4] + min(v, 2.5), q, r_[1], round(v, 2), T))
        res.sort(key=lambda z: -z[0])
        return res

    # two forms
    idx = list(range(len(PP)))
    rng.shuffle(idx)
    H = [idx[:len(idx) // 2], idx[len(idx) // 2:]]
    forms = []
    for f in (0, 1):
        items = []
        for i in H[f]:
            a, b, sd, s, m = PP[i]
            items.append(dict(t='T', k=PP[i], a=(a, sd[0]), b=(b, sd[1]), s=s, m=m))
        oth = H[1 - f][:]
        rng.shuffle(oth)
        shifted = oth[:N_SHIFTED]
        for i in shifted:
            a, b, sd, s, m = PP[i]
            n, mm = len(lines_of(a, sd[0])), len(lines_of(b, sd[1]))
            c = [s + e for e in (-3, -2, -1, 1, 2, 3) if min(n, mm + s + e) - max(0, s + e) >= 3]
            if c:
                items.append(dict(t='S', k=PP[i], a=(a, sd[0]), b=(b, sd[1]), s=rng.choice(c), m=m))
        n_f = 0
        for i in oth[N_SHIFTED:]:
            if n_f == N_FOREIGN:
                break
            ks = ['L', 'R']
            rng.shuffle(ks)
            for keep in ks:
                C = [c for c in foreign(PP[i], keep) if (c[1][2] if keep == 'L' else c[1][0]) not in used]
                if C:
                    break
            if not C:
                print('no foreign partner for', PP[i][:2], file=sys.stderr)
                continue
            c = C[0]
            q = c[1]
            used.add(q[2] if keep == 'L' else q[0])
            items.append(dict(t='F', k=PP[i], a=(q[0], q[1]), b=(q[2], q[3]), s=c[2], m=PP[i][4]))
            n_f += 1
        forms.append(items)

    # true joins: the program cuts a dated tablet
    def good(id_, sd):
        L = lines_of(id_, sd)
        r = []
        for x in L:
            t = cl(x[1])
            r.append(len(x[2].split()) >= 16 and x[2].count('[') <= 2 and len(t) > 90 and len(re.findall(r'\[[^\]]{40,}\]', t)) == 0)
        b = 0
        s0 = 0
        k = 0
        for i, g in enumerate(r + [False]):
            if g:
                k += 1
            else:
                if k > b:
                    b = k
                    s0 = i - k
                k = 0
        return b, s0
    KK = []
    for id_ in LR:
        if id_ in used:
            continue
        for z in dict.fromkeys(x[0] for x in getrows(id_)):
            b, s0 = good(id_, z)
            if b >= 8:
                KK.append((id_, z, b, s0))
    rng.shuffle(KK)
    seen = set()
    K = []
    for k in KK:
        if k[0] not in seen and D[k[0]].get('P') is not None:
            seen.add(k[0])
            K.append(k)
        if len(K) == 2 * N_CUT:
            break

    def cut(id_, sd, b, s0):
        L = lines_of(id_, sd)[s0:s0 + min(b, 11)]
        f = rng.uniform(.38, .62)
        A_ = []
        B_ = []
        d = 0
        for x in L:
            d = max(-.08, min(.08, d + rng.uniform(-.04, .04)))
            g_ = f + d
            t = cl(x[1]).split()
            a = x[2].split()
            i = int(len(t) * g_)
            j = int(len(a) * g_)
            e1, e2 = rng.choice([0, 1, 1, 2]), rng.choice([0, 1, 1, 2])
            A_.append([x[0], ' '.join(t[:i - e1]) + ' […]', ' '.join(a[:j - e1]) + ' [...]', x[3]])
            B_.append([x[0], '[…] ' + ' '.join(t[i + e2:]), '[...] ' + ' '.join(a[j + e2:]), x[3]])
        return A_, B_
    for n, (id_, sd, b, s0) in enumerate(K):
        A_, B_ = cut(id_, sd, b, s0)
        o = D[id_]
        cs = [i for i, c in enumerate(o['ch']) if SN.get(c[0].split('|')[0].split()[0], 'f') == sd]
        m = int(o['P'][cs[0] if cs else 0].argmax())
        m += sum(x[3] for x in lines_of(id_, sd)[:s0])       # rulings before the cut window
        forms[n % 2].append(dict(t='K', k=(id_, id_, sd, 0, label(m)), A=A_, B=B_, s=0, m=label(m), a=(id_, sd), b=(id_, sd)))

    os.makedirs(out('blind'), exist_ok=True)
    key = {}
    for f in (0, 1):
        it = forms[f]
        rng.shuffle(it)
        text = []
        for n, x in enumerate(it, 1):
            LA = x.get('A') or lines_of(*x['a'])
            LB = x.get('B') or lines_of(*x['b'])
            t, rl = show(LA, LB, x['s'])
            M = LAB[x['m']]
            nb = sky_of_month(M)
            if rl:
                nb += '\n-- following month:\n' + sky_of_month(M + 1)
            text.append(f'######## PAIR {f + 1}-{n:02d}\n{t}\n[SKY of the assumed month] {nb}\n')
            key[f'{f + 1}-{n:02d}'] = dict(type=x['t'], based_on=x['k'], left=x['a'], right=x['b'], shift=x['s'], month=x['m'])
        open(out('blind', f'form{f + 1}.txt'), 'w', encoding='utf-8').write('\n'.join(text))
    json.dump(key, open(out('blind', 'KEY_sealed.json'), 'w'), ensure_ascii=False, indent=1)
    print('blind sheet written: forms of', [len(x) for x in forms], 'pairs; by type T/S/F/K =', [sum(y['type'] == t for y in key.values()) for t in 'TSFK'])


if __name__ == '__main__':
    main()
