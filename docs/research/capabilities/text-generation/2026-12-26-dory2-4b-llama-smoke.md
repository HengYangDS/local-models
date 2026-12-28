---
subject: local-models:research:text-generation:2026-12-26-dory2-4b-llama-smoke
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-generation.md
---

# Dory 2.0-4B on a llama.cpp build with dory2 support (2026-12-26)

The date is local time (UTC+8); times below are UTC unless a local one is said. The GGUF
`NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16.gguf` (8,243,634,912 bytes, 7.68 GiB) under
`build/runtime/models/text/dory2-4b-bf16/` did not load on the installed `llama-server` 1.2.0
(build 13368), which answered `unknown model architecture: 'dory2'` on 2026-12-24
(`build/evidence/text-generation/tickets-20261224/dory-load.out`). On 2026-12-26 the fork
branch `shan18/llama.cpp` `nemotron-academia`, which carries the draft pull request
ggml-org/llama.cpp#32766 ("Add Dory 2.0 support") and its dependency #32765, was built on this
host; the model loaded and ran three smoke prompts in a host ticket. The model is not in
`catalog/models.toml`.

## Build

- **Source.** The tarball of `shan18/llama.cpp`, branch `nemotron-academia`
  (`build/runtime/work/llama-dory2.tar.gz`, 39.5 MiB, written 11:54Z). The branch carries
  #32766 and #32765 (rectangular gated delta net states); the GitHub API reported its head
  `957aeb2e512bf105175ef5992d61d4e1842c9755` (`github-branch-nemotron-academia.json`, and
  `github-pr-32766.json` and `github-pr-32765.json`, all under
  `build/evidence/text-generation/dory2-llama-smoke-20261226/`). The tarball has no git
  metadata, so the source is named by that head, not by a commit inside the tree.
- **Build.** cmake 4.5.2 with Ninja, AppleClang 21.0.0.21000503 for Darwin arm64:
  `-DCMAKE_BUILD_TYPE=Release -DGGML_METAL=ON -DLLAMA_CURL=OFF -DLLAMA_BUILD_TESTS=OFF
-DLLAMA_BUILD_EXAMPLES=OFF`, targets `llama-server` and `llama-cli`, in
  `build/runtime/work/llama-dory2/build/bin/` (ignored by Git). The toolchain versions are in
  `build/runtime/work/llama-dory2/build/CMakeCache.txt`.
- **Version string.** `llama-server --version` reports `1.2.0-dev (build 299, commit 92b3f66)`.
  The commit string is the enclosing local-models commit (`92b3f66`), not the llama.cpp head,
  because `cmake/build-info.cmake` runs git in the source directory, which sits inside this
  repository, and `build/runtime/work/llama-dory2/build/common/build-info.cpp` records the
  result; the source is the branch head above.
- **Ticket.** `build/runtime/work/llama-dory2-build.log`: queued 11:55:44Z, admitted 12:46:27Z,
  released 12:47:56Z exit 0.

## Run

- **Ticket.** `build/runtime/work/dory2-smoke/ticket-2.log`: queued 13:44:22Z, admitted 14:18:19Z,
  released 14:19:28Z exit 0. An earlier ticket (`ticket.log`) queued 12:50:42Z was interrupted
  while waiting and released 13:42:02Z exit 130 with no admission.
- **Command.** `llama-server -m <model> -c 8192 -ngl 99 --jinja --no-webui --host 127.0.0.1 --port <free>`
  through the local script `build/runtime/work/dory2-smoke/smoke.py`, which asks the three text
  prompts of the `llama-smoke` evaluation (`zh-short`, `math`, `code`; 700-token cap,
  temperature 0.7, top_p 0.8, `cache_prompt` false) through `/v1/chat/completions`. There is no
  vision case: the package has no projector.
- **Evidence.** `build/evidence/text-generation/dory2-llama-smoke-20261226/report.json` and
  `server.log` beside it (both ignored by Git).

## Result

| Case     | Thinking | Wall   | Prompt              | Generation          | Resident | Note                                |
| -------- | -------- | ------ | ------------------- | ------------------- | -------- | ----------------------------------- |
| zh-short | off      | 2.9 s  | 31 tok, 61.6 tok/s  | 61 tok, 25.3 tok/s  | 8.58 GiB | stopped normally; answer correct    |
| math     | on       | 29.0 s | 51 tok, 199.6 tok/s | 700 tok, 24.3 tok/s | 8.73 GiB | hit the 700-token cap in reasoning  |
| code     | off      | 27.7 s | 58 tok, 225.5 tok/s | 700 tok, 25.5 tok/s | 8.92 GiB | hit the 700-token cap; answer given |

- **Load.** Ready in 9.1 s at an 8,192-token context with 4 slots and a unified KV cache
  (`n_threads = 6`, Metal). The largest of the three `rss_bytes` samples, taken after each
  case, is 9,578,545,152 bytes (8.92 GiB) at the code case; the script does not sample a peak.
- **zh-short** stopped normally with a one-sentence MoE answer (61 tokens).
- **math** used the whole 700-token budget inside `reasoning_content` and returned an empty
  `content` (`finish_reason` `length`); the reasoning text reached the units-digit pattern of
  powers of 3 without stating the units digit of 3^100 (it gave 2187 for 3^7).
- **code** hit the 700-token cap after writing a `chunk` implementation and its test cases
  (`content` 1,133 characters).
- **Chat template.** The server log notes that the template supports preserving reasoning and
  that it is enabled by default.

## Limits and unproved

- One run on this Mac (128 GiB unified memory, Metal), three unscored prompts at an 8,192-token
  context. No figure for the RTX 6000 Pro.
- The build is a draft pull request pending #32765; it is not in the installed `llama-server`
  1.2.0 and not in Homebrew. A rebuilt branch can differ.
- The math and code answers stopped at the 700-token cap, so neither is a complete answer, and
  the `answer-score` rubric was not applied.
- The package has no weights record or `local-models verify` entry; it is not in the catalog.
- Long context, other prompts and other quantisations were not tried.
