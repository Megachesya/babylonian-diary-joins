"""Download the museum photographs listed in figures/joins/photo_list.csv from eBL.

One request at a time, 3 seconds apart. Files already present are not fetched again.
Usage: python download_photos.py ["BM 46009" "BM 34870" ...]
"""
import sys, time, urllib.request, urllib.error
from common import *

if __name__ == "__main__":
    os.makedirs(PHOTOS, exist_ok=True)
    only = set(sys.argv[1:])
    for r in read("photo_list.csv"):
        k = r["fragment"]
        if r["photo_available"] != "yes" or (only and k not in only):
            continue
        p = photo_path(k)
        if os.path.exists(p) and os.path.getsize(p) > 5000:
            print(k, "already here")
            continue
        try:
            q = urllib.request.Request(r["photo_url"], headers={"User-Agent": "research-script"})
            data = urllib.request.urlopen(q, timeout=120).read()
            open(p, "wb").write(data)
            print(k, len(data), "bytes", flush=True)
        except urllib.error.HTTPError as e:
            print(k, "HTTP", e.code, "- not downloaded", flush=True)
        time.sleep(3)
