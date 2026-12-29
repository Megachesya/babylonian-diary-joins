# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Paths, thread count and corpus loading shared by all steps."""
import gzip
import json
import os
import re

CODE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CODE)
DATA = os.path.join(ROOT, 'data', 'corpus')
OUT = os.environ.get('DJ_OUTPUT') or os.path.join(ROOT, 'output')
THREADS = max(1, int(os.environ.get('DJ_THREADS', '4')))
CORPUS = os.path.join(DATA, 'diaries_corpus.json.gz')
STARS = os.path.join(DATA, 'bright_stars.dat')

# eBL reference id of Hunger 2022 (ADART IV, the volume of undated diaries)
ADART_IV = 'hunger2022astronomical'

_RECORDS = None


def out(*name):
    os.makedirs(OUT, exist_ok=True)
    return os.path.join(OUT, *name)


def records():
    """{museum number: record}, in the fixed order of the corpus file."""
    global _RECORDS
    if _RECORDS is None:
        with gzip.open(CORPUS, 'rt', encoding='utf-8') as f:
            _RECORDS = {r['id']: r for r in json.load(f)['records']}
    return _RECORDS


def in_adart4(rec):
    return ADART_IV in [r['id'] for r in rec['references']]


def publication_year(rec):
    """Astronomical year of the ADART edition number, or None for undated pieces."""
    s = ' '.join(rec.get('traditionalReferences') or []) + ' ' + rec['publication'] + ' ' + rec['description'] \
        + ' '.join(r['pages'] or '' for r in rec['references'])
    m = re.search(r'(?:AD \d |no\.? ?|No\. )-(\d{2,3})\b', s)
    return -int(m[1]) if m else None
