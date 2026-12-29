# Montages of the 25 proposed joins

Every montage is made from museum photographs. **The fragments have not been physically joined.** A montage shows where the text puts the pieces; it is an illustration of the proposal, not evidence for it.

| File | What it is |
|---|---|
| `NN_left_right_joined.jpg` | both sides of the tablet, pieces placed together, 5 cm scale bar, line numbers of the editions at the margins |
| `NN_left_right_exploded.jpg` | the same, pieces drawn 1.5 cm further apart; grey lines link the lines that belong together |
| `contact_sheet.jpg` | overview (not to a common scale) |
| `placements.csv` | one row per fragment and side: scale, rotation, position, line pairs, basis, reliability, photograph, corrections |
| `fragments.csv` | photograph, checksum, ruler scale, boxes of the two views, catalogue size |
| `line_positions.csv` | height of each line on the photograph, read by eye |
| `line_spacing_check.txt` | machine check of those readings |

"Front" is the side on which the lines were compared; the published name of the side (obverse, reverse) is printed under each number.
Positions (`x_cm`, `y_cm`) are the upper left corner of a piece's crop frame relative to that of the left piece, in centimetres of the montage.

## How a piece is placed
1. **Scale**: the ruler on the photograph. If the line spacing of the two pieces differs by more than 3 %, one photograph is rescaled until it matches.
2. **Height**: the numbered lines that the join puts side by side.
3. **Sideways**: outlines touch, or the written edges meet, or the number of missing signs (column `sideways_basis`).
4. **Back**: by its own lines in joins 1, 2, 13, 14, 21, 23; in all others the front is simply turned over.

## Limitations
- **Rescaling assumes the join.** 13 of the 23 pairs with photographs on both sides were rescaled (1, 2, 6, 11, 12, 14, 16, 19, 20, 21, 22, 23, 25), by 4 to 18 %. Equal line spacing in these montages is therefore not evidence.
  Only for BM 36622 and BM 45813 does the catalogue size independently suggest that the ruler scale is too large. For joins 11, 12, 19, 22 and 25 separate measurements by the reviewer support less than half of the correction (column `reviewer_spacing_ratio`).
- **Line heights were read by eye, knowing the proposed line pairs.** Three faces were re-read after a first draft had been seen (column `note` in `line_positions.csv`). For BM 34794 a recount by one line that would have removed an overlap was tried and rejected, because the edition does not allow it.
- **The machine check is weak support**: its best position lies near the hand reading (0.05 in ratio, 0.10 cm in height) on 13 of 29 sides; about 10 % would be expected by chance. It cannot detect a line count that is wrong by a whole line.
- The photographs are flat views of thick, uneven pieces. Depth is not modelled, and overlapping pieces are simply drawn one over the other (column `on_top`).

The montages of join 3 are not included in this public copy (see `03_VAT1777_BM34711_not-included.md`).

## What does not fit
| Join | Problem |
|---|---|
| 3 | VAT 1777 has no photograph. Outline after the 1886 inventory sketch (4 cm high); it runs over BM 34711 by up to about 0.5 cm and was not reshaped. |
| 5 | The surface between the pieces is lost; the sideways position is approximate. |
| 8 | A lower ledge of BM 41497 must pass under BM 42128. Possible only if BM 42128 is thin there; its thickness is not recorded. |
| 10 | eBL has no photograph of BM 46030 (24 December 2026): placeholder frame, not a placement. |
| 12 | The top of BM 35771 overlaps the broken slope of BM 34794 by up to about 0.5 cm. |
| 13 | Front line 19 of BM 32490 already names alpha Librae, while its proposed continuation (BM 32330, line 9') still has alpha Virginis, which the Moon passes earlier. The damaged lines 17-20 may be miscounted by one. The back agrees. |
| 14 | Which piece stood on the left is not settled. |
| 21 | Front and back give heights that differ by 0.4 cm, nearly one line. |
| 22, 24 | 1-2 cm of surface is lost near the break; the sideways position is approximate. |
| 25 | Only four lines can be compared. |

## Reproduce
`cd code/figures`, install `requirements.txt`, then `sh run_all.sh`. The photographs are not in this package; the script fetches them from eBL, one request every 3 seconds.

Photographs: (c) The Trustees of the British Museum, via the electronic Babylonian Library (www.ebl.lmu.de), CC BY-NC-SA 4.0, modified. The montages are under the same licence. Code: MIT.
