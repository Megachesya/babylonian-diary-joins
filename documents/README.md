# documents/
| File | What it is |
|---|---|
| `bilingual_joins.pdf`, `.docx` | all 25 joins line by line: transliteration (eBL), joined translation in English and Russian, strength, what the editors had restored and what now stands on the other piece, what does not agree; under each join the links to the records, the edition and the date of access |
| `sources.csv` | what was used, link, date of access, licence, purpose |
| `tools.csv` | programs, catalogues, services, versions |
| `ebl_records/` | 55 saved records of the electronic Babylonian Library (JSON): the 50 pieces of the joins, BM 42803 and BM 42974 (no edition in the eBL), and three parallel tablets quoted (BM 34792, BM 40079, BM 45852) |

The eBL records were retrieved from https://www.ebl.lmu.de on 24 December 2026 (BM 45852: 23–24 December) and are under CC BY-NC-SA 4.0. To keep them small, fields that can be derived from the others were removed (`text`, the word-by-word analysis of `atf`; `lineToVec`; `ocredSigns`; `realiaInfo`; `mediaSummary`; `authorizedScopes`). Everything else is unchanged. `atf` holds the transliteration and, in the `#tr.en` lines, the English translation. The eBL is a living database: its pages may differ by now.
