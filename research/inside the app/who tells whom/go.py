# THE USER'S HANDS on the owner's own app for the night of 28 December 2026: it only clicks, by the app's own calls, as a page would.
#   go.py serve | one (makes the project of step 1) | new "<project>" "<title>" | run | stop | state | follow [min] | note <on> "<words>" | again <agent> | yes <resource> | sum [video]          U_VIDEO names another video than the last
import collections, json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8"); HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); os.chdir(APP); sys.path.insert(0, os.path.join(APP, "engine")); LAST = os.path.join("cache", "night28", "video.txt")
def call(path, body=None, wait=900):
    k = json.load(open(os.path.join("cache", "app.json"), encoding="utf-8")); q = urllib.request.Request(k["address"] + "/" + path, None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=wait) as a: return json.loads(a.read() or b"null")
    except urllib.error.HTTPError as e: raise SystemExit(f"{path}: {e.code} {e.read().decode('utf-8', 'replace')[:900]}")
last = lambda: os.environ.get("U_VIDEO") or open(LAST, encoding="utf-8").read().strip()
run_of = lambda v: call("flow/video?name=" + urllib.parse.quote(v))["run"]
kind = lambda n: open(os.path.join("engine", "kinds", "piece", n), encoding="utf-8").read()
res = lambda i, n, k, t, about, x, y, **m: {"op": "resource.add", "resource": {"id": i, "name": n, "kind": k, "type": t, "about": about, "x": x, "y": y, **m}}
ONE = "Intro Piece 1 (Opus alone)"
def one():
    call("flow/skill/new", {"name": ONE}); print(call("flow/skill", {"name": ONE, "ops": [{"op": "shape", "to": "wide"}, {"op": "numbers", "set": {"warn": 1000, "stop": 1000}},
        res("reference", "Reference piece", "text", "variable", "the film whose level is wanted", 0, 60), res("material", "Free footage", "text", "variable", "clips, figures and letters from free sources", 0, 300),
        res("page", "The picture", "text", "made", "the page that draws every picture", 1040, 60), res("work_log", "Decision log", "text", "made", "what was chosen, instead of what, why, what was assumed", 1040, 230), res("handed_down", "Handed down", "text", "made", "skills, kit and style for the agents of the next form", 1040, 400),
        res("video", "The film", "video", "made", "with the reference's own sound", 2080, 60), res("sheet", "Side by side", "list", "made", "one pair for every second", 2080, 230), res("seen", "Seen by code", "text", "made", "standstills, wrong pictures", 2080, 400),
        {"op": "agent.add", "agent": {"id": "maker", "name": "Maker of the piece", "kind": "one", "model": "opus", "effort": "high", "reads": ["reference", "material"], "steps": [{"works": ["make the whole piece, then hand down what was learnt"], "gives": ["page", "work_log", "handed_down"], "tool": "piece_alone"}], "instructions": kind("maker.md"), "x": 520, "y": 230}},
        {"op": "agent.add", "agent": {"id": "film", "name": "Film and sound", "kind": "tool", "model": None, "tool": "piece_film", "reads": ["page"], "steps": [{"works": ["film every picture, lay the reference's own sound under it"], "gives": ["video", "sheet", "seen"]}], "x": 1560, "y": 230}}]})["ok"])
DOWN = os.environ.get("U_DOWN") or os.path.join(APP, "cache", "level test", "phone_step_1", "handed down")
def two(name, way, *more):
    """a project of step 2 or 3: Opus on top, one box for every work in works.json; what stands in the boxes is read from the handed down folder"""
    W = json.load(open(os.path.join(DOWN, "works.json"), encoding="utf-8")); ids = [w["id"] for w in W]; ask = way.endswith("ask"); y = lambda k: 60 + 170 * k; read = lambda n: open(os.path.join(DOWN, n), encoding="utf-8").read(); team = way.startswith("team")
    ops = [{"op": "shape", "to": "wide"}, {"op": "numbers", "set": {"warn": 1000, "stop": 1000}}, res("reference", "Reference piece", "text", "variable", "the film whose level is wanted", 0, 60), res("material", "Free footage", "text", "variable", "clips, figures and letters from free sources", 0, 230), res("handed_down", "Handed down", "text", "variable", "skills, kit and style by the Opus of step 1", 0, 400), res("way", "Way of ordering", "text", "variable", "how the orchestrator writes its orders", 0, 570),
        res("plan", "Plan and orders", "text", "made", "what every moment shows and who makes which part", 1040, 60), *([res("answers", "Answers before the work", "text", "made", "what the agents asked and the orchestrator answered", 2080, 60)] if ask else []), *[res("log_" + w["id"], w["name"][:40] + ": where it stands", "text", "made", "the layer and its change log, measured by code", 3120, y(k)) for k, w in enumerate(W)],
        res("stills", "Stills beside the reference", "list", "made", "three of every moment", 4160, 60), res("review", "What was sent back", "text", "made", "faults named by the reviewer, mended by the agents", 5200, 60), res("video", "The film", "video", "made", "with the reference's own sound", 6240, 60), res("sheet", "Side by side", "list", "made", "one pair for every second", 6240, 230), res("seen", "Seen by code", "text", "made", "standstills, wrong pictures", 6240, 400),
        {"op": "agent.add", "agent": {"id": "lead", "name": "Orchestrator", "kind": "one", "model": "opus", "effort": "high", "reads": ["reference", "material", "handed_down", "way"], "steps": [{"works": ["plan the film", "write an order for every agent it needs"], "gives": ["plan"], "tool": "piece_lead"}], "instructions": kind("lead.md"), "x": 520, "y": 60}}]
    if ask: ops.append({"op": "agent.add", "agent": {"id": "asking", "name": "Questions before the work", "kind": "one", "model": "opus", "effort": "medium", "reads": ["plan"], "steps": [{"works": ["every agent says what it understood, assumes and asks", "the orchestrator answers all at once"], "gives": ["answers"], "tool": "piece_askback"}], "instructions": kind("ask.md"), "x": 1560, "y": 60}})
    for k, w in enumerate(W): ops.append({"op": "agent.add", "agent": {"id": w["id"], "name": w["name"][:60], "kind": "one", "model": "sonnet", "effort": "medium", "reads": ["plan", *(["answers"] if ask else []), *["log_" + a for a in w.get("after") or [] if a in ids]], "steps": [{"works": [w["work"][:200]], "gives": ["log_" + w["id"]], "tool": "piece_crew" if team else "piece_agent"}], "instructions": read(w["id"] + ".md"), "x": 2600, "y": y(k)}})
    ops += [{"op": "agent.add", "agent": {"id": "join", "name": "All layers together", "kind": "tool", "model": None, "tool": "piece_join", "reads": ["log_" + i for i in ids], "steps": [{"works": ["put all layers on one stage, measure them, take stills"], "gives": ["stills"]}], "x": 3640, "y": 60}},
        {"op": "agent.add", "agent": {"id": "eye", "name": "Reviewer", "kind": "one", "model": "sonnet", "effort": "medium", "reads": ["stills"], "steps": [{"works": ["look at the stills, name the faults and whose they are, have them mended"], "gives": ["review"], "tool": "piece_eye"}], "instructions": kind("eye.md"), "x": 4680, "y": 60}},
        {"op": "agent.add", "agent": {"id": "film", "name": "Film and sound", "kind": "tool", "model": None, "tool": "piece_film", "reads": ["review"], "steps": [{"works": ["film every picture, lay the reference's own sound under it"], "gives": ["video", "sheet", "seen"]}], "x": 5720, "y": 60}}]
    call("flow/skill/new", {"name": name}); print(call("flow/skill", {"name": name, "ops": ops})["ok"]); v = new(name, name); call("flow/video/give", {"video": v, "resource": "handed_down", "material": {"text": "down: " + DOWN.replace("\\", "/")}}); call("flow/video/give", {"video": v, "resource": "way", "material": {"text": "\n".join(["way: " + way, *more])}}); call("flow/video/run", {"video": v})
def load(name, of):
    """how much one Haiku can carry: one box that gives the jobs of the finished video <of> again"""
    ops = [{"op": "shape", "to": "wide"}, {"op": "numbers", "set": {"warn": 1000, "stop": 1000}}, res("reference", "Reference piece", "text", "variable", "", 0, 60), res("material", "Free footage", "text", "variable", "", 0, 230), res("handed_down", "Handed down", "text", "variable", "", 0, 400), res("way", "Whose jobs", "text", "variable", "", 0, 570), res("found", "What one worker carried", "text", "made", "counted by code", 1040, 60),
        {"op": "agent.add", "agent": {"id": "load", "name": "Load test", "kind": "one", "model": "haiku", "effort": "low", "reads": ["handed_down", "way"], "steps": [{"works": ["the same orders: one job, an agent's jobs, the whole film"], "gives": ["found"], "tool": "piece_load"}], "instructions": "Code gives the orders.", "x": 520, "y": 60}}]
    call("flow/skill/new", {"name": name}); print(call("flow/skill", {"name": name, "ops": ops})["ok"]); v = new(name, name); call("flow/video/give", {"video": v, "resource": "handed_down", "material": {"text": "down: " + DOWN.replace("\\", "/")}}); call("flow/video/give", {"video": v, "resource": "way", "material": {"text": "way: team\nup: yes\nsame plan as: " + of}}); call("flow/video/run", {"video": v})
def new(project, title):
    v = call("flow/video/new", {"skill": project, "branch": "main", "title": title, "open": False})["video"]; open(LAST, "w", encoding="utf-8").write(v)
    for k, t in (("reference", "The first 24.9 seconds of the reference (your tool reference shows it, your tool words tells what is said)."), ("material", "14 clips (Mixkit, Stock Video Free License), 6 outline figures (Wikimedia Commons, CC0), 5 typefaces (SIL Open Font License).")): call("flow/video/give", {"video": v, "resource": k, "material": {"text": t}})
    print(v); return v
def state():
    r = run_of(last()); print(r["state"], r["credits"], "credits", r["hold"], r.get("wrong", ""))
    for k, s in r["steps"].items(): print(f"  {k:12} {s['state']:8} {s['mode']:7} {s['credits']:7} cr {s['seconds']:6} s  {s['now']} {s['error'][:600]}")
    for x in r["says"][-4:]: print("  ", x["who"] + ":", x["text"][:900].replace("\n", " / "))
def follow(minutes=9.0):
    t0, was = time.time(), None
    while time.time() - t0 < minutes * 60:
        r = run_of(last()); now = ", ".join(k for k, s in r["steps"].items() if s["state"] == "working")
        if now != was: print(time.strftime("%H:%M:%S"), r["credits"], "credits |", now, flush=True); was = now
        bad = [f"{k}: {s['error'][:400]}" for k, s in r["steps"].items() if s["state"] == "failed"]
        if r["state"] in ("stopped", "finished") or not now and (bad or r["hold"] or r.get("wrong") or any(q["state"] in ("approval", "give") for q in r["resources"].values())): print(r["state"], r["credits"], bad, r["hold"], r.get("wrong", ""), [i for i, q in r["resources"].items() if q["state"] in ("approval", "give")]); return
        time.sleep(3)
    print("still at work:", was, run_of(last())["credits"])
def total(v=None):
    import record
    R = [x for x in record.read(v or last()) if x["what"] == "call"]; M, A = collections.defaultdict(lambda: [0, 0, 0, 0, 0]), collections.defaultdict(lambda: [0, 0, 0, 0, 0])
    for x in R:
        for D, k in ((M, x["model"]), (A, (x["agent"] + ("/" + x["worker"].split("/")[0] if x["worker"] else ""), x["model"], x["why"]))): D[k][0] += 1; D[k][1] += x["credits"]; D[k][2] += x["seconds"]; D[k][3] += x["tokens"]["new"] + x["tokens"]["read"]; D[k][4] += x["tokens"]["out"]
    for D in (M, A): [print(f"  {str(k):60} calls {n:3}  credits {c:8.1f}  model seconds {s:7.0f}  in {i:9,}  out {o:8,}") for k, (n, c, s, i, o) in sorted(D.items(), key=lambda x: -x[1][1])]; print()
if __name__ == "__main__":
    do, *a = sys.argv[1:]
    if do == "serve": sys.exit(subprocess.call([sys.executable, os.path.join(APP, "engine", "app.py"), "--no-open"], cwd=APP, env={**{k: v for k, v in os.environ.items() if k not in ("APP_NOTE", "FLOW_STAND_IN") and not k.startswith("CLAUDE")}, "PYTHONIOENCODING": "utf-8"}))
    elif do == "one": one()
    elif do == "two": two(*a)
    elif do == "load": load(*a)
    elif do == "new": new(*a)
    elif do in ("run", "stop"): print(call("flow/video/" + do, {"video": last()}))
    elif do == "again": print(call("flow/video/again", {"video": last(), "agent": a[0]}))
    elif do == "yes": print(call("flow/video/approve", {"video": last(), "resource": a[0]}))
    elif do == "note": print(call("flow/video/note", {"video": last(), "on": a[0], "text": a[1]}))
    elif do == "state": state()
    elif do == "follow": follow(float(a[0]) if a else 9)
    elif do == "sum": total(a[0] if a else None)
    elif do == "fresh": print(call("flow/tools/fresh", {}))
