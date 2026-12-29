# Changes to the manuscript

## Version 4, 29 December 2026 (from version 3, 27 December)
No result of version 3 was changed. The changes add missing context, correct statements that no longer held, and complete the declarations.

**Corrected statements**
| Where | Change | Evidence |
|---|---|---|
| 4.5 | "We have not run decayed frequency on the phone" no longer held: release 0.60.0 uses it | `results/release-0.60.0/` |
| 7.2, 10.4, Table 12 | Processor time: +16% holds for tokens 65 to 256; the whole run is +24%. Both are now given, also for page faults | `analysis/stats_head_to_head.py` |
| 8.1 | The scripts had switched Doze off; "we did not record whether Doze was active" was misleading | `moe-phone/host/chain_night3.sh`, line 65 |
| 2.1 | Not every token uses all dense weights: one row of the embedding table is read | arithmetic of Section 1 |
| 6.2 | The appendix did not list all campaigns | Table 25 (new) |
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
