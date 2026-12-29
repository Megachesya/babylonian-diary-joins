# Twenty-five proposed joins between fragments of the Babylonian astronomical diaries

> **Status.** This work was done by an AI system (Claude, Anthropic) under the direction of the repository owner (Megachesya, independent researcher). No specialist has checked it. These are proposals. Corrections are very welcome: https://github.com/Megachesya/babylonian-diary-joins/issues

**The proposal in three sentences.** We compared 1,554 records of astronomical diaries in the electronic Babylonian Library (eBL) by the computed sky, the order of the report and the signs preserved at the break, and propose that 25 pairs of published fragments belong to 25 single tablets. Twenty-six fragments published without a date would receive a year and a month, and one join would unite a piece in Berlin with a tablet in London. Nobody has placed the pieces together, and we expect two to four of the 25 joins to be wrong. Join 4 is partly known already.

Status: draft, 24 December 2026, not peer-reviewed. No Assyriologist has checked it.

## Start here
| If you want to | open |
|---|---|
| see the argument in seven pages | `article/article-en.pdf` |
| check one join line by line, with translations and links | `documents/bilingual_joins.pdf` |
| see the list as a table | `data/joins.csv` (columns explained in `data/README.md`) |
| see the pieces next to each other | `figures/joins/contact_sheet.jpg`, then `NN_…_joined.jpg` |
| know what does not fit | below, `verification/addendum-packaging.md`, `figures/joins/README.md` |
| test the astronomy | `code/check_sky.py`, `data/results/sky_checks.csv` |
| repeat the search | `code/README.md`, `code/expected_output.txt` |

If you have five minutes and access to the tablets, please try these: the thickness of BM 42128 at its right edge (join 8: more than 6–9 mm refutes it); BM 46068 between BM 45673 and BM 42803 + 42974 (join 4, partly known: Mitsuma 2017; possibly noticed by I. Finkel); a photograph of VAT 1777 with a scale (join 3).

## What it rests on
* **Lines that run on.** 319 lines are compared; 147 are graded strong. Words, star names or numbers are divided by the break (a section ‖ of a rainbow; 2 ‖ 7; δ Scor ‖ pii).
* **The sky.** The night stands on one piece, the star and the distance on the other. For 60 such distances selected by us the median difference from the computed sky is 0.2 cubit (1 cubit ≈ 2.2°); three differ by more than 1.5.
* **Restorations.** In eight joins of the second list, 20 words or names which the editors had restored in brackets stand on the other piece; the same happens in joins 3, 5 and 6.
* **Blind test.** None of 24 false pairs mixed into a blind sheet was accepted (rate below about 12 % at 95 % confidence); 8 of 8 genuine pairs were recognised.

## How sure are we (our estimates, not measured frequencies)
Class A (12 joins): several independent checks, at most a small doubt. Class B (10): the same, but something to collate or little text. Class C (3): weakest of the list. Single estimates run from 91 to 99 %; together they allow for 0.9 mistakes, which we now think too optimistic: they were given by the system that did the search. Of the first 24 candidates of the second list, five fell when they were checked. A re-check on 25 December (`verification/recheck-2026-12-25.md`) expects two to four of the 25 joins to be wrong (a judgement, not a measurement).

## What speaks against it
1. **Nobody has handled the tablets.** Photographs and transliterations only.
2. **The search score alone does not separate joins from chance**: 13 of the 25 lie above the level that one pair in a thousand reaches with a shuffled sky. The pairs were chosen with the help of the rankings, so their ranks are no independent evidence.
3. **Single joins**: 1 (three damaged places disagree with the sky), 2 (three lunar distances off by 1.5 cubits), 3 (evening for morning in one line; no photograph of VAT 1777), 5 (day 26 or 27), 6 (two signs seem to stand on both pieces), 8 (thickness unknown), 10 (no photograph of BM 46030), 12 (the montage overlaps by 0.5 cm), 13 (obv. 19: α Librae before α Virginis, unless the lost subject was Mars), 14 (left and right not settled; nights 8, 7 in one line), 21 (heights of the two sides differ by 0.4 cm; "3rd" for the 4th or 5th), 23 (the 21st twice?), 24 (night 25 after 26), 25 (four full lines only). All of them are in `data/joins.csv`.
4. **Equal line spacing in the montages is not evidence.** In 13 of 23 pairs one photograph was rescaled by 4–18 %.
5. **The checkers are instances of the same AI system** as the searcher, and each join was checked once (join 8 twice).

## Earlier work on the same problem
Joins and dates from the sky are long-established work, and programs have been used before:
* R. J. van der Spek with T. de Jong and H. Hunger dated nineteen fragments and found four joins (van der Spek, Finkel, Pirngruber & Stevens 2025, WAW 44, p. xv; https://books.google.com/books?id=d8RgEQAAQBAJ). This is the closest precedent.
* Collins, Woolley, Ch'ng and others, joining cuneiform fragments from 3D models since 2014: https://e-space.mmu.ac.uk/618089/1/From%20Uruk%20to%20Ur.pdf
* eBL ngram-matcher (Simonjetz et al., LREC 2024): https://aclanthology.org/2024.lrec-main.1197 and https://github.com/ElectronicBabylonianLiterature/ngram-matcher
* ERC project RECC (2025-2030), dating tablets with the program CuneiDate: https://cordis.europa.eu/project/id/101171038
* Pinheiro et al. 2026, dating diaries by program: https://arxiv.org/abs/2610.34297

What is ours, as far as we found, is only the combination (sky, order of the report, signs at the break) applied to all the diary records at once.

## What we did not check
The clay; the printed volumes of ADART, including ADART IV; most copies in LBAT; the full text of van der Spek, Finkel, Pirngruber & Stevens 2025 (only searched by museum number through Google Books on 25 December); Finkel's folio sheet J21 on BM 46068; unpublished lists of joins and the museum's join books. Joins between diaries are being entered in the eBL at this moment (T. Mitto), so some of ours may be known already.

## Folders
| Folder | Content |
|---|---|
| `article/` | article (English; Russian translation) and a short note on joins 1 and 2 |
| `data/` | table of joins, line tables, search corpus, results |
| `documents/` | bilingual line-by-line edition, saved eBL records, `sources.csv`, `tools.csv` |
| `code/` | programs, one command, log of a run from an empty folder |
| `figures/` | montages of 24 joins (not join 3), placements, `CREDITS.csv` |
| `verification/` | four reports, blind test with key, addendum |

## How to repeat it
```
python3.12 -m venv venv && . venv/bin/activate
pip install -r code/requirements.txt
bash code/run_all.sh 4        # 10–14 minutes on 4 threads, 16 GB of memory; writes output/
```
Compare with `code/expected_output.txt`. The reading of the candidates, which turned a ranking into a list, is not a program; its result is `data/lines/`.

## Earlier publication
For join 4 see above: it is partly known. For the other joins we found no earlier publication (searched by museum number on 24 December 2026: the live eBL records with their fields for joins and notes, CDLI, N.A.B.U. 1987–2026/3, arXiv, GitHub, the open web; checked again on 25 December; gaps are listed under "What we did not check"). The texts themselves were published by A. J. Sachs and H. Hunger (ADART I–III) and H. Hunger (ADART IV, 2022).

## Use of AI
The search, the programs, the readings, the translations and the drafts were made by Claude (Anthropic) under the direction of Megachesya, who set the task and is responsible for the publication.

## Citation and licences
See `CITATION.cff` and `LICENSE.md`. Please cite the editions (ADART) and the eBL as well. Author: Megachesya, Independent researcher. Contact: https://github.com/Megachesya/babylonian-diary-joins/issues.
