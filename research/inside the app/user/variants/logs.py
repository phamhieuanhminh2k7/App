# HOW SHALL THE AGENTS TELL EACH OTHER WHAT IS WHERE? Five ways, the same work (Effects, then Subtitles of video 1), many times each, through the app's engine.
#   python "research/inside the app/user/variants/logs.py" <video folder> <times> [ways] [models]      -> results.jsonl beside it, one line for each run; "sum" prints the table
# Ways:  code     the change logs measured by code, and code checks the answer (as built)
#        unchecked  the same logs, nobody checks the answer
#        words    the logs as an agent writes them by itself: what is seen, no places
#        stills   no log: it looks at the stills
#        together  one agent does both jobs in one answer, logs and checks as built (is the split worth it?)
#        nothing  no log, no stills: only the plan and the seconds
# Judged by code, the same for all: how much of what the others made is covered in the end, in pictures (30 are a second).
import copy, json, os, re, shutil, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")); BOX = os.path.join(APP, "cache", "inside the app", "variants"); os.makedirs(BOX, exist_ok=True); OUT = os.path.join(HERE, "logs results.jsonl"); sys.stdout.reconfigure(encoding="utf-8")
os.environ.update(APP_NOTE=os.path.join(BOX, "app.json"), LEARN_WAIT="999999"); os.environ.pop("FLOW_STAND_IN", None); sys.path.insert(0, os.path.join(APP, "engine"))
WAYS = ("code", "together", "unchecked", "words", "stills", "nothing")
def table():
    import statistics as S
    R = [json.loads(l) for l in open(OUT, encoding="utf-8")]; print("| Way | Model | Runs | Pictures in which a subtitle or effect covers a label, a face or the main thing (middle; worst) | Words lost or wrong | Subtitles off the usual row | Asked again by code | Credits | Seconds |\n|---|---|---|---|---|---|---|---|---|")
    for m in dict.fromkeys(r["model"] for r in R):
        for w in WAYS:
            L = [r for r in R if r["way"] == w and r["model"] == m and not r.get("error")]
            if L: print(f"| {w} | {m} | {len(L)} | {S.median(r['covered'] for r in L):.0f}; {max(r['covered'] for r in L)} | {sum(r['lost'] > 0 for r in L)} of {len(L)} | {S.mean(r['off'] for r in L) * 100:.0f}% | {S.mean(r['talks'] - (1 if w == 'together' else 2) for r in L):.1f} | {S.mean(r['credits'] for r in L):.0f} | {S.mean(r['seconds'] for r in L):.0f} |")
    E = [r for r in R if r.get("error")]; E and print(len(E), "runs broke:", {(r["way"], r["model"], r["error"][:80]) for r in E})
if sys.argv[1] == "sum": table(); sys.exit()
import flow, flow_skill as FS, flow_work, flow_tools as T, flow_tools_mc as M, flow_tools_short as S, crew, safe
flow_work.ROOM = threading.Semaphore(6); M.slot_of = lambda job: 1
for i in ("ms_fx", "ms_subs"): T.CHECKS[i + "_free"] = lambda job, out: []; T.FINISH[i + "_free"] = T.FINISH[i]
src, times = os.path.abspath(sys.argv[1]), int(sys.argv[2]); ways = (sys.argv[3].split(",") if len(sys.argv) > 3 else WAYS); models = sys.argv[4].split(",") if len(sys.argv) > 4 else ["sonnet"]
D = json.load(open(os.path.join(src, "flow.json"), encoding="utf-8")); real = json.load(open(os.path.join(os.path.dirname(os.path.dirname(src)), "skills", D["skill"] + ".flow"), encoding="utf-8")); guard = threading.Lock()
class Host:
    address = key = ""; program = staticmethod(__import__("chat").program)
    def show(self, run): return None
    def worker(self, who, a, heard): return crew.Worker(who, a, ("", ""), Host.program(), heard)
def one(way, model, k):
    n = f"{way} {model} {k}"; to = os.path.join(BOX, "logs", n); shutil.rmtree(to, ignore_errors=True); shutil.copytree(os.path.join(src, "flow"), os.path.join(to, "flow"), ignore=shutil.ignore_patterns("mc", "asked")); shutil.copyfile(os.path.join(src, "project.json"), os.path.join(to, "project.json"))
    A = [copy.deepcopy(a) for a in real["agents"] if a["id"] in ("fx_maker", "subtitles")]
    for a in A:
        a["model"] = model; s = a["steps"][0]; own = s["gives"][0]; rid = lambda *L: [x for x in s["reads"] if x not in L]
        if way == "unchecked": s["check"] += "_free"
        if way in ("words", "stills", "nothing"): s["check"] += "_free"
        if way in ("stills", "nothing"): s["reads"] = rid("anim_log", "fx_log") + (["plan"] if a["id"] == "subtitles" else []); a["instructions"] = re.sub(r"(?m)^.*(change log|logs).*$\n?", "", a["instructions"])
        if way == "stills": s["reads"] = list(dict.fromkeys(s["reads"] + ["stills"])); a["sees"] = ["stills"]
        if way == "nothing": s["reads"] = [x for x in s["reads"] if x != "stills"]; a["sees"] = []
        a["reads"] = s["reads"]
    if way == "together":
        a, b = A; s, q = a["steps"][0], b["steps"][0]; a["instructions"] += "\n\n# YOUR SECOND JOB, IN THE SAME ANSWER: THE SUBTITLES\n" + b["instructions"]; s["reads"] = [x for x in dict.fromkeys(s["reads"] + q["reads"]) if x != "fx_log"]; s["gives"] = s["gives"] + q["gives"]; s["works"] = s["works"] + q["works"]; s["check"] = [s["check"], q["check"]]; a["reads"] = s["reads"]; A = [a]
    R = copy.deepcopy(real["resources"]); skill = f"v {n}"; f = FS.path(skill); os.path.isfile(f) and os.remove(f); FS.new(skill, {"resources": R, "agents": A}); FS.apply(skill, None, [{"op": "shape", "to": "upright"}]); st = json.loads(json.dumps(D)); st.update(skill=skill, branch="main", testing=[skill, "x"]); st["run"].update(requests=[], hold=None, notes=[], questions=[]); safe.write_json(os.path.join(to, "flow.json"), st)
    m = flow_work.Maker(Host()); r = flow.FlowRun(to, m, name="variants/" + n); full = r.load_content("anim_log", r.R["anim_log"]["v"])
    if way == "words": safe.write_json(r.content_file("anim_log", r.R["anim_log"]["v"]), {**full, "text": "\n".join(l for l in full["text"].splitlines() if "| main:" in l or l.startswith("Received"))})
    t0, res = time.time(), {"way": way, "model": model, "k": k}
    try:
        for aid in [a["id"] for a in A]:
            a = r.A[aid]; key = f"{aid}.0"; used = {x: r.R[x]["v"] for x in r.needs(key)}; j = flow.Job(r, a, 0, "", used, {}, 1); j.asks_left = j.questions_left = 0; s = r.S[key]; s.update(state="working", job=j.id, t0=None, credits=0); r.jobs[key] = j
            with safe.working_for(j): out = m(j)
            r.jobs.pop(key, None); s["state"] = "done"
            for g in j.gives:
                if out.get(g):
                    c = out[g]
                    if g == "fx_log" and way == "words": c = {**c, "text": re.sub(r" x\d+-\d+ y\d+-\d+", "", c["text"])}
                    r.store(g, c)
            r.R["fx_log"]["state"] = "ready"
        res.update(judged(r, full["text"]), credits=round(sum(r.S[k_]["credits"] for k_ in r.S)), seconds=round(time.time() - t0), talks=len(os.listdir(os.path.join(to, "flow", "asked"))))
    except Exception as e: res["error"] = f"{type(e).__name__}: {e}"[:300]
    m.shut()
    with guard, open(OUT, "a", encoding="utf-8") as h: h.write(json.dumps(res) + "\n")
    print(res, flush=True)
def judged(r, log):
    """the same judge for all: the true places, from the Animator's code"""
    get = lambda x: (r.load_content(x, r.R[x]["v"]) or {"text": ""})["text"]; W = S.WORD if hasattr(S, "WORD") else M.WORD; t = get("seconds"); Wd = [(w, int(n)) for w, n in M.WORD.findall(t)]; whole = int(re.search(r"(\d+) pictures", t)[1]); K = S.look(type("R", (), {"skill": {"agents": real["agents"]}})); L = S.read_log(log); X, bad = S.rows_json(get("effects")); boxes = []; miss = len(bad)
    for x in X:
        try:
            if x.get("do") in ("caption", "counter", "arrow"):
                b = S.fx_place(x, L)
                if b: boxes.append((int(x["from"]), int(x["to"]), b, "fx"))
                else: miss += 1
        except (KeyError, TypeError, ValueError): miss += 1
    Q, wrong = S.subs_of(get("subs"), Wd, whole); subs = [(s["a"], s["b"], S.sub_box(s, K), "sub") for s in Q]; hit, hard = set(), set()
    for a, b, box, who in boxes + subs:
        O = [q for q in L if S.must_be_free(q)] + ([{"a": p, "b": q, "box": c, "name": "caption", "main": False} for p, q, c, _ in boxes] if who == "sub" else [])
        for q in O:
            if q["a"] <= b and q["b"] >= a and S.cross(box, q["box"]) > (.25 if q["main"] else .12) * max(1, min(S.area(box), S.area(q["box"]))): hit |= set(range(max(a, q["a"]), min(b, q["b"]) + 1)); S.steps_aside(q) and hard.update(range(max(a, q["a"]), min(b, q["b"]) + 1))
    return {"covered": len(hit), "hard": len(hard), "lost": len(Wd) - sum(s["n"] for s in Q), "off": round(sum(s["y"] != K["sub_y"] for s in Q) / max(1, len(Q)), 3), "effects": len(X), "unusable": miss}
if times == 0:                                                                # every run that still lies there, judged once more by the judge as it is now
    N = [json.loads(l) for l in open(OUT, encoding="utf-8")]
    for x in N:
        to = os.path.join(BOX, "logs", f"{x['way']} {x['model']} {x['k']}"); x.pop("hard", None)
        if x.get("error") or not os.path.isfile(os.path.join(to, "flow.json")): continue
        st = json.load(open(os.path.join(to, "flow.json"), encoding="utf-8")); rs = st["run"]["resources"]; F = lambda g: max((int(f[1:-5]) for f in os.listdir(os.path.join(to, "flow", g))), default=0) if os.path.isdir(os.path.join(to, "flow", g)) else 0
        class RR: R = {g: {"v": F(g)} for g in ("effects", "subs", "seconds")}; load_content = staticmethod(lambda g, v, to=to: json.load(open(os.path.join(to, "flow", g, f"v{v}.json"), encoding="utf-8")) if v else None)
        q = judged(RR, json.load(open(os.path.join(src, "flow", "anim_log", f"v{rs['anim_log']['v']}.json"), encoding="utf-8"))["text"]); x["now"] = q
    last = {}
    for x in N:
        if x.get("now"): last[(x["way"], x["model"], x["k"])] = x["now"]
    import statistics as ST
    print("| Way | Model | Runs | Letters, faces, small things covered, in pictures (middle; worst) | Large things too | Off the row |"); [print(f"| {w} | {m} | {len(L)} | {ST.median(q['hard'] for q in L):.0f}; {max(q['hard'] for q in L)} | {ST.median(q['covered'] for q in L):.0f} | {ST.mean(q['off'] for q in L) * 100:.0f}% |") for m in ("sonnet", "haiku") for w in WAYS for L in [[v for k, v in last.items() if k[0] == w and k[1] == m]] if L]; sys.exit()
J = [(w, m, k) for k in range(times) for m in models for w in ways]; q = iter(J); lock = threading.Lock()
def hand():
    while True:
        with lock: j = next(q, None)
        if not j: return
        one(*j)
TH = [threading.Thread(target=hand) for _ in range(6)]; [t.start() for t in TH]; [t.join() for t in TH]; table()
