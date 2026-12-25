# A DAY IN PIECES (raw footage -> short, kind 3): what this workflow needs beside engine/flow_tools_raw.py (24 December 2026). The drawing is done by research/raw to short/kit (lasting.py, compare.py).
#   day_edit     the person's look + the lower part + the laid-in things + the captions -> ONE edit that raw_look and raw_film read; a row that cannot be done is left out and named
#   day_compare  the finished short -> a sheet (a still every 2 seconds, the original above) and its numbers against the person's limits
# Checks of the agents' answers, nothing drawn: day_person (rules with a video and second each, and a look the kit takes), day_part (one agent's JSON of the edit, tried on the cut film).
import json, os, re
import safe
from flow import Broke, content
from flow_tools import tool, CHECKS
from flow_tools_raw import data, folder, key_of, kit, out, text_of, written, json_of
RUNS_CODE = False
KEYS = ("moves", "things", "turns", "lasting", "captions")
def found(job, has, answers=None):
    """the last JSON among what is read (or answered) that has one of these keys"""
    R = []
    for t in (answers.values() if answers is not None else [job.read(x).get("text") or "" for x in job.used]):
        try: d = json_of(t or "")
        except ValueError: continue
        if isinstance(d, dict) and any(k in d for k in has): R.append(d)
    return R[-1] if R else None
def look_of(job, answers=None):
    d = found(job, ("change",), answers)
    if d is None: raise Broke("the person's look is not among what this step reads: a JSON with \"base\" and \"change\"", True)
    f = os.path.join(folder(job), f"look {key_of(json.dumps(d, sort_keys=True))}.json"); os.path.isfile(f) or safe.write_json(f, d, None); kit("compare", "look", f, minutes=5); return f
def tried(job, edit): return kit("make", "check", data(job, "base"), written(job, "edit tried", edit), minutes=10)
def fits(job, e):
    try: tried(job, {**e, "moves": [], "things": []}); return True
    except Broke: return False
def earlier(job):
    """the edits this video was already drawn with, the newest first"""
    d = folder(job); F = sorted((os.path.join(d, x) for x in os.listdir(d) if re.fullmatch(r"edit [0-9a-f]{8}\.json", x)), key=os.path.getmtime, reverse=True)
    for f in F:
        with open(f, encoding="utf-8") as h: x = json.load(h)
        if x.get("lasting"): yield x
def day_person(job, answers):
    t = "\n".join(x or "" for x in answers.values()); bad = []
    R = re.findall(r"^\W*([ANP]\d)\b.*$", t, re.M); L = [x for x in t.splitlines() if re.match(r"\W*[ANP]\d\b", x)]
    if len(R) < 6: bad.append(f"only {len(R)} rules are found; each stands on a line of its own and begins with its name (A1, N1, P1)")
    bad += [f"rule {re.search(r'[ANP]\d', x)[0]} names no video and second that shows it (like \"cfc32bf3 @ 1-6\")" for x in L if not re.search(r"\b[0-9a-f]{4,8}\b", x)][:6]
    try: look_of(job, answers)
    except (Broke, ValueError) as e: bad.append(str(e)[:400])
    return bad
CHECKS["day_person"] = day_person
def day_part(job, answers):
    d = found(job, KEYS, answers)
    if d is None: return ["the answer holds no valid JSON object with " + ", ".join(f'"{k}"' for k in KEYS)] if not job.mode else []
    if not data(job, "base"): return ["the cut film is not there yet"]
    try: tried(job, {"look": look_of(job), **{k: d[k] for k in KEYS if k in d}})
    except Broke as e: return [x.strip() for x in str(e).splitlines() if x.strip()][:12]
    return []
CHECKS["day_part"] = day_part
@tool("day_edit", "Puts the lower part, the laid-in things and the captions together into one edit in the person's look; what cannot be done is left out and named")
def day_edit(job, maker):
    e, gone = {"look": look_of(job)}, []
    for t in [job.read(x).get("text") or "" for x in job.used]:
        try: d = json_of(t)
        except ValueError: continue
        if isinstance(d, dict): e.update({k: d[k] for k in KEYS if k in d})
    if "lasting" not in e: raise Broke("the lower part is not among what this step reads", True)
    e.setdefault("moves", []); e.setdefault("things", []); e.setdefault("turns", "auto")
    for _ in range(8):
        try: tried(job, e); break
        except Broke as w:
            if "lasting" in str(w) and not any("the lower part" in g for g in gone):      # a remark was answered so that nothing grows any more: the newest one that could be drawn in this video stands in
                old = next((x for x in earlier(job) if x["lasting"] != e["lasting"] and fits(job, {**e, "lasting": x["lasting"]})), None)
                if old: gone.append(f"the lower part as it was given last ({str(w)[:200]}); the one before it stands in"); e["lasting"] = old["lasting"]; continue
            m = re.search(r"\b(move|thing) (\d+)", str(w)); K = m and e[m[1] + "s"]
            if not m or int(m[2]) > len(K): raise
            gone.append(f"{m[1]} {json.dumps(K.pop(int(m[2]) - 1), ensure_ascii=False)[:160]}: {str(w)[:220]}")
    else: raise Broke("the edit still cannot be done after eight rows were left out")
    return out(job, "```json\n" + json.dumps(e, ensure_ascii=False, indent=1) + "\n```" + ("\nLEFT OUT, because it cannot be done:\n- " + "\n- ".join(gone) if gone else ""), [], {"base": data(job, "base")}, f"{len(e['things'])} things, {len(e['moves'])} moves" + (f"; {len(gone)} left out" if gone else ""))
@tool("day_compare", "Lays the finished short under the original, a still every two seconds, and counts its moves and still seconds against the person's limits")
def day_compare(job, maker):
    f = data(job, "film")
    if not f: raise Broke("the finished short is not there", True)
    job.tell("Lays the original above the short"); png = f[:-4] + ".beside.jpg"
    with safe.heavy("stills of the short beside the original", sort="stills"): kit("compare", "sheet", png, f)
    t = kit("compare", "count", f, minutes=5).strip(); return out(job, "NUMBERS OF THE SHORT\n" + t, [png], {"film": f}, t.splitlines()[0][:150])
