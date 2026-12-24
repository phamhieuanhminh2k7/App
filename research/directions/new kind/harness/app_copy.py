# A TEST COPY of the owner's video app for one arm of the experiment: own skills, projects, logs, port. Read HOWTO.md beside this file.
#   python app_copy.py <arm folder> <big folder> check | rehearse | real | go_on | state | say <resource id> | stop
# The arm folder holds flow.py (NAME, TITLE, GIVE, flow()), tools.py (your code tools), and for rehearse answers.json.
import os, re, sys, json, time, shutil, subprocess, importlib.util, urllib.request, urllib.parse, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, *[".."] * 4)); ARM, BIG, DO = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]; FREE = DO == "rehearse" or "free" in sys.argv
T = os.path.join(BIG, "app rehearsal" if FREE else "app"); note = os.path.join(T, "state", "app.json"); LOG = os.path.join(ARM, "rehearsal log.txt" if FREE else "run log.txt"); LAST = os.path.join(T, "video.txt"); PORT = 8831
for d in ("state", "work"): os.makedirs(os.path.join(T, d), exist_ok=True)
for k in ("FLOW_STAND_IN", "VOICE_STANDIN"): os.environ.pop(k, None)
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), APP_NOTE=note, PHONE_BIND="127.0.0.1", LEARN_WAIT="999999", VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit",
                  NK_LOG=os.path.join(ARM, "rehearsal lock.jsonl" if FREE else "lock.jsonl"), NK_TOOLS=os.path.join(ARM, "tools.py"), PYTHONPATH=os.path.join(HERE, "hook"), PYTHONIOENCODING="utf-8", CLAUDE_CODE_DISABLE_AUTO_MEMORY="1")
if "way 2" in ARM.replace("\\", "/").split("/"): os.environ["NK_PLAIN"] = "1"
if FREE: os.environ["FLOW_STAND_IN"] = os.path.join(ARM, "answers.json")
sys.path[:0] = [os.path.join(APP, "engine"), HERE]; sys.stdout.reconfigure(encoding="utf-8")
def say(*a):
    t = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a); print(t, flush=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(t + "\n")
def mine():
    s = importlib.util.spec_from_file_location("nk_flow", os.path.join(ARM, "flow.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def write():
    import launch; Q = launch.load(); import flow_skill as FS
    m = mine(); d = m.flow(); f = FS.path(m.NAME); assert os.path.abspath(f).startswith(T)
    if os.path.isfile(f): os.remove(f)
    FS.new(m.NAME, d); made = {g for a in d["agents"] for s in a["steps"] for g in s["gives"]}; bad = []
    for a in d["agents"]:
        if a["kind"] == "tool" and a.get("tool") not in Q.TOOLS: bad.append(f"{a['id']}: there is no tool '{a.get('tool')}'")
        for s in a["steps"]:
            c = s.get("check"); bad += [f"{a['id']}: there is no check '{x}'" for x in ([c] if isinstance(c, str) else c or []) if x not in Q.CHECKS]
        if a.get("model") == "opus": bad.append(f"{a['id']}: only sonnet or haiku here")
    for r in d["resources"]:
        if r["type"] == "made" and r["id"] not in made: bad.append(f"nobody makes '{r['id']}'")
        if r["type"] == "variable" and r["id"] not in m.GIVE: bad.append(f"GIVE has nothing for '{r['id']}'")
    if bad: raise SystemExit("NOT READY: " + "; ".join(bad))
    json.dump({"name": m.NAME, **d}, open(os.path.join(ARM, "flow.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); return m
def call(path, body=None):
    k = json.load(open(note, encoding="utf-8")); q = urllib.request.Request(k["address"] + path, None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=60) as a: return json.loads(a.read() or b"null")
    except urllib.error.HTTPError as e: raise RuntimeError(f"{path}: {e.code} {e.read().decode('utf-8', 'replace')[:600]}")
run_of = lambda v: call("/flow/video?name=" + urllib.parse.quote(v))["run"]
def last(): return open(LAST, encoding="utf-8").read().strip()
def end(pid): subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
def start():
    out = open(os.path.join(T, "app out.txt"), "a", encoding="utf-8"); app = subprocess.Popen([sys.executable, os.path.join(HERE, "launch.py"), "--no-open", "--port", str(PORT)], env=os.environ, cwd=APP, stdout=out, stderr=subprocess.STDOUT, creationflags=0x08000000)
    for _ in range(720):
        time.sleep(0.25)
        if app.poll() is not None: break
        try: call("/videos"); return app
        except (OSError, ValueError, KeyError, RuntimeError): pass
    end(app.pid); raise SystemExit("the test copy did not start: see " + out.name)
def follow(v, minutes):
    was, heard, t0, still = "", set(), time.time(), 0
    while time.time() - t0 < minutes * 60:
        try: r = run_of(v)
        except (OSError, RuntimeError) as e: say("no answer:", e); time.sleep(5); still += 5; r = None
        if r:
            now = " | ".join(f"{k} {s['state']}{' (' + s['mode'] + ')' if s['mode'] else ''} {s['credits']}" + (f" ERROR {s['error']}" if s["error"] else "") for k, s in r["steps"].items() if s["state"] != "todo")
            if now != was: say(f"[{r['state']}, {r['credits']} credits]", now); was = now
            for x in r["says"]:
                if x["id"] not in heard: heard.add(x["id"]); say("  SAYS", x["who"] + ":", x["text"].replace("\n", " / ")[:1500])
            if r["state"] == "finished": return r
            still = 0 if any(s["state"] == "working" for s in r["steps"].values()) else still + 1
        if still > 15: say("nobody works any more"); return r
        time.sleep(1 if FREE else 2)
    say("the time is over"); return None
def newest(v, rid):
    F = os.path.join(T, "projects", v.split("/")[-1], "flow", rid); return json.load(open(os.path.join(F, max((x for x in os.listdir(F) if re.fullmatch(r"v\d+\.json", x)), key=lambda x: int(x[1:-5]))), encoding="utf-8"))
def leave(v, r):
    d = os.path.join(ARM, "result rehearsal" if FREE else "result"); shutil.rmtree(d, ignore_errors=True); os.makedirs(d); Q = json.load(open(os.path.join(ARM, "flow.json"), encoding="utf-8"))["resources"]
    for q in Q:
        try: c = newest(v, q["id"])
        except (OSError, ValueError): continue
        if c.get("text"): open(os.path.join(d, q["id"] + ".txt"), "w", encoding="utf-8").write(c["text"])
        for f in c.get("files") or []:
            if os.path.isfile(f) and q["type"] == "made": shutil.copyfile(f, os.path.join(d, ("video" if q["kind"] == "video" else q["id"] + " " + os.path.basename(f).rsplit(".", 1)[0]) + "." + f.rsplit(".", 1)[-1]))
    json.dump({"state": r["state"], "credits": r["credits"], "steps": {k: {x: s.get(x) for x in ("state", "credits", "seconds", "tries")} for k, s in r["steps"].items()}}, open(os.path.join(d, "run.json"), "w"), indent=1); say("left in", d)
if DO == "check": m = write(); print("the app takes this workflow:", m.NAME)
elif DO == "state": print(json.dumps(run_of(last()), ensure_ascii=False, indent=1)[:20000])
elif DO == "say": print(newest(last(), sys.argv[4])["text"])
elif DO == "stop": end(json.load(open(note, encoding="utf-8"))["pid"])
elif DO in ("real", "rehearse", "go_on"):
    json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8"))
    m = write(); app = start(); say("the copy works on port", PORT, "with STAND-INS" if FREE else "with real models")      # go_on: the changed workflow and tools are taken too
    try:
        if DO == "go_on":
            v = last(); r = run_of(v); F = [k.split(".")[0] for k, s in r["steps"].items() if s["state"] == "failed"]
            for a in F: call("/flow/video/go_on", {"video": v, "agent": a})
            if not F: call("/flow/video/run", {"video": v})
        else:
            call("/flow/skill", {"name": m.NAME, "ops": [{"op": "shape", "to": "upright"}, {"op": "numbers", "set": {"asks": 0}}]}); v = call("/flow/video/new", {"skill": m.NAME, "branch": "main", "title": m.TITLE})["video"]; open(LAST, "w", encoding="utf-8").write(v); say("the video", v)
            for rid, x in m.GIVE.items(): call("/flow/video/give", {"video": v, "resource": rid, "material": {"text": x}})
            call("/flow/video/run", {"video": v})
        r = follow(v, 200); say("the run ended as", r and r["state"], r and r["credits"], "credits"); r and leave(v, r)
    finally: end(app.pid); say("the copy is stopped")
else: print("check | rehearse | real | go_on | state | say <resource> | stop")
