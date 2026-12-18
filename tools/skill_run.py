# The one general runner of skills (contract: skills/README.md): a skill file + a new input -> a video. No Python per skill.
#   python tools/skill_run.py <name> --text "what happens" [--file <path>]... [--title "..."] [--go] [--edl <edit list.json>] [--against <flagship.mp4>] [--judges sonnet,opus] [--no-render]
# Steps: the edit list by the model the skill names (code checks it, one retry) -> code finds things on screen (find rules) -> code expands the
# pieces -> the calls go through the crew runner as a plan (`calls`, `who: "code"`) into a new video of the app (FORMAT_APP) -> render ->
# checks by code -> with --against: the blind pair judge; what needs the owner goes to queue.json. Without --go: the plan and the cost only.
import os, sys, re, json, time, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [os.path.join(APP, "engine"), HERE]
sys.stdout.reconfigure(encoding="utf-8")
import skills as S, formats as F, safe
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
    plan_ = S.run(name, {"text": text, "files": files, "title": title})["plan"]; est = res.setdefault("estimate", plan_["estimate"])
    if not against and plan_.get("against"): against = plan_["against"]; res["against"] = against      # the recording of a kept first video: compared with it (its judging is in the plan already)
    elif against: jl, jh, _ = S.price("judge_pair", None, 2 * len(judges)); est["high"] = round(est["high"] + jh, 3); est["low"] = round(est["low"] + jl, 3)
    S.budget_set(est["high"], sum(cost.values()), res.get("cap"))
    def tell(**k):
        res.update(k); res["worth"] = round(sum(cost.values()), 4); res["seconds"] = round(time.time() - t0); F.write(name, f"{out}/run.json", res); print(json.dumps(res, ensure_ascii=False), flush=True)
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
        calls = S.expand(d, edl, inp, {S._name(f) for f in inp["files"]}); TD, total = S.times(d, edl); F.write(name, f"{out}/calls.json", calls)
        if not done("build"):
            folder = re.search(r"lie in (.+?)\s*$", tool("videos", {"new": title, "shape": (d.get("video") or {}).get("shape", "short")}))[1]; plan_now(); res["video"] = folder
            S.use(folder, S._file_of(name) or name)
            plan = plan_for(title, calls, total, [(TD[k][0], b.get("kind")) for k, b in enumerate(edl.get("beats", []))], [], (d.get("writer") or {}).get("who", "opus")); F.write(name, f"{out}/plan.json", plan)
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
        res["steps"]["check"] = {"length": [round(F.tnum(P.get("end")), 2), total], "shots": [shots, want], "ok": abs(F.tnum(P.get("end")) - total) < 0.5 and shots == want, "done": True}; tell()
        if stop_asked(): raise Stopped()
        if render and not res.get("video_file"):
            from format_pair import render as rend
            try: res["video_file"] = rend(folder, F.home(name, out, "video.mp4")).replace("\\", "/")
            except safe.DiskFull: raise
            except Exception as e: res["render_error"] = str(e)[:300]
            tell()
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

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("--text", default=""); ap.add_argument("--file", action="append", default=[]); ap.add_argument("--title")
    ap.add_argument("--go", action="store_true"); ap.add_argument("--edl"); ap.add_argument("--against"); ap.add_argument("--judges", default="sonnet,opus"); ap.add_argument("--no-render", action="store_true"); ap.add_argument("--resume"); g = ap.parse_args()
    if not g.go: print(json.dumps(S.run(g.name, {"files": g.file, "text": g.text, "title": g.title}), ensure_ascii=False)); sys.exit(0)
    if g.resume:
        o = safe.read_json(F.home(S._slug(g.name), "runs", S._ex(g.resume), "input.json")) or {}
        g.text = g.text or o.get("text", ""); g.file = g.file or [f for f in o.get("files") or [] if f not in S.material_files(S.show(g.name))]
    go(g.name, g.text, g.file, g.title or S.show(g.name).get("title", g.name), g.edl, g.against, tuple(g.judges.split(",")), not g.no_render, g.resume)
