> Written on 24 December 2026, kept as it was. The estimate "one or two" wrong joins is outdated: the re-check of 25 December (`recheck-2026-12-25.md`) expects two to four and outranks this report.

Translated from our working report of 24 December 2026. Nobody has handled the tablets; all joins are proposals.

# Sceptical check: the other 24 pairs

The checker read the Akkadian lines of both fragments, compared the sky day by day across the break, and checked earlier publication in the live records. The search program's code was not used. The table with every pair is `report-2-table.csv`. The rule of assessment was written down before reading (see the end of this file).
"‖" marks the break. All percentages are our estimates.

## 1. Answer

| Verdict | How many of 24 | Pairs |
|---|---|---|
| **HOLDS** | **17** | 46009‖34870, 46030‖35307, 34093‖32775, 35771‖34794, 32490‖32330, 45645/45798, 32890‖41973, 35841‖34892, 46193‖40106, 35645‖45927, 46154‖45708, 45813‖35751, 45947‖35598, 35331‖35344, 45988‖35416, 36616‖36883, 35054‖35276 |
| PROBABLE | 2 | 34755+45933‖35105 (85 %), 34763‖36047 (75 %) |
| **NO** | **5** | 45650‖36091, 41638‖41519, 34938‖35870, 41589‖34112, 42789‖46030 (the last one: "not proven") |

(The numbers are British Museum "BM" numbers.)

- No copies (a "second exemplar of the same month") were found among the 17: nothing is repeated at the edges, and a copy would break its lines at other places.
- Outside the list, a further pair from the search stage, BM 42128 ‖ BM 41497 (November 301 BC), was checked cursorily: holds, 88 %.
- **Count.** 17 from this check + 5 joins of the first check (report 1) = **22**; with the pair 42128‖41497, **23**. The two "probable" ones are not counted.
  In other words: the program proposed 23 joins for which we found no earlier publication; one or two of them may turn out to be wrong. The last word belongs to the curators, who can put the pieces together.

### Error rate
- The search stage had 24 pairs "at 90–98 %"; 5 fell: **21 %** (which also shows that its percentages were too high).
- After two checks, by the checker's probabilities one expects 0.5 errors in 17 pairs, about 3 %. The checker trusts himself less: allow 5–10 %, one or two pairs out of 23.

## 2. Blind control (56 pairs; key sealed, answers recorded before it was opened)

| What was on the sheet | Total | Accepted by the fresh readers | Accepted by the second checker |
|---|---|---|---|
| Proposed joins (one side) | 24 | 20 | 19 and 1 "probable" |
| **False: lines shifted by 1–3** | 8 | **0** | **0** |
| **False: an unrelated fragment with a similar sky** | 16 | **0** | **0** |
| Known genuine (a tablet cut in two by program) | 8 | 8 | 8 |

- 0 of 24 means: the share of false pairs that get accepted is not above about 12 % (95 % confidence), not "zero".
- **The main lesson.** The pair 45650‖36091 was accepted both by a fresh reader (90 %) and by the second checker (85 %). Only the sky disposed of it: the fragment has a planet "2 fingers above α Leonis", while Venus was 2.7 cubits from it. Reading alone is not enough.
- Reservations: the readers were two fresh instances of the AI system, each of which saw its own half. The second checker read after them, had seen their lists of verdicts and some quotations in the log of the search stage, so that column is not fully independent. The unrelated fragments were taken with a date of another year, the best of ~400 by the order of days.

Data: folder `blind_test/`.

## 3. Words restored in brackets that stand on the second fragment
The editors restored these words by calculation or by analogy, without seeing the second fragment. **20 places in 8 pairs**, of which 13 are a star or planet and 7 a day number.

| Dated fragment | Restored by the editor | Stands on the other fragment |
|---|---|---|
| BM 34794 rev. 17–18 | Mars below [α Librae; on the 22nd, last part of the night, the Moon behind μ] Geminorum | BM 35771 rev. 4′: "below α Librae 8 fingers; last part of the night, the Moon behind the star…" |
| BM 34794 rev. 19 | [night of the 24th, last part of the night, the Moon in front of η] Cancri | rev. 5′: "the 24th, last part of the night, the Moon in front of the **rear** star of Cancer" (γ). The star is corrected; the calculation supports the tablet |
| BM 34794 rev. 20 | [Mars below β Librae] 4½ cubits | rev. 6′: "the 27th, Mars below … Librae" |
| BM 46030 rev. 5′ | the Moon behind [γ Geminorum n] | BM 35307 3′: "Geminorum… 2 cubits" (computed 1.7) |
| BM 46030 rev. 6′ | behind [ρ Leonis n] | 4′: "ρ Leonis 1½" (1.5) |
| BM 46030 rev. 9′ | behind θ [Ophiuchi n] | 7′: "Ophiuchi 2" (2.0) |
| BM 34093 rev. 16′ | Mars [above α Leonis n] | BM 32775 4′: "above α Leonis 6 fingers" |
| BM 34093 rev. 17′ | the Moon … [β Capricorni n] | 5′: "in front of β Capricorni 1 cubit" (1.0) |
| BM 32490 rev. 6′ | the Moon below β [Capricorni] | BM 32330 rev. 10′: "[Capri]corni 2 cubits 8 fingers" (2.8) |
| BM 32490 rev. 10′ | Mercury at the end of [the month in Pisces] | rev. 14′: "[mo]nth in Pisces" |
| BM 45708 3, 5, 6 | [night of the 8th]; [night of the 12th, beginning of the night]; [the 1]5th | BM 46154 3′, 5′, 6′: "night of the 8th, begin[ning]"; "night of the 12th, beginning of the night, the Mo[on]"; "night of the 15?th" |
| BM 45708 4 | [last part of the night, Venus] above Saturn | 4′: "last part of the night, Venus above" |
| BM 45927 5′, 6′ | [night of the 13th, beginning of the night]; [14th, from sunrise to sunset n] | BM 35645 4′, 5′: "night of the 13th, beg[inning]"; "the 14th 14°, measured" |
| BM 45927 7′ | [Mercury in the west…] | 6′: "Mercury in the west in…" |
| BM 36883 8′, 11′ | [night of the 24th…]; […appearance…] | BM 36616 8′, 11′: "night of the 24th"; "the 28th, appearance" |
| BM 34892 rev. 5′ | [night of the 7th, beginning of the night, the Moon in front of] β Librae | BM 35841 2′: "night of the 7th, beginning of the night, the Moon **behind**". The night was guessed correctly, the preposition not; the calculation supports "behind" (+2.6) |

- Partial: on BM 35645 there are also "the 19th", "α Vir[ginis]" and "1½ cubits" exactly where BM 45927 lacks the number. In a "probable" pair: "night of the 10th" (34763‖36047).
- **Not confirmed:** on BM 45645 rev. 9′ the editor inserted "the 25th, η Geminorum", but by BM 45798 that is the neighbouring entry. Not to be used as an argument.
- **Caution:** day numbers alone can agree by chance (this happened in 1 of 16 unrelated pairs: the 8th and 12th). Stars and planets are the better evidence.

## 4. Independent checks that the search stage did not have
- **Line height on the photographs.** Halves of one tablet should agree in it. Over 18 measured pairs the difference is 5.9 %, for unrelated combinations of the same fragments 13.2 %; a random arrangement does no worse in 5 cases out of 200,000. This is an argument for the group as a whole, not for each pair.
- **Prices.** BM 35598: barley 63½ l per shekel; the price table (van der Spek, 2025) has 59–61 l for Apr.–May 103 BC. BM 35105: 96 l; the table has 94 l for August 159 BC.
- **A program by others** (arXiv 2610.34297). Of 19 undated halves it declined to date 17. In the two remaining cases our year is in its top group: BM 35598 (64 years of 701) and BM 35105 (126 of 701).
- **Each fragment separately gives the same month** (rank among 8396 months): 45947 and 35598 first, 45988 and 35416 first, 45645 and 45798 first, 32330 1st, 35307 3rd, 36616 4th.

## 5. What the joins would give
- **17 fragments receive a date**, all from the "undated diaries" section of ADART IV (2022). 2 more are in the "probable" pairs.
- **There are almost no new months with prices.** One is firm: barley 96 l, November–December 271 BC (BM 32330). The rest are missing commodities and days in months already known: years 103, 173, 325, 379, 222, 124, 130, 284 BC.
- Corrections to the edition: two restorations (γ, not η Cancri; "behind", not "in front of" β Librae).

## 6. Earlier publication: we found none (searched 24 December 2026)
- **eBL**, 51 live records: our pairs appear neither in "joins" nor in notes nor in the edit history. BM 35105 has another join (with 35477, T. Mitto, 11.12.2026). BM 35771, 32330, 45988 and 41638 were entered into eBL only on 25–30.11.2026: work is going on there now, and a join may appear any day.
- **CDLI**, 47 records: no joins. **N.A.B.U.** 1987–2026/3, 164 files: none of the 48 numbers (the control number 45673 is found). **GitHub** (7 pairs) and web search: nothing.
- **ADART IV**: judging by the eBL references, all these halves stand there separately, as undated. The book itself and **van der Spek 2025** were not opened; its four joins, as reported to us, are different ones.
- Unpublished lists of curators cannot be checked. That a join is recorded nowhere: about 90 % per pair (our estimate).

## 7. Weak points
- **35054‖35276** (91 %): only 4 complete lines. **34755‖35105**: only weather and day numbers across the break, not a single star.
- **45988‖35416** (93 %): "[2]1st" and "1st" right at the edge read like a repetition. **36616‖36883** (93 %): "night of the 25th" after the 26th. **45947‖35598** (96 %): "night of the 3rd" on the reverse should be the 4th or 5th. **32490‖32330**: "dates 4? sūtu" are too expensive. All of this should be re-read on the clay.
- **45645/45798**: which fragment is the left one is not settled.
- The date of **35771‖34794** is **August 325 BC**; the first version of the search stage had July.

## 8. What these data do not show
- That more than twenty tablets have been assembled: the joins are proposed.
- That each join has a 90–98 % probability.
- That a museum has confirmed them, or that anyone is the first to see them.
- That they give new prices for dozens of months.

## 9. Not checked
The clay; the printed ADART IV and the book of 2025; agreement of the breaks by shape (only line height was measured); 42128‖41497 in detail.

## Rule of assessment, written down on 24 December 2026 about 17:00 MSK, BEFORE reading the pairs and before the blind sheet was assembled
Subject: 24 pairs from the lists of the search stage. The main joins are checked separately (report 1).
Contamination: the checker had already read the log of the search stage (with quotations from some pairs), so the blind sheet is also read by two fresh readers who know neither the log nor the fragment numbers.

**One rule for the blind sheet and for the real pairs.** Go line by line at the given offset: the passage within a line (left → right, across the break) and the carry-over (end of the right one → start of the next line of the left one).
- **Strong (+2)**: (a) a word, star name or number is cut, and the halves form an existing one; (b) a day/star on one side and a star/number on the other agree with the computed sky to within 1 cubit in distance, and this would not be so for most neighbouring days; (c) the month ruling is in the same line; (d) a specific list is continued (commodity → its quantity, planet → its sign), and the quantity/sign is confirmed; (e) a restoration made by the editor from calculation stands in signs on the other fragment.
- **Weak (+1)**: a formula continues; numbers of nights and days run consecutively; the order of commodities/planets is right.
- **0**: both sides broken, no conclusion.
- **Contradiction (−3)**: the same thing (day, night, commodity, planet) is recorded on both sides; days run backwards; the sky misses by >2.5 cubits or it is another star; the ruling is in different lines; grammatically impossible.

Score = 2 × strong + weak − 3 × contradictions.
- **HOLDS**: score ≥ 8, strong ≥ 2, contradictions = 0 (or = 1 with a clear explanation: slip of the scribe or a doubtful reading, and then score ≥ 10).
- **PROBABLE**: score ≥ 5, strong ≥ 1, contradictions ≤ 1.
- **NO**: the rest. **COPY**: the content repeats (≥2 identical entries on both fragments) for one month.

Plus a probability in % by impression, to test how far the checker (and the readers) are confident without grounds.

**The blind sheet.** Two forms of 28 pairs each, in one format, without numbers and dates. In each: 12 proposed pairs at the offset of the search stage; 12 false ones (4: a proposed pair of the other form with the lines shifted by ±1…3; 8: the left or right fragment of a pair of the other form with an UNRELATED fragment, dated by the editor to another year, whose sky fits the same month and whose order of days at the best offset is the greatest, i.e. "hard" false pairs); 4 known genuine ones (a dated tablet cut in two by program, with crumbled edges). The sky of the month is given to all in the same way. We count how many false pairs are accepted (HOLDS, and separately PROBABLE) and how many known genuine ones are recognised.
