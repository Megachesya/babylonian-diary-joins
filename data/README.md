# data/

All files are UTF-8, comma-separated, with a header line. Texts of the eBL and tables made from them: **CC BY-NC-SA 4.0**.

| File | Content |
|---|---|
| `joins.csv` | one row per proposed join (25) |
| `lines/NN.csv` | line-by-line comparison of join NN (319 lines in all) |
| `results/` | output of the programs in `code/` (rankings, controls, written distances against the sky); made by `code/run_all.sh` |
| `corpus/` | the search corpus, see `corpus/README.md` |

‖ = the break between the pieces; [ ] = lost, restored; # = damaged sign and ? = uncertain reading, as in the eBL.

## joins.csv
| Column | Meaning | Source |
|---|---|---|
| `join_no` | number used throughout the package | ours |
| `left`, `right` | museum numbers; the piece on the left and on the right of the break (join 14: not settled) | |
| `left_with_recorded_joins`, `right_with_recorded_joins` | the same with the joins already recorded in the eBL | eBL |
| `left_museum`, `right_museum`, `left_accession`, `right_accession` | museum and accession number (inventory number) | eBL |
| `left_publication`, `right_publication` | volume, pages and number of the edition; "(undated)" = published without a date | eBL |
| `date_babylonian`, `date_julian` | year and month; SE = Seleucid era; Julian calendar, years BC | tablets, computed |
| `line_relation` | which line of the left piece continues in which line of the right piece; ′ = counted from the break | ours |
| `lines_compared` | number of lines in `lines/NN.csv` | |
| `lines_strong`, `lines_medium`, `lines_weak`, `lines_no_value`, `lines_against` | how these lines were graded (rules in `verification/blind_test/rules.md`) | ours |
| `checker_transitions_strong`, `_weak`, `checker_contradictions` | the count made independently by the second checker (joins 9–25 only). It also counts the passage from the end of one line to the beginning of the next, so the numbers differ from ours | report 2 |
| `restorations_found_on_other_piece` | lines in which words restored by the editors in brackets stand on the other piece; includes mere formulas. The second checker's stricter count is 20 places in eight joins | ours |
| `strongest_evidence`, `weak_points_and_contradictions`, `what_could_refute_it` | in words | reports 1–4 and addendum |
| `confidence_class` | A = several independent checks, at most a small doubt; B = the same, but something to collate or little text; C = weakest of the list | ours |
| `our_estimate_percent` | our estimate that both pieces belong to one tablet. An opinion, not a measured frequency | ours |
| `checker_estimate_percent` | the checker's figure before the points in `verification/addendum-packaging.md` were noticed (differs in joins 12, 13, 14, 21) | reports 1–4 |
| `montage_photo_rescaled` | whether a photograph was rescaled in `figures/joins` to equalise the line spacing | `figures/joins/placements.csv` |
| `no_in_list_attached_to_letters` | number of the join in an earlier internal list of proposed joins and dates | ours |
| `checked_in` | which report in `verification/` treats the join | |
| `lines_file` | line table | |
| `left_ebl` … `right_bm` | links to the eBL, the CDLI and the British Museum. The British Museum links are built from the object numbers in the eBL; most were not opened | |
| `accessed` | date of access | |

## lines/NN.csv
| Column | Meaning |
|---|---|
| `join_no`, `seq` | join, running number of the line |
| `left_side`, `left_line`, `right_side`, `right_line` | side and line as numbered in the edition |
| `left_transliteration`, `right_transliteration` | copied from the eBL (ATF), not normalised; join 4 adds the line-end of BM 42803+ after Mitsuma 2017 |
| `left_translation_ebl`, `right_translation_ebl` | English translation of the eBL, unchanged except for formatting codes |
| `left_state`, `right_state` | rulings and blank spaces after the line, as noted in the eBL |
| `joined_translation_en`, `joined_translation_ru` | **ours**: the two halves read as one line, after the eBL translation; long passages away from the break are shortened with … |
| `strength` | strong, medium, weak, no evidential value, speaks against or needs collation |
| `restored_by_editors_and_found` | words restored by the editors on one piece that stand on the other |
| `does_not_agree` | contradictions and doubts; "(ours)" marks our own remarks |
| `computed_sky_or_note` | computed position (cubits of 2.2°, or degrees of time for the lunar intervals) or another remark |

Numbers in the joined translations were compared by program with those in the eBL texts (all agree, apart from completions in brackets), and the English with the Russian version.

## results/
`check_known.csv`: ranks of the 25 joins, of five rejected pairs and of recorded relations. `ranking.csv`, `ranking_across_break.csv`, `ranking_narrative.csv`: the three rankings (columns are explained in `code/README.md`). `control.csv`: controls. `sky_checks.csv`: distances written on the tablets against the computed sky: `computed_x_cubits` along the ecliptic (+ = behind, east), `computed_y_cubits` in latitude (+ = above), `axis` = the component the tablet gives, `day_shift` and `counted` as explained in `code/check_sky.py`.
