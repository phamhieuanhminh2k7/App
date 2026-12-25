# JUST WATCH and DO AS MY BODY DOES (raw footage -> short, kinds 6 and 5): footage in which nobody, or hardly anybody, speaks (24 December 2026). The work is done by
# research/raw to short/watch/tool (eyes.py sees without words, quiet.py makes the short); every second anywhere is a second of the RAW film. Loaded by its line at the end of engine/flow_tools.py.
#   watch_see    the raw film -> numbered stills at the moments something changes, and the form for the eyes        (gives a data line "watched")
#   watch_said   what the eyes said about the stills -> stretches with a name, their seconds, the subject's size and place, the sound
#   watch_close  the chooser's pieces ("cuts") -> one finer sheet for each, two seconds longer on both sides
#   watch_look   the edit -> stills of every piece's first and last picture and of everything laid on it
#   watch_film   the edit -> the short, what lies where, its check by numbers
# Checks of the agents' answers, nothing drawn: watch_plan (the chooser), watch_edit (the editor).
import json, os, re
import programs, safe
from flow import Broke
from flow_tools import tool, CHECKS
from flow_tools_raw import CLIPS, data, folder, json_of, key_of, out, text_of, written
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HOME = os.path.join(APP, "research", "raw to short", "watch", "tool")
RUNS_CODE = False                                                              # plans, edits and skins are data
def prog(name, *a, minutes=60):
    r = programs.run([programs.PY, os.path.join(HOME, name + ".py"), *a], minutes * 60, "the watching " + name); t = r.stdout or ""
    if r.returncode: raise Broke((t[t.find("WRONG"):] if "WRONG" in t else (r.stderr.strip().splitlines() or ["it stopped without a word"])[-1])[:1500])
    return t
def last_json(texts, key):
    G = []
    for t in texts:
        for m in [t, *re.findall(r"```(?:json)?[ \t]*\n(.*?)\n[ \t]*```", t or "", re.S | re.I)]:
            try: d = json_of(m or "")
            except ValueError: continue
            if isinstance(d, dict) and d.get(key): G.append(d)
    return G[-1] if G else None
def read_all(job): return [job.read(x).get("text") or "" for x in job.used]
def whole(job, e):
    """the edit as quiet.py wants it: the raw film, what was seen and the person's skin are put in by code, never by an agent"""
    d = data(job, "watched"); s = last_json(read_all(job), "colours"); w = os.path.join(d, "words.json"); e = {k: v for k, v in e.items() if k not in ("raw", "seen", "skin", "words", "limits")}
    if s: e["skin"] = s
    if e.pop("captions", None) and os.path.isfile(w): e["words"] = w
    return {**e, "raw": safe.read_json(os.path.join(d, "code.json"), {}).get("raw"), "seen": d}

@tool("watch_see", "Looks at a film without words by code: movement, stillness, sound; picks the stills worth looking at")
def watch_see(job, maker):
    F = [f for x in job.used for f in job.read(x).get("files") or [] if f.lower().endswith(CLIPS)]
    if not F: raise Broke("no raw video was given", True)
    f = F[0]; d = folder(job, "watched " + key_of(f, os.path.getsize(f)))
    if not os.path.isfile(os.path.join(d, "code.json")):
        with safe.heavy("looking at footage without words"): job.tell("Looks at the film"); told = prog("eyes", "look", f, d); job.tell("Listens whether anybody speaks"); prog("eyes", "hear", d)
    else: told = "DONE it was looked at before"
    S = os.path.join(d, "stills"); P = [os.path.join(S, x) for x in sorted(os.listdir(S), key=lambda x: int((re.findall(r"\d+", x) or [0])[0])) if x.endswith(".jpg")]; return out(job, "The numbered stills of the film.\n" + told.strip().splitlines()[-1], P, {"watched": d}, told.strip().splitlines()[-1][5:160])
@tool("watch_said", "Turns what the eyes said about the stills into named stretches with their seconds")
def watch_said(job, maker):
    d = data(job, "watched"); T = "\n".join(t for t in read_all(job) if re.search(r"^\W*\d+\s*\|", t, re.M))
    if not d or not T: raise Broke("the stills, or what was said about them, are not there", True)
    f = os.path.join(d, "said.txt"); safe.write_text(f, T); r = prog("eyes", "said", d, f); return out(job, text_of(os.path.join(d, "watch.txt")), [], {"watched": d}, r.strip()[:160])
@tool("watch_close", "Draws a finer sheet of stills for each chosen piece, to find the exact second in and out")
def watch_close(job, maker):
    d = data(job, "watched"); p = last_json(read_all(job), "cuts")
    if not d or not p: raise Broke("the chosen pieces are not there", True)
    long = safe.read_json(os.path.join(d, "code.json"), {})["long"]; P, T = [], []
    for k, c in enumerate(p["cuts"], 1):
        a, b = max(0, c["at"][0] - 2), min(long, c["at"][1] + 2); step = max(.5, round((b - a) / 23, 1)); prog("eyes", "close", d, f"{a:.1f}", f"{b:.1f}", f"{step}"); f = os.path.join(d, f"close {a:g}-{b:g}.jpg"); f = f if os.path.isfile(f) else max((os.path.join(d, x) for x in os.listdir(d) if x.startswith("close ")), key=os.path.getmtime); g = os.path.join(d, f"piece {k}.jpg"); os.replace(f, g); P.append(g); T.append(f"piece {k}: planned {c['at'][0]} to {c['at'][1]} | {c.get('why', '')}")
    return out(job, "One sheet for each piece, in order; the seconds stand above the stills.\n" + "\n".join(T), P, {"watched": d}, f"{len(P)} finer sheets")
def edit_file(job):
    e = last_json(read_all(job), "cuts")
    if not e: raise Broke("the edit is not among what this step reads", True)
    return written(job, "watch edit", whole(job, e))
@tool("watch_look", "Draws stills of the edit before the film is made")
def watch_look(job, maker):
    f = edit_file(job); png = f[:-5] + ".jpg"; job.tell("Draws the stills")
    t = prog("quiet", "look", f, png, "--quick")                               # from the small pictures kept by watch_see: light, nobody has to wait
    return out(job, t, [png], {"watched": data(job, "watched")}, "stills of every piece and everything on it")
@tool("watch_film", "Makes the short: few long pictures, the place's own sound, and what was decided to stand on it")
def watch_film(job, maker):
    f = edit_file(job); to = f[:-5] + ".mp4"
    if not os.path.isfile(to[:-4] + ".check.txt"):
        with safe.heavy("making a short without words", sort="render"): job.tell("Makes the film"); prog("quiet", "film", f, to, minutes=120)
    t = text_of(to[:-4] + ".places.txt") + "\nCHECK BY NUMBERS\n" + text_of(to[:-4] + ".check.txt"); from flow import content
    return out(job, t, [to[:-4] + ".sheet.jpg"], {"film": to}, "the short is made", video=content(t, [to], {"film": to}))
def tried(job, answers, plan):
    e = last_json(list(answers.values()), "cuts")
    if e is None: return ["the answer holds no valid JSON object with \"cuts\""] if not job.mode else []
    if not data(job, "watched"): return ["what was seen is not there yet"]
    if plan: e = {"cuts": [{k: v for k, v in c.items() if k in ("at", "why", "below")} for c in e["cuts"]], "frame": e.get("frame") or None, "long": e.get("long") or [30, 45]}
    try: prog("quiet", "check", written(job, "tried", whole(job, e)), minutes=10)
    except Broke as x: return [l.strip() for l in str(x).splitlines() if l.strip()][:12]
    return []
CHECKS["watch_plan"] = lambda job, answers: tried(job, answers, True)
CHECKS["watch_edit"] = lambda job, answers: tried(job, answers, False)
