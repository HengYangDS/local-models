## Why

A whole-repository audit on 2026-12-17 (ponytail-audit) and the capability-layout Change's
script-freeze rule exposed defects that predate this Change: a Chinese answer parser that named
a class a denial had ruled out, a report field that was never filled, output paths derived by
string replacement that could write over their own input, a host-memory check copied into two
scripts, an OCR snapshot chosen by directory order instead of the catalog's pin, a replay
ledger shared by two runs of the same day, hand-parsed command lines, crashes on empty input,
and duplicated imports in twenty scripts. The owner asked on 2026-12-17 for the ideal end state,
fixing what should be fixed with a whole-repository view and at the essence
(「你自行做最佳决策，要求应修尽修，全局视角，上位本质优化，追求理想终态」).

## What Changes

- `local_models.core.host` holds the host's swap and memory-pressure readings once, and
  `video_eval.py` and `music_eval.py` import it instead of carrying their own copies.
- `local_models.core.paths.derived` derives a sibling report path and refuses when the name
  does not change; the video and music scripts use it for their judge, listen, transcripts and
  rated reports.
- `catalog.Model.snapshot()` is the one place that maps a catalog model and its pinned revision
  to its Hugging Face cache snapshot; the OCR script and the pipeline runner use it.
- The sound script reads a denial as covering the rest of its clause, so "没有雨声" is silence
  and "不是狗叫，是警笛" is a siren; the recorded 2026-12-10 run's numbers are unchanged by this
  (111 denial answers name no class).
- The multimodal embedding report records the picture token counts it observes, instead of a
  null field.
- The live replay writes each run's seconds to its own ledger, so a second run the same day
  neither reads the first run's rows nor appends to them.
- The review page substitutes its four placeholders in one pass; the card data can no longer
  trigger a later replacement.
- Product modules use `argparse` where they hand-parsed arguments, refuse an empty input where
  they crashed, and drop the `--selftest` entry points that duplicate tests.
- Measurement scripts lose their duplicate imports and repeated path inserts.
- `tests/capabilities/test_declarations.py`, `AGENTS.md` and the `evaluations` spec name the
  shared core modules a script may import; `DR-0001` records the dated amendment to its
  script-freeze rule.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `evaluations`: the suite's static check of scripts names the shared core modules those
  interpreters can load, and a derived report path has one owner that refuses to equal its
  input.

## Impact

- No declared model choice, catalog pin or evaluation name changes.
- The recorded evidence of the 2026-12-10 sound run is unaffected by the parser fix; no
  measurement is re-run.
- `local_models.core.catalog` and `local_models.core.host` join the modules a measurement script
  may import and that the oldest runtime must compile.
- `symphron_samples` no longer has `--selftest`; `reorder_regions` no longer has `--selftest`.
