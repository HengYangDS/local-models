"""Judge one message for symphron: what it is, and a reading draft.

Reads the interface on standard input and answers on standard output; see
`docs/symphron判断接口与样本需求-2026-12-14.md`. Agreement is matched deterministically against the
caller's answer lists (symphron's `conventions.toml`), so a confirmation never depends on the
model; the model is asked only for the kinds that need reading comprehension.

Surveyed 2026-12-14: tool-survey "symphron message judge sidecar" found no installed skill or CLI
for judging a message against a record; the installed symphron command only delivers and stores.

Usage: symphron_judge.py [--model NAME] [--url URL] [--dry-run|--selftest]
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request

DEFAULT_MODEL = "qwen4:35b-a3b-q4_K_M"
DEFAULT_URL = "http://127.0.0.1:11434/api/chat"
KINDS = {"new_instruction", "correction", "question", "unrelated", "ambiguous"}
MODEL_SEES = {"confirm", "reject", "no_change"}
DEFAULT_AGREEMENT = {
    "confirm": ["认可这一版", "认可", "同意", "是", "是的", "对", "Yes", "Confirm", "Agree", "Agreed"],
    "reject": ["不认可", "不同意", "否", "No", "Reject"],
    "no_change": ["取消", "跳过", "先不答", "Cancel", "Skip"],
}
DEFAULT_MARKER = r"\[[A-Z]+-\d+ v\d+\]"
DEFAULT_READING_LIMIT = 110

SYSTEM = """You classify one message a person sent to a coding agent, for a record of their
standing instructions. Answer with one JSON object and nothing else:
{"kind": "new_instruction|correction|question|unrelated|ambiguous",
 "target": {"entry": "C-1", "version": 2} or null,
 "reading": "one sentence, at most %d characters, no [entry vN] marker" or null,
 "language": "zh|en|mixed", "confidence": 0.0, "evidence_span": "short quote from the message"}

Kinds:
- new_instruction: states a new requirement or rule.
- correction: changes or narrows an existing item; name that item in target.
- question: asks something and states no requirement.
- unrelated: not about the work or the record.
- ambiguous: you cannot tell, or it could be more than one of the above.
Rules: never invent an entry id; target names an item only from the record given. The reading
restates the requirement in the person's own language and keeps its conditions. Classify a
restatement of your reading by what it says, not by its form. If a context is given, use it to
resolve what the message refers to: a message that answers the context's question is not a new
requirement unless it states one; a short directive that depends on the previous agent message is
a new_instruction only when that message makes the requirement explicit."""


def normalize(text):
    text = re.sub(r"\s+", " ", (text or "").strip())
    return text.rstrip("。．.!！?？ ")


def agreement_kind(text, agreement):
    key = normalize(text)
    for kind in ("confirm", "reject", "no_change"):
        if key and key in {normalize(a) for a in agreement.get(kind, [])}:
            return kind
    return None


def build_prompt(payload):
    message = payload.get("message", {})
    record = payload.get("record", {})
    limit = payload.get("conventions", {}).get("reading_limit", DEFAULT_READING_LIMIT)
    items = []
    for item in record.get("items", []):
        items.append(
            {
                "entry": item.get("id"),
                "level": item.get("level"),
                "state": item.get("state"),
                "words": (item.get("words") or "")[:60],
                "reading": (item.get("reading") or "")[:60],
                "latest_version": item.get("latest_version"),
            }
        )
    user = {
        "message": message.get("text", ""),
        "context": payload.get("context"),
        "agent": message.get("agent"),
        "origin_class": message.get("origin_class"),
        "control": message.get("control"),
        "question": message.get("question"),
        "record_items": items,
        "last_restated": record.get("last_restated"),
    }
    return SYSTEM % limit, json.dumps(user, ensure_ascii=False)


def ask_ollama(system, user, url, model, timeout=120):
    body = json.dumps(
        {
            "model": model,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
    ).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read())
    return json.loads(data["message"]["content"])


def validate(answer, payload):
    conventions = payload.get("conventions", {})
    marker = re.compile(conventions.get("marker") or DEFAULT_MARKER)
    limit = conventions.get("reading_limit", DEFAULT_READING_LIMIT)
    kinds = {i.get("id") for i in payload.get("record", {}).get("items", [])}
    out = {
        "kind": "ambiguous",
        "target": None,
        "reading": None,
        "language": "unknown",
        "confidence": 0.0,
        "evidence_span": "",
        "abstain_reason": None,
    }
    kind = answer.get("kind")
    if kind in MODEL_SEES:
        out["abstain_reason"] = f"model returned {kind}; agreement is matched on the answer lists only"
        return out
    if kind not in KINDS:
        out["abstain_reason"] = f"unknown kind {kind!r}"
        return out
    out["kind"] = kind
    target = answer.get("target")
    if isinstance(target, dict) and target.get("entry") in kinds:
        out["target"] = {"entry": target["entry"], "version": target.get("version")}
    if out["kind"] == "correction" and out["target"] is None:
        out["kind"] = "ambiguous"
        out["abstain_reason"] = "correction without an item from the record"
        return out
    reading = answer.get("reading")
    if reading:
        reading = marker.sub("", str(reading)).strip()
        if len(reading) > limit:
            out["kind"] = "ambiguous"
            out["abstain_reason"] = f"reading over {limit} characters"
            return out
        out["reading"] = reading
    if answer.get("language") in ("zh", "en", "mixed"):
        out["language"] = answer["language"]
    try:
        out["confidence"] = max(0.0, min(1.0, float(answer.get("confidence", 0.0))))
    except (TypeError, ValueError):
        pass
    if isinstance(answer.get("evidence_span"), str):
        out["evidence_span"] = answer["evidence_span"][:120]
    if out["kind"] == "ambiguous" and not out["abstain_reason"]:
        out["abstain_reason"] = "the model could not tell"
    return out


def decide(payload, ask):
    message = payload.get("message", {})
    if message.get("origin_class") == "relayed":
        # A relayed message is another session's or agent's text, not the person's own words; a reading
        # drawn from it would put words in the person's mouth.
        return {
            "kind": "ambiguous", "target": None, "reading": None, "language": "unknown",
            "confidence": 0.0, "evidence_span": (message.get("text") or "").strip()[:120],
            "abstain_reason": "relayed text; not the person's own words",
        }
    last = payload.get("record", {}).get("last_restated")
    agreement = payload.get("conventions", {}).get("agreement") or DEFAULT_AGREEMENT
    if last:
        kind = agreement_kind(message.get("text", ""), agreement)
        if kind:
            return {
                "kind": kind,
                "target": {"entry": last.get("entry"), "version": last.get("version")},
                "reading": None,
                "language": "unknown",
                "confidence": 1.0,
                "evidence_span": (message.get("text") or "").strip()[:120],
                "abstain_reason": None,
            }
    try:
        answer = ask(*build_prompt(payload))
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as error:
        return {
            "kind": "ambiguous", "target": None, "reading": None, "language": "unknown",
            "confidence": 0.0, "evidence_span": "",
            "abstain_reason": f"model call failed: {type(error).__name__}: {error}",
        }
    return validate(answer, payload)


def selftest():
    record = {
        "items": [
            {"id": "C-1", "level": "constraint", "state": "active", "words": "别把接口改坏",
             "reading": "改动不改变对外接口", "latest_version": 2}
        ],
        "last_restated": {"entry": "C-1", "version": 2, "messages_ago": 1},
    }

    def no_model(*_):
        raise AssertionError("no model call for an agreement answer")

    out = decide({"message": {"text": "同意。"}, "record": record}, ask=no_model)
    assert out["kind"] == "confirm" and out["target"] == {"entry": "C-1", "version": 2}, out

    out = decide(
        {"message": {"text": "同意，但先不要动接口。"}, "record": record},
        ask=lambda s, u: {"kind": "new_instruction", "reading": "先不要动接口", "language": "zh", "confidence": 0.9},
    )
    assert out["kind"] == "new_instruction", out

    out = decide(
        {"message": {"text": "嗯"}, "record": {"items": [], "last_restated": None}},
        ask=lambda s, u: {"kind": "confirm", "target": {"entry": "C-1"}},
    )
    assert out["kind"] == "ambiguous" and "answer lists" in out["abstain_reason"], out

    out = decide(
        {"message": {"text": "加一条"}, "record": record},
        ask=lambda s, u: {"kind": "correction", "target": {"entry": "Z-9"}, "reading": "x"},
    )
    assert out["kind"] == "ambiguous", out

    out = decide(
        {"message": {"text": "加一条"}, "record": record},
        ask=lambda s, u: {"kind": "new_instruction", "reading": "[C-1 v2] " + "长" * 200, "language": "zh"},
    )
    assert out["kind"] == "ambiguous" and "over" in out["abstain_reason"], out

    out = decide(
        {"message": {"text": "加一条"}, "record": record},
        ask=lambda s, u: {"kind": "new_instruction", "reading": "[C-1 v2] 记录里加一条", "language": "zh", "confidence": 3},
    )
    assert out["reading"] == "记录里加一条" and out["confidence"] == 1.0, out

    out = decide(
        {"message": {"text": "请把这条转给 Claude。", "origin_class": "relayed"}, "record": record},
        ask=no_model,
    )
    assert out["kind"] == "ambiguous" and "relayed" in out["abstain_reason"], out
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--url", default=DEFAULT_URL)
    ap.add_argument("--dry-run", action="store_true", help="print the prompt, call no model")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    payload = json.loads(sys.stdin.read())
    if args.dry_run:
        system, user = build_prompt(payload)
        print(system)
        print(user)
        return
    result = decide(payload, ask=lambda s, u: ask_ollama(s, u, args.url, args.model))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
