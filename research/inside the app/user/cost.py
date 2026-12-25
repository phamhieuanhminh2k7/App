# WHAT DOES ONE CHANGE SAVE? One agent's job of video 3 done once more in the engine, from the very same inputs as in the real run, on a copy (the owner, 25 December: "optimizations in cost for 1 min of video").
#   python "research/inside the app/user/cost.py" <name of the try> <job> [key=value ...]      -> a line in "cost results.jsonl"; the copy stays in cache/inside the app/cost/<name>
#   jobs: first   the Animator's first write of all shots      repair   its second correction (shots of video 3 the checker sent back)
#   keys: effort=low|medium   model=sonnet|haiku   trim=0 (everything is read again, as before)   film=1 (stills of what changed, and the Stills checker looks)   block=building|steady (lead 3's small workers)
import json, os, re, shutil, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); BOX = os.path.join(APP, "cache", "inside the app", "cost"); os.makedirs(BOX, exist_ok=True); sys.stdout.reconfigure(encoding="utf-8")
os.environ.update(APP_NOTE=os.path.join(BOX, "app.json"), LEARN_WAIT="999999", FLOW_AT_ONCE="2"); os.environ.pop("FLOW_STAND_IN", None); sys.path.insert(0, os.path.join(APP, "engine"))
import flow, flow_skill as FS, flow_work, flow_tools as T, flow_tools_mc as M, flow_tools_short as S, crew, safe
name, do = sys.argv[1:3]; O = dict(x.split("=", 1) for x in sys.argv[3:]); U = os.path.join(APP, "cache", "inside the app", "user"); src = os.path.join(U, "projects", O.get("video", "buckets_are_the_strongest_item")); D = json.load(open(os.path.join(src, "flow.json"), encoding="utf-8")); real = json.load(open(os.path.join(U, "skills", D["skill"] + ".flow"), encoding="utf-8")); calls = []
class Host:
    address = key = ""; program = staticmethod(__import__("chat").program)
    def show(self, run): return None
    def worker(self, who, a, heard):
        w = crew.Worker(who, a, ("", ""), Host.program(), heard); ask = w.ask
        def f(text, pics=()): t0 = time.time(); r = ask(text, pics); calls.append({"model": a["model"], "effort": a.get("effort"), "pictures": len(pics), "s": round(time.time() - t0), "thought": getattr(w, "thought", None), "answer_letters": len(r), "worth": w.worth, **w.use}); return r
        w.ask = f; return w
if do == "refilm":                                                             # the same code of an earlier try filmed again (the kit changed), and the Stills checker looks: no Animator
    to = os.path.join(BOX, name); slot = json.load(open(os.path.join(M.HOME, "out", "plots.json"), encoding="utf-8")).get(os.path.normcase(os.path.abspath(src))); M.slot_of = lambda job: slot; m = flow_work.Maker(Host()); r = flow.FlowRun(to, m, name="cost/" + name); res = {"name": name, "job": do, **O}
    def job(aid):
        a = r.A[aid]; key = f"{aid}.0"; j = flow.Job(r, a, 0, "", {x: r.R[x]["v"] for x in r.needs(key)}, {"before": {}}, 1); j.asks_left = j.questions_left = 0; s = r.S[key]; s.update(state="working", job=j.id, t0=None, credits=0); r.jobs[key] = j
        with safe.working_for(j): out = m(j)
        r.jobs.pop(key, None); s["state"] = "done"; [r.store(g, out[g]) for g in j.gives if out.get(g)]; return out, s["credits"]
    r.R["still_check"]["v"] = 0; job("still"); o, c = job("checker"); res.update(checker=round(c), found=[x["problem"][:160] for x in o.get("issues") or []]); m.shut(); open(os.path.join(HERE, "cost results.jsonl"), "a", encoding="utf-8").write(json.dumps(res) + "\n"); print(json.dumps(res, indent=0)); sys.exit()
to = os.path.join(BOX, name); shutil.rmtree(to, ignore_errors=True); shutil.copytree(os.path.join(src, "flow"), os.path.join(to, "flow"), ignore=lambda d, F: [f for f in F if os.path.basename(d) == "mc" and f in (("cut", "moments") if do == "after" else ("final", "cut", "moments"))] + (["asked"] if os.path.basename(d) == "flow" else [])); shutil.copyfile(os.path.join(src, "project.json"), os.path.join(to, "project.json"))
if O.get("stills"): [shutil.copyfile(os.path.join(BOX, O["stills"], "flow", "mc", "stills", f), os.path.join(to, "flow", "mc", "stills", f)) for f in os.listdir(os.path.join(BOX, O["stills"], "flow", "mc", "stills"))]
A = {a["id"]: a for a in real["agents"]}; an = A["animator"]; an.update(effort=O.get("effort", an.get("effort")), model=O.get("model", an["model"]))
if O.get("think"): an["think"] = int(O["think"])
if O.get("mender"): an["mender"] = O["mender"]
if O.get("cheffort"): A["checker"]["effort"] = O["cheffort"]
if O.get("block"): import block_design, block_jobs; an["steps"][0]["block"] = block_design.block_for(block_jobs.JOBS["minecraft shots"], O["block"])
if O.get("trim") == "0": T.TRIM.clear()
skill = "c " + name; f = FS.path(skill); os.path.isfile(f) and os.remove(f); FS.new(skill, {"resources": real["resources"], "agents": real["agents"]}); FS.apply(skill, None, [{"op": "shape", "to": "upright"}]); slot = json.load(open(os.path.join(M.HOME, "out", "plots.json"), encoding="utf-8")).get(os.path.normcase(os.path.abspath(src))); M.slot_of = lambda job: slot
V = {k: r["v"] for k, r in D["run"]["resources"].items()}; ask = open(os.path.join(src, "flow", "asked", O.get("asked", "animator.0 005 adjust.txt")), encoding="utf-8").read(); st = json.loads(json.dumps(D)); st.update(skill=skill, branch="main", testing=[skill, "x"]); st["run"].update(requests=[], hold=None, notes=[], questions=[], went_back=[], sent={}); W = {"first": {}, "repair": {"shots": int(O.get("shots", 2)), "anim_log": int(O.get("shots", 2))}, "after": {}}[do]
for k, v in W.items(): st["run"]["resources"][k]["v"] = v
safe.write_json(os.path.join(to, "flow.json"), st); m = flow_work.Maker(Host()); r = flow.FlowRun(to, m, name="cost/" + name); t0 = time.time()
def job(aid, step=0, mode="", pend=None, before=None):
    a = r.A[aid]; key = f"{aid}.{step}"; used = {x: r.R[x]["v"] for x in r.needs(key)}; j = flow.Job(r, a, step, mode, used, {**(pend or {}), "before": before if before is not None else dict(used)}, 1); j.asks_left = j.questions_left = 0; s = r.S[key]; s.update(state="working", job=j.id, t0=None, credits=0); r.jobs[key] = j
    with safe.working_for(j): out = m(j)
    r.jobs.pop(key, None); s["state"] = "done"; [r.store(g, out[g]) for g in j.gives if out.get(g)]; return out, s["credits"], j
if do == "after":                                                              # what comes behind the Animator, on the finished shots of video 3: Effects, Subtitles, Music, the final reviewer with its watchers
    each = {}
    for aid, step in (("still", 0), ("fx_maker", 0), ("subtitles", 0), ("music_chooser", 0), ("reviewer", 0), ("strips", 0), ("watchers", 0), ("reviewer", 1)):
        if O.get("only") and aid not in O["only"].split(","): continue
        n0 = len(calls); o, c, _ = job(aid, step, "", {}, {}); each[f"{aid}.{step}"] = {"credits": round(c, 1), "calls": len(calls) - n0, "in": sum(x["new"] + x["read"] for x in calls[n0:]), "out": sum(x["out"] for x in calls[n0:])}
        print(aid, step, each[f"{aid}.{step}"], flush=True)
        if o.get("issues"): each[f"{aid}.{step}"]["found"] = [f"{x.get('agent')}: {x['problem'][:140]}" for x in o["issues"]]
    get = lambda g: (r.load_content(g, r.R[g]["v"]) or {}).get("text", ""); res = {"name": name, "job": do, **O, "credits": round(sum(x["credits"] for x in each.values())), "each": each, "effects": get("fx_log")[:1500], "verdict": get("verdict")[:500]}
    m.shut(); open(os.path.join(HERE, "cost results.jsonl"), "a", encoding="utf-8").write(json.dumps(res) + "\n"); print(json.dumps(res, indent=0)[:6000]); sys.exit()
P = [{"problem": l[2:].strip()} for l in re.search(r"A REVIEWER SENT YOUR WORK BACK.*?\n(.*?)\n\n", ask, re.S)[1].splitlines() if l.startswith("- ")] if do == "repair" else []
P = P[:int(O["few"])] if O.get("few") else P
for p in P:
    if (q := re.match(r"at ([\d.]+) s: (.*)", p["problem"])): p.update(at=float(q[1]), problem=q[2])
if do == "first": real_old = {g: r.R[g]["v"] for g in ("shots", "anim_log")}; [r.R[g].update(v=0) for g in ("shots", "anim_log")]; [shutil.rmtree(os.path.join(to, "flow", g)) for g in ("shots", "anim_log")]
out, c, j = job("animator", 0, "adjust" if do == "repair" else "", {"problems": P} if P else {}, None if do == "repair" else {}); left = S.ms_anim(types := type("J", (), {"run": r, "used": j.used, "mode": "", "read": j.read, "agent": j.agent, "step": j.step})(), {g: r.load_content(g, r.R[g]["v"])["text"] for g in ("shots", "anim_log")})
res = {"name": name, "job": do, **O, "credits": round(c), "calls": len(calls), "in": sum(x["new"] + x["read"] for x in calls), "out": sum(x["out"] for x in calls), "seconds": round(time.time() - t0), "code_faults_left": len(left), "faults": left, "each": list(calls)}
if O.get("film"):
    was = set(os.listdir(os.path.join(to, "flow", "mc", "stills"))); job("still"); new = [f for f in (r.load_content("stills", r.R["stills"]["v"])["files"]) if os.path.basename(f) not in was]; res["stills"] = len(new); c0 = r.load_content("stills", r.R["stills"]["v"]); r.store("stills", {**c0, "files": new}); o, c2, _ = job("checker", 0, "", {}, {}); res.update(checker=round(c2), found=[x["problem"][:160] for x in o.get("issues") or []])
m.shut(); open(os.path.join(HERE, "cost results.jsonl"), "a", encoding="utf-8").write(json.dumps(res) + "\n"); print(json.dumps({k: v for k, v in res.items()}, indent=0)[:3500])
