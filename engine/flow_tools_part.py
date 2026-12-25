# Two PARTS that plug into any workflow whose main picture is finished: the Words (a few places where the narrator's words are the picture) and the Sound
# (a request in plain words; the owner's own files are placed and levelled, never made). Tools: part_free, part_ground, part_look, part_join, part_sound.
# Checks of the agents' answers: part_places (whoever allocates), part_words (the Words agent), part_request (the Sound agent).
# Loaded by its line at the end of engine/flow_tools.py. First used on 24 December 2026 (research/kinds by skill/words as a part/app run). The work itself is done by tool/part.py there.
#   part_free    the finished main film + the word times -> for every breath of the voice: does the picture wait, is there a calm box, how long is the silence
#   part_ground  the places -> their seconds, words, the colours of the picture there (what the Words agent has to know), and one sheet
#   part_look    the words' scenes -> one sheet a place, with the main picture before and after
#   part_join    the film with the words in it, the log of places (nobody else sits there), the list of hits (for the sound)
#   part_sound   the film + the request + the owner's files -> the film with them; without files the film stays as it is, and says so
import hashlib, json, os, re, shutil, sys
import safe
from flow import Broke, content
from flow_tools import tool, CHECKS
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PART = os.path.join(APP, "research", "kinds by skill", "words as a part", "tool")
PART in sys.path or sys.path.append(PART)
RUNS_CODE = False                                                              # a score is data; one that names code is refused by the reader of scores
FILMS = (".mp4", ".mov", ".mkv", ".webm"); SOUNDS = (".wav", ".mp3", ".m4a", ".ogg", ".flac", ".aac", ".opus")
def folder(job): d = os.path.join(job.run.folder, "flow", "parts"); os.makedirs(d, exist_ok=True); return d
def data(job, key):
    for x in job.used:
        d = job.read(x).get("data")
        if isinstance(d, dict) and d.get(key): return d[key]
    return None
def film(job):
    """the film this step works on: the last thing it reads that is one"""
    F = [f for x in job.reads for f in job.read(x).get("files") or [] if f.lower().endswith(FILMS)]
    if not F: raise Broke("there is no finished main film to work on", True)
    return F[-1]
def json_of(t):
    m = re.search(r"```(?:json)?[ \t]*\n(.*?)\n[ \t]*```", t, re.S | re.I); t = m[1] if m else t; a, b = t.find("{"), t.rfind("}")
    if a < 0 or b < a: raise ValueError("there is no JSON object in the answer, from { to }")
    try: return json.loads(t[a:b + 1])
    except ValueError as e: raise ValueError(f"it is no valid JSON: {e}") from None
def text_with(job, mark): return next((t for x in job.used for t in [job.read(x)["text"]] if re.search(mark, t)), "")
def out(job, text, files=(), data=None, said="", **by):
    """the first thing the step gives gets text, files and data; others by the kind that is named"""
    Q = job.run.Q; return {**{g: by.get(Q[g]["kind"]) or content(text, files, data) for g in job.gives}, "said": said}
def written(t):
    """word times that a tool only wrote as text: "Line 3, 6.10-8.42: The@6.10 hair@6.31" (the 2D explainer's voice tool)"""
    W = [{"w": w, "s": float(s), "line": int(l[1])} for l in re.finditer(r"^Line (\d+)[^:\n]*:(.*)$", t, re.M) for w, s in re.findall(r"(\S+?)@(\d+\.\d+)", l[2])]
    return {"lines": [{"words": [{**w, "e": min(v["s"], w["s"] + .12 + .07 * len(w["w"])) if v else w["s"] + .4} for w, v in zip(W, W[1:] + [None]) if w["line"] == n]} for n in range(1, W[-1]["line"] + 1)]} if W else None
@tool("part_free", "The finished main film, measured at every breath of the voice: where the picture waits, where it is calm, where the voice is silent")
def part_free(job, maker):
    import part as P
    f = film(job); w = data(job, "words"); t = data(job, "times")
    if not w and t: w = safe.read_json(t)
    if not w: w = written(text_with(job, r"\S@\d+\.\d"))
    if not w: raise Broke("the seconds of the words are not there", True)
    job.tell("Measures the main film"); T = P.heard(f, P.times_of(w if isinstance(w, dict) else {"words": w})); R = P.free(f, T)
    return out(job, f"The main film lasts {P.frames_of(f) / 30:.1f} s.\n" + P.free_text(R), [], {"T": T, "film": f.replace("\\", "/"), "end": P.frames_of(f)}, f"{len(R)} breaths; the picture waits in {sum(r['still'] >= 1.2 for r in R)} of them")
def part_places(job, answers):
    import part as P
    t = next((x for x in answers.values() if '"places"' in x), None); T = data(job, "T")
    if t is None or not T: return ["there is no JSON with \"places\""] if not job.mode else []
    try: d = json_of(t)
    except ValueError as e: return [str(e)]
    L, bad = P.places_of(d, T, data(job, "end"))
    if not bad:
        for p in L:
            if p["how"] == "over" and not p["zone"] and not P.calm_box([x.copy() for x in P.read(data(job, "film"), p["f0"], p["f1"] - p["f0"], 180, 320)])[0]: bad.append(f"{p['id']}: the picture has no calm box there, nothing can lie over it: make it an insert or take another place")
    return bad
CHECKS["part_places"] = part_places
@tool("part_ground", "The places -> their seconds, their words, the colours of the main picture there")
def part_ground(job, maker):
    import part as P
    f, T = data(job, "film"), data(job, "T"); d = os.path.join(folder(job), "ground"); L, bad = P.ground(f, T, json_of(text_with(job, '"places"')), d)
    if bad: raise Broke("; ".join(bad))
    return out(job, P.told(L, T), [os.path.join(d, "ground.png")], {"L": L, "T": T, "film": f}, f"{len(L)} places, {sum(p['f1'] - p['f0'] for p in L) / 30:.1f} s together")
def laid(job, t):
    import part as P
    D = json_of(t); d = os.path.join(folder(job), "words " + hashlib.sha256((t + json.dumps(data(job, "L"))).encode()).hexdigest()[:8]); return (D, *P.check(D, data(job, "L"), data(job, "T"), d), d)
def part_words(job, answers):
    t = next((x for x in answers.values() if '"screens"' in x), None)
    if t is None: return ["there is no JSON with \"places\" and their \"screens\""] if not job.mode else []
    try: bad = laid(job, t)[1]
    except (ValueError, AttributeError, TypeError, KeyError) as e: return [str(e) if type(e) is ValueError else f"it cannot be read: {type(e).__name__} {e}"]
    return bad[:14]
CHECKS["part_words"] = part_words
@tool("part_look", "The words' scenes laid into the main film: one sheet a place, with the picture before and after")
def part_look(job, maker):
    import part as P
    D, bad, tell, F, d = laid(job, text_with(job, '"screens"'))
    if not F: raise Broke("not one place can be drawn: " + "; ".join(bad[:4]))
    job.tell("Draws the places"); S = P.look(data(job, "film"), D, data(job, "L"), data(job, "T"), F, os.path.join(folder(job), "looks"), ["{0}, STILL WRONG, {1}".format(*re.match(r"(\w+)[,:]? *(.*)", b).groups()) if re.match(r"w\d", b) else b for b in bad] + tell); return out(job, f"{len(S)} places, one sheet each.\n" + "\n".join("- " + t for t in bad + tell), S, None, f"{len(S)} sheets" + (f", {len(bad)} things still wrong" if bad else ""))
@tool("part_join", "The main film with the words in their places, the log of places, and what strikes in them")
def part_join(job, maker):
    import part as P
    D, bad, tell, F, d = laid(job, text_with(job, '"screens"')); L, base = data(job, "L"), data(job, "film")
    out_ = [p["id"] for p in L if p["id"] not in F or any(re.match(rf"{p['id']}\b", b) for b in bad)]; F = {k: v for k, v in F.items() if k not in out_}      # a place that is still wrong is not taken: the main picture stays there, and it is said
    to = os.path.join(d, "film with words.mp4"); log, hits = P.handed(D, L, F); a, b = P.log_text(log, hits)
    if not os.path.isfile(to):
        with safe.heavy("words are laid into a film", sort="render"): job.tell("Lays the words into the film"); P.join(base, D, L, F, to)
    m = P.same_outside(base, to, [p for p in L if p["id"] in F])
    if m["outside, the worst picture"] > 4: raise Broke(f"the main picture was changed outside the places: {m}")
    sheet = os.path.join(d, "old above new.png"); P.pairs(base, to, sheet, L=[p for p in L if p["id"] in F]); s = a + f"\nMeasured: the main picture outside these places is as it was ({m['outside']} of 255, only from saving it again; inside {m['inside']})." + (f"\nNOT TAKEN, the main picture stays: {', '.join(out_)}, because: {'; '.join(b for b in bad)[:600]}" if out_ else "")
    q = {}
    for g in job.gives:
        k, n = job.run.Q[g]["kind"], (job.run.Q[g]["name"] + " " + job.run.Q[g]["about"]).lower(); q[g] = content("The film with the words", [to]) if k == "video" else content(b, [], {"hits": hits, "T": data(job, "T"), "end": P.frames_of(to)}) if "hits" in n else content("Old above new, a picture every two seconds.\n" + s, [sheet]) if "old above new" in n else content(s, [], {"log": log})
    return {**q, "said": f"{len(log)} places joined, {len(hits)} hits told on" + (f"; left out because still wrong: {', '.join(out_)}" if out_ else "")}

# ---------- the sound ----------
def request_of(t):
    """- s1 | at 5.03 | a dull heavy hit, dry | 0.4 s | strong | why     and     - m1 | 0.0 to 41.0 | one low held note, no beat | under the voice | why"""
    R = {"moments": [], "music": []}; bad = []; num = lambda s: float(re.search(r"\d+(?:\.\d+)?", s)[0])
    for l in t.splitlines():
        m = re.match(r"\s*[-*]?\s*\**([sm]\d+)\**\s*\|(.*)", l)
        if not m: continue
        c = [x.strip() for x in m[2].split("|")]
        try:
            if m[1][0] == "s": R["moments"].append({"id": m[1], "at": num(c[0]), "kind": c[1], "long": num(c[2]), "loud": c[3].lower(), "why": c[4] if len(c) > 4 else ""})
            else: a = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", c[0])]; R["music"].append({"id": m[1], "from": a[0], "to": a[1], "kind": c[1], "why": c[-1] if len(c) > 2 else ""})
        except (TypeError, IndexError, ValueError): bad.append(f"this row cannot be read: {l.strip()[:120]}")
    return R, bad
def part_request(job, answers):
    import part as P
    t = next((x for x in answers.values() if re.search(r"\b[sm]\d+\**\s*\|", x)), None); T, end = data(job, "T"), data(job, "end")
    if t is None: return ["there is no row of the form: - s1 | at 5.03 | a dull heavy hit, dry | 0.4 s | strong | why"] if not job.mode else []
    R, bad = request_of(t); return (bad + P.request_faults(R, T, (end or 1) / 30))[:12]
CHECKS["part_request"] = part_request
@tool("part_sound", "The owner's own sounds and music laid on the moments of the request and levelled against the voice; nothing is made")
def part_sound(job, maker):
    import part as P
    f = film(job); R, _ = request_of(text_with(job, r"\b[sm]\d+\**\s*\|")); S = [x for i in job.used for x in job.read(i).get("files") or [] if x.lower().endswith(SOUNDS)]; to = os.path.join(folder(job), f"film with sounds {hashlib.sha256((f + json.dumps(R) + '|'.join(S)).encode()).hexdigest()[:8]}.mp4")
    rep, _ = P.place_sounds(f, R, S, to); n = len(rep["placed"]); t = (f"{n} of {len(R['moments']) + len(R['music'])} rows have a sound." if n else "No sound of yours was given: the film is as it was, with the voice only.") + "\n" + "\n".join(f"- {k}: {json.dumps(v, ensure_ascii=False)}" for k, v in rep.items())
    return out(job, t, [], None, f"{n} sounds placed", video=content(t, [to]))
