# RAW FOOTAGE -> SHORT: the code tools of every workflow of this line (24 December 2026). The work is done by research/raw to short/kit (CARD.md there); each call is a program
# of its own, because the kit's files have plain names (cut, check, make) and its two libraries lie outside the app. Loaded by its line at the end of engine/flow_tools.py.
#   raw_see    the person's clips -> what is in them, second by second, and sheets of stills for the eyes      (gives a data line "seen")
#   raw_said   what the eyes said about the stills ("7 | a man holds a fan") -> the same text with it
#   raw_cut    the cutter's plan (JSON with "keep", "drop", "pace"...) -> the upright cut film, its log and its words with their new seconds   (data "base")
#   raw_look   the editor's edit (JSON with "look", "moves", "things"...) -> stills of every move, thing and turn
#   raw_film   the edit -> the finished short, the log of places
#   raw_check  the finished short -> faults by numbers, and their stills
# Checks of the agents' answers, nothing drawn: raw_plan (of the cutter), raw_edit (of the editor).
import hashlib, json, os, re, shutil, subprocess, sys
import safe
from flow import Broke, content
from flow_tools import tool, CHECKS
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); KIT = os.path.join(APP, "research", "raw to short", "kit"); CLIPS = (".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi")
RUNS_CODE = False                                                              # plans and edits are data
def folder(job, *more): d = os.path.join(job.run.folder, "flow", "raw", *more); os.makedirs(d, exist_ok=True); return d
def data(job, key): return next((d[key] for x in job.used for d in [job.read(x).get("data")] if isinstance(d, dict) and d.get(key)), None)
def key_of(*a): return hashlib.sha256("|".join(map(str, a)).encode()).hexdigest()[:8]
def kit(program, *a, ok=(0,), minutes=60):
    """runs one program of the kit -> what it printed; WRONG lines of it are told as they are"""
    r = subprocess.run([sys.executable, os.path.join(KIT, program + ".py"), *map(str, a)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=minutes * 60, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if r.returncode not in ok: raise Broke((r.stdout[r.stdout.find("WRONG"):] if "WRONG" in r.stdout else (r.stderr.strip().splitlines() or ["it stopped without a word"])[-1])[:1500])
    return r.stdout
def json_of(t):
    m = re.search(r"```(?:json)?[ \t]*\n(.*?)\n[ \t]*```", t, re.S | re.I); t = m[1] if m else t; a, b = t.find("{"), t.rfind("}")
    if a < 0 or b < a: raise ValueError("there is no JSON object in the answer, from { to }")
    try: return json.loads(t[a:b + 1])
    except ValueError as e: raise ValueError(f"it is no valid JSON: {e}") from None
def answer(job, mark):
    """the last text that is read and has this mark: the plan, the edit"""
    T = [t for x in job.used for t in [job.read(x).get("text") or ""] if re.search(mark, t)]
    if not T: raise Broke("the plan is not among what this step reads", True)
    try: return json_of(T[-1])
    except ValueError as e: raise Broke(str(e)) from None
PLAN, EDIT = r'"(keep|drop|pace)"\s*:', r'"(moves|things|turns)"\s*:'
def written(job, name, d): f = os.path.join(folder(job), f"{name} {key_of(json.dumps(d, sort_keys=True))}.json"); safe.write_json(f, d, None); return f
def out(job, text, files=(), data=None, said="", **by): Q = job.run.Q; return {**{g: by.get(Q[g]["kind"]) or content(text, files, data) for g in job.gives}, "said": said}
def text_of(f):
    with open(f, encoding="utf-8") as h: return h.read()
def sheets(d): return [os.path.join(d, "stills", x) for x in sorted(os.listdir(os.path.join(d, "stills")), key=lambda x: int((re.findall(r"\d+", x) or [0])[0])) if x.endswith(".jpg")]

@tool("raw_see", "Watches the person's raw clips by code: words with their seconds, pauses, um, face and hands, camera, shot changes, and sheets of stills")
def raw_see(job, maker):
    F = [f for x in job.used for f in job.read(x).get("files") or [] if f.lower().endswith(CLIPS)]
    if not F: raise Broke("no raw video was given", True)
    d = folder(job, "seen " + key_of(*[(f, os.path.getsize(f)) for f in F])); raw, told = F[0], ""
    if not os.path.isfile(os.path.join(d, "seen.json")):
        with safe.heavy("watching raw footage"):
            if len(F) > 1: job.tell("Joins the clips"); raw = os.path.join(d, "raw.mp4"); told = kit("see", "join", raw, *F)
            job.tell("Listens and looks"); kit("see", raw, d)
        with open(os.path.join(d, "clips.txt"), "w", encoding="utf-8") as h: h.write(told)
    told = text_of(os.path.join(d, "clips.txt")) if os.path.isfile(os.path.join(d, "clips.txt")) else ""; t = text_of(os.path.join(d, "seen.txt")); return out(job, (f"The clips, joined in this order:\n{told}\n" if told else "") + t, sheets(d), {"seen": d}, t.splitlines()[1][:160])
@tool("raw_said", "Puts what the eyes said about each still into the list of seconds")
def raw_said(job, maker):
    d = data(job, "seen"); T = "\n".join(t for x in job.used for t in [job.read(x).get("text") or ""] if re.search(r"^\W*\d+\s*\|", t, re.M) and "SECOND BY SECOND" not in t)
    if not d or not T: raise Broke("the stills, or what was said about them, are not there", True)
    f = os.path.join(d, "said.txt")
    with open(f, "w", encoding="utf-8") as h: h.write(T)
    r = kit("see", "said", d, f).strip(); return out(job, text_of(os.path.join(d, "seen.txt")), [], {"seen": d}, r)
@tool("raw_cut", "Cuts the raw footage by the plan: dead air, um and repeats go, no word is cut, the frame is upright and follows the face")
def raw_cut(job, maker):
    d, p = data(job, "seen"), answer(job, PLAN); f = written(job, "plan", p); base = os.path.join(folder(job), f"cut {key_of(d, json.dumps(p, sort_keys=True))}.mp4")
    if not os.path.isfile(base[:-4] + ".cut.txt"):
        with safe.heavy("cutting raw footage"): job.tell("Cuts"); kit("cut", d, f, base)
    t = text_of(base[:-4] + ".cut.txt"); return out(job, t, [base], {"base": base, "seen": d}, t.splitlines()[0])
def edit_of(job): b = data(job, "base"); e = answer(job, EDIT); return b, e, written(job, "edit", e)
@tool("raw_look", "Draws stills of every move, thing and turn of the edit, before the film is made")
def raw_look(job, maker):
    b, e, f = edit_of(job); png = f[:-5] + ".jpg"; job.tell("Draws the stills"); t = kit("make", "look", b, f, png); return out(job, t, [png], {"base": b}, "one sheet of the moments that matter")
@tool("raw_film", "Makes the finished short from the cut film and the edit, with the log of places")
def raw_film(job, maker):
    b, e, f = edit_of(job); to = os.path.join(folder(job), f"short {key_of(b, json.dumps(e, sort_keys=True))}.mp4")
    if not os.path.isfile(to[:-4] + ".sheet.jpg"):
        with safe.heavy("making a short from raw footage"): job.tell("Makes the film"); kit("make", "film", b, f, to, minutes=120)
    t = text_of(to[:-4] + ".places.txt"); return out(job, t, [to[:-4] + ".sheet.jpg"], {"base": b, "film": to}, "the short is made", video=content(t, [to], {"base": b, "film": to}))
@tool("raw_check", "Looks at the finished short by numbers: face free, words whole, captions readable, no dead stretch, not too busy")
def raw_check(job, maker):
    f = data(job, "film")
    if not f: raise Broke("the finished short is not there", True)
    job.tell("Checks the film"); kit("check", f, ok=(0, 2)); t = text_of(f[:-4] + ".check.txt"); n = len(re.findall(r"^FAULT", t, re.M)); return out(job, t, [f[:-4] + ".check.jpg"], {"film": f}, f"{n} faults" if n else "no fault found by numbers")
def checked(job, answers, mark, name, *a):
    t = next((x for x in answers.values() if re.search(mark, x or "")), None)
    if t is None: return [f"there is no JSON of the {name}"] if not job.mode else []
    try: d = json_of(t)
    except ValueError as e: return [str(e)]
    where = data(job, a[1])
    if not where: return [f"what the {name} works on is not there yet"]
    try: kit(a[0], "check", where, written(job, name + " tried", d), minutes=10)
    except Broke as e: return [x.strip() for x in str(e).splitlines() if x.strip()][:12]
    return []
CHECKS["raw_plan"] = lambda job, answers: checked(job, answers, PLAN, "plan", "cut", "seen")
CHECKS["raw_edit"] = lambda job, answers: checked(job, answers, EDIT, "edit", "make", "base")
