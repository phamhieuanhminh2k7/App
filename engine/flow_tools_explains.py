# ONE PERSON EXPLAINS (raw footage -> short, kind 4): what the picture lacks is drawn, and the person's own videos say where it goes (24 December 2026). Written on top of
# engine/flow_tools_raw.py and flow_tools_pack.py; the drawing is done by research/raw to short/explains/tool (explain.py: the stage; subject.py: the drawn film) and the 2D kit.
#   explains_cut    the KEEP lines + the person's stage -> the cut film with room for the subject, its words, each line with its seconds       (data "base")
#   explains_draft  the shows + the drawings' code -> stills of the short with the drawings in place, before the film is made
#   explains_film   the same -> the finished short, checked by the kit's check
#   explains_side   the original above, the short below, one still every two seconds, and the numbers against the person's limits
# Checks of the agents' answers: explains_person (rules, look and stage), explains_shows (moments that exist, within the person's limit), explains_code (the drawings run).
import json, os, re, shutil
import programs, safe
from flow import Broke, content
from flow_tools import tool, CHECKS
from flow_tools_raw import APP, data, folder, key_of, kit, out, text_of, written, json_of
from flow_tools_pack import lines, planned, KEEP
from flow_tools_explainer import fenced, forbidden, functions
RUNS_CODE = True                                                               # it draws with code an agent wrote: in a browser's own closed room, without the net
TOOL = os.path.join(APP, "research", "raw to short", "explains", "tool"); SHAPES = {"whole": "page", "cut out": "back", "split": "low"}; WINDOW = {"whole": 860, "cut out": 860, "split": 760}
def run(program, *a, minutes=60):
    r = programs.run([programs.PY, os.path.join(TOOL, program + ".py"), *a], minutes * 60, "the explainer's " + program)
    if r.returncode or "WRONG:" in r.stdout: raise Broke((r.stdout[r.stdout.find("WRONG"):] if "WRONG" in r.stdout else r.stderr.strip()[-1200:] or r.stdout.strip()[-1200:] or "it stopped without a word")[:1800])
    return r.stdout
def found(job, key, answers=None):
    """the last JSON among what is answered or read that has this key"""
    R = None
    for t in (answers.values() if answers is not None else [job.read(x).get("text") or "" for x in job.used]):
        try: d = json_of(t or "")
        except ValueError: continue
        if isinstance(d, dict) and key in d: R = d
    return R
# ---------- the person ----------
def person(job, answers=None):
    d = found(job, "stage", answers)
    if d is None: raise Broke("the person's JSON with \"stage\", \"limits\" and \"look\" is not among what this step reads", True)
    if d["stage"] not in SHAPES: raise Broke(f"\"stage\" is one of: {', '.join(SHAPES)}")
    L = d.get("limits") or {}; n, least = L.get("shows_a_minute"), L.get("shortest_show")
    if not isinstance(n, (int, float)) or not .5 <= n <= 30: raise Broke("\"limits\" wants \"shows_a_minute\": a number from 0.5 to 30")
    if not isinstance(least, (int, float)) or not .8 <= least <= 20: raise Broke("\"limits\" wants \"shortest_show\": seconds from 0.8 to 20")
    k = d.get("look") or {}; f = os.path.join(folder(job), f"look {key_of(json.dumps(k, sort_keys=True))}.json"); os.path.isfile(f) or safe.write_json(f, k, None); kit("compare", "look", f, minutes=5); return d, f
def check_person(job, answers):
    t = "\n".join(x or "" for x in answers.values()); L = [x for x in t.splitlines() if re.match(r"\W*[ANP]\d\b", x)]; bad = []
    if len(L) < 6: bad.append(f"only {len(L)} rules are found; each stands on a line of its own and begins with its name (A1, N1, P1)")
    bad += [f"rule {re.search(r'[ANP]\d', x)[0]} names no video that shows it" for x in L if not re.search(r"\b[0-9a-f]{4,8}\b", x)][:6]
    try: person(job, answers)
    except (Broke, ValueError) as e: bad.append(str(e)[:400])
    return bad
CHECKS["explains_person"] = check_person
# ---------- the cut ----------
def rows(T): return "\n".join(f"{i}. {l['s']:.2f} to {l['e']:.2f}: " + " ".join(f"{w['w']}@{w['s']:.2f}" for w in T["words"] if w["line"] == i) for i, l in enumerate(T["lines"], 1))
@tool("explains_cut", "Cuts the talk and leaves the room the person's way of showing needs")
def explains_cut(job, maker):
    d, (p, _) = data(job, "seen"), person(job); st = p["stage"]
    try: f, _ = planned(job, lines(job, KEEP))
    except Broke as e:                                                         # a little too long after the correction: still cut
        import flow_tools_pack as FP; f = FP.plan_file(job)[0]
    q = json.loads(text_of(f)); q.pop("bars", None); wide = json.loads(text_of(os.path.join(d, "seen.json")))["film"]; w = wide["w"] / wide["h"] > .75; q.update({"frame": "window", "window": WINDOW[st]} if w else {"frame": "follow"}); f = written(job, "plan " + st, q); base = os.path.join(folder(job), f"cut {key_of(d, json.dumps(q, sort_keys=True))}.mp4")
    if not os.path.isfile(base[:-4] + ".cut.txt"):
        with safe.heavy("one person explains: cutting", sort="cut"): job.tell("Cuts"); kit("cut", d, f, base)
    s = base[:-4]; run("explain", "words", base, s); T = json.loads(text_of(os.path.join(s, "times.json")))
    return out(job, f"THE CUT FILM: {T['length']:.1f} s. Every sentence with its number, its seconds, every word with the second it begins (word@second):\n{rows(T)}\nSTAGE: {st}", [base], {"base": base, "seen": d, "times": s}, f"{T['length']:.1f} s, {len(T['lines'])} sentences")
# ---------- what is shown ----------
def shows(job, answers=None):
    d = found(job, "shows", answers)
    if d is None: raise Broke("there is no JSON with \"shows\"", True)
    s = data(job, "times"); T = json.loads(text_of(os.path.join(s, "times.json"))); p, look = person(job); S, bad, ln = [], [], T["lines"]; W = T["words"]; bare = lambda x: re.sub(r"[^\w]", "", x.lower())
    def at(q, key, n, end=False):
        m = re.match(r"\s*(\d+)\s*:\s*(.+)$", str(q.get(key, "")))
        if not m or not 1 <= int(m[1]) <= len(ln): bad.append(f"show {n}: \"{key}\" wants the number of a sentence, a colon and words of it, like \"2: 130 pages\""); return None
        H = [w for w in W if w["line"] == int(m[1])]; Q = [bare(x) for x in m[2].split() if bare(x)]; B = [bare(w["w"]) for w in H]; i = next((i for i in range(len(B)) if Q and B[i:i + len(Q)] == Q), None)
        if i is None: bad.append(f"show {n}: \"{m[2]}\" is not said in sentence {m[1]}: \"{ln[int(m[1]) - 1]['text'][:120]}\""); return None
        return H[i + len(Q) - 1]["e"] if end else H[i]["s"]
    for n, q in enumerate(d["shows"], 1):
        a, b = at(q, "from", n), at(q, "to", n, True)
        if a is None or b is None: continue
        if not str(q.get("seen", "")).strip(): bad.append(f"show {n}: \"seen\" says what is drawn and what moves on which word")
        b = min(T["length"], b + .35)
        if b - a < p["limits"]["shortest_show"] - .3: bad.append(f"show {n} stands {b - a:.1f} s; this person's shortest is {p['limits']['shortest_show']} s: take more words, or leave it out")
        if b - a > 15: bad.append(f"show {n} stands {b - a:.1f} s: at most 15; divide it")
        if S and a < S[-1]["b"] - .36: bad.append(f"show {n} begins before show {n - 1} is over")
        if S: S[-1]["b"] = min(S[-1]["b"], max(S[-1]["a"] + .5, a - .05))
        S.append({"n": n, "a": max(0, a - .15), "b": b, **{k: q.get(k) for k in ("from", "to", "seen", "source")}})
    most = max(1, round(p["limits"]["shows_a_minute"] * T["length"] / 60 + .49)); 
    if len(d["shows"]) > most: bad.append(f"{len(d['shows'])} shows; this person bears {most} in {T['length']:.0f} s: keep the ones without which the sentence is not understood")
    share = sum(q["b"] - q["a"] for q in S) / T["length"]
    if p["stage"] == "whole" and share > .55: bad.append(f"the person is away for {share:.0%} of the short; at most half")
    if S and S[0]["a"] < 2 and p["stage"] == "whole": bad.append("show 1 comes in the first two seconds: there the person speaks")
    if not S and not bad: bad.append("no show at all: then this is the pack's work (cuts and subtitles) and not this one's")
    return S, T, p, look, s, bad
def check_shows(job, answers):
    if not any('"shows"' in (x or "") for x in answers.values()): return ["the answer holds no JSON with \"shows\""] if not job.mode else []
    try: return shows(job, answers)[5][:12]
    except (Broke, ValueError, KeyError, TypeError) as e: return [f"{type(e).__name__}: {e}"[:400]]
CHECKS["explains_shows"] = check_shows
# ---------- the drawings ----------
def code_of(job, answers=None): return next((fenced(t) for t in (answers.values() if answers is not None else reversed([job.read(x).get("text") or "" for x in job.used])) if re.search(r"^function show_\d", t or "", re.M)), None)
GAP = "scene({a:.3f}, {b:.3f}, g => g.fill(GROUND));"
def laid(job, S, T, p, look, code, times):
    """the drawings and the clock in a folder of their own -> the file subject.py wants"""
    L = json.loads(text_of(look))["colours"]; d = os.path.join(folder(job), "drawn " + key_of(code, json.dumps([S, T["length"], p["stage"], L], sort_keys=True))); os.makedirs(d, exist_ok=True); shutil.copy2(os.path.join(times, "times.json"), d); f = os.path.join(d, "show.js"); V, t = [], 0.
    for q in S:
        if q["a"] > t + .01: V.append(GAP.format(a=t, b=q["a"]))
        V.append(f"scene({q['a']:.3f}, {q['b']:.3f}, (g, t) => {{ g.fill(GROUND); show_{q['n']}(g, t, {q['a']:.3f}, {q['b']:.3f}); }});"); t = q["b"]
    if t < T["length"]: V.append(GAP.format(a=t, b=T["length"] + 1))
    safe.write_text(f, f"LOOK.grain = 0; subtitles = () => {{ }}; const GROUND = {json.dumps(L['edge'])}, ACCENT = {json.dumps(L['accent'])}, SECOND = {json.dumps(L['second'])}, PAPER_ = {json.dumps(L['paper'])}, INK_ = {json.dumps(L['ink'])}, TEXT_ = {json.dumps(L['text'])}; LOOK.ink = INK_;\n" + code); safe.write_text(f[:-3] + ".video.js", "\n".join(V)); return f
def moments(S): return [f"{q['a'] + (q['b'] - q['a']) * k:.2f}" for q in S for k in (.12, .5, .93)]
def draw(job, S, T, p, look, code, s, what="look"): f = laid(job, S, T, p, look, code, s); shape = SHAPES[p["stage"]]; run("subject", os.path.dirname(f), f, shape, what, *(moments(S) if what == "look" else [])); return what != "dry" and os.path.join(os.path.dirname(f), shape + (".jpg" if what == "look" else ".mp4"))
def check_code(job, answers):
    c = code_of(job, answers)
    if c is None: return ["no function show_1(g, t, a, b) is found, at the beginning of a line"] if not job.mode else []
    bad = forbidden(c); S, T, p, look, s, _ = shows(job); N = functions(c); bad += [f"function show_{q['n']} is missing" for q in S if f"show_{q['n']}" not in N]
    if bad: return bad
    try: draw(job, S, T, p, look, c, s, "dry")                                 # without a browser: one second, nobody waits for the PC
    except Broke as e: return ["the code does not run: " + str(e)[-700:]]
    return []
CHECKS["explains_code"] = check_code
def edit_of(job, S, p, look, film):
    st = p["stage"]; c = found(job, "captions") or {}; stage = {"show": st, "film": film, **({"top": 70} if st == "split" else {})}; things, per = [], []
    if st == "whole": stage["top"] = 470 if (json.loads(text_of(data(job, "base")[:-4] + ".json")).get("window") or 0) <= 900 else 200; things = [{"thing": "subject", "at": [q["a"], q["b"]]} for q in S]
    if st == "cut out":                                                        # he stands in front while something is shown, touching an edge of the picture; else his own room is back
        per = [{"at": 0, "room": True}]
        for k, q in enumerate(S):
            z = .48; per.append({"at": round(q["a"], 2), "size": z, "x": z / 2 if k % 2 else 1 - z / 2, "foot": 1})
            if k + 1 == len(S) or S[k + 1]["a"] - q["b"] > .7: per.append({"at": round(q["b"], 2), "room": True})
        stage["person"] = per
    return {"look": look, "stage": stage, "turns": None, "moves": [], "things": things, "captions": {"place": {"whole": .752, "cut out": .145, "split": .77}[st], **(c["captions"] if isinstance(c.get("captions"), dict) else {})}}
def ready(job):
    S, T, p, look, s, bad = shows(job); c = code_of(job)
    if c is None: raise Broke("the drawings are not there", True)
    return S, T, p, look, s, c, data(job, "base"), bad
@tool("explains_draft", "Draws stills of the short with every drawing in its place, before the film is made")
def explains_draft(job, maker):
    S, T, p, look, s, c, base, bad = ready(job); job.tell("Draws the subject")
    with safe.heavy("one person explains: the drawings", sort="render"): film = draw(job, S, T, p, look, c, s, "film"); job.tell("Lays them into the footage"); e = written(job, "edit", edit_of(job, S, p, look, film)); png = os.path.join(os.path.dirname(film), "in place.jpg"); X = []; [X.extend([f"{q['a'] + .5:.2f}", f"{(q['a'] + q['b']) / 2:.2f}", f"{q['b'] - .2:.2f}"]) for q in S]; t = run("explain", "look", base, e, png, "0.5", *X[:15], f"{T['length'] - .4:.2f}")
    return out(job, "STILLS (the second stands over each):\n" + "\n".join(f"show {q['n']}, {q['a']:.1f} to {q['b']:.1f} s, wanted: {q['seen']}" for q in S) + ("\nNOT KEPT: " + "; ".join(bad) if bad else ""), [png], {"base": base, "edit": e, "times": s}, f"{len(S)} shows, {p['stage']}")
@tool("explains_film", "Makes the finished short and checks it by numbers")
def explains_film(job, maker):
    b, e = data(job, "base"), data(job, "edit"); to = e[:-5].replace("edit ", "short ") + ".mp4"
    if not os.path.isfile(to[:-4] + ".check.txt"):
        with safe.heavy("one person explains: the short", sort="render"): job.tell("Makes the short"); run("explain", "film", b, e, to, minutes=120); job.tell("Checks it"); kit("check", to, ok=(0, 2))
    t = text_of(to[:-4] + ".check.txt"); return out(job, t, [to[:-4] + ".sheet.jpg"], {"film": to, "base": b}, f"{len(re.findall(r'^FAULT', t, re.M))} faults by numbers", video=content(t, [to], {"film": to, "base": b}))
@tool("explains_side", "Lays the original above the short, a still every two seconds, and counts against the person's limits")
def explains_side(job, maker):
    f = data(job, "film"); png = f[:-4] + ".beside.jpg"
    with safe.heavy("one person explains: beside the original", sort="stills"): kit("compare", "sheet", png, f)
    return out(job, "NUMBERS OF THE SHORT\n" + kit("compare", "count", f, minutes=5).strip() + "\n" + text_of(f[:-4] + ".check.txt")[:3000], [png], {"film": f}, "original above, short below")
