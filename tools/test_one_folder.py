# Free check of the ONE folder (engine/places.py, workspace.moved): the app as he uses it, for real and not as a test copy, in a folder of this check: it is opened, works, is closed, the whole
# folder is copied to another place, the old one is gone, and everything is there and runs. No model, nothing paid, no sound.      python tools/test_one_folder.py
import os, re, sys, json, time, shutil, tempfile, subprocess, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); T = tempfile.mkdtemp(prefix="test_one_folder_"); ONE = os.path.join(T, "First place", "Video app"); TWO = os.path.join(T, "Another", "disk", "Video app"); ME = os.path.join(T, "user"); os.makedirs(ME)
PARTS = ["engine", "preview", "phone", "relay", "resources", "crew", "format", "tools", ".claude/skills/video-editor", ".claude/skills/workflow"]
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, ascii(more)[:1500], flush=True)
def prints(top): return {os.path.join(d, f): os.stat(os.path.join(d, f)).st_mtime_ns for d, _, F in os.walk(top) for f in F}
def env(): return {**{k: v for k, v in os.environ.items() if k not in ("APP_NOTE", "WORKSPACE", "LOGS_HOME", "PYTHONPYCACHEPREFIX", "HEAVY_LOCK", "VIDEO_APP")}, "USERPROFILE": ME, "HOME": ME, "CLAUDE_CONFIG_DIR": os.path.join(ME, ".claude"), "PHONE_BIND": "127.0.0.1", "PYTHONIOENCODING": "utf-8", "FLOW_STAND_IN": os.path.join(T, "answers.json"), "LEARN_WAIT": "99999"}
class Open:
    def __init__(self, home, port):
        self.home = home; self.log = open(os.path.join(T, f"said {port}.txt"), "w+", encoding="utf-8", errors="replace"); self.p = subprocess.Popen([sys.executable, os.path.join(home, "App", "versions", "2026-01-01 1", "engine", "app.py"), "--no-open", "--port", str(port)], cwd=T, env=env(), stdin=subprocess.DEVNULL, stdout=self.log, stderr=self.log, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); self.k = None
        for _ in range(240):
            time.sleep(0.25)
            if self.p.poll() is not None: raise RuntimeError("it ended: " + self.said())
            try:
                k = json.load(open(os.path.join(home, "Memory", "app.json"), encoding="utf-8"))
                if k["pid"] == self.p.pid: self.k = k; self.ask("folder"); return
            except (OSError, ValueError, KeyError): pass
        raise RuntimeError("no answer: " + self.said())
    def said(self): self.log.flush(); self.log.seek(0); return self.log.read()[-1500:]
    def ask(self, what, body=None):
        r = urllib.request.Request(f"{self.k['address']}/{what}", None if body is None else json.dumps(body).encode(), {"X-Key": self.k["key"], "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=30) as x: return json.loads(x.read() or b"null")
        except urllib.error.HTTPError as e: return {"refused": e.read().decode()}
    def run(self, v):
        self.ask("flow/video/run", {"video": v}); f = None
        for _ in range(120):
            time.sleep(0.25); f = next((os.path.join(d, "flow.json") for d, _, F in os.walk(os.path.join(self.home, "Workspace", "Projects")) if os.path.basename(d) == v.split("/")[-1] and "flow.json" in F), None)
            if f and json.load(open(f, encoding="utf-8")).get("run", {}).get("state") == "finished": return True
        return False
    def shut(self): self.p.kill(); self.p.wait(); self.log.close()
a = None
try:
    to = os.path.join(ONE, "App", "versions", "2026-01-01 1")
    for f in subprocess.run(["git", "ls-files", "-z", *PARTS], cwd=APP, capture_output=True, check=True).stdout.decode().split("\0"):
        if f and os.path.isfile(os.path.join(APP, f)) and not f.startswith("tools/test_"): os.makedirs(os.path.dirname(os.path.join(to, f)), exist_ok=True); shutil.copyfile(os.path.join(APP, f), os.path.join(to, f))
    before = prints(to); json.dump({"writer": "=== text ===\nA cow on a hill."}, open(os.path.join(T, "answers.json"), "w"))
    a = Open(ONE, 8930); w = a.ask("folder"); same = lambda x, *y: os.path.normcase(os.path.abspath(x)) == os.path.normcase(os.path.join(*y))
    t("the workspace beside the app is taken without a question", same(w["work"], ONE, "Workspace") and w["there"], w)
    t("the memory lies in the folder too, the key and the line for heavy work in it", os.path.isfile(os.path.join(ONE, "Memory", "app.json")) and os.path.isfile(os.path.join(ONE, "Memory", "shared", "this PC.json")), os.listdir(os.path.join(ONE, "Memory")))
    os.makedirs(os.path.join(ONE, "References", "Someone")); R = [("refused" in a.ask("folder", {"path": os.path.join(ONE, *x)})) for x in ((), ("App",), ("Memory",), ("References",), ("References", "Someone"))]; t("neither the folder itself, nor the app, its memory or the references can be the workspace", R == [True] * 5, R)
    D = {"resources": [{"id": "topic", "name": "Topic", "type": "variable", "kind": "text"}, {"id": "text", "name": "Text", "kind": "text"}], "agents": [{"id": "writer", "name": "Writer", "reads": ["topic"], "instructions": "Write.", "steps": [{"works": ["write"], "gives": ["text"]}]}]}
    x = subprocess.run([sys.executable, "-c", "import sys, json; sys.path.insert(0, sys.argv[1]); import flow_skill as FS; FS.new('Farm Shorts', json.loads(sys.argv[2]))", os.path.join(to, "engine"), json.dumps(D)], env=env(), capture_output=True, text=True); assert not x.returncode, x.stderr
    v = a.ask("flow/video/new", {"skill": "Farm Shorts", "title": "One", "open": False})["video"]; a.ask("flow/video/give", {"video": v, "resource": "topic", "material": {"text": "cows"}}); t("a video is made there", a.run(v), a.said())
    chat = os.path.join(ONE, "Memory", "flow chats", "farm_shorts", "main", "_skill"); os.makedirs(chat); W = os.path.join(ONE, "Memory"); json.dump({"model": "opus", "talks": {os.path.normcase(W): {"work": W, "session": "11111111-1111-1111-1111-111111111111", "log": [{"kind": "claude", "text": "I made two agents."}]}}}, open(os.path.join(chat, "chat.json"), "w"))
    a.shut(); now = prints(to); t("the app wrote nothing into itself", now == before, [os.path.relpath(f, to) for f in set(now) | set(before) if now.get(f) != before.get(f)][:9]); t("  ... and nothing into the user's own folder", not [f for f in prints(ME) if ".claude" not in f], list(prints(ME))[:9])
    # ---------- the one folder is copied to a new place ----------
    shutil.copytree(ONE, TWO); shutil.rmtree(os.path.dirname(ONE)); a = Open(TWO, 8950); w = a.ask("folder"); t("copied to another place: it opens there with its workspace", same(w["work"], TWO, "Workspace") and w["there"], w); t("  ... and asks for no trust: the key came along", w["strange"] == [], w)
    t("  ... the talk about the workflow is still there", [x.get("text") for x in a.ask("flow/skill/chat?name=Farm%20Shorts").get("lines", [])] == ["I made two agents."], a.ask("flow/skill/chat?name=Farm%20Shorts"))
    v2 = a.ask("flow/video/new", {"skill": "Farm Shorts", "title": "Two", "open": False})["video"]; a.ask("flow/video/give", {"video": v2, "resource": "topic", "material": {"text": "hens"}}); t("  ... the workflow runs there", a.run(v2), a.said())
    a.shut(); L = [f for f in prints(TWO) if f.lower().endswith((".json", ".flow")) and os.sep + "App" + os.sep not in f and re.search(r"First place", open(f, encoding="utf-8", errors="replace").read())]; t("  ... no file names the old place any more", not L and not os.path.exists(ONE), L[:9])
except Exception as e: import traceback; traceback.print_exc(); t(f"the check broke off: {e!r}", False)
finally: a and a.p.poll() is None and a.p.kill()
time.sleep(0.5); print(f"{ok} passed, {bad} failed"); shutil.rmtree(T, ignore_errors=True); sys.exit(1 if bad else 0)
