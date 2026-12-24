# The words-on-screen workflow as a REAL PROJECT of the app, in a TEST COPY (its own skills, videos, logs, settings, port), with one orchestrator per variant.
# From the app's folder:  python "research/night of roles/in the app/run_in_app.py" rehearse | real a b c ... | sheet | skill a | state a | call <path> ['json']
#   a Opus + the orchestrator skill   b Opus + a short order, no skill   c Sonnet + the skill   d Sonnet + the skill + the sheet Opus wrote from run a
#   e Sonnet plans all, Opus only checks and rewrites single moments     f Opus takes the moments it chooses, Sonnet plans the rest
# No voice is made: yesterday's take and word seconds are given to the video as files.
import os, sys, json, time, shutil, subprocess, urllib.request, urllib.parse, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); os.chdir(APP)
DO = sys.argv[1] if len(sys.argv) > 1 else ""; ARGS = sys.argv[2:]; FREE = DO == "rehearse"
sys.path[:0] = [os.path.join(APP, "engine")]; sys.stdout.reconfigure(encoding="utf-8")
T = os.path.join(APP, "cache", "words night", "rehearsal" if FREE else "app"); PORT = 8798 if FREE else 8797; note = os.path.join(T, "state", "app.json"); LOG = os.path.join(T, "run log.txt")
os.makedirs(os.path.dirname(note), exist_ok=True); os.environ.pop("FLOW_STAND_IN", None)
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), APP_NOTE=note, LEARN_WAIT="999999")
for k in ("SKILLS_HOME", "PROJECTS_HOME", "LOGS_HOME"): os.makedirs(os.environ[k], exist_ok=True)
Y = os.path.join(APP, "research", "kinds by skill", "words on screen", "app run"); TIMES = os.path.join(Y, "times 0e5f61a3.json"); WAV = os.path.join(Y, "voice 0e5f61a3.wav")
SHEET = os.path.join(HERE, "sheet of words on screen.md"); RUNS = os.path.join(HERE, "runs")
read = lambda *p: open(os.path.join(*p), encoding="utf-8").read()
WHO = {"a": ("opus", "Opus with the skill"), "b": ("opus", "Opus, short order, no skill"), "c": ("sonnet", "Sonnet with the skill"), "d": ("sonnet", "Sonnet, skill and sheet"),
       "e": ("sonnet", "Sonnet plans, Opus checks"), "f": ("opus", "Opus first, by the abilities sheet"), "g": ("sonnet", "Router with the sheet"), "g2": ("sonnet", "Router, own judgement"),
       "h": ("sonnet", "Sonnet passes up, with sheet"), "h2": ("sonnet", "Sonnet passes up, own judgement")}
ABILITIES = os.path.join(HERE, "abilities.md")

def layers():
    import flow_tools_night
    return flow_tools_night.layers()
FORM = """THE JOB FOR THIS KIND: a "words on screen" short. Upright, one narrator; the narrator's words ARE the picture, with small drawings that act them. It is planned ONCE: small cheap workers carry out the lines, and code works out every size, place and second.
The script is given already cut into numbered units (the voice pauses after each). Join units in order into phrases (screens); every unit exactly once.
ANSWER with only this JSON:
{"hero":"word","phrases":[{"units":[1],"call":{"reader":["..."],"picture":["..."]},"handover":{"ground":"same","move":"calm"}}]}
"call" names agents of the catalogue only (reader, layout, colour, motion, shapes, picture); each value is a list of one or two short lines for that agent. A "picture" line names one drawing of the catalogue by its name."""
def orchestrator_text(v):
    skill = read(APP, ".claude", "skills", "orchestrator", "SKILL.md"); skill = skill[skill.index("# The orchestrator"):]
    if v == "b": return "Plan the video from the numbered units and the catalogue.\n\n" + FORM
    if v == "d": return skill + "\n\n" + FORM + "\n\nYou plan by the SHEET OF THE KIND among your own resources: it was written once by the head director for this kind. Follow it."
    return skill + "\n\n" + FORM
VERIFY = """A cheaper planner has planned a "words on screen" short from the same catalogue. You are the second step: you CHECK its plan and change only what is really worse than what you would have done: the idea of a moment (does the drawing SHOW what the words say?), the word that carries it, a moment that should get nothing or lacks something, the handover, the rhythm, a rule of yours that is broken. Write as little as possible: a moment you keep is not mentioned.
ANSWER with only this JSON:
{"changes":{"3":{"picture":["new line"]},"7":{"motion":[]}},"join":[]}
Under a moment's number: only the agents whose lines you rewrite (an empty list takes that agent out). "join": numbers of moments that become one with the next."""
ANSWER_FORM = """ANSWER with only this JSON: {"fixed":[{"units":[3],"agent":"reader","lines":["..."]}]}
"agent" is one of the catalogue; "lines" are what that agent must do on those units, one or two checkable lines, as short as possible (an empty list: that agent is not called there). Nothing else."""
OPUS_FIRST = """You will NOT plan this video. A cheaper planner (Sonnet) plans it after you. Your sheet of abilities (among your own resources) says, measured, which KINDS of decision Sonnet does as well as you and which it does worse. Do not guess beyond the sheet: take ONLY the decisions of the kinds it says to pass up, only on the moments where they matter, and write just those lines.
""" + ANSWER_FORM
OPUS_ASKED = """You do not plan this video. A cheaper planner plans it and passes single decisions up to you. Write the lines for exactly the decisions in the list, no others.
""" + ANSWER_FORM
DONE_ALREADY = """\n\nSOME DECISIONS ARE NOT YOURS: a stronger planner takes the ones listed to you (units and agent). Plan the whole video, but leave that agent's line out of the moment that holds those units."""
UP = """\n\nPASSING UP: you plan straight through. When you reach a single decision you cannot make as well as the stronger planner (Opus), do not leave it guessed: give your best line AND add the decision to "up" beside "phrases", which is sent to it:
{"hero":"word","phrases":[...],"up":[{"units":[3],"agent":"reader","question":"one short line"}]}
An empty "up" is a good answer. Each entry costs money."""
BY_SHEET = " Which decisions those are is measured and written in your sheet of abilities (among your own resources): pass up the kinds it names, on the moments where they matter, and nothing else."
BY_SELF = " Judge for yourself which those are."
def router_text(by_sheet):
    return ("You assign the work of planning a \"words on screen\" short; you do not plan it. A Sonnet planner plans it; a stronger planner (Opus) is called ONLY for the single decisions the cheaper one would get wrong. "
            "A decision is one agent's line on some units (reader = the word that carries the moment; picture = which drawing and on which words; colour; motion; shapes; layout). The script is given cut into numbered units." + (BY_SHEET if by_sheet else BY_SELF)
            + "\nANSWER with only this JSON: {\"up\":[{\"units\":[3],\"agent\":\"reader\",\"why\":\"five words\"}]} - an empty list is a good answer; each entry costs money.")

def heads(L):
    """the standing order of each small task, as the layers cut words it"""
    r = L.Run.__new__(L.Run); out = {}
    for t in ("reader.key", "reader.volume", "layout.lines", "colour.ground", "motion.enter", "motion.act", "shapes.figure"):
        msg = r.order(t, [])[1]; out[t] = msg.split("\n\nPHRASES (number")[0]
    pieces = "; ".join(f"{k} = {v}" for k, v in L.PIECES.items())
    base = lambda what: f"You are one small worker in the PICTURE agent of a words-on-screen video.\n{what}"
    out["timer"] = base(f"For each phrase say which drawing the director asks for and on which spoken words it changes, in the order it changes. Drawings: {pieces}. Value: {{\"piece\":NAME,\"on\":[words copied letter for letter from the phrase]}}. The first word in \"on\" is the one on which the drawing should be SEEN to do its thing.")
    out["dresser"] = base(f"For each phrase say what is written on the drawing the director asks for, and its settings. Drawings: {pieces}. Value: {{\"piece\":NAME,\"labels\":[short names, 1 or 2 words each, from the director line or the script],\"where\":\"top\" or \"bottom\"}}. Settings only where the drawing needs them: pages \"piles\":2; book \"blur\":true / \"close\":true / \"reopen\":true; days \"n\":3,\"fill\":2; blocks \"values\":[37,47],\"percent\":true; paper \"mark\":\"?\"|\"check\"|\"cross\"|\"1885\". No invented fact; a label never repeats a whole sentence. Do not use the same \"where\" three times running.")
    out["placer"] = base("A drawing has places where words stand (a name on a jar, the words on cards, a title on a sheet). For each phrase name the ONE spoken word that should stand INSIDE the drawing instead of in the text (the word that names the drawn thing), or \"\" when none should. Never the word that carries the phrase. Value: a string.")
    return {k: v + "\n\nCheck every entry against the director's line and the rules before you answer. ANSWER with only one JSON object: keys are the phrase numbers as strings, one entry for EVERY phrase listed. The order you get holds the phrases." for k, v in out.items()}
def reviewer_text(L, agent, tasks):
    return (f"You review the {agent.upper()} agent of a words-on-screen video. {L.CATALOGUE[agent]}\nYou read the order (the phrases with the director's lines) and the worker's tables. For each phrase say whether the entries meet the director's lines. "
            f"Report only a CLEAR failure of a line that this agent can carry out: colours, sizes, places and timing are done by code, and what another agent does is not your concern. A word one or two places off is fine."
            + (f" Sets of colour: {', '.join(L.SETS)}." if agent == "colour" else "") + " In \"problem\" name the phrase number and what is wrong; in \"fix\" what the entry should be. When the tables hold, an empty list.")

def skill(v):
    L = layers(); H = heads(L); CAT = "THE AGENTS YOU MAY CALL (one line each; an agent not called costs nothing and code does the plain thing there):\n" + "\n".join("- " + x for x in L.CATALOGUE.values())
    x_ = [0]
    def res(id, name, kind="text", about="", type="made"): x_[0] += 1; return {"id": id, "name": name, "type": type, "kind": kind, "gate": False, "about": about, "x": x_[0] * 60, "y": 100}
    def one(id, name, model, reads, gives, text, x, work, kind="one", effort="low", check=None, **k):
        return {"id": id, "name": name, "kind": kind, "model": model, "effort": effort, "reads": reads, "steps": [{"works": [work], "gives": gives, "after": None, **({"check": check} if check else {})}], "instructions": text, "x": x, "y": k.pop("y", 200), "breaks": "retry_once", **k}
    def code(id, name, tool, reads, gives, x, work, **k): return {"id": id, "name": name, "kind": "tool", "tool": tool, "model": None, "reads": reads, "steps": [{"works": [work], "gives": gives, "after": None}], "x": x, "y": k.pop("y", 200), "breaks": "retry_once", **k}
    R = [res("times", "Word seconds", about="when each word of the take is heard (JSON)", type="variable"), res("voice", "Voice take", "sound", "the take the voice service made", type="variable"),
         res("units", "Numbered units"), res("plan", "Plan")]
    R += [res(f"o_{a}", f"Order for {a}") for a in ("reader", "layout", "colour", "motion", "shapes", "picture")]
    W = ["reader", "layout", "colour", "motion", "shapes", "timer", "dresser", "placer"]
    R += [res(f"t_{a}", f"Table of {a}") for a in W]
    R += [res(f"r_{a}", f"Remarks on {a}", "list") for a in ("reader", "layout", "colour", "motion", "shapes", "picture")]
    R += [res("code_remarks", "Remarks of the code", "list"), res("score", "Score"), res("build_notes", "Remarks of the builder", "list"), res("video", "The video", "video")]
    model = WHO[v][0]; fixed = [{"name": "The catalogue", "text": CAT}]
    if v == "d": fixed.append({"name": "The sheet of the kind", "text": open(SHEET, encoding="utf-8").read()})
    A = [code("cutter", "Cuts into units", "n_units", ["times", "voice"], ["units"], 100, "cut the script where a screen may end")]
    whole = orchestrator_text("c"); skill_only = whole.split("THE JOB FOR THIS KIND")[0]
    sheeted = fixed + ([{"name": "The sheet of abilities", "text": read(ABILITIES)}] if v in ("f", "g", "h") else [])
    def planner(reads, gives, extra="", x=300, fx=fixed, check="n_plan"): return one("orchestrator", "Cheap planner" if v not in "abcd" else "Orchestrator", model if v in "abcd" else "sonnet", reads, gives, (orchestrator_text(v) if v in "abcd" else whole) + extra, x, "plan the video: moments, who works, what each must do", effort="medium", check=check, fixed=fx)
    def opus(reads, text, x, fx=fixed): return one("verifier", "Strong planner (Opus)", "opus", reads, ["verdict"], skill_only + text, x, "only the decisions that are its own", effort="medium", fixed=fx)
    merge = lambda x: code("merge", "Joins the two", "n_merge", ["units", "draft", "verdict", "times"], ["plan"], x, "lay them into one")
    if v in "abcd": A.append(planner(["units"], ["plan"]))
    else: R += [res("draft", "Cheap plan"), res("verdict", "What Opus wrote")]
    if v == "e":
        R += [res("listing", "Draft, a line a moment")]
        A += [planner(["units"], ["draft"], x=250), code("lister", "Lists the draft", "n_list", ["units", "draft", "times"], ["listing"], 300, "one line a moment"), opus(["units", "listing"], VERIFY, 350), merge(400)]
    elif v == "f": A += [opus(["units"], OPUS_FIRST, 250, sheeted), planner(["units", "verdict"], ["draft"], DONE_ALREADY), merge(400)]
    elif v in ("g", "g2"):
        R += [res("routed", "What the router passes up"), res("flags", "Decisions for Opus")]
        A += [one("router", "Router", "sonnet", ["units"], ["routed"], router_text(v == "g"), 200, "say which decisions go to Opus", effort="medium", fixed=sheeted),
              code("ups", "Lists what goes up", "n_ups", ["routed", "units", "times"], ["flags"], 250, "none when nothing goes up"),
              opus(["flags"], OPUS_ASKED, 300), planner(["units", "flags"], ["draft"], DONE_ALREADY, x=300), merge(400)]
    elif v in ("h", "h2"):
        R += [res("flags", "Decisions for Opus")]
        A += [planner(["units"], ["draft"], UP + (BY_SHEET if v == "h" else BY_SELF), x=200, fx=sheeted),
              code("ups", "Lists what goes up", "n_ups", ["draft", "units", "times"], ["flags"], 250, "none when nothing goes up"), opus(["flags"], OPUS_ASKED, 300), merge(400)]
    A.append(code("sorter", "Sorts the orders", "n_orders", ["units", "plan", "times"], [f"o_{a}" for a in ("reader", "layout", "colour", "motion", "shapes", "picture")], 500, "one order a called agent; none for the others"))
    crew = lambda tasks: {"crew": {"rule": "one subagent per part", "size": "", "jobs": [{"name": t.split(".")[1], "text": H[t]} for t in tasks]}}
    A.append(one("reader", "Reader", "haiku", ["o_reader"], ["t_reader"], "You are one small worker of the READER agent of a words-on-screen video. Your job below says which table you make.", 600, "key word and loudness of each phrase", kind="crew", y=40, **crew(["reader.key", "reader.volume"])))
    A.append(one("motion", "Motion", "haiku", ["o_motion"], ["t_motion"], "You are one small worker of the MOTION agent of a words-on-screen video. Your job below says which table you make.", 600, "how phrases arrive and words act", kind="crew", y=250, **crew(["motion.enter", "motion.act"])))
    for i, (a, name, rid, o) in enumerate([("layout", "Layout", "layout.lines", "o_layout"), ("colour", "Colour", "colour.ground", "o_colour"), ("shapes", "Shapes", "shapes.figure", "o_shapes"),
                                           ("timer", "Picture timer", "timer", "o_picture"), ("dresser", "Picture dresser", "dresser", "o_picture"), ("placer", "Picture placer", "placer", "o_picture")]):
        A.append(one(a, name, "haiku", [o], [f"t_{a}"], H[rid], 600, "fill your table", y=110 + 140 * i))
    for i, (a, tabs, back) in enumerate([("reader", ["t_reader"], ["reader"]), ("layout", ["t_layout"], ["layout"]), ("colour", ["t_colour"], ["colour"]), ("motion", ["t_motion"], ["motion"]),
                                          ("shapes", ["t_shapes"], ["shapes"]), ("picture", ["t_timer", "t_dresser", "t_placer"], ["timer", "dresser", "placer"])]):
        A.append(one(f"check_{a}", f"Reviewer of {a}", "haiku", [f"o_{a}", *tabs], [f"r_{a}"], reviewer_text(L, a, tabs), 700, "hold the tables against the director's lines", finds="send_back", back=back, y=40 + 120 * i))
    A.append(code("code_check", "Code checks the tables", "n_check", ["units", "plan", "times", *[f"t_{a}" for a in W]], ["code_remarks"], 750, "name each fault and send it back", finds="send_back", back=W, y=800))
    A.append(code("builder", "Builds the screens", "n_build", ["units", "plan", "times", *[f"t_{a}" for a in W], *[f"r_{a}" for a in ("reader", "layout", "colour", "motion", "shapes", "picture")], "code_remarks"], ["score", "build_notes"], 900, "tables to score; words twice and leftovers repaired"))
    if v in "abcd": A.append(code("film", "Makes the film", "n_film", ["score", "build_notes"], ["video"], 1000, "the film with the voice take"))
    else: R[:] = [r for r in R if r["id"] != "video"]
    return {"resources": R, "agents": A}

def stand_in():
    """B's own plan and tables as the answers: a free walk through the plumbing"""
    D = os.path.join(APP, "research", "night of roles", "words B layers", "runs", "v2"); j = lambda f: read(D, f)
    P = j("plan.json"); pick = json.loads(j("picture.pick.json")); ok = json.dumps({"issues": [], "feedback": "stand-in"})
    s = {"real": ["n_units", "n_orders", "n_check", "n_build", "n_list", "n_merge", "n_ups"], "hooks": True, "orchestrator.0": P, "verifier.0": json.dumps({"fixed": [{"units": [6], "agent": "reader", "lines": ["key: leaks"]}]}), "router.0": json.dumps({"up": [{"units": [6], "agent": "reader", "why": "x"}]}),
         "reader.0": j("reader.key.json"), "motion.0": j("motion.enter.json"), "layout.0": j("layout.lines.json"), "colour.0": j("colour.ground.json"), "shapes.0": j("shapes.figure.json"),
         "timer.0": json.dumps({k: {"piece": v["piece"], "on": v.get("on", [])} for k, v in pick.items()}), "dresser.0": json.dumps(pick), "placer.0": json.dumps({k: "" for k in pick})}
    for a in ("reader", "layout", "colour", "motion", "shapes", "timer", "dresser", "placer"): s[f"{a}.0"] = f"=== t_{a} ===\n" + s[f"{a}.0"]
    for a in ("reader", "layout", "colour", "motion", "shapes", "picture"): s[f"check_{a}.0"] = ok
    return s

def say(*a):
    t = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a); print(t, flush=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(t + "\n")
def call(path, body=None):
    k = json.load(open(note, encoding="utf-8")); q = urllib.request.Request(k["address"] + path, None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=90) as a: return json.loads(a.read() or b"null")
    except urllib.error.HTTPError as e: raise RuntimeError(f"{path}: {e.code} {e.read().decode('utf-8', 'replace')[:600]}")
def run_of(v): return call("/flow/video?name=" + urllib.parse.quote(v))["run"]
def start():
    app = subprocess.Popen([sys.executable, os.path.join(APP, "engine", "app.py"), "--no-open", "--port", str(PORT)], env={**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PYTHONIOENCODING": "utf-8"}, cwd=APP, stdout=open(os.path.join(T, "app out.txt"), "a", encoding="utf-8"), stderr=subprocess.STDOUT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    for _ in range(240):
        time.sleep(0.25)
        try: call("/videos"); return app
        except (OSError, ValueError, KeyError, RuntimeError): pass
    app.kill(); raise SystemExit("the test copy did not start")
def follow(v, tag, minutes=60):
    was, heard, t0, still, when = "", set(), time.time(), 0, {}
    while time.time() - t0 < minutes * 60:
        try: r = run_of(v)
        except (OSError, RuntimeError) as e: say("no answer:", e); time.sleep(5); continue
        for k, s in r["steps"].items():
            when.setdefault(k, {}).setdefault(s["state"], round(time.time() - t0, 1))
        now = " | ".join(f"{k.split('.')[0]} {s['state']}{' (' + s['mode'] + ')' if s['mode'] else ''} {s['credits']}" + (f" ERROR {s['error']}" if s["error"] else "") + (f" [{s['now']}]" if s["now"] and "lock" in s["now"].lower() else "") for k, s in r["steps"].items() if s["state"] == "working" or s["error"])
        if now != was: say(f"{tag} [{r['state']}, {r['credits']} credits]", now); was = now
        for x in r["says"]:
            if x["id"] not in heard: heard.add(x["id"]); say("  SAYS", x["who"] + ":", x["text"].replace("\n", " / ")[:600])
        if r["state"] == "finished": break
        still = 0 if any(s["state"] == "working" for s in r["steps"].values()) else still + 1
        if still > 20: say("nobody works any more"); break
        time.sleep(1.5)
    return r, round(time.time() - t0, 1), when
def write_skill(v):
    import flow_skill as FS
    N = f"Words Night {v}"
    if not os.path.abspath(FS.path(N)).startswith(os.path.abspath(T)): raise SystemExit("stop: the skill would be written outside the test copy")
    d = skill(v); os.path.isfile(FS.path(N)) and os.remove(FS.path(N)); FS.new(N, d)
    os.makedirs(RUNS, exist_ok=True); json.dump({"name": N, **d}, open(os.path.join(HERE, f"flow {v}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); return N, d
def one_run(v, again=None):
    if again:                                                                    # the app's own "once more from this agent": the builder and the film again, no model
        vid = again; call("/flow/video/again", {"video": vid, "agent": "builder"}); r, secs, when = follow(vid, v + " again"); say(v, "again ended as", r["state"], f"after {secs} s, {r['credits']} credits"); return keep(v, vid, r, secs, when)
    N, d = write_skill(v); call("/flow/skill", {"name": N, "ops": [{"op": "shape", "to": "upright"}]})
    vid = call("/flow/video/new", {"skill": N, "branch": "main", "title": f"Cramming, {WHO[v][1]}"})["video"]
    call("/flow/video/give", {"video": vid, "resource": "times", "material": {"text": read(TIMES)}}); M = call("/flow/video/add", {"video": vid, "paths": [WAV]})["materials"]["variable"]; call("/flow/video/give", {"video": vid, "resource": "voice", "material": M[-1]["id"]})
    say(v, "the video", vid); call("/flow/video/run", {"video": vid}); r, secs, when = follow(vid, v)
    say(v, "ended as", r["state"], f"after {secs} s, {r['credits']} credits")
    return keep(v, vid, r, secs, when)
def keep(v, vid, r, secs, when):
    out = os.path.join(RUNS, v + (" rehearsal" if FREE else "")); os.makedirs(out, exist_ok=True); folder = os.path.join(T, "projects", vid.split("/", 1)[1])
    json.dump({"video": vid, "state": r["state"], "credits": r["credits"], "seconds": secs, "when": when, "steps": {k: {x: s.get(x) for x in ("state", "credits", "seconds", "said", "error")} for k, s in r["steps"].items()}, "says": [[x["who"], x["text"]] for x in r["says"]]}, open(os.path.join(out, "run.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for rid in ("plan", "draft", "routed", "flags", "verdict", "listing", "units", "score", "build_notes", "code_remarks", "r_reader", "r_layout", "r_colour", "r_motion", "r_shapes", "r_picture", "t_reader", "t_layout", "t_colour", "t_motion", "t_shapes", "t_timer", "t_dresser", "t_placer"):
        k = r["resources"].get(rid)
        if k and k["v"]:
            c = json.load(open(os.path.join(folder, "flow", rid, f"v{k['v']}.json"), encoding="utf-8")); open(os.path.join(out, rid + ".txt"), "w", encoding="utf-8").write(c["text"])
    src = os.path.join(folder, "flow", "night")
    for f in os.listdir(src) if os.path.isdir(src) else []:
        if f.endswith(".mp4"): shutil.copy(os.path.join(src, f), os.path.join(HERE, f"video {v}.mp4"))
        if f.endswith(".mp4.txt") or f == "merge.json": shutil.copy(os.path.join(src, f), os.path.join(out, "film.txt" if f.endswith(".txt") else f))
    b = os.path.join(src, "build")
    if os.path.isdir(b):
        for f in ("score.json", "report.json", "times.json"):
            if os.path.isfile(os.path.join(b, f)): shutil.copy(os.path.join(b, f), os.path.join(out, "built " + f))
        open(os.path.join(out, "build folder.txt"), "w", encoding="utf-8").write(os.path.relpath(b, APP).replace("\\", "/"))
    # what each call took, from the app's own diary (one-model agents; a crew's members are not noted there)
    D = []
    for f in sorted(os.listdir(os.path.join(T, "logs"))) if os.path.isdir(os.path.join(T, "logs")) else []:
        if f.endswith(".jsonl"):
            D += [o for o in map(json.loads, open(os.path.join(T, "logs", f), encoding="utf-8")) if o.get("what") == "flow job" and o.get("video") == vid]
    json.dump(D, open(os.path.join(out, "diary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return r
def sheet():
    """Opus writes ONCE, from run a's plan, the rules for planning this kind (outside the app: the app has no step that runs once a project)"""
    L = layers(); plan = read(RUNS, "a", "plan.txt"); units = read(RUNS, "a", "units.txt"); import role_run
    msg = f"""You directed a "words on screen" short. Below are the catalogue of agents, the numbered script and the plan you made. Write ONCE the RULES SHEET from which a much cheaper model will plan every later video of this kind (another subject, other words) as well as you did. At most 55 short lines: how to cut phrases and how long; how to pick the hero and the turns of look; when to call each agent and how often; for the PICTURE agent, which sort of sentence gets which drawing (amounts, losses, time, lists, denial, comparison, the ending) and what to do when none fits; how to write a checkable line; what never to do. Say what each rule MEANS to achieve where it is not obvious. Do not quote this video's words except as one short example.
THE AGENTS:
""" + "\n".join("- " + x for x in L.CATALOGUE.values()) + "\n\nTHE SCRIPT:\n" + units + "\n\nTHE PLAN YOU MADE:\n" + plan + "\n\nAnswer with only the sheet."
    r = role_run.call(os.path.join(RUNS, "sheet"), "opus_sheet", "opus", msg, SHEET, timeout=400, effort="medium"); print(r["ok"], r["error"], r["dollars"], r["seconds"], "s")

if __name__ == "__main__":
    if DO == "call": print(json.dumps(call(ARGS[0], json.loads(ARGS[1]) if len(ARGS) > 1 else None), ensure_ascii=False, indent=1)[:20000])
    elif DO == "skill": print(write_skill(ARGS[0])[0], "written")
    elif DO == "sheet": sheet()
    elif DO == "again":
        app = start()
        try:
            for v in ARGS: one_run(v, json.load(open(os.path.join(RUNS, v, "run.json"), encoding="utf-8"))["video"])
        finally: app.terminate(); say("the copy is stopped")
    elif DO not in ("real", "rehearse"): print("say what: rehearse | real a b c d e f | sheet | skill v | call")
    else:
        json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8")); os.makedirs(os.path.join(T, "work"), exist_ok=True)
        if FREE: os.environ["FLOW_STAND_IN"] = os.path.join(T, "answers.json"); json.dump(stand_in(), open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8"))
        app = start(); say("the copy works on port", PORT)
        try:
            for v in ARGS or ["a"]: one_run(v)
        finally: app.terminate(); say("the copy is stopped")
