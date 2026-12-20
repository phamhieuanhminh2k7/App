# The one general runner of skills (contract: skills/README.md): a skill file + a new input -> a video. No Python per skill.
#   python tools/skill_run.py <name> --text "what happens" [--file <path>]... [--title "..."] [--go] [--edl <edit list.json>] [--against <flagship.mp4>] [--judges sonnet,opus] [--no-render]
# Steps: the edit list by the model the skill names (code checks it, one retry) -> code finds things on screen (find rules) -> code expands the
# pieces -> the calls go through the crew runner as a plan (`calls`, `who: "code"`) into a new video of the app (FORMAT_APP) -> render ->
# checks by code -> with --against: the blind pair judge; what needs the owner goes to queue.json. Without --go: the plan and the cost only.
import os, sys, re, json, time, shutil, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [os.path.join(APP, "engine"), HERE]
sys.stdout.reconfigure(encoding="utf-8")
import skills as S, formats as F, safe, credits as C, skill_sound as SS
from skill_create import write_beats, clip_of, heavy_lock, heavy_free

def plan_for(title, calls, total, beats, media, who):
    """one part, its calls sent by code through the crew runner: nothing promised, no model paid to pass them on"""
    return {"title": title, "by": who, "media": media, "parts": [{"id": "p1", "a": 0, "b": round(total, 2), "branch": "footage", "beats": [[round(t, 2), k] for t, k in beats][:60], "brief": {"footage": "exact calls (code)"}}],
            "between": {}, "promise": False, "calls": {"p1.footage": [{"do": "remove", "items": "todo_p1"}] + calls, "p1.text_over": [{"do": "show", "what": "styles"}], "sound": [{"do": "show", "what": "styles"}]},
            "who": {"p1.footage": "code", "p1.text_over": "code", "sound": "code"}, "level": {"footage": "L1"},
            "check": False, "review": False, "layers": [], "sound": "exact calls (code)", "notes": "The skill's calls, made by code."}
class Stopped(Exception): pass
def go(name, text, files, title, edl_file=None, against=None, judges=("sonnet", "opus"), render=True, resume=None):
    from format_lib import tool, post, get, plan_now, book
    name = S._slug(name); d = S.show(name)
    rid = S._ex(resume) if resume else time.strftime("%m%d_%H%M%S"); out = f"runs/{rid}"; t0 = time.time()
    lock = safe.Lock(S.RUN_LOCK, f"skill {name} run {rid}")
    if not lock.take(): print(json.dumps({"skill": name, "state": "busy", "busy": S.busy()}, ensure_ascii=False), flush=True); return {"state": "busy", "busy": S.busy()}
    old = safe.read_json(F.home(name, out, "run.json")) if resume else None
    if resume and not old: lock.free(); raise SystemExit(f"there is no run {rid} of {name} to go on with")
    res = old or {"id": rid, "skill": name, "file": S._file_of(name), "version": d.get("version"), "title": title, "state": "working", "steps": {}, "worth": 0.0, "cost": {}}
    res.update(state="working", pid=os.getpid(), note=""); cost = res.setdefault("cost", {})
    if SS.part(d).get("provides"):                                      # what the skill's pieces name, from its own resources (fetched or given)
        if SS.needs(d, name) and not (old or {}).get("steps", {}).get("sound"): res.setdefault("steps", {})["fetch"] = {"fetched": SS.fetch_missing(d, name)}
        have = {os.path.splitext(os.path.basename(f))[0] for f in files}
        files = [f for f in files if os.path.splitext(os.path.basename(f))[0] not in (SS.part(d).get("provides") or {})] + SS.provided_files(d, name, F.home(name, out, "provided"))
    plan_ = S.run(name, {"text": text, "files": files, "title": title})["plan"]; est = res.setdefault("estimate", plan_["estimate"])
    if not against and plan_.get("against"): against = plan_["against"]; res["against"] = against      # the recording of a kept first video: compared with it (its judging is in the plan already)
    elif against: jl, jh, _ = S.price("judge_pair", None, 2 * len(judges)); est["high"] = round(est["high"] + jh, 3); est["low"] = round(est["low"] + jl, 3)
    S.budget_set(est["high"], sum(cost.values()), res.get("cap"))
    def tell(**k):
        res.update(k); res["worth"] = round(sum(cost.values()), 4); res["worth_credits"] = C.credits(res["worth"]); res["seconds"] = round(time.time() - t0); F.write(name, f"{out}/run.json", res); print(json.dumps(res, ensure_ascii=False), flush=True)
    def stop_asked():
        f = F.home(name, out, "stop.json")
        if os.path.isfile(f):
            try: os.remove(f)
            except OSError: pass
            return True
        return False
    def done(step): return step in res["steps"] and res["steps"][step].get("done")
    try:
        if d.get("state") in ("learning", "rules"):
            tell(state="not built", note="This skill is still learning: the chat's Claude makes this video by its style and rules (skills.brief)."); return res
        tell()
        if not done("write"):
            inp = S.inputs_of(d, files); F.write(name, f"{out}/input.json", {"text": text, **inp})
            if edl_file: edl = json.load(open(edl_file, encoding="utf-8")); bad = S.check(d, edl)
            else:
                who = (d.get("writer") or {}).get("who", "opus"); b0 = S.BUDGET["spent"]
                edl, w, bad = write_beats(d, text, inp, who, f"skill {name} run {rid}: edit list"); cost["write"] = round(S.BUDGET["spent"] - b0, 4) or w
            F.write(name, f"{out}/edl_written.json", edl); res["steps"]["write"] = {"problems": bad, "done": True}; tell()
            if bad: S.gap(name, f"run {rid}: the edit list still has problems after one retry: {'; '.join(bad[:3])}")
        inp = safe.read_json(F.home(name, out, "input.json")) or S.inputs_of(d, files); inp.pop("text", None)
        if stop_asked(): raise Stopped()
        if not done("find"):
            edl = safe.read_json(F.home(name, out, "edl_written.json"))
            with safe.heavy(f"skill_run {name}"): edl, found, missed = S.find_slots(d, edl, inp)
            F.write(name, f"{out}/edl.json", edl); res["steps"]["find"] = {"found": found, "missed": missed, "done": True}; tell()
        edl = safe.read_json(F.home(name, out, "edl.json"))
        if stop_asked(): raise Stopped()
        snd = SS.part(d); has_sound = bool(snd.get("voice") or snd.get("music") or snd.get("effects")); vres = None
        if has_sound and not done("sound"):                       # the sound: what the resources lack is fetched, the voice file written, the voices made and measured
            fetched = SS.fetch_missing(d, name) if SS.needs(d, name) else []
            cost["fetch"] = round(sum((x.get("credits") or 0) for x in fetched) / C.PER_DOLLAR, 4)
            b0 = S.BUDGET["spent"]; vres = SS.make_voice(d, name, edl, F.home(name, out, "voice"), video_key=f"{name} run {rid}") if snd.get("voice") else None
            if vres:
                cost["voice_writer"] = round(S.BUDGET["spent"] - b0, 4) or vres["dollars_writer"]; cost["voice"] = round(vres["made"].get("dollars", 0), 6)
                F.write(name, f"{out}/voice.json", vres)
                if vres["made"]["state"] != "done":
                    res["steps"]["sound"] = {"fetched": fetched, "voice": vres["made"]["state"], "done": False}
                    tell(state="waiting" if vres["made"]["state"] in ("daily_limit", "no_network") else "over" if vres["made"]["state"] == "over" else "failed",
                         note=f"{vres['made']['words']}: {vres['made'].get('detail', '')}. What was made is kept; Go on makes the rest (nothing is paid twice).", until=vres["made"].get("until")); return res
                edl = SS.retime(d, edl, vres); F.write(name, f"{out}/edl.json", edl)
            res["steps"]["sound"] = {"fetched": fetched, "voice": (vres or {}).get("made", {}).get("state"), "voice_chars": (vres or {}).get("made", {}).get("chars", 0),
                                     "voice_problems": (vres or {}).get("problems"), "done": True}; tell()
        if has_sound and vres is None: vres = safe.read_json(F.home(name, out, "voice.json"))
        calls = S.expand(d, edl, inp, {S._name(f) for f in inp["files"]}); TD, total = S.times(d, edl); F.write(name, f"{out}/calls.json", calls)
        scalls, hits = [], []
        if has_sound:
            scalls, sfiles, snotes, hits = SS.calls(d, name, edl, TD, total, vres, f"{name} run {rid}"); scalls = S.gate(scalls, sfiles)
            F.write(name, f"{out}/sound_calls.json", {"calls": scalls, "notes": snotes, "hits": hits}); res["steps"].setdefault("sound", {})["notes"] = snotes
        if not done("build"):
            folder = re.search(r"lie in (.+?)\s*$", tool("videos", {"new": title, "shape": (d.get("video") or {}).get("shape", "short")}))[1]; plan_now(); res["video"] = folder
            S.use(folder, S._file_of(name) or name)
            plan = plan_for(title, calls, total, [(TD[k][0], b.get("kind")) for k, b in enumerate(edl.get("beats", []))], [], (d.get("writer") or {}).get("who", "opus"))
            if scalls: plan["calls"]["sound"] = scalls
            F.write(name, f"{out}/plan.json", plan)
            r = post("/crew", {"do": "start", "plan": plan})
            if not r.get("ok"): tell(state="failed", note=f"the crew refused: {str(r)[:400]}"); return res
            while (s := get("/crew")["run"])["state"] == "run":
                if stop_asked(): post("/crew", {"do": "stop"}); raise Stopped()
                time.sleep(3)
            time.sleep(2); s = get("/crew")["run"]; cost["crew"] = s.get("worth", 0.0); book(f"skill {name} run {rid}: crew", cost["crew"], kind="crew"); S.measured_cost("crew", "any", cost["crew"])
            res["steps"]["build"] = {"state": s["state"], "done": s["state"] != "stopped", "jobs": [{"id": j["id"], "model": j.get("model"), "state": j["state"], "worth": j.get("worth"), **({"why": str(j.get("report") or "")[:300]} if j["state"] == "failed" else {})} for j in s.get("jobs", [])]}; tell()
            if s["state"] == "stopped": raise Stopped()
        folder = res["video"]
        P = json.load(open(os.path.join(folder, "project.json"), encoding="utf-8")); shots = len(next(t["items"] for t in P["tracks"] if t["id"] == "picture"))
        want = sum(1 for c in calls if c.get("do") == "add" and c.get("to") == "picture")
        failed = [j["id"] for j in (res["steps"].get("build") or {}).get("jobs", []) if j.get("state") == "failed"]      # a job whose calls were refused is not a finished video
        res["steps"]["check"] = {"length": [round(F.tnum(P.get("end")), 2), total], "shots": [shots, want], "failed_jobs": failed, "ok": abs(F.tnum(P.get("end")) - total) < 0.5 and shots == want and not failed, "done": True}; tell()
        if stop_asked(): raise Stopped()
        if render and not res.get("video_file"):
            from format_pair import render as rend
            try: res["video_file"] = rend(folder, F.home(name, out, "video.mp4")).replace("\\", "/")
            except safe.DiskFull: raise
            except Exception as e: res["render_error"] = str(e)[:300]
            tell()
        if has_sound and res.get("video_file") and not done("sound_check"):     # nobody but the owner can hear: measured and read back; one repair round where the fix is a number
            with safe.heavy(f"skill_run {name} sound check"): rep = SS.after(d, name, os.path.join(folder, "project.json"), res["video_file"], vres, hits, ask=False)
            fixes = [c for c in rep["repairs"] if c.get("do") in ("set", "move")]
            if fixes:
                from format_lib import edit as do_edit
                said = do_edit(fixes, "sound check"); rep["repaired"] = {"calls": fixes, "answer": said[:600]}; kept = False
                try:                                              # measured before and after: the repair is kept only when it measures better
                    from format_pair import render as rend
                    v2 = rend(folder, F.home(name, out, "video_repaired.mp4")).replace("\\", "/")
                    with safe.heavy(f"skill_run {name} sound check"): rep2 = SS.after(d, name, os.path.join(folder, "project.json"), v2, vres, hits, ask=False)
                    rep["after_repair"] = {"measured": rep2["measured"], "faults": rep2["faults"], "lines": rep2["lines"]}
                    kept = SS.better(rep2, rep)
                    if kept: res["video_file"] = v2
                except Exception as e: rep["repair_error"] = str(e)[:300]
                if not kept: rep["repair_undone"] = do_edit([{"do": "undo", "steps": 1}], "sound check: the repair did not measure better")[:300]
                rep["repair_kept"] = kept
            for x in rep["listen"]:
                q = SS.R.ask_owner(name, x["question"], why="only ears can judge this; what was measured is in sound_check.json of the run", kind="listen", moments=[x["at"]], videos=[{"label": "A", "path": res["video_file"]}], choices=["fine", "notes"], ref=f"{out}/sound_check.json")
                x["queue"] = q.get("id")
            F.write(name, f"{out}/sound_check.json", rep); res["steps"]["sound_check"] = {"lines": rep["lines"], "faults": len(rep["faults"]), "listen": len(rep["listen"]), "done": True}; tell()
        if against and res.get("video_file") and not res["steps"]["check"]["ok"]: res["steps"]["judge"] = {"skipped": "the video was not built as planned: not judged"}
        elif against and res.get("video_file") and not done("judge"):
            if stop_asked(): raise Stopped()
            from format_pair import judge
            j = judge(against, res["video_file"], ("flagship", "skill"), name, judges, inp=text, crew="skill", rid=f"s{rid}"); cost["judge"] = j["worth"]
            res["steps"]["judge"] = {"verdict": j["verdict"], "per_judge": j["per_judge"], "to_human": j["to_human"], "why": j["why"], "id": j["id"], "done": True}
            if not j["to_human"] and j["verdict"] in ("a", "b", "tie"):                   # the agents settled it: the model jobs are proven (or not) on a whole video
                holds = j["verdict"] in ("b", "tie")
                def conf(x):
                    for jb in x.get("jobs") or []:
                        if jb.get("who") not in ("code", "find"): jb["confirmed"] = {"judge": f"judge/{j['id']}", "holds": holds, "when": F.now()}
                S.change(name, conf)
            if j["to_human"]: F.ask(name, "compare", "Which of the two is better?", [{"label": "A", "path": against}, {"label": "B", "path": res["video_file"]}], why=j["why"], ref=f"judge/{j['id']}", crew="B")
        d = S.show(name); wanted, place = S.trial_wants(name, d)
        if not against and res.get("video_file") and res["steps"]["check"]["ok"] and wanted and not res.get("queue"):     # the trial: the first 3 accepted videos of a new version go to the owner (a video not built as planned is none; one with notes does not use up a place)
            q = F.ask(name, "watch", "Watch this video made by the skill: accept it, or write what to change.", [{"label": "A", "path": res["video_file"]}], why=f"trial video {place} of {S.TRIAL} of version {d.get('version')}",
                      choices=["accept", "notes"], ref=f"{out}/run.json", version=d.get("version_built", d.get("version")), scope_question=True); res["queue"] = q["id"]
        wp = ((d.get("measured") or {}).get("jobs") or {}).get("beats", {}).get("price") or 0.0
        vw = round((cost["write"] if "write" in cost else wp) + cost.get("crew", 0), 4); res["video_worth"] = vw      # an edit list given again: its usual price is counted
        def meas(x):
            m = x.setdefault("measured", {}); runs = [r for r in (m.get("runs") or []) if r.get("id") != rid][-9:] + [{"id": rid, "worth": vw, "judge": (res["steps"].get("judge") or {}).get("verdict")}]
            m["runs"] = runs; m["now"] = {"price": round(sum(r["worth"] for r in runs) / len(runs), 3), "from": f"the last {len(runs)} video(s) made with this skill (judging not counted)"}
        S.change(name, meas)
        res["estimate"]["real"] = round(sum(cost.values()), 4)
        bad = [j for j in res["steps"]["build"].get("jobs", []) if j.get("state") == "failed"] if isinstance(res["steps"].get("build"), dict) else []
        ck = res["steps"]["check"]; why = "" if ck["ok"] else "Not built as planned (" + f"{ck['shots'][0]} of {ck['shots'][1]} shots, {ck['length'][0]} of {ck['length'][1]} s" + ")" + (": " + "; ".join(f"{j['id']}: {j.get('why') or 'failed'}" for j in bad) if bad else "") + ". It is not counted as a trial video; make it again."
        tell(state="done" if ck["ok"] else "done with problems", note=why); return res
    except Stopped: tell(state="stopped", note="Stopped. Go on makes it from the last finished step."); return res
    except safe.LimitReached as x: tell(state="limit", until=x.until(), until_at=x.at, note="The usage limit of your Claude plan is reached" + (f"; it resets at {x.until()}" if x.until() else "") + ". Go on then."); return res
    except S.OverBudget as x: tell(state="over", asks=f"It has cost more than planned: {x}", note=str(x), cap=round(sum(cost.values()) + est["high"], 2)); return res
    except Exception as e:
        try: tell(state="failed", note=f"{type(e).__name__}: {str(e)[:300]}")
        except OSError: print(json.dumps({"id": rid, "state": "failed", "note": str(e)[:300]}), flush=True)
        return res
    finally: lock.free()

# ---------- a skill whose file holds a WORKFLOW of agents: its stages run through the crew engine of the app, it stops for the owner and goes on ----------
WAIT_WORDS = {"approve": ["approved", "stop"], "record": ["done", "stop"], "look": ["accept", "notes"], "other": ["done", "stop"]}
def crew_stage(name, flow_id, given, title, video, res, tell, stop_asked, live_key):
    """one stage: its crew flow started in the app (FORMAT_APP), watched until it ends -> the crew's run (its jobs)"""
    from format_lib import post, get, tool, plan_now
    if video and not res.get("video"):
        folder = re.search(r"lie in (.+?)\s*$", tool("videos", {"new": title, "shape": "short"}))[1]; plan_now(); res["video"] = folder; S.use(folder, S._file_of(name) or name)
    elif video: tool("videos", {"open": os.path.basename(res["video"].rstrip("/\\"))}); plan_now()
    r = post("/crew", {"do": "start", "flow": flow_id, "title": title, **given})
    if not r.get("ok"): raise RuntimeError(f"the crew refused: {str(r.get('text') or r)[:400]}")
    rid = r["run"]["id"]
    while True:
        s = (get("/crew") or {}).get("run") or {}
        if s.get("id") == rid and s.get("state") != "run": break
        res["live"] = {"stage": live_key, "jobs": [{"id": j["id"], "step": j["step"], "state": j["state"], "model": j.get("model"), "now": str(j.get("now") or "")[:120]} for j in s.get("jobs") or []]}; tell()
        if stop_asked(): post("/crew", {"do": "stop"}); raise Stopped()
        time.sleep(3)
    res.pop("live", None); return s
def jobs_of(st, s):
    """the crew's jobs of one stage, per job of the skill ("stage/step"): model, credits, seconds, state, what it did"""
    out = {}
    for j in s.get("jobs") or []:
        k = f"{st['id']}/{j['step']}"; o = out.setdefault(k, {"key": k, "model": None, "dollars": 0.0, "a": None, "b": None, "state": "done", "parts": 0, "did": [], "issues": 0, "report": ""})
        o["model"] = o["model"] or (j.get("model") if float(j.get("worth") or 0) > 0 or j.get("uses") else None)     # a part with nothing to do was code
        o["dollars"] = round(o["dollars"] + float(j.get("worth") or 0), 4); o["parts"] += 1; o["issues"] += len(j.get("issues") or [])
        if j.get("started"): o["a"] = min(o["a"] or j["started"], j["started"])
        if j.get("ended"): o["b"] = max(o["b"] or j["ended"], j["ended"])
        if j["state"] != "done": o["state"] = j["state"] if o["state"] == "done" else o["state"]
        o["did"] += [x["text"] for x in j.get("steps") or [] if not x.get("says")][-4:]; o["report"] = (o["report"] + " " + str(j.get("report") or "")).strip()[:400]
    for o in out.values():
        o["seconds"] = round(o.pop("b") - o.pop("a")) if o.get("a") and o.get("b") else (o.pop("a", None), o.pop("b", None), None)[2]; o["credits"] = C.credits(o["dollars"]); o["did"] = o["did"][-8:]
    return list(out.values())
def story_title(folder):
    """the title the approved script puts on the card at the top ("Title on the card at the top: **"..."**", or "Title card: "..."") -> text or None"""
    import glob as G
    for f in sorted(G.glob(os.path.join(G.escape(folder or ""), "script", "1*.md")))[-1:] if folder else []:
        m = re.search(r"^Title (?:on the card[^:]*|card[^:]*):\s*\**\s*\"(.+?)\"", open(f, encoding="utf-8").read(), re.M | re.I)
        if m: return m[1].strip()
    return None
def record_of(crew_id, folder):
    """the crew's plain record of one run (`<run> record.md`, in the video's folder 'records' or beside the run) -> (path, rows of its table)"""
    if not crew_id: return None, []
    import glob as G
    L = [f for f in ([os.path.join(folder, "records", f"{crew_id} record.md")] if folder else []) + G.glob(os.path.join(S.APP, "projects", "*", "crew", f"{crew_id} record.md")) + G.glob(os.path.join(S.APP, "cache", "crew", "runs", f"{crew_id} record.md")) if os.path.isfile(f)]
    if not L: return None, []
    rows = []
    for l in open(L[0], encoding="utf-8").read().splitlines():
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if l.startswith("|") and len(c) >= 6 and c[0] not in ("Step", "---") and not set(c[0]) <= {"-"}: rows.append({"step": c[0], "model": c[1], "credits": c[2], "seconds": c[3], "changed": c[4], "said": c[5][:300]})
    return L[0].replace("\\", "/"), rows
def go_workflow(name, files, title, resume=None, start=None, only=None, variant=None, rid=None, given=None, text=""):
    """the workflow from the first unfinished element: crew stages, the voice service, stops for the owner. `only`: one stage (try-outs),
    `variant`: (job, model) of a try-out. -> run.json"""
    name = S._slug(name); d = S.show(name); w = S.wf(d)
    rid = rid or (S._ex(resume) if resume else time.strftime("%m%d_%H%M%S")); out = f"runs/{rid}"; t0 = time.time()
    lock = safe.Lock(S.RUN_LOCK, f"skill {name} run {rid}")
    if not lock.take(): print(json.dumps({"skill": name, "state": "busy", "busy": S.busy()}, ensure_ascii=False), flush=True); return {"state": "busy", "busy": S.busy()}
    old = safe.read_json(F.home(name, out, "run.json")) if resume else None
    if resume and not old: lock.free(); raise SystemExit(f"there is no run {rid} of {name} to go on with")
    res = old or {"id": rid, "skill": name, "file": S._file_of(name), "version": d.get("version"), "title": title, "workflow": True, "state": "working", "steps": {}, "worth": 0.0, "cost": {},
                  "given": given or {**S.wf_given(d, files), **({"idea": text[:4000]} if text.strip() else {})}, **({"tryout": {"job": variant[0], "model": variant[1]}} if variant else {})}
    res.update(state="working", pid=os.getpid(), note=""); res.pop("waiting", None); cost = res.setdefault("cost", {}); res.setdefault("estimate", S.wf_plan(name, d, old, start)["estimate"])
    title = res.get("title") or title                                         # going on keeps the run's own title (not the skill's name)
    def tell(**k):
        res.update(k); res["worth"] = round(sum(cost.values()), 4); res["worth_credits"] = C.credits(res["worth"]); res["seconds"] = round(time.time() - t0) + int((old or {}).get("seconds") or 0); F.write(name, f"{out}/run.json", res); print(json.dumps({k: v for k, v in res.items() if k != "live"}, ensure_ascii=False), flush=True)
    def stop_asked():
        f = F.home(name, out, "stop.json")
        if os.path.isfile(f):
            try: os.remove(f)
            except OSError: pass
            return True
        return False
    try:
        if not w or not w.get("trusted"): tell(state="failed", note="This workflow was not written by this app (another PC, or changed by hand): adopt it again here before it runs."); return res
        on = start is None
        for st in w["stages"]:
            on = on or st["id"] == start
            if not on: continue
            if only and st["id"] != only: continue
            rec = res["steps"].get(st["id"]) or {}
            if rec.get("done"): continue
            if stop_asked(): raise Stopped()
            folder = res["given"].get("folder")
            if not rec and not only:                                          # what the folder holds already is not made again (an approved script, the voice takes)
                f = S.wf_given_already(st, folder); src = st.get("skip_if_given")
                if f or (src and (res["steps"].get(src) or {}).get("given")):
                    res["steps"][st["id"]] = {"done": True, "given": (f or "").replace((folder or "").replace("\\", "/") + "/", "") or f"given with {src}"}; tell(); continue
            if st.get("when") and not S.wf_needed(st, res): res["steps"][st["id"]] = {"done": True, "skipped": "not needed"}; tell(); continue
            if st.get("stop"):
                if only: continue
                if st["stop"]["kind"] == "look" and res.get("video") and not res.get("video_file"):     # the owner looks at a video: it is made before he is asked
                    tell(note="Making the video file to look at")
                    try:
                        from format_pair import render as rend
                        res["video_file"] = rend(res["video"], F.home(name, out, "video.mp4")).replace("\\", "/")     # render holds the one-heavy-job lock itself
                    except Exception as e: res["render_error"] = str(e)[:300]
                asks = (st["stop"].get("given_asks") if any((res["steps"].get(x["id"]) or {}).get("given") for x in w["stages"][:[y["id"] for y in w["stages"]].index(st["id"])]) else None) or st["stop"]["asks"]
                src = (res["steps"].get((st.get("when") or {}).get("issues_in") or "") or {}).get("report")
                if src: asks = f"{asks}\n\n{src}"                                 # what the stage before it found (the list of side footage to record)
                ch = S.stop_answer(name, res, st["id"])
                if ch in S.STOP_GO_ON:
                    act = ((st["stop"].get("on") or {}).get(ch) or {})
                    if act.get("write") and folder:                         # an answer that leaves a file for the crew ("go without")
                        f = os.path.abspath(os.path.join(folder, act["write"]))
                        if os.path.commonpath([os.path.abspath(folder), f]) == os.path.abspath(folder): os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w", encoding="utf-8").write(str(act.get("text") or ch) + "\n")
                    res["steps"][st["id"]] = {**rec, "done": True, "answer": ch}; tell(); continue
                if ch: tell(state="stopped", note=f"You answered '{ch}' at: {st.get('title')}. Nothing goes on."); return res
                if not rec.get("queue"):
                    q = F.ask(name, "question", asks, [], why=f"{st.get('title')} (video {title})", choices=st["stop"].get("choices") or WAIT_WORDS.get(st["stop"]["kind"], ["done", "stop"]), ref=f"{out}/run.json", stop=st["id"], run=rid, scope_question=False)
                    res["steps"][st["id"]] = {"queue": q["id"], "asked": F.now()}
                tell(state="waiting for you", waiting={"step": st["id"], "asks": asks, "queue": res["steps"][st["id"]]["queue"]}, note=f"Waiting for you: {st.get('title')}. Go on when it is done."); return res
            if st.get("service"):
                if only: continue
                sv = st["service"]; folder = res["given"].get("folder")
                if sv["name"] == "voice":
                    import voice as V
                    vf = os.path.join(folder or "", sv.get("file") or "")
                    if not folder or not os.path.isfile(vf): raise RuntimeError(f"the voice file is not there: {vf}")
                    roles = ((d.get("sound") or {}).get("voice") or {}).get("roles") or {}; t1 = time.time()
                    made = V.make_file(open(vf, encoding="utf-8").read(), F.home(name, out, "voice"), roles, skill=name, video=f"{name} run {rid}")
                    cost[st["id"]] = round(float(made.get("dollars") or 0), 4)
                    if made.get("state") != "done":
                        res["steps"][st["id"]] = {"done": False, "state": made.get("state")}
                        tell(state="waiting" if made.get("state") in ("daily_limit", "no_network") else "failed", note=f"The voice service: {made.get('words') or made.get('state')}. What was made is kept; Go on makes the rest.", until=made.get("until")); return res
                    into = os.path.join(folder, sv.get("into") or "voice"); os.makedirs(into, exist_ok=True)
                    for b in made["blocks"]: shutil.copyfile(b["file"], os.path.join(into, f"line{int(b['n']):02d}.wav"))
                    F.write(name, f"{out}/voice_words.json", made)
                    rec = {"done": True, "jobs": [{"key": st["id"], "model": None, "dollars": cost[st["id"]], "credits": C.credits(cost[st["id"]]), "seconds": round(time.time() - t1), "state": "done", "did": [f"{len(made['blocks'])} takes, {made.get('chars', 0)} characters, every word timed"]}]}
                    res["steps"][st["id"]] = rec; S.job_measured(name, st["id"], {"run": rid, **rec["jobs"][0], "when": F.now()}); tell(); continue
            fid = S.wf_flow_id(name, st["id"], variant if variant and variant[0].startswith(st["id"] + "/") else None)
            s = crew_stage(name, fid, res["given"], story_title(folder) or title, st.get("video", True) is not False, res, tell, stop_asked, st["id"])
            J = jobs_of(st, s); cost[st["id"]] = round(sum(j["dollars"] for j in J), 4); rp, rows = record_of(s.get("id"), folder)
            for j in J:                                                       # the crew's own plain record: per step what it changed and said
                t = next((x.get("title") for x in st["steps"] if f"{st['id']}/{x['id']}" == j["key"]), "") or ""
                mine = [r for r in rows if r["step"] == t or r["step"].startswith(t + ":")]
                if mine: j["record"] = [{k: r[k] for k in ("step", "changed", "said")} for r in mine][:12]
            res["steps"][st["id"]] = {"done": s["state"] == "done", "state": s["state"], "crew_run": s.get("id"), "report": str(s.get("report") or "")[:1500], "jobs": J, **({"record": rp} if rp else {})}
            if s["state"] == "done" and st.get("must_be_clear") and sum(j.get("issues", 0) for j in J):     # not clear yet: ask again at its stop
                res["steps"].pop(st["id"], None); res["steps"].pop(st["must_be_clear"], None)
                tell(state="stopped", note=f"{st.get('title')}: {str(s.get('report') or J[0].get('report') or 'not clear yet')[:300]} Go on asks you again."); return res
            for j in J: S.job_measured(name, j["key"], {"run": rid, "when": F.now(), **({"tryout": True} if variant else {}), **{k: j.get(k) for k in ("model", "dollars", "credits", "seconds", "state", "parts", "issues")}})
            tell()
            if s["state"] != "done": tell(state="failed" if s["state"] == "failed" else "stopped", note=f"{st.get('title')}: {str(s.get('report') or 'the crew did not get through')[:300]}"); return res
        if res.get("video") and not res.get("video_file"):
            try:
                from format_pair import render as rend
                res["video_file"] = rend(res["video"], F.home(name, out, "video.mp4")).replace("\\", "/")
            except Exception as e: res["render_error"] = str(e)[:300]
        res["estimate"]["real"] = round(sum(cost.values()), 4); tell(state="done", note=""); return res
    except Stopped: tell(state="stopped", note="Stopped. Go on makes it from the last finished stage."); return res
    except safe.LimitReached as x: tell(state="limit", until=x.until(), until_at=x.at, note="The usage limit of your Claude plan is reached" + (f"; it resets at {x.until()}" if x.until() else "") + ". Go on then."); return res
    except Exception as e:
        try: tell(state="failed", note=f"{type(e).__name__}: {str(e)[:300]}")
        except OSError: print(json.dumps({"id": rid, "state": "failed", "note": str(e)[:300]}), flush=True)
        return res
    finally: lock.free()
def go_tryout(name, key, models, base, judge=True):
    """try one job with other models: its stage again on the inputs of the run `base`, once per model; scored by what its checks found
    (issues, failed jobs); with a whole video: a blind compare with the base video (two judges, both orders), else the owner decides"""
    name = S._slug(name); b = safe.read_json(F.home(name, "runs", S._ex(base), "run.json")); st = key.split("/")[0]
    base_score = {"issues": sum(j.get("issues", 0) for j in b["steps"][st]["jobs"]), "failed": sum(1 for j in b["steps"][st]["jobs"] if j.get("state") == "failed")}
    bj = next((j for j in b["steps"][st]["jobs"] if j["key"] == key), {})
    d = S.show(name); j0 = S.wf(d)["jobs"].setdefault(key, {}); j0["trying"] = sorted(set(j0.get("trying") or []) | set(models)); S._wf_put(name, d, None)      # the crew gets the try-out's agents from the file
    for m in models:
        tid = f"t{time.strftime('%m%d_%H%M%S')}_{m}"; rid = f"try_{time.strftime('%m%d_%H%M%S')}"
        t = {"id": tid, "model": m, "base": b["id"], "run": rid, "base_model": bj.get("model"), "when": F.now(), "verdict": "working"}; S.tryout_result(name, key, t)
        r = go_workflow(name, [], f"{b.get('title')} (try-out {m})", only=st, variant=(key, m), rid=rid, given=b.get("given"))
        r["given"] = b.get("given"); F.write(name, f"runs/{rid}/run.json", r)
        sr = (r.get("steps") or {}).get(st) or {}; J = sr.get("jobs") or []; me = next((j for j in J if j["key"] == key), {})
        t.update(score={"issues": sum(j.get("issues", 0) for j in J), "failed": sum(1 for j in J if j.get("state") == "failed"), "base": base_score}, credits=me.get("credits"), seconds=me.get("seconds"), base_credits=bj.get("credits"))
        if r.get("state") != "done": t.update(verdict="failed", why=str(r.get("note") or "")[:300]); S.tryout_result(name, key, t); continue
        if r.get("video_file") and b.get("video_file"):
            t["whole"] = True
            if judge:
                from format_pair import judge as jd
                j = jd(b["video_file"], r["video_file"], (b.get("tryout", {}).get("model") or "now", m), name, ("sonnet", "opus"), inp=b.get("title", ""), crew="tryout", rid=f"tr{rid}"); t["judge"] = {k: j.get(k) for k in ("verdict", "why", "to_human", "id")}
                if not j["to_human"] and j["verdict"] in ("a", "b", "tie"): t.update(verdict="held" if j["verdict"] in ("b", "tie") else "lost", by="judges (Sonnet and Opus, both orders)"); S.tryout_result(name, key, t); continue
            q = F.ask(name, "compare", f"Which video is better? One job ('{key}') was done by {m.capitalize()} in B.", [{"label": "A", "path": b["video_file"]}, {"label": "B", "path": r["video_file"]}], why="a try-out of one job: the judges did not settle it" if judge else "a try-out of one job", crew="B", tryout=tid, job=key, ref=f"runs/{rid}/run.json")
            t.update(verdict="waiting", queue=q["id"]); S.tryout_result(name, key, t); continue
        t.update(verdict="alone", why="no whole video was made by this stage: only its checks scored it"); S.tryout_result(name, key, t)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("--text", default=""); ap.add_argument("--file", action="append", default=[]); ap.add_argument("--title")
    ap.add_argument("--go", action="store_true"); ap.add_argument("--edl"); ap.add_argument("--against"); ap.add_argument("--judges", default="sonnet,opus"); ap.add_argument("--no-render", action="store_true"); ap.add_argument("--resume")
    ap.add_argument("--tryout"); ap.add_argument("--models", default=""); ap.add_argument("--base"); ap.add_argument("--no-judge", action="store_true"); g = ap.parse_args()
    if g.tryout:
        go_tryout(g.name, g.tryout, [m for m in g.models.split(",") if m], g.base, not g.no_judge); sys.exit(0)
    if not g.go: print(json.dumps(S.run(g.name, {"files": g.file, "text": g.text, "title": g.title}), ensure_ascii=False)); sys.exit(0)
    if S.wf(S.show(g.name)):
        go_workflow(g.name, g.file, g.title or S.show(g.name).get("title", g.name), g.resume, text=g.text); sys.exit(0)
    if g.resume:
        o = safe.read_json(F.home(S._slug(g.name), "runs", S._ex(g.resume), "input.json")) or {}
        g.text = g.text or o.get("text", ""); g.file = g.file or [f for f in o.get("files") or [] if f not in S.material_files(S.show(g.name))]
    go(g.name, g.text, g.file, g.title or S.show(g.name).get("title", g.name), g.edl, g.against, tuple(g.judges.split(",")), not g.no_render, g.resume)
