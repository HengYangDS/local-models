"""A small symphron home on disk: a record with a body, words, proposals and a transcript."""

import json
from pathlib import Path

import pytest

BODY = """# Record

### C-1 · constraint · active

- Words: 12-14 09:00 「别把接口改坏，先问我」

### T-2 · task · active

- Words: 「把这批改动提交了」

### D-3 · decision · done

- Words: 「用第二种办法」
"""


def entry(message_id, text, sha, source="own", **extra):
    return {
        "agent": "claude-code",
        "session": "s1",
        "message_id": message_id,
        "sha256": sha,
        "timestamp": "2026-12-14T01:00:00Z",
        "source": source,
        "text": text,
        **extra,
    }


WORDS = [
    entry("m1", "别把接口改坏，先问我", "a1"),
    entry("m2", "<!-- attach -->\n> 上一轮\n\n把这批改动提交了", "a2"),
    entry("m3", "继续", "a3"),
    entry("m4", "认可", "a4", source="control", control="answer", question="是否认可"),
]


@pytest.fixture
def home(tmp_path) -> Path:
    root = tmp_path / "symphron"
    record = root / "records" / "demo"
    record.mkdir(parents=True)
    body = tmp_path / "demo.md"
    body.write_text(BODY, encoding="utf-8")
    (root / "config.toml").write_text(
        f'[[record]]\nname = "demo"\nbody = "{body}"\n', encoding="utf-8"
    )
    lines = "".join(json.dumps({"entry": e, "prev": ""}, ensure_ascii=False) + "\n" for e in WORDS)
    (record / "words.jsonl").write_text(lines + lines.splitlines()[0] + "\n", encoding="utf-8")
    proposals = [
        {
            "sha256": "a1",
            "message_id": "m1",
            "time": "2026-12-14T01:00:00Z",
            "answer": {
                "kind": "constraint",
                "reading": "不改接口",
                "confidence": 0.9,
                "evidence_span": "别把接口改坏",
                "target": {"entry": "C-1"},
            },
        },
        {"sha256": "a2", "message_id": "m2", "time": "bad", "answer": {"kind": "task"}},
        {"sha256": "a3", "message_id": "m3", "answer": {"kind": "unrelated"}},
        {
            "sha256": "a4",
            "message_id": "m4",
            "answer": {"kind": "ambiguous", "abstain_reason": "deadline reached"},
        },
    ]
    (record / "proposals.jsonl").write_text(
        "".join(json.dumps({"entry": p}, ensure_ascii=False) + "\n" for p in proposals),
        encoding="utf-8",
    )
    return root


@pytest.fixture
def transcripts(tmp_path) -> Path:
    root = tmp_path / "projects"
    folder = root / "-x"
    folder.mkdir(parents=True)
    rows = [
        {"type": "assistant", "message": {"content": [{"type": "text", "text": "要提交吗？"}]}},
        {
            "type": "assistant",
            "message": {
                "content": [
                    {
                        "type": "tool_use",
                        "name": "AskUserQuestion",
                        "input": {"questions": [{"question": "现在提交？"}]},
                    },
                    {"type": "tool_use", "name": "Bash", "input": {}},
                ]
            },
        },
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Read"}]}},
        {"type": "user", "uuid": "m2"},
    ]
    (folder / "s1.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows) + "\n", encoding="utf-8"
    )
    return root
