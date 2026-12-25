# Runs ways of talking (engine/block_design.py) INSIDE a test copy of the app: one skill for each way (one agent that holds the block), n videos of it, each with its own ledger and talk.
#   python "research/inside the app/talking/run.py" <copy name> <port> <job> <n> <way> [<way> ...] [--safe] [--side 3]      job: shots | subtitles; --safe: with the ladder up to the strong model
#   ... note <copy> <port> <job> "<words>" <video> [...]      the same note to finished videos (on the agent's work; in the copy that made them: a skill runs only where it was signed)
#   ... film <copy> <port> <video folder> [...]               a skill of its own that films stills of finished shots (tool mc_draft; the game MC_GAME has to run)
import os, re, sys, json, time, subprocess, urllib.request, urllib.parse, urllib.error, threading, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); GIVEN = os.path.join(HERE, os.environ.get("GIVEN") or "given"); sys.stdout.reconfigure(encoding="utf-8")
def setup(copy, port):
    global T, PORT, note, LOG
    T, PORT = os.path.join(APP, "cache", "talking", copy), int(port); note = os.path.join(T, "state", "app.json"); LOG = os.path.join(T, "run log.txt"); os.makedirs(os.path.dirname(note), exist_ok=True); os.environ.pop("FLOW_STAND_IN", None)
    os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), APP_NOTE=note, PROJECTS_HOME=os.path.join(APP, "cache", "talking", "videos"), LEARN_WAIT="999999", MC_GAME=os.environ.get("MC_GAME") or "mod3"); os.makedirs(os.environ["PROJECTS_HOME"], exist_ok=True); sys.path[:0] = [os.path.join(APP, "engine")]
    if not os.path.isfile(note): json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8"))
    os.makedirs(os.path.join(T, "work"), exist_ok=True)
def say(*a):
    t = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a); print(t, flush=True); open(LOG, "a", encoding="utf-8").write(t + "\n")
def call(path, body=None):
    for n in range(20):                                                        # the note is written anew now and then
        try: k = json.load(open(note, encoding="utf-8")); k["address"]; break
        except (ValueError, KeyError, OSError): time.sleep(.2)
    q = urllib.request.Request(k["address"] + path, None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=90) as a: return json.loads(a.read() or b"null")
    except urllib.error.HTTPError as e: raise RuntimeError(f"{path}: {e.code} {e.read().decode('utf-8', 'replace')[:600]}")
def run_of(v): return call("/flow/video?name=" + urllib.parse.quote(v))["run"]
FILMER = "import sys, os, runpy; e = os.path.join(os.getcwd(), 'engine'); sys.path[:0] = [e]; import flow_tools, flow_tools_mc as M; M.RAW += ' ' + M.GAME; M.slot_of = lambda job: 0; sys.argv = [os.path.join(e, 'app.py'), *sys.argv[1:]]; runpy.run_path(sys.argv[0], run_name='__main__')"      # two games side by side: each its own folder of raw pictures
def start(film=False):
    app = subprocess.Popen([sys.executable, *(["-c", FILMER] if film else [os.path.join(APP, "engine", "app.py")]), "--no-open", "--port", str(PORT)], env={**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PYTHONIOENCODING": "utf-8"}, cwd=APP, stdout=open(os.path.join(T, "app out.txt"), "a", encoding="utf-8"), stderr=subprocess.STDOUT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    for _ in range(240):
        time.sleep(0.25)
        try: call("/videos"); return app
        except (OSError, ValueError, KeyError, RuntimeError): pass
    app.kill(); raise SystemExit("the test copy did not start")
def follow(v, minutes=60, until=("finished",)):
    t0, still = time.time(), 0
    while time.time() - t0 < minutes * 60:
        try: r = run_of(v)
        except (OSError, RuntimeError) as e: still += 1; time.sleep(3); continue
        if r["state"] in until or any(x.get("state") == "approval" for x in r["resources"].values()) if isinstance(r.get("resources"), dict) else r["state"] in until: return r
        still = 0 if any(s["state"] == "working" for s in r["steps"].values()) else still + 1
        if still > 10: return r
        time.sleep(3)
RES = lambda id, name, kind="text", type="made", about="": {"id": id, "name": name, "type": type, "kind": kind, "gate": False, "about": about, "x": 0, "y": 0}
ABOUT = {"plan": "the sizes, the places and the shots", "places": "the code that built the places, and what stands where in them", "seconds": "word@picture", "words": "number:word@picture", "change_log": "what is where on the picture"}
def skill_of(job, w, safe, log):
    import flow_skill as FS, block_design as D, block_jobs as J
    j = J.JOBS[job]; b = D.way(w, j, safe=safe, log=log); n = f"{job} {w}" + (f" {TAG}" if TAG else "") + (" safe" if safe else "")
    d = {"resources": [RES(x, x.capitalize().replace("_", " "), type="variable", about=ABOUT.get(x, "")) for x in j["resources"]] + [RES(g, g.capitalize().replace("_", " ")) for g in j["gives"]],
         "agents": [{"id": "worker", "name": {"subtitles": "Subtitles"}.get(job, "Animator"), "kind": "one", "model": "sonnet", "reads": j["resources"], "steps": [{"works": ["make it"], "gives": list(j["gives"]), "block": b, **({"check": "ms_anim"} if job == "minecraft shots" else {})}], "instructions": "", "x": 0, "y": 0, "breaks": "stop", **({"fixed": [{"name": "The numbers of this kind", "text": '{"sub_fixed": 76, "sub_y": 76}'}]} if job == "minecraft shots" else {})}]}
    for f in [FS.path(n)]: os.path.isfile(f) and os.remove(f)                  # only in the test copy's own folder
    FS.new(n, d)
    if os.environ.get("SHELF") and job == "minecraft shots":                   # what earlier videos built (a copy of a project's shelf)
        import shot_shelf; shutil.copyfile(os.environ["SHELF"], shot_shelf.file(n.replace("_", " ")))
    return n, j
def one(job, w, k, name, j, start_at=0):
    v = call("/flow/video/new", {"skill": name, "branch": "main", "title": f"{name} {k}"})["video"]
    for r in j["resources"]: call("/flow/video/give", {"video": v, "resource": r, "material": {"text": open(os.path.join(GIVEN, r + ".md"), encoding="utf-8").read()}})
    call("/flow/video/run", {"video": v}); t0 = time.time(); r = follow(v); err = "; ".join(s["error"] for s in r["steps"].values() if s.get("error")) if r else "no answer"; say(v, r and r["state"], r and r["credits"], "credits", round(time.time() - t0), "s", err[:300]); return v
def film(vs):
    """the places once, then six stills of every shot of each video, by the app's own film tools"""
    import flow_skill as FS
    code = lambda id, name, tool, reads, gives: {"id": id, "name": name, "kind": "tool", "tool": tool, "model": None, "reads": reads, "steps": [{"works": [name], "gives": gives, "after": None}], "x": 0, "y": 0, "breaks": "stop", **({"fixed": [{"name": "The numbers of this kind", "text": '{"sub_fixed": 76}'}]} if os.environ.get("GIVEN") else {})}; given = lambda r: open(os.path.join(GIVEN, r + ".md"), encoding="utf-8").read(); V = os.environ["PROJECTS_HOME"]
    var = [RES(x, x.capitalize(), type="variable") for x in ("plan", "seconds", "places")]
    for n, d in (("Places", {"resources": [*var, RES("place_pics", "Pictures of the places", "list")], "agents": [code("build", "Builds the places", "mc_places", ["plan", "places"], ["place_pics"])]}), ("Stills", {"resources": [*var, RES("shots", "Shots", type="variable"), RES("stills", "Stills", "list")], "agents": [code("draft", "Films the stills", "mc_draft", ["plan", "seconds", "shots"], ["stills"])]})):
        if os.path.isfile(FS.path(n)): os.remove(FS.path(n))
        FS.new(n, d)
    only = [int(x) for x in os.environ.get("ONLY", "11,14").split(",")] if os.environ.get("ONLY") != "all" else ["all"]; cut = lambda p: p if os.environ.get("ONLY") == "all" else re.split(r"(?=^## Shot )", p, flags=re.M)[0] + "".join(x for x in re.split(r"(?=^## Shot )", p, flags=re.M)[1:] if int(re.match(r"## Shot (\d+)", x)[1]) in only)      # few shots: the game is the narrow place
    app = start(True)
    def go(skill, title, more):
        v = call("/flow/video/new", {"skill": skill, "branch": "main", "title": title})["video"]; [call("/flow/video/give", {"video": v, "resource": r, "material": {"text": x}}) for r, x in more.items()]; call("/flow/video/run", {"video": v}); t0 = time.time(); r = follow(v); say("FILM", title, r["state"], round(time.time() - t0), "s", "; ".join(s["error"] for s in r["steps"].values() if s.get("error"))[:300]); return v
    base = {r: given(r) for r in ("plan", "seconds", "places")}; done = os.path.join(T, "places built.txt")
    try:
        if not os.path.isfile(done): go("Places", "places", base); open(done, "w").write("yes")
        for v in vs:
            import shot_shelf, glob; k = (json.load(open(os.path.join(V, v, "flow.json"), encoding="utf-8")) if os.path.isfile(os.path.join(V, v, "flow.json")) else {}).get("skill") or ""; k = k.replace("_", " "); sh = glob.glob(os.path.join(glob.escape(os.path.join(APP, "cache", "talking")), "*", "skills", glob.escape(re.sub(r"[^\w ]", "", k)) + " shelf.json"))
            if sh: shutil.copyfile(max(sh, key=os.path.getmtime), shot_shelf.file("Stills"))      # the built things this film uses
            import glob; pick = min if not os.environ.get("NEWEST") else max; f = pick(glob.glob(os.path.join(glob.escape(os.path.join(V, v, "flow", "shots")), "v*.json")), key=lambda f: int(re.findall(r"\d+", f)[-1])); go("Stills", f"film {'-'.join(map(str, only))} " + v.replace("shots_", "").replace("minecraft_", "v3 "), {**base, "plan": cut(base["plan"]), "shots": json.load(open(f, encoding="utf-8"))["text"]})
    finally: app.terminate(); say("the copy is stopped")
def many(jobs, side):
    room = threading.Semaphore(side); TH = []
    def go(f):
        with room:
            try: f()
            except Exception as e: say("BROKE", repr(e)[:400])
    TH = [threading.Thread(target=go, args=(f,)) for f in jobs]; [(t.start(), time.sleep(.3)) for t in TH]; [t.join() for t in TH]
if __name__ == "__main__":
    A = sys.argv[1:]; TAG = (A.pop(A.index("--tag") + 1), A.remove("--tag"))[0] if "--tag" in A else ""; opt = lambda n, d: (int(A.pop(A.index(n) + 1)), A.remove(n))[0] if n in A else d; side = opt("--side", 3); safe = "--safe" in A; log = "--log" in A; A = [a for a in A if a not in ("--safe", "--log")]; do = A.pop(0) if A[0] in ("note", "film", "go_on") else "run"; setup(A[0], A[1])
    if do == "run":
        job, n, W = A[2], int(A[3]), A[4:]; names = {w: skill_of(job, w, safe, log) for w in W}; app = start()
        try: many([lambda w=w, k=k: one(job, w, k, *names[w]) for k in range(1, n + 1) for w in W], side)
        finally: app.terminate(); say("the copy is stopped")
    elif do == "film": film(A[2:])
    elif do == "go_on":                                                        # after a break: what is paid is kept
        app = start()
        def on_(v): call("/flow/video/go_on", {"video": v, "agent": "worker"}); r = follow(v); say(v, r["state"], r["credits"], "credits", "; ".join(s["error"] for s in r["steps"].values() if s.get("error"))[:300])
        try: many([lambda v=v: on_(v) for v in A[2:]], side)
        finally: app.terminate(); say("the copy is stopped")
    elif do == "note":
        job, words, V = A[2], A[3], A[4:]; app = start()
        def noted(v):
            on = "shots" if job == "shots" else "subtitles"; b = run_of(v)["credits"]; t0 = time.time(); call("/flow/video/note", {"video": v, "on": on, "text": words}); time.sleep(1.5); r = follow(v); say("NOTE", v, r["state"], round(r["credits"] - b, 2), "credits", round(time.time() - t0), "s", [x["text"] for x in r["says"]][-1:])
            for g in [k for k, x in r["resources"].items() if x.get("state") == "approval"]: call("/flow/video/approve", {"video": v, "resource": g})
        try: many([lambda v=v: noted(v) for v in V], side)
        finally: app.terminate(); say("the copy is stopped")
