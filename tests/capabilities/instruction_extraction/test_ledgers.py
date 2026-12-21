"""The modules that read symphron's files; none of them calls a model."""

import json
import re

import pytest

from local_models.capabilities.instruction_extraction import (
    eval_set,
    project_items,
    render_cards,
    symphron_samples,
)


def logged(capsys):
    """The stderr log records as text lines: the screen carries logs now, stdout stays empty."""
    out, err = capsys.readouterr()
    assert out == ""
    return "\n".join(json.loads(line).get("message", "") for line in err.splitlines())


def test_samples_export_dedups_and_marks_control_replies(home, tmp_path, capsys):
    out = tmp_path / "samples"
    symphron_samples.main(["--home", str(home), "--out", str(out)])
    rows = [json.loads(line) for line in (out / "demo.jsonl").read_text().splitlines()]
    assert len(rows) == 4 and rows[3]["origin_class"] == "control_reply"
    assert rows[0]["kind"] is None
    assert "demo: 4 messages (1 control replies)" in logged(capsys)
    with pytest.raises(SystemExit, match="no words ledger"):
        symphron_samples.main(["--home", str(tmp_path), "--out", str(out)])


def test_eval_set_labels_messages_from_record_quotes(home, transcripts, tmp_path, capsys):
    labeled = tmp_path / "labeled.jsonl"
    labeled.write_text(
        json.dumps({"sha256": "a1", "text": "x", "label_level": "constraint"})
        + "\n"
        + json.dumps({"sha256": "a1", "text": "x", "label_level": "constraint"})
        + "\n\n",
        encoding="utf-8",
    )
    out = tmp_path / "eval.jsonl"
    eval_set.main(
        [
            "--labeled",
            str(labeled),
            "--out",
            str(out),
            "--home",
            str(home),
            "--transcripts",
            str(transcripts),
            "--shapes",
            "plain,quote",
        ]
    )
    rows = [json.loads(line) for line in out.read_text().splitlines()]
    assert [r["sha256"] for r in rows] == ["a1", "a2"]
    added = rows[1]
    assert added["label_level"] == "task" and added["item"] == "T-2" and added["shape"] == "quote"
    assert added["context"]["previous_agent_message"] == "[问] 现在提交？"
    assert "1 new" in logged(capsys)
    eval_set.main(["--check"])
    with pytest.raises(SystemExit):
        eval_set.main(["--out", str(out)])


def test_eval_set_boundary_refuses_empty_and_unknown(capsys):
    with pytest.raises(SystemExit, match="no rows"):
        eval_set.boundary([])
    with pytest.raises(SystemExit, match="no words of its own"):
        eval_set.boundary([{"sha256": "abcdefgh", "text": "<!-- attach -->\n> q\n\n "}])
    with pytest.raises(SystemExit, match="level 'x'"):
        eval_set.boundary([{"sha256": "abcdefgh", "text": "y", "label_level": "x"}])


def test_eval_set_size_limit_and_missing_context(home, tmp_path):
    labeled = tmp_path / "labeled.jsonl"
    labeled.write_text("", encoding="utf-8")
    out = tmp_path / "eval.jsonl"
    eval_set.main(
        [
            "--labeled",
            str(labeled),
            "--out",
            str(out),
            "--home",
            str(home),
            "--transcripts",
            str(tmp_path / "none"),
            "--size",
            "1",
        ]
    )
    rows = [json.loads(line) for line in out.read_text().splitlines()]
    assert len(rows) == 1 and rows[0]["context"] is None


def test_project_items_full_and_retrieved(home, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(project_items, "CONFIG", home / "config.toml")
    source = tmp_path / "rows.jsonl"
    source.write_text(
        json.dumps({"sha256": "a1", "record": "demo", "text": "接口改坏了吗", "item": "C-1"})
        + "\n"
        + json.dumps({"sha256": "a2", "record": "demo", "text": "提交改动"})
        + "\n",
        encoding="utf-8",
    )
    out = tmp_path / "projections.jsonl"
    project_items.main([str(source), str(out)])
    rows = [json.loads(line) for line in out.read_text().splitlines()]
    assert [i["id"] for i in rows[0]["items"]] == ["T-2"]
    assert [i["id"] for i in rows[1]["items"]] == ["C-1", "T-2"]
    assert rows[1]["items"][0]["words"] == "「别把接口改坏，先问我」"
    project_items.main([str(source), str(out), "--retrieve", "1"])
    rows = [json.loads(line) for line in out.read_text().splitlines()]
    assert [i["id"] for i in rows[1]["items"]] == ["T-2"]
    project_items.main([str(source), str(out), "--check"])
    assert "check: 2 rows" in logged(capsys)
    lonely = tmp_path / "lonely.jsonl"
    lonely.write_text(json.dumps({"sha256": "zz", "record": "demo", "text": "无关"}) + "\n")
    with pytest.raises(SystemExit, match="rows without items"):
        project_items.main([str(lonely), str(out), "--retrieve", "1", "--check"])
    other = tmp_path / "other.jsonl"
    other.write_text(json.dumps({"sha256": "a9", "record": "nope", "text": "x"}) + "\n")
    with pytest.raises(SystemExit, match="no body declared"):
        project_items.main([str(other), str(out)])


def test_render_cards_splits_proposals(home, tmp_path, capsys):
    out = tmp_path / "cards.md"
    html = tmp_path / "cards.html"
    render_cards.main(["--home", str(home), "--out", str(out), "--html", str(html)])
    text = out.read_text(encoding="utf-8")
    assert "卡片 2 张，判不了 1 条，不记（unrelated）1 条。" in text
    assert "- 指向：C-1" in text and "deadline reached" in text
    page = html.read_text(encoding="utf-8")
    cards = json.loads(re.search(r"const CARDS = (.*);", page).group(1))
    assert len(cards) == 2 and '"m1|"' in page
    render_cards.main(["--home", str(home), "--out", str(out)])
    assert "cards 2, abstained 1, unrelated 1" in logged(capsys)
    assert render_cards.local_time(None) == ""
    assert render_cards.entries(tmp_path / "absent.jsonl") == []
    nested = tmp_path / "deep" / "dir" / "cards.html"
    render_cards.main(["--home", str(home), "--out", str(out), "--html", str(nested)])
    assert nested.exists()


def test_render_cards_puts_each_placeholder_in_once():
    cards = [{"text": "__LEVELS__ __NOTE__ __KEY__ __CARDS__ </script>", "key": "__LEVELS__"}]
    page = render_cards.page(cards, "__NOTE__")
    assert json.dumps(cards, ensure_ascii=False).replace("</", "<\\/") in page
    assert '["goal", "constraint", "decision", "task", "question"]' in page
    assert '"__NOTE__"' in page


def test_read_jsonl_splits_only_on_a_newline(tmp_path):
    from local_models.capabilities.instruction_extraction.ledgers import read_jsonl

    path = tmp_path / "ledger.jsonl"
    rows = [{"text": "a\u2028b\u2029c\u0085d"}, {"text": "second"}]
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8"
    )
    assert read_jsonl(path) == rows


def test_one_per_sample_keeps_the_last_judgment_and_drops_a_stale_failure():
    from local_models.capabilities.instruction_extraction.ledgers import one_per_sample

    def row(sha, kind, failed=False):
        extra = {"abstain_reason": "model call failed: timeout"} if failed else {}
        return {"sample": {"sha256": sha}, "kind": kind, **extra}

    failed_a, judged_a, judged_a_again = (
        row("a", "ambiguous", True),
        row("a", "task"),
        row("a", "goal"),
    )
    failed_e = row("e", "ambiguous", True)
    kept = one_per_sample([failed_a, judged_a, row("b", "task"), judged_a_again, failed_e])
    assert [r["kind"] for r in kept] == ["goal", "task", "ambiguous"]
    assert kept[0] is judged_a_again and kept[2] is failed_e


def test_previous_agent_message_returns_none_for_an_absent_id(transcripts):
    path = next(transcripts.glob("*/s1.jsonl"))
    assert eval_set.previous_agent_message(path, "m2") == "[问] 现在提交？"
    assert eval_set.previous_agent_message(path, "absent") is None


def test_eval_set_refuses_an_unknown_shape(home, tmp_path, capsys):
    labeled = tmp_path / "labeled.jsonl"
    labeled.write_text("", encoding="utf-8")
    with pytest.raises(SystemExit) as error:
        eval_set.main(
            [
                "--labeled",
                str(labeled),
                "--out",
                str(tmp_path / "o.jsonl"),
                "--home",
                str(home),
                "--shapes",
                "quote,weird",
            ]
        )
    assert error.value.code == 2 and "unknown --shapes" in capsys.readouterr().err


def test_eval_set_adds_each_message_once(tmp_path):
    root = tmp_path / "symphron"
    for name in ("one", "two"):
        record = root / "records" / name
        record.mkdir(parents=True)
        body = tmp_path / f"{name}.md"
        body.write_text(
            "### T-2 · task · active\n\n- Words: 「把这批改动提交了」\n", encoding="utf-8"
        )
        entry = {
            "agent": "claude-code",
            "session": "s1",
            "message_id": "m2",
            "sha256": "a2",
            "timestamp": "2026-12-14T01:00:00Z",
            "source": "own",
            "text": "把这批改动提交了",
        }
        (record / "words.jsonl").write_text(
            json.dumps({"entry": entry}, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    (root / "config.toml").write_text(
        f'[[record]]\nname = "one"\nbody = "{tmp_path / "one.md"}"\n'
        f'[[record]]\nname = "two"\nbody = "{tmp_path / "two.md"}"\n',
        encoding="utf-8",
    )
    labeled = tmp_path / "labeled.jsonl"
    labeled.write_text("", encoding="utf-8")
    out = tmp_path / "eval.jsonl"
    eval_set.main(
        [
            "--labeled",
            str(labeled),
            "--out",
            str(out),
            "--home",
            str(root),
            "--transcripts",
            str(tmp_path / "none"),
        ]
    )
    rows = [json.loads(line) for line in out.read_text().splitlines()]
    assert [row["sha256"] for row in rows] == ["a2"]
