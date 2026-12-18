"""Measure character error rate for Chinese speech recognition on this machine.

Every Chinese ASR number in the report so far came from speech this machine's TTS made
(2.63% on five sentences), and the one human reading (0.46%) was a single 346-second
concatenation of one AISHELL speaker. Neither says what a Chinese build gets from real
microphone speech. This run measures two human corpora per clip:

- FLEURS cmn_hans_cn, the released test split: read Wikipedia sentences, many voices,
  punctuation in the reference (stripped before scoring).
- AISHELL-1 S0002 (one speaker, 364 clips with transcripts), so the earlier concatenated
  reading can be compared against a per-clip one.

Two models, because the report names 1.7B as the pick but has only ever measured 0.6B:
the pinned `narration-recognizer` (Qwen3-ASR-0.6B, the one filmkit runs) and
mlx-community/Qwen3-ASR-1.7B-bf16 at a fixed revision.

CER is Levenshtein distance over the normalised reference characters divided by their
count, with substitutions, deletions and insertions counted separately: a deletion-heavy
error is truncation, an insertion-heavy one is hallucination, and the two need different
fixes. Language is passed as "Chinese"; one 100-clip subsample also runs with the language
left to the model, to see whether auto-detection costs anything.

`--limit` runs the first N clips only, so a probe can size the real run before it queues.
Model work on the GPU, so it runs through the host ticket.

Surveyed before writing (2026-12-10): tool-survey "中文语音识别字错率评测（FLEURS 中文、逐句 CER）"
found no installed skill, library skill or CLI covering it.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import argparse
import json
import resource
import time
import unicodedata

from local_models.core.paths import evidence, tool_cache

ROOT = evidence("asr-zh")
MODELS = {
    "0.6b": tool_cache("narration-recognizer"),
    "1.7b": f"{ROOT}/models/qwen3-asr-1.7b-bf16",
}
AISHELL_ROOT = evidence("align") + "/real"
OUT = f"{ROOT}/results"


def append_row(path: str | None, row: dict) -> None:
    """Append one finished item to the run's JSONL side file, so a later failure keeps it."""
    if not path:
        return
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def normalise(text: str) -> str:
    """Letters and digits only, NFKC-folded, lowercased: punctuation is not an error."""
    text = unicodedata.normalize("NFKC", text).lower()
    return "".join(ch for ch in text if unicodedata.category(ch)[0] in ("L", "N"))


def edits(heard: str, want: str) -> tuple[int, int, int, int]:
    """(distance, substitutions, deletions, insertions) from want to heard, character-wise."""
    rows, cols = len(want), len(heard)
    # cost[r][c] and the op that produced it, so insertions and deletions stay apart.
    cost = [[0] * (cols + 1) for _ in range(rows + 1)]
    ops = [[None] * (cols + 1) for _ in range(rows + 1)]
    for r in range(1, rows + 1):
        cost[r][0], ops[r][0] = r, "D"
    for c in range(1, cols + 1):
        cost[0][c], ops[0][c] = c, "I"
    for r in range(1, rows + 1):
        for c in range(1, cols + 1):
            if want[r - 1] == heard[c - 1]:
                cost[r][c], ops[r][c] = cost[r - 1][c - 1], "M"
                continue
            best = min(
                (cost[r - 1][c - 1] + 1, "S"), (cost[r - 1][c] + 1, "D"), (cost[r][c - 1] + 1, "I")
            )
            cost[r][c], ops[r][c] = best[0], best[1]
    r, c, subs, dels, ins = rows, cols, 0, 0, 0
    while r > 0 or c > 0:
        op = ops[r][c]
        if op in ("M", "S"):
            subs += op == "S"
            r, c = r - 1, c - 1
        elif op == "D":
            dels += 1
            r -= 1
        else:
            ins += 1
            c -= 1
    return cost[rows][cols], subs, dels, ins


def fleurs(limit: int | None) -> list[dict]:
    audio_root = f"{ROOT}/fleurs/audio/test"
    rows = []
    with open(f"{ROOT}/fleurs/test.tsv") as fh:
        lines = fh.read().splitlines()
    # The stock FLEURS TSV has no header; skip a first line only when it names the columns.
    if lines and ("file_name" in lines[0] or "raw_transcription" in lines[0]):
        lines = lines[1:]
    for line in lines:
        parts = line.rstrip("\n").split("\t")
        if len(parts) < 7:
            continue
        path = f"{audio_root}/{parts[1]}"
        if not os.path.exists(path):
            continue
        rows.append({"path": path, "expected": parts[2], "gender": parts[6], "corpus": "fleurs"})
    rows.sort(key=lambda r: r["path"])
    return rows[:limit] if limit else rows


def aishell(limit: int | None) -> list[dict]:
    transcript = {}
    for line in open(f"{AISHELL_ROOT}/aishell_transcript_v0.8.txt"):
        parts = line.split()
        if len(parts) > 1:
            transcript[parts[0]] = "".join(parts[1:])
    root = f"{AISHELL_ROOT}/aishell/train/S0002"
    names = sorted(n[:-4] for n in os.listdir(root) if n.endswith(".wav"))
    rows = [
        {
            "path": f"{root}/{name}.wav",
            "expected": transcript[name],
            "gender": "FEMALE",
            "corpus": "aishell",
        }
        for name in names
        if name in transcript
    ]
    return rows[:limit] if limit else rows


def run(
    model_name: str,
    cases: list[dict],
    auto: bool = False,
    auto_tail: list[dict] | None = None,
    rows_path: str | None = None,
) -> dict:
    # Imported here so the text rules above (normalise, edits) load in any interpreter.
    import mlx.core as mx
    from mlx_audio.stt.utils import load_audio, load_model

    mx.reset_peak_memory()
    t0 = time.perf_counter()
    model = load_model(MODELS[model_name])
    load_s = time.perf_counter() - t0
    print(
        json.dumps(
            {
                "event": "loaded",
                "model": model_name,
                "seconds": round(load_s, 1),
                "mlx_peak_gb": round(mx.get_peak_memory() / 1e9, 2),
            }
        ),
        flush=True,
    )

    audio_s = gen_s = 0.0
    totals = {"ref_chars": 0, "distance": 0, "subs": 0, "dels": 0, "ins": 0, "empty": 0}
    rows = []
    for index, case in enumerate(cases, 1):
        pcm = load_audio(case["path"], sr=16000)
        audio_s += len(pcm) / 16000
        t1 = time.perf_counter()
        heard = model.generate(
            pcm, language=None if auto else "Chinese", max_tokens=256
        ).text.strip()
        gen_s += time.perf_counter() - t1
        got, want = normalise(heard), normalise(case["expected"])
        distance, subs, dels, ins = edits(got, want)
        totals["ref_chars"] += len(want)
        totals["distance"] += distance
        totals["subs"] += subs
        totals["dels"] += dels
        totals["ins"] += ins
        totals["empty"] += not heard
        row = {
            "path": os.path.basename(case["path"]),
            "corpus": case["corpus"],
            "gender": case["gender"],
            "expected": case["expected"],
            "heard": heard,
            "ref_chars": len(want),
            "distance": distance,
            "cer": round(distance / max(len(want), 1), 4),
        }
        rows.append(row)
        append_row(rows_path, {"model": model_name, **row})
        if index % 25 == 0 or index == len(cases):
            print(
                json.dumps(
                    {
                        "event": "progress",
                        "model": model_name,
                        "done": index,
                        "of": len(cases),
                        "cer": round(totals["distance"] / max(totals["ref_chars"], 1), 4),
                        "audio_s": round(audio_s, 1),
                        "rtf": round(gen_s / max(audio_s, 1e-9), 3),
                    }
                ),
                flush=True,
            )

    # The same clips with the language left to the model, in the same process: if
    # auto-detection costs accuracy, this is where it shows, without a second ticket.
    if auto_tail:
        auto_rows = []
        auto_audio = auto_ref = 0.0
        for case in auto_tail:
            pcm = load_audio(case["path"], sr=16000)
            heard = model.generate(pcm, language=None, max_tokens=256).text.strip()
            auto_audio += len(pcm) / 16000
            got, want = normalise(heard), normalise(case["expected"])
            auto_row = {
                "path": os.path.basename(case["path"]),
                "expected": case["expected"],
                "heard": heard,
                "ref_chars": len(want),
                "distance": edits(got, want)[0],
            }
            auto_rows.append(auto_row)
            append_row(rows_path, {"model": model_name, "part": "auto", **auto_row})
            auto_ref += len(want)
        print(
            json.dumps(
                {
                    "event": "auto_language",
                    "model": model_name,
                    "n": len(auto_rows),
                    "cer": round(sum(r["distance"] for r in auto_rows) / max(auto_ref, 1), 4),
                    "audio_s": round(auto_audio, 1),
                }
            ),
            flush=True,
        )

    result = {
        "model": model_name,
        "auto_language": auto,
        "auto_tail": (
            {
                "n": len(auto_rows),
                "cer": round(sum(r["distance"] for r in auto_rows) / max(auto_ref, 1), 4),
                "rows": auto_rows,
            }
            if auto_tail
            else None
        ),
        "n": len(rows),
        "audio_s": round(audio_s, 1),
        "load_s": round(load_s, 1),
        "gen_s": round(gen_s, 1),
        "rtf": round(gen_s / max(audio_s, 1e-9), 3),
        "cer": round(totals["distance"] / max(totals["ref_chars"], 1), 4),
        "ref_chars": totals["ref_chars"],
        "subs": totals["subs"],
        "dels": totals["dels"],
        "ins": totals["ins"],
        "empty_answers": totals["empty"],
        "mlx_peak_gb": round(mx.get_peak_memory() / 1e9, 2),
        "rows": rows,
    }
    del model
    mx.clear_cache()
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="both", choices=["0.6b", "1.7b", "both"])
    parser.add_argument("--corpora", default="fleurs,aishell")
    parser.add_argument(
        "--limit", type=int, default=0, help="first N clips of each corpus; 0 means all"
    )
    parser.add_argument(
        "--auto", action="store_true", help="score only with the language left to the model"
    )
    parser.add_argument(
        "--auto-tail",
        type=int,
        default=0,
        help="after the main scoring, repeat the first N FLEURS clips with auto-detected language",
    )
    args = parser.parse_args()

    limit = args.limit or None
    corpora = [c.strip() for c in args.corpora.split(",") if c.strip()]
    unknown = [c for c in corpora if c not in ("fleurs", "aishell")]
    if unknown or not corpora:
        parser.error(f"unknown corpora {unknown}; choose from fleurs, aishell")
    cases = []
    for corpus in corpora:
        cases.extend(fleurs(limit) if corpus == "fleurs" else aishell(limit))
    if not cases:
        raise SystemExit("no clips found for the chosen corpora")
    os.makedirs(OUT, exist_ok=True)
    print(
        json.dumps(
            {
                "event": "start",
                "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "cases": len(cases),
                "corpora": corpora,
                "auto": args.auto,
            }
        ),
        flush=True,
    )

    models = ["0.6b", "1.7b"] if args.model == "both" else [args.model]
    for name in models:
        if not os.path.exists(MODELS[name]):
            raise SystemExit(f"model {name} is not at {MODELS[name]}")
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    tail = fleurs(args.auto_tail) if args.auto_tail else None
    results = []
    for name in models:
        rows_path = f"{OUT}/asr_zh-{stamp}-{name}.rows.jsonl"
        result = run(name, cases, args.auto, tail, rows_path)
        result["by_corpus"] = {}
        for corpus in corpora:
            part = [r for r in result["rows"] if r["corpus"] == corpus]
            chars = sum(r["ref_chars"] for r in part)
            result["by_corpus"][corpus] = {
                "n": len(part),
                "cer": round(sum(r["distance"] for r in part) / max(chars, 1), 4),
                "by_gender": {
                    gender: {
                        "n": len(group),
                        "cer": round(
                            sum(r["distance"] for r in group)
                            / max(sum(r["ref_chars"] for r in group), 1),
                            4,
                        ),
                    }
                    for gender in sorted({r["gender"] for r in part})
                    for group in [[r for r in part if r["gender"] == gender]]
                },
            }
        with open(f"{OUT}/asr_zh-{stamp}-{name}.json", "w") as fh:
            json.dump(result, fh, ensure_ascii=False, indent=1)
        results.append(result)
    suffix = "-auto" if args.auto else ""
    out = f"{OUT}/asr_zh-{stamp}{suffix}.out"
    with open(out, "w") as fh:
        json.dump(
            {
                "cases": len(cases),
                "corpora": corpora,
                "results": [{k: v for k, v in r.items() if k != "rows"} for r in results],
                "peak_rss_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2),
                "rows": {r["model"]: r["rows"] for r in results},
            },
            fh,
            ensure_ascii=False,
            indent=1,
        )
    print(
        json.dumps(
            {
                "event": "scored",
                "results": [{k: v for k, v in r.items() if k != "rows"} for r in results],
            },
            ensure_ascii=False,
        ),
        flush=True,
    )
    print(json.dumps({"event": "wrote", "path": out}), flush=True)
    print(
        json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )


if __name__ == "__main__":
    main()
