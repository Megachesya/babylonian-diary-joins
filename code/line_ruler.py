# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
""""Line ruler": within a known month every line of a fragment gets a date (a preserved day
number, or the day on which the Moon stood by the named star); the lines of two fragments must
then interleave in time. Used by steps f and g. Only preserved text is read (no restorations).
"""
import re

import numpy as np

from common import records
from dating import A, NM, ang, ms, pdf_rel, star
from diary_parser import clean, parse

# month-end summary phrases (prices, river level, ...)
SUMM = re.compile(r'equivalent was|at that time|river level|that month|total: .* na|was the na|i heard')


def rows(id_):
    """-> [(side, [[line label, translation, translation without restorations, ATF] or 'RULE'])]"""
    d = records()[id_]
    S = []
    cur = None
    for l in d['atf'].split('\n'):
        if l.startswith('@'):
            w = l[1:].split()[0].rstrip('?!*') if len(l) > 1 else ''
            if w in ('obverse', 'reverse', 'fragment', 'surface', 'face', 'column'):
                nm = {'obverse': 'o', 'reverse': 'r'}.get(w, 'f')
                if w == 'column' and cur:
                    nm = cur[0]
                cur = (nm, [])
                S.append(cur)
            elif w in ('edge', 'top', 'bottom', 'left', 'right'):
                cur = ('e', [])
                S.append(cur)
            continue
        if cur is None:
            cur = ('f', [])
            S.append(cur)
        if l.startswith('$') and 'rul' in l:
            cur[1].append(['RULE', '', '', ''])
            continue
        m = re.match(r"^(?:[a-z]\+)?(\d+'*[a-z]?)\.\s(.*)$", l)
        if m:
            cur[1].append([m[1], '', '', m[2]])
            continue
        m = re.match(r'#tr\.en[^:]*: ?(.*)', l)
        if m and cur[1]:
            t = m[1]
            v = re.sub(r'\[[^\[\]]*\](?=\d)', '…~', t)
            v = re.sub(r'\[[^\[\]]*\]', ' … ', v)
            v = re.sub(r'\[[^\]]*$', ' … ', v)
            v = re.sub(r'^[^\[]*\](?=\d)', '…~', v)
            v = re.sub(r'^[^\[]*\]', ' … ', v)
            cur[1][-1][1] = t.replace('ϑ', 'θ')
            cur[1][-1][2] = v.replace('ϑ', 'θ')
    return [s for s in S if s[0] != 'e' and s[1]]


RW = {}


def getrows(id_):
    if id_ not in RW:
        RW[id_] = rows(id_)
    return RW[id_]


EVC = {}


def evline(t):
    """Entries and day numbers of one translated line."""
    if t not in EVC:
        c = parse('@obverse\n1. x\n#tr.en: ' + t)
        ev = []
        dd = []
        for x in c:
            for e in x['ev']:
                ev.append(e)
        txt = clean(t)
        for m in re.finditer(r'(night of the |around the |from the |until the |to the |the )?(?<![~≥+\d])(\d{1,2})(?:st|nd|rd|th)(\?)?', txt):
            p = (m[1] or '').strip()
            n = int(m[2])
            if p in ('from the', 'until the', 'to the', 'around the') or not 1 <= n <= 30:
                continue
            if re.search(r'first appearance on $|\d+ fingers; $', txt[max(0, m.start() - 25):m.start()]):
                continue
            dd.append((m.start(), n, bool(m[3])))
        EVC[t] = (ev, dd, bool(SUMM.search(txt)), txt)
    return EVC[t]


MOON = {}


def moonday(e, M):
    """Day of month M on which the Moon best fits the entry 'moon by star X'."""
    T = e['tgt']
    if T[0] != 'star':
        return None
    key = (T[1], T[2], e['rel'], e['am'], e['ex'], e['ey'], e.get('part'), M)
    if key in MOON:
        return MOON[key]
    ss = [star(x, T[2]) for x in T[1].split('/')]
    ss = [x for x in ss if x]
    r = None
    if ss:
        ii = ms[M] + np.arange(0, 30)
        hs = [int(e['part'])] if e.get('part') in (0, 1) else [0, 1]
        best = (0, None)
        for h in hs:
            q = np.zeros(30)
            for s in ss:
                q += pdf_rel(ang(A[ii, h, 1, 0] - s[0][ii]), A[ii, h, 1, 1] - s[1][ii], e, True)
            k = int(q.argmax())
            if q[k] > best[0]:
                best = (q[k], k + 1)
        lam = min(abs(float(ang(A[ms[M] + best[1] - 1, h, 1, 0] - s[0][ms[M] + best[1] - 1]))) for s in ss for h in hs) if best[1] else 99
        if best[1] and lam < 11:
            r = best[1]
    MOON[key] = r
    return r


PRICE = re.compile(r'equivalent was|at that time|river level|was the na|that month|barley|dates,|sesame|mustard|cress|\bwool|s[uū]t|p[aā]n\b')


def marks1(id_, side, M0, base):
    """Time marks (32 * month offset + day) for each line of one side; Q = internal agreement."""
    res = []
    Q = 0.
    for s in getrows(id_):
        if s[0] != side:
            continue
        off = base
        prev = 0
        insum = False
        L = []
        for lab, t, v, atf in s[1]:
            if lab == 'RULE':
                off += 1
                prev = 0
                insum = False
                if L:
                    L[-1]['rule'] = True
                continue
            mk = []
            if t.strip():
                ev, dd, summ, txt = evline(v)
                full = clean(t)
                night = 'night of the' in full or 'part of the night' in full or 'beginning of the night' in full or 'sunrise' in full
                pr = bool(PRICE.search(full))
                it = [(p, n, 'd') for p, n, q in dd if not q]
                for e in ev:
                    if e['k'] == 'rel' and e.get('body') == 'moon' and e['tgt'][0] == 'star':
                        n = moonday(e, max(0, min(M0 + off, NM - 1)))
                        if n:
                            if e['day'] is not None and not e['gap']:
                                Q -= min(abs(e['day'] - n), 4)
                            elif e['day'] is None:
                                it.append((e['pos'], n, 'm'))
                it.sort()
                if pr or (insum and not night):
                    cut = full.find('that month')
                    pre = [n for p, n, k in it if night and cut > 0 and (n >= prev - 1)][:3] if not insum else []
                    mk = [32 * off + n for n in pre] + [32 * off + 31]
                    insum = True
                else:
                    for p, n, k in it:
                        if (insum and n <= 12) or (n < prev - 9 and prev > 20 and n <= 8 and k == 'd'):
                            off += 1
                            prev = 0
                            insum = False
                        if n < prev - 1:
                            Q -= 1
                        mk.append(32 * off + n)
                        prev = max(prev, n) if n < prev + 12 else n
            L.append(dict(lab=lab, mk=mk, atf=atf, tr=t))
        res.append(L)
    return Q, res


MC = {}


def marks(id_, side, M0):
    """Marks relative to month M0; the side's first month is chosen among -1, 0, +1."""
    k = (id_, side, M0)
    if k not in MC:
        r = [(marks1(id_, side, M0, b), -abs(b), b) for b in (0, -1, 1)]
        MC[k] = max(r, key=lambda z: (z[0][0] + .8 * z[1]))[0][1]
    return MC[k]


# probability of the day difference between neighbouring lines of the two pieces
P1 = {-1: .05, 0: .27, 1: .27, 2: .16, 3: .09, 4: .05, 5: .02}


def llr(d):
    return np.log10(P1.get(int(round(d)), .004 if d < 0 else .006) / .035)


def shifts(LA, LB, dm, lo=None, hi=None):
    """LA left, LB right; dm = how many months later the right piece starts. Best line shifts."""
    n, m = len(LA), len(LB)
    R = []
    for s in range(-m + 3, n - 2):
        if lo is not None and not lo <= s <= hi:
            continue
        t = 0
        c = 0
        pv = None
        bad = 0
        for i in range(min(0, s), max(n, m + s)):
            for ow, L, j in ((0, LA, i), (1, LB, i - s)):
                if not 0 <= j < len(L):
                    continue
                if L[j]['mk']:
                    a = [x + (32 * dm if ow else 0) for x in L[j]['mk']]
                    if pv and pv[0] != ow and i - pv[2] <= 2:
                        d = a[0] - pv[1]
                        v = llr(d if d <= 5 or i - pv[2] < 2 else d - 1.5)
                        t += v
                        c += 1
                        bad += v < -.5
                    pv = (ow, a[-1], i)
        # month rulings must coincide
        ra = [i for i in range(n) if LA[i].get('rule')]
        rb = [j + s for j in range(m) if LB[j].get('rule')]
        for x in ra:
            if min(0 + s, 0) <= x < m + s and x >= s:
                t += .9 if any(abs(x - y) == 0 for y in rb) else (-.2 if any(abs(x - y) <= 1 for y in rb) else -1.)
        R.append((t, s, c, bad))
    R.sort(reverse=True)
    return R
