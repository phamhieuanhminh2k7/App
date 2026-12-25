# MANY WAYS OF THE SAME CHEAP JOB, side by side, through the engine (flow_grow.cheap on the finished videos of a road), each with the store exactly as it was before that video. PAID.
#   python "research/inside the app/cheaper/variants.py" <road> <set> <times> <videos, e.g. 3,5,8> [steps, e.g. writer.0,planner.0] [at once]
# Every run is a line of runs/variants <road>.jsonl: variant, step, video, near, score, what the stand-in user (Opus, with the hidden taste) says of it, credits by model, seconds.
import os, sys, json, time, types, threading, queue
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); os.chdir(APP); sys.stdout.reconfigure(encoding="utf-8"); sys.path.insert(0, HERE)
ROAD, SETS, TIMES, VIDEOS = sys.argv[1], sys.argv[2].split(","), int(sys.argv[3]), [int(x) for x in sys.argv[4].split(",")]; STEPS = sys.argv[5].split(",") if len(sys.argv) > 5 else ["writer.0", "planner.0", "subtitler.0"]; ATONCE = int(sys.argv[6]) if len(sys.argv) > 6 else 5
T = os.path.join(APP, "cache", "cheaper", ROAD); os.environ.pop("FLOW_STAND_IN", None); os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), APP_NOTE=os.path.join(T, "bench", "app.json"), CLAUDE_CODE_DISABLE_AUTO_MEMORY="1"); os.makedirs(os.path.join(T, "bench"), exist_ok=True)
import kind as K, flow, flow_work as FW, flow_app, flow_skill as FS, flow_grow as G
FW.ROOM = threading.Semaphore(ATONCE)
BASE = {"habits": False, "split": "two", "checker": True, "above": "never", "shown": 3, "shows": "both"}
ALL = {  # how the Haiku workers are divided
    "split": {"one": {"split": "one", "checker": False}, "two": {"split": "two", "checker": False}, "four": {"split": "four", "checker": False}, "outline": {"split": "outline", "checker": False}, "one+checker": {"split": "one"}, "two+checker": {}},
    # what the Sonnet above does
    "above": {"never": {}, "look": {"above": "look"}, "table": {"above": "table"}, "hand": {"above": "hand"}, "brief": {"above": "brief"},
              "look, no thinking": {"above": "look", "thinks": False}, "table, no thinking": {"above": "table", "thinks": False}, "hand, no thinking": {"above": "hand", "thinks": False}, "brief, no thinking": {"above": "brief", "thinks": False}},
    # what of the store a worker reads
    "store": {"nothing": {"shown": 0, "shows": "works"}, "rules only": {"shows": "rules"}, "works only": {"shows": "works"}, "rules, 1 work": {"shown": 1}, "rules, 3 works": {}, "rules, all works": {"shown": 8}},
    # what code holds: rules that got a check afterwards, the numbers in which his videos are alike
    "code": {"checks": {"recheck": True}, "habits": {"habits": True}, "checks+habits": {"recheck": True, "habits": True}, "checks+habits, one": {"recheck": True, "habits": True, "split": "one", "checker": False}, "checks+habits, two, no checker": {"recheck": True, "habits": True, "checker": False},
             "checks+habits, look": {"recheck": True, "habits": True, "above": "look"}, "checks+habits, table": {"recheck": True, "habits": True, "above": "table"}, "checks+habits, hand": {"recheck": True, "habits": True, "above": "hand"}, "checks+habits, look, no thinking": {"recheck": True, "habits": True, "above": "look", "thinks": False}, "sonnet, checks+habits": {"sonnet": True, "recheck": True, "habits": True}},
    # the measure: the agent's own Sonnet with nothing, and with the store
    "sonnet": {"sonnet, no store": {"sonnet": True, "shown": 0, "shows": "works"}, "sonnet, store": {"sonnet": True}, "sonnet, all works": {"sonnet": True, "shown": 8}, "sonnet, rules only": {"sonnet": True, "shows": "rules"}}}
extra = os.path.join(HERE, "more variants.json"); ALL.update(json.load(open(extra, encoding="utf-8")) if os.path.isfile(extra) else {})
app_ = types.SimpleNamespace(show=None, change=threading.RLock(), address="http://127.0.0.1:9", key="none", tell=lambda o: None, settings=None); F = flow_app.Flows(app_); F.show = lambda run: None
rep = json.load(open(os.path.join(HERE, "runs", ROAD + ".json"), encoding="utf-8")); LOG = os.path.join(HERE, "runs", f"variants {ROAD}.jsonl"); guard = threading.Lock()
def book(n, k):
    """the store before video n"""
    d = json.load(open(os.path.join(T, "book", f"after {n - 1}.flow"), encoding="utf-8")); return G.mine(d, k), d
RUNS, BOOKS = {}, {}; one_book = threading.Lock()
def rechecked(j, m, b, k, n, final):
    with one_book:
        if (k, n) not in BOOKS: c = json.loads(json.dumps(b)); G.give_checks(j, m, c["rules"], final); BOOKS[(k, n)] = c; print("rules", k, n, [(r["text"], r.get("check")) for r in c["rules"]], flush=True)
    j.paid_by.clear(); return BOOKS[(k, n)]
def opened(n):
    with guard:
        if n not in RUNS: v = next(x for x in F.videos() if x["title"] == rep["videos"][n - 1]["title"]); RUNS[n] = F.run(v["name"])
        return RUNS[n]
GIVES = {"writer.0": "script", "planner.0": "plan", "subtitler.0": "subs"}
def user(run, m, k, out):
    """the stand-in user on this one thing, beside the approved others -> his notes"""
    j = G.quiet(G.base(run, k, threading.Event()), True); j.key = f"{k}~user"; now = {i: run.load_content(i, run.R[i]["v"])["text"] for i in ("script", "plan", "subs")}; now[GIVES[k]] = out; L = ["script", "plan", "subs"][:["script", "plan", "subs"].index(GIVES[k]) + 1]
    a = G.ask(j, m, "opus", K.USER, "\n\n".join(f"{i.upper()}\n{now[i]}" for i in L) + f"\n\nOnly the {GIVES[k]} is new; the rest he has accepted. Notes only on the {GIVES[k]}.", "user", "stand-in", effort="medium"); return [l for l in a.splitlines() if l.lower().lstrip("- ").startswith(GIVES[k]) and "|" in l], j.paid_by
def one(name, S, k, n, i):
    run = opened(n); m = FW.Maker(F); b, d = book(n, k); j = G.quiet(G.base(run, k, threading.Event()), True); j.set = {**BASE, **S}; j.book = b; t0 = time.time(); g = GIVES[k]; final = run.load_content(g, run.R[g]["v"])["text"]
    if S.get("recheck"): b = j.book = rechecked(j, m, b, k, n, b["works"][-1]["out"]); t0 = time.time()
    if S.get("sonnet"):
        w = m.worker(j, [], prompt=FW.system(j.agent, run.d["skill"], FW.notes_here(run)))
        try: out = FW.parse(j, m.talk(j, w, FW.message(j, None, [])[0]))
        finally: w.close(); G.line(j, "second sonnet", "sonnet", name, w, time.time() - t0, True)
        x = {"out": out, "stages": [], "left": G.by_rules(b.get("rules") or [], out), "caught": None}
    else: x = G.cheap(j, m, b, {**G.settings(d), **j.set}, True)
    secs = round(time.time() - t0, 1); u = x["out"][g]; N, paid = user(run, m, k, u); s = lambda t: K.score(**{**({"script": run.load_content("script", run.R["script"]["v"])["text"]} if g != "script" else {}), g: t}); keep = lambda z: {q: v for q, v in z.items() if q[0].isdigit() and (g != "script") == (int(q.split()[0]) > 5) or not q[0].isdigit()}
    prev = [w["feel"] for w in b.get("works") or []]
    return {"variant": name, "step": k, "video": n, "run": i, "near": G.mean(G.compare(final, u).values()), "score": G.mean(keep(s(u)).values()), "likes": keep(s(u)), "feel": G.steady(G.feel(u), prev), "accept": not N, "notes": N, "credits": round(sum(G.C.credits(v, y) for y, v in j.paid_by.items()), 2), "by": {y: G.C.credits(v, y) for y, v in j.paid_by.items()}, "user credits": round(sum(G.C.credits(v, y) for y, v in paid.items()), 2), "seconds": secs, "caught": x["caught"], "stages": [[w, G.mean(G.compare(final, o[g]).values()), G.mean(keep(s(o[g])).values())] for w, o in x["stages"]], "left": x["left"][:4], "out": u}
Qu = queue.Queue(); have = {(x["variant"], x["step"], x["video"], x["run"]) for x in map(json.loads, open(LOG, encoding="utf-8"))} if os.path.isfile(LOG) else set()
for i in range(1, TIMES + 1):
    for z in SETS:
        for name, S in ALL[z].items():
            for n in VIDEOS:
                for k in STEPS: (name, k, n, i) in have or Qu.put((name, S, k, n, i))
print(Qu.qsize(), "runs", flush=True)
def go():
    while True:
        try: a = Qu.get_nowait()
        except queue.Empty: return
        K.room(76)
        try: x = one(*a)
        except Exception as e:
            print("broke", a[0], a[2:], repr(e)[:200], flush=True)
            if isinstance(e, G.safe.LimitReached): return
            continue
        with guard, open(LOG, "a", encoding="utf-8", newline="\n") as h: h.write(json.dumps(x, ensure_ascii=False) + "\n")
TH = [threading.Thread(target=go, daemon=True) for _ in range(ATONCE)]; [t.start() for t in TH]; [t.join() for t in TH]
def table():
    L = [json.loads(l) for l in open(LOG, encoding="utf-8")]; print("variant | step | runs | accepted | notes | score | near | feel | credits | of it Sonnet | seconds")
    for k in STEPS:
        for name in dict.fromkeys(x["variant"] for x in L):
            X = [x for x in L if x["variant"] == name and x["step"] == k]; a = lambda f: G.mean([f(x) for x in X])
            if X: print(" | ".join(map(str, [name, k, len(X), f"{sum(x['accept'] for x in X)}/{len(X)}", a(lambda x: len(x["notes"])), a(lambda x: x["score"]), a(lambda x: x["near"]), a(lambda x: x["feel"]), a(lambda x: x["credits"]), a(lambda x: x["by"].get("sonnet", 0)), a(lambda x: x["seconds"])])))
table()
