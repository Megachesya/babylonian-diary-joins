# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Split eBL ATF transliteration into signs. Signs restored by editors inside [ ] are marked
as not visible and are never used for seam scoring."""
import re

INT = re.compile(r'^\d+$')
UN = {'ME', 'ŠU₂', 'na', 'KUR', 'GE₆'}


def signs(line):
    """-> list of (sign, visible)"""
    s = line
    s = re.sub(r'@sup\{[^}]*\}', '', s)
    s = re.sub(r'\(\$_+\$\)', ' ', s)
    s = s.replace('°\\°', ' ')
    res = []
    br = False
    cur = ''
    vis = False

    def flush():
        nonlocal cur, vis
        t = cur.strip('#?!*.:,()<>/\\ ')
        t = re.sub(r'[#?!*<>()°\\]', '', t)
        if t and t not in ('...', '…'):
            res.append((t, vis))
        elif t in ('...', '…'):
            res.append(('…', False))
        cur = ''
        vis = False
    i = 0
    while i < len(s):
        c = s[i]
        if c == '[':
            br = True
        elif c == ']':
            br = False
        elif c in ' ':
            flush()
        elif c in '-{}' or (c == '.' and not (cur[-1:].isdigit() and s[i + 1:i + 2].isdigit()) and s[i:i + 3] != '...' and not cur.endswith('.') and cur not in ('',)):
            flush()
        else:
            cur += c
            if not br:
                vis = True
        i += 1
    flush()
    return res


def norm(t):
    if t in ('x', 'X', 'n', 'N', '…'):
        return '?'
    if INT.match(t):
        return 'NUM'
    if re.match(r'^\d+\.\d+$', t):
        return 'NUM'
    if t in ('½', '⅔', '⅓', '⅚', '¼', '¾'):
        return 'FR'
    if re.match(r'^(\d+)?\+?(x|n|N)?\+?(\d+)?$', t):
        return 'NUM'
    return t


def blocks(atf):
    """[(side 'o'/'r'/'f', [(line label, text), ...])]; edges are skipped."""
    B = []
    cur = None
    for l in atf.split('\n'):
        if l.startswith('@'):
            h = l.split()[0].strip('@?!*')
            if h in ('obverse', 'reverse', 'fragment', 'face', 'column', 'surface'):
                nm = 'o' if h == 'obverse' else 'r' if h == 'reverse' else (cur[0] if h == 'column' and cur else 'f')
                cur = (nm, [])
                B.append(cur)
            else:
                cur = ('e', [])
                B.append(cur)
        else:
            m = re.match(r"^(?:[a-z]\+)?(\d+)('*)[a-z]?\.\s(.*)$", l)
            if m:
                if cur is None:
                    cur = ('f', [])
                    B.append(cur)
                cur[1].append((m.group(1) + m.group(2), m.group(3)))
    return [b for b in B if b[0] != 'e' and b[1]]


def days(S):
    """Preserved day numbers with their position in the line."""
    r = []
    n = len(S)
    for i, (t, v) in enumerate(S):
        if not (v and INT.match(t) and 1 <= int(t) <= 30):
            continue
        d = int(t)
        p = S[i - 1] if i else ('', True)
        q = S[i + 1] if i + 1 < n else ('', True)
        q2 = S[i + 2] if i + 2 < n else ('', True)
        if p[0] == 'GE₆' and p[1]:
            r.append((i, d))
            continue
        if p[0] in ('in', 'KI') or p[0] == 'ITU':
            continue

        def num(z):
            return re.match(r'^\d+(\.\d+)?$', z)
        if q[1] and q2[1] and num(q[0]) and q2[0] in UN:
            r.append((i, d))
            continue
        if r and r[-1][0] == i - 1 and r[-1][1] == d:
            r.append((i, d))
            continue
        if q[1] and q[0] in ('dele', 'GENNA', 'DIR') or (q[1] and q[0] == 'GU₄'):
            r.append((i, d))
            continue
    return r


def load(recs):
    """All surfaces of all records as lists of sign lines."""
    F = []
    for k, o in recs.items():
        if not o['atf'].strip():
            continue
        for bi, (nm, L) in enumerate(blocks(o['atf'])):
            LL = []
            for lab, txt in L:
                S = signs(txt)
                LL.append(dict(lab=lab, S=S, sb=txt.lstrip().startswith('['), eb=txt.rstrip().endswith(']')))
            F.append(dict(k=k, side=nm, b=bi, L=LL))
    return F

