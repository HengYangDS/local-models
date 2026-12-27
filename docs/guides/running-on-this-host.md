---
subject: local-models:guide:running-on-this-host
role: how-to
state: canonical
relations:
  constrained_by: ../governance/evidence.md
---

# Running on this host

What to know before running a model or an evaluation here: how each capability is started, the
host's hard constraints, the measurement methods that worked, what this host does not have, and
the licences. Which model to use is in [the capability pages](../reference/capabilities/README.md);
where each runtime lives and at which version is `catalog/runtimes.toml`.

## Start an evaluation

```bash
local-models eval
local-models eval <capability>
local-models eval <capability> <evaluation> [its own options]
```

With no names the command lists every evaluation, the interpreter it runs in (a declared
runtime, this Python, or in process) and whether it needs a ticket. A script runs in its
runtime's interpreter with `-I`; its options and output are described in the script's own
docstring, and its output goes under `build/evidence/`. An evaluation marked `ticket` refuses to
start outside a host ticket and prints the command that queues it (exit 75).

Direct use, without an evaluation:

- Text, tools, long context: `ollama run` with the `id` of the model that
  `[text-generation]` chooses in `catalog/capabilities.toml`; for the longest contexts, llama.cpp's
  `llama-server`.
- Images: Ollama chat with `images`. Native video: `llama-server --video-fps 1 --media-path <dir>`.
- Speech recognition, alignment, synthesis and audio understanding: the mlx-audio interpreter.
- Layout parsing with coordinates: `local-models eval document-ocr pipeline`, which starts
  `python -m mlx_vlm.server` and runs `glmocr parse` against it.

## The host's hard constraints

1. **Memory is read at entry, before a load and during a run.** The entry readings are the
   host's rule 9 in `~/projects/agent-rules/rules/AGENTS.md`; this repository keeps
   no copy of its numbers. Before starting `llama-server`, the harness refuses a package whose
   GGUF files and `LOAD_MARGIN_MIB` do not fit in the memory `vm_stat` shows available (free,
   file-backed and purgeable pages): on 2026-12-19 a Nemotron 120B load took swap from 4.8 GB to
   18.5 GB, and the pressure watchdog stopped it only after. While a run goes on, the evaluations
   stop at 32 GiB of swap or at pressure level 2 and record `kill_reason`; this host has reached
   pressure 2 with about 15 GB of swap.
2. **Defaults sized by total memory are lowered first.** ACE-Step picks a VAE decode window of
   2,048 frames from total memory (34 GB for one song) and LTX's VAE budget defaults to half of
   unified memory (64 GB). The evaluations set `ACESTEP_MLX_VAE_CHUNK=512` and
   `LTX2_VAE_DECODE_BUDGET_GB=16` themselves; set them when running either tool directly.
3. **GPU work takes a host ticket.** Run the heavy evaluation once without one: it refuses and
   prints the exact `ethos host run --wait 14400 --root <this repository> -- ...` command, with
   the repository's Python in place of `local-models`, which is on `PATH` only inside the
   repository's environment. The
   `queue-ticket.py` helper in `~/projects/agentic-workstation-notes/libexec/` wraps it with the
   memory readings and the queue times; it needs `ETHOS_ACTOR` set and `ethos` on `PATH`, which
   the repository's mise environment puts there (`mise exec -- ...`). Read the queue file
   (`~/Library/Application Support/ethos/host-admission/v1/*.json`, its `since`) right after
   queueing, and send START and DONE, with the queue, admission and release times, to the
   session that keeps the host admission record. How many tickets a session may hold and which
   steps may share one are the host admission rules, not this page. `queue-ticket.py` runs the
   command in the foreground under the ticket and exits with the command's status after the ticket
   is released. A background shell task can be ended while the ticket is still queued (on 2026-12-26
   a smoke ticket's wait was cut at 51 m 19 s with exit 130 before admission); when the wait may
   outlast the task, start the helper detached (`subprocess.Popen(..., start_new_session=True,
stdin=DEVNULL)` with its stdout and stderr in a file) and wait for `RELEASED` in the helper's
   `--log` file in a separate loop.
4. **A shared resident model is shared settings.** One Ollama runner serves several callers
   (the consumers' pins are in `catalog/consumers.toml`), and an evaluation here that calls Ollama
   is one more. Look at all callers together:
   - Keep-alive: every request with `keep_alive` resets the runner's keep time, and the last
     caller wins (Ollama 0.40.22, `server/sched.go` lines 551 to 552). So every declared caller
     sends the one value the catalog declares (`runtimes.ollama` `keep_alive`), and `doctor`
     reports one that sends another. The evaluations here send their own (2 or 10 minutes), and
     `answer-score` unloads each Ollama model when it is done, Hindsight's too if it was the one
     scored.
   - Runner options: a request whose `num_ctx`, `num_batch` or `draft_num_predict` differs from
     the loaded runner makes Ollama reload it whole (log line `runner options changed`). Judge
     by the llama-server arguments in Ollama's log, not by the other caller's configuration
     (Hindsight's `num_batch` is in its code).
   - Parallel slots: with `OLLAMA_NUM_PARALLEL=1` every caller waits in one queue, and another
     caller's long request can time out a short one.

   Before changing a shared resource, list all its callers and unloaders (Ollama's log,
   `lsof -i :11434`, each caller's configuration). `local-models doctor` compares the callers
   declared in `catalog/consumers.toml` with the runtime's declared value, and reports differing
   values when it declares none.

5. **Wall-clock time does not compare across batches.** The same model with the same settings
   varies by up to a factor of two with the disk cache and concurrency (an LTX-2.3 4-second clip
   took 49 s and 109 s, almost all of the difference in loading weights). Compare per-step times
   from runs made back to back in one ticket.

## Measurement methods that worked

- **One process per item under `/usr/bin/time -l`**, reading `peak memory footprint` and
  `maximum resident set size`; swap and pressure read inside the process as well.
- **Comparisons in one ticket:** the two generations or settings run back to back.
- **A judge model checked by eye:** the local Qwen4 answers yes or no per question, and the same
  questions go to a clip made from another prompt, so a judge that says yes to everything is
  caught. The judge is strict: LTX-2.5 scored 16 of 24, and 7 of its "no" answers were
  overturned by looking, so a reported number is read with the visual check.
- **First-frame PSNR:** frame 0 against the input image, to tell whether image-to-video kept it.
- **Same-seed reruns:** compare the SHA-256 of the outputs. LTX reproduces; ACE-Step does not.
- **The GLM-OCR SDK against a local model:**
  `glmocr parse --mode selfhosted --layout-device cpu --set pipeline.ocr_api.api_url http://127.0.0.1:8973/v1/chat/completions --set pipeline.ocr_api.model <absolute path of the GLM-OCR snapshot> --set pipeline.layout.model_dir PaddlePaddle/PP-DocLayoutV3_safetensors`.
  The model must be the snapshot path: `glm-ocr` makes mlx-vlm's server treat it as a repository
  to download and answer 400. `document-ocr pipeline` builds this command.

## Not on this host

Named in surveys only; not downloaded or not run, so not verified:

- Text and vision: Qwen3.8-Flash-Next, Qwen3-VL-30B-A3B.
- Speech: Fun-ASR-Nano, SenseVoiceSmall, VoxCPM2, Qwen2.5-Omni-7B (no MLX implementation here),
  Gemma 4 12B Unified.
- Music: Stable Audio 3 Small, ACE-Step XL 4B.
- Retrieval: harrier-oss-v1-27b, KaLM-Embedding-Gemma3-12B, jina-embeddings-v5-omni-nano,
  Qwen3-Reranker-0.6B.
- OCR: PaddleOCR-VL-1.8, dots.ocr, MinerU 2.5.
- Image: Qwen-Image. Video: Wan 2.2 TI2V-5B.

## Licences

Each model's licence is its `licence` in `catalog/models.toml`. The ones that restrict use:

- `jina-reranker-v3-5`: CC-BY-NC-4.0, no commercial use.
- `embeddinggemma-2-4bit` and `gemma-3-12b-it-4bit`: Gemma Terms of Use; read the terms.
- `ltx-2-5-q8` and `ltx-2-3-q8`: LTX-2 Community License; organisations above 10 million US
  dollars of annual revenue need a commercial licence; the other terms were not read in full.

## Open, when a need appears

- Picture quality of the two-stage against the distilled video pipeline: only speed and memory
  are compared.
- Video longer than 16 seconds: 16 seconds peaks at 31 GB; longer needs memory measured and the
  watchdog checked.
- Character consistency across clips: needs its own evaluation set.
- Wan 2.2: not planned.
