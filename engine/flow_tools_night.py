# The code tools of the words-on-screen workflow with Haiku workers (research/night of roles/in the app): n_units, n_orders, n_check, n_build, n_film and the check n_plan.
# Loaded by its line at the end of engine/flow_tools.py. The layout and drawing code is the "layers" cut's (research/night of roles/words B layers).
#   n_units   script + word seconds + voice take -> numbered units for the orchestrator
#   n_orders  the plan -> one order per worker agent; an agent nobody calls gets "none", so the engine passes it over and nothing is paid
#   n_check   the workers' tables -> faults by code, sent back to the worker who made them (at most twice)
#   n_build   tables -> score.json, then the checks across layers: among them the same word twice on screen and words left from the phrase before
#   n_film    the score -> the film with the voice take, through the PC's one lock, ffmpeg with 6 threads
import hashlib, importlib.util, json, os, re, sys, time
from collections import Counter
import safe, programs
from flow import Broke, content
from flow_tools import tool, CHECKS
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NIGHT = os.path.join(APP, "research", "night of roles")
MINE = os.path.join(NIGHT, "in the app"); B = os.path.join(NIGHT, "words B layers")
RUNS_CODE = True                                                              # it loads the drawing code of a research folder
AGENTS = ("reader", "layout", "colour", "motion", "shapes", "picture")
TABLES = {"reader": ["reader.key", "reader.volume"], "layout": ["layout.lines"], "colour": ["colour.ground"], "motion": ["motion.enter", "motion.act"],
          "shapes": ["shapes.figure"], "timer": ["picture.timer"], "dresser": ["picture.dress"], "placer": ["picture.place"]}
_mod = {}
def layers():
    if "L" not in _mod:
        for p in (os.path.join(APP, "tools"), os.path.join(APP, "research", "kinds by skill", "words on screen", "tool")): p in sys.path or sys.path.append(p)
        s = importlib.util.spec_from_file_location("night_layers", os.path.join(B, "layers.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); _mod["L"] = m
    return _mod["L"]
def folder(job): d = os.path.join(job.run.folder, "Made", "night"); os.makedirs(d, exist_ok=True); return d
def got(job, rid): return job.read(rid)["text"] if rid in job.used else ""
def jsons(t):
    """every JSON object in a text, in order (a crew's work stands in parts under headings)"""
    out, i, D = [], 0, json.JSONDecoder()
    while (i := t.find("{", i)) >= 0:
        try: d, n = D.raw_decode(t[i:]); out.append(d); i += n
        except ValueError: i += 1
    return out
def table(job, rid, part=""):
    """what an agent gave -> {phrase number: entry}; part: of a crew, the table of the job of that name (its work stands under "## part 1: <name>")"""
    t = got(job, rid)
    if part and (M := re.findall(rf"^## [^\n]*: {part}\s*\n(.*?)(?=^## |\Z)", t, re.M | re.S)): t = "\n".join(M)      # one section, or one a moment (an agent called per moment)
    d = {}
    for x in jsons(t):
        if isinstance(x, dict): d = {**x, **d}
    return {str(a): b for a, b in d.items() if str(a).isdigit()} if isinstance(d, dict) else {}
def tables(job):
    r = lambda rid, k="": table(job, rid, k)
    return {"reader.key": r("t_reader", "key"), "reader.volume": r("t_reader", "volume"), "layout.lines": r("t_layout"), "colour.ground": r("t_colour"),
            "motion.enter": r("t_motion", "enter"), "motion.act": r("t_motion", "act"), "shapes.figure": r("t_shapes"),
            "picture.timer": r("t_timer"), "picture.dress": r("t_dresser"), "picture.place": r("t_placer")}

# ---------- the script as units ----------
def times_file(job):
    d = folder(job); f = os.path.join(d, "times.json"); T = json.loads(got(job, "times")); wav = next((x for x in job.read("voice").get("files") or []), "")
    if not os.path.isfile(wav): raise Broke("the voice take is not there", True)
    T["audio"] = os.path.relpath(wav, d).replace("\\", "/"); safe.write_json(f, T); return f, T
@tool("n_units", "word seconds and voice take -> the script cut where a screen may end, numbered")
def n_units(job, maker):
    L = layers(); f, T = times_file(job); W = T["words"]; U = L.units(W)
    t = "\n".join(f"{i+1}. {L.text(W, u)}   (starts {W[u[0]]['s']:.1f} s)" for i, u in enumerate(U))
    return {g: content(t) for g in job.gives} | {"said": f"{len(U)} units, {len(W)} words, {T['length']} s"}
def units_of(job):
    L = layers(); T = json.loads(got(job, "times")) if "times" in job.used else json.load(open(os.path.join(folder(job), "times.json"), encoding="utf-8")); return L, T["words"], L.units(T["words"])

# ---------- the plan ----------
def plan_of(t, n_units):
    """-> (the plan mended: every unit once and in order, what was wrong with it)"""
    bad = []
    J = jsons(t)
    d = next((x for x in J if isinstance(x, dict) and x.get("phrases")), None)
    if d is None: return None, ["the plan is no JSON with \"phrases\""]
    L = layers(); got_, P, seen = 0, [], []
    for p in d["phrases"]:
        seen += list(p.get("units") or [])
        us = [u for u in p.get("units") or [] if isinstance(u, int) and u > got_]
        if not us: continue
        us = list(range(got_ + 1, min(max(us), n_units) + 1))
        if not us: continue
        got_ = us[-1]; call = {}
        for k, v in (p.get("call") or {}).items():
            k2 = str(k).lower().strip(); v = [v] if isinstance(v, str) else [str(x) for x in v or []]
            if k2 not in AGENTS: bad.append(f"there is no agent '{k}'; there is: {', '.join(AGENTS)}"); continue
            if k2 == "picture" and not any(n in " ".join(v) for n in L.PIECES): bad.append(f"the picture line of units {us} names no drawing that exists; there is: {', '.join(L.PIECES)}")
            call[k2] = v
        P.append({"units": us, "call": call, "handover": p.get("handover") or {}})
    if seen != list(range(1, n_units + 1)): bad.append(f"every unit 1 to {n_units} must stand in exactly one phrase, in order")
    if got_ < n_units: P.append({"units": list(range(got_ + 1, n_units + 1)), "call": {}, "handover": {}})
    return {"hero": d.get("hero", ""), "phrases": P}, bad
def n_plan(job, out):
    t = next(iter(out.values()), ""); n = len([l for l in got(job, "units").splitlines() if re.match(r"\d+\.", l)])
    return plan_of(t, n)[1][:8]
CHECKS["n_plan"] = n_plan
def phrases(job):
    L, W, U = units_of(job); P, _ = plan_of(got(job, "plan"), len(U))
    if P is None: raise Broke("there is no plan that can be read", True)
    for n, p in enumerate(P["phrases"], 1): p["n"] = n; p["ids"] = [i for u in p["units"] for i in U[u - 1]]; p["text"] = L.text(W, p["ids"])
    return P
@tool("n_orders", "the plan -> one order for each worker agent; an agent nobody calls gets none")
def n_orders(job, maker):
    P = phrases(job)["phrases"]; out = {}; called = []
    if "calls" in job.gives:                                                   # for agents that work only when named (engine/flow.py plan_rows): one row a moment and agent
        rows = [f"| {p['n']} | {w} | phrase {p['n']}: \"{p['text']}\" -- director: {' / '.join(p['call'][a]).replace(chr(10), ' ')} |" for p in P for a in p["call"] for w in (("timer", "dresser", "placer") if a == "picture" else (a,))]
        out["calls"] = content("| moment | agent | lines |\n" + "\n".join(rows))
    for g in (g for g in job.gives if g != "calls"):
        a = g[2:]; who = [p for p in P if a in p["call"]]
        if who: called.append(f"{a} ({len(who)})")
        t = "PHRASES (number, words, the director's line):\n" + "\n".join(f"{p['n']}. \"{p['text']}\"  -- director: {' / '.join(p['call'][a])}" for p in who)
        out[g] = content(t) if who else content("", none=True)
    return out | {"said": "called: " + ", ".join(called)}

# ---------- a second planner: it checks a finished plan, or took some moments itself ----------
def listed(P):
    return "\n".join(f"{p['n']}. units {p['units']} \"{p['text']}\" | " + ("; ".join(f"{a}: {' / '.join(v)}" for a, v in p["call"].items()) or "nobody") for p in P)
@tool("n_list", "a cheap planner's draft -> one numbered line a moment")
def n_list(job, maker):
    L, W, U = units_of(job); P, _ = plan_of(got(job, "draft"), len(U))
    if P is None: raise Broke("there is no draft that can be read", True)
    for n, p in enumerate(P["phrases"], 1): p["n"] = n; p["text"] = L.text(W, [i for u in p["units"] for i in U[u - 1]])
    return {g: content(listed(P["phrases"])) for g in job.gives} | {"said": f"{len(P['phrases'])} moments"}
def ups_of(t):
    v = next((x for x in jsons(t) if isinstance(x, dict) and "up" in x), {})
    return [x for x in v.get("up") or [] if isinstance(x, dict) and x.get("units") and x.get("agent") in AGENTS]
@tool("n_ups", "the decisions a cheap planner or router passes up -> one list; none: the strong model is not called")
def n_ups(job, maker):
    U = ups_of("\n".join(got(job, x) for x in job.used if x in ("routed", "draft")))
    L, W, units = units_of(job)                                                # everything Opus needs is in this one text: an agent is passed over only when ALL it reads is "none"
    t = "THE SCRIPT, numbered units\n" + "\n".join(f"{i+1}. {L.text(W, u)}" for i, u in enumerate(units))
    if got(job, "draft") and (D := plan_of(got(job, "draft"), len(units))[0]):
        for n, q in enumerate(D["phrases"], 1): q["n"] = n; q["text"] = L.text(W, [i for u in q["units"] for i in units[u - 1]])
        t += "\n\nTHE CHEAPER PLANNER'S DRAFT, a line a moment\n" + listed(D["phrases"])
    t += "\n\nDECISIONS PASSED UP TO YOU\n" + "\n".join(f"- units {x['units']}, agent {x['agent']}: {x.get('question') or x.get('why') or ''}" for x in U)
    return {g: content(t) if U else content("", none=True) for g in job.gives} | {"said": f"{len(U)} passed up"}
@tool("n_merge", "the cheap plan, and what the stronger planner wrote -> the plan")
def n_merge(job, maker):
    L, W, U = units_of(job); D, _ = plan_of(got(job, "draft"), len(U)); P = D["phrases"]; did = []
    J = [x for x in jsons(got(job, "verdict")) if isinstance(x, dict)]
    v = next((x for x in J if "changes" in x or "join" in x), None)
    if v:                                                                      # it checked the whole draft: per moment only what it rewrites
        for k, c in (v.get("changes") or {}).items():
            if str(k).isdigit() and 0 < int(k) <= len(P) and isinstance(c, dict):
                call = P[int(k) - 1]["call"]
                for a, lines in c.items():
                    if a not in AGENTS: continue
                    if lines: call[a] = [lines] if isinstance(lines, str) else lines; did.append(f"moment {k}: {a}")
                    elif a in call: del call[a]; did.append(f"moment {k}: {a} removed")
        for k in sorted({int(x) for x in v.get("join") or [] if str(x).isdigit() and 0 < int(x) < len(P)}, reverse=True):
            a, b = P[k - 1], P[k]; a["units"] += b["units"]; [a["call"].setdefault(x, y) for x, y in b["call"].items()]; del P[k]; did.append(f"moment {k} joined with {k + 1}")
    f = next((x for x in J if "fixed" in x), None)
    for d in (f or {}).get("fixed") or []:                                     # single decisions it took
        us = [u for u in d.get("units") or [] if isinstance(u, int)]; a = d.get("agent"); lines = d.get("lines")
        if not us or a not in AGENTS: continue
        p = next((p for p in P if us[0] in p["units"]), None)
        if not p: continue
        if lines: p["call"][a] = [lines] if isinstance(lines, str) else lines; did.append(f"units {us}: {a}")
        elif a in p["call"]: del p["call"][a]; did.append(f"units {us}: {a} removed")
    t = json.dumps({"hero": D.get("hero", ""), "phrases": [{k: p.get(k) or {} for k in ("units", "call", "handover")} for p in P]}, ensure_ascii=False)
    safe.write_json(os.path.join(folder(job), "merge.json"), did)
    return {g: content(t) for g in job.gives} | {"said": f"{len(did)} decisions from the stronger planner"}

# ---------- faults in one worker's table ----------
def faults_of(P, T):
    L = layers(); plain = L.plain; bad = []
    words = lambda p: [plain(w) for w in p["text"].split()]
    def say(agent, what, fix): bad.append({"agent": agent, "problem": what, "fix": fix})
    for p in P:
        n = str(p["n"]); W = words(p); c = p["call"]; said = f"phrase {n} \"{p['text']}\""
        has = lambda w: all(x in W for x in [plain(y) for y in str(w or "").split()] if x) and bool(plain(str(w or "")))
        def need(agent, t):
            if n not in T[t]: say(agent, f"{said}: there is no entry for it", f"give an entry for phrase {n}"); return None
            return T[t][n]
        if "reader" in c:
            k = need("reader", "reader.key")
            if k is not None and (not has(k) or plain(str(k).split()[0]) in L.LITTLE and len(str(k).split()) == 1): say("reader", f"{said}: the key '{k}' is not a word of the phrase that can carry it", "copy one strong word of the phrase letter for letter")
            v = need("reader", "reader.volume")
            if v is not None and v not in ("quiet", "loud"): say("reader", f"{said}: volume '{v}'", "quiet or loud")
        if "layout" in c:
            v = need("layout", "layout.lines")
            if v is not None and (not isinstance(v, list) or [plain(w) for l in v for w in str(l).split() if plain(w)] != W): say("layout", f"{said}: the lines {json.dumps(v)} do not hold exactly its words in order", "every word once, in order, letter for letter")
        if "colour" in c:
            v = need("colour", "colour.ground")
            if v is not None and (not isinstance(v, str) or v not in L.SETS): say("colour", f"{said}: there is no colour set '{v}'", "one of " + ", ".join(L.SETS))
        if "motion" in c:
            v = need("motion", "motion.enter")
            if v is not None and (not str(v).split() or str(v).split()[0] not in L.ENTERS): say("motion", f"{said}: there is no way of arriving '{v}'", "one of " + ", ".join(L.ENTERS))
            a = need("motion", "motion.act")
            if a is not None:
                if not isinstance(a, dict) or not isinstance(a.get("in"), str) or not isinstance(a.get("do", ""), str) or a.get("in") not in L.INS or a.get("do") not in ["", *L.ACTS]: say("motion", f"{said}: the act entry {json.dumps(a)} is not on the lists", "in: " + ", ".join(L.INS) + "; do: empty or " + ", ".join(L.ACTS))
                elif a.get("do") and not has(a.get("of")): say("motion", f"{said}: the act is on '{a.get('of')}', which is not in the phrase", "copy a word of the phrase")
        if "shapes" in c:
            f = need("shapes", "shapes.figure")
            if f is not None:
                if not isinstance(f, dict) or f.get("kind") not in ("underline", "box", "strike", "ring", "bar", "dots", "count", "pile", "none"): say("shapes", f"{said}: the figure {json.dumps(f)} is not on the list", "use a kind from the list")
                elif any(f.get(k) and not has(f.get(k)) for k in ("of", "at", "until")): say("shapes", f"{said}: the figure {json.dumps(f)} names a word that is not in the phrase", "copy words of the phrase letter for letter")
        if "picture" in c:
            t = need("timer", "picture.timer")
            if t is not None:
                on = t.get("on") if isinstance(t, dict) else None
                if not isinstance(t, dict) or t.get("piece") not in L.PIECES: say("timer", f"{said}: the drawing in {json.dumps(t)} does not exist", "one of " + ", ".join(L.PIECES))
                elif not on or not all(has(w) for w in on): say("timer", f"{said}: the words in \"on\" {json.dumps(on)} are not all words of the phrase", "copy words of the phrase letter for letter, at least one")
            d = need("dresser", "picture.dress")
            if d is not None and (not isinstance(d, dict) or d.get("piece") not in L.PIECES or not isinstance(d.get("labels", []), list)): say("dresser", f"{said}: {json.dumps(d)} is not a drawing with its labels", "piece: one of " + ", ".join(L.PIECES) + "; labels: a list")
            elif d is not None and d.get("piece") == "blocks" and not all(isinstance(x, (int, float)) for x in d.get("values") or [None]): say("dresser", f"{said}: blocks needs \"values\" as numbers", "add values")
            w = T["picture.place"].get(n)
            if w and not has(w): say("placer", f"{said}: '{w}' is not a word of the phrase", "a word of the phrase, or empty")
    for p, q in zip([p for p in P if "colour" in p["call"]], [p for p in P if "colour" in p["call"]][1:]):
        if T["colour.ground"].get(str(p["n"])) and T["colour.ground"].get(str(p["n"])) == T["colour.ground"].get(str(q["n"])): say("colour", f"phrases {p['n']} and {q['n']} got the same set, so the turn is not seen", f"another set for phrase {q['n']}")
    quiet = [n for n, v in T["reader.volume"].items() if v == "quiet"]
    if len(quiet) > 8: say("reader", f"{len(quiet)} phrases are quiet", "at most 6 quiet, the rest loud")
    return bad
@tool("n_check", "every worker's table -> faults by code, sent back to who made the table")
def n_check(job, maker):
    P = phrases(job)["phrases"]; bad = faults_of(P, tables(job))
    for x in bad:                                                              # an agent called per moment is told which moment, else nobody would know who works again
        if job.run.A.get(x["agent"], {}).get("named_in"):
            m = re.match(r"phrases? (\d+)(?: and (\d+))?", x["problem"]); x["pieces"] = [f"moment {m[2] or m[1]}"] if m else "all"
    t = "\n".join(f"- {x['agent']}: {x['problem']}" for x in bad) or "code found no fault in the tables"
    return {g: content(t) for g in job.gives} | {"issues": bad, "said": f"{len(bad)} faults in the tables"}

# ---------- what stands on the screen, frame by frame ----------
def seen(F, step=2):
    """every text drawn at every second frame (words AND the labels inside drawings), by recording the drawing calls instead of laying ink
    -> [(frame, screen whose moment it is, [(screen that drew it, plain word, x, y)])]"""
    L = layers(); K = sys.modules["kinetic"]; plain = L.plain; real_word, real_draw = K.Kit.word, F.draw_screen; rec, at = [], [0]
    def word(self, text, size, colour, M, name="black", track=-.01, alpha=1.0):
        if alpha * self.alpha < .3 or len(plain(text)) < 2: return
        A = self.M @ M; x, y = A[0, 2] / self.k, A[1, 2] / self.k
        for w in str(text).split():
            if len(plain(w)) > 1 and -200 < x < 1280 and -100 < y < 2000: rec.append((at[0], plain(w), round(x), round(y)))
    def draw(kit, x, f, M, alpha=1.0):
        keep = at[0]; at[0] = x.n; real_draw(kit, x, f, M, alpha); at[0] = keep
    K.Kit.word = word; F.draw_screen = draw; out = []
    try:
        for f in range(0, F.frames, step):
            i = max(k for k, x in enumerate(F.screens) if x.t0 <= f or k == 0); x = F.screens[i]; rec.clear(); F.moment(f, .1)
            e = x.enter
            if e["how"] in ("flood", "wipe") and i and f - x.t0 > e["over"] * .55 and f < x.t0 + e["over"]: rec[:] = [r for r in rec if r[0] == x.n]      # the old screen is covered by then
            out.append((f, x.n, list(rec)))
    finally: K.Kit.word = real_word; del F.draw_screen
    return out
def twice_and_left(F):
    """-> (the same word twice at one moment, words of the phrase before still there once the new phrase is heard)"""
    L = layers(); plain = L.plain; twice, left = {}, {}
    for f, n, R in seen(F):
        x = F.screens[n - 1]; own = Counter(plain(t.text0) for t in x.things if t.kind == "word")
        meant = {plain(t.text0) for t in x.things if t.kind == "word" and any(a["do"] in ("repeat", "split") for a in t.fx)}
        C = {}
        for s, w, px, py in R:
            if not any(abs(px - a) < 45 and abs(py - b) < 45 for a, b, _ in C.get(w, [])): C.setdefault(w, []).append((px, py, s))
        for w, at in C.items():
            if w in L.LITTLE or w in meant: continue
            if len(at) > max(1, own[w]): twice.setdefault((n, w), []).append((f, sorted({s for _, _, s in at})))
        if n > 1 and f > x.on + 4:
            old = [w for s, w, _, _ in R if s == n - 1]
            if old: left.setdefault(n, []).append((f, old[0]))
    return twice, left
def clean(run_dir, keep_log):
    """code's own repairs of the two faults, until none is left or nothing more can be done"""
    L = layers(); K = sys.modules["kinetic"]; plain = L.plain; f = os.path.join(run_dir, "score.json")
    for round_ in range(4):
        F = K.Film(f); twice, left = twice_and_left(F); sc = json.load(open(f, encoding="utf-8"))
        found = [f"screen {n}: '{w}' is twice on screen at {len(v)} sampled frames, from {v[0][0] / 30:.2f} s (drawn by screens {v[0][1]})" for (n, w), v in twice.items()]
        found += [f"screen {n}: words of screen {n - 1} are still there at {v[0][0] / 30:.2f} s, after its first word is heard" for n, v in left.items()]
        keep_log.append({"round": round_, "found": found})
        if not found or round_ == 3: return found
        changed = False
        for n, v in left.items():
            q = sc["screens"][n - 1]
            if q.get("enter") != "cut": q["enter"] = "cut"; changed = True
        for (n, w), v in twice.items():
            drawn = v[0][1]; q = sc["screens"][n - 1]
            if len(drawn) > 1 or drawn[0] != n:                                # one of them is the screen before: it goes at once
                if q.get("enter") != "cut": q["enter"] = "cut"; changed = True
                continue
            note = q.get("note") or {}; i = next((i for i, t in enumerate(note.get("labels", [])) if w in [plain(x) for x in str(t).split()]), None)
            if i is None: continue
            note["labels"][i] = ""                                             # the narrator's line keeps the word: the drawing goes without that label
            if note.get("piece") == "cards" and not any(note["labels"]):       # cards with nothing on them say nothing: the drawing goes
                q.pop("paint", None); q.pop("note", None); q["lines"] = [l for l in q["lines"] if l.get("id") != "pic"]
            changed = True
        if not changed: return found
        safe.write_text(f, json.dumps(sc, ensure_ascii=False, indent=1))
    return found

# ---------- tables -> score ----------
def build(job):
    L, W, U = units_of(job); d = folder(job); run = os.path.join(d, "build"); os.makedirs(run, exist_ok=True)
    P = phrases(job)["phrases"]; T = tables(job); notes = []
    T["colour.ground"] = {n: v for n, v in T["colour.ground"].items() if isinstance(v, str)}      # a colour set is a name; what is still anything else after two corrections is left to code
    for p in P:                                                                # the three picture workers' tables become the one the drawing code reads
        n = str(p["n"]); c = p["call"]
        if "picture" not in c: continue
        t = T["picture.timer"].get(n) if isinstance(T["picture.timer"].get(n), dict) else {}; dr = T["picture.dress"].get(n) if isinstance(T["picture.dress"].get(n), dict) else {}
        piece = dr.get("piece") if dr.get("piece") in L.PIECES else t.get("piece")
        if piece not in L.PIECES: continue
        pick = {**dr, "piece": piece, "labels": [str(v) for v in dr.get("labels") or []], "on": t.get("on") or []}
        T.setdefault("picture.pick", {})[n] = pick
    for k, v in T.items():
        if k.startswith("picture.") and k != "picture.pick": continue
        safe.write_json(os.path.join(run, k + ".json"), v)
    safe.write_json(os.path.join(run, "picture.pick.json"), T.get("picture.pick", {}))
    safe.write_json(os.path.join(run, "plan.json"), {"phrases": [{"units": p["units"], "call": p["call"], "handover": p["handover"]} for p in P]})
    tf = os.path.join(d, "times.json"); safe.write_json(os.path.join(run, "meta.json"), {"times": os.path.relpath(tf, run).replace("\\", "/")})
    R = L.Run.__new__(L.Run); R.dir = run; R.times_file = tf; R.T = json.load(open(tf, encoding="utf-8")); R.W = R.T["words"]; R.U = L.units(R.W)
    R.build(); sf = os.path.join(run, "score.json"); sc = json.load(open(sf, encoding="utf-8")); safe.write_text(sf, json.dumps(sc, ensure_ascii=False, indent=1))
    sc["code"] = os.path.relpath(os.path.join(MINE, "night_pictures.py"), run).replace("\\", "/"); safe.write_text(sf, json.dumps(sc, ensure_ascii=False, indent=1))
    K = sys.modules["kinetic"]; bad, cross = R.check(); log = []
    notes += [f"phrase {n}: the placer chose '{w}'; not moved (these drawings have no place for a spoken word; taking it out of the text breaks the sentence)" for n, w in T["picture.place"].items() if w]; left = clean(run, log); bad2, _ = K.Film(sf).check()
    return run, notes, bad2 + cross, left, log
@tool("n_build", "the tables -> the score; code places everything, checks and repairs (words on words, the same word twice, leftovers)")
def n_build(job, maker):
    t0 = time.time(); run, notes, bad, left, log = build(job); sf = os.path.join(run, "score.json")
    first = log[0]["found"] if log else []
    report = {"score checks left": bad, "twice or left over, as first built": first, "twice or left over, after code's repairs": left, "placed": notes, "seconds": round(time.time() - t0, 1)}
    safe.write_json(os.path.join(run, "report.json"), report)
    out = {}
    for g in job.gives:
        if g == "score": out[g] = content(open(sf, encoding="utf-8").read(), data={"score": sf.replace("\\", "/")})
        else: out[g] = content(json.dumps(report, ensure_ascii=False, indent=1))
    return out | {"said": f"{len(first)} words twice or left over at first, {len(left)} after repair; {len(bad)} other faults"}

# ---------- the film ----------
@tool("n_film", "the score -> the film with the voice take")
def n_film(job, maker):
    sf = job.read("score")["data"]["score"]; d = folder(job); mp4 = os.path.join(d, "film " + hashlib.sha256(open(sf, "rb").read()).hexdigest()[:8] + ".mp4")
    w0 = time.time(); waited = 0.0
    if not os.path.isfile(mp4):
        job.tell("Makes the film")
        with safe.heavy("night: the film of words", job, sort="render"):
            waited = time.time() - w0; r = programs.run([programs.PY, os.path.join(MINE, "film.py"), sf, mp4], 2400, "making the film", job)
        if not os.path.isfile(mp4): raise Broke("the film could not be made: " + (r.stdout + r.stderr)[-300:])
        safe.write_text(mp4 + ".txt", r.stdout + f"\nwaited for the lock {waited:.0f} s, made in {time.time() - w0 - waited:.0f} s")
    return {g: content("The film with the voice", [mp4]) for g in job.gives} | {"said": f"the film is made; waited {waited:.0f} s for the lock, {time.time() - w0 - waited:.0f} s to make"}
