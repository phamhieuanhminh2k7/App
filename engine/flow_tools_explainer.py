# The code tools of "a 2D explainer animation" (pictures drawn by code): ex_voice, ex_cast, ex_draft, ex_film, and the checks ex_script, ex_plan,
# ex_parts, ex_shots. Loaded by the last lines of engine/flow_tools.py. First used on 23 December 2026 (research/kinds by skill/animation 2d/app run).
# The agents of that workflow cannot run code and cannot see a picture by themselves. So:
#   an agent writes small JavaScript functions ("function shot_07(g, t, a, b)") in the words of the drawing kit (research/kinds by skill/animation 2d/kit,
#   its card is CARD.md there); this file lays them into a folder and lets the kit's film.mjs draw them in a Chrome without a window that cannot reach the net;
#   a crew with one subagent per picture looks at the sheets.
#   ex_voice  the script -> one take of the voice service (engine/voice.py) and the second of every word; without a voice the seconds are estimated
#   ex_cast   the drawings and places all shots share -> one sheet for each
#   ex_draft  the shots' code -> six stills of every shot that changed, with the plan's words under them, what numbers found, or the error of its code
#   ex_film   the shots' code -> the video with its voice, and sheets of one picture a second
import glob, hashlib, json, math, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)
import safe
from flow import Broke, content
from flow_tools import tool, CHECKS
RUNS_CODE = True                                                              # it runs what an agent wrote: in the browser's own closed room, without the net
KIT = os.path.join(APP, "research", "kinds by skill", "animation 2d", "kit"); W, H = 1080, 1920
VOICE = ("Puck", "a warm, curious storyteller explaining a small wonder to a friend; lively, clear, a little playful, brisk pace, short breaths between sentences")
NEVER = re.compile(r"\b(import|require|fetch|XMLHttpRequest|WebSocket|EventSource|Worker|eval|Function|document|window|globalThis|navigator|location|localStorage|indexedDB|process|setTimeout|setInterval|Math\.random|Date)\b(?!\s*:)")

# ---------- reading what the agents wrote ----------
def fenced(t):
    """the code between the fences. The engine may have taken the first fence away already: then the first piece is code too"""
    P = re.split(r"^[ \t]*```.*$", t, flags=re.M); return t if len(P) == 1 else "\n\n".join(p for k, p in enumerate(P) if k % 2 == (0 if len(P) % 2 == 0 else 1))
def bare_code(c): return re.sub(r"/\*.*?\*/|//[^\n]*|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'", " ", c, flags=re.S)
def hashed(*x): return hashlib.sha1("\n".join(map(str, x)).encode("utf-8")).hexdigest()[:10]
def read_of(job, mark):
    """the newest text among what this step reads that carries the mark"""
    for x in job.used:
        t = job.read(x)["text"]
        if re.search(mark, t, re.M): return t
    return ""
def data_of(job, key): return next((d[key] for x in job.used if isinstance(d := (job.read(x).get("data") or {}), dict) and d.get(key)), None)
def lines_of(script): return [re.sub(r"^\s*\d+[.)]\s+", "", l).strip() for l in script.splitlines() if l.strip() and not re.match(r"\s*(#|Title\b|What is true)", l, re.I)]
WORD, LINE = re.compile(r"(\S+?)@([\d.]+)"), re.compile(r"^Line (\d+), ([\d.]+)-([\d.]+): (.*)$", re.M)
def times_of(job):
    """the seconds as the voice tool wrote them -> what the kit calls times.json"""
    t = read_of(job, r"^Line 1, "); w, l = [], []
    for m in LINE.finditer(t):
        X = [(a, float(b)) for a, b in WORD.findall(m[4])]; n, e = int(m[1]), float(m[3])
        for k, (a, b) in enumerate(X): w.append({"w": a, "s": b, "e": round(min(X[k + 1][1], b + .8) if k + 1 < len(X) else e, 3), "line": n})
        l.append({"text": " ".join(a for a, _ in X), "s": X[0][1] if X else float(m[2]), "e": e})
    m = re.search(r"The video is ([\d.]+) s long", t); return {"fps": 30, "length": float(m[1]) if m else (l[-1]["e"] + .4 if l else 1), "lines": l, "words": w} if l else None
bare = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
SHOT = re.compile(r"^## Shot (\d+) *\| *(?:line *)?(\d+) *: *([^|\n]+?) *(?:\|[^\n]*)?$", re.M | re.I)
def shots_of(plan, T):
    """the plan's shots -> [{n, a, b, text, bad}]: a shot begins with the word its heading names (a breath before it) and lasts until the next begins"""
    M = list(SHOT.finditer(plan)); ends = [m.start() for m in re.finditer(r"^## ", plan, re.M)] + [len(plan)]; S = []
    for m in M:
        line, word = int(m[2]), re.sub(r"[\"'“”]", "", m[3]).strip(); nth = 1
        if (q := re.fullmatch(r"(\S+)\s*\(?(\d)\)?", word)): word, nth = q[1], int(q[2])
        hit = [w for w in T["words"] if w["line"] == line and bare(w["w"]) == bare(word)]; first = [w for w in T["words"] if w["line"] == line][:1]; at, bad = None, None
        if not line or not first: bad = f"there is no line {line}"
        elif len(hit) < nth: bad = f"the word \"{word}\" is not in line {line}: \"{T['lines'][line - 1]['text']}\""
        else:
            at = hit[nth - 1]["s"]
            if hit[nth - 1] is first[0]: at = 0.0 if line == 1 else (T["lines"][line - 2]["e"] + at) / 2      # the picture changes in the breath between two sentences
            else: at -= .07
        S.append({"n": int(m[1]), "a": at, "bad": bad, "text": plan[m.start():next(e for e in ends if e > m.start())].strip()})
    for k, s in enumerate(S): s["b"] = next((q["a"] for q in S[k + 1:] if q["a"] is not None), T["length"])
    return S
def functions(code): return re.findall(r"^(?:async )?function (\w+)\s*\(", code, re.M)

# ---------- the kit ----------
def node(do, folder, *more, minutes=20):
    r = subprocess.run(["node", os.path.join(KIT, "film.mjs"), do, folder, *map(str, more)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=minutes * 60, cwd=APP, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()
CARD_JS = """
globalThis.SHOT_ERROR = {};
function lay(n, a, b, name, code) {
  let f = null, wrong = null; try { f = eval("(() => {" + code + "\\n;return " + name + ";})()"); if (typeof f !== "function") wrong = "there is no function " + name; } catch (e) { wrong = String(e && e.message || e); }
  const red = (g, w) => { globalThis.SHOT_ERROR[n] = w; g.fill(["#5a1010", "#2a0606"]); g.text("SHOT " + n, 540, 500, { size: 120, color: "#ffd84d", quiet: true }); g.text(w.replace(/(.{1,34})(\\s|$)/g, "$1\\n").slice(0, 420), 540, 900, { size: 46, color: "#ffffff", quiet: true }); };
  scene(a, b, (g, t) => { if (wrong) return red(g, wrong); g.c.save(); try { f(g, t, a, b); } catch (e) { g.c.restore(); g.c.save(); g.c.setTransform(1, 0, 0, 1, 0, 0); red(g, "second " + t.toFixed(2) + ": " + String(e && e.message || e)); } finally { g.c.restore(); } });
}
"""
def folder(job, *more): d = os.path.join(job.run.folder, "flow", "explainer", *more); os.makedirs(d, exist_ok=True); return d
def laid(d, T, cast, shots):
    """writes the folder film.mjs draws from. shots: [{a, b, name, code}] in their order: the first is scene 1"""
    json.dump(T, open(os.path.join(d, "times.json"), "w", encoding="utf-8")); open(os.path.join(d, "parts.js"), "w", encoding="utf-8").write(cast)
    open(os.path.join(d, "video.js"), "w", encoding="utf-8").write(CARD_JS + "\n".join(f"lay({k}, {s['a']:.3f}, {s['b']:.3f}, {json.dumps(s['name'])}, {json.dumps(s['code'])});" for k, s in enumerate(shots, 1)))
def forbidden(code): L = sorted(set(m[0] for m in NEVER.finditer(bare_code(code)))); return [f"these words are not allowed in the code: {', '.join(L)}"] if L else []
def tried(T, cast, shots, only=()):
    """draws every shot in a folder of its own that goes away -> [{n, error, faults, png}] (png: the bytes of the sheet)"""
    d = safe.tmpdir("ex_")
    try:
        laid(d, T, cast, shots); c, o, e = node("shots", d, *only)
        if c or not os.path.isfile(os.path.join(d, "shots.json")): return None, (e or o)[-900:]
        R = json.load(open(os.path.join(d, "shots.json"), encoding="utf-8"))
        for r in R: f = os.path.join(d, f"shot {r['n']:02d}.jpg"); r["png"] = open(f, "rb").read() if os.path.isfile(f) else None
        return R, None
    finally: shutil.rmtree(d, ignore_errors=True)

# ---------- the checks of the agents' answers ----------
def check(i):
    def f(fn): CHECKS[i] = fn; return fn
    return f
@check("ex_script")
def ex_script(job, out):
    L = lines_of(next(iter(out.values()), "")); n = sum(len(l.split()) for l in L); bad = []
    if not 10 <= len(L) <= 15: bad.append(f"{len(L)} sentences; between 11 and 14 is right, one sentence a line, nothing else in the answer")
    if not 112 <= n <= 152: bad.append(f"{n} words; between 120 and 145 is right")
    return bad + [f"line {k} has {len(l.split())} words; at most 17: \"{l[:60]}...\"" for k, l in enumerate(L, 1) if len(l.split()) > 17]
@check("ex_plan")
def ex_plan(job, out):
    t = next((x for x in out.values() if "## Shot" in x), None); T = times_of(job)
    if t is None: return ["no heading of the form \"## Shot 1 | 1:Winter\" was found"] if out and not job.mode else []
    if not T: return []
    S = shots_of(t, T); heads = len(re.findall(r"^## Shot", t, re.M)); bad = [f"Shot {s['n']}: {s['bad']}" for s in S if s["bad"]]
    if heads != len(S): bad.append(f"{heads - len(S)} shot headings cannot be read; the form is exactly: ## Shot 7 | 3:thousands   (number of the line, colon, the word in that line with which the picture begins)")
    if [s["n"] for s in S] != list(range(1, len(S) + 1)): bad.append("the shots are not numbered 1, 2, 3 ... without a hole")
    if S and S[0]["a"]: bad.append("Shot 1 has to begin with the first word of line 1")
    for p, s in zip(S, S[1:]):
        if p["a"] is not None and s["a"] is not None and s["a"] <= p["a"]: bad.append(f"Shot {s['n']} begins at {s['a']:.1f} s, not after Shot {p['n']} ({p['a']:.1f} s)")
    if not bad:
        for s in S:
            d = s["b"] - s["a"]
            if d < .9: bad.append(f"Shot {s['n']} lasts only {d:.1f} s: at least 1.0; join it with its neighbour or begin it at another word")
            if d > 5.6: bad.append(f"Shot {s['n']} lasts {d:.1f} s: at most 5; divide it at a word where something new is seen")
        if not 14 <= len(S) <= 26: bad.append(f"{len(S)} shots; between 16 and 24 is right")
    if not re.search(r"^## Cast", t, re.M): bad.append("the part \"## Cast\" is missing")
    return bad
def shows(cast): return [f[5:] for f in functions(cast) if f.startswith("show_")]
def cast_shots(cast): N = shows(cast); return {"fps": 30, "length": 2.0 * max(1, len(N)), "lines": [{"text": "", "s": 0, "e": 1}], "words": [{"w": "", "s": 0, "e": .01, "line": 1}]}, [{"a": 2.0 * k, "b": 2.0 * k + 2, "name": "shot", "code": f"function shot(g, t, a, b) {{ show_{n}(g, t - a); }}"} for k, n in enumerate(N)]
@check("ex_parts")
def ex_parts(job, out):
    cast = fenced(next(iter(out.values()), "")); bad = forbidden(cast); N = shows(cast)
    if not N: return bad + ["there is no function show_... : for each thing of the cast one that draws it for the check, like function show_hero(g, t) { ... }"]
    if bad: return bad
    R, err = tried(*(lambda x: (x[0], cast, x[1]))(cast_shots(cast)))
    return [f"the code does not run: {err}"] if R is None else [f"show_{N[r['n'] - 1]}: {r['error']}" for r in R if r["error"]]
def codes(t):
    """the shots' functions in a text -> {n: code}. In a crew's answer the part's number is the shot's: a subagent that wrote the number of an example is put right"""
    by = {}; P = re.split(r"^## part (\d+)[^\n]*\n", t, flags=re.M)
    for k, part in zip([None] + [int(x) for x in P[1::2]], P[0::2]):
        c = fenced(part); N = [int(x) for x in re.findall(r"^(?:async )?function shot_0*(\d+)\s*\(", c, re.M)]
        if k and N and k not in N: c = re.sub(rf"\bshot_0*{N[-1]}\b", f"shot_{k:02d}", c); N = [k]
        for n in [k] if k in N else N: by[n] = c
    return by

# ---------- sheets ----------
def font(n, bold=False):
    from PIL import ImageFont
    return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", n)
def footed(png, foot, out):
    """a sheet of the kit with words under it; lines that begin with ERROR or NUMBERS are red"""
    from PIL import Image, ImageDraw
    import io
    im = Image.open(io.BytesIO(png)).convert("RGB") if png else Image.new("RGB", (1200, 200), (60, 10, 10)); f = font(23); d = ImageDraw.Draw(im); L = []
    for l in foot.splitlines():
        cur, red = "", l.startswith(("ERROR", "NUMBERS"))
        for w in l.split():
            if cur and d.textlength(cur + " " + w, font=f) > im.width - 30: L.append((cur, red)); cur = w
            else: cur = (cur + " " + w).strip()
        L.append((cur, red))
    s = Image.new("RGB", (im.width, im.height + 29 * len(L) + 24), (246, 245, 240)); s.paste(im, (0, 0)); d = ImageDraw.Draw(s)
    for k, (l, red) in enumerate(L): d.text((15, im.height + 12 + 29 * k), l, font=f, fill=(180, 0, 0) if red else (15, 15, 15))
    s.save(out + ".part.jpg", quality=88); os.replace(out + ".part.jpg", out)

# ---------- the tools ----------
@tool("ex_voice", "Makes the narrator's voice once for this script and measures the second of every word; without a voice the seconds are estimated")
def ex_voice(job, maker):
    import voice as V
    L = lines_of(job.read(next(iter(job.used)))["text"]); text = " ".join(L)
    if not L: raise Broke("there is no script to speak", True)
    want = [(w, i) for i, l in enumerate(L, 1) for w in l.split()]; d = folder(job); wav = os.path.join(d, "voice.wav"); how = ""; job.tell("Records the voice")
    try:
        r = V.make(text, *VOICE, skill=job.run.d.get("skill")); X = r["words"]
        if len(X) != len(want): raise V.VoiceStopped("refused", f"{len(X)} words heard, {len(want)} written")
        shutil.copy2(r["file"], wav + ".part"); os.replace(wav + ".part", wav); T = {"length": round(r["length"] + .35, 2), "words": [{"w": w, "s": x["s"], "e": x["e"], "line": n} for (w, n), x in zip(want, X)]}; how = f"The voice of {r['voice']}, {r['length']:.1f} s, {r['credits']} credits."; file = True
    except V.VoiceStopped as e:                                                # never a made-up sound: the film stays silent, with estimated seconds
        if os.path.isfile(wav): os.remove(wav)
        t, W_ = .25, []
        for k, (w, n) in enumerate(want): q = .13 + .047 * max(2, len(bare(w))); W_.append({"w": w, "s": round(t, 3), "e": round(t + q, 3), "line": n}); t += q + (.16 if w[-1] in ",;:" else .012) + (.38 if k + 1 == len(want) or want[k + 1][1] != n else 0)
        T = {"length": round(t + .4, 2), "words": W_}; how = f"NO VOICE ({e.plain()['words']}). The seconds are estimated, the film will be silent."; file = False
    rows = [f"Line {n}, {[x for x in T['words'] if x['line'] == n][0]['s']:.2f}-{[x for x in T['words'] if x['line'] == n][-1]['e']:.2f}: " + " ".join(f"{x['w']}@{x['s']:.2f}" for x in T["words"] if x["line"] == n) for n in range(1, len(L) + 1)]
    return {g: content(f"{how} The video is {T['length']} s long. Every word with the second on which it begins (word@second):\n" + "\n".join(rows), [], {"voice": wav.replace("\\", "/") if file else ""}) for g in job.gives} | {"said": how}
@tool("ex_cast", "Draws every thing and place all shots share on a sheet of its own")
def ex_cast(job, maker):
    cast = fenced(read_of(job, r"^function show_")); N = shows(cast); d = folder(job, "cast"); files, rows = [], []
    if not N: raise Broke("there is no cast to draw", True)
    todo = [k for k, n in enumerate(N, 1) if not os.path.isfile(os.path.join(d, f"Cast {n} {hashed(cast)}.jpg"))]; job.tell("Draws the cast")
    if todo:
        T, S = cast_shots(cast); R, err = tried(T, cast, S, todo)
        if R is None: raise Broke("the cast could not be drawn: " + err)
        for r in R: n = N[r["n"] - 1]; footed(r["png"], f"CAST: {n}. Six moments of show_{n}, two seconds." + (f"\nERROR {r['error']}" if r["error"] else ""), os.path.join(d, f"Cast {n} {hashed(cast)}.jpg")); rows.append(f"- {n}: " + (f"ERROR {r['error']}" if r["error"] else "drawn"))
    files = [os.path.join(d, f"Cast {n} {hashed(cast)}.jpg") for n in N]; return {g: content("\n".join(rows) or "as it was", files, {"cast": hashed(cast)}) for g in job.gives} | {"said": f"{len(N)} things and places"}
def rows_of(job):
    T = times_of(job); plan = read_of(job, r"^## Shot \d+"); cast = fenced(read_of(job, r"^function show_")); by = codes(read_of(job, r"^function shot_\d+"))
    if not T or not plan: raise Broke("there is no plan or no seconds to work from", True)
    S = [s for s in shots_of(plan, T) if not s["bad"]]
    for s in S: s["code"] = by.get(s["n"], ""); s["name"] = f"shot_{s['n']:02d}" if f"shot_{s['n']:02d}" in s["code"] else f"shot_{s['n']}"; s["code"] = s["code"] or f"throw Error('there is no function shot_{s['n']:02d} in the answer: write it')"; F = forbidden(s["code"]); s["code"] = s["code"] if not F else f"throw Error({json.dumps(F[0])})"; s["h"] = hashed(cast, s["a"], s["b"], s["code"])
    return T, cast, S
@tool("ex_draft", "Draws six stills of every shot that changed and lays them on a sheet with the plan's words and what numbers found, or the error of its code")
def ex_draft(job, maker):
    T, cast, S = rows_of(job); d = folder(job, "drafts"); rows = []
    for s in S: s["png"] = os.path.join(d, f"Shot {s['n']} {hashed(s['h'], s['text'])}.jpg")
    todo = [k for k, s in enumerate(S, 1) if not os.path.isfile(s["png"])]; job.tell(f"Draws {len(todo)} shots"); note = os.path.join(d, "notes.json"); notes = safe.read_json(note, {}) or {}
    if todo:
        with safe.heavy("the stills of the shots"): R, err = tried(T, cast, S, todo)
        if R is None: raise Broke("the shots could not be drawn: " + err)
        for r in R:
            s = S[r["n"] - 1]; foot = f"Shot {s['n']}, second {s['a']:.2f} to {s['b']:.2f}. THE PLAN: " + s["text"].lstrip("# ") + (f"\nERROR in the code: {r['error']}" if r["error"] else "".join(f"\nNUMBERS: {x}" for x in r["faults"][:6])); footed(r["png"], foot, s["png"]); notes[os.path.basename(s["png"])] = f"ERROR {r['error']}" if r["error"] else "; ".join(r["faults"][:6])
        safe.write_json(note, notes)
    for k, s in enumerate(S, 1): x = notes.get(os.path.basename(s["png"]), ""); rows.append(f"- Shot {s['n']} ({s['a']:.2f}-{s['b']:.2f}): " + ("new stills" if k in todo else "as it was") + (f"; {x}" if x else ""))
    bad = sum("ERROR" in r for r in rows); return {g: content("\n".join(rows), [s["png"] for s in S], {"shots": {str(s["n"]): s["h"] for s in S}}) for g in job.gives} | {"said": f"{len(todo)} shots drawn, {bad} whose code does not run"}
@tool("ex_film", "Draws every picture of the video, puts the voice under it, and lays sheets of one picture a second")
def ex_film(job, maker):
    from PIL import Image
    T, cast, S = rows_of(job); d = folder(job, "film"); voice = data_of(job, "voice"); laid(d, T, cast, S); wav = os.path.join(d, "voice.wav"); os.path.isfile(wav) and os.remove(wav); voice and os.path.isfile(voice) and shutil.copy2(voice, wav); v = len(glob.glob(os.path.join(glob.escape(d), "film v*.mp4"))) + 1; name = f"film v{v}.mp4"; job.tell("Draws the film")
    with safe.heavy("drawing the film"): c, o, e = node("film", d, "--out", name, minutes=60)
    if c or not os.path.isfile(os.path.join(d, name)): raise Broke("the film could not be drawn: " + (e or o)[-400:])
    job.tell("Lays the sheets", .9); node("sheet", d); files = []; at = lambda t: next((s["n"] for s in S if s["a"] <= t < s["b"]), S[-1]["n"])
    for q, f in enumerate(sorted(glob.glob(os.path.join(glob.escape(d), "sheet*.jpg"))), 1): p = os.path.join(d, f"Film part {q} v{v}.jpg"); footed(open(f, "rb").read(), "One picture a second. Which shot is seen when: " + ", ".join(f"Shot {s['n']} {s['a']:.1f}-{s['b']:.1f} s" for s in S), p); files.append(p)
    film = os.path.join(d, name).replace("\\", "/"); out = {}
    for g in job.gives: out[g] = content(f"{name}: {T['length']:.1f} s, {len(S)} shots, " + ("with the voice" if voice else "silent"), [film] if job.run.Q[g]["kind"] == "video" else files, {"film": film})
    return out | {"said": o.splitlines()[-1][-160:] if o else name}
