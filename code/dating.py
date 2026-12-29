# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Likelihood of diary entries for every lunar month in the sky table.

Importing this module loads output/sky.npz (step a) and data/corpus/bright_stars.dat.
"""
import os
import warnings

os.environ.setdefault('OMP_NUM_THREADS', '1')
import erfa
import numpy as np
import swisseph as swe

from common import STARS, out
from diary_parser import PL

warnings.filterwarnings("ignore")

z = np.load(out('sky.npz'))
A = z['A']
S = z['S']
ms = z['ms'][:, 0].astype(int)
J0 = int(z['J0'])
N = len(A)
ms = ms[(ms > 5) & (ms < N - 420)]          # first day of every usable month
NM = len(ms)                                # number of candidate months
YR = -4712 + (J0 + np.arange(N) - 0) / 365.25    # astronomical (Julian) year
mY = YR[ms]


def ang(x):
    return (x + 180) % 360 - 180


SUN = A[:, :, 0, 0]
OFF = (3.08 - 1.3825 * YR / 100)[:, None]     # tropical -> Babylonian sidereal zodiac
# --- Normal Stars (Bright Star Catalogue, with proper motion and precession)
GR = dict(zip('αβγδεζηθικλμνξοπρστυφχψω', 'Alp Bet Gam Del Eps Zet Eta The Iot Kap Lam Mu Nu Xi Omi Pi Rho Sig Tau Ups Phi Chi Psi Ome'.split()))
BS = {}
for l in open(STARS, encoding='latin1'):
    if l.startswith('#'):
        continue
    g = l[7:10].strip()
    c = l[11:14].strip()
    if not g or not l[75:77].strip():
        continue
    ra = (float(l[75:77]) + float(l[77:79]) / 60 + float(l[79:83]) / 3600) * 15
    de = (float(l[84:86]) + float(l[86:88]) / 60 + float(l[88:90]) / 3600) * (-1 if l[83] == '-' else 1)
    mag = float(l[102:107] or 9)
    if (g, c) not in BS or mag < BS[(g, c)][2]:
        BS[(g, c)] = (ra, de, mag, float(l[148:154] or 0), float(l[154:160] or 0))
yg = np.arange(-730, -29, 10.0)
SC = {}


def star(g, c):
    """(longitude[day], latitude[day]) of star g (Greek letter) in constellation c."""
    k = (GR[g], c)
    if k in SC:
        return SC[k]
    if k not in BS:
        SC[k] = None
        return None
    ra, de, _, pa, pd = BS[k]
    lo = []
    la = []
    for y in yg:
        dt = y - 2000
        r = np.radians(ra + pa * dt / 3600 / np.cos(np.radians(de)))
        d = np.radians(de + pd * dt / 3600)
        v = np.array([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)])
        w = erfa.ltecm(y) @ v
        lo.append(np.degrees(np.arctan2(w[1], w[0])))
        la.append(np.degrees(np.arcsin(w[2])))
    lo = np.degrees(np.unwrap(np.radians(lo)))
    SC[k] = (np.interp(YR, yg, lo) % 360, np.interp(YR, yg, la))
    return SC[k]


# --- the "lunar six"
FI = np.radians(32.55)


def eq(lo, la, y):
    e = np.radians(23.4393 - 0.0130 * (y - 2000) / 100)
    lo = np.radians(lo)
    la = np.radians(la)
    ra = np.arctan2(np.sin(lo) * np.cos(e) - np.tan(la) * np.sin(e), np.cos(lo))
    de = np.arcsin(np.sin(la) * np.cos(e) + np.cos(la) * np.sin(e) * np.sin(lo))
    return np.degrees(ra), np.degrees(de)


def H0(de, h=-0.83):
    d = np.radians(de)
    return np.degrees(np.arccos(np.clip((np.sin(np.radians(h)) - np.sin(FI) * np.sin(d)) / (np.cos(FI) * np.cos(d)), -1, 1)))


def six():
    res = {}
    for t, dt in ((0, -1.2 / 24), (1, 1.2 / 24)):
        ms_ = A[:, t, 1]
        mo = ms_[:, 0] + ms_[:, 2] * dt
        su = SUN[:, t] + A[:, t, 0, 2] * dt
        rm, dm = eq(mo, ms_[:, 1], YR)
        rs, ds = eq(su, 0 * su, YR)
        hs = H0(ds) * (1 if t == 0 else -1)      # hour angle of the Sun at sunset / sunrise
        hm = ang(hs + rs - rm)
        k = 0.965
        res[t] = (ang(H0(dm) - hm) / k, ang(-H0(dm) - hm) / k)
    return res


X6 = six()
six_val = {
    'sunset to moonset': X6[0][0], 'sunset to moonrise': X6[0][1],
    'moonset to sunrise': -X6[1][0], 'sunrise to moonset': X6[1][0], 'moonrise to sunrise': -X6[1][1],
    'moonrise to sunset': -np.r_[X6[0][1][1:], 0]}


def g(x, m, s):
    return np.exp(-.5 * ((x - m) / s) ** 2) / s


def box(x, a, b, s):
    return 1 / (1 + np.exp(-(x - a) / s * 1.7)) / (1 + np.exp((x - b) / s * 1.7)) / (b - a)


CUB = 2.2       # one cubit in degrees


def pdf_rel(dl, db, e, moon):
    """Density of "body N cubits in front of / behind / above / below" given the computed offsets."""
    s0 = 1.1 if moon else .9
    r = e['rel']
    am = e['am']
    ex = e['ex']
    ey = e['ey']
    if r in ('to the east of',):
        r = 'behind'
    if r in ('to the west of',):
        r = 'in front of'
    if r in ('in front of', 'behind'):
        sg = -1 if r == 'in front of' else 1
        p = g(dl, sg * am * CUB, s0 + .12 * am * CUB) if am is not None else box(sg * dl, 0, 11, .8)
        p = p * (g(db, ey * CUB, 1.3) if ey is not None else g(db, 0, 4.0))
    elif r in ('above', 'below'):
        sg = 1 if r == 'above' else -1
        p = g(db, sg * am * CUB, s0 + .12 * am * CUB) if am is not None else box(sg * db, 0, 8, .6)
        p = p * (g(dl, ex * CUB, 1.4) if ex is not None else g(dl, 0, 2.6))
    else:
        return None
    return p


def SGN(e):
    return (A[:, :, PL[e['body']], 0] + OFF) % 360


def phase(b, ph):
    p = PL[b]
    e = ang(A[:, 1 if ph[1] == 'east' else 0, p, 0] - A[:, 1 if ph[1] == 'east' else 0, 0, 0])
    v = A[:, 0, p, 2] - A[:, 0, 0, 2]
    grow = np.sign(e) * v > 0
    a = np.abs(e)
    if ph[0] in ('first appearance', 'last appearance'):
        first = ph[0][0] == 'f'
        if p in (2, 3):
            lo, hi = {2: (8, 19), 3: (5, 13)}[p]
            w = box(a, lo, hi, 1.2) * (hi - lo) * (grow if first else ~grow)
            if ph[1] == 'east':
                w = w * (e < 0)
            elif ph[1] == 'west':
                w = w * (e > 0)
        else:
            lo, hi = {4: (9, 26), 5: (8, 17), 6: (9, 19)}[p]
            w = box(a, lo, hi, 1.5) * (hi - lo) * ((e < 0) if first else (e > 0))
    elif ph[0].startswith('station'):
        th = {2: .35, 3: .2, 4: .12, 5: .035, 6: .02}[p]
        w = np.exp(-.5 * (A[:, 0, p, 2] / th) ** 2)
        if ph[1] == 'east':
            w = w * (e < 0)
        if ph[1] == 'west':
            w = w * (e > 0)
    else:
        w = box(a, 167, 181, 2) * 14 if p > 3 else np.ones(N)
    return w


def nightly(e):
    """Likelihood of one entry for every night: array [N], or None if the entry cannot be tested."""
    k = e['k']
    t = e.get('part')
    if k == 'rel':
        if e['rel'] == 'balanced with':
            return None
        bods = [(e['body'], 1.)] if e['body'] else [('moon', .6), ('mercury', .08), ('venus', .08), ('mars', .08), ('jupiter', .08), ('saturn', .08)]
        res = np.zeros(N)
        T = e['tgt']
        for b, w in bods:
            p = PL[b]
            if T[0] == 'pl' and T[1] == b:
                continue
            tt = [t] if t in (0, 1) else [0, 1]
            q = np.zeros(N)
            for h in tt:
                lo, la = A[:, h, p, 0], A[:, h, p, 1]
                if T[0] == 'star':
                    ss = [star(x, T[2]) for x in T[1].split('/')]
                    ss = [x for x in ss if x]
                    if not ss:
                        return None
                else:
                    ss = [(A[:, h, PL[T[1]], 0], A[:, h, PL[T[1]], 1])]
                for s in ss:
                    q += pdf_rel(ang(lo - s[0]), la - s[1], e, p == 1) / len(ss) / len(tt)
            res += w * q
        return res
    if k == 'sgn':
        x = SGN(e)[:, 0]
        a = 30 * e['sg']
        d = ang(x - a - 15) + 15
        w = box(d, *{None: (0, 30), 'beginning': (0, 10), 'middle': (9, 21), 'end': (20, 30)}[e['zp']], 1.5 if e['zp'] is None else 2.5)
        if e['ph']:
            w = w * phase(e['body'], e['ph'])
        return w
    if k == 'pha':
        return phase(e['body'], e['ph'])
    if k == 'six':
        return g(six_val[e['w']], e['v'], 1.3)
    if k == 'len':
        return LEN30 if e['v'] == 30 else 1 - LEN30
    if k == 'sun':
        l = SUN[:, 0]
        d = np.minimum(np.abs(ang(l - (90 if e['w'] == 'solstice' else 0))), np.abs(ang(l - (270 if e['w'] == 'solstice' else 180))))
        return g(d, 0, 2.5)


def days(e):
    """Candidate day numbers of an entry and their weights."""
    if e['k'] == 'len':
        return [1], [1.]
    d = e['day']
    nx = e.get('next')
    if d is not None and not e.get('gap', True):
        return ([d], [1.]) if e['k'] in ('rel', 'six') else ([max(1, d - 1), d, min(30, d + 1)], [.25, .5, .25])
    if e.get('sum') and e['k'] == 'sgn' and not e.get('ph'):
        r = range(1, 31, 3)
    else:
        a = d if d is not None else (max(1, nx - 7) if nx else 1)
        b = nx if nx else (min(30, d + 7) if d is not None else 30)
        if b < a:
            b = min(30, a + 3)
        r = range(a, b + 1)
    r = list(r)
    return r, [1 / len(r)] * len(r)


sunstart = SUN[ms, 0]
LEN30 = np.full(N, .5)
_d = np.diff(ms)
LEN30[ms[1:]] = np.where(_d >= 30, .82, .18)


def mon_like(m):
    n, inter = m
    exp = (sunstart / 29.6)
    d = ang((exp - (n - 1) - (1 if inter else 0) - .45) * 360 / 12.16) / 29.6
    return np.exp(-.5 * (d / .55) ** 2)


CAP = 5.5
SHIFT = [(-1, .12), (0, .76), (1, .12)]     # the computed month may start a day early or late
# month offset between consecutive chunks, by the kind of separator
OFFP = {'rule': {0: .1, 1: .9}, 'wrap': {1: 1.}, 'jump': {0: .3, 1: .5, 2: .2}, 'surface': {0: .25, 1: .25, 2: .12, 3: .1, 4: .1, 5: .1, 6: .05, 7: .03}}


def chunk(c):
    """(log likelihood for every month [NM], number of entries used) for one chunk."""
    tot = [np.full(NM, np.log(p)) for _, p in SHIFT]
    n = 0
    for e in c['ev']:
        L = nightly(e)
        if L is None:
            continue
        ds, ws = days(e)
        if (e.get('body') == 'moon' or e['k'] == 'six') and len(ds) > 9:
            continue
        eps = .4 if e.get('q') else .07       # probability that the entry is misread
        vals = []
        for (s, _) in SHIFT:
            v = np.zeros(NM)
            for d, w in zip(ds, ws):
                v += w * L[ms + d - 1 + s]
            vals.append(v)
        B = vals[1].mean()
        if B <= 0:
            continue
        for j in range(3):
            tot[j] += np.minimum(np.log((1 - eps) * vals[j] / B + eps), CAP)
        n += 1
    r = np.logaddexp.reduce(tot, axis=0)
    if c['mon']:
        m = mon_like(c['mon'])
        r = r + np.log(m / m.mean() * .95 + .05)
    return r, n


def label(M):
    """Julian date of the first day of month index M, e.g. '-102-04-12' (astronomical year)."""
    jd = J0 + ms[M]
    y, m, d, _ = swe.revjul(jd, swe.JUL_CAL)
    return f'{y:+d}-{m:02d}-{d:02d}'
