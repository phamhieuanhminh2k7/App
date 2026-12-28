# Free check of the ONE app and its ONE data folder (engine/places.py, start.py, move_data.py, tools/change_app.py), for real and not as a test copy, in a folder of this check: the app is opened, a chat
# changes it meanwhile in a temporary copy, the change comes in at the next opening; the data folder goes to another place while the app is open. No model, nothing paid, no sound.      python tools/test_one_app.py
import os, re, sys, json, time, shutil, stat, tempfile, subprocess, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); T = os.path.realpath(tempfile.mkdtemp(prefix="test_one_app_")); APP = os.path.join(T, "disk", "App"); DATA = APP + " data"; ME = os.path.join(T, "user"); os.makedirs(ME); BOX = os.path.join(T, "disk")
PARTS = ["engine", "preview", "phone", "crew", "format", "tools", "Open the app.cmd", ".gitignore", ".claude/skills/video-editor", ".claude/skills/workflow"]; ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, ascii(more)[:1500], flush=True)
ENV = {**{k: v for k, v in os.environ.items() if k not in ("APP_NOTE", "WORKSPACE", "LOGS_HOME", "PYTHONPYCACHEPREFIX", "HEAVY_LOCK", "APP_AGAIN")}, "USERPROFILE": ME, "HOME": ME, "CLAUDE_CONFIG_DIR": os.path.join(ME, ".claude"), "PHONE_BIND": "127.0.0.1", "PYTHONIOENCODING": "utf-8", "FLOW_STAND_IN": os.path.join(T, "answers.json"), "LEARN_WAIT": "99999", "PICKED": os.path.join(T, "picked.txt"),
       "GIT_AUTHOR_NAME": "check", "GIT_AUTHOR_EMAIL": "check@example.com", "GIT_COMMITTER_NAME": "check", "GIT_COMMITTER_EMAIL": "check@example.com", "GIT_CONFIG_GLOBAL": os.path.join(T, "gitconfig")}
open(ENV["GIT_CONFIG_GLOBAL"], "w").write("[core]\n\tautocrlf = false\n")
def run(*a, at=APP): r = subprocess.run(a, cwd=at, env=ENV, capture_output=True, text=True, encoding="utf-8", errors="replace"); return r.returncode, (r.stdout + r.stderr).strip()
def prints(top): return {os.path.relpath(os.path.join(d, f), top): os.stat(os.path.join(d, f)).st_mtime_ns for d, D, F in os.walk(top) if not (".git" in D and D.remove(".git")) for f in F}
change = lambda *a: run(sys.executable, "-B", os.path.join(APP, "tools", "change_app.py"), *a); same = lambda x, *y: os.path.normcase(os.path.abspath(x)) == os.path.normcase(os.path.join(*y))
class Open:
    """opened as his double-click does it: by the starter's own line, so by pythonw and without a black window (there its first print once ended it). Only no window of the app comes up"""
    def __init__(self, data=DATA, at=APP): self.data = data; subprocess.run(f'"{os.path.join(at, "his click.cmd")}"', shell=True, cwd=T, env=ENV, timeout=60); self.k = None; self.found()
    def found(self, but=None, s=60):
        t0 = time.time()
        while time.time() - t0 < s:
            time.sleep(0.2)
            try:
                k = json.load(open(os.path.join(self.data, "Memory", "app.json"), encoding="utf-8"))
                if k["pid"] != but and (not self.k or k["pid"] != self.k["pid"] or but is None): 
                    was, self.k = self.k, k
                    if "refused" not in self.ask("folder"): PIDS.add(k["pid"]); return self
                    self.k = was
            except (OSError, ValueError, KeyError): pass
        f = os.path.join(self.data, "Memory", "app.log"); raise RuntimeError("no answer: " + (open(f, encoding="utf-8", errors="replace").read()[-1500:] if os.path.isfile(f) else "it said nothing"))
    def ask(self, what, body=None):
        r = urllib.request.Request(f"{self.k['address']}/{what}", None if body is None else json.dumps(body).encode(), {"X-Key": self.k["key"], "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=30) as x: b = x.read(); return json.loads(b) if b[:1] in b"{[" and b else b.decode()
        except urllib.error.HTTPError as e: return {"refused": e.read().decode()}
    def film(self, title):
        v = self.ask("flow/video/new", {"skill": "Farm Shorts", "title": title, "open": False})["video"]; self.ask("flow/video/give", {"video": v, "resource": "topic", "material": {"text": "cows"}}); self.ask("flow/video/run", {"video": v}); f = os.path.join(self.data, "Workspace", "Projects", "Farm Shorts", "Videos", v.split("/")[-1], "flow.json")
        for _ in range(120):
            time.sleep(0.25)
            if json.load(open(f, encoding="utf-8")).get("run", {}).get("state") == "finished": return True
        return False
    def shut(self): subprocess.run(["taskkill", "/PID", str(self.k["pid"]), "/T", "/F"], capture_output=True); time.sleep(0.5); return self.k["pid"]
PIDS = set()
def copy_changes(n, f, text): p = os.path.join(DATA, "Trying out", n, *f.split("/")); open(p, "a", encoding="utf-8", newline="").write(text); return run("git", "commit", "-qam", n, at=os.path.join(DATA, "Trying out", n))
has = lambda f, text, at=APP: text in open(os.path.join(at, *f.split("/")), encoding="utf-8").read()
try:
    for f in subprocess.run(["git", "ls-files", "-z", "-co", "--exclude-standard", *PARTS], cwd=SRC, capture_output=True, check=True).stdout.decode().split("\0"):
        if f and os.path.isfile(os.path.join(SRC, f)) and not f.startswith("tools/test_"): os.makedirs(os.path.dirname(os.path.join(APP, f)), exist_ok=True); shutil.copyfile(os.path.join(SRC, f), os.path.join(APP, f))
    open(os.path.join(APP, "engine", "pick.py"), "w").write("import os\nprint(open(os.environ['PICKED'], encoding='utf-8').read())\n")      # stands in for the window of Windows
    click = open(os.path.join(APP, "Open the app.cmd"), encoding="utf-8").read(); assert click.count(" %1") == 1, click; open(os.path.join(APP, "his click.cmd"), "w", encoding="utf-8").write(click.replace(" %1", " --no-open --port 8900"))
    run("git", "init", "-q", "-b", "main"); run("git", "add", "-A"); c, s = run("git", "commit", "-qm", "the app"); assert not c, s
    before = prints(APP); json.dump({"writer": "=== text ===\nA cow on a hill."}, open(ENV["FLOW_STAND_IN"], "w"))
    # ---------- one app, one folder ----------
    a = Open(); w = a.ask("folder"); t("the app takes its one data folder beside it without a question", same(w["work"], DATA, "Workspace") and w["there"] and sorted(os.listdir(BOX)) == ["App", "App data"] and set(os.listdir(DATA)) == {"Memory", "References", "Workspace"}, (w, os.listdir(BOX), os.listdir(DATA)))
    t("  ... its window has the app's plain name", "<title>Video app</title>" in a.ask("")); t("  ... and no other workspace can be chosen", "refused" in a.ask("folder", {"path": T}))
    D = {"resources": [{"id": "topic", "name": "Topic", "type": "variable", "kind": "text"}, {"id": "text", "name": "Text", "kind": "text"}], "agents": [{"id": "writer", "name": "Writer", "reads": ["topic"], "instructions": "Write.", "steps": [{"works": ["write"], "gives": ["text"]}]}]}
    c, s = run(sys.executable, "-B", "-c", "import sys, json; sys.path.insert(0, 'engine'); import flow_skill as FS; FS.new('Farm Shorts', json.loads(sys.argv[1]))", json.dumps(D)); assert not c, s; t("a video is made", a.film("One"))
    # ---------- a chat changes the app while it is open ----------
    c, s = change("new", "blue"); d = os.path.join(DATA, "Trying out", "blue"); t("a chat gets a copy inside the data folder, nothing beside the app", not c and os.path.isfile(os.path.join(d, "engine", "app.py")) and sorted(os.listdir(BOX)) == ["App", "App data"], s)
    c, s = run(sys.executable, "-B", "-c", "import sys; sys.path.insert(0, 'engine'); import places; print(places.DATA); print(places.TRIAL)", at=d); t("  ... with data of its own, never the owner's", s.splitlines() == [d + " data", "True"], s)
    open(os.path.join(d, "engine", "DESK ROUTES.md"), "a").write("half"); c, s = change("finish", "blue"); t("  ... what is not committed is not brought in", c and "not committed" in s, s); run("git", "checkout", "-q", ".", at=d)
    copy_changes("blue", "engine/DESK ROUTES.md", "\nblue one\n"); c, s = change("finish", "blue"); t("finished while the app is open: it waits, the app's folder is untouched", not c and "waits" in s and prints(APP) == before, s); t("  ... and the copy is gone", not os.listdir(os.path.join(DATA, "Trying out")) and "blue" not in run("git", "worktree", "list")[1])
    change("new", "red"); t("a second change is laid on the one that waits", has("engine/DESK ROUTES.md", "blue one", os.path.join(DATA, "Trying out", "red"))); copy_changes("red", "engine/app.py", "\nthis is no python\n"); c, s = change("finish", "red"); t("a copy that does not start is not brought in", c and "does not start" in s and not has("engine/app.py", "no python"), s); c, s = change("drop", "red"); c2, s2 = change("drop", "red", "--sure"); t("  ... it is thrown away only when told so twice", c and not c2, (s, s2))
    a.film("Two"); a.shut(); a = Open(); t("opened again: the finished change is in", has("engine/DESK ROUTES.md", "blue one") and "ready" not in run("git", "branch")[1] and run("git", "status", "--porcelain")[1] == "", run("git", "status", "--porcelain")[1])
    a.shut(); change("new", "green"); copy_changes("green", "engine/DESK ROUTES.md", "\ngreen\n"); c, s = change("finish", "green"); t("finished while the app is closed: it is in at once", not c and "in the app" in s and has("engine/DESK ROUTES.md", "green"), s); before = prints(APP)
    # ---------- the data goes to another place, the app stays open ----------
    a = Open(); pid = a.k["pid"]; key = a.k["key"]; far = os.path.join(T, "another place"); os.makedirs(far); os.makedirs(os.path.join(DATA, "References", "Someone")); open(os.path.join(DATA, "References", "Someone", "film ♟️.mp4"), "wb").write(os.urandom(3_000_000)); os.makedirs(os.path.join(DATA, "Old things", "empty")); was = {k: v for k, v in prints(DATA).items() if not k.startswith("Memory")}
    pick = lambda p: (open(ENV["PICKED"], "w", encoding="utf-8").write(p), a.ask("data", {"do": "pick"}))[1]
    t("not into itself, not into the app, not where something lies", all("refused" in pick(p) for p in (os.path.join(DATA, "References"), APP, BOX)), pick(BOX)); t("  ... and nowhere he did not choose", "refused" in a.ask("data", {"do": "move", "to": "C:/elsewhere"}))
    change("new", "busy"); g = pick(far); t("  ... nor while a chat's copy lies in it", same(g.get("to", "-"), far, "App data") and "chat" in a.ask("data", {"do": "move", "to": g.get("to")}).get("refused", ""), g); change("drop", "busy")
    chat = os.path.join(DATA, "Memory", "flow chats", "farm_shorts", "main", "_skill"); os.makedirs(chat, exist_ok=True); W = os.path.join(DATA, "Memory"); json.dump({"model": "opus", "talks": {os.path.normcase(W): {"work": W, "session": "11111111-1111-1111-1111-111111111111", "log": [{"kind": "claude", "text": "I made two agents."}]}}}, open(os.path.join(chat, "chat.json"), "w"))
    g = pick(far); r = a.ask("data", {"do": "move", "to": g["to"]}); NEW = os.path.join(far, "App data"); a.data = NEW; a.found(but=pid); t("moved: the app opened again by itself, at the same address with the same key", r == {"ok": True} and a.k["key"] == key and a.k["pid"] != pid, (r, a.k["address"])); w = a.ask("folder")
    for _ in range(60):
        if not os.path.exists(DATA): break
        time.sleep(0.25)
    now = {k: v for k, v in prints(NEW).items() if not k.startswith("Memory")}; t("  ... everything is there, nothing twice: the old folder is gone", not os.path.exists(DATA) and set(was) <= set(now) and os.path.isdir(os.path.join(NEW, "Old things", "empty")) and os.listdir(BOX) == ["App"], (os.path.exists(DATA) and list(prints(DATA)), sorted(set(was) - set(now))[:9]))
    t("  ... the workspace is trusted and works there, the talk is there", same(w["work"], NEW, "Workspace") and w["strange"] == [] and a.film("Three") and [x.get("text") for x in a.ask("flow/skill/chat?name=Farm%20Shorts").get("lines", [])] == ["I made two agents."], w)
    a.shut(); L = [k for k in prints(NEW) if k.lower().endswith((".json", ".flow")) and re.search(r"disk[\\/]+App data", open(os.path.join(NEW, k), encoding="utf-8", errors="replace").read())]; t("  ... no file names the old place any more", not L, L[:9]); a = Open(NEW); t("  ... and it is found there the next time", same(a.ask("folder")["work"], NEW, "Workspace")); a.shut()
    os.rename(NEW, NEW + " off"); r = subprocess.run([sys.executable, os.path.join(APP, "engine", "start.py"), "--no-open"], cwd=T, env=ENV, capture_output=True, text=True, timeout=60); time.sleep(5); t("the disk with the data is not there: the app says so and begins no empty one", not os.path.exists(DATA) and not os.path.exists(os.path.join(NEW, "Workspace")), (r.stdout + r.stderr)[-400:])
    now = prints(APP); t("the app wrote nothing into its own folder", now == before, [k for k in set(now) | set(before) if now.get(k) != before.get(k)][:9]); t("  ... and into the user's folder only where the data lies", [k for k in prints(ME) if ".claude" not in k] == [".video-app.json"], list(prints(ME))[:9])
except Exception as e: import traceback; traceback.print_exc(); t(f"the check broke off: {e!r}", False)
for d in (DATA, os.path.join(T, "another place", "App data")):
    try: PIDS.add(json.load(open(os.path.join(d, "Memory", "app.json"), encoding="utf-8"))["pid"])
    except (OSError, ValueError, KeyError): pass
for p in PIDS: subprocess.run(["taskkill", "/PID", str(p), "/T", "/F"], capture_output=True)
def again(f, p, _):
    try: os.chmod(p, stat.S_IWRITE); f(p)
    except OSError: pass
time.sleep(1); print(f"{ok} passed, {bad} failed"); shutil.rmtree(T, onexc=again); sys.exit(1 if bad else 0)
