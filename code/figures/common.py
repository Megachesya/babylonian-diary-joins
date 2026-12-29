"""Shared helpers: paths, tables, cutting a tablet face out of a museum photograph."""
import csv, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd

Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
TABLES = os.environ.get("JOINS_TABLES", os.path.join(HERE, "..", "..", "figures", "joins"))
PHOTOS = os.environ.get("JOINS_PHOTOS", os.path.join(HERE, "photos"))
OUT = os.environ.get("JOINS_OUT", os.path.join(HERE, "out"))
PAD = 0.15      # cm kept around the box of a view; line heights are measured from here
MARGIN = 0.75   # extra empty cm so that a rotated corner is not cut off


def read(name):
    with open(os.path.join(TABLES, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, rows, cols):
    with open(os.path.join(TABLES, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def photo_path(fragment):
    return os.path.join(PHOTOS, fragment.replace(" ", ".") + ".jpg")


def tablet_mask(a, px=100, thr=26):
    """Clay against the black museum background: threshold, keep large parts, fill holes."""
    m = nd.binary_opening(a.max(2) > thr, iterations=1)
    lab, n = nd.label(m)
    if n:
        size = nd.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, [i + 1 for i in range(n) if size[i] > .01 * size.max()])
    k = max(5, round(.09 * px))                # close cracks and ink numbers up to about 2 mm
    m = nd.binary_closing(np.pad(m, k + 2), iterations=k)[k + 2:-k - 2, k + 2:-k - 2]
    return nd.binary_fill_holes(m)


def cut_face(frag, view, rotation, px):
    """Return (RGB image, mask) of one view at `px` pixels per ruler centimetre.

    The frame is the box of the view + PAD + MARGIN; rotation is about its centre.
    """
    s = float(frag["ruler_px_per_cm"])
    x0, y0, x1, y1 = [int(v) for v in frag[f"view{view}_box"].split()]
    im = Image.open(photo_path(frag["fragment"]))
    w0 = im.size[0]
    im.draft("RGB", (max(1, int(w0 * px / s)), 10))     # fast reduced JPEG decoding
    f = w0 / im.size[0]
    g = PAD * s
    box = [int(round(v / f)) for v in (x0 - g, y0 - g, x1 + g, y1 + g)]
    q = im.convert("RGB").crop(box)
    q = q.resize((round((x1 - x0 + 2 * g) / s * px), round((y1 - y0 + 2 * g) / s * px)), Image.LANCZOS)
    m = round(MARGIN * px)
    c = Image.new("RGB", (q.size[0] + 2 * m, q.size[1] + 2 * m))
    c.paste(q, (m, m))
    if rotation:
        c = c.rotate(rotation, Image.BICUBIC, fillcolor=(0, 0, 0))
    a = np.asarray(c)
    return c, tablet_mask(a, px)
