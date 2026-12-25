# On the copy that mc_shadow.py left (video 3 of lead 1): the same judge on Sonnet's own work, and the cheap way with a Sonnet above that READS the work. One call after the other. PAID.
#   python "research/inside the app/cheaper/mc_again.py" <agent> <variants by comma: sonnet, table, look, stripped (the first version by a Sonnet without tools and thinking, numbers by code)>     -> a line each in runs/mc video 3.jsonl
import os, sys, json, threading, types, time
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); os.chdir(APP); sys.stdout.reconfigure(encoding="utf-8"); T = os.path.join(APP, "cache", "cheaper", "mc planner")
os.environ.pop("FLOW_STAND_IN", None); os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), APP_NOTE=os.path.join(T, "state", "again.json"), CLAUDE_CODE_DISABLE_AUTO_MEMORY="1"); sys.path[:0] = [os.path.join(APP, "engine"), os.path.join(APP, "tools")]
import flow_app, flow_work as FW, flow_grow as G, flow_tools as TT
app_ = types.SimpleNamespace(show=None, change=threading.RLock(), address="http://127.0.0.1:9", key="none", tell=lambda o: None, settings=None, phone=None); F = flow_app.Flows(app_); F.moves = lambda d, o: None
r = F.run("projects/buckets_are_the_strongest_item"); k = sys.argv[1] + ".0"; d = G.skill(r); b = json.loads(json.dumps(G.mine(d, k))); b["works"] = [w for w in b["works"] if w["video"] != r.name]; b["rules"] = [x for x in b["rules"] if x["from"] != [r.name]]; m = FW.Maker(F)
g = r.step(k)["gives"]; mine = {x: r.load_content(x, r.R[x]["v"])["text"] for x in g}
for way in sys.argv[2].split(","):
    j = G.quiet(G.base(r, k, threading.Event()), True); j.book = b; t0 = time.time()
    if way == "sonnet": out, x = {y: r.load_content(y, 1)["text"] for y in g}, {}
    else: x = G.cheap(j, m, b, {**G.settings(d), **({"maker": "sonnet", "above": "never"} if way == "stripped" else {"above": way})}, True); out = TT.finishing(j, dict(x["out"]))
    price = {y: G.C.credits(v, y) for y, v in j.paid_by.items()}; secs = round(time.time() - t0); left = TT.check(j, out); q = G.quiet(G.base(r, k, threading.Event()), True); q.key = f"{k}~judge"; J = G.judged(q, m, b, {way: out}, [])
    y = {"agent": k, "way": way, "credits": round(sum(price.values()), 1), "by": price, "seconds": secs, "his checks find": left, "manager named": x.get("caught"), "judge": J.get(way), "near": G.mean([v for t in g for v in G.compare(mine[t], out[t]).values()]), "out": out}
    open(os.path.join(HERE, "runs", "mc video 3.jsonl"), "a", encoding="utf-8", newline="\n").write(json.dumps(y, ensure_ascii=False) + "\n"); print(json.dumps({z: v for z, v in y.items() if z != "out"}, ensure_ascii=False, indent=1), flush=True)
