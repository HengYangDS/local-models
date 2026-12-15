"""Render a replay's proposals for review: a Markdown sheet to read, and a one-card-at-a-time HTML
page to mark up.

Reads the scratch home the replay wrote (proposals.jsonl beside words.jsonl). Both outputs come
from one list of cards, so they cannot disagree. The HTML page shows one card at a time with the
proposed level and reading already filled in: the person fixes what is wrong and accepts, or
rejects; whether the level or the reading was changed is read from the difference, and the time
on each card is measured while the page is visible. Marks are kept in the page's localStorage and
can be exported as JSON. Nothing is written to any record.

Surveyed 2026-12-15 (tool-survey "交互式审阅卡片 逐张打标 自动计时 导出结果 HTML"): no deployed
skill, library entry or CLI marks up cards with per-card timing; answer-me-with-html builds static
explainer pages only, so the page is generated here.

Usage: python3.14 render_cards.py --home DIR --out FILE [--html FILE]
"""

import argparse
import json
from datetime import datetime
from pathlib import Path

LEVELS = ("goal", "constraint", "decision", "task", "question")
LEVEL_NOTE = {
    "goal": "目标",
    "constraint": "约束",
    "decision": "决定",
    "task": "任务",
    "question": "提问",
    "correction": "更正",
    "unrelated": "不记",
    "ambiguous": "判不了",
}


def local_time(stamp):
    """A ledger timestamp (UTC, ISO 8601) in this host's local time, to the minute."""
    try:
        return datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone().strftime("%m-%d %H:%M")
    except (AttributeError, ValueError):
        return stamp or ""


def entries(path):
    if not path.exists():
        return []
    return [json.loads(line)["entry"] for line in path.open() if line.strip()]


def collect(home):
    """Every stored proposal, split into cards, abstentions and the unrelated count."""
    cards, abstentions, unrelated = [], [], 0
    for folder in sorted((home / "records").iterdir()):
        words = {e["sha256"]: e for e in entries(folder / "words.jsonl")}
        for entry in entries(folder / "proposals.jsonl"):
            text = (words.get(entry.get("sha256"), {}).get("text") or "").strip()
            answer = entry.get("answer") or {}
            kind = answer.get("kind")
            if kind == "unrelated":
                unrelated += 1
            elif kind == "ambiguous" or answer.get("abstain_reason"):
                abstentions.append(
                    {"record": folder.name, "text": text, "reason": answer.get("abstain_reason") or ""}
                )
            else:
                cards.append(
                    {
                        "number": len(cards) + 1,
                        "record": folder.name,
                        "time": local_time(entry.get("time")),
                        "message_id": entry.get("message_id"),
                        "sha256": entry.get("sha256"),
                        # one mark per message: the same words sent twice are two cards
                        "key": f"{entry.get('message_id')}|{entry.get('question') or ''}",
                        "text": text,
                        "kind": kind,
                        "confidence": answer.get("confidence", 0),
                        "reading": answer.get("reading") or "",
                        "evidence": (answer.get("evidence_span") or "")[:80],
                        "target": (answer.get("target") or {}).get("entry"),
                    }
                )
    return cards, abstentions, unrelated


def markdown(cards, abstentions, unrelated):
    lines = [
        "# 真实提案审阅（回放）",
        "",
        f"卡片 {len(cards)} 张，判不了 {len(abstentions)} 条，不记（unrelated）{unrelated} 条。",
        "",
    ]
    for card in cards:
        quote = "\n".join("> " + line for line in card["text"].splitlines() or [""])
        lines += [f"### {card['number']}. {card['record']} · {card['time']}", "", quote, ""]
        lines.append(
            f"- 建议：**{card['kind']}**（{LEVEL_NOTE.get(card['kind'], card['kind'])}）；"
            f"置信度 {card['confidence']}"
        )
        if card["reading"]:
            lines.append(f"- 读法：{card['reading']}")
        if card["target"]:
            lines.append(f"- 指向：{card['target']}")
        if card["evidence"]:
            lines.append(f"- 证据：「{card['evidence']}」")
        lines.append("")
    if abstentions:
        lines += ["## 判不了", ""]
        lines += [f"- {a['record']}（{a['reason']}）：「{a['text'][:60]}」" for a in abstentions]
        lines.append("")
    return "\n".join(lines)


PAGE = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>提案审阅</title>
<style>
:root { color-scheme: light dark; --fg:#1d1d1f; --bg:#fafafa; --card:#fff; --muted:#6e6e73;
  --line:#d2d2d7; --accent:#0a66c2; --bad:#b3261e; --ok:#1b7f3b; }
@media (prefers-color-scheme: dark) { :root { --fg:#f2f2f7; --bg:#161618; --card:#222225;
  --muted:#a1a1a6; --line:#3a3a3d; --accent:#5aa2ff; --bad:#ff8a80; --ok:#6fd38c; } }
* { box-sizing: border-box; }
body { margin:0; font:16px/1.6 -apple-system, "PingFang SC", sans-serif; color:var(--fg);
  background:var(--bg); }
main { max-width: 760px; margin: 0 auto; padding: 24px 20px 48px; }
.bar { height:6px; background:var(--line); border-radius:3px; overflow:hidden; }
.bar > div { height:100%; background:var(--accent); width:0; transition:width .2s; }
.meta { display:flex; justify-content:space-between; color:var(--muted); font-size:14px;
  margin:10px 0 16px; }
.card { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:20px; }
blockquote { margin:0 0 16px; padding:10px 14px; border-left:4px solid var(--accent);
  white-space:pre-wrap; font-size:17px; }
label { display:block; font-size:14px; color:var(--muted); margin:14px 0 6px; }
select, textarea, input { width:100%; font:inherit; color:var(--fg); background:var(--bg);
  border:1px solid var(--line); border-radius:8px; padding:8px 10px; }
textarea { min-height:72px; resize:vertical; }
.hint { color:var(--muted); font-size:13px; margin-top:6px; }
.changed { border-color:var(--accent); }
.actions { display:flex; gap:10px; margin-top:20px; flex-wrap:wrap; }
button { font:inherit; border-radius:8px; padding:10px 18px; border:1px solid var(--line);
  background:var(--card); color:var(--fg); cursor:pointer; }
button.primary { background:var(--accent); border-color:var(--accent); color:#fff; }
button.reject { color:var(--bad); border-color:var(--bad); }
.mark { margin-top:12px; font-size:14px; color:var(--muted); }
table { border-collapse:collapse; width:100%; margin:12px 0; }
td, th { border-bottom:1px solid var(--line); padding:8px 6px; text-align:left; }
kbd { border:1px solid var(--line); border-radius:4px; padding:0 5px; font-size:12px; }
</style></head>
<body><main>
<div class="bar"><div id="bar"></div></div>
<div class="meta"><span id="progress"></span><span id="where"></span></div>
<div id="view"></div>
</main>
<script>
const CARDS = __CARDS__;
const LEVELS = __LEVELS__;
const NOTE = __NOTE__;
const KEY = "symphron-review-v2:" + __KEY__;
let state = JSON.parse(localStorage.getItem(KEY) || '{"marks":{},"at":0}');
window.reviewState = state;
let shownAt = 0, spent = 0;

function save() { localStorage.setItem(KEY, JSON.stringify(state)); window.reviewState = state; }
function startClock() { spent = 0; shownAt = document.hidden ? 0 : performance.now(); }
function stopClock() { if (shownAt) { spent += performance.now() - shownAt; shownAt = 0; } return spent; }
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stopClock(); else if (!shownAt) shownAt = performance.now();
});

function esc(s) { return String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c])); }

function render() {
  const done = Object.keys(state.marks).length;
  document.getElementById("bar").style.width = (100 * done / CARDS.length) + "%";
  if (state.at >= CARDS.length) return summary();
  const c = CARDS[state.at], m = state.marks[c.key];
  const level = m ? m.level : c.kind, reading = m ? m.reading : c.reading;
  const known = LEVELS.includes(level);
  document.getElementById("progress").textContent = `第 ${state.at + 1} / ${CARDS.length} 张 · 已标 ${done}`;
  document.getElementById("where").textContent = `${c.record} · ${c.time}`;
  const options = LEVELS.map(l => `<option value="${l}" ${l === level ? "selected" : ""}>${l}（${NOTE[l]}）</option>`).join("")
    + `<option value="__other" ${known ? "" : "selected"}>其他（自己填）</option>`;
  document.getElementById("view").innerHTML = `
    <div class="card">
      <blockquote>${esc(c.text)}</blockquote>
      <label>级别（建议 ${esc(c.kind)}，置信度 ${c.confidence}）</label>
      <select id="level">${options}</select>
      <input id="other" placeholder="写你认为的类型，例如 plan" style="margin-top:8px;display:${known ? "none" : "block"}" value="${known ? "" : esc(level)}">
      <label>读法</label>
      <textarea id="reading">${esc(reading)}</textarea>
      <div class="hint">${c.evidence ? "证据：「" + esc(c.evidence) + "」" : ""}${c.target ? " · 指向 " + esc(c.target) : ""}</div>
      <div class="actions">
        <button class="primary" id="accept">接受 <kbd>⌘↵</kbd></button>
        <button class="reject" id="reject">拒绝：不该记 <kbd>⌘⌫</kbd></button>
        <button id="back" ${state.at === 0 ? "disabled" : ""}>上一张</button>
      </div>
      <div class="mark">${m ? "已标：" + label(m) + "（可改，重新点一次即覆盖）" : "直接改级别或读法，再点接受，就算「改后接受」。"}</div>
    </div>`;
  const sel = document.getElementById("level"), other = document.getElementById("other"),
        area = document.getElementById("reading");
  const mark = () => { sel.classList.toggle("changed", currentLevel() !== c.kind);
                       area.classList.toggle("changed", area.value.trim() !== c.reading.trim()); };
  sel.onchange = () => { other.style.display = sel.value === "__other" ? "block" : "none"; mark(); };
  other.oninput = mark; area.oninput = mark; mark();
  document.getElementById("accept").onclick = () => decide("accept");
  document.getElementById("reject").onclick = () => decide("reject");
  document.getElementById("back").onclick = () => { stopClock(); state.at = Math.max(0, state.at - 1); save(); render(); startClock(); };
  startClock();
}

function currentLevel() {
  const sel = document.getElementById("level");
  return sel.value === "__other" ? (document.getElementById("other").value.trim() || "other") : sel.value;
}

function label(m) {
  if (m.verdict === "reject") return "拒绝";
  const parts = [];
  if (m.level_changed) parts.push("改级别为 " + m.level);
  if (m.reading_changed) parts.push("改读法");
  return parts.length ? "改后接受（" + parts.join("、") + "）" : "接受";
}

function decide(verdict) {
  const c = CARDS[state.at];
  const level = currentLevel(), reading = document.getElementById("reading").value.trim();
  const before = state.marks[c.key];
  state.marks[c.key] = {
    number: c.number, record: c.record, message_id: c.message_id, proposed_level: c.kind,
    verdict, level, reading,
    level_changed: verdict === "accept" && level !== c.kind,
    reading_changed: verdict === "accept" && reading !== c.reading.trim(),
    seconds: Math.round(((before ? before.seconds * 1000 : 0) + stopClock())) / 1000,
    marked_at: new Date().toISOString(),
  };
  state.at += 1; save(); render();
}

function summary() {
  const marks = Object.values(state.marks), n = marks.length;
  const acc = marks.filter(m => m.verdict === "accept");
  const plain = acc.filter(m => !m.level_changed && !m.reading_changed).length;
  const lvl = acc.filter(m => m.level_changed).length, rd = acc.filter(m => m.reading_changed).length;
  const secs = marks.map(m => m.seconds).sort((a, b) => a - b);
  const med = n ? secs[Math.floor(n / 2)] : 0, total = secs.reduce((a, b) => a + b, 0);
  const others = acc.filter(m => !LEVELS.includes(m.level)).map(m => m.level);
  const pct = (a, b) => b ? Math.round(100 * a / b) + "%" : "—";
  document.getElementById("progress").textContent = `已标 ${n} / ${CARDS.length} 张`;
  document.getElementById("where").textContent = "";
  document.getElementById("view").innerHTML = `
    <div class="card">
      <h2 style="margin-top:0">审完了</h2>
      <table>
        <tr><th>接受（含改后接受）</th><td>${acc.length} / ${n}（${pct(acc.length, n)}）</td></tr>
        <tr><th>原样接受</th><td>${plain}</td></tr>
        <tr><th>接受的里面改了级别</th><td>${lvl} / ${acc.length}（${pct(lvl, acc.length)}）</td></tr>
        <tr><th>接受的里面改了读法</th><td>${rd} / ${acc.length}（${pct(rd, acc.length)}）</td></tr>
        <tr><th>拒绝</th><td>${n - acc.length}</td></tr>
        <tr><th>每张用时中位数</th><td>${med.toFixed(1)} 秒（合计 ${Math.round(total)} 秒）</td></tr>
        <tr><th>填了「其他」类型</th><td>${others.length ? esc(others.join("、")) : "无"}</td></tr>
      </table>
      <div class="actions">
        <button class="primary" id="export">导出结果（JSON）</button>
        <button id="again">回到第一张复查</button>
      </div>
      <div class="mark">结果已存在这个页面里；Claude 能直接读，不导出也行。</div>
    </div>`;
  document.getElementById("export").onclick = () => {
    const blob = new Blob([JSON.stringify(state, null, 2)], {type: "application/json"});
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob);
    a.download = "review-" + __KEY__ + ".json"; a.click();
  };
  document.getElementById("again").onclick = () => { state.at = 0; save(); render(); };
}

document.addEventListener("keydown", e => {
  if (state.at >= CARDS.length) return;
  if ((e.metaKey || e.ctrlKey) && e.key === "Enter") { e.preventDefault(); decide("accept"); }
  if ((e.metaKey || e.ctrlKey) && e.key === "Backspace") { e.preventDefault(); decide("reject"); }
});
render();
</script></body></html>
"""


def page(cards, key):
    def data(value):
        return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")

    return (
        PAGE.replace("__CARDS__", data(cards))
        .replace("__LEVELS__", data(list(LEVELS)))
        .replace("__NOTE__", data(LEVEL_NOTE))
        .replace("__KEY__", data(key))
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--home", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--html", type=Path)
    options = parser.parse_args()

    cards, abstentions, unrelated = collect(options.home)
    options.out.parent.mkdir(parents=True, exist_ok=True)
    options.out.write_text(markdown(cards, abstentions, unrelated), encoding="utf-8")
    if options.html:
        options.html.write_text(page(cards, options.home.parent.name), encoding="utf-8")
    print(
        f"cards {len(cards)}, abstained {len(abstentions)}, unrelated {unrelated} -> {options.out}"
        + (f", {options.html}" if options.html else "")
    )


if __name__ == "__main__":
    main()
