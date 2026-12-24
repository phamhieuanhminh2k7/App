"""RUNS A BUILT WORKFLOW once in a TEST COPY of the app (own skills, projects, logs, port; nothing of the owner's is touched). "real" COSTS CREDITS.
  python slow.py --free run_built.py real|rehearse|go_on|state|stop <built.json> <given.json>
given.json: {"title": "...", "port": 8861, "files": {"raw": ["film.mp4"], "clips": [...]}, "texts": {"about": "..."}, "seen": {"raw": ["seen", "folder that an earlier look left"]}}. What the builder gave in advance is given by itself."""
import json, os, re, shutil, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, *[".."] * 4)); DO, BUILT, GIVEN = (sys.argv + ["", ""])[1:4]; X = json.load(open(BUILT, encoding="utf-8")); G = json.load(open(GIVEN, encoding="utf-8")); FREE = DO == "rehearse"; N = X["name"]; PORT = G["port"] + (1 if FREE else 0)
T = f"C:/Users/Quan/raw-work/from a reference/app/{'rehearsal ' if FREE else ''}{N}"; note = T + "/state/app.json"; LOG = T + "/run log.txt"; LAST = T + "/video.txt"; os.makedirs(T + "/state", exist_ok=True); os.makedirs(T + "/work", exist_ok=True)
for k in ("FLOW_STAND_IN", "NK_PLAIN"): os.environ.pop(k, None)
os.environ.update(SKILLS_HOME=T + "/skills", PROJECTS_HOME=T + "/projects", LOGS_HOME=T + "/logs", APP_NOTE=note, PHONE_BIND="127.0.0.1", LEARN_WAIT="999999", VOICE_STANDIN="limit", NK_TOOLS=os.path.join(HERE, "ref_tools.py"), PYTHONIOENCODING="utf-8", CLAUDE_CODE_DISABLE_AUTO_MEMORY="1", PYTHONPATH=HERE)
if FREE: os.environ["FLOW_STAND_IN"] = T + "/answers.json"; json.dump(json.load(open(G["answers"], encoding="utf-8")), open(T + "/answers.json", "w", encoding="utf-8"))
sys.path[:0] = [os.path.join(APP, "engine"), HERE]; sys.stdout.reconfigure(encoding="utf-8")
def say(*a):
    t = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a); print(t, flush=True); open(LOG, "a", encoding="utf-8").write(t + "\n")
def call(path, body=None):
    k = json.load(open(note, encoding="utf-8")); q = urllib.request.Request(k["address"] + path, None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=60) as a: return json.loads(a.read() or b"null")
    except urllib.error.HTTPError as e: raise RuntimeError(f"{path}: {e.code} {e.read().decode('utf-8', 'replace')[:600]}")
run_of = lambda v: call("/flow/video?name=" + urllib.parse.quote(v))["run"]
def end(pid): subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
def start():
    out = open(T + "/app out.txt", "a", encoding="utf-8"); app = subprocess.Popen([sys.executable, os.path.join(HERE, "launch.py"), "--no-open", "--port", str(PORT)], env=os.environ, cwd=APP, stdout=out, stderr=subprocess.STDOUT, creationflags=0x08000000)
    for _ in range(720):
        time.sleep(.25)
        if app.poll() is not None: break
        try: call("/videos"); return app
        except (OSError, ValueError, KeyError, RuntimeError): pass
    end(app.pid); raise SystemExit("the test copy did not start: see app out.txt")
def follow(v, minutes=400):
    was, heard, t0, still = "", set(), time.time(), 0
    while time.time() - t0 < minutes * 60:
        try: r = run_of(v)
        except (OSError, RuntimeError) as e: say("no answer:", e); time.sleep(5); continue
        now = " | ".join(f"{k} {s['state']}{' (' + s['mode'] + ')' if s['mode'] else ''} {s['credits']}" + (f" ERROR {s['error']}" if s["error"] else "") for k, s in r["steps"].items() if s["state"] != "todo")
        if now != was: say(f"[{r['state']}, {r['credits']} credits]", now); was = now
        for x in r["says"]:
            if x["id"] not in heard: heard.add(x["id"]); say("  SAYS", x["who"] + ":", x["text"].replace("\n", " / ")[:1500])
        if r["state"] == "finished": return r
        still = 0 if any(s["state"] == "working" for s in r["steps"].values()) else still + 1
        if still > 15: say("nobody works any more"); return r
        time.sleep(1 if FREE else 3)
def newest(v, rid): F = f"{T}/projects/{v.split('/')[-1]}/flow/{rid}"; return json.load(open(f"{F}/" + max((x for x in os.listdir(F) if re.fullmatch(r"v\d+\.json", x)), key=lambda x: int(x[1:-5])), encoding="utf-8"))
def leave(v, r):
    d = T + "/result"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for q in X["flow"]["resources"]:
        try: c = newest(v, q["id"])
        except (OSError, ValueError): continue
        if c.get("text"): open(f"{d}/{q['id']}.txt", "w", encoding="utf-8").write(c["text"])
        for f in c.get("files") or []:
            if q["type"] == "made" and os.path.isfile(f): shutil.copyfile(f, f"{d}/" + ("video" if q["kind"] == "video" else q["id"] + " " + os.path.basename(f).rsplit(".", 1)[0]) + "." + f.rsplit(".", 1)[-1])
    json.dump({"state": r["state"], "credits": r["credits"], "steps": {k: {x: s.get(x) for x in ("state", "credits", "seconds", "tries")} for k, s in r["steps"].items()}}, open(d + "/run.json", "w"), indent=1); say("left in", d)
if DO == "state": print(json.dumps(run_of(open(LAST).read().strip()), ensure_ascii=False, indent=1)[:9000])
elif DO == "stop": end(json.load(open(note))["pid"])
else:
    import build, launch; launch.load(); import flow_skill as FS
    json.dump({"work": T + "/work"}, open(note, "w")); f = FS.path(N); assert os.path.abspath(f).replace("\\", "/").startswith(T)
    if DO != "go_on" or "again" in sys.argv:
        if os.path.isfile(f): os.remove(f)
        FS.new(N, build.clean(X["flow"]))
    app = start(); say("the copy works on port", PORT, "with STAND-INS" if FREE else "with real models")
    try:
        if DO == "go_on":
            v = open(LAST).read().strip(); r = run_of(v); F = [k.split(".")[0] for k, s in r["steps"].items() if s["state"] == "failed"]; [call("/flow/video/go_on", {"video": v, "agent": a}) for a in F] or call("/flow/video/run", {"video": v})
        else:
            call("/flow/skill", {"name": N, "ops": [{"op": "shape", "to": "upright"}, {"op": "numbers", "set": {"asks": 0}}]}); v = call("/flow/video/new", {"skill": N, "branch": "main", "title": G["title"]})["video"]; open(LAST, "w").write(v); P = f"{T}/projects/{v.split('/')[-1]}"
            for rid, L in G["files"].items():
                C = []
                for x in L: c = f"{T}/work/{os.path.basename(x)}"; os.path.isfile(c) or shutil.copy2(x, c); C.append(c)
                M = {m["name"]: m["id"] for m in call("/flow/video/add", {"video": v, "paths": C})["materials"]["variable"]}; call("/flow/video/give", {"video": v, "resource": rid, "material": [M[os.path.basename(c)] for c in C]})
            for rid, t in {**X["given"], **G.get("texts", {})}.items(): call("/flow/video/give", {"video": v, "resource": rid, "material": {"text": t}})
            from flow_tools_raw import key_of
            for rid, (name, src) in G.get("seen", {}).items():                 # this very film was looked at before: hours of the PC are not spent twice
                F = newest(v, rid)["files"]; to = f"{P}/flow/raw/{name} " + (key_of(*[(x, os.path.getsize(x)) for x in F]) if name == "seen" else key_of(F[0], os.path.getsize(F[0]))); shutil.copytree(src, to, ignore=shutil.ignore_patterns("said*", "close*", "*.answer.txt")); name == "seen" and open(to + "/clips.txt", "w").close(); say("seen before:", src)
            call("/flow/video/run", {"video": v})
        r = follow(v); say("the run ended as", r and r["state"], r and r["credits"], "credits"); r and leave(v, r)
    finally: end(app.pid); say("the copy is stopped")
