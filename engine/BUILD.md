# Engine build bmoe-i8mm-0027

`bmoe-cli` md5 `3c8adf7119496f38a14229fa8673ec60` (all files: `MD5`). Same binary as the 2026-09-19 head-to-head log.

## Source
| part | base | change |
|---|---|---|
| engine (`cli/`, `core/`) | github.com/Helldez/BigMoeOnEdge @ `74ba18f` | `bmoe-0027-engine-vs-74ba18f.patch` |
| ggml (`third_party/llama.cpp`) | github.com/Helldez/llama.cpp @ `0e8c83e512b99ccf83e50798b86f0b0ec40a7b0a` | `bmoe-0027-ggml-vs-0e8c83e5.patch` |

Apply each with `git apply` at its repository root. Checked 2026-12-25: each patch reproduces the working tree exactly
(line endings normalised to LF).

The link from this source to the binary is indirect: no source file is newer than the binary, and the flags and hooks
the patches add are present in it. It has not been rebuilt and compared byte for byte.

## Toolchain (read from the binary)
- NDK r30, build 16248370; clang 21.0.0 (r574158c); LLD 21.0.0; Android API level 29; arm64-v8a

## Flags
- From `cmake-configure-i8mm-2026-09-17.log` (same i8mm target, configured two days before 0027):
  `CMAKE_BUILD_TYPE=Release`, ggml-cpu `-march=armv8.6-a+dotprod+i8mm+fp16`, GGML_NATIVE off, SVE and SME not used.
- **To confirm from the Linux build machine:** `BigMoeOnEdge/build-android-i8mm/CMakeCache.txt`. The exact 0027 configure
  command is not on this drive. In particular check GGML_OPENMP, GGML_OPENCL and BMOE_GX_SRC (the optional GPU tier, unused
  by the Paper 2 setups; its source is `moe-phone/host/gpu_ffn`).
