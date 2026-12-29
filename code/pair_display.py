# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Uniform text view of a pair of pieces and of the computed sky of a month (blind sheet)."""
import re

from dating import A, NM, OFF, ang, label, ms, star
from line_ruler import getrows

LAB = {label(m): m for m in range(NM)}
# Normal Stars used in the diaries
NS = [('β', 'Psc'), ('η', 'Psc'), ('β', 'Ari'), ('α', 'Ari'), ('η', 'Tau'), ('α', 'Tau'), ('β', 'Tau'), ('ζ', 'Tau'), ('η', 'Gem'), ('μ', 'Gem'), ('γ', 'Gem'), ('α', 'Gem'), ('β', 'Gem'), ('η', 'Cnc'), ('θ', 'Cnc'), ('γ', 'Cnc'), ('δ', 'Cnc'), ('ε', 'Leo'), ('α', 'Leo'), ('ρ', 'Leo'), ('θ', 'Leo'), ('β', 'Vir'), ('γ', 'Vir'), ('α', 'Vir'), ('α', 'Lib'), ('β', 'Lib'), ('δ', 'Sco'), ('β', 'Sco'), ('α', 'Sco'), ('θ', 'Oph'), ('β', 'Cap'), ('γ', 'Cap'), ('δ', 'Cap')]
SIGNS = 'Ari Tau Gem Cnc Leo Vir Lib Sco Sgr Cap Aqr Psc'.split()
PLANETS = [('Merc', 2), ('Ven', 3), ('Mars', 4), ('Jup', 5), ('Sat', 6)]
CUBIT = 2.2


def near(i, h, p, k=1):
    lo, la = A[i, h, p, 0], A[i, h, p, 1]
    r = []
    for n in NS:
        s = star(*n)
        dx = float(ang(lo - s[0][i])) / CUBIT
        dy = float(la - s[1][i]) / CUBIT
        r.append((abs(dx) + .35 * abs(dy), n[0] + n[1], dx, dy))
    r.sort()
    return ' '.join(f'{n}{dx:+.1f}/{dy:+.1f}' for _, n, dx, dy in r[:k])


def sky_of_month(M):
    i0 = ms[M]
    L = ms[M + 1] - ms[M]
    o = [f'{L} days; Moon: evening | morning (x: cubits behind(+)/in front of(-) the star, y: above(+)/below(-))']
    row = [f'{d + 1}: {near(i0 + d, 0, 1)} | {near(i0 + d, 1, 1)}' for d in range(L)]
    for k in range(0, L, 3):
        o.append('  '.join(row[k:k + 3]))
    for n, p in PLANETS:
        z = []
        for d in (0, 7, 14, 21, L - 1):
            i = i0 + d
            e = float(ang(A[i, 0, p, 0] - A[i, 0, 0, 0]))
            sg = ((A[i, 0, p, 0] + OFF[i, 0]) % 360)
            z.append(f'{d + 1}:{SIGNS[int(sg // 30)]}{sg % 30:.0f}° {near(i, 1 if e < 0 else 0, p)} elong{e:+.0f}')
        o.append(n + ' ' + '; '.join(z))
    return '\n'.join(o)


def lines_of(id_, sd):
    """[[label, translation, ATF, ruling below]] of one side."""
    z = [x for x in getrows(id_) if x[0] == sd]
    o = []
    for x in (z[0][1] if z else []):
        if x[0] == 'RULE':
            if o:
                o[-1][3] = True
        else:
            o.append([x[0], x[1], x[3], False])
    return o


def cl(t):
    return re.sub(r'\s+', ' ', re.sub(r'@(?:sup|sub|i|b|akk)\{([^}]*)\}', r'\1', re.sub(r'@note\{.*?\}', '', t))).strip()


def tail(t, n):
    t = cl(t)
    return t if len(t) <= n + 90 else t[:80] + ' ~~ ' + t[-n:]


def head(t, n):
    t = cl(t)
    return t if len(t) <= n + 90 else t[:n] + ' ~~ ' + t[-80:]


def show(LA, LB, s, maxr=13, wide=170, aw=46):
    """The overlapping lines: translation left || right, transliteration at the break below."""
    n, m = len(LA), len(LB)
    lo, hi = max(0, s), min(n, m + s)

    def ok(t):
        return len(re.sub(r'\[[^\]]*\]|[….\s\[\]]', '', cl(t))) > 5
    if hi - lo > maxr:
        best = max(range(lo, hi - maxr + 1), key=lambda a: (sum(ok(LA[i][1]) and ok(LB[i - s][1]) for i in range(a, a + maxr)), -a))
        lo, hi = best, best + maxr
    o = []
    rl = False
    if lo - 1 >= 0 and lo - 1 - s < 0 and LA[lo - 1][3]:
        o.append('(ruling on the left above the first line)')
    for k, i in enumerate(range(lo, hi)):
        a = LA[i]
        b = LB[i - s]
        o.append(f'{k + 1}. {tail(a[1], wide)}  ‖  {head(b[1], wide)}')
        o.append(f'     ⟦{a[2][-aw:]} ‖ {b[2][:aw]}⟧' + ('  === ruling left' if a[3] else '') + ('  === ruling right' if b[3] else ''))
        rl |= a[3] or b[3]
    return '\n'.join(o), rl
