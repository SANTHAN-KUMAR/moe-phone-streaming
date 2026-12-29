# Paper 2 runs on the OnePlus 15R, 2026-12-25/26

Engine `bmoe-i8mm-0027` (md5 3c8adf71…), model Qwen3-30B-A3B-Q4_0.gguf, 256 tokens per run, on battery, phone awake,
Wi-Fi adb. Protocol as in `bmoe_h2h.sh`. All 60 runs in the tables (30 + 18 + 12) exited 0 and none was dropped. Within each prompt, every setup produced
identical text; the essay text is also identical to the "stack" text of the 2026-09-19 head-to-head.
"Decisive" is the rule used for the head-to-head: SE/|mean difference| < 0.5, and the sign holds in all but at most one round.

## 1. Ablation (essay prompt, 34 tokens; 6 rounds, order reversed every other round)
| setup | tok/s mean (sd) | compute / stall / cache mgmt ms per token | hit % | MiB read per token | cache MiB |
|---|---|---|---|---|---|
| Base | 5.355 (0.046) | 107.5 / 53.3 / 26.0 | 78.0 | 193.8 | 4000 |
| A    | 5.850 (0.103) | 88.3 / 45.3 / 37.3 | 78.0 | 193.8 | 4000 |
| B    | 6.785 (0.251) | 85.5 / 36.3 / 25.8 | 83.7 | 136.1 | 4774 |
| C    | 7.063 (0.142) | 85.0 / 34.2 / 22.3 | 85.2 | 120.5 | 4771 |
| Full | 7.131 (0.100) | 84.7 / 28.5 / 26.8 | 86.4 | 137.0 | 4710 |

| step | tok/s | % | SE | rounds with same sign | |
|---|---|---|---|---|---|
| A - Base | +0.495 | +9.2 | 0.043 | 6/6 | decisive |
| B - A | +0.936 | +16.0 | 0.061 | 6/6 | decisive |
| C - B | +0.278 | +4.1 | 0.126 | 5/6 | decisive |
| Full - C | +0.069 | +1.0 | 0.081 | 4/6 | **not resolved** |
| Full - Base | +1.777 | +33.2 | 0.041 | 6/6 | decisive |

## 2. Different prompts (3 rounds)
| prompt (tokens) | B tok/s | Full tok/s | Full - B | |
|---|---|---|---|---|
| code (52) | 6.058 | 6.311 | +4.2%, 2/3 rounds | not resolved |
| maths (93) | 5.465 | 6.041 | +10.5%, 3/3 | decisive |
| Hindi (153) | 6.281 | 6.845 | +9.0%, 3/3 | decisive |

## 3. Long prompts (3 rounds, one session on 2026-12-26, 21:49-22:27)
| prompt (tokens, context) | B tok/s (sd) | Full tok/s (sd) | Full - B | prefill tok/s B / Full | time to first token | |
|---|---|---|---|---|---|---|
| long500 (525, 2048) | 5.966 (0.372) | 6.222 (0.280) | +4.3%, 3/3 rounds | 16.4 / 16.9 | about 47 s | decisive |
| long2000 (1853, 4096) | 4.376 (0.177) | 4.502 (0.039) | +2.9%, 2/3 rounds | 15.8 / 15.8 | about 133 s | **not resolved** |

Time to first token includes loading the model. Full does not change prefill speed. This session replaces the partial one from the night
before (6 of 12 runs, stopped by the battery guard), which is in the folder but not pooled: B/Full 6.17/6.24 on long500 (n=2 each) and
4.50/4.72 on long2000 (n=1 each).

## 4. Energy: not run (no USB power meter).

## Things to state or keep in mind
- **Base is not the September reference.** Here Base is engine 0027 without the added flags; in September it was the separate
  `bmoe-ref` build. The phone has also moved from Android 16 to 17, so do not mix absolute numbers between sessions.
- The cache in B, C and Full is sized from free memory, so it varied (4621-5000 MiB in the ablation, 4392-5000 over all
  sets) and never matched exactly. The one 5000 MiB
  row is B round 1, which is also B's fastest and the only round where C did not beat B.
- The ablation ran on the unlocked home screen. The different-prompt set ran on the lock screen, with the display held on
  by a cancelled touch every 5 s (about 15 ms each). The long-prompt set started unlocked on the home screen after a restart.
  B and Full share the same conditions within each set.
- The CPU clocks were below the hardware maximum before nearly every run (as in September), so these are sustained speeds.
- `long2000` came out at 1,853 tokens, not exactly 2,000.

## Files
- Data: `bmoe_paper2_ablation_20261225_225328`, `..._prompts_20261226_000023`, `..._long_20261226_214517`. Each has .csv, .err and
  .out per run plus log.txt. `{ablation,prompts,long}_summary.json`: scored rows.
- `..._long_20261226_003840`: the partial long-prompt session (valid runs, superseded).
- `*_STOPPED_*`, `refused_*` and the smoke test: aborted or check-only sessions, kept for completeness. Not data.
- `../../device/december/`: scripts and exact prompts. `bmoe_paper2_as_run_for_ablation.sh` is the version the ablation used;
  later changes only affect screen holding, the starting-memory check and what happens at the battery guard.
- `../../analysis/summarize_december.py`: scorer. `../../engine/`: source patches, NDK version and flags, with what is still unconfirmed.
