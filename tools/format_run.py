# Runs a format's workflow on a new input, with the crew runner as it is: the edit list by the model the workflow names, then code writes
# the exact calls of the fixed jobs and a plan, and the crew builds it into a new video. Everything is kept in formats/<fmt>/runs/<id>/.
#   python tools/format_run.py <fmt> <input.md> <media files...> [--title "..."] [--dry]
import os, sys, json, time, argparse
from format_lib import formats, ask, json_in, tool, post, get, plan_now, frames, book, spent
from format_replay import edl_prompt
def run(fmt, inp, media, title, dry=False, edl=None, eyes=None, render=True, find=None):
    wf = formats.read(fmt, "workflow.json"); wf = {**wf, "eyes": eyes} if eyes is not None else wf; wf = {**wf, "find": find} if find is not None else wf; J = {j["id"]: j for j in wf["jobs"]}; rid = time.strftime("%m%d_%H%M%S"); out = f"runs/{rid}"
    est = J["edl"].get("price", 0.03) + sum(j.get("price", 0) for k, j in J.items() if k != "edl") + (0.10 if wf.get("review") else 0)
    print(f"workflow v{wf['version']}: about ${est:.2f} (spent so far ${spent():.2f})")
    if dry: return
    text = open(inp, encoding="utf-8").read(); w_edl = 0.0
    if edl is None:
        other = formats.examples(fmt)[-1]; a, w_edl = ask(f"run {fmt}: edit list", J["edl"]["who"], edl_prompt(fmt, J["edl"]["level"], other), "THE CLIP\n" + text + "\nSOUND FILES: " + ", ".join(os.path.basename(f) for f in media), [formats.sheet(next(f for f in media if f.lower().endswith(".mp4")))])
        edl = formats.edl_clean(json_in(a))
    clipf = next(f for f in media if f.lower().endswith((".mp4", ".mov", ".mkv")))
    if wf.get("find"): edl, _ = formats.find_cuts(edl, clipf)                # the cut-outs found and laid by code
    if wf.get("find") == "all": edl = formats.rule_views(edl, clipf)          # and the camera by rule: no aimer
    formats.write(fmt, f"{out}/edl.json", edl); plan = formats.crew_plan(fmt, edl, media, title, wf); formats.write(fmt, f"{out}/plan.json", plan)
    import re; folder = re.search(r"lie in (.+?)\s*$", tool("videos", {"new": title, "shape": "upright"}))[1]
    for _ in range(30):
        r = post("/crew", {"do": "start", "plan": plan})
        if "still being opened" not in str(r): break
        time.sleep(1)
    if not r.get("ok"): raise SystemExit(f"the crew refused: {r}")
    t0 = time.time()
    while (s := get("/crew")["run"])["state"] == "run": time.sleep(5)
    time.sleep(2); s = get("/crew")["run"]; book(f"run {fmt} {rid}: crew", s["worth"], kind="crew")
    pl = plan_now(); formats.write(fmt, f"{out}/cutlist.json", formats.cutlist(json.load(open(os.path.join(folder, "project.json"), encoding="utf-8"))))
    res = {"id": rid, "title": title, "workflow": wf["version"], "edl_worth": round(w_edl, 4), "crew_worth": round(s["worth"], 4), "worth": round(w_edl + s["worth"], 4), "seconds": round(time.time() - t0), "state": s["state"], "video": folder,
           "jobs": [{"id": j["id"], "model": j.get("model"), "state": j["state"], "worth": j["worth"]} for j in s["jobs"]], "report": s.get("report", "")}
    res["eyes"] = wf.get("eyes") or {}; res["find"] = bool(wf.get("find"))
    if render:
        from format_pair import render as rend
        try: res["file"] = rend(folder, formats.home(fmt, out, "video.mp4")).replace("\\", "/")
        except Exception as e: res["file"] = None; res["render_error"] = str(e)[:300]
    formats.write(fmt, f"{out}/run.json", res); T = [round(pl["total"] * (k + 0.5) / 12, 2) for k in range(12)]; open(formats.home(fmt, out, "frames.jpg"), "wb").write(frames(T))
    print(json.dumps({k: res[k] for k in ("worth", "edl_worth", "crew_worth", "seconds", "state")}), "\n", "\n".join(f"  {j['id']} {j['model']} {j['state']} ${j['worth']:.3f}" for j in res["jobs"])); return rid
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("format"); ap.add_argument("input"); ap.add_argument("media", nargs="+"); ap.add_argument("--title", default="crew video"); ap.add_argument("--dry", action="store_true"); ap.add_argument("--edl", help="an edit list made before (a run's edl.json): the edit list job is not paid again"); ap.add_argument("--eyes", help='JSON: {"check": "haiku"|"sonnet", "aim": "sonnet", "review": "opus", "review_rounds": 1}'); ap.add_argument("--no-render", action="store_true"); ap.add_argument("--find", choices=["0", "1", "all"], help="1: the cut-outs are found and laid by code (engine/find.py); all: also the camera by rule, no aimer; 0: the aimer does it"); g = ap.parse_args()
    run(g.format, g.input, [os.path.abspath(m).replace("\\", "/") for m in g.media], g.title, g.dry, json.load(open(g.edl, encoding="utf-8")) if g.edl else None, json.loads(g.eyes) if g.eyes else None, not g.no_render, None if g.find is None else {"0": False, "1": True}.get(g.find, g.find))
