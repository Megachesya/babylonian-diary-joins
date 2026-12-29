# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Rebuild data/corpus from the public API of the electronic Babylonian Library (eBL).
Records are requested one at a time with a 3 s pause. Only the fields used by the code are kept.

  python fetch_ebl.py                              all record numbers of the present corpus (about 1.5 h)
  python fetch_ebl.py --numbers BM.36622 BM.36684  only these (test)
  python fetch_ebl.py --from-dir DIR               reduce already saved JSON answers DIR/<number>.json
The result goes to data/corpus/diaries_corpus.new.json.gz (or --out FILE); the shipped corpus
is not overwritten. eBL records change over time, so a new download can differ from the shipped one.
Data licence: CC BY-NC-SA 4.0, https://www.ebl.lmu.de
"""
import argparse
import glob
import gzip
import json
import os
import time
import urllib.parse
import urllib.request

from common import CORPUS, DATA, records

API = 'https://www.ebl.lmu.de/api/fragments/'
PAUSE = 3.0


def number(n):
    return n['prefix'] + '.' + n['number'] + ('.' + n['suffix'] if n.get('suffix') else '')


def reduce_record(id_, d):
    """Keep only what the programs read."""
    return dict(
        id=id_,
        atf=d.get('atf') or '',
        description=d.get('description') or '',
        publication=d.get('publication') or '',
        traditionalReferences=d.get('traditionalReferences') or [],
        references=[{'id': r['id'], 'pages': r.get('pages') or ''} for r in d.get('references') or []],
        joins=[[number(x['museumNumber']) for x in group] for group in d.get('joins') or []],
        accession=number(d['accession']) if d.get('accession') else '',
        cdliNumber=(d.get('externalNumbers') or {}).get('cdliNumber', ''),
    )


def fetch(id_):
    req = urllib.request.Request(API + urllib.parse.quote(id_, safe=',.'), headers={'User-Agent': 'diary-joins-research/1.0', 'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def write(recs, path):
    text = json.dumps(dict(source='https://www.ebl.lmu.de', licence='CC BY-NC-SA 4.0', records=recs), ensure_ascii=False, separators=(',', ':'))
    with open(path, 'wb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0, compresslevel=9) as f:
        f.write(text.encode('utf-8'))
    print(f'{len(recs)} records -> {os.path.basename(path)} ({os.path.getsize(path) / 1e6:.1f} MB)')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--numbers', nargs='+')
    ap.add_argument('--from-dir')
    ap.add_argument('--out', default=os.path.join(DATA, 'diaries_corpus.new.json.gz'))
    args = ap.parse_args()
    recs = []
    if args.from_dir:
        for f in sorted(glob.glob(os.path.join(args.from_dir, '*.json'))):
            with open(f, encoding='utf-8') as fh:
                recs.append(reduce_record(os.path.basename(f)[:-5], json.load(fh)))
    else:
        ids = args.numbers or list(records())
        old = records() if os.path.exists(CORPUS) else {}
        for k, id_ in enumerate(ids, 1):
            try:
                recs.append(reduce_record(id_, fetch(id_)))
                state = 'same transliteration as shipped' if id_ in old and old[id_]['atf'] == recs[-1]['atf'] else 'new or changed'
                print(f'{k}/{len(ids)} {id_}: {len(recs[-1]["atf"])} characters of ATF, {state}', flush=True)
            except Exception as e:
                print(f'{k}/{len(ids)} {id_}: failed: {e!r}', flush=True)
            if k < len(ids):
                time.sleep(PAUSE)
    write(recs, args.out)


if __name__ == '__main__':
    main()
