from local_models.core import fixtures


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
    assert len(fixtures.digest("zh-intent")) == 64
