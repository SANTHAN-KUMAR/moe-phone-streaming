# Changes to the manuscript

## Version 8 (from the supplied version 7)
- Added the ICTMIM reference on analog in-memory computing to Section 2.4 and numbered references in first-citation order.
- Linked the supplementary file and the public reproducibility index. Aligned the appendix author list and its reference numbers with the manuscript.
- Reconciled Section 6.4 with the 20 entries shown in Table C.2. Reconciled Section 7.3 and Appendix D with the paired September analysis in `analysis/verify_september.py`: +0.28 tokens/s and a treatment mean of 5.53 tokens/s. The same script now reports end-of-run shell temperatures for the Section 6.4 check.
- Fixed the split contribution bullet and updated the manuscript and supplement exports.

## Version 6, 29 December 2026 (from version 5)
Full check of the text against the raw data and the guide for authors. The main results are unchanged.

**Corrected**
| Where | Before | Now | Evidence |
|---|---|---|---|
| 7.7 | The trace gives 136 ms per token "summed over all operations", 103% of the compute term | 136 ms is a sum of medians. The sum is 199 ms, the whole decode time. The conclusion (the residual lies inside the operations) stands | `figures.py 11`, `moe-phone/gates/ceiling_ledger.py` |
| 7.7 | Expert products take 54% | 54% of the typical cost; 48% without the wait for weights that the first product contains | same |
| 7.6 | The 38 tokens with the fewest bytes stall for 10.8 ms with prefetch | 11.0 ms | `figures.py 10` |
| 6.4 | Mean shell temperature of a repetition from 37.2 to 40.2 °C | 38.6 to 39.8 °C, at the end of the runs (37.2 to 40.2 was the range of single runs) | `verify_other.py` |
| 7.10 | Five published results, median factor 2.8 | Four results bound by the disk, 2.8; a fifth 4.4 | `moe-phone/results/2026-09-16/external_validation_colibri.json` |

**Added:** the cache sizes behind Table 8 and Fig. 5 (4.5); where the whole-run terms come from (Appendix C); the note on AI assistance in every figure
caption, as the guide asks; the link to this public repository.

**Figures:** all 14 are redrawn from the raw data by `analysis/figures.py` and supplied as vector files. Fig. 10 now shows one point (266 MiB, 128 ms) that the
old axis cut off. Fig. 11a is labeled "typical time".

**Checked against the raw data, no change:** Tables 4, 7, 8, 9, 11 to 16, 21, C.2, C.3 and D.1, and the statistics of Sections 6.4 and 7.1 to 7.8. All 51 arXiv
references were matched by title and authors.

## Version 5, 29 December 2026 (from version 4)
Form only, to follow the guide for authors of the Journal of Systems Architecture. No result or number changed.
- Appendices A to E moved to `supplementary_material.docx`. Their tables are now A.1, A.2, C.1, C.2, C.3 and D.1 (24 to 29 in version 4).
- The article is 44 pages, the supplementary file 7.
- Tables, figures and references are first cited in numerical order (changes in 4.4, 6.5 and the caption of Table 10).
- Reference [3] gives the journal version; the preprint from which we quote is named in the entry.
- New files: `highlights.docx`, `vitae.docx` (template). Figures are named `Figure_1` to `Figure_14`; Fig. 9 is also a vector PDF.
- New placeholders: street address and PIN code, data link.

## Version 4, 29 December 2026 (from version 3, 27 December)
No result of version 3 was changed. The changes add missing context, correct statements that no longer held, and complete the declarations.

**Corrected statements**
| Where | Change | Evidence |
|---|---|---|
| 4.5 | "We have not run decayed frequency on the phone" no longer held: release 0.60.0 uses it | `results/release-0.60.0/` |
| 7.2, 10.4, Table 12 | Processor time: +16% holds for tokens 65 to 256; the whole run is +24%. Both are now given, also for page faults | `analysis/stats_head_to_head.py` |
| 8.1 | The scripts had switched Doze off; "we did not record whether Doze was active" was misleading | `moe-phone/host/chain_night3.sh`, line 65 |
| 2.1 | Not every token uses all dense weights: one row of the embedding table is read | arithmetic of Section 1 |
| 6.2 | The appendix did not list all campaigns | Table 25 (new; A.2 in version 5) |
| 10.5 | "Newer versions might narrow the gap" is replaced by the measurement | `analysis/stats_v060.py` |

**Added**
| Where | Change | Evidence |
|---|---|---|
| 7.9, 10.5, 11, Table 24, Appendix B | Comparison with BigMoeOnEdge 0.60.0 | `results/release-0.60.0/` |
| 7.8, Table 20 | Repacked kernels tested in the complete engine | `moe-phone/results/2026-09-17/bmoe_repack_pin/`, `moe-phone/results/2026-09-19/bmoe_repack/` |
| Table 25 | 18 campaigns that were run but not used. Tables 25 to 28 of version 3 are now 26 to 29 | `moe-phone/results/` |
| 5.4 | Prefetched experts count as hits (about 1.7 points) | `spec_useful` in the head-to-head records |
| 3.4 | The three lowest cache budgets | `moe-phone/results/2026-09-18/bmoe_slru/`, `bmoe_order3/` |
| 5.6 | llama.cpp commits; use of Claude Code | `engine/BUILD.md` |

**References:** [3], [12], [17], [20], [24], [42], [49] and [52] now cite the published version.

**Declarations:** data availability, AI use, funding and competing interest are written out. All authors must confirm them.

**Form:** American spelling throughout, Eq. (1) typeset, Fig. 9 redrawn from the raw data, all other figures at full resolution.
