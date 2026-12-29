"""Write figures/CREDITS.csv for the montages."""
import csv
from build_joins import *

if __name__ == "__main__":
    J = {}
    for r in read("placements.csv"):
        if r["side"] == "front":
            J.setdefault(r["join_no"], []).append(r)
    with open(os.path.join(TABLES, "..", "CREDITS.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["file", "caption", "source", "source_url", "licence", "changes"])
        lic = "Photographs (c) The Trustees of the British Museum, CC BY-NC-SA 4.0; montage under the same licence"
        ch = "modified: background removed, scaled, rotated, brightened, placed side by side, numbers added"
        for no, rs in J.items():
            n = [r["fragment"] for r in rs]
            src = "; ".join(f"{k}: photograph from eBL" if FR[k]["photo_url"] and r["photo_view"] else (f"{k}: no photograph; no picture of this piece is included" if k == "VAT 1777" else f"{k}: no photograph; frame of the catalogue size") for k, r in zip(n, rs))
            url = "; ".join(FR[k]["record_url"] for k in n)
            for kind, t in (("joined", "joined view"), ("exploded", f"exploded view, pieces {GAP:g} cm further apart")):
                w.writerow([f"joins/{no}_{'_'.join(k.replace(' ', '') for k in n)}_{kind}.jpg",
                            f"Proposed join {no}, {' + '.join(n)}, {rs[0]['date']}, {t}. Montage from museum photographs; the fragments have not been physically joined.", src, url, lic, ch])
        w.writerow(["joins/contact_sheet.jpg", "Front sides of 24 montages and a note in place of join 3; not to a common scale. The fragments have not been physically joined.", "as for the single montages", "https://www.ebl.lmu.de", lic, ch])
