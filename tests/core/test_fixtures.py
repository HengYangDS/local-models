import hashlib
import json

from local_models.core import fixtures
from local_models.core.paths import FIXTURES


def stored_sample_problems(root):
    """Every `.wav` beside a fixture JSON whose `audio_sha256` does not match its digest."""
    problems = []
    for record in sorted(root.rglob("*.json")):
        digest = json.loads(record.read_text(encoding="utf-8")).get("audio_sha256")
        if digest is None:
            continue
        waves = sorted(record.parent.glob("*.wav"))
        if len(waves) != 1:
            problems.append(f"{record.relative_to(root)}: found {len(waves)} .wav files beside it")
            continue
        observed = hashlib.sha256(waves[0].read_bytes()).hexdigest()
        if observed != digest:
            problems.append(f"{waves[0].relative_to(root)}: recorded {digest}, observed {observed}")
    return problems


def test_every_fixture_loads_and_has_a_digest():
    intent = fixtures.load("zh-intent")
    assert len(intent["items"]) == 40 and len(intent["criteria"]) == 8
    assert {label for _, label in intent["items"]} <= set(intent["criteria"])
    urgency = fixtures.load("zh-urgency")
    assert len(urgency["items"]) == 30 and len(urgency["criteria"]) == 3
    passages = fixtures.load("zh-passages")
    assert len(passages["passages"]) == 20 and len(passages["queries"]) == 20
    assert len(passages["distractors"]) == 182
    gold = {pid for pid, _ in passages["passages"]}
    assert all(query[2] in gold for query in passages["queries"])
    assert fixtures.load("long-context-filler")["filler"]
    assert fixtures.load("asr/reference")["text"].startswith("And so, my fellow Americans")
    assert len(fixtures.load("tts/reference")["samples"]) == 4


def test_stored_samples_match_their_recorded_digests():
    assert stored_sample_problems(FIXTURES) == []


def test_a_changed_stored_sample_is_named(tmp_path):
    recorded = fixtures.load("asr/reference")["audio_sha256"]
    (tmp_path / "reference.json").write_text(
        json.dumps({"audio_sha256": recorded}), encoding="utf-8"
    )
    (tmp_path / "jfk.wav").write_bytes(b"not the sample")
    [problem] = stored_sample_problems(tmp_path)
    assert problem.startswith(f"jfk.wav: recorded {recorded}, observed ")
