"""Find the ruler and the two main views on each photograph -> figures/joins/fragments.csv."""
import hashlib, sys
from common import *

COLS = ["fragment", "accession", "photo_url", "record_url", "photo_width_px", "photo_height_px", "photo_sha256",
        "ruler_length_cm", "ruler_px_per_cm", "ruler_note", "view1_box", "view2_box", "view1_size_cm", "view2_size_cm",
        "max_thickness_cm_edge_views", "catalogue_height_cm", "catalogue_width_cm", "catalogue_thickness_cm"]


def measure(path):
    im = Image.open(path)
    W0, H0 = im.size
    im.draft("RGB", (3000, 3000))
    im = im.convert("RGB")
    s = W0 / im.size[0]
    a = np.asarray(im).astype(np.int16)
    H, W = a.shape[:2]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # white squares of the British Museum ruler are 1 cm wide
    wh = a.min(2) > 240
    wh[:H // 2 if H > W else int(H * .6)] = False
    lab, _ = nd.label(wh)
    sq = []
    for i, o in enumerate(nd.find_objects(lab)):
        h, w = o[0].stop - o[0].start, o[1].stop - o[1].start
        if w > 25 and h > 15 and .5 < h / w < 1 and (lab[o] == i + 1).mean() > .97:
            sq.append((w, o[0].start))
    one = float(np.median([q[0] for q in sq]))
    # colour strip below it: dark blue start -> end = 2 cm or 5 cm
    blue = (b > 95) & (r < 75) & (g < 75) & (b - r > 60)
    lab, n = nd.label(blue)
    o = nd.find_objects(lab)[int(np.argmax(nd.sum(blue, lab, range(1, n + 1))))]
    x = o[1].start
    lit = np.where(a[(o[0].start + o[0].stop) // 2, x:].max(1) > 90)[0]
    e = lit[0]
    for v in lit:
        if v - e > max(8, .02 * W):
            break
        e = v
    n_cm = round((e + 1) / one)
    if n_cm in (2, 5):
        px, note = (e + 1) / n_cm, f"colour strip, {n_cm} cm"
    else:                                           # ruler cropped at 1 cm on the photograph
        px, note = one * 1.02, "ruler cropped at 1 cm; white square x 1.02 (ratio strip/square on the other photographs)"
    m = a.max(2) > 30
    m[max(0, int(min(q[1] for q in sq) - .15 * px)):] = False
    m = nd.binary_opening(m, iterations=2)
    lab, n = nd.label(m)
    ob, ar = nd.find_objects(lab), nd.sum(m, lab, range(1, n + 1))
    C = [[ob[i][1].start, ob[i][0].start, ob[i][1].stop, ob[i][0].stop] for i in range(n) if ar[i] > .004 * W * H]
    again = True
    while again:                                    # merge overlapping boxes (joined pieces with a gap)
        again = False
        for i in range(len(C)):
            for j in range(i + 1, len(C)):
                p, q = C[i], C[j]
                if min(p[2], q[2]) > max(p[0], q[0]) and min(p[3], q[3]) > max(p[1], q[1]):
                    C[i] = [min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3])]
                    del C[j]
                    again = True
                    break
            if again:
                break
    if W > H:
        v, thick = sorted(C)[:2], None
    else:
        c = sorted([c for c in C if .4 < (c[0] + c[2]) / 2 / W < .6], key=lambda c: c[1])
        v, thick = [c[0], c[2]], max(q[3] - q[1] for q in (c[1], c[3])) / px
    box = lambda c: " ".join(str(round(z * s)) for z in c)
    size = lambda c: f"{(c[2] - c[0]) / px:.1f} x {(c[3] - c[1]) / px:.1f}"
    return dict(photo_width_px=W0, photo_height_px=H0, ruler_length_cm=n_cm, ruler_px_per_cm=f"{px * s:.1f}", ruler_note=note,
                view1_box=box(v[0]), view2_box=box(v[1]), view1_size_cm=size(v[0]), view2_size_cm=size(v[1]),
                max_thickness_cm_edge_views="" if thick is None else f"{thick:.1f}")


if __name__ == "__main__":
    if len(sys.argv) > 1:                           # only check some photographs, write nothing
        for r in read("fragments.csv"):
            if r["fragment"] in sys.argv[1:]:
                n = measure(photo_path(r["fragment"]))
                same = all(str(n[c]) == r[c] for c in ("ruler_px_per_cm", "view1_box", "view2_box"))
                sha = hashlib.sha256(open(photo_path(r["fragment"]), "rb").read()).hexdigest() == r["photo_sha256"]
                print(r["fragment"], n["ruler_px_per_cm"], "px/cm; same as fragments.csv:", same, "; same photograph (sha256):", sha)
        sys.exit()
    rows = []
    for r in read("photo_list.csv"):
        if r["photo_available"] == "yes":
            p = photo_path(r["fragment"])
            r.update(measure(p), photo_sha256=hashlib.sha256(open(p, "rb").read()).hexdigest())
        rows.append(r)
        print(r["fragment"], r.get("ruler_px_per_cm", "no photograph"), r.get("view1_size_cm", ""), flush=True)
    write("fragments.csv", rows, COLS)
