<!-- SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya (this description only) -->
# Corpus

## diaries_corpus.json.gz

1554 records of the genre "Astronomical Diaries" from the electronic Babylonian Library (eBL),
https://www.ebl.lmu.de, retrieved 23-24 December 2026. Only the fields the programs need are
kept. **Licence of the data: CC BY-NC-SA 4.0** (attribution: electronic Babylonian Library, LMU
Munich, and the authors of the transliterations and translations). Non-commercial use only.

Gzipped UTF-8 JSON: `{"source": ..., "licence": ..., "records": [...]}`. Fields of a record:

| field | content |
|---|---|
| `id` | museum number, e.g. `BM.36622` (page: https://www.ebl.lmu.de/library/BM.36622) |
| `atf` | transliteration in eBL ATF, including the `#tr.en` translation lines where eBL has them |
| `description` | eBL description |
| `publication` | publication note |
| `traditionalReferences` | traditional references (list of strings) |
| `references` | bibliography as `{"id": eBL reference id, "pages": ...}` |
| `joins` | join groups recorded in eBL (lists of museum numbers) |
| `accession` | accession number |
| `cdliNumber` | CDLI number if recorded |

eBL is a living database: records downloaded later can differ. `code/fetch_ebl.py` rebuilds this
file from the public API.

## bright_stars.dat

359 unchanged lines of the Yale Bright Star Catalogue, 5th revised edition (Hoffleit & Warren
1991), CDS catalogue V/50: stars with a Greek letter in the constellations of the Babylonian
"Normal Stars". Positions and proper motions are used to compute star positions in antiquity.
