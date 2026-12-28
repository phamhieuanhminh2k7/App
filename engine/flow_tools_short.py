# The code tools and checks of a Minecraft short whose work is SPLIT BY ROLE (25 December 2026, research/inside the app/user). They stand on the kit and the
# game of engine/flow_tools_mc.py. Loaded by the last lines of engine/flow_tools.py.
#   ms_voice    the script and the voice agent's order -> the voice (engine/voice.py), brought to the kind's pace, and the picture on which every word begins
#   ms_stills   four stills of every shot that changed, on one strip with the plan's words
#   ms_cut      pictures + effects + subtitles + voice + music + sounds -> the video, sheets of it, and what was measured, also against the earlier videos of the project
#   ms_moments  the reviewer's orders -> for each moment one strip, picture after picture, for its watchers
#   checks: ms_script, ms_plan, ms_anim, ms_fx, ms_subs, ms_music, ms_orders
# THE CHANGE LOG is how the agents that put something on the picture talk to those after them. One line for each piece of time, always in this form:
#   Shot 5 | 213-245 | cake (main) x20-70 y30-62 | he x10-40 y20-80 | he's face x15-35 y20-28 | label "62.5 cm" x30-60 y12-18
#   (who | from picture - to picture | what and where: x from the left, y from the top, in % of the picture)
# An agent writes only what a machine cannot know (what is the main thing, what the others must know). Code writes the numbers (FINISH below), so a log is never wrong
# and costs nothing. Subtitles read the logs of the Animator and of Effects; the check refuses a subtitle that covers what they put there.
import collections, glob, json, math, os, re, shutil, zipfile
import numpy as np
import safe, programs, places
import flow_tools_mc as M
from flow import Broke, Stopped, content
from flow_tools import tool, CHECKS, FINISH, TRIM, MERGE, latest, one_of, rewrite
RUNS_CODE = True                                                              # ms_anim, ms_stills and ms_cut run the Animator's code (the closed kit of flow_tools_mc)
APP, W, H, FPS = M.APP, M.W, M.H, 30
LOOK = {"seconds": 32, "pace": 160, "sub_y": 62, "sub_px": 56, "sub_colour": "#FFFFFF", "stress_colour": "#FFE14D", "camera": [0.02, 0.9], "music_under": 17, "voice": "Puck"}
def look(run):
    """the numbers that are the same in every video of the project: a fixed resource of one of its agents, so the owner can change them"""
    t = next((x.get("text") for a in run.skill["agents"] for x in a["fixed"] if x["name"] == "The numbers of this kind" and x.get("text")), "{}")
    try: K = {**LOOK, **json.loads(t)}; return {**K, "sub_y": K["sub_fixed"]} if K.get("sub_fixed") else K      # sub_fixed: one row for every subtitle of every video; the others go round it, it goes round nobody
    except ValueError: return dict(LOOK)
def home(job, *more): d = os.path.join(M.folder(job), *more); os.makedirs(d, exist_ok=True); return d
def check(i):
    def f(fn): CHECKS[i] = fn; return fn
    return f
def finish(i):
    def f(fn): FINISH[i] = fn; return fn
    return f
def give(job, text, files=(), data=None, said=""): return {**{g: content(text, files, data) for g in job.gives}, "said": said}
def rows_json(t):
    """a list of JSON objects, one on each line -> ([objects], [what cannot be read])"""
    out, bad = [], []
    for l in (t or "").splitlines():
        l = l.strip().rstrip(",")
        if not l.startswith("{"): continue
        try: out.append(json.loads(l))
        except ValueError: bad.append(f"this line cannot be read as JSON: {l[:90]}")
    return out, bad
def received(t): m = re.search(r"^\W*Received:.*$", t or "", re.M); return m[0].strip(" *-") if m else "Received: (it did not say)"
def key(n): return re.sub(r"[^a-z0-9]", "", str(n or "").lower())

# ---------- the logs ----------
LINE = re.compile(r"^(Shot \d+|Effect|Words) *\| *(\d+)-(\d+) *\| *(.+)$", re.M); PART = re.compile(r"(.+?) x(\d+)-(\d+) y(\d+)-(\d+)$")
def read_log(t):
    """-> [{who, a, b, name, main, box}]"""
    out = []
    for m in LINE.finditer(t or ""):
        for p in m[4].split(" | "):
            q = PART.match(p.strip())
            if q: out.append({"who": m[1], "a": int(m[2]), "b": int(m[3]), "name": q[1].replace(" (main)", ""), "main": "(main)" in q[1], "box": [int(q[k]) for k in (2, 4, 3, 5)]})
    return out
def cross(a, b): return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
def area(a): return max(0, a[2] - a[0]) * max(0, a[3] - a[1])
def must_be_free(x):
    """what nothing may be laid on: labels, faces, what Effects wrote; the main thing as long as it is small enough to go round it"""
    n = x["name"]; return n.startswith(("label", "caption", "counter")) or n.endswith("'s face") or x["main"] and area(x["box"]) < 2600
def steps_aside(x):
    """what a subtitle leaves its row for: letters, faces, a really small main thing. For a large thing it stays: half of the subtitles of video 1 had left their row to go round things, and the eye had to look for them"""
    n = x["name"]; return n.startswith(("label", "caption", "counter")) or n.endswith("'s face") or x["main"] and area(x["box"]) < 600
def logs_of(job): return [r for x in job.used for r in read_log(job.read(x)["text"])]
def words_of(job): return M.words_of(job)

# ---------- the script and the voice ----------
def lines_of(t): return [l.strip() for l in (t or "").splitlines() if l.strip() and not l.lstrip().startswith(("#", "Title", "("))]
@check("ms_script")
def ms_script(job, out):
    t = out.get("script")
    if t is None: return []
    K = look(job.run); L = lines_of(t); n = sum(len(l.split()) for l in L); want = K["seconds"] * K["pace"] / 60; bad = []
    if not .9 * want <= n <= 1.1 * want: bad.append(f"{n} words; {round(want * .9)} to {round(want * 1.1)} are wanted, so that the video lasts about {K['seconds']} seconds")
    bad += [f"line {k} has {len(l.split())} words, at most 18" for k, l in enumerate(L, 1) if len(l.split()) > 18]
    if re.search(r"[*_\[\]()]|https?:", t): bad.append("only the spoken words: no brackets, stars, directions or links")
    return bad
@tool("ms_voice", "Lets the voice service speak the script as the voice agent ordered, brings it to the kind's pace and times every word")
def ms_voice(job, maker):
    import voice as V
    K = look(job.run); script = job.read("script")["text"] if "script" in job.used else latest(job.run, "script"); L = lines_of(script); order = next((job.read(x)["text"] for x in job.used if re.search(r"^Style:", job.read(x)["text"], re.M)), ""); S = dict(re.findall(r"^(Voice|Style|Pace):[ \t]*(.+?)[ \t]*$", order, re.M))
    if not L: raise Broke("there is no script to speak", True)
    text = " ".join(L); voice = S.get("Voice", K["voice"]).split()[0]; voice = voice if voice in V.Google.VOICES else K["voice"]; style = S.get("Style", "a quick, dry, amused narrator"); pace = float((re.search(r"\d+", S.get("Pace", "")) or [K["pace"]])[0]); pace = max(.93 * K["pace"], min(1.07 * K["pace"], pace))
    job.tell("The voice is spoken")
    try:
        job.room(V.service().price(len(text)), "google_voice"); r = V.make(text, voice, style, skill=job.run.d.get("skill"), video=job.run.name, words=False); job.spend(r["dollars"], "google_voice"); own = len(text.split()) / max(1, r["length"] - .5) * 60; k = max(.8, min(1.3, pace / own)); k = round(k, 3) if abs(k - 1) > .015 else 1.0
        job.tell("The words get their seconds"); r = V.make(text, voice, style, k, skill=job.run.d.get("skill"), video=job.run.name); X = r["words"]      # heard once, at the pace it will have
    except V.VoiceStopped as e: raise Broke({"daily_limit": "the voice service's daily limit was reached; it goes on from here when the limit is free again"}.get(e.state) or e.plain()["words"], e.state not in ("no_network", "refused", "busy"))
    if len(X) != len(text.split()): raise Broke(f"the voice has {len(X)} words, the script {len(text.split())}")
    lead = max(0, X[0]["s"] - .08); wav = os.path.join(home(job), f"voice {M.hashed(r['file'], lead)}.wav"); length = X[-1]["e"] - lead + .5
    if programs.run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-ss", f"{lead:.3f}", "-i", r["file"], "-af", "apad", "-ar", "48000", "-t", f"{length:.3f}", wav], 120, "cutting the voice").returncode: raise Broke("the voice could not be cut")
    n = math.ceil(length * FPS); it = iter(X); rows = []; pic = lambda s: max(1, round((s - lead) * FPS) + 1)
    for i, l in enumerate(L, 1): w = [next(it) for _ in l.split()]; rows.append(f"Line {i}, pictures {pic(w[0]['s'])}-{pic(w[-1]['e'])}: " + " ".join(f"{a}@{pic(b['s'])}" for a, b in zip(l.split(), w)))
    guess = sum(bool(x.get("guessed")) for x in X); real = len(X) / (X[-1]["e"] - X[0]["s"]) * 60
    T = f"The video has {n} pictures, {FPS} a second. Every word with the number of the picture on which it begins (word@picture):\n" + "\n".join(rows); note = f"{voice}, {length:.1f} s, {real:.0f} words a minute (spoken at {own:.0f})" + (f"; {guess} words were not heard clearly" if guess else "")
    Q = job.run.Q; return {**{g: content(note, [wav], {"voice": wav.replace("\\", "/"), "wpm": round(real), "length": length}) if Q[g]["kind"] == "sound" else content(T, [], {"wpm": round(real)}) for g in job.gives}, "said": note}

# ---------- the plan ----------
CHECKS["ms_plan"] = lambda job, out: [x for x in M.mc_plan(job, out) if "is not shorter than the first" not in x]      # that rule was a guess about the reference's music; it sent the Planner back in two of three videos, 60 to 70 credits each

# ---------- the Animator: its code tried, its log measured ----------
RUNS = {}
def shots_run(job, code=None):
    """every shot of the plan with what its code gives -> [(shot, result)]; the same code is worked out once"""
    S = M.rows_of(job, code); k = M.hashed(*[s["h"] for s in S], *[s["n"] for s in S])
    if k not in RUNS:
        if len(RUNS) > 6: RUNS.clear()
        RUNS[k] = M.run_all(S)
    return list(zip(S, RUNS[k]))
def declared(t):
    """what the Animator says of each shot -> {n: {"main", "look"}}"""
    out = {}
    for l in (t or "").splitlines():
        m = re.match(r"\W*Shot (\d+)\b", l)
        if not m: continue
        a = re.search(r"main: *([^|]+)", l) or re.search(r"\| *([^|]+?) \(main\)", l); b = re.search(r"look: *([^|]+)", l); d = out.setdefault(int(m[1]), {}); a and d.setdefault("main", a[1].strip().strip('"')); b and d.setdefault("look", b[1].strip())
    return out
def main_of(name, names): stem = re.sub(r"_?\d+$", "", str(name or "")); return next((x for k in ([stem] if stem != str(name) else []) + [name] for x in names if key(x) == key(k)), None)      # one of many ("steak22"): all of them together
def pieces_of(s, r):
    """a shot in pieces of time in which things stay about where they are -> [(from, to, {name: (kind, box)})]"""
    at = {int(k): v for k, v in r["seen"].items()}; F = sorted(at); out, i = [], 0
    while i < len(F):
        j = i + 1
        while j < len(F) and F[j] - F[i] < 36 and all(max(abs(p - q) for p, q in zip(at[F[i]][n][1:5], at[F[j]][n][1:5])) < 16 for n in at[F[i]] if n in at[F[j]] and at[F[i]][n][0] != "dust"): j += 1
        N = {}
        for f in F[i:j + 1]:
            for n, v in at[f].items(): N.setdefault(n, [v[0], []])[1].append(v[1:5])
        out.append((s["first"] if i == 0 else F[i], s["last"] if j >= len(F) else F[j] - 1, {n: (k, [min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B)]) for n, (k, B) in N.items()})); i = j
    return out
def anim_text(job, code, log):
    D = declared(log); out = ["CHANGE LOG of the Animator: what is where on the picture (numbers by code; x from the left, y from the top, in %)", received(log)]
    for s, r in shots_run(job, code):
        d = D.get(s["n"], {})
        if "error" in r: out.append(f"Shot {s['n']} | {s['first']}-{s['last']} | (its code does not run)"); continue
        names = {n for f in r["seen"].values() for n in f}; main = main_of(d.get("main"), names); out.append(f"Shot {s['n']} | main: {d.get('main', '?')} | look: {d.get('look', '')}")
        for a, b, N in pieces_of(s, r):
            keep = sorted(((n, k, x) for n, (k, x) in N.items() if k != "dust" and (n == main or k.startswith("label") or n.endswith("'s face") or area(x) > 60)), key=lambda q: (q[0] != main, not q[1].startswith("label"), -area(q[2])))[:9]
            out.append(f"Shot {s['n']} | {a}-{b} | " + " | ".join(f"{k if k.startswith('label') else n}{' (main)' if n == main else ''} x{x[0]}-{x[2]} y{x[1]}-{x[3]}" for n, k, x in keep))
    return "\n".join(out)
@finish("ms_anim")
def ms_anim_done(job, out):
    if not {"shots", "anim_log"} & set(out): return out
    return {**out, "anim_log": anim_text(job, one_of(job, out, "shots"), one_of(job, out, "anim_log"))}
def word_of(s):
    """the picture on which the thing of a shot happens, as the plan says; without one, its middle"""
    m = re.search(r"^Happens:.*?\b(?:at )?picture (\d+)", s["text"], re.M | re.I) or re.search(r"\bat picture (\d+)", s["text"], re.I); w = int(m[1]) if m else (s["first"] + s["last"]) // 2; return w if s["first"] <= w <= s["last"] else (s["first"] + s["last"]) // 2
def in_rock(job, code=None):
    """shots whose camera stands in a block of the place -> what is wrong, in plain words"""
    places_ = M.fenced(M.read_of(job, r"^def place_")); SR = [(s, r) for s, r in shots_run(job, code) if r.get("frames")]
    if not places_.strip() or not SR: return []
    J = [{"do": "inside", "code": places_, "name": s["place"], "i": s["i"], "points": [[f["cam"][0], f["cam"][1] + 1.62, f["cam"][2]] for f in r["frames"]]} for s, r in SR]; out = []
    for (s, r), x in zip(SR, M.compiled(J)):
        H_ = [r["frames"][k]["f"] for k in x.get("in") or []]
        if H_: out.append(f"Shot {s['n']}: the camera stands inside a block of the place in {len(H_)} pictures ({H_[0]} to {H_[-1]}): the viewer sees only rock. Nearer to what is filmed, from another side, or higher")
    return out
@check("ms_anim")
def ms_anim(job, out):
    if not {"shots", "anim_log"} & set(out): return []
    code, log, K = one_of(job, out, "shots"), one_of(job, out, "anim_log"), look(job.run); D = declared(log); bad = []
    if "Received:" not in (log or ""): bad.append("the log does not begin with the line \"Received: ...\": can you use the plan and the places as they are?")
    for s, r in shots_run(job, code):
        n = s["n"]
        if "error" in r: bad.append(f"Shot {n}: the code does not run: {r['error']}"); continue
        d = D.get(n); names = sorted({x for f in r["seen"].values() for x in f if not x.endswith("'s face")})
        if not d or not d.get("main"): bad.append(f"the log has no line \"Shot {n} | main: ... | look: ...\""); continue
        m = main_of(d["main"], names)
        if not m: bad.append(f"Shot {n}: the log says the main thing is \"{d['main']}\", but no thing of that name is on the picture; there are: {', '.join(names[:12]) or 'none'}"); continue
        B = [f[m] for f in r["seen"].values() if m in f]; wide, tall = max(b[3] - b[1] for b in B), max(b[4] - b[2] for b in B)
        if wide < 26 and tall < 20: bad.append(f"Shot {n}: the main thing \"{m}\" is never larger than {wide}% of the width and {tall}% of the height: bring the camera nearer (fit only round it) or make more of it")
        w = word_of(s); near = [(v[m], v) for f, v in r["seen"].items() if m in v and w - 3 <= int(f) <= w + 15]      # it comes on its word and has a third of a second and a bit to be there
        if near and not (wide < 26 and tall < 20):
            x, q = max(near, key=lambda z: z[0][4] - z[0][2]); share = max(area(z[0][1:5]) / 100 / max(1, z[0][5]) for z in near)
            if x[4] - x[2] < 20 and x[3] - x[1] < 45: bad.append(f"Shot {n}: on its word (picture {w}) the main thing \"{m}\" is only {x[4] - x[2]}% of the height: a dot on a phone. At least 20%, from its word on")
            elif share < .75 and x[5] < 80 and m + "'s face" not in q: bad.append(f"Shot {n}: on its word (picture {w}) {100 - share * 100:.0f}% of the main thing \"{m}\" lies outside the picture: put all of it into fit")
        if len(B) < .4 * len(r["seen"]): bad.append(f"Shot {n}: the main thing \"{m}\" is on the picture only {len(B) * 100 // len(r['seen'])}% of the time")
        p = float(np.median(r["pace"])) if r.get("pace") else 0
        if p < K["camera"][0]: bad.append(f"Shot {n}: the camera stands still ({p:.2f} pictures a second); it always moves a little: {K['camera'][0] * 2:.2f} to {K['camera'][1] / 3:.2f}")
        if p > max(2.2, K["camera"][1]): bad.append(f"Shot {n}: the camera is too fast ({p:.2f} pictures a second, at most 2.2; quiet is under 0.3)")
        y0, y1 = K["sub_y"] - 3, K["sub_y"] + 3; F = [v for f in r["seen"].values() for x, v in f.items() if x == m + "'s face" or x.endswith("'s face") and r["seen"] and m == x[:-7]]; on = sum(v[2] < y1 and v[4] > y0 for v in F)
        if F and on > .4 * len(r["seen"]): bad.append(f"Shot {n}: his face lies on the subtitles' row ({y0}% to {y1}% from the top): higher or lower in the picture (bottom=720 in s.shoot keeps what is in fit above it)")
        for a, b, N in pieces_of(s, r):
            hit = [(x, y) for x, (k, bx) in N.items() if k.startswith("label") for y, (_, by) in N.items() if y.endswith("'s face") and cross(bx, by) > .3 * max(1, area(by))]
            if hit: bad.append(f"Shot {n}, pictures {a}-{b}: the label \"{hit[0][0]}\" lies on {hit[0][1]}"); break
        bad += [f"Shot {n}: {x}" for x in r["notes"] if "stands quite still" not in x]
    return (bad + in_rock(job, code))[:20]
def shots_meant(job, S):
    """which shots the words are about that ask the Animator again -> {numbers}, or None: it cannot be told"""
    N = {s["n"] for s in S}; out = set()
    for x in [*job.problems, *job.notes, *[r for r in job.run.r["requests"] if r["id"] in job.requests]]:
        t = " ".join(str(x.get(k) or "") for k in ("item", "problem", "text", "fix", "offer")); hit = {int(n) for n in re.findall(r"\bshots? (\d+)", t, re.I)} & N; hit |= {n for a, b in re.findall(r"\bshots? (\d+)(?: to |-)(\d+)", t, re.I) for n in range(int(a), int(b) + 1)} & N
        for m in re.finditer(r"\bshots? \d+((?:(?:, | and )\d+)+)", t, re.I): hit |= {int(n) for n in re.findall(r"\d+", m[1])} & N
        if not hit:
            f = [int(q) for q in re.findall(r"\bpictures? (\d+)", t)] or ([round(float(x["at"]) * FPS) + 1] if isinstance(x.get("at"), (int, float)) else []); hit = {s["n"] for s in S for q in f if s["first"] <= q <= s["last"]}
        if not hit: return None
        out |= hit
    return out or None
def tops(code):
    """the functions (and other lines) of a piece of code -> [(name, source)]"""
    import ast
    L = code.splitlines(); return [(n.name if isinstance(n, ast.FunctionDef) else next((x.id for x in ast.walk(n) if isinstance(x, ast.Name)), "?"), "\n".join(L[n.lineno - 1:n.end_lineno])) for n in ast.parse(code).body]
def trim(i):
    def f(fn): TRIM[i] = fn; return fn
    return f
@trim("ms_anim")
def ms_anim_few(job):
    """asked for some shots again: those shots, their words, their places and their code; not the whole video once more"""
    old = job.earlier("shots"); log = job.earlier("anim_log"); plan = M.read_of(job, r"^## Shot \d+"); S = M.shots_of(plan)
    if not old or not plan: return None
    try: D = M.apart(M.fenced(old["text"]))
    except SyntaxError: return None
    N = shots_meant(job, S)
    if not N or len(N) > .85 * len(S) or len(D) < 2: return None
    P = {s["place"] for s in S if s["n"] in N}; out = {}; first = plan[:plan.index("## Shot")]
    for x in job.used:
        t = job.read(x)["text"]
        if t == plan: out[x] = first + "\n\n".join(s["text"] if s["n"] in N else f"## Shot {s['n']} | {s['first']}-{s['last']} | place: {s['place']} (stays as it is)" for s in S)
        elif M.WORD.search(t) and "word@picture" in t: out[x] = "\n".join(l for l in t.splitlines() if not (m := re.match(r"Line \d+, pictures (\d+)-(\d+)", l)) or any(s["first"] - 20 <= int(m[2]) and int(m[1]) <= s["last"] + 20 for s in S if s["n"] in N))
        elif re.search(r"^def place_", t, re.M):
            try: C = dict(tops(M.fenced(t)))
            except SyntaxError: continue
            out[x] = "\n".join(v for k, v in C.items() if not k.startswith("place_") or k[6:] in P) + "\n" + "\n".join(l for l in re.split(r"^[ \t]*```.*$", t, flags=re.M)[-1].splitlines() if not any(re.search(rf"\b{q}\b", l) for q in M.places_of(plan) if q not in P))
    have = []; [have.append(h) for n in sorted(N) if n in D for h in [src for _, src in tops(D[n])] if h not in have]; out["shots"] = "\n\n".join(have); out["anim_log"] = "\n".join(l for l in (log or {"text": ""})["text"].splitlines() if not (m := re.match(r"Shot (\d+)", l)) or int(m[1]) in N)
    out["?say"] = f"You are shown only the shots that are meant ({', '.join(map(str, sorted(N)))}); all others stay as they are and are not your concern now. Give under === shots === the WHOLE function of each shot you change, and nothing of the others, and under === anim_log === the line \"Received: ...\" and one line \"Shot n | main: ... | look: ...\" for each of them. Code puts them in the place of the old ones."
    return out
def put_back(old, new):
    """a few functions among all the others: a shot replaces the shot of its number, a helper that is written otherwise gets a name of its own, so that no other shot changes with it"""
    O, N = tops(old), tops(new); have = dict(O); extra = []
    for k, v in N:
        if re.fullmatch(r"shot_\d+", k) or have.get(k) in (None, v): continue
        q = next(f"{k}_{i}" for i in range(2, 99) if f"{k}_{i}" not in have and f"{k}_{i}" not in new); N = [(q if a == k else a, re.sub(rf"\b{re.escape(k)}\b", q, b)) for a, b in N]
    num = lambda k: int(k[5:]) if re.fullmatch(r"shot_\d+", k) else None; mine = {num(k): v for k, v in N if num(k) is not None}; rest = [v for k, v in N if num(k) is None and v not in have.values()]
    return "\n\n".join([v for k, v in O if num(k) is None] + rest + [mine.pop(num(k), v) for k, v in O if num(k) is not None] + list(mine.values()))
def ms_anim_back(job, out):
    old = job.earlier("shots")
    if not old: return out
    if "shots" not in out:                                                     # only lines of the log: the others stay
        now = declared(out.get("anim_log") or ""); was = declared((job.earlier("anim_log") or {"text": ""})["text"])
        if now and set(was) - set(now): out = {**out, "anim_log": "\n".join([received(out["anim_log"])] + [f"Shot {n} | main: {d.get('main', '?')} | look: {d.get('look', '')}" for n, d in sorted({**was, **{n: {**was.get(n, {}), **d} for n, d in now.items()}}.items())])}
        return out
    try: a, b = M.fenced(old["text"]), M.fenced(out["shots"]); A, B = M.apart(a), M.apart(b)
    except SyntaxError: return out
    if not B or not set(A) - set(B): return out                                # all of it is there: it was written whole
    out = {**out, "shots": "```python\n" + put_back(a, b) + "\n```"}; was = declared((job.earlier("anim_log") or {"text": ""})["text"]); now = declared(out.get("anim_log") or ""); D = {**was, **{n: {**was.get(n, {}), **d} for n, d in now.items()}}
    out["anim_log"] = "\n".join([received(out.get("anim_log") or (job.earlier("anim_log") or {"text": ""})["text"])] + [f"Shot {n} | main: {d.get('main', '?')} | look: {d.get('look', '')}" for n, d in sorted(D.items())]); return out
MERGE["ms_anim"] = ms_anim_back
@tool("ms_stills", "Films four stills of every shot that changed and lays them on a strip with the plan's words, or the error of its code")
def ms_stills(job, maker):
    row = M.fixed_row(job)
    if row: M.BAND = (round((row - 4) / 100 * H), round((row + 4) / 100 * H))
    if job.run.R.get("anim_log", {}).get("v") and (now := anim_text(job, None, latest(job.run, "anim_log"))) != latest(job.run, "anim_log"): rewrite(job.run, "anim_log", now)      # the kit or a number of the kind changed since: the log says where things are now
    mc = M.awake(); d = home(job, "stills"); S = M.rows_of(job); Wd, _ = words_of(job); rows = []
    for s in S: s["png"] = os.path.join(d, f"Shot {s['n']:02d} {M.hashed(s['h'], s['text'])}.png")
    todo = [s for s in S if not os.path.isfile(s["png"])]
    for k, (s, r) in enumerate(zip(todo, M.run_all(todo, 4))):
        job.tell(f"Stills of shot {s['n']}, {k + 1} of {len(todo)}", k / len(todo)); foot = "THE PLAN: " + s["text"].lstrip("# ")
        if "error" in r: M.card(s["png"], f"Shot {s['n']}: THE CODE DOES NOT RUN", "ERROR: " + r["error"] + "\n\n" + foot, (1080, 640)); s["bad"] = r["error"]; continue
        raw = M.raw_of(job, f"{s['n']:02d}")
        with M.FILMING: bad = M.filmed(mc, r, s["i"], raw, (W, H), "app-still", True)
        M.panel([(os.path.join(raw, f"f{x['f']:05d}.png"), x["f"]) for x in r["frames"]], 4, 270, foot + "".join(f"\nCODE: {b}" for b in r["notes"]) + "".join(f"\nGAME: {b}" for b in bad), s["png"], Wd); s["note"] = "; ".join(r["notes"] + bad)
    for s in S: rows.append(f"- Shot {s['n']} ({s['first']}-{s['last']}, {s['place']}): " + (f"ERROR {s['bad']}" if s.get("bad") else ("new stills" if s in todo else "as it was") + (f"; {s['note']}" if s.get("note") else "")))
    if "overview" in job.gives:                                                # all shots small on one page, for who only has to know what is where: a tenth of the price of the strips
        from PIL import Image
        P = []
        for s in S:
            im = Image.open(s["png"]).convert("RGB")
            for k in (1, 3): f = os.path.join(d, f"small {s['n']:02d} {k}.png"); im.crop((k * 270, 0, (k + 1) * 270, 480)).save(f); P.append((f, f"S{s['n']} {round(s['first'] + (s['last'] - s['first']) * k / 3)}"))
        page = os.path.join(d, f"overview {M.hashed(*[s['png'] for s in S])}.png"); sheet(P, 10, 150, page); [os.remove(f) for f, _ in P]
        return {"stills": content("\n".join(rows), [s["png"] for s in S], {"shots": {str(s["n"]): s["h"] for s in S}}), "overview": content("Two pictures of every shot: S = the shot, then the picture's number.\n" + "\n".join(rows), [page]), "said": f"{len(todo)} shots filmed as stills, {len(S) - len(todo)} as they were"}
    return give(job, "\n".join(rows), [s["png"] for s in S], {"shots": {str(s["n"]): s["h"] for s in S}}, f"{len(todo)} shots filmed as stills, {len(S) - len(todo)} as they were")

# ---------- Effects ----------
FX = {"caption": ("words", "from", "to"), "counter": ("start", "end", "from", "to"), "arrow": ("on", "from", "to"), "ring": ("on", "from", "to"), "zoom": ("at",), "shake": ("at",), "flash": ("at",), "dark": ("on", "from", "to"), "grey": ("from", "to"), "sound": ("card", "at")}
def cards(kind): return {c["id"]: c for c in safe.read_json(os.path.join(APP, "resources", "cards", kind + ".json"), []) or []}
def where_is(L, name, f):
    """the box of a thing of the logs at picture f"""
    n = key(name); return next((x["box"] for x in L if x["a"] <= f <= x["b"] and n and (key(x["name"]) == n or n == "main" and x["main"])), None)
def fx_size(x): return max(5, min(14, int(x.get("size") or (10 if x["do"] == "caption" else 11))))
def fx_words(x):
    if x["do"] == "caption": return str(x.get("words", "")).upper()
    big = max(abs(float(x.get("start", 0))), abs(float(x.get("end", 0)))); return f"{x.get('before') or ''}{int(big):,}{x.get('unit') or ''}"
def fx_place(x, L):
    """where an effect that has a place lies, in % -> [x0, y0, x1, y1]; the agent says a row or a side, code works out the rest"""
    d = x["do"]
    if d in ("caption", "counter"):
        k = fx_size(x); T = wrap(fx_words(x), int(92 * W / 100 / (6.2 * k))); wide = max(text_w(t, k) for t in T) / W * 100; tall = len(T) * 10 * k / H * 100; y = float(x.get("y") or 20); cx = float(x.get("x") or 50)
        if wide < 94: cx = max(3 + wide / 2, min(97 - wide / 2, cx))
        return [round(cx - wide / 2), round(y - tall / 2), round(cx + wide / 2), round(y + tall / 2)]
    if d in ("ring", "arrow"):
        b = where_is(L, x.get("on"), int(x["from"]))
        if not b: return None
        if d == "ring": return [max(0, b[0] - 3), max(0, b[1] - 2), min(100, b[2] + 3), min(100, b[3] + 2)]
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; S = {"above": (cx - 7, b[1] - 13, cx + 7, b[1] - 1), "left": (b[0] - 22, cy - 5, b[0] - 1, cy + 5), "right": (b[2] + 1, cy - 5, b[2] + 22, cy + 5), "below": (cx - 7, b[3] + 1, cx + 7, b[3] + 13)}; return [round(v) for v in S.get(x.get("side"), S["above"])]
    return None
def ms_fx_right(job, out):
    """what code can put right by itself is not sent back: a sign that is on for too short a time stays longer"""
    if "effects" not in out: return out
    _, whole = words_of(job); L = []
    for l in out["effects"].splitlines():
        try: x = json.loads(l.strip().rstrip(",")) if l.strip().startswith("{") else None
        except ValueError: x = None
        if isinstance(x, dict) and x.get("do") in FX and "to" in FX[x["do"]] and all(isinstance(x.get(k), (int, float)) for k in ("from", "to")) and x["to"] - x["from"] < 20 and whole: x["to"] = min(whole, int(x["from"]) + 22); x["from"] = max(1, min(int(x["from"]), x["to"] - 20)); l = json.dumps(x, ensure_ascii=False)
        if isinstance(x, dict) and x.get("do") == "counter" and all(isinstance(x.get(k), (int, float)) for k in ("from", "to")):      # a number that is counted stands on its last value for 20 pictures at least (in three of four films it stood for 3 to 8)
            h = int(x["hold"]) if isinstance(x.get("hold"), (int, float)) else int(x["to"]) - 12; to = min(whole, max(int(x["to"]), h + 22)) if whole else int(x["to"]); h = min(h, to - 21)
            if (to, h) != (x["to"], x.get("hold")): x["to"], x["hold"] = to, max(int(x["from"]) + 1, h); l = json.dumps(x, ensure_ascii=False)
        L.append(l)
    return {**out, "effects": "\n".join(L)}
MERGE["ms_fx"] = ms_fx_right
@trim("ms_fx")
def ms_fx_few(job):
    """a correction of the effects: the rows as they are, and where things lie; not the plan and the stills once more"""
    old = job.earlier("effects")
    if not old or not job.problems and not job.notes: return None
    return {**{x: "(as you read it before)" for x in job.used if x in ("plan", "overview", "stills", "still_check")}, "effects": old["text"], "?say": "Give the changed list WHOLE under === effects ===, every row that stays word for word, without the rows that go."}
@check("ms_fx")
def ms_fx(job, out):
    if "effects" not in out: return []
    t = out["effects"]; X, bad = rows_json(t); L = logs_of(job); _, whole = words_of(job); snd = cards("sounds"); n = 0
    if "Received:" not in t: bad.append("your answer does not begin with the line \"Received: ...\": can you use the Animator's log and the stills?")
    for k, x in enumerate(X, 1):
        d = x.get("do"); me = f"row {k} ({d})"
        if d not in FX: bad.append(f"row {k}: there is no effect \"{d}\"; there are {', '.join(FX)}"); continue
        lack = [f for f in FX[d] if x.get(f) in (None, "")]
        if lack: bad.append(f"{me} lacks {', '.join(lack)}"); continue
        try: a = int(x.get("from", x.get("at"))); b = int(x.get("to", a)); fx_size(x)
        except (TypeError, ValueError): bad.append(f"{me}: its numbers cannot be read"); continue
        if not 1 <= a <= b <= whole: bad.append(f"{me}: the pictures {a}-{b} are not in the video (1-{whole})"); continue
        if "to" in FX[d] and b - a < 14: bad.append(f"{me} is on for only {b - a} pictures: nobody can read it; at least 18")
        if d == "sound" and x["card"] not in snd: bad.append(f"{me}: the app has no sound \"{x['card']}\""); continue
        n += d != "sound"
        if d in ("caption", "counter", "ring", "arrow"):
            box = fx_place(x, L)
            if not box: bad.append(f"{me}: at picture {a} the Animator's log has nothing called \"{x.get('on')}\""); continue
            if d != "ring" and (box[0] < 1 or box[2] > 99 or box[1] < 2 or box[3] > 97): bad.append(f"{me} would lie outside the picture ({where(box)}): another place or a smaller size")
            hit = [q for q in L if q["a"] <= b and q["b"] >= a and must_be_free(q) and d != "ring" and cross(box, q["box"]) > (.25 if q["main"] else .1) * max(1, min(area(q["box"]), area(box)))]
            if hit: bad.append(f"{me} at {where(box)} would cover {hit[0]['name']} of {hit[0]['who']} ({where(hit[0]['box'])}, pictures {hit[0]['a']}-{hit[0]['b']}): free rows there are {free_rows(L, a, b)}")
            if d == "counter" and (same := [q for q in L if q["name"].startswith("label") and re.sub(r"\D", "", q["name"]) == str(int(float(x["end"]))) and len(str(int(float(x["end"])))) > 1 and q["a"] <= b + 45 and q["b"] >= a - 45]): bad.append(f"{me}: the Animator's {same[0]['name']} says the same number in {same[0]['who']}: a count and a label of one number never stand together or follow each other. Leave the count out")
            y = look(job.run)["sub_y"]
            if d in ("caption", "counter") and box[1] < y + 4 and box[3] > y - 4: bad.append(f"{me} at {where(box)} lies on the usual row of the subtitles ({y - 4}-{y + 4}): higher or lower")
    if n > max(4, whole / 75): bad.append(f"{n} effects on the picture are too many for {whole / 30:.0f} s; at most {max(4, whole // 75)}: keep those that make a joke or a number land")
    return bad[:16]
def where(b): return f"x{b[0]}-{b[2]} y{b[1]}-{b[3]}"
def free_rows(L, a, b, tall=6, which=must_be_free):
    """rows of the picture (in %) where nothing lies that must stay free, between the pictures a and b"""
    B = [q["box"] for q in L if q["a"] <= b and q["b"] >= a and which(q)]; R = [y for y in range(8, 93, 2) if not any(q[1] < y + tall / 2 and q[3] > y - tall / 2 and q[0] < 80 and q[2] > 20 for q in B)]; out = []
    for y in R:
        if out and y - out[-1][1] <= 2: out[-1][1] = y
        else: out.append([y, y])
    return ", ".join(f"{p}-{q}" if q > p else f"{p}" for p, q in out) or "none"
@finish("ms_fx")
def ms_fx_done(job, out):
    if "effects" not in out: return out
    X, _ = rows_json(out["effects"]); L = logs_of(job); R = ["CHANGE LOG of Effects: what it laid over the Animator's picture (numbers by code)", received(out["effects"])]; num = lambda v: int(float(v or 0))
    for x in sorted((x for x in X if x.get("do") in FX and not [f for f in FX[x["do"]] if x.get(f) in (None, "")]), key=lambda x: num(x.get("from", x.get("at")))):
        a = num(x.get("from", x.get("at"))); b = num(x.get("to", a + 10)); box = fx_place(x, L) if x["do"] in ("caption", "counter", "ring", "arrow") else None; name = {"caption": f"caption \"{x.get('words')}\"", "counter": f"counter {x.get('start')} to {x.get('end')}{x.get('unit') or ''}"}.get(x["do"], x["do"] + (f" on {x['on']}" if x.get("on") else "") + (f" {x['card']}" if x.get("card") else ""))
        R.append(f"Effect | {a}-{b} | {name} {where(box)}" if box else f"(whole picture or sound) {a}-{b}: {name}" + (f", {x['why']}" if x.get("why") else ""))
    if len(R) == 2: R.append("(no effect in this video)")
    return {**out, "fx_log": "\n".join(R)}

# ---------- Subtitles ----------
SUB = re.compile(r"^(.+?) *\| *(\d+) *%? *(?:\| *(.*?))? *$")   # "76%" for the row is read as 76 (Haiku wrote it so in video 6, and the film was cut with no subtitle)
def subs_of(t, Wd, whole):
    """the lines of the Subtitles agent, laid on the words -> ([{text, a, b, y, stress}], what is wrong)"""
    bare = lambda w: re.sub(r"[^a-z0-9%]", "", w.lower()); out, bad, i = [], [], 0; rows = [m for l in (t or "").splitlines() if not l.startswith(("Received", "#", "CHANGE")) and (m := SUB.match(l.strip()))]
    for m in rows:
        w = m[1].split(); have = [x[0] for x in Wd[i:i + len(w)]]
        if [bare(x) for x in w] != [bare(x) for x in have]: bad.append(f"after \"{' '.join(x[0] for x in Wd[max(0, i - 3):i])}\" the script goes on with \"{' '.join(x[0] for x in Wd[i:i + 4])}\", but your line is \"{m[1]}\": every spoken word once, in order, spelled as in the script"); break
        out.append({"text": m[1], "a": Wd[i][1], "i": i, "n": len(w), "y": int(m[2]), "stress": (m[3] or "").strip().strip("-")}); i += len(w)
    if not bad and i < len(Wd): bad.append(f"the words from \"{' '.join(x[0] for x in Wd[i:i + 5])}\" on have no line")
    for p, q in zip(out, out[1:] + [None]): p["b"] = q["a"] - 1 if q else whole
    return out, bad
def all_subtitled(job, S, bad, Wd):
    """no film without its subtitles (video 6 was cut with none, because no line could be read): the Cut stops before it works, and says whose work it is"""
    have = sum(s["n"] for s in S)
    if not Wd or not bad and have >= len(Wd): return
    who = job.run.A[job.run.maker_of["subs"][0]]["name"] if "subs" in job.run.maker_of else "whoever wrote the subtitles"
    raise Broke((f"I make no film without subtitles: the script has {len(Wd)} words and I could read no line of what {who} gave" if not S else f"I make no film with half its subtitles: what {who} gave covers {have} of the {len(Wd)} words of the script") + (f" ({bad[0]})" if bad else "") + f". Write a note to {who}, then press Go on", True)
def sub_box(s, K): k = K["sub_px"] // 8; wide = text_w(s["text"].strip(",;"), k) / W * 100; tall = 10 * k / H * 100; return [round(50 - wide / 2), round(s["y"] - tall / 2), round(50 + wide / 2), round(s["y"] + tall / 2)]
@check("ms_subs")
def ms_subs(job, out):
    if "subs" not in out: return []
    K = look(job.run); Wd, whole = words_of(job); S, bad = subs_of(out["subs"], Wd, whole); L = logs_of(job) + (read_log(ms_fx_done(job, out)["fx_log"]) if "effects" in out else []); over = lambda s, y: [q for q in L if q["a"] <= s["b"] and q["b"] >= s["a"] and steps_aside(q) and cross(sub_box({**s, "y": y}, K), q["box"]) > .12 * area(sub_box(s, K))]
    if "Received:" not in out["subs"]: bad.insert(0, "your answer does not begin with the line \"Received: ...\": can you use the two change logs?")
    asked = getattr(job, "problems", None) or getattr(job, "notes", None)      # somebody with eyes, or the owner, wants a line elsewhere: then the rule of the row gives way (in video 1 this check undid twice what the reviewer had asked)
    for s in S:
        b = sub_box(s, K)
        if b[0] < 4: bad.append(f"\"{s['text']}\" is too wide for one line: fewer words")
        if s["n"] > 4: bad.append(f"\"{s['text']}\" has {s['n']} words: one to three")
        if not 8 <= s["y"] <= 92: bad.append(f"\"{s['text']}\" at {s['y']} is outside the picture"); continue
        if K.get("sub_fixed"):
            if s["y"] != K["sub_fixed"]: bad.append(f"\"{s['text']}\" stands at {s['y']}: every subtitle stands on the row {K['sub_fixed']}, always")
            continue
        hit = over(s, s["y"]); free = free_rows(L, s["a"], s["b"], b[3] - b[1], steps_aside)
        if hit and free != "none": bad.append(f"\"{s['text']}\" (pictures {s['a']}-{s['b']}, row {s['y']}) covers {hit[0]['name']} of {hit[0]['who']} ({where(hit[0]['box'])}); free rows there: {free}")
        if not asked and s["y"] != K["sub_y"] and not any(over(p, K["sub_y"]) for p in S if abs(p["i"] - s["i"]) < 5): bad.append(f"\"{s['text']}\" stands at {s['y']} although the usual row {K['sub_y']} is free there: the viewer's eye stays on one row")
    return bad[:16]
@finish("ms_subs")
def ms_subs_done(job, out):
    if "subs" not in out: return out
    K = look(job.run); Wd, whole = words_of(job); S, _ = subs_of(out["subs"], Wd, whole)
    return {**out, "subs_log": "\n".join(["CHANGE LOG of Subtitles (numbers by code)", received(out["subs"])] + [f"Words | {s['a']}-{s['b']} | \"{s['text']}\" {where(sub_box(s, K))}" for s in S])}

# ---------- Music ----------
def music_of(t):
    m = re.search(r"\{.*\}", t or "", re.S)
    try: return json.loads(m[0]) if m else {}
    except ValueError: return {}
@check("ms_music")
def ms_music(job, out):
    t = next(iter(out.values()), None)
    if t is None: return []
    o = music_of(t); c = cards("music")
    if not o: return ["the answer has to be one JSON object: {\"card\": \"music-...\", \"from\": 0, \"why\": \"...\"}, or {\"card\": null, \"why\": \"...\"}"]
    if o.get("card") and o["card"] not in c: return [f"the app has no music \"{o['card']}\"; it has: {', '.join(c)}"]
    if o.get("card") and not 0 <= float(o.get("from") or 0) < c[o["card"]]["seconds"] - look(job.run)["seconds"] * 1.2: return ["\"from\" leaves too little of the piece for the video"]
    return []

# ---------- letters: the game's own, read from the game on this PC ----------
def _jar(): L = glob.glob(os.path.join(os.path.expanduser("~"), ".gradle", "caches", "fabric-loom", "*", "minecraft-client-only.jar")); return max(L, key=os.path.getmtime) if L else None
HAS = {}
def glyphs():
    if not HAS:
        import io
        from PIL import Image
        j = _jar()
        if not j: raise Broke("the game's letters are not on this PC (the film game was never started here)", True)
        a = np.asarray(Image.open(io.BytesIO(zipfile.ZipFile(j).read("assets/minecraft/textures/font/ascii.png"))).convert("RGBA"))[:, :, 3] > 100; n = a.shape[0] // 16; G = {" ": np.zeros((n, 3), bool)}
        for c in range(33, 127): g = a[c // 16 * n:c // 16 * n + n, c % 16 * n:c % 16 * n + n]; w = int(np.flatnonzero(g.any(0)).max()) + 1 if g.any() else 3; G[chr(c)] = g[:, :w]
        HAS.update(G)
    return HAS
SAME = {"\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-", "\u00d7": "x", "\u2026": "..."}
def plain(t): return "".join(SAME.get(c, c) for c in str(t))
def text_w(t, k): G = glyphs(); return sum(G.get(c, G["?"]).shape[1] + 2 for c in plain(t)) * k
def text_mask(t, k):
    """a line in the game's bold letters, k pixels for each of theirs -> bool [h, w]"""
    G = glyphs(); P = []
    for c in plain(t): g = G.get(c, G["?"]); b = np.zeros((g.shape[0], g.shape[1] + 2), bool); b[:, :g.shape[1]] |= g; b[:, 1:g.shape[1] + 1] |= g; P.append(b)
    return np.kron(np.concatenate(P, 1), np.ones((k, k), bool)) if P else np.zeros((8 * k, 1), bool)
def wrap(t, most):
    out, cur = [], ""
    for w in str(t).split():
        if cur and len(cur) + 1 + len(w) > most: out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return out + [cur] if cur else out or [""]
def grown(m, r):
    out = m.copy()
    for d in range(1, r + 1): out |= np.roll(m, d, 1) | np.roll(m, -d, 1)
    n = out.copy()
    for d in range(1, r + 1): n |= np.roll(out, d, 0) | np.roll(out, -d, 0)
    return n
def rgb(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
def letters(im, t, cx, cy, k, colour, stress="", stress_colour="#FFE14D", on=1.0):
    """a line with a dark edge and the game's shadow, its middle at cx, cy (pixels)"""
    if on <= .03 or not t: return
    if on != 1: k = max(1, round(k * on))
    m = text_mask(t, k); e = max(2, k // 2); big = np.pad(m, e + k); edge = grown(big, e); edge |= np.roll(np.roll(big, k, 0), k, 1); h, w = big.shape; col = np.zeros((h, w, 3), np.float32); col[:] = rgb(colour)
    at = plain(t).lower().find(plain(stress).lower()) if stress else -1
    if at >= 0: x0 = text_w(plain(t)[:at], k) + e + k; col[:, x0:x0 + text_w(plain(t)[at:at + len(stress)], k)] = rgb(stress_colour)
    x, y = round(cx - w / 2), round(cy - h / 2); a, b, c, d = max(0, y), min(im.shape[0], y + h), max(0, x), min(im.shape[1], x + w)
    if a >= b or c >= d: return
    s = (slice(a - y, b - y), slice(c - x, d - x)); I = im[a:b, c:d]; I[edge[s]] = np.array([16, 16, 20]); I[big[s]] = col[s][big[s]]

# ---------- the cut ----------
def resized(im, k, dx=0, dy=0):
    from PIL import Image
    h, w = im.shape[:2]; bw, bh = w / k, h / k; x0 = min(max(0, (w - bw) / 2 + dx), w - bw); y0 = min(max(0, (h - bh) / 2 + dy), h - bh); return np.asarray(Image.fromarray(im).resize((w, h), Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh))).copy()
def painted(im, f, X, S, L, K):
    """one picture with everything that lies over it"""
    from PIL import Image, ImageDraw
    k, dx, dy = 1.0, 0.0, 0.0; on = lambda x: int(x["from"]) <= f <= int(x["to"])
    for x in X:
        if x["do"] == "zoom" and 0 <= (t := f - int(x["at"])) < 26: k += min(.35, float(x.get("k") or 1.14) - 1) * (min(1, (t + 1) / 3) if t < 14 else 1 - M.ss(t, 14, 26))
        if x["do"] == "shake" and 0 <= (t := f - int(x["at"])) < 14: q = 14 * float(x.get("power") or 1) * (1 - t / 14) ** 2; dx += q * math.sin(t * 2.3); dy += q * math.cos(t * 2.9); k = max(k, 1.04)
        if x["do"] == "grey" and on(x): g = im.astype(np.float32).mean(2, keepdims=True); im = np.clip(im * .1 + g * .85, 0, 255).astype(np.uint8)
    im = resized(im, k, dx, dy) if k > 1.001 else im.copy()
    for x in X:
        if x["do"] == "dark" and on(x) and (b := where_is(L, x["on"], f)):
            t = min(1, (f - int(x["from"]) + 1) / 5, (int(x["to"]) - f + 1) / 5); yy, xx = np.mgrid[0:H, 0:W]; cx, cy = (b[0] + b[2]) / 200 * W, (b[1] + b[3]) / 200 * H; r = max((b[2] - b[0]) / 200 * W, (b[3] - b[1]) / 200 * H) * 1.25 + 30; d = np.clip((np.hypot(xx - cx, yy - cy) - r) / 90, 0, 1)[..., None] * .72 * t; im = (im * (1 - d)).astype(np.uint8)
    draw = [x for x in X if x["do"] in ("ring", "arrow") and on(x)]
    if draw:
        P = Image.fromarray(im); D = ImageDraw.Draw(P)
        for x in draw:
            q = fx_place({**x, "from": f}, L)
            if not q: continue
            q = [q[0] / 100 * W, q[1] / 100 * H, q[2] / 100 * W, q[3] / 100 * H]; t = min(1, (f - int(x["from"]) + 1) / 7); bob = 7 * math.sin(f * .45)
            if x["do"] == "ring":
                for e, w, c in ((3, 16, (16, 16, 20)), (0, 9, (240, 50, 40))): D.arc([q[0] - e, q[1] - e, q[2] + e, q[3] + e], -90, -90 + 360 * t, fill=c, width=w)
            else:
                a = {"below": (0, -1), "left": (1, 0), "right": (-1, 0)}.get(x.get("side"), (0, 1)); cx, cy = (q[0] + q[2]) / 2, (q[1] + q[3]) / 2; n = 62 * t; tip = (cx + a[0] * (n + bob), cy + a[1] * (n + bob)); nr = (-a[1], a[0]); pt = lambda u, v: (tip[0] - a[0] * u + nr[0] * v, tip[1] - a[1] * u + nr[1] * v); poly = [pt(0, 0), pt(52, 44), pt(52, 18), pt(120, 18), pt(120, -18), pt(52, -18), pt(52, -44)]; D.polygon(poly, fill=(240, 50, 40)); D.line(poly + poly[:2], fill=(16, 16, 20), width=8, joint="curve")
        im = np.asarray(P).copy()
    for x in X:
        if x["do"] in ("caption", "counter") and on(x):
            b = fx_place(x, L); k_ = fx_size(x); t = f - int(x["from"]); pop = max(.2, M.pop(t + 1, 0, 7)) if t < 7 else 1; colour = {"white": "#FFFFFF", "yellow": "#FFE14D", "red": "#FF4A3D", "green": "#7CFC5A"}.get(str(x.get("colour", "yellow")), "#FFE14D")
            if x["do"] == "caption": T = wrap(fx_words(x), int(92 * W / 100 / (6.2 * k_)))
            else: a_, b_ = float(x["start"]), float(x["end"]); u = M.ease_out(f, int(x["from"]), max(int(x["from"]) + 1, int(x.get("hold") or int(x["to"]) - 12))); T = [f"{x.get('before') or ''}{int(round(a_ + (b_ - a_) * u)):,}{x.get('unit') or ''}"]
            for i, l in enumerate(T): letters(im, l, (b[0] + b[2]) / 200 * W, (b[1] + b[3]) / 200 * H + (i - (len(T) - 1) / 2) * 10 * k_, k_, colour, on=pop)
        if x["do"] == "flash" and 0 <= (t := f - int(x["at"])) < 7: c = rgb("#E02020" if x.get("colour") == "red" else "#FFFFFF"); a = .8 * (1 - t / 7); im = (im * (1 - a) + c * a).astype(np.uint8)
    s = next((s for s in S if s["a"] <= f <= s["b"]), None)
    if s: letters(im, s["text"].strip(",;"), W / 2, s["y"] / 100 * H, K["sub_px"] // 8, K["sub_colour"], s["stress"], K["stress_colour"])
    return im
def level(f, a=0, t=None):
    """how loud a piece of a sound file is -> (on average, at its loudest) in dB"""
    r = programs.run(["ffmpeg", "-v", "info", "-nostdin", "-ss", str(a), *(["-t", str(t)] if t else []), "-i", f, "-af", "volumedetect", "-f", "null", "-"], 120, "measuring a sound"); g = lambda n: float((re.search(n + r": (-?[\d.]+) dB", r.stderr or "") or [0, "-91"])[1]); return g("mean_volume"), g("max_volume")
def heard_as(f, voice=False):
    """how loud a sound is to the ear: its loudest tenth of a second, all its tones (48,000 a second: at 16,000 a spray is half unheard) -> (dB, seconds it stays within 12 dB of that, seconds until then).
    Of a voice: the middle of the tenths in which it speaks. Measured in the finished film of 25 December: by 0.3 s a thud came out 4 dB over the voice"""
    if (f, voice) not in SOUND:
        R = 48000; r = programs.run(["ffmpeg", "-v", "error", "-nostdin", "-i", f, "-f", "f32le", "-ac", "1", "-ar", str(R), "-"], 120, "listening to a sound", binary=True); x = np.frombuffer(r.stdout or b"", np.float32).astype(float); n = R // 10
        if len(x) < n: x = np.pad(x, (0, n - len(x)))
        E = np.array([(x[k:k + n] ** 2).mean() for k in range(0, len(x) - n + 1, n if voice else n // 4)]); top = float(E.max()) + 1e-12; near = np.flatnonzero(E > top / 16)
        SOUND[f, voice] = (10 * math.log10(float(np.median(E[E > np.median(E) * .1])) + 1e-12) if voice else 10 * math.log10(top), float((near[-1] - near[0]) * .025 + .1), float(near[0] * .025))
    return SOUND[f, voice]
SOUND = {}
def sound_plan(f, at, length, voice, softer=0, exact=None):
    """how one sound of the shelf is laid: a blow lies a little under the voice, a tone that lasts lies far under it and is short; nothing is ever cut off, everything fades before the film ends"""
    db, lasts, _ = heard_as(f); tone = lasts > .45; want = voice - (exact if exact else (10 if tone else 3) + max(0, softer)); keep = min(1.1 if tone else 1.8, max(0.0, length - .05 - at)); fade = min(.35 if tone else .25, keep / 2)
    return {"gain": round(want - db, 1), "keep": round(keep, 3), "fade": round(fade, 3), "tone": tone, "under": round(voice - want, 1)}
def with_sound(job, silent, out, voice, music, X, length, K):
    """the voice, and what the app owns under it: chosen by the agents, its loudness worked out here"""
    snd, mus = cards("sounds"), cards("music"); v_db, _ = level(voice); v_ear = heard_as(voice, True)[0]; In, fc, tags, told = ["-i", silent, "-i", voice], ["[1:a]aresample=48000,aformat=channel_layouts=stereo,apad[v]"], ["[v]"], []; n = 2
    if music.get("card") in mus:
        c = mus[music["card"]]; f = os.path.join(APP, "resources", c["use"]["file"]); at = float(music.get("from") or 0); db, _ = level(f, at, length); In += ["-ss", str(at), "-i", f]; fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v_db - K['music_under'] - db:.1f}dB,afade=t=in:d=0.15,afade=t=out:st={max(0, length - .9):.2f}:d=0.85[m]"); tags.append("[m]"); n += 1; told.append(f"{c['what'][:50]}, {K['music_under']} dB under the voice")
    for i, x in enumerate(q for q in X if q["do"] == "sound" and q.get("card") in snd):
        f = os.path.join(APP, "resources", snd[x["card"]]["use"]["file"]); at = (int(x["at"]) - 1) / FPS; p = sound_plan(f, at, min(length, at + x["for"]) if x.get("for") else length, v_ear, float(x.get("under") or 0), x.get("exact")); ms = int(at * 1000)
        if p["keep"] < .3: told.append(f"{x['card']} at {at:.1f} s left out: the film ends there"); continue
        In += ["-i", f]; fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{p['keep']},afade=t=out:st={p['keep'] - p['fade']:.3f}:d={p['fade']},volume={p['gain']}dB,adelay={ms}|{ms}[s{i}]"); tags.append(f"[s{i}]"); n += 1; told.append(f"{x['card']} at {at:.1f} s ({'a lasting tone' if p['tone'] else 'a blow'}, {p['under']:.0f} dB under the voice)")
    r = programs.run(["ffmpeg", "-y", "-v", "error", "-nostdin", *In, "-filter_complex", ";".join(fc + ["".join(tags) + f"amix=inputs={len(tags)}:duration=longest:normalize=0,alimiter=limit=0.89[a]"]), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{length:.3f}", out], 300, "laying the sound")
    if r.returncode: raise Broke("the sound could not be laid: " + (r.stderr or "")[-300:])
    return told
def every_picture(small, whole, SR, mains, X, out, told):
    """what nobody sees at two pictures a second, and nobody hears: found by code in every picture and in the sound -> lines for the final reviewer"""
    from PIL import Image
    A = [np.asarray(Image.open(os.path.join(small, f"f{f:05d}.jpg")).convert("L").resize((90, 160), Image.BOX), np.float32) for f in range(1, whole + 1)]; keep = np.ones(160, bool); keep[112:132] = False; d = [0.0] + [float(np.abs(a - b)[keep].mean()) for a, b in zip(A, A[1:])]; cuts = {s["first"] for s, _ in SR if s["first"] > 1}; at = lambda f: next((s["n"] for s, _ in SR if s["first"] <= f <= s["last"]), 0); L = []
    odd = [k + 1 for k in range(1, whole - 1) if d[k] > 6 and d[k + 1] > 6 and float(np.abs(A[k + 1] - A[k - 1])[keep].mean()) < .35 * min(d[k], d[k + 1])]; L += [f"one single other picture at {f} (Shot {at(f)}): a flash" for f in odd[:6]]
    first = [s["first"] for s, _ in SR if s["first"] > 1 and s["first"] < whole and d[s["first"]] > 8 and d[s["first"]] > 6 * float(np.median(d[s["first"] + 1:s["first"] + 6] or [1]))]; L += [f"the first picture of Shot {at(f)} ({f}) does not fit the second" for f in first[:6]]
    k = 1
    while k < whole:
        j = k
        while j < whole and d[j] < .25: j += 1
        if j - k >= 15: L.append(f"nothing moves from picture {k} to {j} ({(j - k) / 30:.1f} s, Shot {at(k + 1)})")
        k = max(j, k) + 1
    for c in sorted(cuts):
        if c <= whole and float(np.corrcoef(A[c - 2].ravel(), A[c - 1].ravel())[0, 1]) > .8: L.append(f"the cut at {c} (Shot {at(c - 1)} to {at(c)}) lands on nearly the same view: it looks like a stutter")
    for s, r in SR:
        m = mains.get(s["n"], {}).get("main"); w = word_of(s); F = [(-(v[q][4] - v[q][2]), int(f), v[q]) for f, v in (r.get("seen") or {}).items() for q in v if m and w - 3 <= int(f) <= w + 15 and key(q) == key(main_of(m, v) or "")]
        if F and (b := min(F)[2]) and b[4] - b[2] < 20 and b[3] - b[1] < 45: L.append(f"Shot {s['n']}: its main thing \"{m}\" is {b[4] - b[2]}% of the height on its word (picture {w}): a dot on a phone")
    for x in X:
        if x["do"] == "counter": h = int(x.get("hold") or int(x["to"]) - 12); int(x["to"]) - h < 18 and L.append(f"the count to {x['end']} stands on its last value for only {int(x['to']) - h} pictures")
    import measure
    y = measure.samples(out); R = measure.RATE; q = lambda a, b: 10 * math.log10(float((y[int(a * R):int(b * R)] ** 2).mean()) + 1e-12) if int(b * R) > int(a * R) else -99; end = len(y) / R; last, before = q(end - .06, end), q(end - .5, end - .1)
    S_ = ["the sound is cut off by the end of the film" if last > before - 6 and last > -40 else f"the sound fades out before the end ({last:.0f} dB in the last moment, {before:.0f} dB just before)"]
    return ["WHAT CODE SAW IN EVERY PICTURE (you see only every 15th):"] + [f"- {x}" for x in L[:24]] + (["- nothing"] if not L else []) + ["WHAT CODE MEASURED IN THE SOUND (you hear nothing):"] + [f"- {x}" for x in told + S_]
def measures(S, R, X, Q, F, K, length, wpm):
    """what makes a video feel like the others of its kind, in numbers"""
    import watch_reference as WR
    d = [(s["last"] - s["first"] + 1) / FPS for s in S]; p = [float(np.median(r["pace"])) for r in R if r.get("pace")]; f = F.astype(np.float32) / 255; Y = collections.Counter(q["y"] for q in Q)
    return {"length_s": round(length, 1), "shots": len(S), "shot_s": round(float(np.median(d)), 2), "shot_shortest_s": round(min(d), 2), "shot_longest_s": round(max(d), 2), "camera": round(float(np.median(p)), 3) if p else 0, "camera_spread": round(float(np.percentile(p, 80) - np.percentile(p, 20)), 3) if p else 0, "words_a_minute": wpm, "words_a_subtitle": round(sum(q["n"] for q in Q) / max(1, len(Q)), 2),
            "subtitle_px": K["sub_px"], "subtitle_row": Y.most_common(1)[0][0] if Y else None, "subtitle_on_row": round(Y.most_common(1)[0][1] / len(Q), 2) if Y else 0, "light": round(float(f.mean()), 3), "colour_strength": round(float((f.max(3) - f.min(3)).mean()), 3), "effects_a_10s": round(sum(x["do"] != "sound" for x in X) / length * 10, 2), "sounds_a_10s": round(sum(x["do"] == "sound" for x in X) / length * 10, 2),
            "figure_in_shots": round(sum(any(v[0] == "figure" for g in r["seen"].values() for v in g.values()) for r in R if "seen" in r) / max(1, len(R)), 2), "colours": WR.colours(F, 6, .02)}
ROOM = {"length_s": .12, "shot_s": .2, "shot_longest_s": .3, "camera": .3, "words_a_minute": .06, "words_a_subtitle": .2, "subtitle_px": .01, "subtitle_row": .01, "subtitle_on_row": .2, "light": .2, "colour_strength": .25, "effects_a_10s": .4, "sounds_a_10s": .4, "figure_in_shots": .2}      # how far a number may lie from the earlier videos' and still feel the same (a share of it). Claude's own values, nobody has judged them
def earlier_videos(run):
    """the measures of the videos of this project made before this one -> [(title, measures)], the oldest first"""
    out = []; made = lambda d: os.path.getctime(os.path.join(d, "project.json"))
    for f in [x for d in places.videos() if os.path.isfile(x := os.path.join(d, "Made", "mc", "measures.json"))]:
        d = os.path.dirname(os.path.dirname(os.path.dirname(f)))
        try:
            if os.path.normcase(d) != os.path.normcase(run.folder) and (safe.read_json(os.path.join(d, "flow.json"), {}) or {}).get("skill") == run.d.get("skill") and made(d) < made(run.folder): out.append((made(d), os.path.basename(d), safe.read_json(f)))
        except OSError: continue
    return [(n, m) for _, n, m in sorted(out, key=lambda x: x[0]) if m]
def consistent(m, old):
    """this video against the middle of the earlier ones -> (share of the numbers that are the same, [(what, here, there, same?)]). It says nothing about good"""
    import watch_reference as WR
    rows = []
    for k, room in ROOM.items():
        L = [o[k] for _, o in old if o.get(k) is not None]
        if not L or m.get(k) is None: continue
        there = float(np.median(L)); rows.append((k, m[k], round(there, 3), abs(m[k] - there) <= room * max(abs(there), 1e-6) + (.15 if k.endswith("10s") else 0)))
    if old: far = min(WR._palettes(m["colours"], o["colours"]) for _, o in old); rows.append(("colours, how far apart (0 to 1)", far, 0, far <= .45))
    return (round(sum(r[3] for r in rows) / len(rows), 2) if rows else None), rows
@tool("ms_cut", "Lays effects, subtitles, voice, music and sounds over the filmed pictures: the video, its sheets, and what was measured, also against the earlier videos")
def ms_cut(job, maker):
    from PIL import Image
    K = look(job.run); T = {x: job.read(x) for x in job.used}; D = [c.get("data") or {} for c in T.values()]; fr = next((d["frames"] for d in D if d.get("frames")), None); voice = next((d["voice"] for d in D if d.get("voice")), None); wpm = next((d["wpm"] for d in D if d.get("wpm")), None); txt = lambda x: (T.get(x) or {}).get("text") or ""
    if not fr or not os.path.isdir(fr): raise Broke("there are no filmed pictures to cut", True)
    if not voice or not os.path.isfile(voice): raise Broke("there is no voice to lay under the video", True)
    Wd, whole = words_of(job); X = [x for x in rows_json(txt("effects"))[0] if x.get("do") in FX and all(x.get(f) not in (None, "") for f in FX[x["do"]])]; S, bad = subs_of(txt("subs"), Wd, whole); music = music_of(txt("music")); SR = shots_run(job); shots = [s for s, _ in SR]; R = [r for _, r in SR]; mains = declared(txt("anim_log")); by = collections.defaultdict(list)
    for s, r in SR:
        for f, N in (r.get("seen") or {}).items():
            for n, v_ in N.items():
                for q in range(max(s["first"], int(f) - 2), min(s["last"], int(f) + 2) + 1): by[q].append({"who": f"Shot {s['n']}", "a": q, "b": q, "name": n, "main": key(n) == key(mains.get(s["n"], {}).get("main") or "-"), "box": v_[1:5]})
    if "subs" in T and not T["subs"].get("none"): all_subtitled(job, S, bad, Wd)
    d = home(job, "cut"); v = len(glob.glob(os.path.join(glob.escape(d), "video v*.mp4"))) + 1; silent, out = os.path.join(d, "silent.mp4"), os.path.join(d, f"video v{v}.mp4"); small = home(job, "final"); whole = min(whole, shots[-1]["last"]) if M.LAST else whole; length = whole / FPS; tiny = []
    with safe.heavy("cutting the video", sort="cut"):
        big = safe.tmpdir("cut_")
        try:
            for f in range(1, whole + 1):
                if f % 30 == 1: job.tell(f"Picture {f} of {whole}", f / whole)
                im = Image.fromarray(painted(np.asarray(Image.open(os.path.join(fr, f"f{f:05d}.png")).convert("RGB")), f, X, S, by[f], K)); im.save(os.path.join(big, f"f{f:05d}.jpg"), quality=96, subsampling=0); s = im.resize((360, 640), Image.BILINEAR); s.save(os.path.join(small, f"f{f:05d}.jpg"), quality=84)
                if f % 10 == 1: tiny.append(np.asarray(s.resize((72, 128), Image.BOX)))
            if programs.run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-framerate", str(FPS), "-i", os.path.join(big, "f%05d.jpg"), "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "veryfast", "-threads", "6", silent], 600, "joining the pictures").returncode: raise Broke("the pictures could not be joined")
        finally: shutil.rmtree(big, ignore_errors=True)
        job.tell("Lays the voice, the music and the sounds"); told = with_sound(job, silent, out, voice, music, X, length, K); os.remove(silent)
    m = measures(shots, R, X, S, np.array(tiny), K, length, wpm); m["loud_db"], m["peak_db"] = level(out); safe.write_json(os.path.join(M.folder(job), "measures.json"), m); old = earlier_videos(job.run); share, rows = consistent(m, old); files = []
    at = lambda f: next((s["n"] for s in shots if s["first"] <= f <= s["last"]), 0); P = list(range(8, whole + 1, 15))
    for k in range(0, len(P), 24): f = os.path.join(d, f"sheet v{v} part {k // 24 + 1}.png"); files.append(f); sheet([(os.path.join(small, f"f{q:05d}.jpg"), f"{q}  S{at(q)}") for q in P[k:k + 24]], 8, 190, f)
    text = [f"Version {v}: {length:.1f} s, {len(shots)} shots, {len(S)} subtitles, {len(X)} effects and sounds. Under the voice: {'; '.join(told) or 'nothing'}"] + ([f"Subtitles: {bad[0]}"] if bad else []) + ["MEASURED: " + ", ".join(f"{k} {v_}" for k, v_ in m.items() if k != "colours")]
    text += [f"AGAINST THE {len(old)} EARLIER VIDEO{'S' if len(old) > 1 else ''} OF THIS PROJECT (the same feeling, not better or worse): {share * 100:.0f}% of the numbers are the same"] + [f"- {k}: {a} here, {b} there" + ("" if ok else "   <- OTHER") for k, a, b, ok in rows] if rows else ["This is the first video of the project: nothing to compare with yet"]
    text += every_picture(small, whole, SR, mains, X, out, told)
    vid = out.replace("\\", "/"); res = {}
    for g in job.gives:
        k = job.run.Q[g]["kind"]; res[g] = content(text[0], [vid], {"film": vid, "version": v}) if k == "video" else content("Two pictures a second of the finished video. Above each stands its picture number and its shot (S).", files, {"version": v}) if k == "list" else content("\n".join(text), [], {"measures": m, "same": share})
    return {**res, "said": text[0]}
def sheet(P, cols, w, png):
    from PIL import Image, ImageDraw
    h = w * H // W; s = Image.new("RGB", (cols * w, -(-len(P) // cols) * (h + 24)), (20, 20, 24)); d = ImageDraw.Draw(s); f = M.font(17)
    for k, (p, t) in enumerate(P): x, y = k % cols * w, k // cols * (h + 24); s.paste(Image.open(p).convert("RGB").resize((w - 4, h), Image.LANCZOS), (x + 2, y + 22)); d.text((x + 6, y + 2), t, font=f, fill=(255, 230, 0))
    s.save(png)

# ---------- the final reviewer's eyes ----------
MOMENT = re.compile(r"^## Moment (\d+) *\| *(?:pictures? *)?(\d+) *- *(\d+) *\| *(.+)$", re.M)
def moments_of(t): return [{"n": int(m[1]), "a": int(m[2]), "b": int(m[3]), "ask": m[4].strip()} for m in MOMENT.finditer(t or "")]
@check("ms_orders")
def ms_orders(job, out):
    t = out.get("look_orders")
    if t is None: return []
    L = moments_of(t); bad = []
    if len(L) != len(re.findall(r"^## Moment", t, re.M)) or not L: bad.append("each moment has a heading of exactly this form: ## Moment 1 | 213-245 | what you want to know")
    if len(L) > 8: bad.append(f"{len(L)} moments are too many: at most 8")
    return bad + [f"Moment {x['n']} is {x['b'] - x['a'] + 1} pictures long; 6 to 90" for x in L if not 6 <= x["b"] - x["a"] + 1 <= 90]
@tool("ms_moments", "Lays each moment the reviewer named on a strip of twelve pictures, one after the other, with its question under it, for its watchers")
def ms_moments(job, maker):
    from PIL import Image, ImageDraw
    d = home(job, "moments"); small = home(job, "final"); L = moments_of(next((job.read(x)["text"] for x in job.used if MOMENT.search(job.read(x)["text"])), "")); film = next(((job.read(x).get("data") or {}).get("version") for x in job.used if (job.read(x).get("data") or {}).get("version")), 0); last = len(glob.glob(os.path.join(glob.escape(small), "f*.jpg"))); files = []
    for x in L:
        a, b = max(1, min(x["a"], last)), max(1, min(x["b"], last)); F = sorted({round(a + (b - a) * k / 11) for k in range(12)}); png = os.path.join(d, f"Moment {x['n']} v{film} {M.hashed(a, b, x['ask'])}.png"); tmp = png + ".part.png"; files.append(png)
        sheet([(os.path.join(small, f"f{f:05d}.jpg"), str(f)) for f in F], 6, 250, tmp); im = Image.open(tmp).convert("RGB"); T = M.wrapped(ImageDraw.Draw(im), f"MOMENT {x['n']}, pictures {a} to {b} of the video (30 are one second), in their order. THE QUESTION: {x['ask']}", M.font(26, False), im.width - 30); s = Image.new("RGB", (im.width, im.height + 34 * len(T) + 20), (245, 245, 240)); s.paste(im, (0, 0)); D = ImageDraw.Draw(s)
        for k, l in enumerate(T): D.text((15, im.height + 8 + 34 * k), l, font=M.font(26, False), fill=(15, 15, 15))
        s.save(png); im.close(); os.remove(tmp)
    return give(job, "\n".join(f"Moment {x['n']}: pictures {x['a']}-{x['b']}: {x['ask']}" for x in L), files, None, f"{len(L)} moments")
