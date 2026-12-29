"""Turn the line readings into a placement of each fragment -> figures/joins/placements.csv.

Height   : the numbered lines of the two fragments that the join puts on one level.
Scale    : museum ruler; if the line spacing at the break differs by more than 3 %, one
           photograph is rescaled by that ratio (this ASSUMES the join; it is not evidence for it).
Sideways : the right piece is moved left until its outline touches the outline of the left piece
           (or a distance set by the lost signs, where the table says so).
Back     : by its own lines where both pieces have them; otherwise the front turned over
           (top <-> bottom), as a Babylonian tablet is turned.
"""
import re, sys
from common import *

W = 60  # working pixels per cm

# no, date, [left .. right], front views, back views,
# front line pairs [(left index, right index, first left, first right, how many)], ruling pairs, back line pairs,
# photograph to rescale, sideways override (cm to add to the contact position), remark
J = [
 (1, "Oct-Nov 374 BC", ["BM 36622", "BM 36684"], (1, 1), (2, 2), [("9'", "1'", 9)], [], [("1'", "5'", 9)], "BM 36622", 0,
  "Ruler scale of the BM 36622 photograph makes the tablet 17 % larger than the museum catalogue (8.8 against 7.5 cm; thickness 3.7 against 3.0 cm)."),
 (2, "Oct-Nov 192 BC", ["BM 40096", "BM 35042"], (1, 1), (2, 2), [("1", "1", 15)], [], [("1", "1", 10)], "BM 35042", 0, ""),
 (3, "Oct-Nov 188 BC", ["VAT 1777", "BM 34711"], (0, 1), (0, 2), [("1'", "8", 10)], [("R7'", "R14")], [], None, 0,
  "No photograph of VAT 1777. Placed with an outline after the 1886 sketch, 4 cm high (outline not included). At exactly 4 cm the outline runs over BM 34711 by up to about 0.5 cm; it was not reshaped."),
 (4, "Oct-Nov 376 BC", ["BM 45673", "BM 46068", "BM 42803"], (1, 1, 1), (2, 2, 2), [("6'", "1'", 5)], [("R6'", "R1'")], [], None, 0,
  "Middle to right piece: by the month ruling only (eBL has no edition of BM 42803+42974, so its lines are not numbered here). Only one inscribed side survives."),
 (5, "Apr-May 112 BC", ["BM 34096", "BM 46148"], (1, 1), (2, 2), [("1", "1", 14)], [], [], None, None,
  "The surface between the pieces is lost; the distance follows the number of missing signs (7.3-8.0 cm from the reviewer's common point)."),
 (6, "Apr-May 157 BC", ["BM 36724", "BM 36993"], (2, 1), (1, 2), [("13'", "1'", 9), ("22'", "10'", 2)], [("R21'", "R9'")], [], "BM 36993", 0, ""),
 (7, "Dec 83 - Jan 82 BC", ["BM 45656", "BM 35062"], (1, 1), (2, 2), [("11'", "1'", 7)], [], [], None, 0, ""),
 (8, "Nov 301 BC", ["BM 42128", "BM 41497"], (1, 1), (2, 2), [("1'", "9'", 8)], [], [], None, None,
  "BM 41497 has a lower ledge of clay that must pass under BM 42128; possible only if BM 42128 is a thin flake there (its thickness is not recorded)."),
 (9, "Feb-Mar 379 BC", ["BM 46009", "BM 34870"], (1, 2), (2, 1), [("2'", "2'", 9), ("12'", "12'", 2)], [], [], None, 0,
  "Upper photograph view of BM 46009 is its published reverse. Its other side is destroyed."),
 (10, "Feb 249 BC", ["BM 46030", "BM 35307"], (0, 1), (0, 2), [("3'", "1'", 14)], [("R3'", "R1'")], [], None, 0,
  "eBL has no photograph of BM 46030 (24 Dec 2026): a blank frame of the catalogue size (13.0 x 11.0 cm) stands in its place. To be replaced when a photograph is available."),
 (11, "Sept 322 BC", ["BM 34093", "BM 32775"], (2, 1), (1, 2), [("15'", "3'", 8)], [("R14'", "R2'")], [], "BM 32775", 0, ""),
 (12, "Aug 325 BC", ["BM 35771", "BM 34794"], (1, 1), (2, 2), [("2'", "16", 7)], [], [], "BM 35771", 0,
  "The upper photograph view of both pieces is the published reverse. Does not fit exactly: the top of BM 35771 overlaps the broken slope of BM 34794 by up to about 0.5 cm."),
 (13, "front Nov 271, back Mar 270 BC", ["BM 32490", "BM 32330"], (1, 2), (2, 1), [("11", "1'", 10)], [], [("1'", "5'", 11)], None, 0,
  "The upper photograph view of BM 32330 is its published reverse. Does not fit: front line 19 of BM 32490 already names alpha Librae, while the right end of the same line still has alpha Virginis; lines 17-20 are badly damaged and should be re-read and re-counted."),
 (14, "front May-June, back June-July 123 BC", ["BM 45645", "BM 45798"], (1, 1), (2, 2), [("3'", "2'", 9)], [], [("3'", "2'", 9)], "BM 45798", 0,
  "Which piece stood on the left is not settled."),
 (15, "Apr 97 BC", ["BM 32890", "BM 41973"], (1, 1), (2, 2), [("1'", "1'", 11)], [], [], None, 0, ""),
 (16, "July-Aug 109 BC", ["BM 35841", "BM 34892"], (1, 2), (2, 1), [("1'", "4'", 8)], [], [], "BM 35841", 0,
  "The BM 35841 photograph is an older two-view template."),
 (17, "Jan-Feb 222 BC", ["BM 46193", "BM 40106"], (1, 1), (2, 2), [("1'", "3'", 9)], [("R3'", "R5'")], [], None, 0,
  "The upper photograph view of BM 40106 is its published reverse."),
 (18, "Oct 285 BC", ["BM 35645", "BM 45927"], (1, 1), (2, 2), [("1'", "2'", 12)], [], [], None, 0,
  "The left edge of BM 35645 falls within 0.4 cm of the line of the left edge of BM 46260, already joined below it."),
 (19, "Apr 126 BC", ["BM 46154", "BM 45708"], (1, 1), (2, 2), [("1'", "1", 7)], [], [], "BM 46154", 0, ""),
 (20, "Aug 124 BC", ["BM 45813", "BM 35751"], (1, 1), (2, 2), [("4'", "1'", 8)], [], [], "BM 45813", 0,
  "Ruler scale of the BM 45813 photograph makes the tablet about 30 % larger than the museum catalogue (10.8 x 6.2 against 8.3 x 4.5 cm)."),
 (21, "front Apr, back Sept 103 BC", ["BM 45947", "BM 35598"], (2, 1), (1, 2), [("2'", "1'", 10)], [], [("2'", "6'", 8)], "BM 35598", 0,
  "The upper photograph view of BM 45947 is its published reverse."),
 (22, "Feb-Mar 193 BC", ["BM 35331", "BM 35344"], (2, 1), (1, 2), [("1'", "5'", 9)], [], [], "BM 35344", 0, ""),
 (23, "front Apr-May 173 BC, back autumn", ["BM 45988", "BM 35416"], (1, 1), (2, 2), [("4'", "3'", 12), ("16'", "15'", 1)], [("R15'", "R14'")], [("4'", "12'", 9)], "BM 35416", 0, ""),
 (24, "Sept 130 BC", ["BM 36616", "BM 36883"], (1, 1), (2, 2), [("1'", "1'", 12)], [], [], None, 0, ""),
 (25, "Nov 184 BC", ["BM 35054", "BM 35276"], (2, 1), (1, 2), [("2'", "2'", 4)], [("R1'", "R1'")], [], "BM 35276", 0,
  "The lower photograph view of BM 35054 is its published obverse."),
]

FR = {r["fragment"]: r for r in read("fragments.csv")}
LINES, ROT, SIDE = {}, {}, {}
for r in read("line_positions.csv"):
    k = (r["fragment"], int(r["view"]))
    LINES.setdefault(k, {})[r["line"]] = float(r["y_cm"])
    ROT[k], SIDE[k] = float(r["rotation_deg"]), r["published_side"]


def step(label, i):
    n, p = re.match(r"(\d+)('?)", label).groups()
    return f"{int(n) + i}{p}"


def pairs(L, R, spec, rules):
    out = []
    for a, b, n in spec:
        for i in range(n):
            p, q = step(a, i), step(b, i)
            if p in LINES[L] and q in LINES[R]:
                out.append((p, q, LINES[L][p], LINES[R][q]))
    return out + [(p, q, LINES[L][p], LINES[R][q]) for p, q in rules if p in LINES[L] and q in LINES[R]]


CACHE = {}
def outline(k, view, rot):
    """Left and right edge of the clay on every row, and the vertical extent (cm in the crop frame)."""
    if (k, view, rot) not in CACHE:
        _, m = cut_face(FR[k], view, rot, W)
        rows = np.where(m.any(1))[0]
        lo = np.full(m.shape[0], np.nan); hi = lo.copy()
        lo[rows] = m[rows].argmax(1) / W - MARGIN
        hi[rows] = (m.shape[1] - 1 - m[rows][:, ::-1].argmax(1)) / W - MARGIN
        CACHE[k, view, rot] = (lo, hi, rows[0] / W - MARGIN, rows[-1] / W - MARGIN)
    return CACHE[k, view, rot]


def contact(A, sA, yA, B, sB, yB, trim=2):
    """Smallest x of B (crop frame) so that B lies to the right of A; also the gap statistics."""
    g = []
    for y in np.arange(-30, 40, .02):
        i, j = round(((y - yA) / sA + MARGIN) * W), round(((y - yB) / sB + MARGIN) * W)
        if 0 <= i < len(A[1]) and 0 <= j < len(B[0]) and not np.isnan(A[1][i]) and not np.isnan(B[0][j]):
            g.append(sA * A[1][i] - sB * B[0][j])
    if len(g) < 10:
        return None, None
    g = np.array(g); x = float(np.percentile(g, 100 - trim))
    return x, (len(g) * .02, float(np.median(x - g)), float(np.percentile(x - g, 90)))


COLS = ["join_no", "date", "side", "fragment", "position", "photo_view", "published_side", "rotation_deg", "ruler_px_per_cm", "scale_factor", "effective_px_per_cm",
        "x_cm", "y_cm", "lines_level", "line_pairs", "line_residual_rms_cm", "line_spacing_ratio_left_to_right", "reviewer_spacing_ratio", "gap_median_cm", "gap_90pct_cm", "break_length_cm",
        "vertical_basis", "sideways_basis", "reliability", "front_back_disagreement_cm", "photo_source", "corrections", "remark"]


def main():
    rows, log = [], []
    for no, date, P, FV, BV, fs, fr, bs, fix, xadd, remark in J:
        real = [k for k in P if FV[P.index(k)]]
        view = {("front", k): v for k, v in zip(P, FV)} | {("back", k): v for k, v in zip(P, BV)}
        rot = {}
        for k in real:
            f, b = (k, view["front", k]), (k, view["back", k])
            rot["front", k] = ROT.get(f, 0.)
            rot["back", k] = ROT[b] if (b in ROT and bs) else -rot["front", k]
        L = P[0]
        scale = {k: 1. for k in P}; pos = {("front", L): (0., 0.), ("back", L): (0., 0.)}
        info = {}
        if len(real) >= 2:
            R = P[1]
            pf = pairs((L, view["front", L]), (R, view["front", R]), fs, fr)
            pb = pairs((L, view["back", L]), (R, view["back", R]), bs, []) if bs else []
            ks = []
            for p in (pf, pb):
                if len(p) >= 4:
                    y, z = np.array([q[2] for q in p]), np.array([q[3] for q in p])
                    ks.append((np.polyfit(z, y, 1)[0], len(p)))
            ratio = sum(k * n for k, n in ks) / sum(n for _, n in ks)
            if fix and abs(ratio - 1) > .03:
                scale[fix] = round(1 / ratio if fix == L else ratio, 3)
            for side, p in (("front", pf), ("back", pb)):
                if not p:
                    continue
                d = np.array([scale[L] * q[2] - scale[R] * q[3] for q in p])
                info[side] = dict(dy=float(d.mean()), rms=float(d.std()), n=len(p), p=p, ks=ks)
            info["ratio"] = ratio
        # vertical and sideways positions, piece by piece from the left
        chain = [(P[i], P[i + 1]) for i in range(len(P) - 1)]
        rel = {}
        for a, b in chain:
            for side in ("front", "back"):
                if a not in real:
                    continue
                A, B = outline(a, view[side, a], rot[side, a]), outline(b, view[side, b], rot[side, b])
                sa, sb = scale[a], scale[b]
                if (a, b) == (P[0], P[1]) and side in info:
                    dy, basis = info[side]["dy"], f"by text: {info[side]['n']} line levels"
                elif side == "front":                       # third piece of join 4
                    dy = LINES[a, view[side, a]]["R1'"] * sa - LINES[b, view[side, b]]["R"] * sb
                    basis = "by the month ruling"
                else:                                       # turn the front over
                    Af, Bf = outline(a, view["front", a], rot["front", a]), outline(b, view["front", b], rot["front", b])
                    d = (sb * (Bf[2] + Bf[3]) / 2 + rel[a, b, "front"][1]) - sa * (Af[2] + Af[3]) / 2
                    dy = -d + sa * (A[2] + A[3]) / 2 - sb * (B[2] + B[3]) / 2
                    basis = "front turned over (no line pairs on this side)"
                x, gap = contact(A, sa, 0, B, sb, dy)
                mism = ""
                if side == "back" and "back" in info and (a, b) == (P[0], P[1]):
                    Af, Bf = outline(a, view["front", a], rot["front", a]), outline(b, view["front", b], rot["front", b])
                    d = (sb * (Bf[2] + Bf[3]) / 2 + rel[a, b, "front"][1]) - sa * (Af[2] + Af[3]) / 2
                    mism = round(dy - (-d + sa * (A[2] + A[3]) / 2 - sb * (B[2] + B[3]) / 2), 2)
                rel[a, b, side] = [x, dy, basis, gap, mism]
            if a in real:
                xf, xb = rel[a, b, "front"][0], rel[a, b, "back"][0]
                log.append(f"{no:2d} {a}|{b} scale {scale[a]:.3f}/{scale[b]:.3f} ratio {info.get('ratio', 0):.3f} {[round(float(k[0]), 3) for k in info['front']['ks']] if 'front' in info else ''} "
                           f"front x {xf:.2f} y {rel[a, b, 'front'][1]:.2f} rms {info['front']['rms'] if 'front' in info else 0:.2f} gap {[round(v, 2) for v in rel[a, b, 'front'][3]]} | "
                           f"back x {xb if xb is None else round(xb, 2)} y {rel[a, b, 'back'][1]:.2f} {rel[a, b, 'back'][2][:9]} rms {info['back']['rms'] if 'back' in info else 0:.2f} mismatch {rel[a, b, 'back'][4]}")
        yield no, date, P, view, rot, scale, rel, info, remark, xadd, real, log[-(len(P) - 1):]


# Sideways positions not taken from the outlines (front side, cm in the frame of the left piece) and why;
# which piece lies on top on the front (on the back the order is reversed).
SIDEWAYS = {
 (4, "BM 45673", "BM 46068"): (5.62, "R", "by the number of missing signs in four lines (reviewer)"),
 (4, "BM 46068", "BM 42803"): (2.93, "L", "by the number of missing signs in four lines (reviewer); bare clay of BM 42803 passes under BM 46068"),
 (5, "BM 34096", "BM 46148"): (10.49, "R", "by the number of missing signs (reviewer); approximate"),
 (6, "BM 36724", "BM 36993"): (14.30, "R", "written edges meet (cut signs in lines 16', 18', 19'); BM 36993 is a thin shell lying over the bare edge of BM 36724"),
 (8, "BM 42128", "BM 41497"): (1.35, "L", "written edges meet (cut sign in line 5'/13'); the lower ledge of BM 41497 passes under BM 42128"),
 (11, "BM 34093", "BM 32775"): (11.75, "R", "written edges meet (cut sign in line 17'/5'); BM 32775 is a flake about 1.1 cm thick lying on the bare core of BM 34093"),
 (12, "BM 35771", "BM 34794"): (.15, "L", "written edges meet (cut sign in line 5'/19); BM 35771 overlaps the broken lower slope of the upper left part of BM 34794 by up to about 0.5 cm"),
 (13, "BM 32490", "BM 32330"): (11.35, "R", "written edges meet (cut sign on the back, line 6'/10'); one corner of the two photographs overlaps by a few mm"),
 (15, "BM 32890", "BM 41973"): (9.50, "R", "written edges meet (cut sign in line 9'); BM 41973 is a flake about 1.7 cm thick lying over the bare edge of BM 32890"),
 (19, "BM 46154", "BM 45708"): (-3.45, "L", "written edges meet (cut signs in lines 3 and 5); BM 46154 stands in the notch above the lower left part of BM 45708"),
 (25, "BM 35054", "BM 35276"): (3.45, "R", "written edges meet (cut sign in line 2'); bare clay of BM 35054 passes under BM 35276"),
}
RELIABILITY = {
 1: "good: text on both sides and outline agree; depends on the scale correction of BM 36622", 2: "good: text on both sides and outline agree",
 3: "approximate: sketch, not a photograph", 4: "good: text and month ruling", 5: "line levels good; sideways approximate (surface lost between the pieces)",
 6: "good: text, month ruling and written edge", 7: "good: text and outline", 8: "good on the surface; the lower ledge must be checked on the clay",
 9: "good: text and outline", 10: "placeholder, not a placement", 11: "good for the line levels and written edge; scale uncertain (8 % by hand, 2 % by the reviewer)",
 12: "fair: text and written edge; overlap of broken slopes not explained; scale uncertain (4 % by hand, 1 % by the reviewer)", 13: "fair: back agrees; one front line does not fit; small overlap at one corner",
 14: "fair: text on both sides; left/right order of the pieces not settled", 15: "good: text and written edge", 16: "good: text and parallel written edges; scale by line spacing",
 17: "good: text and month ruling", 18: "fair: text only; the outline does not decide", 19: "fair: text and parallel written edges; scale uncertain (15 % by hand, 6 % by the reviewer)",
 20: "fair: text; surface lost near the break; scale by line spacing", 21: "fair: front and back differ by about one line",
 22: "fair: text and month ruling; 1-2 cm of surface lost; scale uncertain (9 % by hand, 2 % by the reviewer)", 23: "fair: text on both sides; back badly worn",
 24: "line levels good; sideways approximate", 25: "fair: only four full lines; scale uncertain (14 % by hand, 2 % by the reviewer)"}


# Line spacing (cm) measured by the reviewer with another program, each fragment on its own, ruler scale: left, right
SPACING = {9: (.398, .401), 11: (.46, .472), 12: (.456, .451), 13: (.474, .476), 14: (.483, .429), 15: (.46, .43), 16: (.412, .362), 17: (.448, .447),
           18: (.487, .477), 19: (.379, .405), 20: (.507, .451), 21: (.547, .468), 22: (.406, .415), 23: (.429, .464), 24: (.518, .529), 25: (.523, .51)}


def tables():
    rows = []
    for no, date, P, view, rot, scale, rel, info, remark, xadd, real, log in main():
        base = dict(join_no=f"{no:02d}", date=date, remark=remark, reliability=RELIABILITY[no])
        src = lambda k: FR[k]["photo_url"]
        for side in ("front", "back"):
            x = y = 0.
            for i, k in enumerate(P):
                r = dict(base, side=side, fragment=k, position=i + 1)
                if k in real:
                    v = view[side, k]
                    pub = SIDE.get((k, v)) or {"obverse": "reverse", "reverse": "obverse", "fragment": "other side"}[SIDE[k, view["front", k]]]
                    r.update(photo_view=v, published_side=pub, rotation_deg=rot[side, k], ruler_px_per_cm=FR[k]["ruler_px_per_cm"], scale_factor=f"{scale[k]:.3f}",
                             effective_px_per_cm=f"{float(FR[k]['ruler_px_per_cm']) / scale[k]:.1f}", photo_source=src(k),
                             corrections="" if scale[k] == 1 else f"shown at {scale[k] * 100:.0f} % of ruler scale so that its line spacing equals its neighbour's (this assumes the join)")
                else:
                    r.update(photo_source="none", corrections="outline drawn, no photograph")
                if i == 0:
                    r.update(x_cm="0.00", y_cm="0.00", vertical_basis="reference", sideways_basis="reference")
                    top = ""
                elif P[i - 1] in real:
                    a = P[i - 1]
                    xc, dy, basis, gap, mism = rel[a, k, side]
                    key = (no, a, k)
                    how = "outlines touch"
                    if key in SIDEWAYS:
                        xf, top, how = SIDEWAYS[key]
                        if side == "front":
                            xc = xf
                        else:                                   # rigid turn: keep the distance between the middles of the two views
                            mid = lambda n, s: (int(FR[n][f"view{view[s, n]}_box"].split()[2]) - int(FR[n][f"view{view[s, n]}_box"].split()[0])) / float(FR[n]["ruler_px_per_cm"]) / 2 + PAD
                            xc = xf + scale[k] * mid(k, "front") - scale[a] * mid(a, "front") + scale[a] * mid(a, "back") - scale[k] * mid(k, "back")
                            how = "front turned over"
                    x, y = x + xc, y + dy
                    r.update(x_cm=f"{x:.2f}", y_cm=f"{y:.2f}", vertical_basis=basis, sideways_basis=how, front_back_disagreement_cm=mism,
                             gap_median_cm=f"{gap[1]:.2f}" if key not in SIDEWAYS else "", gap_90pct_cm=f"{gap[2]:.2f}" if key not in SIDEWAYS else "", break_length_cm=f"{gap[0]:.1f}")
                    if side in info and i == 1:
                        p = info[side]["p"]
                        r.update(lines_level="; ".join(f"{q[0]}={q[1]}" for q in p), line_pairs=len(p), line_residual_rms_cm=f"{info[side]['rms']:.2f}",
                                 line_spacing_ratio_left_to_right=f"{info['ratio']:.3f}",
                                 reviewer_spacing_ratio=f"{SPACING[no][0] / SPACING[no][1]:.3f}" if no in SPACING else "")
                else:
                    r.update(x_cm="0.00", y_cm="0.00", vertical_basis="reference (left piece is drawn)", sideways_basis="reference")
                    if side == "front":
                        sp = next(j for j in J if j[0] == no)[5]
                        r["lines_level"] = "; ".join(f"{step(a, n)}={step(b, n)}" for a, b, m in sp for n in range(m))
                r["on_top"] = {"": "", "L": P[i - 1], "R": k}[top] if i and P[i - 1] in real and (no, P[i - 1], k) in SIDEWAYS else ""
                if r["on_top"] and side == "back":
                    r["on_top"] = k if r["on_top"] != k else P[i - 1]
                rows.append(r)
        for l in log:
            print(l, flush=True)
    write("placements.csv", rows, COLS[:-3] + ["on_top"] + COLS[-3:])


if __name__ == "__main__":
    tables()
