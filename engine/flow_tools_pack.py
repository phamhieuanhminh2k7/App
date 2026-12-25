# THE PACK: raw footage -> clean cuts and subtitles, as cheap as it can be (24 December 2026). Written on top of engine/flow_tools_raw.py; the work is done by research/raw to short/pack
# (reading.py, pack.py) and the kit beside it. The reading of the script (READING.md there) may be used by any other workflow.
#   pack_see      the person's clips -> what is in them, and a still for the pieces of the talk                        (data "seen")
#   pack_script   what the eyes said about the stills -> the talk in numbered pieces with what is in the picture
#   pack_reading  the reader's marks -> the reading in words, and the script as a coloured picture
#   pack_cut      the cutter's KEEP lines -> the upright cut film; the frame is chosen by code                         (data "base", "plan")
#   pack_film     the subtitles (and "very little" animation when the settings say so) -> the finished short, checked by the kit's check, repaired once where code knows how
# Checks of the agents' answers, nothing drawn: pack_reading, pack_plan. The settings are a text of the person ("pace: tight; subtitles: big, yellow"); none given = the usual ones.
import glob, json, os, re
import programs, safe
from flow import Broke, content
from flow_tools import tool, CHECKS
from flow_tools_raw import KIT, raw_see, data, folder, key_of, kit, out, text_of
RUNS_CODE = False
PACK = os.path.join(os.path.dirname(KIT), "pack"); LOW = {"OMP_NUM_THREADS": "6", "OPENBLAS_NUM_THREADS": "6"}
def run(program, *a, minutes=30):
    r = programs.run([programs.PY, os.path.join(PACK, program + ".py"), *a], minutes * 60, "the pack's " + program, env=LOW)
    if r.returncode or "WRONG:" in r.stdout: raise Broke((r.stdout[r.stdout.find("WRONG"):] if "WRONG" in r.stdout else (r.stderr.strip().splitlines() or ["it stopped without a word"])[-1])[:2500])
    return r.stdout
def put(job, name, text): f = os.path.join(folder(job), f"{name} {key_of(text)}.txt"); safe.write_text(f, text); return f
def lines(job, mark): return next((t for x in reversed(list(job.used)) for t in [job.read(x).get("text") or ""] if re.search(mark, t, re.M)), "")
KEEP, MARK = r"^\W*(KEEP|DROP)\W+\d", r"^\W*\d+\W*\|\s*(talk|shown|picture|aside)\b"
def settings(job):
    """the settings among what is read, else what the project itself holds (a fixed resource "Settings" of the box), else the usual ones -> (file, data)"""
    q = next((x for x in job.used if x == "settings"), None); own = next((f.get("text") or "" for a in job.run.skill["agents"] for f in a["fixed"] if f["name"].lower() == "settings"), ""); t = "\n".join(x for x in (own, (job.read(q).get("text") or "") if q and not job.read(q).get("none") else "") if x.strip())
    d = json.loads(run("pack", "settings", t)); f = os.path.join(folder(job), f"settings {key_of(json.dumps(d, sort_keys=True))}.json"); safe.write_json(f, d, None); return f, d
def sheets(d): return sorted(glob.glob(os.path.join(glob.escape(os.path.join(d, "reading")), "sheet *.jpg")), key=lambda f: int(re.findall(r"\d+", os.path.basename(f))[0]))

@tool("pack_see", "Watches the person's raw clips by code, and takes a still where something is said")
def pack_see(job, maker):
    c = next(iter(raw_see(job, maker)[g] for g in job.gives)); d = c["data"]["seen"]
    if not sheets(d):
        with safe.heavy("stills for the reading", sort="stills"): job.tell("Takes a still where something is said"); run("reading", "stills", d)
    if '"words":[]' in text_of(os.path.join(d, "seen.json"))[:200000]: raise Broke("nobody speaks in this film: the pack cuts by words, so it has nothing to hold on to", True)
    return out(job, c["text"], sheets(d), {"seen": d}, f"{len(sheets(d))} sheets of stills")
@tool("pack_script", "Puts the talk into numbered pieces, with what the stills show beside it")
def pack_script(job, maker):
    d = data(job, "seen"); T = "\n".join(t for x in job.used for t in [job.read(x).get("text") or ""] if re.search(r"^\W*\d+\s*\|", t, re.M) and "SECOND BY SECOND" not in t); f = put(job, "eyes", T); run("reading", "script", d, f); t = text_of(os.path.join(d, "reading", "script.txt")); return out(job, t, [], {"seen": d}, f"{t.count(chr(10) + '[')} pieces")
def taken(job, text):
    d = data(job, "seen"); return d, run("reading", "take", d, put(job, "marks", text), minutes=5)
def check_reading(job, answers):
    t = next((x for x in answers.values() if re.search(MARK, x or "", re.M)), None)
    if t is None: return ["there are no lines like: 12 | talk | | honestly |"] if not job.mode else []
    try: taken(job, t)
    except Broke as e: return [x.replace("WRONG: ", "").strip() for x in str(e).splitlines() if x.strip()][:20]
    return []
CHECKS["pack_reading"] = check_reading
@tool("pack_reading", "Colours the script: what each sentence wants")
def pack_reading(job, maker):
    try: d, _ = taken(job, lines(job, MARK))
    except Broke as e:                                                         # what is still wrong after the reader's own correction is read as plain talk (reading.py): the short does not hang on it
        d = data(job, "seen")
        if not os.path.isfile(os.path.join(d, "reading", "reading.json")): raise
    f = os.path.join(d, "reading", "marked script.png"); run("pack", "marked", d, f); t = text_of(os.path.join(d, "reading", "reading.txt")); return out(job, t, [f], {"seen": d}, t.splitlines()[0])
def planned(job, text):
    f, _ = settings(job); p = os.path.join(folder(job), f"plan {key_of(text, text_of(f))}.json"); return p, run("pack", "plan", data(job, "seen"), put(job, "keep", text), f, p)
def check_plan(job, answers):
    t = next((x for x in answers.values() if re.search(KEEP, x or "", re.M | re.I)), None)
    if t is None: return ["there is no line like: KEEP 3-9 | what it is for"] if not job.mode else []
    try: planned(job, t)
    except Broke as e: return [x.replace("WRONG: ", "").strip() for x in str(e).splitlines() if x.strip()][:8]
    return []
CHECKS["pack_plan"] = check_plan
def plan_file(job):
    """the plan; one that is a little too long after the cutter's own correction is still cut, and it is said"""
    t = lines(job, KEEP)
    try: p, told = planned(job, t); return p, told.strip(), ""
    except Broke as e:
        f, _ = settings(job); p = os.path.join(folder(job), f"plan {key_of(t, text_of(f))}.json")
        if not os.path.isfile(p): raise
        return p, "", str(e).replace("WRONG: ", "")
@tool("pack_cut", "Cuts: pauses, um and repeats go, the kept stretches stay whole, the picture gets upright")
def pack_cut(job, maker):
    d = data(job, "seen"); p, told, but = plan_file(job); base = os.path.join(folder(job), f"cut {key_of(d, text_of(p))}.mp4")
    if not os.path.isfile(base[:-4] + ".cut.txt"):
        with safe.heavy("the pack: cutting", sort="cut"): job.tell("Cuts"); kit("cut", d, p, base)
    t = text_of(base[:-4] + ".cut.txt"); why = json.loads(text_of(p)).get("why this frame", ""); return out(job, (f"BUT: {but}\n" if but else "") + f"FRAME: {why}\n" + t, [base], {"base": base, "seen": d, "plan": p}, t.splitlines()[0][:150])
FAULT = r"^FAULT.*$"
@tool("pack_film", "Writes the subtitles on the real seconds of the words, makes the short and checks it")
def pack_film(job, maker):
    b, p = data(job, "base"), data(job, "plan"); f, st = settings(job); e = os.path.join(folder(job), f"edit {key_of(b, text_of(f))}.json"); run("pack", "edit", b, p, f, e); to = os.path.join(folder(job), f"short {key_of(b, text_of(e))}.mp4"); did = []
    for turn in (0, 1):
        with safe.heavy("the pack: making the short", sort="render"): job.tell("Writes the subtitles" if not turn else "Repairs what the check found"); made = kit("make", "film", b, e, to, minutes=120); heard = run("pack", "loud", to).strip() + "".join("\nLOOK AT subtitles left out, no free place: " + x for x in re.findall(r"^captions left out: (.*)$", made, re.M)); job.tell("Checks the short"); kit("check", to, ok=(0, 2))
        t = text_of(to[:-4] + ".check.txt"); F = re.findall(FAULT, t, re.M); new = json.loads(text_of(e)); c = new["captions"]
        if turn or not F: break
        if any("hard to read" in x for x in F) and c["ground"] != "card": c["ground"] = "card"; did.append("the subtitles got a dark ground: the picture behind them was too bright")
        if any("lies on the face" in x and "thing" in x for x in F): new["things"] = []; did.append("a number lay on the face: taken out")
        if not did: break
        e = e[:-5] + " again.json"; safe.write_json(e, new, None); to = to[:-4] + " again.mp4"
    odd = ("I DID NOT UNDERSTAND THIS SETTING: " + "; ".join(st["not understood"]) + "\n") if st["not understood"] else ""; head = f"{len(F)} faults" if F else "no fault found by numbers"
    return out(job, odd + "".join(f"REPAIRED: {x}\n" for x in did) + heard + "\n" + t, [to[:-4] + ".sheet.jpg", to[:-4] + ".check.jpg"], {"film": to, "base": b}, head, video=content(text_of(to[:-4] + ".places.txt"), [to], {"film": to, "base": b}))
