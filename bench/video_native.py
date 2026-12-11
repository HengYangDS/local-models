from paths import LOOSE, evidence
import json, os, subprocess, sys, time, urllib.request, urllib.error

BLOB = os.path.expanduser("~/.ollama/models/blobs/sha256-daea797ee6a0390bb39e5326cc8655400d2adaff038a9ef663991723546af1f5")
MMPROJ = os.path.expanduser("~/.ollama/models/blobs/sha256-fa3362663e3f003bf4b5af85b263beab3f9ca2deb1375b4237445cba3e159b2e")
PORT = 18080
BASE = f"http://127.0.0.1:{PORT}"

log = open(str(LOOSE / "llama-video.log"), "wb")
proc = subprocess.Popen(
    ["/opt/homebrew/bin/llama-server", "-m", BLOB, "--mmproj", MMPROJ,
     "-c", "32768", "-np", "1", "--port", str(PORT), "--no-webui",
     "-fa", "auto", "--video-fps", "1", "--log-verbosity", "2",
     "--media-path", evidence("vid")],
    stdout=log, stderr=subprocess.STDOUT)
print(f"server pid {proc.pid}, loading...", flush=True)

def get(path, timeout=5):
    with urllib.request.urlopen(BASE + path, timeout=timeout) as r:
        return r.status, r.read()[:200]

ready = False
t0 = time.time()
while time.time() - t0 < 600:
    if proc.poll() is not None:
        print("server exited early:", proc.returncode); sys.exit(1)
    try:
        s, _ = get("/health", 3)
        if s == 200:
            ready = True; break
    except Exception:
        pass
    time.sleep(3)
print(f"ready={ready} after {time.time()-t0:.0f}s", flush=True)
if not ready:
    proc.terminate(); sys.exit(1)

def ask(text, video, n=300):
    body = {"model": "qwen4", "temperature": 0, "max_tokens": n, "messages": [{
        "role": "user", "content": [
            {"type": "text", "text": text},
            {"type": "video_url", "video_url": {"url": "file://" + os.path.basename(video)}},
        ]}]}
    req = urllib.request.Request(BASE + "/v1/chat/completions",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=1800) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}: {e.read()[:300]}", time.perf_counter() - t
    msg = d["choices"][0]["message"]["content"]
    u = d.get("usage", {})
    return f"{msg}\n[tokens prompt={u.get('prompt_tokens')} completion={u.get('completion_tokens')}]", time.perf_counter() - t

try:
    for name, video, q in [
        ("A 方向", evidence("vid") + "/a.mp4",
         "这是 6 秒的视频。红色方块在视频里往哪个方向移动？只回答：向左、向右、向上、向下 之一，再补一句依据。"),
        ("B 顺序", evidence("vid") + "/b.mp4",
         "这是 12 秒的视频，画面里依次出现数字。三个数字按出现先后是什么顺序？只输出三个数字，用箭头连接。"),
    ]:
        print(f"\n== {name}", flush=True)
        ans, el = ask(q, video)
        print(f"elapsed {el:.1f}s")
        print(ans[:600])
finally:
    proc.terminate()
    try: proc.wait(20)
    except Exception: proc.kill()
    log.close()
    print("\nserver stopped")
