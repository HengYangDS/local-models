"""The modules that judge, score and present batches, with the model replaced by a stand-in."""

import json

import pytest

from local_models.capabilities.instruction_extraction import (
    judge_items,
    project_items,
    proposals,
    score,
)


def logged(capsys):
    """The stderr log records as text lines: the screen carries logs now, stdout stays empty."""
    out, err = capsys.readouterr()
    assert out == ""
    return "\n".join(json.loads(line).get("message", "") for line in err.splitlines())


def write(path, rows):
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), "utf-8")
    return path


def labeled(sha, level, record="demo", group="s1", **extra):
    return {
        "sha256": sha,
        "text": f"message {sha} with enough characters",
        "label_level": level,
        "record": record,
        "set": group,
        "time": "2026-12-14T01:00:00Z",
        "agent": "claude-code",
        "session": "s",
        "message_id": sha,
        "source": "own",
        "origin_class": "own",
        **extra,
    }


def judged(sha, kind, seconds=1.0, **extra):
    return {"sample": {"sha256": sha}, "kind": kind, "seconds": seconds, **extra}


@pytest.fixture
def batch(tmp_path):
    rows = [
        labeled("a", "constraint"),
        labeled("b", "task", record="other", group="s2"),
        labeled("c", "unrelated", label_kind="confirm"),
        labeled("d", "unrelated"),
        labeled("e", "task", record="other", group="s2"),
    ]
    out = [
        judged("a", "ambiguous", 0.5, abstain_reason="model call failed: timeout"),
        judged("a", "constraint", target={"entry": "C-1"}),
        judged("b", "goal", 2.0),
        judged("c", "confirm", 9.0),
        judged("d", "goal", 3.0, abstain_reason=None),
        judged("e", "ambiguous", 0.5, abstain_reason="model call failed: timeout"),
    ]
    return write(tmp_path / "labeled.jsonl", rows), write(tmp_path / "judged.jsonl", out)


def test_score_by_level_and_items(batch, capsys):
    score.main([str(batch[0]), str(batch[1])])
    text = logged(capsys)
    assert "all            kept   3" in text and "model-call failures 1" in text
    score.main([str(batch[0]), str(batch[1]), "--by", "items"])
    assert "named a target and the level matched: 1/1" in logged(capsys)


def test_score_safety_with_and_without_the_split(batch, tmp_path, capsys):
    score.main([str(batch[0]), str(batch[1]), "--by", "safety"])
    text = logged(capsys)
    assert "harmful misrecord (unrelated -> goal|constraint): 1" in text
    split = write(
        tmp_path / "split.jsonl",
        [{"sha256": "d", "split": "progress", "carries_requirement": False}],
    )
    score.main([str(batch[0]), str(batch[1]), "--by", "safety", "--split", str(split)])
    assert "by the split label (no requirement -> goal|constraint): 1" in logged(capsys)


def test_proposals_render_cards_unsure_lines_and_counts(batch, tmp_path, capsys):
    rows = [
        judged("a", "ambiguous", 0.2, abstain_reason="model call failed: down"),
        judged("a", "constraint", target={"entry": "C-1"}, reading="r", evidence_span="e"),
        judged("b", "task"),
        judged("c", "ambiguous", abstain_reason="deadline reached"),
        judged("d", "unrelated"),
    ]
    out = tmp_path / "proposals.md"
    proposals.main(
        [str(batch[0]), str(write(tmp_path / "j.jsonl", rows)), str(out), "--limit", "5"]
    )
    text = out.read_text(encoding="utf-8")
    assert "## demo" in text and "C-1" in text and "deadline reached" in text
    assert "wrote 2 cards, 1 unsure, 1 not kept (4 distinct" in logged(capsys)
    proposals.main([str(batch[0]), str(tmp_path / "j.jsonl"), str(out), "--title", "T"])
    assert out.read_text(encoding="utf-8").startswith("# T")


def test_judge_items_checks_judges_resumes_and_stops(batch, tmp_path, monkeypatch, capsys):
    projections = write(
        tmp_path / "projections.jsonl",
        [{"sha256": s, "items": [{"id": "C-1"}], "excluded": 0} for s in "abcd"],
    )
    source = write(tmp_path / "source.jsonl", [labeled(s, "task") for s in "abcd"])
    out = tmp_path / "out.jsonl"
    judge_items.main([str(projections), str(source), str(out), "--check"])
    assert "check ok: 4 rows projected" in logged(capsys)

    asked = []

    def fake_ask(system, user, url, model, **options):
        asked.append(options)
        return {"kind": "task", "confidence": 0.8, "reading": "r", "evidence_span": "message"}

    monkeypatch.setattr(judge_items, "ask_ollama", fake_ask)
    judge_items.main([str(projections), str(source), str(out), "--limit", "2"])
    assert len(out.read_text().splitlines()) == 2 and asked[0]["extra"]
    judge_items.main([str(projections), str(source), str(out), "--num-ctx", "4096"])
    assert len(out.read_text().splitlines()) == 4 and asked[-1]["extra"] is None
    judge_items.main([str(projections), str(source), str(out)])
    assert "nothing left" in logged(capsys)

    slow = tmp_path / "slow.jsonl"
    clock = iter(range(0, 100, 9))
    monkeypatch.setattr(judge_items.time, "monotonic", lambda: next(clock))
    judge_items.main([str(projections), str(source), str(slow), "--stop-after-slow", "1"])
    assert "stopped: 1 answers over 8 seconds" in logged(capsys)


def test_judge_items_retries_failed_calls_and_records_seconds(batch, tmp_path, monkeypatch, capsys):
    projections = write(
        tmp_path / "projections.jsonl",
        [{"sha256": s, "items": [{"id": "C-1"}], "excluded": 0} for s in "ab"],
    )
    source = write(tmp_path / "source.jsonl", [labeled(s, "task") for s in "ab"])
    out = write(
        tmp_path / "out.jsonl",
        [
            {
                "sample": {"sha256": "a"},
                "kind": "ambiguous",
                "seconds": 0.0,
                "abstain_reason": "model call failed: OSError: down",
            },
            {
                "sample": {"sha256": "b"},
                "kind": "ambiguous",
                "seconds": 8.1,
                "abstain_reason": "deadline reached; no proposal",
            },
        ],
    )
    asked = []

    def fake_ask(system, user, url, model, **options):
        asked.append(json.loads(user)["message"])
        return {"kind": "task", "confidence": 0.8, "reading": "r", "evidence_span": "message"}

    monkeypatch.setattr(judge_items, "ask_ollama", fake_ask)
    judge_items.main([str(projections), str(source), str(out)])
    assert "resuming: 1 judged already, 1 to go" in logged(capsys)
    assert asked == ["message a with enough characters"]
    lines = [json.loads(line) for line in out.read_text().splitlines()]
    assert len(lines) == 3 and lines[-1]["sample"]["sha256"] == "a"
    assert lines[-1]["kind"] == "task" and "seconds" in lines[-1]


def test_score_p90_stays_within_the_observed_values(tmp_path, capsys):
    rows = write(tmp_path / "l.jsonl", [labeled("a", "task"), labeled("b", "task")])
    out = write(tmp_path / "o.jsonl", [judged("a", "task", 1.0), judged("b", "task", 9.0)])
    score.main([str(rows), str(out)])
    assert "p90 9.0 max 9.0" in logged(capsys)


def test_a_retried_failure_is_counted_once(tmp_path, capsys):
    rows = write(tmp_path / "l.jsonl", [labeled("a", "task"), labeled("b", "task")])
    out = write(
        tmp_path / "o.jsonl",
        [
            judged("a", "ambiguous", 8.1, abstain_reason="model call failed: timeout"),
            judged("a", "task", 0.4),
            judged("b", "task", 0.5),
        ],
    )
    score.main([str(rows), str(out)])
    text = logged(capsys)
    assert "all            kept   2: level exact   2 (1.000)" in text
    assert "max 0.5; model-call failures 0" in text
    score.main([str(rows), str(out), "--by", "safety"])
    assert "rows 2; abstained 0 (0.000)" in logged(capsys)
    md = tmp_path / "p.md"
    proposals.main([str(rows), str(out), str(md)])
    assert "wrote 2 cards, 0 unsure, 0 not kept (2 distinct" in logged(capsys)


def test_judge_items_check_refuses_a_missing_projection(batch, tmp_path):
    source = write(tmp_path / "source.jsonl", [labeled("z", "task")])
    with pytest.raises(SystemExit, match="without a projection"):
        judge_items.main([str(batch[0]), str(source), str(tmp_path / "o"), "--check"])


def test_score_handles_no_judged_rows_and_a_single_row(tmp_path, capsys):
    rows = write(tmp_path / "l.jsonl", [labeled("a", "task")])
    score.main([str(rows), str(write(tmp_path / "e.jsonl", []))])
    assert "latency s: no judged rows; model-call failures 0" in logged(capsys)
    score.main([str(rows), str(write(tmp_path / "o.jsonl", [judged("a", "task", 2.5)]))])
    assert "p50 2.5 p90 2.5 max 2.5" in logged(capsys)


def test_judge_items_check_accepts_an_empty_source(tmp_path, capsys):
    projections = write(tmp_path / "p.jsonl", [])
    source = write(tmp_path / "s.jsonl", [])
    judge_items.main([str(projections), str(source), str(tmp_path / "o"), "--check"])
    assert "check ok: 0 rows projected" in logged(capsys)


def test_project_items_refuses_an_empty_source(tmp_path):
    empty = write(tmp_path / "empty.jsonl", [])
    out = tmp_path / "projections.jsonl"
    with pytest.raises(SystemExit, match="no rows to project"):
        project_items.main([str(empty), str(out), "--check"])
    with pytest.raises(SystemExit, match="no rows to project"):
        project_items.main([str(empty), str(out)])
    assert sorted(p.name for p in tmp_path.iterdir()) == ["empty.jsonl"]


def test_project_items_and_proposals_refuse_unknown_flags(tmp_path):
    with pytest.raises(SystemExit) as error:
        project_items.main([str(tmp_path / "a"), str(tmp_path / "b"), "--bogus"])
    assert error.value.code == 2
    with pytest.raises(SystemExit) as error:
        proposals.main([str(tmp_path / "a"), str(tmp_path / "b"), str(tmp_path / "c"), "--bogus"])
    assert error.value.code == 2
