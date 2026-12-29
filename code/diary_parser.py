# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Turn the English translation lines (#tr.en) of a diary into a list of astronomical entries.

parse(atf) -> list of chunks: {'surf', 'sep', 'ev': [entries], 'mon': month number or None, 'days'}
A chunk is a stretch of text believed to belong to one month (surface change, ruling,
or a day number running backwards starts a new one). Restorations in [ ] are read as well;
this step dates a fragment, it does not score seams.
"""
import re

PL = {'moon': 1, 'mercury': 2, 'venus': 3, 'mars': 4, 'jupiter': 5, 'saturn': 6}
SG = ['aries', 'taurus', 'gemini', 'cancer', 'leo', 'virgo', 'libra', 'scorpius', 'sagittarius', 'capricorn', 'aquarius', 'pisces']
SGX = {'capricornus': 'capricorn', 'scorpio': 'scorpius', 'sagittarus': 'sagittarius'}
CON = {'piscium': 'Psc', 'arietis': 'Ari', 'tauri': 'Tau', 'geminorum': 'Gem', 'cancri': 'Cnc', 'leonis': 'Leo', 'virginis': 'Vir', 'librae': 'Lib', 'scorpii': 'Sco', 'ophiuchi': 'Oph', 'capricorni': 'Cap', 'aquarii': 'Aqr', 'sagittarii': 'Sgr'}
FR = {'½': .5, '⅓': 1 / 3, '⅔': 2 / 3, '⅚': 5 / 6, '¼': .25, '¾': .75, '⅙': 1 / 6, '5/6': 5 / 6, '1/2': .5, '2/3': 2 / 3, '1/3': 1 / 3}
ROM = {'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6, 'VII': 7, 'VIII': 8, 'IX': 9, 'X': 10, 'XI': 11, 'XII': 12}
NUM = r'(?:\d+(?: ?[½⅓⅔⅚¼¾⅙])?|[½⅓⅔⅚¼¾⅙])'
STAR = r'(?P<s>[α-ω](?:/[α-ω])?) (?P<c>' + '|'.join(CON) + ')'
BODY = r'(?P<b>moon|mercury|venus|mars|jupiter|saturn)'


def num(s):
    s = s.strip()
    v = 0
    for k, x in FR.items():
        if k in s and '/' not in k:
            v += x
            s = s.replace(k, '')
    s = s.strip()
    return v + (float(s) if s else 0)


def amount(t):
    """Distance in cubits at the end of a phrase, before the preposition; None = not readable."""
    m = re.search(r'(' + NUM + r')(?:\?)? cubits?(?: (?:and )?(' + NUM + r')(?:\?)? fingers?)?(?: to the [a-z]+)?\s*$', t)
    if m:
        return num(m[1]) + (num(m[2]) / 24 if m[2] else 0)
    m = re.search(r'(' + NUM + r')(?:\?)? fingers?\s*$', t)
    if m:
        return num(m[1]) / 24
    m = re.search(r'(' + NUM + r')(?:\?)?°\s*$', t)
    if m:
        return num(m[1]) / 2.2
    if re.search(r'a little\s*$', t):
        return .25
    return None


def clean(t):
    """Normalise a translation line: unify characters, drop brackets and editorial mark-up, lower case."""
    for a, b in (('ϑ', 'θ'), ('ϱ', 'ρ'), ('ϕ', 'φ'), ('ϵ', 'ε'), ('º', '°'), ('˚', '°'), ('´', "'"), ('’', "'"), ('′', "'"), (".'", "'")):
        t = t.replace(a, b)
    t = re.sub(r'\(?the 1st of which was identical with\)? the 30th\??( \(?of the preceding month\)?)?', 'the 1st', t)
    t = re.sub(r'the 1st \(?of which followed the 30th of the preceding month\)?', 'the 1st', t)
    t = re.sub(r'@(?:sup|sub|i|b)\{([^}]*)\}', lambda m: m[1], t)
    t = re.sub(r'@note\{.*?\}|\^[^\^]*\^', ' ', t)
    t = t.replace('’s', "'s").replace('...', '…').replace('⸢', '').replace('⸣', '')
    # incomplete number "1+[x" -> unknown
    t = re.sub(r'(\d+)\+ ?\[?(?:x|\.\.\.|…)\]?', r'≥\1', t)
    t = re.sub(r'\[?x ?\]? ?\+ ?\]?(\d+)', r'~\1', t)
    t = re.sub(r'[\[\]⟨⟩<>]', '', t)
    for a, b in (('5/6', '⅚'), ('1/2', '½'), ('2/3', '⅔'), ('1/3', '⅓'), ('1/4', '¼'), ('3/4', '¾'), ('1/6', '⅙')):
        t = re.sub(r'(?<![\d/])' + a + r'(?![\d/])', b, t)
    t = re.sub(r'\s+', ' ', t)
    return t.lower()


def parse(atf):
    ch = []
    cur = None
    surf = 'obverse'
    day = None

    def new(sep):
        nonlocal cur, day
        cur = dict(surf=surf, sep=sep, ev=[], mon=None, days=[])
        ch.append(cur)
        day = None
    new('start')
    order = 0
    lines = atf.split('\n')
    dpos = 0
    dline = -9
    for lineno, ln in enumerate(lines):
        if ln.startswith('@'):
            w = ln[1:].split()
            if w and re.match(r'(obverse|reverse|edge|top|bottom|left|right|column)', w[0]):
                if w[0] == 'column':
                    surf = surf.split('|')[0] + '|' + ' '.join(w[1:])
                else:
                    surf = w[0].rstrip('?!*')
                new('surface')
            continue
        if ln.startswith('$') and 'rul' in ln:
            new('rule')
            continue
        m = re.match(r'#tr\.en[^:]*: ?(.*)', ln)
        if not m:
            continue
        t = clean(m[1])
        if '…' not in t and t.count(' ') < 1:
            continue
        toks = []

        def _len(m):
            w = m[0]
            k = 30 if 'follow' in w else 29 if 'identical' in w else 0
            if k:
                toks.append((m.start(), 'len', dict(k='len', v=k, q='?' in w)))
            return re.sub(r'\d', '#', w)
        t = re.sub(r'(?:\(|, )?(?:the 1st )?\(?of which[^);]*preceding month\)?', _len, t)
        # months by name
        for m in re.finditer(r'\bmonth (i{1,3}|iv|v|vi{1,3}|ix|x|xi|xii)(₂|2|b)?\b', t):
            toks.append((m.start(), 'mon', (ROM[m[1].upper()], bool(m[2]))))
        for m in re.finditer(r'(night of the |around the |the |from the |until the |to the )?(?<![~≥+\d])(\d{1,2})(?:st|nd|rd|th)(\?)?', t):
            p = m[1] or ''
            toks.append((m.start(), 'day', (int(m[2]), 'night' in p, 'around' in p, p.strip())))
        for m in re.finditer(r'(first part of the night|beginning of the night|last part of the night|middle part of the night|middle of the night|before sunrise|after sunset)', t):
            toks.append((m.start(), 'part', {'f': 0, 'b': 0, 'l': 1, 'm': .5, 'a': 0}[m[1][0]] if m[1] != 'before sunrise' else 1))
        # position relative to a star or planet
        for m in re.finditer(r'(in front of|behind|above|below|balanced with|to the east of|to the west of)\s*(?:the (?:bright|southern|northern|rear|front) star of )?(?:' + STAR + r'|(?P<p2>mercury|venus|mars|jupiter|saturn))', t):
            back = t[max(0, m.start() - 110):m.start()]
            seg = re.split(r'[.;:]|\bnight of\b|\bpart of the night\b|\bbeginning of the night\b', back)[-1]
            am = amount(seg)
            bs = [(x.end(), x[1]) for x in re.finditer(BODY, seg)]
            body = bs[-1][1] if bs else None
            q = '?' in t[m.start():m.end() + 1]
            tgt = ('star', m['s'], CON[m['c']]) if m['s'] else ('pl', m['p2'])
            # qualification after the star name
            aft = re.split(r'[.;:]|\bnight of\b|\bpart of the night\b', t[m.end():m.end() + 150])[0]
            ex = ey = None
            sm = re.search(r'the (moon) (?:having|being)', aft)
            if body is None and sm:
                body = 'moon'
            for a in re.finditer(r'(' + NUM + r'|a little)\??( cubits?| fingers?)?(?: (' + NUM + r')\??( fingers?))? ?(?:passed )?(back to the west|to the east|high to the north|low to the south)', aft):
                v = .3 if a[1] == 'a little' else (num(a[1]) / (24 if a[2] and 'finger' in a[2] else 1) + (num(a[3]) / 24 if a[3] else 0))
                k = a[5]
                if k == 'back to the west':
                    ex = -v
                elif k == 'to the east':
                    ex = v
                elif k.startswith('high'):
                    ey = v
                else:
                    ey = -v
            toks.append((m.start(), 'rel', dict(k='rel', body=body, rel=m[1], tgt=tgt, am=am, ex=ex, ey=ey, q=q)))
        # planets in zodiacal signs
        for m in re.finditer(r'\b(?:in|reached) (?:the (?:beginning|end|middle) of )?(' + '|'.join(SG + list(SGX)) + r')\b(\?)?', t):
            sgn = SG.index(SGX.get(m[1], m[1]))
            w = re.search(r'(beginning|end|middle) of $', t[:m.start(1)])
            back = t[max(0, m.start() - 120):m.start()]
            seg = re.split(r'[.;]', back)[-1]
            seg = re.split(r'\bin (?:the \w+ of )?(?:' + '|'.join(SG) + r')\b', seg)[-1]
            seg = re.split('…', seg)[-1]
            bs = [x[1] for x in re.finditer(BODY, seg)]
            if not bs:
                continue
            ph = re.search(r'(first appearance|last appearance|acronychal rising|rising to daylight|opposition|stationary|stationariness)(?: in the (east|west))?', seg)
            if ph:
                bs = bs[-1:]
            if ph and bs == ['moon']:
                continue
            for b in bs:
                toks.append((m.start(), 'sgn', dict(k='sgn', body=b, sg=sgn, zp=w[1] if w else None, ph=(ph[1], ph[2]) if ph else None, q=bool(m[2]) or '?' in seg[-25:])))
        for m in re.finditer(BODY.replace('moon|', '') + r"'s? (first appearance|last appearance|acronychal rising|rising to daylight)(?: in the (east|west))?(?! in the (?:east|west))(.{0,40})", t):
            if re.match(r'.{0,12}(?:in|reached) (?:the \w+ of )?(?:' + '|'.join(SG) + ')', m[4]):
                continue
            toks.append((m.start(), 'pha', dict(k='pha', body=m[1], ph=(m[2], m[3]), q='?' in m[0])))
        for m in re.finditer(BODY.replace('moon|', '') + r" was stationary(?: in the (east|west))?", t):
            if 'in ' in t[m.end():m.end() + 6] and re.match(r' in (?:' + '|'.join(SG) + ')', t[m.end():]):
                continue
            toks.append((m.start(), 'pha', dict(k='pha', body=m[1], ph=('stationary', m[2]), q=False)))
        # the "lunar six" time intervals
        for m in re.finditer(r"(sunset to moonset|moonset to sunrise|sunrise to moonset|moonrise to sunset|sunset to moonrise|moonrise to sunrise)[:,]? ?(?:it was )?(\d+(?: ?[½⅓⅔⅚¼¾⅙])?)(\+)?(°)?(?: ?(\d+)')?(\?)?", t):
            v = num(m[2]) + (float(m[5]) / 60 if m[5] else 0)
            if m[3] or v > 32:
                continue
            toks.append((m.start(), 'six', dict(k='six', w=m[1], v=v, q=bool(m[6]))))
        for m in re.finditer(r'(solstice|equinox)', t):
            toks.append((m.start(), 'sun', dict(k='sun', w=m[1])))
        if 'equivalent' in t or 'at that time' in t or 'river level' in t or 'that month' in t:
            cur['summary'] = True
        part = None
        for pos, k, v in sorted(toks, key=lambda x: x[0]):
            if k == 'mon':
                if cur['mon'] is None:
                    cur['mon'] = v
                continue
            if k == 'day':
                n, ni, ar, p = v
                if not 1 <= n <= 30:
                    continue
                if p in ('from the', 'until the', 'to the'):
                    continue
                if day is not None and n < day - 1 and not ar:
                    # a new month without a ruling
                    if n <= 6 and day >= 20:
                        new('wrap')
                    elif n < day - 3:
                        new('jump')
                day = n
                part = None
                cur['days'].append((order, n))
                aro = ar
                nig = ni
                dpos = pos
                dline = lineno
                continue
            if k == 'part':
                part = v
                continue
            order += 1
            e = dict(v)
            e['day'] = day
            e['part'] = part
            e['ord'] = order
            e['pos'] = pos
            e['sum'] = bool(cur.get('summary'))
            e['txt'] = t[max(0, pos - 60):pos + 70]
            e['gap'] = (dline != lineno) or ('…' in t[dpos:pos]) if day is not None else True
            if day is not None:
                e['ar'] = aro
            if k == 'six' and day is not None and nig and e['w'] == 'moonrise to sunset' and day > 1:
                e['day'] = day - 1
            if k == 'len':
                e['day'] = 1
                e['gap'] = False
            cur['ev'].append(e)
        order += 1
    # entries without a day number: the next known day of the same chunk
    for c in ch:
        for e in c['ev']:
            nx = [n for o, n in c['days'] if o >= e['ord']]
            e['next'] = nx[0] if nx else None
    return [c for c in ch if c['ev'] or c['mon']]
