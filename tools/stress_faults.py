# The faults the stress test found, each on the smallest drawing that shows it. No server, no model, no voice service, no sound: the engine's own
# files (flow.py, flow_work.py, flow_tools.py) run here with a made-up model that answers at once and writes down what it was given.
#   python tools/stress_faults.py        prints for each case: what happened, and whether the fault is there (FAULT) or not (fine)
import os, sys, json, time, shutil, tempfile, threading
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); T = tempfile.mkdtemp(prefix="stress_f_")
os.environ.update(WORKSPACE=os.path.join(T, "workspace"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=os.path.join(T, "state", "app.json"), RESOURCES_HOME=os.path.join(T, "res")); os.environ.pop("FLOW_STAND_IN", None)
sys.path[:0] = [os.path.join(APP, "engine"), HERE]; sys.stdout.reconfigure(encoding="utf-8")
import diary; diary.LOGS = os.path.join(T, "logs")
import flow_skill as FS, flow, flow_work, flow_tools as FT, re
COUNT = [0]
class Model:
    worth, use = 0.0, {}
    def __init__(self, host, who, a): self.host, self.a = host, a
    def ask(self, text, pics=()):
        aid = self.a["id"]; common = self.a["prompt"].partition("## What every one of this crew gets\n")[2]; self.host.asked.append((aid, self.a["tools"], (common + "\n\n" if common else "") + text)); f = self.host.say.get(aid)
        if callable(f): f = f(text, sum(x[0] == aid for x in self.host.asked))
        if isinstance(f, Exception): raise f
        if f is not None: return f
        if "Answer with JSON only" in text: return json.dumps({"issues": [], "feedback": "Fine."})
        COUNT[0] += 1; return "\n".join(f"=== {g} ===\n{g} words {COUNT[0]}" for g in dict.fromkeys(re.findall(r"^=== (\w+) ===   \(", text, re.M))) or "Done."
    def close(self): pass
class Host:
    program = None; address = key = ""
    def __init__(self): self.asked, self.say = [], {}
    def worker(self, who, a, heard): return Model(self, who, a)
    def show(self, run): return None
    def edit(self, run, calls, who): return True, "ok", {f"i{len(calls)}": "added"}
N = [0]
def video(res, ags, say=None, name=None):
    N[0] += 1; s = FS.new(name or f"Case {N[0]}", {"resources": res, "agents": ags}); d = os.path.join(T, f"video {N[0]}"); os.makedirs(d); json.dump({"skill": s, "branch": "main", "materials": []}, open(os.path.join(d, "flow.json"), "w")); return again(d, say)
def again(d, say=None): h = Host(); h.say = say or {}; r = flow.FlowRun(d, flow_work.Maker(h)); r.h = h; return r
def wait(c, s=6):
    t = time.time()
    while not c() and time.time() - t < s: time.sleep(0.01)
    return bool(c())
calm = lambda r, s=6: (time.sleep(0.05), wait(lambda: not r.at_work(), s), time.sleep(0.05))
R = lambda i, kind="text", **k: {"id": i, "name": i.replace("_", " ").capitalize(), "type": "made", "kind": kind, **k}
A = lambda i, reads, gives, **k: {"id": i, "name": i.replace("_", " ").capitalize(), "reads": reads, "steps": [{"works": ["do it"], "gives": gives}], **k}
IDEA = {"id": "idea", "name": "Idea", "type": "variable", "kind": "text"}
OUT = []
def case(name, fault, what): OUT.append((name, bool(fault), what)); print(("FAULT " if fault else "fine  ") + name + "\n        " + str(what)[:900], flush=True)
text = lambda r, i: (r.load_content(i, r.R[i]["v"]) or {}).get("text", "") if i in r.R else None
S = lambda r, k: r.S[k]["state"]
def back(to, p="wrong", **k): return json.dumps({"issues": [{"agent": to, "problem": p, "fix": "mend it"}], "feedback": "Not good.", **k})

def slow(gate, first=1):
    """a model that waits for gate from its first-th question on"""
    def f(text, n):
        if n >= first: gate.wait(5)
        return None
    return f
def reviewer_gives_work():
    r = video([IDEA, R("draft"), R("script", gate=True)], [A("writer", ["idea"], ["draft"]), A("head", ["draft"], ["script"], finds="send_back", back=["writer"], instructions="Give the corrected script.")]); r.give("idea", {"text": "cats"}); r.start(); wait(lambda: r.R["script"]["state"] == "approval")
    asked = r.h.asked[-1][2]; case("an agent that may send back can give nothing but its remarks", text(r, "script") in ("Fine.", "Nothing found."), f"the resource 'script' of the agent 'head' (finds: send_back) holds: {text(r, 'script')!r}; it was asked: {asked[asked.find('YOUR JOB NOW'):][:200]!r}")
def gated_review():
    g = threading.Event(); say = {"judge": lambda t, n: back("maker") if n == 1 else None, "maker": lambda t, n: (g.wait(5), None)[1] if n > 1 else None}
    r = video([IDEA, R("takes"), R("picks", "list", gate=True), R("film")], [A("maker", ["idea"], ["takes"]), A("judge", ["takes"], ["picks"], finds="send_back", back=["maker"]), A("cutter", ["picks"], ["film"])], say); r.give("idea", {"text": "x"}); r.start(); wait(lambda: S(r, "maker.0") == "working" and r.R["picks"]["v"]); st = r.R["picks"]["state"], S(r, "maker.0"), S(r, "judge.0"); ask = [x["text"] for x in r.r["says"] if x["ask"] and not x["done"]]; r.R["picks"]["state"] == "approval" and r.approve("picks"); wait(lambda: S(r, "cutter.0") == "done"); before = S(r, "maker.0"), S(r, "cutter.0"); g.set(); calm(r)
    case("a gate behind a reviewer opens while the reviewed work is being done over", st[0] == "approval" and before == ("working", "done"), f"picks: {st[0]}, maker: {st[1]}, judge: {st[2]}; the owner was asked {ask}; he approved and the cutter ran to '{before[1]}' while the maker was '{before[0]}'; the end: {r.r['state']}, picks v{r.R['picks']['v']}")
def rounds_shared():
    say = {"judge_a": lambda t, n: back("a") if n <= 2 else None, "judge_b": lambda t, n: back("b") if n <= 1 else None}
    r = video([IDEA, R("one"), R("ra", "list"), R("two"), R("rb", "list")], [A("a", ["idea"], ["one"]), A("judge_a", ["one"], ["ra"], finds="send_back", back=["a"]), A("b", ["ra", "one"], ["two"]), A("judge_b", ["two"], ["rb"], finds="send_back", back=["b"])], say); r.give("idea", {"text": "x"}); r.start(); wait(lambda: r.r["state"] == "finished")
    n = sum("THE OWNER'S" not in t and "A REVIEWER SENT YOUR WORK BACK" in t for a, _, t in r.h.asked if a == "b"); case("the two rounds are counted for the whole run, not per reviewer", n == 0, f"judge_a sent back twice; judge_b found one fault, its first: sent back {n} times. It said: {[x['text'][:120] for x in r.r['says'] if x['who'] == 'Judge b']}")
def last_step_only():
    st = [{"works": ["plan"], "gives": ["plan"]}, {"works": ["ask"], "gives": ["wishes"], "after": "plan"}]; say = {"judge": lambda t, n: back("planner", "the plan is wrong") if n == 1 else None}
    r = video([IDEA, R("plan", gate=True), R("wishes"), R("film"), R("rv", "list")], [{"id": "planner", "name": "Planner", "reads": ["idea"], "steps": st}, A("cutter", ["plan"], ["film"]), A("judge", ["film", "wishes"], ["rv"], finds="send_back", back=["planner"])], say); r.give("idea", {"text": "x"}); r.start(); wait(lambda: r.R["plan"]["state"] == "approval"); r.approve("plan"); wait(lambda: r.r["state"] == "finished")
    t = [t for a, _, t in r.h.asked if a == "planner" and "SENT YOUR WORK BACK" in t]; case("work sent back always lands on an agent's LAST step", r.R["plan"]["v"] == 1 and r.R["wishes"]["v"] > 1, f"the fault was in 'plan' (step 1 of planner); plan v{r.R['plan']['v']}, wishes (step 2) v{r.R['wishes']['v']}; what the planner could answer with: {re.findall(r'^=== (\w+) ===   ', t[0], re.M) if t else None}")
def step_blind():
    r = video([IDEA, R("shots", "list"), R("stills", "list")], [{"id": "director", "name": "Director", "reads": ["idea"], "steps": [{"works": ["write the shots"], "gives": ["shots"]}, {"works": ["draw them"], "gives": ["stills"]}]}]); r.give("idea", {"text": "x"}); r.start(); wait(lambda: r.r["state"] == "finished"); t = r.h.asked[1][2]; saw = "shots words" in t; r.note("shots", "other shots"); wait(lambda: r.R["shots"]["state"] == "approval"); r.approve("shots"); calm(r); v1 = r.R["stills"]["v"]; r.again("director"); calm(r)
    case("a later step without a gate neither sees nor follows the earlier step of its own agent", not saw and v1 == 1, f"step 2 was given the shots of step 1: {saw}; after a note on 'shots' (now v{r.R['shots']['v']}) 'stills' is still v{v1}, run '{r.r['state']}'; after 'run again from here' stills v{r.R['stills']['v']}")
    try: FS.new("Own reads", {"resources": [IDEA, R("shots", "list"), R("stills", "list")], "agents": [{"id": "director", "name": "Director", "reads": ["idea", "shots"], "steps": [{"works": [], "gives": ["shots"]}, {"works": [], "gives": ["stills"]}]}]}); print("        reading its own thing: allowed")
    except FS.SkillError as e: print("        and the drawing cannot say it either:", e)
def note_lost():
    for how in ("stop", "break", "app closed"):
        g = threading.Event(); say = {"writer": lambda t, n: None if n == 1 else (g.wait(5), RuntimeError("it broke") if how == "break" and n in (2, 3) else None)[1]}; r = video([IDEA, R("tale")], [A("writer", ["idea"], ["tale"])], say); r.give("idea", {"text": "x"}); r.start(); wait(lambda: r.r["state"] == "finished"); r.note("tale", "FIRST wish"); wait(lambda: S(r, "writer.0") == "working"); r.note("tale", "SECOND wish")
        if how == "stop": r.stop(); g.set(); r.start()
        elif how == "break": g.set(); wait(lambda: S(r, "writer.0") == "failed"); r.go_on("writer")
        else: r.save(); d = r.folder; [j.halt.set() for j in r.jobs.values()]; g.set(); time.sleep(0.1); old = r; r = again(d); r.start()
        for _ in range(4):
            calm(r)
            if r.R["tale"]["state"] == "approval": r.approve("tale")
        told = [t for a, _, t in r.h.asked if "SECOND wish" in t.split("THE OWNER'S NOTE")[-1] and "THE OWNER'S NOTE" in t]; open_ = [x["text"] for x in r.r["notes"] if x["open"]]
        case(f"a note written while the agent works is lost when that work ends by: {how}", not told, f"the second note reached the agent {len(told)} times; the run is '{r.r['state']}'; still marked open: {open_}")
def always_circle():
    try: r = video([IDEA, R("x"), R("y")], [A("a", ["idea"], ["x"], always=["y"]), A("b", ["idea"], ["y"], always=["x"])])
    except FS.SkillError as e: return case("two agents that always get each other's work", False, f"refused: {e}")
    r.give("idea", {"text": "x"}); r.start(); calm(r); case("two agents that always get each other's work wait for ever, and nothing says so", r.r["state"] == "running" and not r.at_work() and S(r, "a.0") == "todo", f"the drawing was accepted; run '{r.r['state']}', list '{r.status()}', a {S(r, 'a.0')}, b {S(r, 'b.0')}, said: {[x['text'] for x in r.r['says']][-1:]}")
def crews():
    say = {"team": lambda t, n: None}; long = "\n\n".join(f"## Scene {k}\nscene {k} words" for k in range(1, 7)); mk = lambda rule, kind="text", **k: video([IDEA, R("plan"), R("facts"), R("got", kind)], [A("w", ["idea"], ["plan", "facts"]), A("team", ["plan"], ["got"], kind="crew", model="sonnet", crew={"rule": rule}, **k)], {"w": f"=== plan ===\n{long}\n=== facts ===\nTHE FACTS"})
    def go(r): r.give("idea", {"text": "x"}); r.start(); calm(r); return [x for x in r.h.asked if x[0] == "team"]
    n = {rule: len(go(mk(rule))) for rule in ("one subagent per part", "one subagent per scene", "one subagent per shot", "one subagent per row", "one subagent per question", "one subagent per line")}; case("a crew's rule in other words than 'part', 'paragraph', 'section' or 'line' gives ONE subagent everything", n["one subagent per scene"] == 1, f"a plan of six scenes; subagents by rule: {n}")
    L = go(mk("one subagent per part", always=["facts"])); case("a crew never gets what it 'always gets'", not any("THE FACTS" in x[2] for x in L), f"{len(L)} subagents; 'facts' was in the words of {sum('THE FACTS' in x[2] for x in L)} of them, though the run waited for it")
    r = mk("one subagent per part"); FS.apply(r.d["skill"], None, [{"op": "agent.set", "id": "team", "set": {"reads": ["plan", "facts"]}}]); L = go(r); alone = [x[2][:60].replace("\n", " ") for x in L if "Scene" not in x[2].split("YOU ARE ONE")[0]]; case("a crew that reads two texts: the second text is cut up like the first instead of going to everybody", len(L) == 7 and not any("Scene 3" in x[2] and "THE FACTS" in x[2] for x in L), f"{len(L)} subagents for six scenes and one page of facts; a scene together with the facts: {sum('## Scene' in x[2] and 'THE FACTS' in x[2] for x in L)}; subagents without a scene: {alone}")
    r = mk("one subagent per part", "change", tools=["edit", "look"]); L = go(r); case("a crew cannot change the video: it has no tool for it, says it is done, and the run goes on", r.r["state"] == "finished" and L and "edit" not in L[0][1], f"tools it got: {L[0][1] if L else None}; asked: {L[0][2][-160:]!r}; the change reads: {text(r, 'got')!r}; run '{r.r['state']}'")
    r = mk("one subagent per part"); FS.apply(r.d["skill"], None, [{"op": "agent.set", "id": "team", "set": {"finds": "send_back", "back": ["w"]}}]); r.h.say["team"] = lambda t, n: "=== got ===\nBAD: this scene is wrong, send it back to w"; L = go(r); case("a crew that reviews can send nothing back", not any("SENT YOUR WORK BACK" in x[2] for x in r.h.asked) and "JSON" not in L[0][2], f"finds: send_back was accepted; its subagents were not asked for faults (JSON asked: {'JSON' in L[0][2]}); sent back: 0; said: {[x['text'][:80] for x in r.r['says'] if x['who'] == 'Team']}")
    # one more row at the top of 30
    P = lambda k0: "=== plan ===\n" + "\n\n".join(f"## Row {k}\nrow {k} words" for k in range(k0, 31)) + "\n=== facts ===\nf"; r = mk("one subagent per part"); r.h.say["w"] = lambda t, n: P(1) if n == 1 else P(0); n1 = len(go(r)); r.note("plan", "one more row on top"); wait(lambda: r.R["plan"]["state"] == "approval"); r.approve("plan"); calm(r); n2 = sum(x[0] == "team" for x in r.h.asked) - n1; case("more than 24 rows: neighbours share a subagent, so one new row on top sends nearly all of them out again", n1 < 30 and n2 > 5, f"30 rows went to {n1} subagents; one row added at the top: {n2} subagents asked and paid again")
    r = mk("one subagent per part"); n1 = len(go(r)); r.note("got", "scene 3 is too long"); calm(r); n2 = sum(x[0] == "team" for x in r.h.asked) - n1; case("a note on a crew's work asks every subagent", n2 == n1, f"a note about scene 3 of 6: {n2} subagents were asked (each may answer 'nothing')")
def nothing_asked():
    ask = "- a photo of the bottle from above\n- nothing else is missing"; r = video([IDEA, R("ask", "list"), {"id": "extra", "name": "Extra", "type": "variable", "kind": "list", "asked_by": "ask"}, R("film")], [A("w", ["idea"], ["ask"]), A("c", ["extra"], ["film"])], {"w": "=== ask ===\n" + ask}); r.give("idea", {"text": "x"}); r.start(); calm(r); case("a real request that also holds a line starting with 'nothing' or 'none' is taken for 'nothing is needed'", r.r["state"] == "finished", f"the request: {ask!r}; the owner was asked: {any(x['ask'] and x['ask']['kind'] == 'give' and x['ask']['resource'] == 'extra' for x in r.r['says'])}; extra holds {text(r, 'extra')!r}; run '{r.r['state']}'")
def two_reviewers():
    g = threading.Event(); say = {"judge_a": lambda t, n: back("maker", "fault A") if n == 1 else None, "judge_b": lambda t, n: (wait(lambda: S(r, "maker.0") == "working"), back("maker", "fault B"))[1] if n == 1 else None, "maker": lambda t, n: (g.wait(1), None)[1] if n == 2 else None}
    r = video([IDEA, R("film"), R("ra", "list"), R("rb", "list")], [A("maker", ["idea"], ["film"]), A("judge_a", ["film"], ["ra"], finds="send_back", back=["maker"]), A("judge_b", ["film"], ["rb"], finds="send_back", back=["maker"])], say); r.give("idea", {"text": "x"}); r.start(); wait(lambda: r.r["state"] == "finished"); got = [p for p in ("fault A", "fault B") if any(p in t for a, _, t in r.h.asked if a == "maker")]
    case("two reviewers beside each other: the second one's fault is dropped when the first has already sent the work back", got == ["fault A"], f"the maker heard: {got}; judge b said: {[x['text'][:100] for x in r.r['says'] if x['who'] == 'Judge b']}; judge b looked {sum(a == 'judge_b' for a, _, _ in r.h.asked)} times")
def not_mended():
    r = video([IDEA, R("film"), R("rv", "list"), R("end")], [A("maker", ["idea"], ["film"]), A("judge", ["film"], ["rv"], finds="send_back", back=["maker"]), A("last", ["rv"], ["end"])], {"judge": back("maker"), "maker": lambda t, n: None if n == 1 else "=== nothing ==="}); r.give("idea", {"text": "x"}); r.start(); wait(lambda: r.r["state"] == "finished")
    case("work sent back that comes back unchanged: the fault stays, nobody is told", sum(a == "judge" for a, _, _ in r.h.asked) == 1 and r.r["state"] == "finished", f"run '{r.r['state']}'; judge looked {sum(a == 'judge' for a, _, _ in r.h.asked)} time(s); the owner's last word on it: {[x['text'] for x in r.r['says'] if x['who'] == 'Judge'][-1:]}")
def unknown_check():
    r = video([IDEA, R("script")], [{"id": "w", "name": "W", "reads": ["idea"], "steps": [{"works": ["write"], "gives": ["script"], "check": ["only_source_words"]}]}]); r.give("idea", {"text": "x"}); r.start(); calm(r); case("a check by code that the app does not have is passed over without a word", r.r["state"] == "finished", f"check 'only_source_words' does not exist; run '{r.r['state']}'; said: {[x['text'][:60] for x in r.r['says']][-1:]}")
    r = video([IDEA, R("script")], [{"id": "w", "name": "W", "reads": ["idea"], "tools": ["web_search"], "steps": [{"works": ["write"], "gives": ["script"]}]}]); r.give("idea", {"text": "x"}); r.start(); calm(r); case("a hand the app does not have (web_search) is taken away without a word", r.r["state"] == "finished", f"tools it asked for: ['web_search'], tools it got: {r.h.asked[0][1] if r.h.asked else 'not asked'}; it said: {r.S['w.0']['error']!r}; run '{r.r['state']}'")
    r = video([IDEA, R("script")], [{"id": "w", "name": "W", "reads": ["idea"], "steps": [{"works": ["write"], "gives": ["script"], "before": ["render_half"]}]}]); r.give("idea", {"text": "x"}); r.start(); calm(r); case("(for comparison) code that should run BEFORE an agent and does not exist", False, f"stops plainly: {r.S['w.0']['error']!r}")
def asked_again():
    ask = lambda t, n: "=== ask ===\n- a clip of the map" if n == 1 else "=== ask ===\n- a clip of the map\n- a clip of the door"; r = video([IDEA, R("ask", "list"), {"id": "extra", "name": "Extra", "type": "variable", "kind": "video", "asked_by": "ask"}, R("film")], [A("w", ["idea"], ["ask"]), A("c", ["extra"], ["film"])], {"w": ask})
    for k in (1, 2): f = os.path.join(T, f"clip{k}.mp4"); open(f, "w").write("x"); r.d["materials"].append({"id": f"m{k}", "name": f"clip{k}.mp4", "path": f, "length": None})
    r.give("idea", {"text": "x"}); r.start(); calm(r); r.give("extra", "m1"); calm(r); r.note("ask", "also the door"); calm(r); r.approve("ask"); calm(r); st = r.R["extra"]["state"]; r.give("extra", "m2"); calm(r); case("a request that grows: the new clip takes the place of the clips he gave before", r.R["extra"]["given"] == ["m2"], f"after the request changed: '{st}'; he gave the second clip; the resource now holds {r.R['extra']['given']} (the first one, m1, is out)")
def kind_of_file():
    r = video([{"id": "rec", "name": "Recording", "type": "variable", "kind": "video"}, R("film")], [A("c", ["rec"], ["film"])]); f = os.path.join(T, "shopping.txt"); open(f, "w").write("milk"); r.d["materials"].append({"id": "m1", "name": "shopping.txt", "path": f, "length": None})
    try: r.give("rec", "m1")
    except flow.Refused as e: return case("a text file is accepted as a video", False, f"refused: {e}")
    r.start(); calm(r); case("a text file is accepted as a video", r.r["state"] == "finished", f"'shopping.txt' given for a resource of the kind video; run '{r.r['state']}'")
def new_box_on_finished():
    r = video([IDEA, R("tale"), R("title")], [A("w", ["idea"], ["tale"]), A("n", ["idea"], ["title"])]); r.give("idea", {"text": "x"}); r.start(); wait(lambda: r.r["state"] == "finished"); FS.apply(r.d["skill"], None, [{"op": "resource.add", "resource": R("poster")}, {"op": "agent.add", "agent": A("p", ["tale"], ["poster"])}, {"op": "agent.set", "id": "w", "set": {"instructions": "NEW INSTRUCTIONS"}}]); r.refresh(); st = r.r["state"], S(r, "p.0"); r.start(); calm(r); a = S(r, "p.0"); r.note("title", "shorter"); calm(r); b = S(r, "p.0")
    case("a finished video follows the skill: a new agent sleeps in it and starts with the next unrelated note", b == "done", f"after the skill grew: run '{st[0]}', the new agent '{st[1]}'; Run pressed: '{a}'; a note on the title: the poster agent '{b}'")
    r = video([IDEA, R("one"), R("two")], [A("a", ["idea"], ["one"]), A("b", ["one"], ["two"])]); r.give("idea", {"text": "x"}); g = threading.Event(); r.h.say["a"] = slow(g); r.start(); wait(lambda: S(r, "a.0") == "working"); FS.apply(r.d["skill"], None, [{"op": "agent.set", "id": "b", "set": {"rules": ["NEW RULE"]}}]); g.set(); wait(lambda: r.r["state"] == "finished"); case("(the campaign's question) a run does not finish on the skill it began with", False, f"a rule was added to agent b while a worked; b's run used the new skill: {r.maker is not None and 'NEW RULE' in flow_work.system(r.A['b'], 'x')}: as the comment in flow.py says it is meant")
def note_on_tool():
    FT.TOOLS["_cut"] = {"fn": lambda job, m: {g: flow.content("cut") for g in job.gives}, "about": "", "notes": False}; r = video([IDEA, R("plan"), R("cut", "list"), R("end")], [A("w", ["idea"], ["plan"]), A("c", ["plan"], ["cut"], kind="tool", tool="_cut"), A("z", ["cut"], ["end"])]); r.give("idea", {"text": "x"}); r.start(); wait(lambda: r.r["state"] == "finished"); r.note("cut", "the second cut is too early"); calm(r); case("a note on what a tool made changes nothing, yet stops the run for an approval", r.R["cut"]["state"] == "approval" and r.R["cut"]["v"] == 1, f"cut: '{r.R['cut']['state']}' v{r.R['cut']['v']}; said: {r.r['says'][-1]['text']!r}; the plan's writer was asked: {sum(a == 'w' for a, _, _ in r.h.asked) - 1} times")
def sent_back_past_gate():
    r = video([IDEA, R("script", gate=True), R("film"), R("rv", "list")], [A("w", ["idea"], ["script"]), A("c", ["script"], ["film"]), A("judge", ["film"], ["rv"], finds="send_back", back=["w"])], {"judge": lambda t, n: back("w") if n == 1 else None}); r.give("idea", {"text": "x"}); r.start(); wait(lambda: r.R["script"]["state"] == "approval"); one = text(r, "script"); r.approve("script"); wait(lambda: r.r["state"] == "finished"); case("a thing the owner approved is changed by a reviewer and does not come back to its gate", r.R["script"]["v"] == 2, f"approved: {one!r}; in the finished video: {text(r, 'script')!r} (v{r.R['script']['v']}); approvals asked after the first: {sum(bool(x['ask']) and x['ask']['kind'] == 'approve' for x in r.r['says']) - 1}")
def endless():
    """the reviewer is never content, and the work sent back asks the owner for something each time"""
    n = [0]
    def w(t, k): n[0] = k; return f"=== ask ===\n- picture number {k}"
    r = video([IDEA, R("ask", "list"), {"id": "extra", "name": "Extra", "type": "variable", "kind": "text", "asked_by": "ask"}, R("film"), R("rv", "list")], [A("w", ["idea"], ["ask"]), A("c", ["extra"], ["film"]), A("judge", ["film"], ["rv"], finds="send_back", back=["w"])], {"w": w, "judge": lambda t, k: back("w")}); r.give("idea", {"text": "x"}); r.start(); t0 = time.time(); given = 0
    while time.time() - t0 < 8 and r.r["state"] != "finished" and given < 12:
        if r.R["extra"]["state"] == "give": r.give("extra", {"text": "here"}); given += 1
        time.sleep(0.02)
    case("the limit of two rounds starts again with everything the owner gives or approves: a circle without an end", given >= 12, f"the same agent was sent back {n[0] - 1} times and the owner was asked {given} times; the test ended it, not the engine (run '{r.r['state']}')")
def too_early():
    r = video([IDEA, R("ask", "list"), {"id": "extra", "name": "Extra", "type": "variable", "kind": "text", "asked_by": "ask"}, R("film")], [A("w", ["idea"], ["ask"]), A("c", ["idea", "extra"], ["film"])]); r.give("idea", {"text": "x"}); r.start(); wait(lambda: r.R["extra"]["state"] == "give"); r.give("extra", {"text": "a"}); wait(lambda: r.r["state"] == "finished"); n1 = sum(a == "c" for a, _, _ in r.h.asked); r.give("idea", {"text": "y"}); wait(lambda: r.R["extra"]["state"] == "give"); calm(r); r.give("extra", {"text": "b"}); wait(lambda: r.r["state"] == "finished"); n2 = sum(a == "c" for a, _, _ in r.h.asked) - n1
    case("a change that will also change a request: what reads the owner's answer starts before the new request is out, and works twice", n2 == 2, f"after one change of 'idea' the agent c worked {n2} times (once on the old answer), paid twice")
def all_without():
    r = video([IDEA, R("tale", gate=True), R("film", "video")], [A("w", ["idea"], ["tale"]), A("c", ["tale"], ["film"])]); r.give("idea", None); r.start(); calm(r); case("going without the one thing everything is made from gives a 'finished' video with nothing in it", r.r["state"] == "finished", f"run '{r.r['state']}', film: {text(r, 'film')!r}, models asked: {len(r.h.asked)}; said: {[x['text'][:40] for x in r.r['says']][-1:]}")
def restart_knows():
    st = [{"works": ["plan"], "gives": ["shots", "board"]}, {"works": ["go on"], "gives": ["film"], "after": "board"}]; W = {"w": lambda t, n: "=== shots ===\nTHE SHOTS\n=== board ===\nTHE BOARD" if n == 1 else None}
    r = video([IDEA, R("shots", "list"), R("board", gate=True), R("film")], [{"id": "w", "name": "W", "reads": ["idea"], "steps": st}], W); r.give("idea", {"text": "x"}); r.start(); wait(lambda: r.R["board"]["state"] == "approval"); r.save(); r2 = again(r.folder); r2.approve("board"); calm(r2); t = r2.h.asked[0][2]
    case("after a restart the second step of an agent has forgotten what its first step made besides the approved thing", "THE BOARD" in t and "THE SHOTS" not in t, f"given to step 2 after the restart: the approved board: {'THE BOARD' in t}, its own shots: {'THE SHOTS' in t}")
def empty_gate():
    r = video([IDEA, R("ask", "list"), R("new_parts", "list", gate=True), R("film")], [A("w", ["idea"], ["ask"]), A("m", ["ask"], ["new_parts"]), A("c", ["new_parts"], ["film"])], {"w": "=== ask ===\n- none", "m": "=== new_parts ===\n- none"}); r.give("idea", {"text": "x"}); r.start(); calm(r); case("(model) an empty thing still stops at its gate", False, f"new_parts holds '- none' and is '{r.R['new_parts']['state']}'")
def names_too_long():
    n = "A name that is much longer than sixty letters because somebody wrote a whole sentence"; no = []
    for k, x in enumerate(({**IDEA, "name": n}, {**IDEA, "id": "idea2", "hidden": True})):      # each is kept whole, or refused with its reason
        try: FS.new(f"Long {k}", {"resources": [x], "agents": []})
        except FS.SkillError as e: no.append(str(e))
    if len(no) == 2: return case("the doors let things go without a word: a field they do not know, a name over 60 letters", False, f"refused: {no}")
    s = FS.new("Long", {"resources": [{**IDEA, "name": n}, {**IDEA, "id": "idea2", "hidden": True}], "agents": []}); v = FS.view(s); case("the doors let things go without a word: a field they do not know, a name over 60 letters", v["resources"][0]["name"] != n, f"kept name: {v['resources'][0]['name']!r}; agent.add with the field 'hidden' is accepted and forgotten, agent.set with it is refused")
if __name__ == "__main__":
    only = sys.argv[1:]
    try:
        for f in (reviewer_gives_work, gated_review, sent_back_past_gate, endless, too_early, note_lost, crews, step_blind, last_step_only, rounds_shared, two_reviewers, not_mended, always_circle, nothing_asked, asked_again, all_without, restart_knows, unknown_check, note_on_tool, new_box_on_finished, kind_of_file, empty_gate, names_too_long):
            if only and f.__name__ not in only: continue
            try: f()
            except Exception as e: import traceback; traceback.print_exc(); print("BROKE ", f.__name__, repr(e))
    finally: time.sleep(0.5); shutil.rmtree(T, ignore_errors=True); print(f"{sum(x[1] for x in OUT)} of {len(OUT)} cases show a fault; removed: {T} ({'gone' if not os.path.exists(T) else 'STILL THERE'})")
