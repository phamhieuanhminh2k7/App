# FINDING A FAULT (raw footage -> short, kind 2): what this workflow needs beside engine/flow_tools_raw.py (24 December 2026). The work is done by research/raw to short/fault/tool (film.py, quiet.py) on the kit.
#   fault_quiet  every silence of the raw film measured: wait (the machine is asked and has not answered: kept), work, dead
#   fault_cut    as raw_cut; a stretch given in seconds stays whole
#   fault_grid   the cut film in stills with a grid of tenths: eyes read off where the small things are
#   fault_edit   the person's look + the laid-in things + the captions -> ONE edit; a row that cannot be done is left out and named
#   fault_look, fault_film   as raw_look and raw_film, with the magnifier, the numbered attempts and the persons' own letters
# Checks of the agents' answers, nothing drawn: fault_person (rules with a video and second each; a look the film takes), fault_plan (the cut can be done, 45 to 60 s, no wait cut into), fault_part (one agent's JSON of the edit, tried on the cut film).
import json, os, re
import programs, safe
from flow import Broke
from flow_tools import tool, CHECKS
from flow_tools_raw import APP, PLAN, data, folder, key_of, kit, out, text_of, written, json_of, answer
from flow import content
RUNS_CODE = False                                                              # plans, looks and edits are data
OWN = os.path.join(APP, "research", "raw to short", "fault", "tool"); KEYS = ("moves", "things", "captions")
def own(program, *a, minutes=60):
    r = programs.run([programs.PY, os.path.join(OWN, program + ".py"), *a], minutes * 60, "the fault tool " + program)
    if r.returncode: raise Broke((r.stdout[r.stdout.find("WRONG"):] if "WRONG" in r.stdout else (r.stderr.strip().splitlines() or ["it stopped without a word"])[-1])[:1500])
    return r.stdout
def found(texts, has):
    """the last JSON among these texts that has one of these keys"""
    R = []
    for t in texts:
        try: d = json_of(t or "")
        except ValueError: continue
        if isinstance(d, dict) and any(k in d for k in has): R.append(d)
    return R[-1] if R else None
def read(job): return [job.read(x).get("text") or "" for x in job.used]
def look_of(job, texts=None):
    d = found(texts if texts is not None else read(job), ("change",))
    if d is None: raise Broke("the person's look is not there: a JSON with \"base\" and \"change\"", True)
    k = key_of(json.dumps(d, sort_keys=True)); src = os.path.join(folder(job), f"person {k}.json"); f = os.path.join(folder(job), f"look {k}.json")
    if not os.path.isfile(f): safe.write_json(src, d, None); own("film", "looks", src, f, minutes=5)
    return f
def lines_of(e): return [x.strip() for x in str(e).splitlines() if x.strip()][:12]
def fault_person(job, answers):
    t = "\n".join(x or "" for x in answers.values()); L = [x for x in t.splitlines() if re.match(r"\W*[ANP]\d\b", x)]; bad = []
    if len(L) < 6: bad.append(f"only {len(L)} rules are found; each stands on a line of its own and begins with its name (A1, N1, P1)")
    bad += [f"rule {re.search(r'[ANP]\d', x)[0]} names no video and second that shows it (like \"d9d6a1c1 @ 53\")" for x in L if not re.search(r"\b[0-9a-f]{4,8}\b", x)][:6]
    try: look_of(job, list(answers.values()))
    except (Broke, ValueError) as e: bad.append(str(e)[:400])
    return bad
CHECKS["fault_person"] = fault_person
def fault_plan(job, answers):
    t = next((x for x in answers.values() if re.search(PLAN, x or "")), None)
    if t is None: return ["there is no JSON of the plan"] if not job.mode else []
    try: d = json_of(t)
    except ValueError as e: return [str(e)]
    seen = data(job, "seen")
    if not seen: return ["what was seen in the clips is not there yet"]
    f = written(job, "plan tried", d)
    try: r = own("cutting", "check", seen, f, minutes=10)
    except Broke as e: return lines_of(e)
    n = re.search(r"TOGETHER ([\d.]+) s", r); bad = [f"the film would be {float(n[1]):.0f} seconds long; 45 to 60 are wanted"] if n and not 45 <= float(n[1]) <= 60.9 else []
    try: own("quiet", "plan", seen, f, minutes=10)
    except Broke as e: bad += lines_of(e)
    return bad
CHECKS["fault_plan"] = fault_plan
def tried(job, edit): return own("film", "check", data(job, "base"), written(job, "edit tried", edit), minutes=10)
def fault_part(job, answers):
    d = found(answers.values(), KEYS)
    if d is None: return ["the answer holds no valid JSON object with " + ", ".join(f'"{k}"' for k in KEYS)] if not job.mode else []
    if not data(job, "base"): return ["the cut film is not there yet"]
    try: tried(job, {"look": look_of(job), **{k: d[k] for k in KEYS if k in d}})
    except Broke as e: return lines_of(e)
    return []
CHECKS["fault_part"] = fault_part
@tool("fault_quiet", "Measures every silence of the raw film: a wait for the machine's answer (kept), busy hands (shortened), dead air (left out)")
def fault_quiet(job, maker):
    d = data(job, "seen")
    if not d: raise Broke("what was seen in the clips is not there", True)
    with safe.heavy("measuring silences", sort="cut"): job.tell("Measures the silences"); own("quiet", d)
    t = text_of(os.path.join(d, "quiet.txt")); return out(job, t, [], {"seen": d}, f"{t.count(' WAIT ')} waits are kept")
@tool("fault_edit", "Puts the laid-in things and the captions into one edit in the person's look; what cannot be done is left out and named")
def fault_edit(job, maker):
    e, gone = {"look": look_of(job)}, []
    for t in read(job):
        try: d = json_of(t)
        except ValueError: continue
        if isinstance(d, dict): e.update({k: d[k] for k in KEYS if k in d})
    e.setdefault("moves", []); e.setdefault("things", []); e.setdefault("captions", True)
    for _ in range(8):
        try: tried(job, e); break
        except Broke as w:
            m = re.search(r"\b(move|thing) (\d+)", str(w)); K = m and e[m[1] + "s"]
            if not m or int(m[2]) > len(K): raise
            gone.append(f"{m[1]} {json.dumps(K.pop(int(m[2]) - 1), ensure_ascii=False)[:160]}: {str(w)[:220]}")
    else: raise Broke("the edit still cannot be done after eight rows were left out")
    return out(job, "```json\n" + json.dumps(e, ensure_ascii=False, indent=1) + "\n```" + ("\nLEFT OUT, because it cannot be done:\n- " + "\n- ".join(gone) if gone else ""), [], {"base": data(job, "base")}, f"{len(e['things'])} things, {len(e['moves'])} moves" + (f"; {len(gone)} left out" if gone else ""))
@tool("fault_cut", "Cuts the raw footage by the plan like raw_cut, but a stretch given in seconds stays whole with its silence")
def fault_cut(job, maker):
    d, p = data(job, "seen"), answer(job, PLAN); I = json.loads(text_of(os.path.join(d, "seen.json")))["film"]; M = {int(a): float(b) for t in read(job) if not re.search(PLAN, t) for a, b in re.findall(r"^\W*(\d+)\s*\|\s*(0?\.\d+|1|0)\b", t, re.M)}
    if I["w"] > I["h"] * 1.1 and M:                                            # a wide film fills the phone, and each stretch has its own middle, as eyes read it off
        p["frame"] = "follow"; p.pop("window", None); [k.update(middle=M[n]) for n, k in enumerate(p["keep"], 1) if n in M]
    f = written(job, "plan", p); base = os.path.join(folder(job), f"cut {key_of(d, json.dumps(p, sort_keys=True), 'whole')}.mp4")
    if not os.path.isfile(base[:-4] + ".cut.txt"):
        with safe.heavy("cutting raw footage", sort="cut"): job.tell("Cuts"); own("cutting", d, f, base)
    t = text_of(base[:-4] + ".cut.txt"); return out(job, t, [base], {"base": base, "seen": d}, t.splitlines()[0][:150])
@tool("fault_rows", "Stills of every kept stretch of a wide film with a scale, so that eyes can say where the thing stands")
def fault_rows(job, maker):
    d, p = data(job, "seen"), answer(job, PLAN); f = written(job, "plan", p)
    with safe.heavy("stills of the kept stretches", sort="stills"): job.tell("Draws the stills"); F = [x for x in own("cutting", "rows", d, f, f[:-5] + " rows").splitlines() if x.endswith(".jpg")]
    return out(job, f"{len(p['keep'])} kept stretches, three stills each.", F, {"seen": d}, f"{len(F)} sheets")
@tool("fault_grid", "The cut film as stills with a grid, one every two seconds, so that the place of a small thing can be read off")
def fault_grid(job, maker):
    b = data(job, "base")
    with safe.heavy("stills with a grid", sort="stills"): job.tell("Draws the stills"); F = [x for x in own("film", "grid", b, b[:-4] + " grid").splitlines() if x.endswith(".jpg")]
    return out(job, f"{len(F)} sheets, a still every two seconds of the cut film.", F, {"base": b}, f"{len(F)} sheets")
def edit_of(job): b = data(job, "base"); e = answer(job, r'"(moves|things)"\s*:'); return b, e, written(job, "edit", e)
@tool("fault_look", "Draws stills of every thing and move of the edit, before the film is made")
def fault_look(job, maker):
    b, e, f = edit_of(job); png = f[:-5] + ".jpg"
    with safe.heavy("stills of an edit", sort="stills"):
        job.tell("Draws the stills"); n = json.loads(text_of(b[:-4] + ".json"))["long"]; t = own("film", "look", b, f, png, *[f"{(i + .5) * n / 24:.1f}" for i in range(24)])
    return out(job, t, [png], {"base": b}, "24 stills through the film")
@tool("fault_film", "Makes the finished short from the cut film and the edit, with the log of places")
def fault_film(job, maker):
    b, e, f = edit_of(job); to = os.path.join(folder(job), f"short {key_of(b, json.dumps(e, sort_keys=True))}.mp4")
    if not os.path.isfile(to[:-4] + ".sheet.jpg"):
        with safe.heavy("making a short from raw footage", sort="render"): job.tell("Makes the film"); own("film", "film", b, f, to, minutes=120)
    t = text_of(to[:-4] + ".places.txt"); return out(job, t, [to[:-4] + ".sheet.jpg"], {"base": b, "film": to}, "the short is made", video=content(t, [to], {"base": b, "film": to}))
