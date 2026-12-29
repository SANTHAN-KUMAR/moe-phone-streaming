# Our engine vs the current baseline (BigMoeOnEdge v0.60.0), OnePlus 15R, night of 2026-12-26/27

Qwen3-30B-A3B Q4_0, same model file and 34-token prompt, 256 tokens per run, on battery, awake, CPU only. Script and rule fixed before the
main test: `../../device/release-0.60.0/bmoe_v060_h2h.sh`. All 27 rows valid. Decisive = SE/|mean| < 0.5 and the same sign in all but at most one round.

| session | arm | n | tok/s (sd) | compute / mgmt / stall ms | ours is | |
|---|---|---|---|---|---|---|
| main (pre-registered) | **ours** (0027, Full) | 6 | **7.687** (0.295) | 76 / 25 / 28 | | |
| | v0.60 documented command, same memory limits | 6 | 4.330 (0.124) | 112 / 57 / 62 | 1.78x | decisive, 6/6 |
| | v0.60 `--auto`, after two practice runs | 6 | 4.169 (0.062) | 104 / 51 / - | 1.84x | decisive, 6/6 |
| follow-up (added after 11 main rows) | **ours** | 3 | **7.403** (0.212) | 81 / 26 / 28 | | |
| | v0.60 `--no-cache-discard --no-cache-pin` | 3 | 5.722 (0.173) | 108 / 18 / 49 | **1.29x** | decisive, 3/3 |
| | v0.60 `--no-cache-discard` | 3 | 5.513 (0.287) | 107 / 20 / 54 | 1.34x | decisive, 3/3 |

**Number to use: 1.29x against the best v0.60 setup we found, CPU decode.** Quote 1.78x only together with it, as "against its documented command".

## Reading it
- Much of 1.78x is v0.60's default of offering its cache to Android (`--cache-discard`): 653-1510 experts lost per run in the rows checked. Under this
  phone's memory pressure that costs speed; its authors found it neutral on their phone.
- Of the 1.29x, about 27 of the 40 ms per token saved is compute, most likely from pinning threads to cores, which is a known technique; 21 ms is
  less waiting on flash. **v0.60 is 8 ms faster than us at cache management**, which is worth learning from.
- `--no-cache-discard` asks for a locked cache, but Android refused in all 3 runs, so both follow-up arms ran in ordinary memory. In one of them v0.60's
  own brake halved its cache mid-run.

## Limits
- CPU only: this build has no NPU backend, so v0.60's fast NPU prefill is not represented. One phone, one model, one prompt.
- Different compilers (v0.60: NDK 28; ours: NDK 30) and llama.cpp versions. The two engines' texts differ; each is identical to itself.
- The follow-up has 3 rounds and was added after seeing part of the main result, so it is a sensitivity check. A paper needs it re-run with 6
  rounds and the setup fixed in advance, and with thread pinning given to v0.60 as well.

## v0.60's own speed prediction (`--auto`, 6 main rows)
Predicted 0.173-0.185 s/token, measured 0.235-0.245: **21-28% too optimistic every time**, although it had this model's routing from earlier runs and its
hit-rate estimate was close (87% credited, 85% measured in the row checked). So the miss is in the cost per token, not in the cache.
