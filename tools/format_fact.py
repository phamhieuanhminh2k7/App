# The workflow tools for text-and-shape explainers (formats like fact_explainer): scenes of words and pictures, no footage. The meme tools read
# shots of a clip; these read beat lists (engine/formats.py fact_*). Same steps as the skill workflow-builder: add, replay, choose, run, judge.
#   python tools/format_fact.py add <fmt> <n> <project folder> <logs folder> <input.md> <media...>
#   python tools/format_fact.py replay <fmt> pictures|words|layout --examples 1,2 --cands code,haiku:L1,haiku:L2,sonnet:L2,opus:L2 [--dry]
#   python tools/format_fact.py choose <fmt>
#   python tools/format_fact.py run <fmt> <input.md> <media folder> --title "..." [--dry]
#   python tools/format_fact.py judge <fmt> <run id>
import os, re, sys, json, time, argparse
from format_lib import formats, ask, json_in, blind, edit, tool, post, get, plan_now, frames, spent, book
TYPICAL = {"code": 0.0, "haiku": 0.004, "sonnet": 0.02, "opus": 0.05}; JUDGE = 0.05
F = formats

# ---------- examples ----------
def add(fmt, n, proj, logs, inp, media):
    F.create(fmt, "", "24 s upright text-and-shape explainers on a dark background, no footage, no voice"); d = F.add_example(fmt, n, proj, logs, inp, media)
    p = json.load(open(os.path.join(proj, "project.json"), encoding="utf-8")); F.write(fmt, f"examples/{n}/edl.json", F.fact_edl_of(p))
    L = F.session(logs, os.path.basename(proj.rstrip("/\\"))); w = sum(o.get("worth", 0) for o in L if o.get("what") == "crew job"); s = sum(o.get("seconds", 0) for o in L if o.get("what") == "crew done")
    c = F.read(fmt, f"examples/{n}/cost.json"); c.update(flagship=round(w, 4), first_build=round(w, 4), seconds=s, how="one crew job (text_anim, opus L2) built the whole video from the notes"); F.write(fmt, f"examples/{n}/cost.json", c)
    print(d, c)

# ---------- building a beat list into a fresh video of the test copy (by code, no model) ----------
def render(edl, title, media):
    folder = re.search(r"lie in (.+?)\s*$", tool("videos", {"new": title, "shape": "upright"}))[1]; time.sleep(1); plan_now()
    calls = list(F.FACT_STYLES) + [{"do": "bring_in", "id": os.path.splitext(os.path.basename(f))[0].lower(), "file": f.replace("\\", "/"), "type": "image"} for f in media]
    calls += [c for v in F.fact_calls(edl).values() for c in v] + [{"do": "end", "at": edl.get("total", 24.0)}]
    a = edit(calls, "format_fact render");
    if "refused" in a.lower() or "error" in a.lower()[:80]: print("  render:", a[:400])
    time.sleep(1); return folder, frames(F.fact_moments(edl))
def example_frames(fmt, e):
    where = F.read(fmt, f"examples/{e}/where.json")["project"]; tool("videos", {"open": os.path.basename(where)}); time.sleep(1); plan_now()
    return frames(F.fact_moments(F.read(fmt, f"examples/{e}/edl.json")))
def media_of(fmt, e): return [f for f in F.read(fmt, f"examples/{e}/media.json") if f.lower().endswith(".png")]

# ---------- the pictures job ----------
PIC_FORM = 'Answer with JSON only: {"pics": {"p1": [{"resource": "<picture>", "move": "<move>", "beat": 0}], "p2": [...], "p3": [...], "p4": [...]}}'
def pic_prompt(fmt, level, other):
    out = ["You choose the PICTURES of a 24 s upright text explainer (kinetic typography on a dark background, no footage). Code builds the words and the layout; "
           "you say, for each part (p1 hook, p2 name, p3 steps, p4 end), which picture files appear, how each moves, and from which beat of that part (0, 1 or 2) it starts.",
           "MOVES (use only these names)\n" + "\n".join(f"- {k}: {v}" for k, v in F.FACT_MOVES.items()),
           "RULES\n" + "\n".join(f"- {j['rule']}" for j in F.read(fmt, "jobs.json")["jobs"] if j["id"] == "pictures") + "".join(f"\n- RULE (learnt): {r}" for r in F.rules_for(fmt, "pictures")), PIC_FORM]
    if level in ("L2", "L3") and other:
        e = F.read(fmt, f"examples/{other}/edl.json"); out.append("AN ACCEPTED EXAMPLE (another topic; for the form, not its pictures)\nINPUT:\n" + F.read(fmt, f"examples/{other}/input.md") + "\nITS PICTURES:\n" + json.dumps({"pics": {p["id"]: p["pics"] for p in e["parts"]}}))
    if level == "L3": out.append("THE STYLE\n" + (F.read(fmt, "style.md") or ""))
    return "\n\n".join(out)
def pics_code(md, edl):
    """the pictures job by code: the 'Use the pictures' sentence of the notes, part by part, read with keywords"""
    m = re.search(r"Use the pictures:(.*?)(?:Fast but|\n\n|$)", md, re.S); text = re.sub(r"\s+", " ", m[1]) if m else ""; out = {}
    for seg in re.split(r";\s*", text):
        pm = re.search(r"\bp(\d)\b", seg)
        if not pm: continue
        pid = f"p{pm[1]}"; part = next((p for p in edl["parts"] if p["id"] == pid), None); low = seg.lower()
        res = [r for r in F.FACT_HEIGHT if re.search(rf"\b(the )?{r}\b", low)]
        for r in res:
            mv = ("drop_turn" if "turn" in low else "drop_wobble" if "wobbl" in low else "drop_glow" if "glow" in low else "drop") if "drop" in low else \
                 "pulse" if "pulse" in low else "turn_steps" if "turn" in low and "step" in low else "grow_steps" if "grow" in low and "step" in low else "stretch" if "stretch" in low else "glow" if "glow" in low else "pop"
            beat = next((k for k, b in enumerate((part or {}).get("beats", [])) if b.get("emph") and (mv == "pulse" or b["text"].lower().strip("?.!") in low)), 0) if mv in ("pulse", "pop", "stretch", "glow") else 0
            out.setdefault(pid, []).append({"resource": r, "move": mv, "beat": beat})
    return out
def pics_model(fmt, who, level, md, other, what):
    a, w = ask(what, who, pic_prompt(fmt, level, other), "THE INPUT\n" + md)
    try: P = json_in(a).get("pics", {})
    except ValueError: P = {}
    for v in P.values():
        for x in (v if isinstance(v, list) else []):
            if isinstance(x, dict): x["resource"] = os.path.splitext(os.path.basename(str(x.get("resource") or "")))[0].lower()      # "cat.png" -> "cat"
    return {k: [x for x in v if isinstance(x, dict) and x.get("resource") in F.FACT_HEIGHT] for k, v in P.items() if isinstance(v, list)}, w
def with_pics(words, P, bg_from=None):
    e = json.loads(json.dumps(words))
    for p in e["parts"]:
        p["pics"] = [{"resource": x["resource"], "move": x.get("move") if x.get("move") in F.FACT_MOVES else "pop", "beat": int(F.tnum(x.get("beat"), 0))} for x in P.get(p["id"], [])]
        if bg_from: p["bg"] = next((q["bg"] for q in bg_from["parts"] if q["id"] == p["id"]), None)
    return e

# ---------- replays ----------
def save(fmt, job, rows):
    old = F.read(fmt, f"replay/{job}.json", {"rows": []}); v = (F.read(fmt, "workflow.json") or {}).get("version", 0); old["rows"] += [{**r, "workflow": v} for r in rows]; F.write(fmt, f"replay/{job}.json", old); return old["rows"]
def replay(fmt, job, exs, cands, dry):
    per = sum(TYPICAL[c.split(":")[0]] for c in cands); n_judge = len(exs) if job != "words" else 0
    print(f"{job}: {len(exs) * len(cands)} runs, about ${per * len(exs) + JUDGE * n_judge:.2f} (spent so far ${spent():.2f})")
    if dry: return
    rows = []
    for e in exs:
        other = next((x for x in F.examples(fmt) if x != e), None); ref = F.read(fmt, f"examples/{e}/edl.json"); md = F.read(fmt, f"examples/{e}/input.md"); words = F.fact_words(md); media = media_of(fmt, e); sheets = []
        for c in cands:
            m, l = (c.split(":") + ["L1"])[:2]; t0 = time.time(); w = 0.0
            if job == "pictures":
                P, w = (pics_code(md, words), 0.0) if m == "code" else pics_model(fmt, m, l, md, other, f"replay pictures {e} {c}")
                got = with_pics(words, P, ref); s, why = F.fact_score(ref, got, ["pictures"])
                _, pic = render(got, f"rp fact pictures {e} {m} {l}", media); sheets.append(pic); open(F.home(fmt, "replay", f"pictures_{e}_{m}_{l}.jpg"), "wb").write(pic)
            elif job == "words":
                if m == "code": got = words
                else:
                    a, w = ask(f"replay words {e} {c}", m, "You turn the input of a 24 s text explainer into its beats. Per part (p1 hook, p2 name, p3 steps, p4 end): each beat's second, its exact words, kind (headline, body, label, step) and whether it is THE emphasised beat of the part (at most one per part; none in steps). Answer with JSON only: {\"parts\": [{\"id\": \"p1\", \"role\": \"hook\", \"a\": 0, \"b\": 5, \"beats\": [{\"at\": 0.0, \"text\": \"...\", \"kind\": \"headline\", \"emph\": false}]}]}", "THE INPUT\n" + md)
                    try: got = json_in(a)
                    except ValueError: got = {"parts": []}
                s, why = F.fact_score(ref, got, ["words"])
            else:                                                            # layout: only code builds it; the accepted video is the yardstick
                got = with_pics(words, {p["id"]: p["pics"] for p in ref["parts"]}, ref); folder, pic = render(got, f"rp fact layout {e} {m}", media); sheets.append(pic); open(F.home(fmt, "replay", f"layout_{e}_{m}_{l}.jpg"), "wb").write(pic)
                s, why = F.fact_score(F.fact_items(json.load(open(os.path.join(F.read(fmt, f"examples/{e}/where.json")["project"], "project.json"), encoding="utf-8"))), F.fact_items(json.load(open(os.path.join(folder, "project.json"), encoding="utf-8"))), ["layout"])
            rows.append({"job": job, "example": e, "who": m, "level": l, "price": round(w, 4), "code": s, "code_why": why, "seconds": round(time.time() - t0)}); print(f"  ex {e} {c}: code {s} ${w:.4f} - {why}", flush=True)
        if sheets:
            acc = example_frames(fmt, e); open(F.home(fmt, "replay", f"accepted_{e}.jpg"), "wb").write(acc)
            sc, why, jw = blind(f"judge {job} {e}", "Each picture holds the same 12 moments (one second after each beat) of a 24 s upright text explainer on one topic: kinetic typography on a dark background with a few simple pictures animated. Only the " + ("pictures (which shapes, where, how they move)" if job == "pictures" else "layout (places, sizes, ways in of the words and pictures)") + " may differ. Judge that: clear, readable, nothing crowded or off screen, the pictures support the words?", sheets + [acc])
            for k, r in enumerate(rows[-len(cands):]): r["eye"] = sc.get(k); r["eye_accepted"] = sc.get(len(cands))
            print(f"  judge (${jw:.3f}): accepted {sc.get(len(cands))}; {why}")
        for r in rows[-len(cands):]: r["score"] = round(r["code"] + (r["eye"] if r.get("eye") is not None else r["code"]), 2)
    rows = save(fmt, job, rows); summary(rows)
def summary(rows):
    best = {}
    for r in rows: best.setdefault((r["who"], r["level"]), []).append(r)
    agg = [{"who": w, "level": l, "price": round(sum(x["price"] for x in L) / len(L), 4), "score": round(sum(x["score"] for x in L) / len(L), 2), "eye_accepted": round(sum(x.get("eye_accepted") or 0 for x in L) / len(L), 2), "runs": len(L)} for (w, l), L in best.items()]
    for a in sorted(agg, key=lambda a: a["price"]): print(f"   {a['who']:6s} {a['level']}: score {a['score']:4.1f} of 10, ${a['price']:.4f} a run ({a['runs']} runs)")
    v = F.verdict(agg, "opus" if any(a["who"] == "opus" for a in agg) else max(agg, key=lambda a: a["price"])["who"]); print("  ->", v["verdict"], "| pick:", v["pick"]); return v, agg

# ---------- the workflow ----------
RULE = """WHEN THE HUMAN DECIDES (agents decide everything else). No flagship version of a new input exists, so the crew's video is judged against the accepted examples (other topics, same format):
pass      : blind score of the crew >= the examples' mean - 0.6 AND code finds nothing missing AND the viewer names no moment as confusing
send back : code names a missing beat, a missing picture or a word off screen -> to the job that owns it (words, pictures, layout, assemble), once
HUMAN     : a grey zone (0.6 to 1.5 below the examples by eye); a picture or move the examples never had; the first 3 videos of every workflow version"""
def choose(fmt, why="first workflow from the replay tests"):
    J, texts = [], {"words": "code: formats.fact_words (beats from the input's table; kind and emphasis by position)", "layout": "code: formats.fact_calls (places, sizes, ways in, backgrounds of both examples)"}
    for job in ("words", "pictures", "layout"):
        rows = (F.read(fmt, f"replay/{job}.json") or {}).get("rows", [])
        if not rows: continue
        v, agg = summary(rows); p = v["pick"]
        text = texts.get(job) or ("code: tools/format_fact.py pics_code" if p["who"] == "code" else pic_prompt(fmt, p["level"], F.examples(fmt)[-1]))
        J.append({"id": job, "who": p["who"], "level": p["level"], "price": p["price"], "score": p["score"], "verdict": v["verdict"], "yardstick": v["yardstick"], "candidates": agg, "runs": len(rows), "text": text})
    J.append({"id": "assemble", "who": "haiku", "level": "L1", "price": None, "score": None, "verdict": "not replayed: it only sends calls code wrote (as the meme format's caption and sound senders); measured in the run", "text": "crew text_anim job: send the exact calls of formats.fact_plan"})
    n = F.save_workflow(fmt, {"kind": "fact", "jobs": J, "check": False, "review": False, "notes": "", "hand_to_human": RULE}, why); print(f"workflow v{n}")

# ---------- a run on a new input ----------
def run(fmt, inp, media_dir, title, dry=False):
    wf = F.read(fmt, "workflow.json"); J = {j["id"]: j for j in wf["jobs"]}; rid = time.strftime("%m%d_%H%M%S"); out = f"runs/{rid}"
    print(f"workflow v{wf['version']}: about ${(J['pictures']['price'] or 0) + 0.12:.2f} (pictures + 4 haiku senders) (spent so far ${spent():.2f})")
    if dry: return
    md = open(inp, encoding="utf-8").read(); words = F.fact_words(md); pj = J["pictures"]
    P, w_pics = (pics_code(md, words), 0.0) if pj["who"] == "code" else pics_model(fmt, pj["who"], pj["level"], md, F.examples(fmt)[-1], f"run {fmt}: pictures")
    edl = with_pics(words, P); F.write(fmt, f"{out}/edl.json", edl)
    media = sorted(os.path.join(media_dir, f).replace("\\", "/") for f in os.listdir(media_dir) if f.lower().endswith(".png"))
    plan = F.fact_plan(edl, media_dir.replace("\\", "/"), title, J["assemble"]["who"]); F.write(fmt, f"{out}/plan.json", plan)
    folder = re.search(r"lie in (.+?)\s*$", tool("videos", {"new": title, "shape": "upright"}))[1]
    for _ in range(30):
        r = post("/crew", {"do": "start", "plan": plan})
        if "still being opened" not in str(r): break
        time.sleep(1)
    if not r.get("ok"): raise SystemExit(f"the crew refused: {r}")
    t0 = time.time()
    while (s := get("/crew")["run"])["state"] == "run": time.sleep(5)
    time.sleep(2); s = get("/crew")["run"]; book(f"run {fmt} {rid}: crew", s["worth"], kind="crew")
    plan_now(); res = {"id": rid, "title": title, "workflow": wf["version"], "pics_worth": round(w_pics, 4), "crew_worth": round(s["worth"], 4), "worth": round(w_pics + s["worth"], 4), "seconds": round(time.time() - t0), "state": s["state"], "video": folder,
                       "jobs": [{"id": j["id"], "model": j.get("model"), "state": j["state"], "worth": j["worth"]} for j in s["jobs"]], "report": s.get("report", "")}
    F.write(fmt, f"{out}/run.json", res); open(F.home(fmt, out, "frames.jpg"), "wb").write(frames(F.fact_moments(edl)))
    print(json.dumps({k: res[k] for k in ("worth", "pics_worth", "crew_worth", "seconds", "state")}), "\n", "\n".join(f"  {j['id']} {j['model']} {j['state']} ${j['worth']:.3f}" for j in res["jobs"])); return rid
def judge(fmt, rid):
    r = F.read(fmt, f"runs/{rid}/run.json"); edl = F.read(fmt, f"runs/{rid}/edl.json"); p = json.load(open(os.path.join(r["video"], "project.json"), encoding="utf-8")); items = F.fact_items(p)
    bad = F.fact_check(items, edl); meant = F.fact_items({"markers": {}, "end": 24, "tracks": [{"id": "picture", "items": [c for v in F.fact_calls(edl).values() for c in v]}]})
    sent, swhy = F.fact_score(meant, items, ["layout"]); code = round(max(0.0, sent - 0.5 * len(bad)), 2)
    tool("videos", {"open": os.path.basename(r["video"].rstrip("/\\"))}); plan_now(); cpic = frames(F.fact_moments(edl))
    E = F.examples(fmt); epics = [example_frames(fmt, e) for e in E]
    sc, ewhy, jw = blind(f"judge run {rid}", f"{len(E) + 1} upright 24 s text explainers of the same channel on DIFFERENT topics (kinetic typography on a dark background, a few simple pictures animated). Each picture holds 12 moments, one second after each beat. Judge each as a finished Short of this kind: readable with the sound off, the emphasised words land, the pictures support the words, nothing crowded or off screen, it looks finished.", [cpic] + epics)
    out = {"code": code, "code_why": f"built as code meant it: {swhy}; missing or wrong: {bad or 'nothing'}", "eye_crew": sc.get(0), "eye_examples": [sc.get(k + 1) for k in range(len(E))], "eye_why": ewhy, "judge_worth": round(jw, 4)}
    a, vw = ask(f"viewer {rid}", "haiku", "You are a viewer scrolling YouTube Shorts. You have never seen this video and know nothing about it.", "These are 12 moments of a Short, in order. Say honestly, as a viewer: where would you be confused, where bored, would you watch to the end? Answer with JSON only: {\"confusing\": [[moment number, \"why\"]], \"dull\": [[moment number, \"why\"]], \"would_finish\": true|false, \"one_line\": \"...\"}", [cpic])
    try: out["viewer"] = json_in(a)
    except ValueError: out["viewer"] = {"one_line": a[:300], "confusing": [], "dull": []}
    out["viewer_worth"] = round(vw, 4)
    ex = [x for x in out["eye_examples"] if x is not None]; gap = (sum(ex) / len(ex) if ex else 0) - (out["eye_crew"] or 0); reasons = []
    known = {(x["resource"], x["move"]) for e in E for p in F.read(fmt, f"examples/{e}/edl.json")["parts"] for x in p["pics"]}
    new = [f"{x['resource']} {x['move']}" for p in edl["parts"] for x in p["pics"] if (x["resource"], x["move"]) not in known]
    if new: reasons.append("pictures or moves no example had: " + ", ".join(new))
    if 0.6 < gap <= 1.5: reasons.append(f"grey zone: {gap:.1f} below the examples by eye")
    nv = sum(1 for d in os.listdir(F.home(fmt, "runs")) if (F.read(fmt, f"runs/{d}/run.json") or {}).get("workflow") == r["workflow"])
    if nv <= 3: reasons.append(f"run {nv} of workflow v{r['workflow']}: the first 3 always go to the owner")
    if out["viewer"].get("confusing"): reasons.append("the viewer was confused at " + ", ".join(str(x[0]) for x in out["viewer"]["confusing"][:3]))
    out["decision"] = "send back: " + "; ".join(bad) if bad else "send back (clearly below the examples)" if gap > 1.5 else ("hand to the human: " + "; ".join(reasons)) if reasons else "pass"
    F.write(fmt, f"runs/{rid}/judged.json", out); open(F.home(fmt, "runs", rid, "examples_frames.jpg"), "wb").write(epics[0]); print(json.dumps(out, ensure_ascii=False, indent=1)); return out
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("what"); ap.add_argument("format"); ap.add_argument("rest", nargs="*"); ap.add_argument("--examples", default="1,2"); ap.add_argument("--cands", default="code"); ap.add_argument("--title", default="crew video"); ap.add_argument("--dry", action="store_true"); g = ap.parse_args()
    if g.what == "add": n, proj, logs, inp, *media = g.rest; add(g.format, n, proj, logs, inp, media)
    elif g.what == "replay": replay(g.format, g.rest[0], g.examples.split(","), g.cands.split(","), g.dry)
    elif g.what == "choose": choose(g.format)
    elif g.what == "run": run(g.format, g.rest[0], g.rest[1], g.title, g.dry)
    elif g.what == "judge": judge(g.format, g.rest[0])
    elif g.what == "show": summary(F.read(g.format, f"replay/{g.rest[0]}.json")["rows"])
