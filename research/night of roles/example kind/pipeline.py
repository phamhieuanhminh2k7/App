# The workflow: ONE planning call, then the called agents (Haiku fills, a Haiku reviews), code joins and checks.
#   python pipeline.py sheet                      Opus writes the rules of this kind, once (runs/sheet)
#   python pipeline.py plan RUN who               who = opus | sonnet | sonnet_sheet | haiku_sheet
#   python pipeline.py make RUN                   agents + reviewers + code join -> RUN/job.json, RUN/film.json
import json, os, re, sys, base64, glob, time
H = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(H, "../../.."))
sys.path[:0] = [H, os.path.join(APP, "tools")]
from role_run import call, call_many
from catalogue import AGENTS, OBJECTS, TRANSITIONS, PLACES, ACTS, SHAPES, one_liners
from talk import words, moments
sys.stdout.reconfigure(encoding="utf-8")
W = words(); M = moments(W); DUR = M[-1]["e"]
REL = lambda p: os.path.relpath(p)
read = lambda p: open(p, encoding="utf-8").read()
def write(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as h: h.write(t)
def parse(t):
    t = t.strip(); a = min([i for i in (t.find("{"), t.find("[")) if i >= 0], default=-1)
    if a < 0: raise ValueError("no JSON")
    return json.JSONDecoder().raw_decode(t[a:])[0]
def ask(run, role, model, prompt, tag, system=None, effort=None, timeout=900):
    out = os.path.join(run, "answers", tag + ".txt")
    if os.path.exists(out): return read(out)
    write(os.path.join(run, "answers", tag + ".prompt.txt"), (f"[system]\n{system}\n\n" if system else "") + prompt)
    r = call(REL(run), role, model, prompt, REL(out), system=system, effort=effort, timeout=timeout)
    if not r["ok"]: raise RuntimeError(f"{role}: {r['error']}")
    return r["text"]

def script_text(ms=None):
    return "\n".join(f"moment {m['m']} ({m['e'] - m['s']:.1f} s): " + " ".join(f"{i}:{W[i]['w']}" for i in range(m["from"], m["to"] + 1)) for m in (ms or M))
LOOK = """THE LOOK (fixed, do not redesign): landscape; a man talking in a dark room (three camera views), and cutaways to a light grey page with grey clay objects and ONE blue. Words come one by one with the voice: narrow bold letters for the running words, a serif for ONE huge word, the ONE word of a sentence that carries it set slanted. A change of picture about every 1.7 seconds. Never the same treatment twice in a row. A picture only for a thing that is NAMED; talk, links and feelings stay on the speaker."""
def catalogue_text():
    return ("THE CATALOGUE (the agents you may call; an agent not called costs nothing)\n" + one_liners() +
            "\nOBJECTS (the only ones that exist): " + "; ".join(f"{k} = {v}" for k, v in OBJECTS.items()) +
            "\nTRANSITIONS into a moment: " + "; ".join(f"{k} = {v}" for k, v in TRANSITIONS.items()))
FORM = """Answer with ONLY this JSON, one row per moment, in order, no prose:
{"thing": "the one thing the video is about, one sentence", "rows": [
 {"m": 1, "a": "agent name", "slant": word number or null},
 {"m": 2, "a": "agent name", "idea": "what is SEEN, under 20 words", "obj": "object name or null", "big": word number or null, "slant": word number or null, "at": "top|left|right|bottom (where the words sit)", "in": "cut|flash|blur|whip", "must": ["1 or 2 short lines a checker can test: what thing is on screen and on WHICH word number it happens"]},
 {"m": 3, "a": "same"}
]}
Rules of the form: a row for EVERY moment. "talk" and "punch_in" rows carry only m, a, slant. "a": "same" means the picture of the moment before goes on through this moment (a list still ticking, an object still standing); its row carries only m and a, and the MUST lines that talk about it belong to the first row. "big" and "slant" must be word numbers of that very moment. Write every label or number you want shown into a must line, taken from the script."""
def mend(rows, ms=None):
    """code puts right what needs no model; returns rows for every moment and the list of what it changed"""
    ms = ms or M; by = {}; bad = []
    for r in rows:
        if isinstance(r, dict) and isinstance(r.get("m"), int): by[r["m"]] = dict(r)
    out = []
    for m in ms:
        r = by.get(m["m"])
        if not r: bad.append(f"moment {m['m']}: no row"); r = {"m": m["m"], "a": "talk"}
        if r.get("a") not in AGENTS and r.get("a") != "same": bad.append(f"moment {m['m']}: unknown agent {r.get('a')}"); r["a"] = "talk"
        for k in ("slant", "big"):
            v = r.get(k)
            if isinstance(v, str) and v.isdigit(): v = int(v)
            if v is not None and not (isinstance(v, int) and m["from"] <= v <= m["to"]): bad.append(f"moment {m['m']}: {k} word {v} is not in the moment"); v = None
            r[k] = v
        if r.get("obj") not in OBJECTS:
            if r.get("obj"): bad.append(f"moment {m['m']}: no object {r['obj']}")
            r["obj"] = None
        if r.get("at") not in PLACES: r["at"] = "top"
        if r.get("in") not in TRANSITIONS: r["in"] = "cut"
        r["must"] = [str(x) for x in (r.get("must") or [])][:3]; out.append(r)
    return out, bad

# ---------- 1. the planner ----------
SKILL = read(os.path.join(APP, ".claude/skills/orchestrator/SKILL.md")).split("---", 2)[2]
SYS = "You are the planner of one video in a workflow of agents. You answer with exactly the form asked, nothing else."
SHEET = os.path.join(H, "SHEET for planning this kind.md")
def write_sheet():
    run = os.path.join(H, "runs", "sheet")
    ex = read(os.path.join(APP, "research/workers by role/example/ANALYSIS.md"))
    p = f"""Write ONCE the planning sheet of this kind of video, for a CHEAPER planner that will plan every later video of the kind from it and nothing else of yours. At most 90 lines, plain words. Put in: the look; which agent answers which SORT of sentence; how to find the IDEA of a moment (not the literal picture) with a few worked sorts; which moments stay quiet; the slanted word and the huge word; where words sit; the transitions; the rhythm; the traps a cheap planner falls into. Do NOT write the output form (code adds it). Do not reuse the example's own words as examples.

THE ANALYSIS of the example video of this kind:
{ex}

{LOOK}

{catalogue_text()}"""
    t = ask(run, "sheet, written once", "opus", p, "sheet", system=SYS + "\n\n" + SKILL)
    write(SHEET, t); return t
def plan(run, who):
    model = who.split("_")[0]; sheet = read(SHEET) if who.endswith("sheet") else None
    system = SYS + ("\n\n" + SKILL if who != "haiku_sheet" else "") + (("\n\nTHE SHEET OF THIS KIND\n" + sheet) if sheet else "")
    prompt = f"{catalogue_text()}\n\n{LOOK}\n\n{FORM}\n\nTHE SCRIPT (number:word), already cut into moments\n{script_text()}"
    t = ask(run, "planner", model, prompt, "plan", system=system)
    P = parse(t); rows, bad = mend(P["rows"])
    write(os.path.join(run, "plan.json"), json.dumps({"who": who, "thing": P.get("thing"), "rows": rows, "mended": bad}, ensure_ascii=False, indent=1))
    return rows, bad

# ---------- 2. the called agents ----------
def groups(rows):
    """rows -> pieces: 'same' rows joined to the piece before"""
    out = []
    for r, m in zip(rows, M):
        if r["a"] == "same" and out: out[-1].update(to=m["to"], e=m["e"]); out[-1]["ms"].append(m["m"]); continue
        d = {**r, "from": m["from"], "to": m["to"], "s": m["s"], "e": m["e"], "ms": [m["m"]]}
        if d["a"] == "same": d["a"] = "talk"
        out.append(d)
    return out
FIELD_WORDS = {"str": "a short text", "num": "a whole number", "w": "an integer: the number written before the word (17, not seventeen)", "obj": "one object name", "act": "one of " + "|".join(ACTS), "shape": "one of " + "|".join(SHAPES)}
def field_text(agent):
    out = []
    for k, kind in AGENTS[agent][2].items():
        if kind.startswith("list:"):
            _, keys, lo, hi = kind.split(":"); inner = ", ".join(f'"{x}": ' + ("the integer written before the word where it is said" if x == "on" else "object name" if x == "obj" else "1 to 3 words") for x in keys.split(","))
            out.append(f'"{k}": a list of {lo} to {hi} items {{{inner}}}')
        else: out.append(f'"{k}": {FIELD_WORDS[kind]}' + (" (on which the thing is seen to happen)" if k == "on" else ""))
    return "{" + "; ".join(out) + "}"
NUMS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "twenty thirty forty fifty sixty seventy eighty ninety hundred".split()
def to_int(v):
    """a cheap worker writes 'eighty-one' or '17:me' for a word number: code reads it"""
    if isinstance(v, str):
        t = v.strip().lower().split(":")[0]
        if t.isdigit(): return int(t)
        n = 0
        for part in re.split(r"[- ]", t):
            if part in NUMS: n += NUMS.index(part)
            elif part == "hundred": n = max(n, 1) * 100
            elif part in TENS: n += (TENS.index(part) + 2) * 10
            else: return v
        return n
    return v
def coerce(agent, s):
    if not isinstance(s, dict): return s
    for k, kind in AGENTS[agent][2].items():
        if kind in ("w", "num") and k in s: s[k] = to_int(s[k])
        elif kind.startswith("list:") and isinstance(s.get(k), list):
            for it in s[k]:
                if isinstance(it, dict) and "on" in it: it["on"] = to_int(it["on"])
    return s
def check_set(agent, s, p):
    lo, hi = p["from"], p["to"]; bad = []
    if not isinstance(s, dict): return ["not an object"]
    num = lambda v: isinstance(v, int) and not isinstance(v, bool)
    spoken = " ".join(W[i]["w"] for i in range(lo, hi + 1)).lower()
    for k, kind in AGENTS[agent][2].items():
        v = s.get(k)
        if kind.startswith("list:"):
            _, keys, a, b = kind.split(":")
            if not isinstance(v, list) or not int(a) <= len(v) <= int(b): bad.append(f'"{k}" needs {a} to {b} items'); continue
            for it in v:
                for x in keys.split(","):
                    y = it.get(x) if isinstance(it, dict) else None
                    if x == "on" and not (num(y) and lo <= y <= hi): bad.append(f'"{k}": "on" must be a word number from {lo} to {hi}')
                    elif x == "obj" and y not in OBJECTS: bad.append(f'"{k}": "obj" must be one of {", ".join(OBJECTS)}')
                    elif x not in ("on", "obj") and not (isinstance(y, str) and 0 < len(y) <= 22): bad.append(f'"{k}": "{x}" must be a text of at most 22 letters')
        elif kind == "w" and not (num(v) and lo <= v <= hi): bad.append(f'"{k}" must be a word number from {lo} to {hi}')
        elif kind == "num" and not num(v): bad.append(f'"{k}" must be a whole number')
        elif kind == "obj" and v not in OBJECTS: bad.append(f'"{k}" must be one of {", ".join(OBJECTS)}')
        elif kind == "act" and v not in ACTS: bad.append(f'"{k}" must be one of {", ".join(ACTS)}')
        elif kind == "shape" and v not in SHAPES: bad.append(f'"{k}" must be one of {", ".join(SHAPES)}')
        elif kind == "str" and not (isinstance(v, str) and len(v) <= 22 and (v.strip() or k in ("left_word", "number", "unit"))): bad.append(f'"{k}" must be a text of at most 22 letters')
    return sorted(set(bad))
def piece_text(p):
    return (f'piece {p["ms"][0]}: words ' + " ".join(f"{i}:{W[i]['w']}" for i in range(p["from"], p["to"] + 1)) + f'\n   the director wants: {p.get("idea") or ""}' +
            (f'\n   object: {p["obj"]}' if p.get("obj") else "") + "".join(f"\n   MUST: {x}" for x in p.get("must", [])))
def work_agent(run, agent, ps):
    """one agent, all its pieces: a Haiku fills, code checks, a Haiku reviews; at most two more tries"""
    keys = [p["ms"][0] for p in ps]; log = []; fault = ""; best = {}
    base = f"""You are the agent "{agent}": {AGENTS[agent][1]}.
You only fill in settings; code draws, places and times everything. For EACH piece below give an object with exactly these keys:
{field_text(agent)}
Objects that exist: {", ".join(OBJECTS)}
Words shown must come from what is said (or from a MUST line); invent no fact. "on" is the word on which the thing should be SEEN.

""" + "\n".join(piece_text(p) for p in ps) + f"""

Answer with only JSON: {{"<piece number>": {{...}}, ...}} for the pieces {", ".join(map(str, keys))}."""
    for n in (1, 2, 3):
        t = ask(run, f"agent {agent}", "haiku", base + (f"\n\nYour last answer was refused: {fault}. Answer again." if fault else ""), f"set_{agent}_{n}", effort="low")
        try: ans = parse(t); ans = {int(re.sub(r"\D", "", k)): coerce(agent, v) for k, v in ans.items()}
        except (ValueError, AttributeError) as e: ans, fault = {}, "not JSON"; log.append(("code", fault)); continue
        bad = [f'piece {p["ms"][0]}: {b}' for p in ps for b in check_set(agent, ans.get(p["ms"][0]), p)]
        for p in ps:
            if not check_set(agent, ans.get(p["ms"][0]), p): best[p["ms"][0]] = ans[p["ms"][0]]
        if bad: fault = "; ".join(bad); log.append(("code", fault)); continue
        if n == 3: break
        rev = f"""A worker "{agent}" has submitted SETTINGS for the pieces below. You check them against the director's lines. Under each piece stands what it submitted.
The settings it can give (code does all drawing, placing and timing):
{field_text(agent)}
""" + "\n".join(piece_text(p) + f"\n   SUBMITTED SETTINGS: {json.dumps(ans.get(p['ms'][0]), ensure_ascii=False)}" for p in ps) + """

Refuse only a clear break: a thing on a wrong word number (more than 2 words off), a listed thing left out, a made-up fact, a wrong value. A line about looks, places or what else is on screen is not the worker's concern.
Answer with only JSON: {"ok": true or false, "why": "one short line if false"}"""
        try: v = parse(ask(run, f"review {agent}", "haiku", rev, f"review_{agent}_{n}", effort="low"))
        except ValueError: v = {"ok": True}
        if v.get("ok", True): break
        fault = "the reviewer: " + str(v.get("why")); log.append(("review", fault))
    return agent, best, log

def agents_work(run, pieces):
    from concurrent.futures import ThreadPoolExecutor
    called = {}
    for p in pieces:
        if AGENTS[p["a"]][2]: called.setdefault(p["a"], []).append(p)
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(lambda kv: work_agent(run, *kv), called.items()))
    logs = {}
    for agent, sets, log in res:
        logs[agent] = log
        for p in called[agent]:
            if p["ms"][0] in sets: p["set"] = sets[p["ms"][0]]
            else: p["failed"] = p["a"]; p["a"] = "talk"
    return called, logs

# ---------- 3. code joins ----------
ASSETS = os.path.join(APP, "research/night of roles/objects/out")
def join(pieces):
    """the film: settings from the plan's object, the camera views, punch-ins in long talk, no treatment twice in a row, the ways in"""
    out = []; view = 0
    for p in pieces:
        d = {k: p.get(k) for k in ("s", "e", "from", "to", "slant", "big", "at", "in", "obj", "ms")}; d["agent"] = p["a"]; d["set"] = dict(p.get("set") or {})
        if d["agent"] == "one_object" and d["obj"]: d["set"]["obj"] = d["obj"]
        if d["agent"] in ("talk", "punch_in") and d["e"] - d["s"] > 2.5:        # a long stretch of talk: one more change, on a word
            mid = (d["s"] + d["e"]) / 2; i = min(range(d["from"] + 1, d["to"] + 1), key=lambda i: abs(W[i]["s"] - mid))
            a, b = dict(d), dict(d); a.update(to=i - 1, e=W[i]["s"] - .02); b.update({"from": i, "s": W[i]["s"] - .02, "in": "cut", "agent": "punch_in" if d["agent"] == "talk" else "talk"})
            for x in (a, b):
                if x["slant"] is not None and not x["from"] <= x["slant"] <= x["to"]: x["slant"] = None
            out += [a, b]
        else: out.append(d)
    changed = []
    for i, d in enumerate(out):
        if i and d["agent"] == out[i - 1]["agent"]:
            if d["agent"] in ("talk", "punch_in"): d["agent"] = "punch_in" if d["agent"] == "talk" else "talk"
            else: changed.append(f"piece {d['ms']}: {d['agent']} twice in a row")
        if d["agent"] in ("talk", "punch_in", "words_beside", "pop_tags", "counting_card", "face_brackets", "head_labels", "word_behind"):
            if i and out[i - 1]["agent"] in ("talk",) and d["agent"] == "punch_in": pass
            elif i and AGENTS[out[i - 1]["agent"]][0] == "page": view = (view + 1) % 3
        d["view"] = view if d["agent"] not in ("speaker_page", "speaker_crowd", "speaker_army") else 0
    return out, changed
def assets(film):
    a = {}; info = {}
    for name in OBJECTS:
        p = os.path.join(ASSETS, f"{name}--front.png")
        if os.path.isfile(p):
            a[name] = "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode(); info[name] = json.load(open(p[:-4] + ".json"))
    return a, info
def save_job(run, film):
    a, info = assets(film)
    write(os.path.join(run, "film.json"), json.dumps(film, ensure_ascii=False, indent=1))
    write(os.path.join(run, "job.json"), json.dumps({"words": W, "moments": film, "assets": a, "info": info}, ensure_ascii=False))
def make(run):
    t0 = time.time(); P = json.load(open(os.path.join(run, "plan.json"), encoding="utf-8"))
    pieces = groups(P["rows"]); called, logs = agents_work(run, pieces); film, changed = join(pieces); save_job(run, film)
    note = {"called": sorted(called), "not_called": sorted(set(AGENTS) - set(called) - {p["a"] for p in pieces}), "code_agents_used": sorted({p["a"] for p in pieces if not AGENTS[p["a"]][2]}),
            "faults_and_retries": logs, "failed": [p["failed"] for p in pieces if p.get("failed")], "join": changed, "seconds_agents": round(time.time() - t0, 1)}
    write(os.path.join(run, "made.json"), json.dumps(note, ensure_ascii=False, indent=1)); print(json.dumps(note, indent=1, ensure_ascii=False))
if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "sheet": print(write_sheet())
    elif cmd == "plan":
        run = os.path.join(H, "runs", sys.argv[2]); rows, bad = plan(run, sys.argv[3]); print(read(os.path.join(run, "plan.json"))); print("mended:", bad)
    elif cmd == "make": make(os.path.join(H, "runs", sys.argv[2]))
