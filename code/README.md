<!-- SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya -->
# Looking for joins between fragments of the Babylonian astronomical diaries

The program ranks pairs of diary fragments that may be **proposed joins**: pieces whose dates,
computed from the sky, agree, and whose broken lines may continue each other. It comes with its
controls and a blind-test sheet.

A rank is a reason to look at a pair. It is not evidence that two pieces join. Nothing here has
been verified on the clay.

Two things to know before reading the tables:

* The proposed pairs were **chosen with the help of these rankings**. Where they stand in them is
  therefore not an independent test of the pairs. Rejected pairs can also come first for their
  partner.
* The combined score alone does **not** separate joins from chance: with 1.4 million ordered
  pairs, about 1,400 pairs reach 7.7 or more even with the sky shuffled between records, and only
  13 of the 25 proposed pairs score above that level (see `control.csv` and `check_known.csv`).

## What it does not do

* The list of 25 proposed joins is **not** the output of this program alone. Candidates from the
  rankings (and from other searches, see below) were then read line by line by an AI system and
  checked twice independently. That reading is not part of this code.
* No photographs, shapes, line spacing, clay or thickness are used.
* Not included: an exhaustive re-dating of every pair with compatible sky, a search for single
  signs cut in two by the fracture, and other one-off searches made during the research. Some of
  the 25 pairs were first noticed that way, which is one reason why some rank low here
  (see the table in `expected_output.txt`).
* The scores are not probabilities.

## Run

    python3.12 -m venv venv && . venv/bin/activate
    pip install -r code/requirements.txt
    bash code/run_all.sh          # optional argument: number of threads (default 4)

Needed: `code/` and `data/corpus/` side by side. Everything is written to `output/`.
Hardware: x86-64 Linux with 16 GB of RAM (peak use of the job about 12 GB, file cache included),
3 GB of free disk, no GPU. Run time: 10–14 minutes with 4 threads on a 16-CPU machine (see
`expected_output.txt`). No network access is needed after installation.

## Steps

| step | script | input | output (in `output/`) |
|---|---|---|---|
| a | `sky_table.py` | none (pyswisseph, Moshier model) | `sky.npz`: Sun, Moon, five planets, evening and morning, 721-41 BC; month beginnings by crescent visibility |
| b | `month_posteriors.py` | corpus, star list, a | `months.pkl`: probability of each of 8410 months for every part of every fragment |
| c | `text_seams.py` | corpus, b | `seams.npy`: score of every left x right piece at every line shift; `sky_match.pkl`; `pieces.json` |
| d | `rank_pairs.py` | b, c | `ranking.csv` (total >= 5), `ranking_full.pkl`, `shuffled_totals.npy` |
| f | `line_dating.py`, `across_break.py` | c, d | `line_dating.jsonl`, `ranking_across_break.csv` |
| g | `narrative_order.py` | b, c | `ranking_narrative.csv` |
| e | `check_known.py` | d, f, g, `proposed_joins.csv` | `check_known.csv` and the printed table |
| h | `control_artificial_breaks.py` | corpus, d | `control.csv` |
| i | `check_sky.py` | a, `sky_checks_input.csv` | `sky_checks.csv`: distances written on the tablets against the computed sky, join by join |
| - | `make_blind_sheet.py` | b, `proposed_joins.csv` | `blind/form1.txt`, `blind/form2.txt`, `blind/KEY_sealed.json` |

**a, b. When was it written?** A small parser reads the English translation lines of each record
(day numbers, "Moon in front of a star, N cubits", planets in zodiacal signs, first and last
appearances, lunar time intervals, month names, rulings). Every entry is compared with the
computed sky of every month. A diary with a published year is held to the months of that year. **Note:** this step reads the translation *including words restored
by the editors in [ ]*. Editors often restore from their own computation, so for a fragment of a
diary with restorations the sky score is partly not independent of the edition.

**c. Do the broken lines continue each other?** Only preserved signs are used (restorations are
dropped). A sign bigram/trigram model learnt from the corpus scores the sign before the break
against the sign after it, inside a line and from line to line; preserved day numbers must run in
order. Five records of the tablet used to develop the method are left out of training; all other
fragments, including those being scored, are in the training text.

**d. Combined ranking.** For each ordered pair (left, right): text score of the best shift on one
side, plus the score of the other side at a shift that fits a rigid object, plus 1.5 x sky score
(capped at 3.6). The sky score is log10 of "same month" against "two independent months".
Fragments are treated as left pieces if their lines are mostly broken at the right, and as right
pieces if mostly broken at the left.

**f. Sky across the break.** Lines of both pieces are dated one by one to propose shifts; then the
preserved words of the left and right line are joined and the combined text is dated again.
`dZ` > 0 means the joined text fits the sky better than the two halves separately, typically
because a day number on one piece and a star with its distance on the other agree.
Only the 900 best proposals of the line dating are re-dated, and of these the list keeps the ones
with at least one piece published as undated.

**g. Narrative order.** Nights and days must run forward without repetition and the month-end
summaries must keep the fixed order of the diaries; the 5000 best candidates are then checked as
in step f.

## Reading the rankings

`side` has two letters, for the left and the right piece: `o` obverse, `r` reverse, `f` side not
known. `shift` = s means that line index i of the left piece (counting its preserved numbered
lines of that side from 0) continues as line index i - s of the right piece. Example: `oo`, +1:
the second line of the left obverse continues in the first line of the right obverse.

Look up one pair after a run:

    DJ_THREADS=1 python code/check_known.py BM.45947 BM.35598

or search the CSV files for a museum number.

## Controls

* **Artificial breaks** (positive): well preserved passages are cut by the program with a
  wandering fracture and 0-3 lost signs; the sign model is retrained without the source tablets.
  `control.csv` gives how often the true shift is recovered and where the true partner ranks
  among all candidates. This tests the text score only, on passages far better preserved than
  most real break edges.
* **Negative**: the same total score with the sky shuffled between records, and for pairs of
  dated diaries of different years. A proposed pair inside this background is not distinguished
  from chance by the score.
* **Recorded relations**: the corpus has no pair of separately recorded pieces known to share a
  break (joined pieces are normally one record). `check_known.py` lists one recorded indirect join
  and four pairs published under the same edition number; these need not touch, so a low rank for
  them says little either way.
* **Blind sheet**: proposed pairs mixed with shifted, foreign and artificially cut pairs, all in
  the same layout; see the header of `make_blind_sheet.py`.

## Data

`data/corpus/README.md`. To download the records again: `python code/fetch_ebl.py --help`.

## Licences

Code: MIT. Corpus: eBL, CC BY-NC-SA 4.0. Star data: Yale Bright Star Catalogue (CDS V/50).
The dependency pyswisseph (Swiss Ephemeris) is distributed under the AGPL or a commercial licence.
