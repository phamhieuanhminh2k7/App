# TWO NEW PARTS, built because four real reference videos needed them and nothing had them (24 December 2026). They join behind any cut film of the raw line (the pack's "cut").
#   CUTAWAYS        ref_clips    the user's other clips -> a sheet with one still of each, and how long each is            (data "clips")
#                   (check) ref_plan: the picker's list, "sentence words -> clip"
#   OWN SURFACE     ref_film     cut film + cutaways + the surface (letters, boxes, signs of the reference, as data) -> the finished short, a sheet, a check by numbers
# Loaded only by the test copy's launcher (NK_TOOLS); nothing in engine/ was changed. Everything drawn is letters and boxes; the clips are the user's own; no sound is made.
import json, os, re, sys
import programs, safe
from flow import Broke, content
from flow_tools import tool, CHECKS
from flow_tools_raw import CLIPS, data, folder, json_of, key_of, out, text_of
import flow_tools_pack as PK
HERE = os.path.dirname(os.path.abspath(__file__)); RUNS_CODE = False
def prog(*a, minutes=60):
    r = programs.run([programs.PY, os.path.join(HERE, "surface.py"), *a], minutes * 60, "the surface " + a[0], env=PK.LOW)
    if r.returncode: raise Broke((r.stdout[r.stdout.find("WRONG"):] if "WRONG" in r.stdout else (r.stderr.strip().splitlines() or ["it stopped without a word"])[-1])[:1500])
    return r.stdout
def given(job, key):
    """the newest JSON among what is read, or among this box's own things, that has this key"""
    T = [f.get("text") or "" for f in job.agent["fixed"]] + [job.read(x).get("text") or "" for x in job.used]
    for t in reversed(T):
        if f'"{key}"' not in t: continue
        try: d = json_of(t)
        except ValueError: continue
        if key in d: return d
    return None
@tool("ref_clips", "Looks at the user's other clips by code: one still from the middle of each, and its length")
def ref_clips(job, maker):
    F = [f for x in job.used for f in job.read(x).get("files") or [] if f.lower().endswith(CLIPS)]
    if not F: raise Broke("no other clips were given: this workflow lays them over your voice", True)
    d = folder(job, "clips " + key_of(*F)); f = os.path.join(d, "clips.json")
    if not os.path.isfile(f):
        safe.write_json(os.path.join(d, "list.json"), F)
        with safe.heavy("stills of the clips"): job.tell("Looks at your clips"); prog("clips", d)
    C = safe.read_json(f); return out(job, "\n".join(f"clip {c['n']}: {c['long']:.1f} s" for c in C), [os.path.join(d, x) for x in sorted(os.listdir(d)) if x.startswith("sheet ")], {"clips": f}, f"{len(C)} clips")
def told(job, answers, plan):
    b, c = data(job, "base"), data(job, "clips")
    if not b or not c: return ["the cut film or the clips are not there yet"]
    f = os.path.join(folder(job), f"cutaways {key_of(json.dumps(plan, sort_keys=True))}.json"); safe.write_json(f, plan)
    try: prog("check", b, c, f)
    except Broke as e: return [x.strip() for x in str(e).replace("WRONG:", "").splitlines() if x.strip()][:14]
    return []
def check_plan(job, answers):
    for t in answers.values():
        try: d = json_of(t or "")
        except ValueError: continue
        if "cutaways" in d: return told(job, answers, d)
    return ['the answer holds no JSON object with "cutaways"'] if not job.mode else []
CHECKS["ref_plan"] = check_plan
@tool("ref_film", "Makes the finished short: your clips over the voice, the subtitles and signs in the letters and boxes of the video you showed")
def ref_film(job, maker):
    b, c = data(job, "base"), data(job, "clips"); p = given(job, "cutaways") or {"cutaways": []}; s = given(job, "captions")
    if s is None: raise Broke("the surface (letters, boxes, signs) is not there", True)
    q = {"base": b, "clips": c, "cutaways": p["cutaways"], "surface": s, "seen": data(job, "seen")}; f = os.path.join(folder(job), f"surface {key_of(json.dumps(q, sort_keys=True))}.json"); safe.write_json(f, q); to = f[:-5] + ".mp4"
    if not os.path.isfile(to[:-4] + ".check.txt"):
        with safe.heavy("making the short in its own surface"): job.tell("Makes the short"); prog("film", f, to, minutes=120); PK.run("pack", "loud", to)
    t = text_of(to[:-4] + ".check.txt"); return out(job, t, [to[:-4] + ".sheet.jpg"], {"film": to, "base": b}, t.splitlines()[0], video=content(t, [to], {"film": to, "base": b}))
# ---------- the base "Just watch" stops for good when one written line still has no room after the editor's single correction. Here such a line is laid low, or left out, and NAMED (the run goes on).
import flow_tools_watch as WA
_edit_file = WA.edit_file
def coping(job):
    e = WA.last_json(WA.read_all(job), "cuts")
    if not e: return _edit_file(job)
    whole = WA.whole(job, e); low, gone = set(), []
    for _ in range(12):
        try: WA.prog("quiet", "check", WA.written(job, "tried", whole), minutes=10); break
        except Broke as x:
            bad = sorted({int(n) for n in re.findall(r"line (\d+) ", str(x))}, reverse=True)
            if not bad: raise
            L = whole["lines"]
            for n in bad:
                if n > len(L): continue
                l = L[n - 1]; k = l["say"]
                if k not in low: low.add(k); l["place"] = "low"; l["to"] = round(l["to"] + .1, 2)
                else: gone.append(k); del L[n - 1]
    if low: job.tell(f"{len(low) - len(gone)} lines laid low" + (f"; left out, no room: {', '.join(gone)}" if gone else ""))
    return WA.written(job, "watch edit", whole)
WA.edit_file = coping
