# Bringing Billion-Parameter LLMs to the Pocket

Paper, engine patches, scripts and raw data for running an unmodified 30-billion-parameter mixture-of-experts model
(Qwen3-30B-A3B, 17.4 GB) on an unrooted 12 GB Android phone by reading experts from flash.

**This repository is the single source for the paper.** Pull before you review or edit, and push when you are done.

| Start here | |
|---|---|
| The paper | [`paper/manuscript.docx`](paper/manuscript.docx) (edit this), [`paper/manuscript.pdf`](paper/manuscript.pdf) |
| Supplementary file (Appendices A to E) | [`paper/supplementary_material.docx`](paper/supplementary_material.docx), [PDF](paper/supplementary_material.pdf) |
| Other submission files | [`highlights.docx`](paper/highlights.docx), [`vitae.docx`](paper/vitae.docx) (to fill in), [`figures/`](paper/figures/) |
| Reproducibility | [Map from the appendices to the data and code](#reproducibility) |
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

## Reproducibility

The [supplementary PDF](paper/supplementary_material.pdf) describes the campaigns, commands, statistical tables and literature search. Use the links below to find the detailed results and the records behind them.

| Appendix | Supporting files |
|---|---|
| A. Campaigns | [September results](moe-phone/results), [December ablation and prompt campaigns](results/december), [release 0.60.0 comparisons](results/release-0.60.0). These directories include exploratory, stopped and excluded runs where retained. |
| B. Commands and prompts | [September head-to-head script](moe-phone/device/bmoe_h2h.sh), [its 24 run logs and per-token CSVs](moe-phone/results/2026-09-19/bmoe_h2h/bmoe_h2h_ab_20260919_2155), [as-run December ablation script](device/december/bmoe_paper2_as_run_for_ablation.sh), [December prompts](device/december/prompts), [release 0.60.0 scripts](device/release-0.60.0), [head-to-head binaries](../../releases/tag/engine-0027), and [build notes](engine/BUILD.md). |
| C. Statistical tables | [Head-to-head statistics](analysis/stats_head_to_head.py), [September paired comparisons](analysis/verify_september.py), [ablation statistics](analysis/stats_ablation.py), [December cross-checks](analysis/verify_december.py), [release 0.60.0 statistics](analysis/stats_v060.py). |
| D. Single-factor experiments | [Core placement](moe-phone/results/2026-09-17/bmoe_pin2), [cache size](moe-phone/results/2026-09-17/bmoe_cache), [segmented LRU](moe-phone/results/2026-09-18/bmoe_slru_decode), [prefetch variants](moe-phone/results/2026-09-18/bmoe_specadopt), [combined September campaign](moe-phone/results/2026-09-18/bmoe_stack), and [cross-checks](analysis/verify_other.py). |
| E. Literature search | The [supplementary PDF](paper/supplementary_material.pdf) records the December search date, queries and screening limits. The repository also contains [earlier September search notes](moe-phone/research/2026-09-19_novelty_search.md). The December search-result lists are not archived here. |

The [five model routing traces](moe-phone/results/2026-09-16) are the `traces_*_llamacpp.npz` files with matching JSON metadata. See [cache replays](analysis/replay_policies.py), the [cross-model sweep](analysis/cross_model_sweep.py), and the [figure source](analysis/figures.py). The original model weights are available from their publishers. See the build notes for the retained configuration log and the limits of reproducing the exact build.

## Recompute the numbers
```
pip install -r requirements.txt
python analysis/figures.py                    # all 14 figures (or: figures.py 7 9)
python analysis/stats_head_to_head.py         # Tables 11, 12, C.2
python analysis/stats_ablation.py             # Tables 13, 14, C.3
python analysis/stats_v060.py                 # Section 7.9
python analysis/replay_policies.py q 1000,2000,4000,5000   # Table 7
python analysis/cross_model_sweep.py          # Table 8 and the data of Fig. 5
python analysis/verify_september.py           # Sections 6.4, 7.1, 7.6, Table C.2
python analysis/verify_december.py            # Sections 7.3 to 7.8, Tables 15, 16
python analysis/verify_other.py               # Sections 3.2, 4.3, 4.6, 9.2, Tables 9, D.1
python moe-phone/gates/claims_check.py        # September claims against their files
```
The `verify_` scripts print each number next to the value in the article (in brackets where it is given).

## Rules for changing the paper
1. A number enters the paper only if a file in this repository gives it. Name the script or file in the commit message.
2. Never edit or delete a raw result. Add a new session folder instead.
3. Add a line to `paper/CHANGES.md` for each change of substance, and export the PDF again.
4. Word files cannot be merged. Agree on who is editing `manuscript.docx`, and push before handing over.

## Before submission to the Journal of Systems Architecture
Checked against its [guide for authors](https://www.sciencedirect.com/journal/journal-of-systems-architecture/publish/guide-for-authors) on 29 December 2026:
no page limit, single-column Word file, abstract at most 250 words (ours has 249), 1 to 7 keywords, appendix tables numbered by letter.
- [ ] `vitae.docx`: biography of at most 100 words and a photograph for each author.
- [x] Data: this repository is public and linked in "Data availability".
- [x] Figures: all 14 are supplied as vector PDF with embedded fonts, and as PNG.
- [ ] The declarations tool of the publisher, completed by the corresponding author.
- [ ] The author list must be final: later changes need the editor's approval.

## Open points
- [ ] Authors confirm the author list, affiliations and contribution roles.
- [ ] Every author confirms the competing-interest, funding and AI-use statements.
- [ ] `CMakeCache.txt` of the engine build, if the build machine still has it.
- [ ] The comparison with release 0.60.0 rests on three rounds for its best setting. Six rounds with pinned threads for both would settle it.
- [ ] Energy was not measured (no USB power meter).
- [ ] Optional: archive a release on Zenodo, so that the data has a DOI to cite.

## Notes
- The manuscript was rebuilt from the PDF of version 3, because its Word file was not at hand. A word-by-word comparison showed only the
  changes listed in `paper/CHANGES.md`.
- The serial number and local network address of the phone are masked (`PHONE_SERIAL`, `PHONE_IP`) in scripts and logs. Nothing else in the logs was changed.
- License: Apache 2.0 for our own scripts and patches. BigMoeOnEdge is Apache 2.0 and llama.cpp is MIT. The evaluation text in
  `moe-phone/results/2026-09-19/e6_corpus/` contains excerpts from Wikipedia, the Python standard library and a public conversation dataset, under their own terms.
