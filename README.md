# Bringing Billion-Parameter LLMs to the Pocket

Paper, engine patches, scripts and raw data for running an unmodified 30-billion-parameter mixture-of-experts model
(Qwen3-30B-A3B, 17.4 GB) on an unrooted 12 GB Android phone by reading experts from flash.

**This repository is the single source for the paper.** Pull before you review or edit, and push when you are done.

| Start here | |
|---|---|
| The paper | [`paper/manuscript.docx`](paper/manuscript.docx) (edit this), [`paper/manuscript.pdf`](paper/manuscript.pdf) |
| Supplementary file (Appendices A to E) | [`paper/supplementary_material.docx`](paper/supplementary_material.docx), [PDF](paper/supplementary_material.pdf) |
| Other submission files | [`highlights.docx`](paper/highlights.docx), [`vitae.docx`](paper/vitae.docx) (to fill in), [`figures/`](paper/figures/) |
| What changed since the last version you read | [`paper/CHANGES.md`](paper/CHANGES.md) |
| What is still open | [Open points](#open-points) |

## Main results
| Comparison (OnePlus 15R, on battery) | Baseline | Ours | Ratio | Evidence |
|---|---|---|---|---|
| Against the engine we started from (documented settings) | 5.46 tokens/s | 6.67 | 1.22 (95% CI 1.16–1.28) | 6 repetitions, Section 7.1 |
| Ablation with one binary, Base against Full | 5.35 | 7.13 | 1.33 (1.31–1.35) | 6 rounds, Section 7.3 |
| Against BigMoeOnEdge 0.60.0, best setting found | 5.72 | 7.40 | 1.29 (1.20–1.39) | 3 rounds, exploratory, Section 7.9 |

Do not quote these without their conditions: one phone, one model, a warm phone at its sustained clock, CPU only.

## What is where
| Folder | Content |
|---|---|
| `paper/` | Manuscript, figures, change list |
| `analysis/` | Scripts that recompute the numbers of the paper |
| `engine/` | Patches against BigMoeOnEdge `74ba18f` and its llama.cpp `0e8c83e`, compiler, flags, checksums ([`BUILD.md`](engine/BUILD.md)) |
| `device/` | Phone scripts and prompts of the December campaigns |
| `results/december/` | Ablation, other prompts, long prompts: every run |
| `results/release-0.60.0/` | Comparison with BigMoeOnEdge 0.60.0: every run |
| `moe-phone/` | The September record: head-to-head, single techniques, device probes, routing traces, notes |
| `CLAUDE.md`, `RESEARCH_METHOD.md` | Working rules: how a number may enter the paper |

The binaries used in the paper are attached to the release [`engine-0027`](../../releases/tag/engine-0027). The model file is
`Qwen3-30B-A3B-Q4_0.gguf` (17,379,988,032 bytes); get it from its publisher.

## Recompute the numbers
```
pip install -r requirements.txt
python analysis/stats_head_to_head.py                    # Tables 11, 12, C.2
python analysis/stats_ablation.py                        # Tables 13, 14, C.3
python analysis/stats_v060.py                            # Section 7.9
python analysis/replay_policies.py q 1000,2000,4000,5000 # Table 7
python analysis/check_sizing_rule.py OLMoE-1B-7B-0924-q4_0   # Eq. (2) on one test model
python analysis/fig09_december.py                        # Fig. 9
python analysis/summarize_december.py results/december/bmoe_paper2_long_20261226_214517
python moe-phone/gates/claims_check.py                   # September claims against their files
```
Not every table and figure has its script here yet; see below.

## Rules for changing the paper
1. A number enters the paper only if a file in this repository gives it. Name the script or file in the commit message.
2. Never edit or delete a raw result. Add a new session folder instead.
3. Add a line to `paper/CHANGES.md` for each change of substance, and export the PDF again.
4. Word files cannot be merged. Agree on who is editing `manuscript.docx`, and push before handing over.

## Before submission to the Journal of Systems Architecture
Checked against its [guide for authors](https://www.sciencedirect.com/journal/journal-of-systems-architecture/publish/guide-for-authors) on 29 December 2026:
no page limit, single-column Word file, abstract at most 250 words (ours has 249), 1 to 7 keywords, appendix tables numbered by letter.
- [ ] Yellow placeholders in the manuscript: authors, street address and PIN code, CRediT roles, data link.
- [ ] `vitae.docx`: biography of at most 100 words and a photograph for each author.
- [ ] Data: the journal requires a repository that it can open, with a link, or a reason why not.
- [ ] Figures: line drawings are asked for at 1,000 dpi or as vector files. Only Fig. 9 meets this; the others are at about 600 dpi.
- [ ] The declarations tool of the publisher, completed by the corresponding author.
- [ ] The author list must be final: later changes need the editor's approval.

## Open points
- [ ] Author list, affiliations and CRediT roles (highlighted in the manuscript).
- [ ] Every author confirms the competing-interest, funding and AI-use statements.
- [ ] Scripts still missing: Figs. 1–8 and 10–14, the sweep behind Table 8 and Fig. 5, and the pooled fits of Section 7.6.
      They were written outside this repository; add them, or keep the wording of "Data availability" as it is.
- [ ] `CMakeCache.txt` of the engine build, if the build machine still has it.
- [ ] The comparison with release 0.60.0 rests on three rounds for its best setting. Six rounds with pinned threads for both would settle it.
- [ ] Energy was not measured (no USB power meter).
- [ ] Before making the repository public: check the license notes below and archive a release with a DOI.

## Notes
- The manuscript was rebuilt from the PDF of version 3, because its Word file was not at hand. A word-by-word comparison showed only the
  changes listed in `paper/CHANGES.md`.
- The serial number and local network address of the phone are masked (`PHONE_SERIAL`, `PHONE_IP`) in scripts and logs. Nothing else in the logs was changed.
- License: Apache 2.0 for our own scripts and patches. BigMoeOnEdge is Apache 2.0 and llama.cpp is MIT. The evaluation text in
  `moe-phone/results/2026-09-19/e6_corpus/` contains excerpts from Wikipedia, the Python standard library and a public conversation dataset, under their own terms.
