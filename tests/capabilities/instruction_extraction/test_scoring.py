"""The modules that judge, score and present batches, with the model replaced by a stand-in."""

import json

import pytest

from local_models.capabilities.instruction_extraction import (
    judge_items,
    project_items,
    proposals,
    score,
)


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
    ]
    out = [
        judged("a", "constraint", target={"entry": "C-1"}),
        judged("b", "goal", 2.0),
        judged("c", "confirm", 9.0),
        judged("d", "goal", 3.0, abstain_reason=None),
        judged("a", "ambiguous", 0.5, abstain_reason="model call failed: timeout"),
    ]
    return write(tmp_path / "labeled.jsonl", rows), write(tmp_path / "judged.jsonl", out)


def test_score_by_level_and_items(batch, capsys):
    score.main([str(batch[0]), str(batch[1])])
    text = capsys.readouterr().out
    assert "all            kept   3" in text and "model-call failures 1" in text
    score.main([str(batch[0]), str(batch[1]), "--by", "items"])
    assert "named a target and the level matched: 1/1" in capsys.readouterr().out


def test_score_safety_with_and_without_the_split(batch, tmp_path, capsys):
    score.main([str(batch[0]), str(batch[1]), "--by", "safety"])
    text = capsys.readouterr().out
    assert "harmful misrecord (unrelated -> goal|constraint): 1" in text
    split = write(
        tmp_path / "split.jsonl",
        [{"sha256": "d", "split": "progress", "carries_requirement": False}],
    )
    score.main([str(batch[0]), str(batch[1]), "--by", "safety", "--split", str(split)])
    assert "by the split label (no requirement -> goal|constraint): 1" in capsys.readouterr().out


def test_proposals_render_cards_unsure_lines_and_counts(batch, tmp_path, capsys):
    rows = [
        judged("a", "constraint", target={"entry": "C-1"}, reading="r", evidence_span="e"),
        judged("a", "task"),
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
    assert "wrote 2 cards, 1 unsure, 1 not kept (4 distinct" in capsys.readouterr().out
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
    assert "check ok: 4 rows projected" in capsys.readouterr().out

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
    assert "nothing left" in capsys.readouterr().out

    slow = tmp_path / "slow.jsonl"
    clock = iter(range(0, 100, 9))
    monkeypatch.setattr(judge_items.time, "time", lambda: next(clock))
    judge_items.main([str(projections), str(source), str(slow), "--stop-after-slow", "1"])
    assert "stopped: 1 answers over 8 seconds" in capsys.readouterr().out


def test_judge_items_check_refuses_a_missing_projection(batch, tmp_path):
    source = write(tmp_path / "source.jsonl", [labeled("z", "task")])
    with pytest.raises(SystemExit, match="without a projection"):
        judge_items.main([str(batch[0]), str(source), str(tmp_path / "o"), "--check"])


def test_score_handles_no_judged_rows_and_a_single_row(tmp_path, capsys):
    rows = write(tmp_path / "l.jsonl", [labeled("a", "task")])
    score.main([str(rows), str(write(tmp_path / "e.jsonl", []))])
    assert "latency s: no judged rows; model-call failures 0" in capsys.readouterr().out
    score.main([str(rows), str(write(tmp_path / "o.jsonl", [judged("a", "task", 2.5)]))])
    assert "p50 2.5 p90 2.5 max 2.5" in capsys.readouterr().out


def test_judge_items_check_accepts_an_empty_source(tmp_path, capsys):
    projections = write(tmp_path / "p.jsonl", [])
    source = write(tmp_path / "s.jsonl", [])
    judge_items.main([str(projections), str(source), str(tmp_path / "o"), "--check"])
    assert "check ok: 0 rows projected" in capsys.readouterr().out


def test_project_items_refuses_an_empty_source(tmp_path):
    empty = write(tmp_path / "empty.jsonl", [])
    out = tmp_path / "projections.jsonl"
    with pytest.raises(SystemExit, match="no rows to project"):
        project_items.main([str(empty), str(out), "--check"])
    with pytest.raises(SystemExit, match="no rows to project"):
        project_items.main([str(empty), str(out)])
    assert not out.exists()


def test_project_items_and_proposals_refuse_unknown_flags(tmp_path):
    with pytest.raises(SystemExit) as error:
        project_items.main([str(tmp_path / "a"), str(tmp_path / "b"), "--bogus"])
    assert error.value.code == 2
    with pytest.raises(SystemExit) as error:
        proposals.main([str(tmp_path / "a"), str(tmp_path / "b"), str(tmp_path / "c"), "--bogus"])
    assert error.value.code == 2
