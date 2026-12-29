"""Overview of all joined views (front side only) -> contact_sheet.jpg."""
from build_joins import *

if __name__ == "__main__":
    joins = {}
    for r in read("placements.csv"):
        if r["side"] == "front":
            joins.setdefault(r["join_no"], []).append(r)
    n, cw, ch, head = 5, 760, 640, 74
    rows = -(-len(joins) // n)
    Z = Image.new("RGB", (n * cw, rows * (ch + head) + 190), (0, 0, 0))
    d = ImageDraw.Draw(Z)
    d.text((24, 16), "25 proposed joins of Babylonian astronomical diaries (front side of each montage)", font=font(44, True), fill=WHITE)
    for i, (no, r) in enumerate(joins.items()):
        size = panel(r, 0, 20).size
        T = int(20 * min((cw - 30) / size[0], (ch - 10) / size[1]))
        P = panel(r, 0, T, names=False)
        P = P.crop((0, int(.8 * T), P.size[0], P.size[1]))          # names are printed above
        P.thumbnail((cw - 30, ch - 10))
        x, y = i % n * cw, 100 + i // n * (ch + head)
        names = " \u2016 ".join(NAMES.get(k["fragment"], k["fragment"]) for k in r)
        d.text((x + 16, y + 6), f"{no}  {names}", font=font(25 if len(r) == 2 else 20, True), fill=C_R)
        d.text((x + 16, y + 40), r[0]["date"], font=font(21), fill=GREY)
        Z.paste(P, (x + (cw - P.size[0]) // 2, y + head + (ch - P.size[1]) // 2))
    d.text((24, Z.size[1] - 74), "Montages from museum photographs; the fragments have not been physically joined. Not to a common scale. Join 3 (VAT 1777) is not shown; BM 46030: no photograph in eBL.", font=font(25), fill=WHITE)
    d.text((24, Z.size[1] - 38), "Photographs: \u00a9 The Trustees of the British Museum, via eBL, CC BY-NC-SA 4.0; modified.", font=font(23), fill=GREY)
    Z.save(os.path.join(OUT, "contact_sheet.jpg"), quality=84, optimize=True)
    print("contact_sheet.jpg", Z.size, os.path.getsize(os.path.join(OUT, "contact_sheet.jpg")) // 1024, "KB")
