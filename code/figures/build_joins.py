"""Draw the montages of the proposed joins from placements.csv, fragments.csv and line_positions.csv.

python build_joins.py            all joins
python build_joins.py 9 23       only these

For each join: NN_left_right_joined.jpg and NN_left_right_exploded.jpg (pieces drawn 1.5 cm apart).
"""
import re, sys
from PIL import ImageDraw, ImageFont, ImageFilter
from common import *

GAP = 1.5
NAMES = {"BM 42803": "BM 42803+42974", "BM 36622": "BM 36622+"}
C_L, C_R, C_M = (120, 215, 255), (255, 214, 110), (170, 235, 170)
WHITE, GREY = (242, 240, 235), (178, 176, 170)
FR = {r["fragment"]: r for r in read("fragments.csv")}
LINES = {}
for r in read("line_positions.csv"):
    LINES.setdefault((r["fragment"], r["view"]), {})[r["line"]] = float(r["y_cm"])


def font(z, bold=False):
    for d in ("/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu", "."):
        p = f"{d}/DejaVuSans{'-Bold' if bold else ''}.ttf"
        if os.path.exists(p):
            return ImageFont.truetype(p, z)
    return ImageFont.load_default(z)


def dashed(d, pts, fill, width, dash=14):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        n = max(1, int(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5 / dash))
        for i in range(n):
            a, b = i / n, (i + .6) / n
            d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=fill, width=width)


def panel(rows, gap, T, names=True):
    """One side of the tablet. Returns the picture."""
    no, side = rows[0]["join_no"], rows[0]["side"]
    pieces, n = [], len(rows)
    for i, r in enumerate(rows):
        p = dict(r=r, x=float(r["x_cm"]) + gap * i, y=float(r["y_cm"]), col=(C_L, C_R)[i] if n == 2 else (C_L, C_M, C_R)[i])
        if r["photo_view"]:
            s = float(r["scale_factor"])
            im, m = cut_face(FR[r["fragment"]], r["photo_view"], float(r["rotation_deg"]), T * s)
            im = Image.eval(im, lambda u: min(255, int(u * 1.25)))
            e = nd.binary_erosion(m, iterations=1)
            ys, xs = np.where(e)
            p.update(s=s, im=im, m=Image.fromarray((e * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.8)), mask=e,
                     x0=p["x"] - MARGIN * s, y0=p["y"] - MARGIN * s)
            p["box"] = (p["x0"] + xs.min() / T, p["y0"] + ys.min() / T, p["x0"] + xs.max() / T, p["y0"] + ys.max() / T)
        else:                                                   # BM 46030: frame of the catalogue size
            q = [(-10.95 - gap, -.95), (.05 - gap, -.95), (.05 - gap, 12.05), (-10.95 - gap, 12.05)]
            if side == "back":
                q = [(x, 6.2 - y) for x, y in q]
            p.update(poly=q, box=(-10.95 - gap, min(b for _, b in q), .05 - gap, max(b for _, b in q)))
        pieces.append(p)
    if not rows[0]["photo_view"]:                               # the drawn left piece moves, the photograph stays
        pieces[1]["x"] -= gap; pieces[1]["x0"] -= gap; b = pieces[1]["box"]; pieces[1]["box"] = (b[0] - gap, b[1], b[2] - gap, b[3])
    X0, Y0 = min(p["box"][0] for p in pieces), min(p["box"][1] for p in pieces)
    X1, Y1 = max(p["box"][2] for p in pieces), max(p["box"][3] for p in pieces)
    ML, MT, MB = 1.25, 1.0, .35
    W, H = int((X1 - X0 + 2 * ML) * T), int((Y1 - Y0 + MT + MB) * T)
    cx, cy = (lambda x: (x - X0 + ML) * T), (lambda y: (y - Y0 + MT) * T)
    C = Image.new("RGB", (W, H))
    order = list(range(n))
    for i in range(1, n):                                       # a piece named in on_top is pasted later
        if rows[i]["on_top"] == rows[i - 1]["fragment"]:
            order.remove(i); order.insert(order.index(i - 1), i)
    if not rows[0]["photo_view"]:
        order = [1, 0]
    z = max(13, int(.17 * T), int(T * (X1 - X0 + 2 * ML) / 95))
    for i in order:
        p = pieces[i]
        if "im" in p:
            C.paste(p["im"], (round(cx(p["x0"])), round(cy(p["y0"]))), p["m"])
        else:
            q = [(cx(a), cy(b)) for a, b in p["poly"]]
            ov = Image.new("RGBA", C.size, (0, 0, 0, 0))
            ImageDraw.Draw(ov).polygon(q, fill=(120, 190, 255, 60))
            C = Image.alpha_composite(C.convert("RGBA"), ov).convert("RGB")
            dashed(ImageDraw.Draw(C), q, C_L, max(2, T // 50))
    d = ImageDraw.Draw(C)
    if rows[0]["fragment"] == "BM 46030":
        q = pieces[0]["box"]
        d.multiline_text((cx((q[0] + q[2]) / 2), cy((q[1] + q[3]) / 2)), "BM 46030\nno photograph in eBL\n(24 December 2026)\n\nframe of the catalogue size,\n13.0 x 11.0 cm", font=font(int(z * 1.5)), fill=C_L, anchor="mm", align="center", spacing=z // 2)
    levels = [tuple(t.split("=")) for t in rows[1]["lines_level"].split("; ")] if rows[1]["lines_level"] else []
    A, B = pieces[0], pieces[1]
    ya = LINES.get((rows[0]["fragment"], rows[0]["photo_view"]), {})
    yb = LINES.get((rows[1]["fragment"], rows[1]["photo_view"]), {})
    f = font(z, True)

    def edge(p, y, right):                                      # clay edge of a photographed piece at height y (cm)
        j = int(round((y - p["y0"]) * T))
        w = np.where(p["mask"][j])[0] if 0 <= j < p["mask"].shape[0] else []
        return None if len(w) == 0 else p["x0"] + (w[-1] if right else w[0]) / T

    last = {}
    outer = pieces[-1]
    for a, b in levels:
        hb = B["y"] + B["s"] * yb[b]
        ha = A["y"] + A["s"] * ya[a] if "s" in A else hb
        # numbers at the outer margins, with a thin line to the clay
        for tag, h, p, right, col in ((a, ha, A, False, A["col"]), (b, hb, B, True, B["col"])):
            if tag[0] == "R":
                continue
            Y = cy(h)
            if Y - last.get(right, -99) < z * .8:
                continue
            last[right] = Y
            if right:
                x_lab = cx(X1) + .55 * T
                d.text((x_lab, Y), tag, font=f, fill=col, anchor="lm")
                e = edge(p, h, True)
                if e is not None and p is outer:
                    d.line([(cx(e) + .08 * T, Y), (x_lab - .1 * T, Y)], fill=tuple(c // 2 for c in col), width=max(1, T // 110))
            else:
                x_lab = cx(X0) - .55 * T
                d.text((x_lab, Y), tag, font=f, fill=col, anchor="rm")
                e = edge(p, h, False) if "im" in p else min(u for u, _ in p["poly"])
                if e is not None:
                    d.line([(x_lab + .1 * T, Y), (cx(e) - .08 * T, Y)], fill=tuple(c // 2 for c in col), width=max(1, T // 110))
        # across the gap of the exploded view: left line -> right line
        if gap and "im" in A:
            e1, e2 = edge(A, ha, True), edge(B, hb, False)
            if e1 is not None and e2 is not None and e2 > e1:
                d.line([(cx(e1) + 2, cy(ha)), (cx(e2) - 2, cy(hb))], fill=(150, 150, 150) if tag[0] != "R" else WHITE, width=max(1, T // 90))
        elif gap:
            e2 = edge(B, hb, False)
            if e2 is not None:
                q = [u for u, v in A["poly"]]
                d.line([(cx(min(max(q) + .1, e2 - .1)), cy(hb)), (cx(e2) - 2, cy(hb))], fill=(150, 150, 150), width=max(1, T // 90))
    # fragment numbers above each piece
    used = []
    for p in pieces if names else []:
        r = p["r"]
        t = NAMES.get(r["fragment"], r["fragment"]) + ("" if r["photo_view"] else " (no photograph)")
        sub = (r["published_side"] or "outline only") + (f", {round(float(r['scale_factor']) * 100)} % of ruler scale" if r["scale_factor"] and float(r["scale_factor"]) != 1 else "")
        fb, fs = font(int(z * 1.35), True), font(int(z * .92))
        wd = max(d.textlength(t, font=fb), d.textlength(sub, font=fs))
        x = max(4, min(W - wd - 4, (cx(p["box"][0]) + cx(p["box"][2])) / 2 - wd / 2))
        if used and x < used[-1] + .3 * T:
            x = used[-1] + .3 * T
        if x + wd > W - 2:                                      # not enough room: widen the canvas
            C2 = Image.new("RGB", (int(x + wd + 10), H)); C2.paste(C, (0, 0)); C, W = C2, C2.size[0]; d = ImageDraw.Draw(C)
        used.append(x + wd)
        d.text((x, .10 * T), t, font=fb, fill=p["col"])
        d.text((x, .10 * T + z * 1.65), sub, font=fs, fill=p["col"])
    return C


def wrap(d, text, f, width):
    out, cur = [], ""
    for w in text.split():
        if d.textlength((cur + " " + w).strip(), font=f) > width:
            out.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    return out + [cur]


def figure(no, rows, gap):
    front, back = [r for r in rows if r["side"] == "front"], [r for r in rows if r["side"] == "back"]
    target = 2600 if not gap else 1900
    probe = {k: panel(v, gap, 20).size for k, v in (("f", front), ("b", back))}
    stack = max(probe["f"][0], probe["b"][0]) >= .95 * probe["f"][1]
    w20 = max(probe["f"][0], probe["b"][0]) if stack else probe["f"][0] + probe["b"][0]
    h20 = probe["f"][1] + probe["b"][1] if stack else max(probe["f"][1], probe["b"][1])
    T = int(min(20 * target / w20, 20 * target * 1.25 / h20, 230))
    F, B = panel(front, gap, T), panel(back, gap, T)
    pad, z = 30, max(20, int(target / 105))
    W = max(1500 if not gap else 1300, (max(F.size[0], B.size[0]) if stack else F.size[0] + B.size[0] + 20) + 2 * pad)
    names = [r["fragment"] for r in front]
    title = f"Proposed join {no}: " + " \u2016 ".join(NAMES.get(n, n) for n in names)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    ft, fs, fi = font(int(z * 1.6), True), font(z), font(int(z * .86))
    while tmp.textlength(title, font=ft) > W - 2 * pad:
        ft = font(ft.size - 2, True)
    r1 = front[1]
    lv = [t.split("=") for t in r1["lines_level"].split("; ") if t and t[0] != "R"]
    lev = f"Front: lines {lv[0][0]}\u2013{lv[-1][0]} of {names[0]} level with lines {lv[0][1]}\u2013{lv[-1][1]} of {names[1]}." if lv else ""
    bl = [t.split("=") for t in back[1]["lines_level"].split("; ") if t]
    lev += (f" Back: lines {bl[0][0]}\u2013{bl[-1][0]} level with {bl[0][1]}\u2013{bl[-1][1]}." if bl else " Back: the front turned over; no lines to compare on that side.")
    corr = "; ".join(f"{r['fragment']} {r['corrections']}" for r in front if r["corrections"])
    foot = ["Montage from museum photographs; the fragments have not been physically joined." + (f" Pieces drawn {GAP:g} cm further apart than in the joined view; grey lines link the lines that belong together." if gap else "")]
    foot += [lev + (f" {corr}." if corr else ""), f"Placement: {r1['reliability']}." + (f" {r1['remark']}" if r1["remark"] else "")]
    foot += ["Photographs: \u00a9 The Trustees of the British Museum, via eBL (www.ebl.lmu.de), CC BY-NC-SA 4.0; modified (background removed, scaled, rotated, brightened). Scale bar: museum ruler."]
    L = []
    for i, t in enumerate(foot):
        L += [(x, fs if i == 0 else fi, WHITE if i == 0 else GREY) for x in wrap(tmp, t, fs if i == 0 else fi, W - 2 * pad)]
    top = int(z * 4.4)
    body = F.size[1] + B.size[1] + int(z * 3.2) if stack else max(F.size[1], B.size[1]) + int(z * 1.6)
    H = top + body + int(z * 3.4) + int(sum(f.size * 1.35 for _, f, _ in L)) + pad
    C = Image.new("RGB", (W, H)); d = ImageDraw.Draw(C)
    d.text((pad, pad * .6), title, font=ft, fill=WHITE)
    d.text((pad, pad * .6 + z * 2.1), f"Babylonian astronomical diary, {r1['date']}" + ("  \u2013  exploded view" if gap else "  \u2013  joined view"), font=fs, fill=GREY)
    y = top
    if stack:
        for t, P in (("FRONT", F), ("BACK", B)):
            d.text((pad, y), t, font=font(z, True), fill=GREY); y += int(z * 1.5)
            C.paste(P, ((W - P.size[0]) // 2, y)); y += P.size[1]
    else:
        x = (W - F.size[0] - B.size[0] - 20) // 2
        for t, P in (("FRONT", F), ("BACK", B)):
            d.text((x + 10, y), t, font=font(z, True), fill=GREY); C.paste(P, (x, y + int(z * 1.5))); x += P.size[0] + 20
        y += int(z * 1.5) + max(F.size[1], B.size[1])
    y += int(z * .6)
    n = 5
    for i in range(n):
        d.rectangle([pad + i * T, y, pad + (i + 1) * T, y + z * .45], fill=WHITE if i % 2 == 0 else (110, 110, 110), outline=WHITE)
    d.text((pad + n * T + 12, y + z * .22), "5 cm", font=fs, fill=WHITE, anchor="lm")
    y += int(z * 1.6)
    for t, f, c in L:
        d.text((pad, y), t, font=f, fill=c); y += int(f.size * 1.35)
    C = C.crop((0, 0, W, min(H, y + pad)))
    name = f"{no}_{'_'.join(re.sub(' ', '', n) for n in names)}_{'exploded' if gap else 'joined'}.jpg"
    os.makedirs(OUT, exist_ok=True)
    C.save(os.path.join(OUT, name), quality=77 if not gap else 73, optimize=True, dpi=(300, 300))
    print(name, C.size, f"{T} px/cm", os.path.getsize(os.path.join(OUT, name)) // 1024, "KB", flush=True)


if __name__ == "__main__":
    want = {f"{int(a):02d}" for a in sys.argv[1:]}
    joins = {}
    for r in read("placements.csv"):
        if r["join_no"] != "03":                                # join 3 (VAT 1777): no photograph; the outline is not included, see the note in figures/joins
            joins.setdefault(r["join_no"], []).append(r)
    for no, rows in joins.items():
        if not want or no in want:
            figure(no, rows, 0)
            figure(no, rows, GAP)
