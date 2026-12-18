# Builds a format from accepted videos, and takes it apart.
#   python tools/format_build.py add <format> <n> <project folder> <logs folder> <input.md> <media files...>   (an accepted video becomes example n)
#   python tools/format_build.py apart <format> [--model opus]     (once per format: the kinds of job, fixed or variable, what waits for what)
# The test copy of the app is chosen with FORMAT_APP=<its cache/app.json> (only the replay and the run need an app).
import os, sys, json, argparse
from format_lib import formats, ask, json_in, book
TAKE_APART = """You take apart one kind of video (a FORMAT) that a flagship model made a few times, so that cheaper agents and code can make it from now on.
You get, for each accepted example: what went in (the idea and what happens in the material), the owner's words (the brief and the notes after),
what the flagship said while it worked, and the finished video as a short list (shots with their source seconds, camera and cut-outs, effects and
ways in, captions, sounds), plus the edit list code read out of it.

Find the JOBS the video is made of. A job owns one or more of these and nothing else: cut (which source seconds, order, lengths), aim (camera,
punch-ins, cut-outs of a piece of the picture), captions, fx (effects and ways into shots), sound. For each job say:
- fixed or variable: FIXED = the same in every example up to the numbers an edit list gives (code or a template can do it, no model);
  VARIABLE = depends on the material or the story (a model must decide). Be strict: a job is fixed only if the examples show the same rule.
- needs: which jobs must be done first.
- eyes: does it need to look at the picture to be right (aiming at a chat line, reading what is on screen)?
- rule: for a fixed job, the rule in one or two lines with its numbers (as code would apply it); for a variable job, what the model must decide.
- sure: "sure" when every example agrees and the owner's notes confirm it, "unsure" when it rests on one example or the examples differ.
Also write, for EACH example, the edit list with "show": for each shot, in a few words, what the shot must show (the chat line, the name, the
results row, the ejection, the reveal text), so an aimer who never saw the example can aim at it. And the style in short lines, each marked sure/unsure.

Answer with JSON only:
{"jobs": [{"id": "cut|aim|captions|fx|sound", "what": "...", "fixed": true|false, "needs": [...], "eyes": true|false, "rule": "...", "sure": "sure|unsure", "why": "..."}],
 "show": {"<example n>": ["what shot 1 shows", "what shot 2 shows", ...]},
 "style": [{"line": "...", "sure": "sure|unsure", "from": "which example or note"}],
 "open_questions": ["what the examples cannot tell yet, to try out in the next videos"]}"""
def told(lines, most=60):
    """what the flagship said and did, short: its own sentences and the names of its tools"""
    out = []
    for o in lines:
        if o["what"] == "claude":
            for c in (o.get("says") if isinstance(o.get("says"), list) else []):
                if c.get("type") == "text": out.append("SAID: " + c["text"][:300])
                elif c.get("type") == "tool_use": out.append("DID: " + c["name"].replace("mcp__editor__", "") + " " + json.dumps(c.get("input"), ensure_ascii=False)[:160])
    S = []; [S.append(x) for x in out if not S or S[-1] != x]; return S[:most]
def apart(fmt, model):
    out = []
    for n in formats.examples(fmt):
        d = formats.home(fmt, "examples", n); L = [json.loads(l) for l in open(os.path.join(d, "session.jsonl"), encoding="utf-8")]; N = formats.read(fmt, f"examples/{n}/notes.json")
        cl = formats.read(fmt, f"examples/{n}/cutlist.json"); edl = formats.edl_of(cl)
        out.append(f"=== EXAMPLE {n}\nINPUT\n{formats.read(fmt, f'examples/{n}/input.md')}\nTHE OWNER'S BRIEF\n{(N['brief'] or {}).get('text', '')}\nTHE OWNER'S NOTES AFTER\n" + "\n".join("- " + x["text"] for x in N["notes"]) +
                   "\nWHAT THE FLAGSHIP SAID AND DID\n" + "\n".join(told(L)) + "\nTHE VIDEO AS A SHORT LIST\n" + json.dumps({k: cl[k] for k in ("total", "styles", "shots", "texts", "sounds")}, ensure_ascii=False) + "\nTHE EDIT LIST (read by code)\n" + json.dumps(edl, ensure_ascii=False))
    a, w = ask(f"take apart {fmt}", model, TAKE_APART, "\n\n".join(out), effort="medium"); d = json_in(a)
    formats.write(fmt, "jobs.json", {"model": model, "worth": round(w, 4), "jobs": d["jobs"], "open_questions": d.get("open_questions", [])})
    for n, show in d.get("show", {}).items():
        if n in formats.examples(fmt):
            e = formats.edl_of(formats.read(fmt, f"examples/{n}/cutlist.json"))
            for s, x in zip(e["shots"], show): s["show"] = x
            formats.write(fmt, f"examples/{n}/edl.json", e)
    formats.write(fmt, "style.md", "# The style of this format (from the take-apart; each line sure or unsure)\n\n" + "\n".join(f"- {s['line']} ({s['sure']}; {s.get('from', '')})" for s in d.get("style", [])) +
                  "\n\n## Not known yet (try out in the next videos)\n" + "\n".join(f"- {q}" for q in d.get("open_questions", [])) + "\n")
    print(json.dumps(d["jobs"], ensure_ascii=False, indent=1)); print(f"take-apart: ${w:.3f}")
def choose(fmt, why="first workflow from the replay tests"):
    """the workflow from the replay tests: for each job the cheapest candidate within the noise of the flagship, with its numbers"""
    from format_replay import summary
    from format_replay import rules, AIM_HOW
    J = []; texts = {"edl": "(written by tools/format_replay.py edl_prompt at the job's level: the cut, caption and fx rules of jobs.json; L2 adds one accepted edit list)", "aim": "THE RULES\n" + rules(fmt, "aim") + "\n\n" + AIM_HOW,
                     "captions": "code: formats.caption_calls", "sound": "code: formats.sound_calls", "fx": "code: inside formats.shot_calls"}
    for job in ("edl", "aim", "captions", "fx", "sound"):
        rows = (formats.read(fmt, f"replay/{job}.json") or {}).get("rows", [])
        if not rows: continue
        v = summary(rows); p = v["pick"]
        if job == "aim" and p["level"] == "L1": texts["aim"] = "THE RULES\n" + rules(fmt, "aim")
        J.append({"id": job, "who": p["who"], "level": p["level"], "price": p["price"], "score": p["score"], "verdict": v["verdict"], "yardstick": v["yardstick"], "runs": len(rows), "text": texts[job],
                  "owns": formats.OWNS.get(job, "the edit list: which seconds, order, lengths, what each shot shows, captions, hits")})
    n = formats.save_workflow(fmt, {"jobs": J, "check": False, "review": False, "caption_style": None, "notes": "", "hand_to_human": __import__("format_judge").RULE}, why); print(f"workflow v{n}:"); [print(f"  {j['id']}: {j['who']} {j['level']} ${j['price']:.3f}, {j['score']}/10 - {j['verdict']}") for j in J]
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("what"); ap.add_argument("format"); ap.add_argument("rest", nargs="*"); ap.add_argument("--model", default="opus"); ap.add_argument("--channel", default=""); ap.add_argument("--about", default=""); g = ap.parse_args()
    if g.what == "add":
        n, proj, logs, inp, *media = g.rest; formats.create(g.format, g.channel, g.about); d = formats.add_example(g.format, n, proj, logs, inp, media)
        c = formats.read(g.format, f"examples/{n}/cost.json"); book(f"flagship example {n} ({g.format})", c["flagship"], model="opus", kind="flagship"); print(d, c)
    elif g.what == "apart": apart(g.format, g.model)
    elif g.what == "choose": choose(g.format)
