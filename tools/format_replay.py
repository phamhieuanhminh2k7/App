# The replay test: one job of a format, done again by each candidate (code, Haiku, Sonnet, Opus, at one or two amounts of instruction) from
# the same inputs the flagship had, on a copy of an accepted video, and scored against it: by code (formats.score / edl_score) and by a
# judge who sees both without knowing which is which. Writes formats/<fmt>/replay/<job>.json and says the verdict.
#   python tools/format_replay.py edl   <fmt> --examples 1,2 --cands haiku:L1,haiku:L2,sonnet:L1,sonnet:L2,opus:L2 [--dry]
#   python tools/format_replay.py aim   <fmt> --examples 1 --cands haiku:L1,haiku:L2,sonnet:L2,opus:L2 --projects <folder with the example videos>
#   python tools/format_replay.py fixed <fmt> --job captions|sound|fx --examples 1 --cands code,haiku:L1 --projects ...
# The app (FORMAT_APP) must be a test copy: each tooled run opens a copy of the example video in it, which is deleted afterwards.
import os, sys, json, time, shutil, argparse, random
from format_lib import formats, ask, json_in, blind, edit, tool, plan_now, frames, spent, book, cfg
import crew
TYPICAL = {"haiku": 0.02, "sonnet": 0.08, "opus": 0.20, "code": 0.0}      # dollars a run, guessed before the first batch; replaced by what the runs cost
TOOLED = {"haiku": 0.06, "sonnet": 0.25, "opus": 0.45, "code": 0.0}
JUDGE = 0.03
def rules(fmt, job, fixed=None):
    J = formats.read(fmt, "jobs.json")["jobs"]
    return "\n".join(f"- {'FIXED' if j['fixed'] else 'DECIDE'}: {j['what']} {j['rule']}" for j in J if j["id"] == job and (fixed is None or j["fixed"] == fixed)) + "".join(f"\n- RULE (learnt): {r}" for r in formats.rules_for(fmt, job))
def save(fmt, job, rows):
    old = formats.read(fmt, f"replay/{job}.json", {"rows": []}); v = (formats.read(fmt, "workflow.json") or {}).get("version", 0); rows = [{**r, "workflow": v} for r in rows]; old["rows"] += rows; formats.write(fmt, f"replay/{job}.json", old); return old["rows"]
def estimate(n, per, judge=True): return n * per + (JUDGE * n if judge else 0)

# ---------- the edit list: text in, text out (no tools) ----------
EDL_FORM = """Answer with JSON only: {"shots": [{"role": "story|vote|results|eject|text|reveal", "src": [from, to] or {"hold": second}, "dur": seconds, "show": "what the shot must show", "caption": "MEME CAPTION or empty",
 "enter": "" or "whip right" / "whip left" / "zoom" / "dissolve", "dim": true|false, "hit": null|"hit"|"boom", "zoom": true|false, "cutouts": 0|1|2, "sound": "" or the id of a game sound}], "reveal": index of the reveal shot}
src = seconds of the source clip; the shots play one after the other in this order; dur = how long the shot lasts in the video (a held frame lasts dur)."""
def edl_prompt(fmt, level, other):
    out = ["You write the EDIT LIST of a meme Short from a clip of a game (you see it: one frame a second, each with its second): which seconds, in which order, how long, what each shot shows, the caption, the hits. Code and other agents build it from your list.", "THE RULES OF THIS FORMAT\n" + rules(fmt, "cut") + "\n" + rules(fmt, "captions", False) + "\n" + rules(fmt, "fx", False) + "".join(f"\n- RULE (learnt): {r}" for r in formats.rules_for(fmt, "edl")), EDL_FORM]
    if level in ("L2", "L3") and other: out.append("AN ACCEPTED EDIT LIST OF THIS FORMAT (another clip; for its form and rhythm, not its story)\nINPUT:\n" + formats.read(fmt, f"examples/{other}/input.md") + "\nEDIT LIST:\n" + json.dumps(formats.read(fmt, f"examples/{other}/edl.json"), ensure_ascii=False))
    if level == "L3": out.append("THE STYLE\n" + (formats.read(fmt, "style.md") or ""))
    return "\n\n".join(out)
def run_edl(fmt, ex, cands, dry):
    exs = ex.split(","); n = len(exs) * len(cands); cost = sum(TYPICAL[c.split(":")[0]] for c in cands) * len(exs) + JUDGE * len(exs)
    print(f"edit list: {n} runs, about ${cost:.2f} (spent so far ${spent():.2f})")
    if dry: return
    rows = []
    for e in exs:
        other = next((x for x in formats.examples(fmt) if x != e), None); ref = formats.read(fmt, f"examples/{e}/edl.json"); got, texts = [], []
        for c in cands:
            m, l = c.split(":"); med = formats.read(fmt, f"examples/{e}/media.json"); pic = [formats.sheet(next(f for f in med if f.endswith(".mp4")))]
            a, w = ask(f"replay edl {e} {c}", m, edl_prompt(fmt, l, other), "THE CLIP\n" + formats.read(fmt, f"examples/{e}/input.md") + "\nSOUND FILES: " + ", ".join(os.path.basename(f) for f in med), pic)
            try: d = formats.edl_clean(json_in(a)); s, why = formats.edl_score(ref, d)
            except Exception as x: d, s, why = None, 0.0, f"unreadable: {x}: {a[:160]!r}"
            got.append(d); texts.append(json.dumps(d, ensure_ascii=False) if d else "(nothing usable)"); rows.append({"job": "edl", "example": e, "who": m, "level": l, "price": round(w, 4), "code": s, "code_why": why}); print(f"  ex {e} {c}: code {s} ${w:.3f} - {why}", flush=True)
        sc, why, jw = blind(f"judge edl {e}", "THE CLIP\n" + formats.read(fmt, f"examples/{e}/input.md") + "\nBelow are edit lists for a 20-30 s meme Short of this clip (fast cuts, big captions, a hard reveal). Judge each as the edit it would make: does it tell the joke clearly and fast, are the captions funny and short, does the reveal land, nothing boring kept?", texts + [json.dumps(ref, ensure_ascii=False)])
        for k, r in enumerate(rows[-len(cands):]): r["eye"] = sc.get(k); r["eye_accepted"] = sc.get(len(cands)); r["score"] = round(r["code"] + (r["eye"] if r["eye"] is not None else r["code"]), 2)
        print(f"  judge (${jw:.3f}): accepted {sc.get(len(cands))}; {why}")
    rows = save(fmt, "edl", rows); summary(rows)

# ---------- a job on the picture, on a copy of the accepted video ----------
def copy_example(projects, name, tag):
    src = os.path.join(projects, name); dst = os.path.join(projects, f"rp_{tag}"); shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst)
    p = json.load(open(os.path.join(dst, "project.json"), encoding="utf-8")); p["title"] = f"replay {tag}"; json.dump(p, open(os.path.join(dst, "project.json"), "w", encoding="utf-8"), ensure_ascii=False)
    tool("videos", {"open": f"rp_{tag}"}); time.sleep(2); plan_now(); return dst
def now_cutlist(d): return formats.cutlist(json.load(open(os.path.join(d, "project.json"), encoding="utf-8")))
def moments(cl): return [round((s["a"] + s["b"]) / 2, 2) for s in cl["shots"]][:12]
AIM_HOW = """HOW (recipes from the accepted videos of this format; change the numbers to what you see)
- First ONE `look` at the middles of all your shots (one call, all seconds), to see where the things to show are. The picture of the game is 1914 x 1078; the video 1080 x 1920.
- A chat line cut out big: {"do":"add","to":"<shot>","kind":"cutout","id":"c_<shot>","resource":"<clip>","source":{"hold":<a source second where the line is fully there>},"crop":[x0,y0,x1,y1],"width":980,"place":{"x":540,"y":980},"enter":{"how":"pop","length":0.15}}. crop = a TIGHT box around the line's words (name and text) in the game's pixels, as small as the words are: the cut-out is scaled to width 980, so a tight crop makes big words (a 300 px wide line becomes 3x bigger). Never a box of empty chat rows.
- Camera of a chat shot, slow push: "view":[[0,920,600,1.05],[1,920,600,1.2]] (when 0..1 of the shot, x, y in game pixels, zoom 1 = whole height).
- Punch-in on a row or card: "view":[[0,957,540,1],[0.25,<x>,<y>,1.7],[1,<x>,<y>,1.9]] centred on the thing (look where it is).
- Reveal text cut out: crop around the white line "... was An Impostor.", width 1040, place (540, 960).
- After the edit, ONE look at the same middles; correct only what is clearly off (a box cutting letters, a camera beside the thing)."""
KIND = {"aim": "footage", "captions": "text_over", "sound": "sound", "fx": "footage"}
SAY = {"aim": "AIM. The shots are laid already. For each shot, make it show what the list says: the camera (view) and, where the list asks for a cut-out, the cut-out",
       "captions": "CAPTIONS. Put the caption of each shot on the video as the rules say (style, place, timing)", "sound": "SOUND. Place the sound effects as the rules say",
       "fx": "EFFECTS AND WAYS IN. Give the shots their effects and ways in as the rules and the list say"}
def aim_prompt(fmt, model, level, job="aim"):
    base = crew.fixed(KIND[job], model, "L1"); t = f"YOUR JOB IN THIS FORMAT: {SAY[job]}. Change nothing else.\nTHE RULES\n" + rules(fmt, job)
    return base + "\n\n" + t + ("\n\n" + AIM_HOW if level in ("L2", "L3") and job == "aim" else "")
def aim_task(e, cl, edl, clip, job="aim"):
    L = [f"{s['id']} ({s['a']:.2f}-{s['b']:.2f} s, source {s['src']}): {x.get('show', '')}{' | punch in' if x.get('zoom') else ''}{' | ' + str(x['cutouts']) + ' cut-out(s)' if x.get('cutouts') else ''}" + ("" if job == "aim" else f" | caption: {x.get('caption') or '-'} | hit: {x.get('hit')} | enter: {x.get('enter') or '-'} | dim: {x.get('dim')}") for s, x in zip(cl["shots"], edl["shots"])]
    return f"THE CLIP (resource id: {clip})\n" + "\nTHE SHOTS AND WHAT EACH MUST SHOW\n" + "\n".join(L) + f"\n\nYOUR JOB: {job} for the whole video."
def run_tooled(fmt, job, ex, cands, projects, dry):
    exs = ex.split(","); per = sum(TOOLED[c.split(":")[0]] for c in cands); print(f"{job}: {len(exs) * len(cands)} runs on copies, about ${per * len(exs) + JUDGE * len(exs):.2f} (spent so far ${spent():.2f})")
    if dry: return
    rows = []; owns = [job]
    for e in exs:
        where = (formats.read(fmt, f"examples/{e}/where.json") or {}).get("project"); name = os.path.basename(where) if where else next(d for d in os.listdir(projects) if d.startswith(f"meme_{e}_")); projects = os.path.dirname(where) if where else projects; ref = formats.read(fmt, f"examples/{e}/cutlist.json"); edl = formats.read(fmt, f"examples/{e}/edl.json")
        clip = next(k for k, v in json.load(open(os.path.join(projects, name, "project.json"), encoding="utf-8"))["resources"].items() if v["type"] == "footage")
        d = copy_example(projects, name, f"ref{e}"); ref_pic = frames(moments(ref)); shutil.rmtree(d, ignore_errors=True)
        pics = []
        for c in cands:
            m, l = (c.split(":") + ["L1"])[:2]; d = copy_example(projects, name, f"{job}{e}_{m}_{l}"); base_calls = formats.strip_calls(ref, owns); edit(base_calls, "replay: take the job out"); base = now_cutlist(d)
            t0 = time.time()
            if m == "code": w = 0.0; edit(code_calls(fmt, job, edl, ref), "replay: code")
            else: _, w = ask(f"replay {job} {e} {c}", m, aim_prompt(fmt, m, l, job), aim_task(e, base, edl, clip, job), tools=("edit", "look"))
            got = now_cutlist(d); s, why = formats.score(ref, got, base, owns); pics.append(frames(moments(ref)))
            rows.append({"job": job, "example": e, "who": m, "level": l, "price": round(w, 4), "code": s, "code_why": why, "seconds": round(time.time() - t0)}); print(f"  ex {e} {c}: code {s} ${w:.3f} {round(time.time() - t0)} s - {why}", flush=True)
            open(formats.home(fmt, "replay", f"{job}_{e}_{m}_{l}.jpg"), "wb").write(pics[-1]); shutil.rmtree(d, ignore_errors=True)
        sc, why, jw = blind(f"judge {job} {e}", "Each picture holds the same moments of a meme Short made from the same shots; only the " + formats.OWNS[job] + " differ. Judge that: is what matters shown, readable and well framed?", pics + [ref_pic])
        for k, r in enumerate(rows[-len(cands):]): r["eye"] = sc.get(k); r["eye_accepted"] = sc.get(len(cands)); r["score"] = round(r["code"] + (r["eye"] if r["eye"] is not None else r["code"]), 2)
        print(f"  judge (${jw:.3f}): accepted {sc.get(len(cands))}; {why}")
    rows = save(fmt, job, rows); summary(rows)
def code_calls(fmt, job, edl, ref):
    """the fixed jobs as code: the same rule applied to the accepted video's edit list, on its own shot names"""
    if job == "captions": return formats.caption_calls(edl)
    if job == "sound": return formats.sound_calls(edl, {"whoosh_short", "whoosh_long", "hit_deep", "vine_boom", "vote_snd", "crew_win"})
    if job == "fx":
        calls, _ = formats.shot_calls(edl); S = [c for c in calls if c["do"] == "add"]
        return [{"do": "set", "items": s["id"], **({"effects": c["effects"]} if c.get("effects") else {}), **({"enter": c["enter"]} if c.get("enter") else {})} for s, c in zip(ref["shots"], S) if c.get("effects") or c.get("enter")]
    raise ValueError(f"no code for {job}")
def summary(rows):
    best = {}
    for r in rows: best.setdefault((r["who"], r["level"]), []).append(r)
    agg = [{"who": w, "level": l, "price": round(sum(x["price"] for x in L) / len(L), 4), "score": round(sum(x["score"] for x in L if x.get("score") is not None) / max(1, sum(1 for x in L if x.get("score") is not None)), 2), "runs": len(L)} for (w, l), L in best.items()]
    for a in sorted(agg, key=lambda a: a["price"]): print(f"   {a['who']:6s} {a['level']}: score {a['score']:4.1f} of 10, ${a['price']:.3f} a run ({a['runs']} runs)")
    v = formats.verdict(agg, "opus" if any(a["who"] == "opus" for a in agg) else max(agg, key=lambda a: a["price"])["who"]); print("  ->", v["verdict"], "| pick:", v["pick"]); return v
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("mode"); ap.add_argument("format"); ap.add_argument("--examples", default="1"); ap.add_argument("--cands", default="haiku:L1,sonnet:L2,opus:L2"); ap.add_argument("--projects"); ap.add_argument("--job"); ap.add_argument("--dry", action="store_true"); g = ap.parse_args()
    if g.mode == "edl": run_edl(g.format, g.examples, g.cands.split(","), g.dry)
    elif g.mode == "aim": run_tooled(g.format, "aim", g.examples, g.cands.split(","), g.projects, g.dry)
    elif g.mode == "fixed": run_tooled(g.format, g.job, g.examples, g.cands.split(","), g.projects, g.dry)
    elif g.mode == "clean":                                                  # the copies replays left behind (Windows keeps the open one locked: it stays)
        import glob; left = []
        for d in glob.glob(os.path.join(g.projects, "rp_*")): shutil.rmtree(d, ignore_errors=True); os.path.exists(d) and left.append(os.path.basename(d))
        print("left (open in the app):", left or "none")
    elif g.mode == "show": summary(formats.read(g.format, f"replay/{g.job}.json")["rows"])
