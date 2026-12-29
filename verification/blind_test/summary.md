# Blind test: result

56 pairs on two sheets of 28. The key was sealed and the answers were recorded before it was opened. Counts below follow from `key_and_answers.csv`.

| Type (`type` in the csv; letter in the sealed key) | Total | Accepted by the readers | Accepted by the second checker |
|---|---|---|---|
| proposed (T): proposed joins, one side of each | 24 | 20 HOLDS, 4 NO | 19 HOLDS, 1 PROBABLE, 4 NO |
| shifted (S): false, lines shifted by 1–3 | 8 | 0 | 0 |
| foreign (F): false, an unrelated fragment with a similar sky | 16 | 0 | 0 |
| known-genuine (K): a dated tablet cut in two by program | 8 | 8 | 8 |

## What 0 of 24 means
None of the 24 false pairs (8 shifted + 16 foreign) was accepted. This does not mean the false-acceptance rate is zero: with 0 of 24 the one-sided 95 % upper bound is about 12 % (1 − 0.05^(1/24) = 11.7 %). The bound applies to false pairs built in these two ways and judged by this kind of reader; it is not the probability that a given proposed join is wrong.

## Limits of the test
- "Accepted as proposed" is not "genuine". Pair 45650‖36091 (item 2-22) was accepted by the reader (90 %) and by the second checker (85 %), and was afterwards rejected on the sky: the record has a planet 2 fingers above α Leonis while Venus was 2.7 cubits away.
- The readers and both checkers are instances of the same AI system (Claude, Anthropic). Each reader saw one sheet. The second checker answered after having seen one reader's list of verdicts and some quotations in the search log, so that column is not fully independent.
- The 24 proposed pairs are those of report 2; the joins of reports 1, 3 and 4 were not in the test.
- The sheets give one side of each pair.
- Item 1-07 (BM 35771 ‖ BM 34794) was shown with the sky of the month beginning 4 July 325 BC only; the pair is now dated to August 325 BC. The reader accepted it, noting that the Moon was off by about a day.
- Item 1-22 (BM 41638 ‖ BM 41519) was tested at a shift of −14 taken from a computer enumeration; whether the search stage had −15 was not rechecked.

## Files
`rules.md` (instructions to the readers), `sheet1.txt`, `sheet2.txt` (the sheets; headings and labels translated by script, text otherwise unchanged), `key_and_answers.csv` (key and all answers; reasons translated). In the csv, `month_tested_first_day_astronomical_year` uses astronomical year numbering (−378 = 379 BC); `line_shift_tested` is the offset between the line numbering of the two fragments.

SHA-256 recorded for the originals (in Russian, not included here, so these cannot be checked against the translated files):
- key: 9f6cb7d13f599d1bef3f792880156687debd285346c5ba33613d13435db5df56
- sheet 1: 37d022ce2a94e2abefa7a9269956770895c57e3c1f53a3eccb5b9bfbcf506225
- sheet 2: 6a9d28b0195a5b269898b2c6338486f96fc7a10736f6bea0e953e8db0f0fa411
- reader, sheet 1: 52ea3b3bc56d82df6c8de97e222c6aafc3b400c9353d47371c754233d018d9ab
- reader, sheet 2: 2dcdd8bb602c4974df4435b515befbd172e1e089062dcf05ec4c27dacebaded5
- second checker, sheet 1: 37df0bbf61c71c240c0d6125acb176fc3f00b3b4441c24e2d24397b0ba1ed695
- second checker, sheet 2: 02e6cf166376c090b9f5446f5064d47568dcdf255f18c3fce0aa6b385007782b
