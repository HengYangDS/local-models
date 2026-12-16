"""Judge one message for symphron: what it is, and a reading draft.

Reads the interface on standard input and answers on standard output; see
`docs/initiatives/symphron-判断层.md`. Agreement is matched deterministically against the
caller's answer lists (symphron's `conventions.toml`), so a confirmation never depends on the
model; the model is asked only for the kinds that need reading comprehension.

Surveyed 2026-12-14: tool-survey "symphron message judge sidecar" found no installed skill or CLI
for judging a message against a record; the installed symphron command only delivers and stores.

Usage: symphron_judge.py [--model NAME] [--url URL] [--timeout SECONDS] [--dry-run|--selftest]
"""

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

# qwen3.8 is the model Hindsight keeps loaded (its launchd config sets it for generation, self
# review and consolidation), so the sidecar shares that runner instead of competing with it. On the
# 225 labelled samples it kept every gate the owner set for the switch (2026-12-16): false
# acceptance 0, harmful misrecord 0 by the split labels, 99.6% of calls inside the 8 s budget
# (p50 2.94 s, p90 6.44 s, one over); level agreement 0.516 against qwen4's 0.565.
DEFAULT_MODEL = "qwen3.8:27b-q4_K_M"
DEFAULT_URL = "http://127.0.0.1:11434/api/chat"
# Ollama reloads a runner when a request's options differ from the loaded one, whatever the reason:
# 25.9 s for a request that omitted draft_num_predict against 1.9 s for one that matched (measured
# 2026-12-16 11:02, same prompt, runner already loaded). Hindsight's own calls send
# draft_num_predict 4 (its launchd extra body) and num_batch 512 (hard-coded in hindsight_api's
# Ollama provider) at num_ctx 32768; without num_batch the runner started with -b 1024 and the two
# callers reloaded it in turn (Ollama log, 2026-12-16 13:45 and 13:49, "runner options changed").
# So the warm-up and the judged calls send exactly that set.
# The context is far wider than this sidecar needs (the longest prompt here, with a previous agent
# message clipped to 4000 characters, is about 6k tokens); it is set to match, not for the length.
NUM_CTX = 32768
RUNNER_OPTIONS = {"draft_num_predict": 4, "num_batch": 512}
THINK = False
# The symphron delivery hook allows 15 seconds and keeps 5 for finishing the turn, so this sidecar
# gets about 10; 8 leaves room for process start and the answer's write-back. A call that has not
# answered by then returns an abstain instead of holding the hook open.
DEFAULT_TIMEOUT = 8
CONTEXT_LIMIT = 4000
# How long Ollama keeps the model loaded after a sidecar call. Its default is 5 minutes, and a cold
# load (about 15.6 s on 2026-12-15) outlasts the hook's 8 s, so the first proposal after every idle
# gap timed out (4 of the first 5 live calls). The owner chose 30 minutes on 2026-12-15, trading
# about 22 GiB resident (measured 2026-12-15 18:31: llama-server RSS 21.9 GiB, mostly the mapped
# model file; Ollama's /api/ps size 20.4 GiB) during and after work for
# proposals that arrive. Only the sidecar passes it; a batch run sends none and so leaves the loaded
# runner's duration as it found it (Ollama's default applies only to a runner it loads itself).
# Known limit (Ollama log, 2026-12-15 17:39): keep_alive applies only once a load completes;
# a cold call that times out closes the connection and Ollama aborts the load.
# Known limit (Ollama 0.40.22 server/sched.go:551-552, useLoadedRunner): every request that carries
# keep_alive overwrites the shared runner's idle duration, so the last caller wins. Hindsight's calls
# on the same runner carry 15m, 5m or 60s (io.vectorize.hindsight.api.plist, *_EXTRA_BODY), and
# after one of them the 30 minutes set here no longer hold. Changing that is Hindsight's config.
KEEP_ALIVE = "30m"
# Because a cold call cannot wait for its own load, the sidecar first asks Ollama what is loaded (it
# answers in milliseconds). When the model is not loaded and no other model is either, it starts the
# load in a detached process and abstains; when any other model is loaded (a host ticket's work, say),
# it abstains without loading, because Ollama unloads idle models of any kind, embedding models
# included, when a new one does not fit (Ollama FAQ, "How does Ollama handle concurrent requests?").
# The owner chose this on 2026-12-15; the host admission keeper accepted it without a ticket on the
# same day on these conditions, and rule 2's wording goes to the owner on 2026-12-19.
# The load takes no host ticket, so it first passes host rule 9's memory readings through the host's
# own reader of that rule, and does not load when the reader refuses or cannot answer.
STATUS_TIMEOUT = 2
LOAD_TIMEOUT = 300
MEMORY_CHECK = os.path.expanduser("~/.local/libexec/agent/queue-ticket.py")


class NotReady(Exception):
    """The model is not loaded; the message says why no proposal is made now."""
LEVELS = ("goal", "constraint", "decision", "task", "question")  # symphron conventions.toml [body] levels
KINDS = set(LEVELS) | {"correction", "unrelated", "ambiguous"}
MODEL_SEES = {"confirm", "reject", "no_change"}
DEFAULT_AGREEMENT = {
    "confirm": ["认可这一版", "认可", "同意", "是", "是的", "对", "Yes", "Confirm", "Agree", "Agreed"],
    "reject": ["不认可", "不同意", "否", "No", "Reject"],
    "no_change": ["取消", "跳过", "先不答", "Cancel", "Skip"],
}
DEFAULT_MARKER = r"\[[A-Z]+-\d+ v\d+\]"
DEFAULT_READING_LIMIT = 110
# A control widget renders the person's answers back as "question → **answer** _(verdict)_"; that
# marker is machine-written, so these messages are parsed here and never sent to the model.
VERDICT_PHRASES = {"确认了建议": "confirm", "更改了建议": "change", "拒绝了建议": "reject"}
DECISION_ANSWER = re.compile(r"([^→\n]*?)\s*→\s*\*\*(.+?)\*\*\s*_\(([^)]{1,16})\)_")

SYSTEM = """You decide whether a record of a person's intent should keep one message they sent to
a coding agent, and at which level. Answer with one JSON object and nothing else:
{"kind": "goal|constraint|decision|task|question|correction|unrelated|ambiguous",
 "target": {"entry": "C-1", "version": 2} or null,
 "reading": "one sentence, at most %d characters, no [entry vN] marker" or null,
 "language": "zh|en|mixed", "confidence": 0.0, "evidence_span": "short quote from the message"}

Levels the record keeps (pick the one the message's content belongs to):
- goal: an outcome the person wants reached, that other work serves.
- constraint: a rule, boundary or standard that holds until replaced.
- decision: a choice the person made, not to be reopened or offered again; this includes picking
  an option the agent offered, approving the agent's proposal, or answering the agent's question.
- task: a piece of work to be done once (\"提交这批改动\", \"晨报发我看看\").
- question: a question the person leaves open for the agent to answer later.
Other kinds:
- correction: changes or narrows an item already in the record; name that item in target.
- unrelated: nothing to keep: a nudge (\"继续\", \"跑吧\", \"好\"), small talk, or a question
  answered within the turn that carries no requirement.
- ambiguous: you cannot tell.
Rules: never invent an entry id; target names an item only from the record given. The reading
restates the item in the person's own language and keeps its conditions. A question that carries
a requirement (\"changelog 正文中不写版本就好了吧？\") is kept at the level of that requirement. If a
context is given, it is the agent's last turn before the message: use it to resolve what a short
reply refers to (\"按照你建议的方式\", \"1 升到 1.2.3\") and write the reading from what was chosen.
Without context, a reply that only points at a proposal or an option is ambiguous. When the
context quotes a proposal or a card, approving it, picking one of its options or telling the agent
to go ahead is a decision, and the reading says what was chosen; an approval of a quoted proposal
is not a nudge. A message that
begins with a nudge but also names a target, a deliverable or a report request is kept."""


def normalize(text):
    text = re.sub(r"\s+", " ", (text or "").strip())
    return text.rstrip("。．.!！?？ ")


def language_of(text):
    cjk = len(re.findall(r"[一-鿿]", text or ""))
    latin = len(re.findall(r"[A-Za-z]", text or ""))
    if cjk and latin >= max(8, cjk):
        return "mixed"
    if cjk:
        return "zh"
    return "en" if latin else "unknown"


def rendered_answers(text):
    """Parse a message that is a rendered reply to a decision form, or return [] for anything else.

    Only the verdict phrases the form writes are accepted, so ordinary prose that happens to contain
    an arrow and a bold span falls through to the model instead of being read as an answer.
    """
    found = []
    for match in DECISION_ANSWER.finditer(text or ""):
        verdict = VERDICT_PHRASES.get(match.group(3).strip())
        if not verdict:
            return []
        question = match.group(1)
        if "决定" in question:
            question = question.rsplit("决定", 1)[1]
        question = re.sub(r"^\s*\d+[\.、]\s*(?:\[[A-Z]\]\s*)?", "", question)
        question = re.sub(r"\s+", " ", question).strip(" #\t")
        if not question:
            return []
        found.append({"question": question, "answer": match.group(2).strip(), "verdict": verdict})
    return found[:20]


def agreement_kind(text, agreement):
    key = normalize(text)
    for kind in ("confirm", "reject", "no_change"):
        if key and key in {normalize(a) for a in agreement.get(kind, [])}:
            return kind
    return None


# Claude Code marks a reply that quotes part of the agent's turn: a first line `<!-- attach -->`,
# the quoted passage as `>` lines, then the person's own words (60 of 1896 own messages in the two
# records on 2026-12-16, every one in that order). On qwen3.8 a quoted plan was judged as the
# person's decision (2026-12-16 replay, the Otty message), so the quote goes to the context and
# only the person's lines are judged.
ATTACH = "<!-- attach -->"


def split_quote(text):
    """(own words, quoted passage) of a message; the passage is empty when the message quotes nothing."""
    lines = (text or "").lstrip().split("\n")
    if lines[0].strip() != ATTACH:
        return text or "", ""
    quoted, own = [], []
    for line in lines[1:]:
        if line.lstrip().startswith(">") and not any(o.strip() for o in own):
            quoted.append(line.lstrip()[1:].removeprefix(" "))
        else:
            own.append(line)
    return "\n".join(own).strip(), "\n".join(quoted).strip()


def build_prompt(payload):
    message = payload.get("message", {})
    own, quoted = split_quote(message.get("text", ""))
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
    context = payload.get("context") or {}
    if not isinstance(context, dict):
        context = {}
    context = {
        "previous_agent_message": (context.get("previous_agent_message") or "")[:CONTEXT_LIMIT],
        "answered_question": (context.get("answered_question") or "")[:CONTEXT_LIMIT],
        "quoted_passage": quoted[:CONTEXT_LIMIT],
    }
    context = {key: value for key, value in context.items() if value}
    user = {
        "message": own,
        "context": context or None,
        "agent": message.get("agent"),
        "origin_class": message.get("origin_class"),
        "control": message.get("control"),
        "question": message.get("question"),
        "record_items": items,
        "last_restated": record.get("last_restated"),
    }
    return SYSTEM % limit, json.dumps(user, ensure_ascii=False)


def ask_ollama(system, user, url, model, timeout=120, num_ctx=NUM_CTX, keep_alive=None, think=None,
               extra=None):
    body = json.dumps(
        {
            "model": model,
            **({"keep_alive": keep_alive} if keep_alive else {}),
            **({"think": think} if think is not None else {}),
            "stream": False,
            "format": "json",
            "options": {"temperature": 0, "num_ctx": num_ctx, **(extra or {})},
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


def _api(url, path, timeout=STATUS_TIMEOUT):
    """GET one Ollama endpoint beside the chat URL and return its JSON."""
    with urllib.request.urlopen(url.rsplit("/api/", 1)[0] + path, timeout=timeout) as resp:
        return json.loads(resp.read())


def load_request(url, model):
    """(endpoint, body) that loads the model with the options the judged calls send."""
    body = json.dumps({"model": model, "keep_alive": KEEP_ALIVE, "think": THINK,
                       "options": {"num_ctx": NUM_CTX, **RUNNER_OPTIONS}})
    return url.rsplit("/api/", 1)[0] + "/api/generate", body


def start_load(url, model):
    """Load the model in a process of its own, with the context and keep-alive the calls use, so the
    load is not abandoned when this sidecar exits; its output goes nowhere, so the hook's pipes close."""
    endpoint, body = load_request(url, model)
    code = (
        "import sys, urllib.request; urllib.request.urlopen(urllib.request.Request(sys.argv[1], "
        "data=sys.argv[2].encode(), headers={'Content-Type': 'application/json'}), "
        "timeout=float(sys.argv[3])).read()"
    )
    subprocess.Popen(
        [sys.executable, "-I", "-c", code, endpoint, body, str(LOAD_TIMEOUT)],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True,
    )


def memory_check():
    """(fits, readings) from the host's reader of rule 9; it fits only when the reader exits 0."""
    try:
        done = subprocess.run(
            [sys.executable, "-I", MEMORY_CHECK, "--memory-check"],
            stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=STATUS_TIMEOUT,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return False, f"memory reader did not answer: {error}"
    readings = (done.stdout.strip() or done.stderr.strip() or f"exit {done.returncode}").splitlines()[-1]
    return done.returncode == 0, readings


def ready(url, model):
    """Raise NotReady unless `model` is loaded; start its load first when no model is loaded."""
    loaded = [m.get("name") or m.get("model") for m in _api(url, "/api/ps").get("models", [])]
    if model in loaded:
        return
    if loaded:
        raise NotReady(f"model not loaded and {', '.join(loaded)} is loaded; not loading it; no proposal")
    fits, readings = memory_check()
    if not fits:
        raise NotReady(f"model not loaded and host rule 9 refuses a load now ({readings}); not loading it; no proposal")
    start_load(url, model)
    raise NotReady("model not loaded; loading it in the background while no other model is in use; no proposal")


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
    text = message.get("text") or ""
    own = split_quote(text)[0]  # a quoted passage is the agent's text, never the person's answer
    if not own.strip():
        return {
            "kind": "ambiguous", "target": None, "reading": None, "language": "unknown",
            "confidence": 0.0, "evidence_span": "",
            "abstain_reason": "no words of the person's own",
        }
    answers = rendered_answers(own)
    if answers:
        # One message can answer several questions; each answer is a decision, and the caller fans
        # them out into one item each.
        return {
            "kind": "decision", "answers": answers, "target": None, "reading": None,
            "language": language_of(own), "confidence": 1.0,
            "evidence_span": own.strip()[:120], "abstain_reason": None,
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
    except NotReady as reason:
        return {
            "kind": "ambiguous", "target": None, "reading": None, "language": "unknown",
            "confidence": 0.0, "evidence_span": "", "abstain_reason": str(reason),
        }
    except TimeoutError:
        return {
            "kind": "ambiguous", "target": None, "reading": None, "language": "unknown",
            "confidence": 0.0, "evidence_span": "",
            "abstain_reason": "deadline reached; no proposal",
        }
    except (urllib.error.URLError, ValueError, KeyError) as error:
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
        ask=lambda s, u: {"kind": "constraint", "reading": "先不要动接口", "language": "zh", "confidence": 0.9},
    )
    assert out["kind"] == "constraint", out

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
        ask=lambda s, u: {"kind": "constraint", "reading": "[C-1 v2] " + "长" * 200, "language": "zh"},
    )
    assert out["kind"] == "ambiguous" and "over" in out["abstain_reason"], out

    out = decide(
        {"message": {"text": "加一条"}, "record": record},
        ask=lambda s, u: {"kind": "constraint", "reading": "[C-1 v2] 记录里加一条", "language": "zh", "confidence": 3},
    )
    assert out["reading"] == "记录里加一条" and out["confidence"] == 1.0, out

    out = decide(
        {"message": {"text": "请把这条转给 Claude。", "origin_class": "relayed"}, "record": record},
        ask=no_model,
    )
    assert out["kind"] == "ambiguous" and "relayed" in out["abstain_reason"], out

    reply = (
        "# Re: 等你定的五件事 ## 决定 1. [B] DR-0029 可以按草稿落地吗？ → **可以，按草稿落** _(确认了建议)_ "
        "2. [C] beta.11 超出的两项，接受这一次吗？ → **接受这一次** _(确认了建议)_ "
        "3. [D] 候选条件里的仓库怎么数？ → **只数能读到的** _(确认了建议)_"
    )
    out = decide({"message": {"text": reply}, "record": record}, ask=no_model)
    assert out["kind"] == "decision" and len(out["answers"]) == 3, out
    assert out["answers"][0]["question"] == "DR-0029 可以按草稿落地吗？", out["answers"][0]
    assert out["answers"][0]["answer"] == "可以，按草稿落", out["answers"][0]
    assert out["answers"][2]["question"] == "候选条件里的仓库怎么数？", out["answers"][2]
    assert all(a["verdict"] == "confirm" for a in out["answers"]), out["answers"]

    out = decide(
        {"message": {"text": reply, "origin_class": "relayed"}, "record": record},
        ask=no_model,
    )
    assert out["kind"] == "ambiguous" and "relayed" in out["abstain_reason"], out

    for text in ("渠道 A → **走 B** _(随手写的)_", "改动方向：旧 → **新**", "把 A 改成 B"):
        out = decide(
            {"message": {"text": text}, "record": record},
            ask=lambda s, u: {"kind": "constraint", "reading": "改", "language": "zh"},
        )
        assert out["kind"] == "constraint", (text, out)
    out = decide(
        {"message": {"text": "加一条"}, "record": record},
        ask=lambda s, u: {"kind": "new_instruction", "reading": "加一条"},
    )
    assert out["kind"] == "ambiguous" and "unknown kind" in out["abstain_reason"], out

    def too_slow(*_):
        raise TimeoutError("timed out")

    out = decide({"message": {"text": "加一条"}, "record": record}, ask=too_slow)
    assert out["kind"] == "ambiguous" and "deadline" in out["abstain_reason"], out

    _, user = build_prompt(
        {
            "message": {"text": "继续"},
            "context": {"previous_agent_message": "长" * 9000, "answered_question": ""},
            "record": record,
        }
    )
    sent = json.loads(user)["context"]
    assert list(sent) == ["previous_agent_message"], sent
    assert len(sent["previous_agent_message"]) == CONTEXT_LIMIT, len(sent["previous_agent_message"])

    _, user = build_prompt({"message": {"text": "继续"}, "record": record})
    assert json.loads(user)["context"] is None

    # warming: the model loaded, nothing loaded, memory refused, another chat model, only an embedding model
    global start_load, memory_check
    real_api, real_start, real_memory = _api, start_load, memory_check
    started = []
    start_load = lambda url, model: started.append(model)  # noqa: E731
    try:
        for loaded, fits, expect_start, expect_reason in (
            (["m"], False, False, None),
            ([], True, True, "loading it"),
            ([], False, False, "rule 9 refuses"),
            (["chat:27b"], True, False, "chat:27b is loaded"),
            (["embed:0.6b"], True, False, "embed:0.6b is loaded"),
        ):
            started.clear()
            memory_check = lambda fits=fits: (fits, "swap used 1 MB, pressure level 1" if fits else "pressure level 2")  # noqa: E731

            def fake_api(url, path, timeout=None, loaded=loaded):
                assert path == "/api/ps", path
                return {"models": [{"name": n} for n in loaded]}

            globals()["_api"] = fake_api
            try:
                ready("http://x/api/chat", "m")
                reason = None
            except NotReady as error:
                reason = str(error)
            assert (reason is None) == (expect_reason is None) and (not reason or expect_reason in reason), reason
            assert bool(started) == expect_start, (loaded, started)
    finally:
        globals()["_api"], start_load, memory_check = real_api, real_start, real_memory

    def not_ready(*_):
        raise NotReady("model not loaded; loading it")

    out = decide({"message": {"text": "加一条"}, "record": record}, ask=not_ready)
    assert out["kind"] == "ambiguous" and "loading it" in out["abstain_reason"], out

    # The warm-up and the judged calls must send the same options, or Ollama reloads the runner
    # between them; that is the whole reason NUM_CTX and RUNNER_OPTIONS match Hindsight's own calls.
    sent = []
    real_popen = subprocess.Popen
    subprocess.Popen = lambda argv, **kw: sent.append(json.loads(argv[5]))
    try:
        start_load("http://x/api/chat", "m")
    finally:
        subprocess.Popen = real_popen
    assert sent == [{"model": "m", "keep_alive": KEEP_ALIVE, "think": THINK,
                     "options": {"num_ctx": NUM_CTX, **RUNNER_OPTIONS}}], sent

    # A quoted passage is the agent's text the person replies to, not the person's words.
    seen = []
    out = decide(
        {"message": {"text": "<!-- attach -->\n> 改用 open --command 的路线\n> \n\n怎么解决"}, "record": record},
        ask=lambda system, user: seen.append(json.loads(user)) or {"kind": "question", "reading": "问怎么解决"},
    )
    assert seen[0]["message"] == "怎么解决", seen
    assert seen[0]["context"] == {"quoted_passage": "改用 open --command 的路线"}, seen
    out = decide({"message": {"text": "<!-- attach -->\n> 只有引用"}, "record": record}, ask=too_slow)
    assert out["kind"] == "ambiguous" and "person's own" in out["abstain_reason"], out
    # A rendered form answer inside the quote is the agent's text: it must not become the person's decision.
    form = "<!-- attach -->\n> 1. [B] DR-0029 可以按草稿落地吗？ → **可以，按草稿落** _(确认了建议)_\n\n按照建议"
    out = decide({"message": {"text": form}, "record": record}, ask=too_slow)
    assert "answers" not in out and "deadline" in out["abstain_reason"], out
    assert split_quote("<!-- attach -->\n> p1\n\n> p2\n\n我的话") == ("我的话", "p1\np2"), "two quoted blocks"
    assert split_quote("\n<!-- attach -->\n> q\n\n话") == ("话", "q"), "blank line before the marker"
    assert split_quote("没有标记\n> 引用") == ("没有标记\n> 引用", ""), "no marker: text unchanged"

    print("selftest ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--url", default=DEFAULT_URL)
    ap.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT,
                    help="seconds before the model call is abandoned and an abstain returned "
                         "(the delivery hook leaves about 10)")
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
    def ask(system, user):
        ready(args.url, args.model)
        return ask_ollama(system, user, args.url, args.model, timeout=args.timeout, keep_alive=KEEP_ALIVE,
                          think=THINK, extra=RUNNER_OPTIONS)

    result = decide(payload, ask=ask)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
