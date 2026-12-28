# A WORKFLOW IS SPLIT BY KIND OF WORK (29 December 2026, the owner's word; his model: "Among Us Short", tag before-the-workspace). The seats are always the same and stand here, as code:
#   reading -> (script writer -> voice) -> ALLOCATOR -> effects | animation -> subtitles | stickers -> workflow reviewer -> film -> final reviewer
# A finished video creates no agent. It fills the seats: their skills (engine/flow_maker.py writes them) and their kit of finished pieces (engine/kit.py).
# The Allocator (Opus) decides what is seen at every moment and owns the timing. Each maker (Sonnet) answers with DATA: which piece of the kit, when, filled how. Code lays it, runs the page, measures it.
# Each maker leaves two things: what stands where (short, for those after it) and its change log (all it did and why, for the reviewer).
# HOME of a video: Made/workbench/film/: film.json, base/ (the footage as the Allocator cut it), calls/<seat>.json, page/, stills/, sheets/, films/
import concurrent.futures, glob, hashlib, json, os, pathlib, re, shutil, time
import bench as B, kit as K, layered as Y, places, programs, safe
from flow import Broke, content
HERE = os.path.dirname(os.path.abspath(__file__)); KIND = os.path.join(HERE, "kinds", "seats"); FPS = Y.FPS; MAKERS = ("effects", "animation", "subtitles", "stickers"); FIRST = ("effects", "animation"); LOOKS = 4
text_of = K.text_of

# ---------- the seats of a workflow: resources and agents, from the way of its kind ----------
def seats_of(k): on = {p["seat"] for p in k["pieces"]}; return [s for s in MAKERS if s in on or s == "effects" and k["recording"] or s == "subtitles" and k["captions"].get("on")]
def workflow(k, i):
    """k: the way of the kind (engine/kit.py), i: the date of its kit -> (resources, agents), not laid out yet. The skills are empty: they are written after"""
    R, A = [], []; own = [{"name": "kit", "text": i}]; M = seats_of(k); speech = k["told_by"] == "speech"
    def res(i, name, kind="text", about="", **m): R.append({"id": i, "name": name, "type": "made", "kind": kind, "about": about, "gate": False, **m}); return i
    def agent(i, name, about, reads, *steps, **m): A.append({"id": i, "name": name, "about": about, "kind": "one", "model": "sonnet", "effort": "medium", "reads": reads, "tools": [], "steps": [{"after": None, **s} for s in steps], **m})
    def code(i, name, about, reads, tool, works, *gives): A.append({"id": i, "name": name, "about": about, "kind": "tool", "tool": tool, "model": None, "tools": None, "reads": reads, "steps": [{"works": works, "gives": list(gives), "after": None}]})
    if k["recording"]: R.append({"id": "recording", "name": "Recording", "type": "variable", "kind": "video", "about": "What was filmed or recorded for this video."})
    else: R.append({"id": "topic", "name": "What it is about", "type": "variable", "kind": "text", "about": "The subject of this video, and what must be in it."})
    if speech: code("reading", "Recording read", "Everybody needs the words of the recording with their seconds.", ["recording"], "film_read", ["hear every word", "find the faces"], res("notes", "Recording, word by word"))
    elif k["recording"]: agent("reading", "Footage analysis", "It watches the recording and writes down what happens at which second.", ["recording"], {"works": ["watch the recording piece by piece", "write down what happens when"], "gives": [res("notes", "Footage notes")], "tool": "seat_watch"})
    first = ["notes"] if k["recording"] else ["topic"]
    if not speech:
        agent("script_writer", "Script writer", "It writes what the narrator says. Everything after stands on it.", first, {"works": ["write the script"], "gives": [res("script", "Script", gate=True, about="Read it before the voice is made.")], "before": ["seat_script"], "check": ["seat_script"]}, model="opus", effort="high")
        code("voice", "Voice maker", "The voice service speaks the script, and every word gets its second.", ["script"], "seat_voice", ["speak the script", "time every word"], res("voice_time", "Voice, word by word")); first = ["voice_time", *(first if k["recording"] else [])]
    agent("allocator", "Allocator", "The manager. It decides what is seen at every moment and owns the timing.", first, {"works": ["decide what is seen at every moment", "own the timing"], "gives": [res("slots", "What is seen when", gate=True, view="seat_slots", about="The plan of the whole video. Everything is made from it.")], "before": ["seat_slots"], "check": ["seat_slots"]},
          {"works": ["cut the recording to it"] if k["recording"] else ["lay it out"], "gives": [res("cut", "The cut")], "tool": "seat_cut", "after": "slots"}, model="opus", effort="high", sees=["notes"] if k["recording"] else [], fixed=own)
    base = "cut"
    if k["person"] and k["recording"]: code("person", "Person cut out", "Things can stand behind the person.", ["cut"], "seat_person", ["cut the person out of the picture"], res("person_cut", "The cut, with the person apart")); base = "person_cut"
    SAY = {"effects": ("Effects", "The camera, and what is laid over the footage.", ["move the camera", "lay effects over the footage"]), "animation": ("Animation", "It fills the moments the footage cannot show, from the kit.", ["fill the animation moments"]),
           "subtitles": ("Subtitles", "The words on the picture.", ["put the subtitles right", "lay titles and labels"] if k["captions"].get("on") else ["lay titles and labels"]), "stickers": ("Stickers and memes", "Faces, stickers and memes, where the feeling of the words asks for one.", ["choose stickers and memes", "say what is missing"])}
    logs = []
    for s in M:
        after = [] if s in FIRST else [f"{x}_places" for x in FIRST if x in M]; n, about, works = SAY[s]; logs.append(res(f"{s}_log", f"{n}: change log", "log", "All it did, and why.", view="seat_log")); res(f"{s}_places", f"{n}: what stands where", about="Only what the agents after it need."); agent(s, n, about, ["slots", base, *after], {"works": works, "gives": [f"{s}_places", f"{s}_log"], "tool": "seat_lay"}, fixed=own)
    if "stickers" in M: logs.append(res("finder_log", "Finder: what was found", "log", "What was missing, what was found for it and where.", view="seat_found")); agent("finder", "Finder", "It finds on the internet what the project does not have.", ["stickers_places", base], {"works": ["look for what is missing", "check what was found"], "gives": ["finder_log"], "tool": "seat_find"})
    agent("workflow_reviewer", "Workflow reviewer", "It reads every change log and finds what lies on something else.", ["slots", *logs], {"works": ["read every change log", "find what lies on something else"], "gives": [res("review", "Review")], "before": ["seat_fit"]}, finds="send_back", back=list(M), instructions=text_of("reviewer.md"))
    code("film", "Film", "Code films every picture and lays the sound.", [base, "review", *logs], "seat_film", ["film every picture", "lay voice, music and sounds"], res("video", "Video", "video"), res("stills", "The video in stills", "list"))
    agent("final_reviewer", "Final reviewer", "It sees only the finished video, like a stranger.", ["stills"], {"works": ["look at the finished video"], "gives": [res("final", "Final review")]}, sees=["stills"], fresh=True, effort="medium"); return R, A
WRITTEN = lambda a: a["kind"] != "tool" and a["id"] not in ("workflow_reviewer", "finder")      # whose skill the one who makes the workflow writes; the work of these two is the same in every kind

# ---------- the film as data ----------
def project_of(job): return job.run.d.get("skill") or ""
def way(job):
    i = K.of_run(job.run); k = K.read(project_of(job), i) if i else {}
    if not k: raise Broke("the kit of this workflow is not in the project any more. \"Make the workflow anew\" on the project's page builds one.", True)
    if (n := K.ready(project_of(job), i)): raise Broke("pieces of the kit are not drawn yet: " + ", ".join(n) + ". On the project's page, open the agent and press Draw what is missing.", True)
    return i, k
def empty(k, seconds): W, H = K.SIZE[k["shape"]]; return {"w": W, "h": H, "W": W, "H": H, "fps": FPS, "seconds": round(seconds, 3), "n": max(1, round(seconds * FPS)), "words": [], "faces": [], "footage": "", "person": "", "cut": [], "sound": "", "slots": [{"id": "all", "kind": "footage", "from": 0, "to": seconds}], "windows": k["windows"], "views": {}, "calls": [], "pictures": {}, "clips": {}}
def call(p, i, a, b, o, **m): return {"seat": p["seat"], "id": i, "piece": p["name"], "from": round(a, 3), "to": round(b, 3), "space": p["space"], "depth": 10 if p.get("behind") else K.DEPTH[p["seat"]] if p["name"] != "captions" else K.DEPTH["subtitles"], "o": o, **m}
def uri(f): return pathlib.Path(os.path.abspath(f)).as_uri()
def stage(d, f, codes, name="page"):
    """the page of this film -> its index.html. codes: {piece: its code}"""
    import flow_tools as T                                                     # noqa: F401
    p = os.path.join(d, name); os.makedirs(p, exist_ok=True); [os.remove(x) for x in glob.glob(os.path.join(glob.escape(p), "*.js"))]; put = lambda n, t: safe.write_text(os.path.join(p, n), t)
    F = {**{x: f[x] for x in ("fps", "seconds", "n", "words", "windows", "views", "calls", "pictures", "clips", "faces", "cut")}, "w": f["W"], "h": f["H"], "fw": f["w"], "fh": f["h"], "footage": f["footage"] and "../" + f["footage"], "person": f["person"] and "../" + f["person"], "slots": [{x: s[x] for x in ("id", "kind", "from", "to")} for s in f["slots"]], "mark": f.get("mark", "")}
    put("stage.js", "window.FILM = " + json.dumps(F, ensure_ascii=False) + ";\n" + text_of("stage.js")); [put(f"piece {n}.js", c) for n, c in codes.items()]; face = "".join(f"@font-face{{font-family:'{n}';src:url('{uri(x)}')}}" for n, (x, _) in Y.fonts().items())
    put("index.html", f"<!doctype html><meta charset=utf-8><style>{face}html,body{{margin:0;background:#000;overflow:hidden;width:{f['W']}px;height:{f['H']}px}}#stage{{position:absolute;left:0;top:0;width:{f['W']}px;height:{f['H']}px;overflow:hidden;background:{'#000' if not f.get('ground') else f['ground']}}}</style><body><div id=stage></div><script src=stage.js></script>" + "".join(f'<script src="piece {n}.js"></script>' for n in codes) + "<script>START()</script>"); return os.path.join(p, "index.html")
def seen(d, f, page, T, name, measure):
    q = os.path.join(d, "stills", name); shutil.rmtree(q, ignore_errors=True); os.makedirs(q, exist_ok=True); files = {t: os.path.join(q, f"{t:07.2f}.jpg") for t in T}; measure = sorted(set(measure))
    try: r = B.camera(d, page, [{"t": t, "file": x} for t, x in files.items()], w=f["W"], h=f["H"], measure=measure, wait=420)
    except B.No as e: return {}, [f"the page broke: {str(e)[:500]}"], {}
    return files, [x for x in r["said"] if not x.startswith("log")], dict(zip(measure, r["measured"]))
def board(cells, cols=None, w=None):
    from PIL import Image
    im = cells[0][0] if isinstance(cells[0][0], Image.Image) else Image.open(cells[0][0]); up = im.height > im.width * 1.3; flat = im.width > im.height * 1.3
    cols, w = cols or (6 if up else 3 if flat else 4), w or (240 if up else 480 if flat else 370); return B.board([cells[k:k + cols] for k in range(0, len(cells), cols)], cols, w)
def over(a, b): return max(0, min(a["x1"], b["x1"]) - max(a["x0"], b["x0"])) * max(0, min(a["y1"], b["y1"]) - max(a["y0"], b["y0"]))
def size(a): return max(1, (a["x1"] - a["x0"]) * (a["y1"] - a["y0"]))
def faults(f, M, mine=None, turns=()):
    """what code sees: writing outside its place, on other writing, on a face; things of two agents on each other. mine: only what this seat is part of"""
    bad = {}; calm = lambda t: not any(-.1 <= t - s < .4 for s in turns); whole = f["W"] * f["H"]
    for t, L in M.items():
        if not calm(t): continue
        T = [x for x in L if x["text"] and x["o"] >= .5]; face = [x for x in L if x["seat"] == "footage"]; ours = lambda *Q: mine is None or any(q["seat"] == mine for q in Q); one = lambda x: f"{x['id']} (\"{x['text'][:28]}\")" if x["text"] else x["id"]
        for x in T:
            r = x["room"]
            if size(x) > .9 * max(1, (r[2] - r[0]) * (r[3] - r[1])) and x["x0"] <= r[0] + 3 and x["y0"] <= r[1] + 3: continue      # it fills its room: a ground that is moved is a little larger than the window
            if ours(x) and (x["x0"] < r[0] - 3 or x["y0"] < r[1] - 3 or x["x1"] > r[2] + 3 or x["y1"] > r[3] + 3): bad.setdefault((x["seat"], x["id"], x["name"], "out"), (t, f"{x['seat']}: {one(x)} reaches out of the picture: x {x['x0']} to {x['x1']}, y {x['y0']} to {x['y1']}; its room is x {r[0]} to {r[2]}, y {r[1]} to {r[3]}"))
            for q in face:
                if ours(x) and over(x, q) > .25 * size(q): bad.setdefault((x["seat"], x["id"], "face"), (t, f"{x['seat']}: {one(x)} lies on the face"))
            for y in T:
                if (x["seat"], x["id"], x["name"], x["x0"], x["y0"]) >= (y["seat"], y["id"], y["name"], y["x0"], y["y0"]) or x["text"] in y["text"] or y["text"] in x["text"] or not ours(x, y): continue
                if over(x, y) > .15 * min(size(x), size(y)): bad.setdefault((x["seat"], x["id"], y["seat"], y["id"]), (t, f"{x['seat']}: {one(x)} and {y['seat']}: {one(y)} stand on each other"))
        G = {}
        for x in L:
            if x["seat"] in ("footage", "code", "animation"): continue
            g = G.setdefault((x["seat"], x["id"]), dict(x)); g.update(x0=min(g["x0"], x["x0"]), y0=min(g["y0"], x["y0"]), x1=max(g["x1"], x["x1"]), y1=max(g["y1"], x["y1"]))
        P = [g for g in G.values() if size(g) < .5 * whole]
        for n, x in enumerate(P):
            for y in P[n + 1:]:
                if (x["seat"], x["id"]) != (y["seat"], y["id"]) and ours(x, y) and over(x, y) > .3 * min(size(x), size(y)): bad.setdefault((x["seat"], x["id"], y["seat"], y["id"]), (t, f"{x['seat']}: {x['id']} and {y['seat']}: {y['id']} lie on each other"))
    return [f"at {t:.1f} s: {x}" for t, x in bad.values()][:14]
def stand_ins(d, f, p, o):
    """for trying a piece alone: a quiet ground under it, and a plain picture for each picture it asks for"""
    from PIL import Image, ImageDraw
    f["ground"] = "linear-gradient(160deg,#4a5a66,#26323a 60%,#39443f)"; have = set()
    def names(S, v):
        for n, s in S.items():
            if s["is"] == "picture" and isinstance(v.get(n), str): have.add(v[n])
            if s["is"] == "rows": [names(s["of"], q) for q in v.get(n) or []]
    names(p["slots"], o if isinstance(o, dict) else {})
    for k, n in enumerate(sorted(have)):
        x = os.path.join(d, f"stand-in {k}.png"); im = Image.new("RGB", (960, 540), (196, 150, 60 + 40 * k % 200)); g = ImageDraw.Draw(im); g.ellipse((330, 90, 630, 450), fill=(240, 214, 170)); g.ellipse((410, 210, 450, 260), fill=(40, 30, 30)); g.ellipse((510, 210, 550, 260), fill=(40, 30, 30)); g.arc((420, 280, 540, 390), 10, 170, fill=(120, 30, 30), width=10); im.save(x); f["pictures"][n] = uri(x)

# ---------- the words ----------
def caption_lines(words, rule, ch=None):
    """the subtitles by rule: which words stand together, from when to when -> [{from, to, words: [[word, from, to, strong]]}]"""
    ch = ch or {}; strong = set(ch.get("strong") or []); right = {int(a): b for a, b in (ch.get("is") or {}).items()}; hide = ch.get("hide") or []; most, letters = int(rule.get("words") or 4), int(rule.get("letters") or 24); L, one = [], []
    for i, (w, a, b) in enumerate(words):
        w = right.get(i, w); w = w.upper() if rule.get("upper") else w; n = len(" ".join(x[0] for x in one)) + 1 + len(w)
        if one and (len(one) >= most or n > letters or a - one[-1][2] > .7 or one[-1][0][-1:] in ".?!"): L.append(one); one = []
        if w and not any(x <= a < y for x, y in hide): one.append([w, a, b, i in strong])
    L += [one] * bool(one); return [{"from": round(x[0][1], 3), "to": round(min(L[k + 1][0][1] if k + 1 < len(L) else 1e9, x[-1][2] + .5), 3), "words": x} for k, x in enumerate(L)]
def rows(t):
    """the lines of an answer that are objects -> ([object], [what cannot be read])"""
    out, bad = [], []
    for l in (t or "").splitlines():
        l = l.strip().rstrip(",")
        if not l.startswith("{"): continue
        try: o = json.loads(l); out.append(o) if isinstance(o, dict) else bad.append(f"not an object: {l[:80]}")
        except ValueError as e: bad.append(f"cannot be read ({e}): {l[:120]}")
    return out, bad
num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)

# ---------- before the Allocator ----------
def note_lines(t):
    """the lines of a watcher's notes, however they were dressed: `...`, - ..., **12.0** ..."""
    L = [re.sub(r"^[\s`>*|-]+(?=\d|NOTE)|`+$", "", re.sub(r"\*\*", "", l.strip())).strip() for l in (t or "").splitlines()]; return [l for l in L if re.match(r"\d", l) or l.startswith("NOTE")]
def watch(job, maker):
    """the recording is watched piece by piece by one agent, side by side; code joins what it wrote"""
    import watch_reference as W
    F = [x for x in Y.given(job) if x.lower().endswith(Y.VIDEO)]
    if not F: raise Broke("no recording was given", True)
    main = F[0]; d = Y.home(job); i = W.probe(main); step = 1.0 if i["seconds"] <= 400 else 1.5 if i["seconds"] <= 1800 else 2.5; q = os.path.join(d, "watched"); shutil.rmtree(q, ignore_errors=True); os.makedirs(q); job.tell("Takes stills of the recording")
    with safe.heavy("stills of the recording", sort="stills"): Y.ff("-i", main, "-vf", f"fps={1 / step},scale=520:-2", "-q:v", 4, "-threads", 6, os.path.join(q, "s%05d.jpg"), what="stills of the recording")
    S = [(os.path.join(q, x), f"{(k + .5) * step:.1f} s") for k, x in enumerate(sorted(os.listdir(q)))]; words = []
    if i["has_sound"]: job.tell("Listens to it"); wav, o = os.path.join(d, "read.wav"), os.path.join(d, "words.json"); Y.ff("-i", main, "-vn", "-c:a", "pcm_s16le", "-ar", 48000, "-ac", 2, wav); Y.words_of(wav, o); words = safe.read_json(o, []) or []
    up = i["height"] > i["width"]; per = 24 if up else 20; cols, wide = (8, 230) if up else (5, 380); parts = [S[k:k + per] for k in range(0, len(S), per)]; sheets = [Y.sheet(d, p, cols, wide, f"recording {n + 1:03d}") for n, p in enumerate(parts)]; system = job.agent["instructions"].strip() + "\n\n---\n" + text_of("reading.md"); done = [0]
    def one(n):
        job.check(); a, b = parts[n][0][1], parts[n][-1][1]; said = " ".join(f"{w}[{x:.1f}]" for w, x, _ in words if n * per * step - .5 <= x < (n + 1) * per * step); w = maker.plain(job, job.agent["model"], system, f"part {n + 1}", "watch", job.agent.get("effort") or "medium", cache=len(parts) > 2)
        try:
          told, L = "", []
          for _ in range(2):
            t = maker.talk(job, w, f"The recording is {i['seconds']:.1f} s long. This is part {n + 1} of {len(parts)}: stills from {a} to {b}, one every {step:g} s, each with its second above it." + (f"\nHeard in it by a program: {said}" if said else "") + told, [safe_bytes(sheets[n])]); L = note_lines(t); told = "\n\nYour last answer held no line that begins with its seconds. Write every line as: from-to | what happens | who | where | words that can be read."
            if L: break
          if not L: raise Broke(f"part {n + 1} of the recording ({a} to {b}) was watched, but nothing was written down")
        finally: w.close()
        done[0] += 1; job.tell(f"Watches the recording: {done[0]} of {len(parts)}", done[0] / len(parts)); return "\n".join(L)
    with concurrent.futures.ThreadPoolExecutor(3) as X: T = list(X.map(one, range(len(parts))))
    if not "".join(T).strip(): raise Broke("the recording was watched, but nothing was written down")
    t = f"The recording is {i['seconds']:.2f} s long, {i['width']} x {i['height']}.\nseconds | what happens | who | where | words that can be read\n" + "\n".join(T); return {**{g: content(t, sheets[:8], {"recording": {"file": main, "seconds": i["seconds"], "w": i["width"], "h": i["height"], "words": words}}) for g in job.gives}, "said": f"{i['seconds']:.0f} s, watched in {len(parts)} parts"}
def safe_bytes(f):
    with open(f, "rb") as h: return h.read()
def spoken(t): return re.sub(r"(?mi)^(voice|style):.*$", "", t).strip()
def script_told(job): return text_of("script.md")
def script_faults(job, t):
    s = spoken(t); n = len(s.split()); return (["there is nothing to speak in it"] if n < 10 else [f"{n} words are more than three minutes of voice"] if n > 700 else []) + (["only what is spoken stands there: no headings, lists or brackets"] if re.search(r"(?m)^\s*(#|\||[-*] )|\[[^\]]+\]", s) else [])
def silent(job, k):
    """a try without the voice service (only the checks and the builders of the app ask for it): every word gets the time a voice would need, nothing is heard"""
    t = spoken(next(c["text"] for x in job.used if (c := job.read(x))["text"].strip())); at, W = .2, []
    for w in t.split(): n = .07 + .045 * len(re.sub(r"\W", "", w)); W.append([w, round(at, 2), round(at + n, 2)]); at += n + (.34 if w[-1] in ".?!" else .14 if w[-1] in ",;:" else .02)
    f = {**empty(k, at + .6), "words": W, "silent": True}; d = Y.home(job); return Y.out(job, d, Y.keep(job, f, time.time()), f"{at:.1f} s, silent")
def voice(job, maker):
    _, k = way(job); return silent(job, k) if os.environ.get("FILM_SILENT") else Y.voice(job, maker)

# ---------- the Allocator ----------
def source(job):
    """what the plan stands on -> (the film before it is cut: words and length; the recording or None)"""
    f = r = None
    for x in job.used:
        c = job.read(x).get("data")
        if isinstance(c, dict): f, r = (c.get("film") or f), (c.get("recording") or r)
    if not f and not r: raise Broke("there is neither a voice nor a recording yet", True)
    if r and not os.path.isfile(r["file"]):                                          # renamed or moved since it was watched: the video's own materials know where it lies now
        now = [m["path"] for m in job.run.d.get("materials") or [] if m["path"].lower().endswith(Y.VIDEO) and os.path.isfile(m["path"])]; import watch_reference as W; same = [m for m in now if abs(W.probe(m)["seconds"] - r["seconds"]) < .1]
        if len(same) != 1: raise Broke("the recording is not where it was; the project's Files show where it is missing", True)
        r = {**r, "file": same[0]}
    return f, r
def holds(p):
    """what one of its pieces can take at most, so that nothing is planned that it cannot show"""
    L = [f"{n}: at most {s['most']}" if s["is"] == "rows" else f"{n}: one of {', '.join(s['of'])}" for n, s in p["slots"].items() if s["is"] in ("rows", "choice")]; return f" It holds: {'; '.join(L)}." if L else ""
def plan_told(job):
    i, k = way(job); f, r = source(job); speech = k["told_by"] == "speech"; P = [p for p in k["pieces"] if p["seat"] == "animation"]; t = text_of("allocator speech.md" if speech else "allocator.md")
    t = t.replace("{LENGTH}", f"{f['seconds']:.2f}" if f else "").replace("{RECORDING}", f"The recording is {r['seconds']:.1f} s long." if r else "" if speech else "There is no recording: every slot is an animation.")
    return t + "\n\nWHAT THE AGENT ANIMATION CAN SHOW (its kit; ask for nothing else)\n" + ("\n".join(f"- {p['about']} When: {p['when']}{holds(p)}" for p in P) or "nothing: there are no animation slots in this kind of video") + "\n\nAlso there, and not yours: " + "; ".join(f"{p['about']}" for p in k["pieces"] if p["seat"] in ("effects", "subtitles", "stickers"))[:1500] + "\n\nPictures and clips the project has: " + (", ".join(list(materials(job))[:80]) or "none. Plan no moment that hangs on one") + "."
def plan_of(t, f, r, k):
    """the plan as slots with their seconds in the film -> [{id, kind, from, to, note, and of a footage: a, b (seconds of the recording) or hold}]"""
    S, _ = rows(t); out = []
    if k["told_by"] == "speech":
        at = 0.0
        for s in S: n = max(1, round((s["to"] - s["from"]) * FPS)) / FPS; out.append({"id": s["id"], "kind": s["kind"], "from": round(at, 3), "to": round(at + n, 3), "a": s["from"], "b": s["to"], "note": s.get("note", "")}); at += n
        return out
    S = [s for s in S if "t" in s]
    for n, s in enumerate(S): q = {"id": s["id"], "kind": s["kind"], "from": round(float(s["t"]), 3), "to": round(float(S[n + 1]["t"]) if n + 1 < len(S) else f["seconds"], 3), "note": s.get("note", "")}; out.append({**q, **({"hold": s["hold"]} if "hold" in s else {"a": s["from"], "b": s["to"]} if s["kind"] == "footage" else {})})
    return out
def plan_faults(job, t):
    i, k = way(job); f, r = source(job); speech = k["told_by"] == "speech"; S, bad = rows(t); film = any(p["seat"] == "animation" for p in k["pieces"]); long = f["seconds"] if speech else r["seconds"] if r else 0
    if not S: return ["there is no line with a slot in it"] + bad
    ids = [s.get("id") for s in S]
    for n, s in enumerate(S):
        w = f"slot {s.get('id') or n + 1}"
        if not isinstance(s.get("id"), str) or not K.NAME.match(s["id"]): bad.append(f"{w}: id is two or three small words joined by _")
        elif ids.count(s["id"]) > 1: bad.append(f"{w}: this id stands twice")
        if s.get("kind") not in ("footage", "animation"): bad.append(f"{w}: kind is footage or animation"); continue
        if s["kind"] == "animation" and not film: bad.append(f"{w}: this kind of video has no animations")
        if s["kind"] == "footage" and not r and not speech: bad.append(f"{w}: there is no recording")
        if s["kind"] == "animation" and len(str(s.get("note") or "").split()) < 4: bad.append(f"{w}: its note is all the agent Animation gets: say what must be seen")
        need = ("from", "to") if speech or s["kind"] == "footage" and "hold" not in s else ("hold",) if s["kind"] == "footage" else ()
        if not all(num(s.get(q)) and 0 <= s[q] <= long + .05 for q in need): bad.append(f"{w}: {' and '.join(need)} are seconds of the recording, which is {long:.1f} s long"); continue
        if speech and s["to"] - s["from"] < .3: bad.append(f"{w}: shorter than 0.3 s")
        if not speech and not num(s.get("t")): bad.append(f"{w}: t is the second of the film it begins at")
    if bad: return bad[:14]
    if speech:
        T = "\n".join(f"| {s['from']} | {s['to']} | x |" for s in S); return Y.cut_faults(job, T)
    P = plan_of(t, f, r, k)
    if P[0]["from"] > .01: bad.append("the first slot begins at t 0")
    for q in P:
        n = q["to"] - q["from"]
        if n < .18: bad.append(f"slot {q['id']} stands {n:.2f} s: the next one begins too early, or after the end ({f['seconds']:.1f} s)")
        elif q["kind"] == "footage" and "a" in q and q["b"] >= q["a"] and not .45 <= (q["b"] - q["a"]) / n <= 2.05: bad.append(f"slot {q['id']} plays {q['b'] - q['a']:.1f} s of the recording in {n:.1f} s: between half and twice its speed is right; take {n * .8:.1f} to {n * 1.5:.1f} s, or hold one second of it")
    H = [(round(min(q["a"], q["b"]), 1), q["id"]) for q in P if "a" in q and q["b"] > q["a"]]; bad += [f"{x[1]} and {y[1]} show the same moment of the recording" for n, x in enumerate(H) for y in H[n + 1:] if abs(x[0] - y[0]) < .2][:3]
    return bad[:14]
def slots_view(t):
    """how the owner reads the plan"""
    S, _ = rows(t); m = lambda x: f"{int(x // 60)}:{x % 60:04.1f}"; out = []
    for s in S: at = m(s["t"]) if num(s.get("t")) else f"{m(s['from'])} to {m(s['to'])}" if num(s.get("from")) and num(s.get("to")) else ""; out.append(f"**{at}**  {'Animation' if s.get('kind') == 'animation' else 'Footage'}" + (f", {m(s['from'])} to {m(s['to'])} of the recording" if "t" in s and num(s.get("from")) and num(s.get("to")) else f", {m(s['hold'])} of the recording, still" if num(s.get("hold")) else "") + f": {s.get('note') or str(s.get('id', '')).replace('_', ' ')}")
    return "\n\n".join(out) or t
def log_view(t):
    """how the owner reads a change log: when, why, and what is in it, without the form code needs"""
    m = lambda x: f"{int(float(x) // 60)}:{float(x) % 60:04.1f}"; out = []
    def of(o): return [y for x in (o.values() if isinstance(o, dict) else o) for y in of(x)] if isinstance(o, (dict, list)) else [o] if isinstance(o, str) and o and o[0] != "#" and o not in ("none", "in", "out") else []
    for l in t.split("\n"):
        q = re.match(r"- ([\d.]+) to ([\d.]+) s: (\w+) \(.*?; filled with (\{.*\})(?:; why: (.*))?$", l)
        if not q: out.append(l); continue
        try: w = ", ".join(dict.fromkeys(of(json.loads(q[4]))))[:160]
        except ValueError: w = ""
        out.append(f"- {m(q[1])} to {m(q[2])}  {q[5] or q[3].replace('_', ' ')}" + (f" ({w})" if w else ""))
    return "\n".join(out)
def found_view(t):
    """how he reads what the Finder did"""
    out = []
    for l in t.split("HOW IT LIES IN THE FILM")[0].splitlines()[1:]:
        if (q := re.match(r"- ([\d.]+) to [\d.]+ s: (FOUND|MISSING)(.*?) \| (.*)$", l)): a = float(q[1]); out.append(f"- {int(a // 60)}:{a % 60:04.1f}  {'Found' if q[2] == 'FOUND' else 'Missing'}{q[3]}: {q[4]}")
    return "\n".join(out) or t
def words_in(f, a, b): return " ".join(w for w, x, _ in f["words"] if a - .05 <= x < b - .05)
def slots_told(f): return "\n".join(f"- {s['id']} | {s['kind']} | {s['from']:.2f} to {s['to']:.2f} s | {s['note']} | said: \"{words_in(f, s['from'], s['to'])}\"" for s in f["slots"])
def black(f, w, h): from PIL import Image; Image.new("RGB", (w, h)).save(f, quality=60)
def cut(job, maker):
    i, k = way(job); f, r = source(job); d = Y.home(job); t = next(c["text"] for x in reversed(list(job.used)) if (c := job.read(x))["text"] and rows(c["text"])[0]); S = plan_of(t, f, r, k); W, H = K.SIZE[k["shape"]]
    if k["told_by"] == "speech": g = Y.cut_film(job, d, f, [(s["a"], s["b"]) for s in S])
    elif not r: g = {**f, "footage": "", "w": W, "h": H}
    else:
        z = min(1, 1920 / max(r["w"], r["h"])); w, h = round(r["w"] * z / 2) * 2, round(r["h"] * z / 2) * 2; n = round(f["seconds"] * FPS); to = os.path.join(d, "base"); shutil.rmtree(to, ignore_errors=True); os.makedirs(to); os.path.isfile(to + ".mp4") and os.remove(to + ".mp4"); name = lambda x: os.path.join(to, f"f{x + 1:05d}.jpg"); job.tell("Cuts the recording")
        def lay(s):
            a, b = round(s["from"] * FPS), min(n, round(s["to"] * FPS)); q = b - a; tmp = os.path.join(d, "cutting", s["id"]); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp); fit = f"scale={w}:{h}"
            if s["kind"] == "animation": black(os.path.join(tmp, "00001.jpg"), 64, 64)
            elif "hold" in s: Y.ff("-ss", min(s["hold"], r["seconds"] - .1), "-i", r["file"], "-frames:v", 1, "-vf", fit, "-q:v", 2, os.path.join(tmp, "%05d.jpg"), what="cutting the recording")
            else: x, y = sorted((s["a"], s["b"])); Y.ff("-ss", f"{x:.3f}", "-t", f"{max(.05, y - x) + .2:.3f}", "-i", r["file"], "-vf", f"setpts=(PTS-STARTPTS)*{q / FPS / max(.05, y - x):.5f},fps={FPS},{fit}", "-frames:v", q, "-q:v", 2, "-threads", 4, os.path.join(tmp, "%05d.jpg"), what="cutting the recording")
            P = sorted(glob.glob(os.path.join(glob.escape(tmp), "*.jpg")))
            if not P: raise Broke(f"nothing could be cut for the slot {s['id']}")
            if "a" in s and s["a"] > s["b"]: P.reverse()
            for x in range(q): shutil.copyfile(P[min(x, len(P) - 1)], name(a + x))
            shutil.rmtree(tmp, ignore_errors=True)
        with safe.heavy("cutting the recording", sort="cut"), concurrent.futures.ThreadPoolExecutor(3) as X: list(X.map(lay, S))
        g = {**f, "w": w, "h": h, "n": n, "footage": "base", "faces": []}
        if k["person"]: Y.ff("-framerate", FPS, "-i", os.path.join(to, "f%05d.jpg"), "-vf", f"scale={w}:{h}", "-c:v", "libx264", "-crf", 14, "-preset", "veryfast", "-pix_fmt", "yuv420p", "-threads", 6, os.path.join(d, "cut.mp4"), what="joining the cut"); g["video"] = "cut.mp4"
    g = Y.keep(job, {**empty(k, g["seconds"]), **g, "W": W, "H": H, "slots": S, "windows": k["windows"], "person": "", "cut": [], "views": {}, "calls": [], "pictures": {}, "clips": {}, "mark": hashlib.sha1(json.dumps([S, r and r["file"], time.time()]).encode()).hexdigest()[:10]}, time.time())
    return {**{x: content(f"The film is {g['seconds']:.2f} s long. {len(S)} slots:\n" + slots_told(g), mids(d, g), {"film": g}) for x in job.gives}, "said": f"{len(S)} slots, {g['seconds']:.1f} s"}
def pack(d):
    """the film stands: its cut recording lies in one small film from now on, not in thousands of pictures (a video of three minutes took 0.7 GB)"""
    to, one = os.path.join(d, "base"), os.path.join(d, "base.mp4")
    if not os.path.isfile(os.path.join(to, "f00001.jpg")): return
    Y.ff("-framerate", FPS, "-i", os.path.join(to, "f%05d.jpg"), "-c:v", "libx264", "-crf", 12, "-preset", "veryfast", "-pix_fmt", "yuvj420p", "-threads", 6, one, what="packing the cut")
    if os.path.getsize(one) > 1000: shutil.rmtree(to, ignore_errors=True)
def unpack(d):
    """somebody works on the video again: the pictures of its cut are there again"""
    to, one = os.path.join(d, "base"), os.path.join(d, "base.mp4")
    if os.path.isdir(to) or not os.path.isfile(one): return
    tmp = to + " new"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    with safe.heavy("unpacking the cut", sort="cut"): Y.ff("-i", one, "-q:v", 2, "-threads", 6, os.path.join(tmp, "f%05d.jpg"), what="unpacking the cut")
    try: os.rename(tmp, to)
    except OSError: shutil.rmtree(tmp, ignore_errors=True)                     # another agent of this video was first
def mids(d, f):
    """each slot's middle, as the footage gives it"""
    if not f["footage"]: return []
    C = [(os.path.join(d, f["footage"], f"f{min(f['n'], max(1, int((s['from'] + s['to']) / 2 * FPS) + 1)):05d}.jpg"), f"{s['id'][:26]} {s['from']:.1f} s") for s in f["slots"] if s["kind"] == "footage"]; up = f["h"] > f["w"]; per, cols, w = (24, 8, 230) if up else (20, 5, 380)
    return [Y.sheet(d, C[n:n + per], cols, w, f"slots {n // per + 1}") for n in range(0, len(C), per)]
def person(job, maker):
    unpack(Y.home(job)); f = Y.film_of(job); q = Y.person(job, maker); g = {**f, **{x: safe.read_json(os.path.join(Y.home(job), "film.json"))[x] for x in ("person", "cut", "state")}}; c = next(iter(job.gives)); return {**{x: content(f"The film is {g['seconds']:.2f} s long. {len(g['slots'])} slots:\n" + slots_told(g) + "\n\nThe person stands apart: a piece made for it lies behind him.", q[c]["files"], {"film": g}) for x in job.gives}, "said": q["said"]}

# ---------- a maker: it chooses pieces of the kit and fills them ----------
def materials(job):
    """the pictures and clips of the project -> {name: file}"""
    import project_files as P, workspace
    n = project_of(job); top = places.project(n, places.FIXED); out = {}
    for x in workspace.materials(n):
        if P.kind(x) not in ("picture", "video"): continue
        s = re.sub(r"[^\w\- ]", "", os.path.splitext(os.path.basename(x))[0]).strip()[:50] or "picture"; k, b = 2, s
        while s in out: s = f"{b} {k}"; k += 1
        out[s] = os.path.join(top, *x.split("/"))
    return out
def used_pictures(p, o):
    out = []
    def go(S, v):
        for n, s in S.items():
            if s["is"] == "picture" and v.get(n): out.append(v[n])
            if s["is"] == "rows": [go(s["of"], q) for q in v.get(n) or []]
    go(p["slots"], o); return out
def moving(x):
    """a sticker that moves (an animated webp or gif): how many pictures it has, else 0"""
    if not x.lower().endswith((".webp", ".gif")): return 0
    from PIL import Image
    try:
        with Image.open(x) as im: n = getattr(im, "n_frames", 1); return n if n > 1 else 0
    except OSError: return 0
def unroll(x, to):
    """its pictures, see-through where it is, one for each picture of the film"""
    from PIL import Image
    shutil.rmtree(to, ignore_errors=True); os.makedirs(to); k = 0
    with Image.open(x) as im:
        at = 0
        for n in range(min(im.n_frames, 360)):
            im.seek(n); q = im.convert("RGBA"); at += max(20, int(im.info.get("duration") or 80)) / 1000
            while k < at * FPS and k < FPS * 12: k += 1; q.save(os.path.join(to, f"f{k:05d}.png"), compress_level=1)
    return k
def bring(job, d, f, names, have):
    """the chosen materials made ready for the page"""
    import watch_reference as W
    for n in dict.fromkeys(names):
        x = have.get(n)
        if not x or n in f["pictures"] or n in f["clips"]: continue
        if (m := moving(x)):
            to = os.path.join("clips", n); q = os.path.join(d, to)
            if not (os.path.isdir(q) and os.path.getmtime(q) > os.path.getmtime(x)): m = unroll(x, q)
            m = len(glob.glob(os.path.join(glob.escape(q), "*.png"))); f["clips"][n] = {"folder": "../" + to.replace("\\", "/"), "n": m, "w": 0, "h": 0, "ext": "png"}
        elif x.lower().endswith(Y.PICTURE): f["pictures"][n] = uri(x)
        else:
            i = W.probe(x); z = min(1, 1280 / max(i["width"], i["height"])); w, h = round(i["width"] * z / 2) * 2, round(i["height"] * z / 2) * 2; to = os.path.join("clips", n); q = os.path.join(d, to)
            m = len(glob.glob(os.path.join(glob.escape(q), "*.jpg"))) if os.path.isdir(q) and os.path.getmtime(q) > os.path.getmtime(x) else Y.pictures_of(d, x, to, w, h); f["clips"][n] = {"folder": "../" + to.replace("\\", "/"), "n": min(m, FPS * 60), "w": w, "h": h}
def kept(d, seat): return safe.read_json(os.path.join(d, "calls", seat + ".json"), {}) or {}
def together(job, d, f, k, which):
    """the film with what these seats laid, and with what code lays in every film of this kind"""
    g = {**f, "calls": [], "views": {}, "pictures": {}, "clips": {}}; P = {p["name"]: p for p in k["pieces"]}; have = materials(job); sub = kept(d, "subtitles") if "subtitles" in which else {}
    for p in k["pieces"]:
        if p["seat"] == "code": g["calls"].append(call(p, p["name"], 0, f["seconds"], {"lines": caption_lines(f["words"], k["captions"], sub.get("words"))} if p["name"] == "captions" else p["example"]))
    for s in which:
        q = kept(d, s); g["views"].update({a: b for a, b in (q.get("views") or {}).items() if a in {x["id"] for x in f["slots"]}})
        for c in q.get("calls") or []:
            if c["piece"] in P: g["calls"].append(call(P[c["piece"]], c["id"], c["from"], min(c["to"], f["seconds"]), c["o"])); bring(job, d, g, used_pictures(P[c["piece"]], c["o"]), have)
    if any(p["name"] == "captions" for p in k["pieces"]): bad = [c for c in g["calls"] if c["id"] == "captions" and not c["o"]["lines"]]; g["calls"] = [c for c in g["calls"] if c not in bad]
    return g
def codes(job, i, g): w = K.folder(project_of(job), i, "world.js"); return {**({"world": Y.text_of(w)} if os.path.isfile(w) else {}), **{n: Y.text_of(K.folder(project_of(job), i, n + ".js")) for n in dict.fromkeys(c["piece"] for c in g["calls"])}}
def taken(seat, t, f, k, have):
    """an answer -> (what it lays: calls, views, words, needs; what is wrong in it)"""
    R, bad = rows(t); P = {p["name"]: p for p in k["pieces"] if p["seat"] == seat}; S = {s["id"]: s for s in f["slots"]}; out = {"calls": [], "views": {}, "words": {"is": {}, "strong": [], "hide": []}, "needs": []}; ids = set(); end = f["seconds"]
    for n, o in enumerate(R, 1):
        w = f"line {n}"; why = str(o.pop("why", "") or "")[:200]
        if seat == "effects" and "view" in o:
            s, v = o.get("slot"), o["view"]
            if s not in S or S[s]["kind"] != "footage": bad.append(f"{w}: there is no footage slot '{s}'"); continue
            if not (isinstance(v, list) and v and all(isinstance(q, list) and len(q) == 4 and all(num(z) for z in q) and 0 <= q[0] <= 1 and 0 <= q[1] <= 1 and 0 <= q[2] <= 1 and 1 <= q[3] <= 6 for q in v) and [q[0] for q in v] == sorted(q[0] for q in v)): bad.append(f"{w}: view is a list of [part 0 to 1, x 0 to 1, y 0 to 1, zoom 1 to 6], in order of time"); continue
            out["views"][s] = v; continue
        if seat == "subtitles" and "piece" not in o:
            if "word" in o: out["words"]["is"][str(o["word"])] = str(o.get("is", "")) if isinstance(o["word"], int) and 0 <= o["word"] < len(f["words"]) else bad.append(f"{w}: there is no word {o['word']}")
            elif isinstance(o.get("strong"), list): out["words"]["strong"] += [x for x in o["strong"] if isinstance(x, int)]
            elif isinstance(o.get("hide"), list) and len(o["hide"]) == 2 and all(map(num, o["hide"])): out["words"]["hide"].append(o["hide"])
            else: bad.append(f"{w}: not one of the forms")
            continue
        if seat == "stickers" and "need" in o:
            a, b = o.get("from"), o.get("to")
            if not (num(a) and num(b) and 0 <= a < b <= end + .1) or len(str(o["need"]).split()) < 2: bad.append(f"{w}: a need says what is missing, from and to"); continue
            out["needs"].append({"need": str(o["need"])[:200], "kind": "clip" if o.get("kind") == "clip" else "picture", "from": a, "to": b, "why": why, "piece": o.get("piece") if o.get("piece") in P else None, "with": o["with"] if isinstance(o.get("with"), dict) else {}}); continue
        p = P.get(o.pop("piece", None))
        if not p: bad.append(f"{w}: it names no piece of your kit; there are: {', '.join(P) or 'none'}"); continue
        if seat == "animation":
            s = o.pop("slot", None)
            if s not in S or S[s]["kind"] != "animation": bad.append(f"{w}: there is no animation slot '{s}'"); continue
            i, a, b = s, S[s]["from"], S[s]["to"]
        else:
            i, a, b = str(o.pop("id", "") or f"{p['name']}_{n}"), o.pop("from", None), o.pop("to", None)
            if not (num(a) and num(b) and 0 <= a < b <= end + .1): bad.append(f"{w} ({p['name']}): from and to are seconds of the film, which is {end:.1f} s long"); continue
        if i in ids: bad.append(f"{w}: '{i}' stands twice"); continue
        ids.add(i); wrong = K.filled_faults(f"{w} ({p['name']})", p["slots"], o, have); bad += wrong; wrong or out["calls"].append({"id": i, "piece": p["name"], "from": round(a, 3), "to": round(min(b, end), 3), "o": o, "why": why})
    if not R and not re.search(r"\bNOTHING\b", t): bad.append("there is no line in the answer (nothing needed at all: answer NOTHING)")
    if seat == "animation": bad += [f"the slot {s} is still empty" for s in S if S[s]["kind"] == "animation" and s not in ids]
    return out, bad[:14]
def merged(old, new):
    """the lines of before with the changed ones of an answer in their place: who corrects one thing writes one line, and nothing else can change by the way"""
    def key(o): return ("it", o.get("slot") or o.get("id") or f"{o['piece']} {o.get('from')}") if "piece" in o and "need" not in o else ("view", o.get("slot")) if "view" in o else ("word", o["word"]) if "word" in o else ("strong",) if "strong" in o else ("hide",) if "hide" in o else ("need", o.get("from")) if "need" in o else ("it", o.get("slot") or o.get("id"))
    L, R = rows(old)[0], rows(new)[0]; lost = [l.strip() for l in new.splitlines() if l.strip().startswith("{") and rows(l)[1]]; away = {str(o["drop"]) for o in R if "drop" in o}; R = [o for o in R if "drop" not in o]; put = {}
    for o in R: put.setdefault(key(o), []).append(o)
    out = []
    for o in L:
        if key(o) in put: out += put.pop(key(o))
        elif key(o) not in {key(x) for x in out if x in R} and str(key(o)[-1]) not in away: out.append(o)
    return "\n".join([*(json.dumps(o, ensure_ascii=False) for o in [*out, *(x for L_ in put.values() for x in L_)]), *lost])
def looks(own, f, views):
    """the seconds at which a maker sees its own work"""
    T = {round(min(f["seconds"] - .05, c["from"] + (c["to"] - c["from"]) * q), 2) for c in own for q in ((.25, .75) if c["to"] - c["from"] < 8 else (.08, .4, .8))} | {round(s["from"] + (s["to"] - s["from"]) * .9, 2) for s in f["slots"] if s["id"] in views}; T = sorted(T); return T if len(T) <= 24 else [T[round(n * (len(T) - 1) / 23)] for n in range(24)]
def logs(seat, own, M, f):
    """what stands where (short) and the change log (all of it), by code"""
    A = {}
    for t in sorted(M):
        for x in M[t]:
            if x["seat"] == seat: q = A.setdefault(x["id"], dict(x)); q.update(x0=min(q["x0"], x["x0"]), y0=min(q["y0"], x["y0"]), x1=max(q["x1"], x["x1"]), y1=max(q["y1"], x["y1"]))
    where = lambda i: f"x {max(0, A[i]['x0'])} to {min(f['W'], A[i]['x1'])}, y {max(0, A[i]['y0'])} to {min(f['H'], A[i]['y1'])}" if i in A else "nowhere to be seen"; C = sorted(own.get("calls") or [], key=lambda c: c["from"]); short = [f"- {c['from']:.2f} to {c['to']:.2f} s: {c['id']} ({c['piece']}), {where(c['id'])}" for c in C]
    long = [x + "; filled with " + json.dumps(c["o"], ensure_ascii=False) + (f"; why: {c['why']}" if c.get("why") else "") for x, c in zip(short, C)] + [f"- camera in {s}: " + ", ".join(f"at {q[0]:g} of it ({q[1]:g}, {q[2]:g}) x{q[3]:g}" for q in v) for s, v in (own.get("views") or {}).items()]; w = own.get("words") or {}
    long += [f"- word {a} is written \"{b}\"" for a, b in (w.get("is") or {}).items()] + ([f"- strong words: {', '.join(map(str, w['strong']))}"] if w.get("strong") else []) + [f"- no subtitles from {a} to {b} s" for a, b in w.get("hide") or []] + [f"- MISSING, {x['from']:.1f} to {x['to']:.1f} s: {x['need']}" for x in own.get("needs") or []]
    return f"The film is {f['W']} x {f['H']} points.\n" + ("\n".join(short) or "nothing"), "\n".join(long) or "It laid nothing."
def grid(f): return sorted({round(n * .5 + .25, 2) for n in range(int(f["seconds"] * 2))})
ONLY = "Answer only with the lines that change or are new; a line with the same slot or id takes the place of the old one, {\"drop\": \"<its id>\"} takes one away. Every other line stays as it is; do not write it again."
def lay(job, maker):
    import finds, flow_work as FW
    seat = job.agent["id"]; i, k = way(job); d, f = Y.home(job), Y.film_of(job); unpack(d); before = [s for s in FIRST if s != seat and f"{s}_places" in job.used]; have = materials(job); own = kept(d, seat); P = [p for p in k["pieces"] if p["seat"] == seat]; turns = [s["from"] for s in f["slots"][1:]]; os.makedirs(os.path.join(d, "calls"), exist_ok=True); file = os.path.join(d, "calls", seat + ".json")
    mark = hashlib.sha1(json.dumps([f["slots"], f["words"], f["mark"], i, sorted(have) if seat == "stickers" else []]).encode()).hexdigest()
    def new(o): form = lambda c: json.dumps([c["piece"], c["from"], c["to"], c["o"]], sort_keys=True); was = {form(c) for c in own.get("calls") or []}; return [c for c in o.get("calls") or [] if form(c) not in was]
    def pictures(o, S):
        """what he sees with the change log: a still of each thing that is new in it, the changed ones alone after a note"""
        at = sorted({min(T, key=lambda t: abs(t - (c["from"] + c["to"]) / 2)) for c in new(o) if (T := [t for t in S if c["from"] - .05 <= t <= c["to"] + .05])}); up = f["H"] > f["W"]; per, cols, w = (16, 4, 300) if up else (15, 3, 420); return [Y.sheet(d, [(S[t], f"{int(t // 60)}:{t % 60:04.1f}") for t in at[q:q + per]], min(cols, len(at) - q), w, f"{seat} seen {time.time_ns() // 10 ** 6} {q // per + 1}") for q in range(0, len(at), per)]
    def give(o, M, said, S=None): a, b = logs(seat, o, M, f); see = pictures(o, S) if S else [x for x in own.get("seen") or [] if os.path.isfile(x)]; S and safe.write_json(file, {**(safe.read_json(file) or {}), "seen": see}); return {**{g: content(b if g.endswith("_log") else a, see if g.endswith("_log") else [], {"seat": seat, "of": hashlib.sha1(json.dumps(o, sort_keys=True).encode()).hexdigest()[:12], **({"needs": o["needs"]} if o.get("needs") else {})}) for g in job.gives}, "said": said}
    if seat == "animation" and not any(s["kind"] == "animation" for s in f["slots"]): safe.write_json(file, {"mark": mark}); return give({}, {}, "not needed")
    def tried(o, what, stills=True):
        safe.write_json(file, {**o, "mark": mark}); g = together(job, d, f, k, [*before, seat]); page = stage(d, g, codes(job, i, g), f"try {seat}"); S, said, M = seen(d, g, page, looks(new(o), f, {s: v for s, v in o["views"].items() if v != (own.get("views") or {}).get(s)}) if stills else [], f"{seat} {what}", grid(f)); return [f"the page said: {x[:300]}" for x in said][:6] + faults(g, M, seat, turns), S, M
    if own.get("mark") == mark and not job.notes and not job.problems and not job.again:
        bad, _, M = tried(own, "again", False)
        if not bad: return give(own, M, f"{len(own.get('calls') or [])} laid")
    else: bad = []
    system = (job.agent["instructions"].strip() or "Do your work as well as you can.") + "\n\n---\n" + text_of("maker.md") + "\n\n" + text_of(seat + ".md"); text = [f"THE FILM is {f['seconds']:.2f} s long, {f['W']} x {f['H']} points. The picture stands in it at x {round(k['windows'][-1]['x'] * f['W'])} to {round((k['windows'][-1]['x'] + k['windows'][-1]['w']) * f['W'])}, y {round(k['windows'][-1]['y'] * f['H'])} to {round((k['windows'][-1]['y'] + k['windows'][-1]['h']) * f['H'])}.", "THE SLOTS (id | kind | seconds | what is seen | what is said)\n" + slots_told(f)]
    text.append("EVERY WORD WITH ITS SECOND" + (" (before it: its number)\n" + " ".join(f"{n}:{w}[{a:.2f}]" for n, (w, a, _) in enumerate(f["words"])) if seat == "subtitles" else "\n" + " ".join(f"{w}[{a:.2f}]" for w, a, _ in f["words"])))
    if seat == "subtitles" and k["captions"].get("on"): text.append("THE SUBTITLES AS CODE LAYS THEM\n" + "\n".join(f"{l['from']:.2f}: " + " ".join(w[0] for w in l["words"]) for l in caption_lines(f["words"], k["captions"])))
    text += [f"{job.run.Q[x]['name'].upper()}\n" + job.read(x)["text"] for x in job.used if x.endswith("_places")]; text.append("YOUR KIT\n" + ("\n".join(map(K.told, P)) or "no pieces"))
    if seat == "stickers": text.append("WHAT LIES IN THE PROJECT'S MATERIALS (their names; the picture shows them)\n" + ("\n".join(f"- {n}{' (a clip)' if not x.lower().endswith(Y.PICTURE) else ''}" for n, x in have.items()) or "nothing yet"))
    note = lambda x: "- " + (f"at {x['at']} s: " if x.get("at") is not None else "") + str(x.get("text") or x.get("problem")) + (f" What to do: {x['fix']}" if x.get("fix") else "")
    if own.get("answer"): text.append("WHAT YOU LAID BEFORE\n" + own["answer"])
    if seat == "stickers" and (w_ := finds.told(d, project_of(job), own.get("needs") or [])): text.append("WHAT CAME OF YOUR NEEDS (code lays what was found, exactly where the need says. To have one elsewhere, smaller or with another light, write its need again with the same seconds and the same words and other values under \"with\"; never lay the found picture yourself for the same moment)\n" + w_)
    if job.problems: text.append("THE WORKFLOW REVIEWER SENDS THIS BACK\n" + "\n".join(map(note, job.problems)))
    text += FW.standing(job)
    if job.notes: text.append("THE USER'S NOTE\n" + "\n".join(map(note, job.notes)))
    if bad: text.append("CODE FOUND IN IT NOW\n- " + "\n- ".join(bad))
    mend = bool(own.get("answer") and (job.problems or job.notes or bad)); text.append("YOUR JOB NOW: " + ("put this right. " + ONLY if mend else "the whole film. Answer with your lines and nothing else."))
    pics = [safe_bytes(x) for x in [*mids(d, f), *K.pictures(project_of(job), i, seat), *(shown(job, d, have) if seat == "stickers" and have else [])]]; w = maker.plain(job, job.agent["model"], system, seat, "mend" if own.get("answer") else "first", job.agent.get("effort") or "medium"); best = None
    try:
        t = maker.talk(job, w, "\n\n".join(text), pics); a = merged(own["answer"] if mend else "", t) or t
        for n in range(LOOKS + 1):
            o, bad = taken(seat, a, f, k, have); o["answer"] = "\n".join(l for l in a.splitlines() if l.strip().startswith("{")); S, M = {}, {}; form = bool(bad)
            if not bad: job.tell("Code lays it"); bad, S, M = tried(o, f"try {n + 1}")
            if not form and (best is None or len(bad) <= len(best[1])): best = (o, bad, M, S)
            if n == LOOKS or not bad and n and looked: break
            L = [(S[t], f"{t:.1f} s") for t in S]; show = [B.jpg(d, board(L[q:q + 12]), seat) for q in range(0, len(L), 12)]; looked = not bad
            if not bad and not L: break
            t = maker.talk(job, w, ("Code found:\n- " + "\n- ".join(bad) + ("\nThe stills show it." if show else "") + "\n\nPut it right. " + ONLY if bad else "It lies there, and code finds nothing wrong. These are stills of it. Look as a viewer would: is it what the moment needs, does it lie right, is something too much? If it is right, answer only: KEEP. Else: " + ONLY), show)
            if not bad and re.fullmatch(r"\W*KEEP\W*", t.strip()): break
            a = merged(a if rows(a)[0] else "", t) or t
    finally: w.close()
    if not best: raise Broke("its answer could not be used: " + "; ".join(bad)[:300])
    safe.write_json(file, {**best[0], "mark": mark}); o = best[0]; return give(o, best[2], f"{len(o['calls'])} laid" + (f", {len(o['needs'])} missing" if o["needs"] else ""), best[3])
def shown(job, d, have):
    """what lies in the materials, on sheets with the names"""
    from PIL import Image, ImageOps
    C = []; tmp = os.path.join(d, "materials seen"); os.makedirs(tmp, exist_ok=True)
    for n, x in list(have.items())[:80]:
        f = x
        if not x.lower().endswith(Y.PICTURE):
            f = os.path.join(tmp, hashlib.sha1(x.encode()).hexdigest()[:12] + ".jpg")
            if not os.path.isfile(f): programs.run(["ffmpeg", "-y", "-v", "error", "-nostdin", *safe.SAFE_IN, "-i", x, "-frames:v", "1", "-vf", "thumbnail=30,scale=400:-2", f], 60, "a look at a clip")
            if not os.path.isfile(f): continue
        try:
            with Image.open(f) as im: im = im.convert("RGBA"); g = Image.new("RGBA", im.size, (70, 74, 84, 255)); g.alpha_composite(im); C.append((ImageOps.pad(g.convert("RGB"), (300, 200), color=(70, 74, 84)), n[:34]))
        except OSError: continue
    return [Y.sheet(d, C[q:q + 40], 5, 290, f"materials {q // 40 + 1}") for q in range(0, len(C), 40)]

# ---------- after the makers ----------
def makers(job): return [s for s in (*MAKERS, "finder") if s in job.run.A]
def fit(job):
    """what code finds when everything lies together: for the workflow reviewer, before it reads the logs"""
    i, k = way(job); d = Y.home(job); unpack(d); f = safe.read_json(os.path.join(d, "film.json")); g = together(job, d, f, k, makers(job)); page = stage(d, g, codes(job, i, g), "page"); _, said, M = seen(d, g, page, [], "fit", grid(f)); bad = [f"the page said: {x[:200]}" for x in said][:8] + faults(g, M, None, [s["from"] for s in f["slots"][1:]]); L = [c for c in g["calls"] if c["id"] == "captions"]
    cap = [x for m in M.values() for x in m if x["id"] == "captions"]; return "THE FIT CHECK (code laid all of it together and looked every half second)\n" + ("\n".join("- " + x for x in bad) or "- nothing lies on anything else, nothing sticks out, no slot is empty") + (f"\nThe subtitles stand at x {min(x['x0'] for x in cap)} to {max(x['x1'] for x in cap)}, y {min(x['y0'] for x in cap)} to {max(x['y1'] for x in cap)}." if L and cap else "\nThis kind of video has no running subtitles.") + "\nEffects, Animation, Subtitles and Stickers: the seconds in their logs are seconds of the film."
def music_for(k, name): C = (k.get("music") or {}).get("cards") or []; return C[int(hashlib.sha1(name.encode()).hexdigest(), 16) % len(C)] if C else ""
PART = 300                                                                      # pictures: the film is made in parts of ten seconds
def part_mark(g, C, a, b):
    """what the pictures from a to b hang on: the same mark = the same pictures, so a correction films only the parts it touches"""
    lies = lambda x, y: x < b + .1 and y > a - .1; calls = [{**c, "o": {**c["o"], "lines": [l for l in c["o"]["lines"] if lies(l["from"], l["to"])]} if c["id"] == "captions" else c["o"]} for c in g["calls"] if lies(c["from"], c["to"])]; S = [s for s in g["slots"] if lies(s["from"], s["to"])]; used = {c["piece"] for c in calls}
    return hashlib.sha1(json.dumps([a, b, g["mark"], g["windows"], S, {s["id"]: g["views"].get(s["id"]) for s in S}, calls, [w for w in g["words"] if lies(w[1], w[2])], {n: z for n, z in C.items() if n in used or n == "world"}, [z for z in [*g["pictures"].items(), *g["clips"].items()] if json.dumps(z[0]) in json.dumps(calls)], g.get("faces"), g.get("cut"), g.get("person"), text_of("stage.js")], sort_keys=True, default=str).encode()).hexdigest()[:16]
def stills_of(d, film, seconds):
    """one still for every second of the finished film -> [(file, its second)]"""
    q = os.path.join(d, "seen"); shutil.rmtree(q, ignore_errors=True); os.makedirs(q); Y.ff("-ss", .5, "-i", film, "-vf", "fps=1,scale=440:-2", "-q:v", 3, "-threads", 6, os.path.join(q, "s%04d.jpg"), what="stills of the film")
    return [(os.path.join(q, x), f"{k + .5:.1f} s") for k, x in enumerate(sorted(os.listdir(q))) if k + .5 < seconds]
def film(job, maker):
    import flow_tools_short as T
    i, k = way(job); d, f = Y.home(job), Y.film_of(job); unpack(d); f = {**f, **{x: (safe.read_json(os.path.join(d, "film.json")) or f)[x] for x in ("person", "cut")}}; g = together(job, d, f, k, makers(job)); stage(d, g, codes(job, i, g)); n = f["n"]; q = os.path.join(d, "films"); os.makedirs(q, exist_ok=True); v = len(glob.glob(os.path.join(glob.escape(q), "film v*.mp4"))) + 1; P = {}; told = []; job.tell("Films every picture")
    safe.write_json(os.path.join(d, "bench.json"), {"w": f["W"], "h": f["H"], "fps": FPS, "seconds": f["seconds"], "video": ""}); S = {p["name"]: p["sound"] for p in k["pieces"] if p["sound"]}
    with safe.heavy("filming the page", sort="stills"):
        parts, C = os.path.join(d, "parts"), codes(job, i, g); os.makedirs(parts, exist_ok=True); X_ = [(x, min(n, x + PART), os.path.join(parts, f"{part_mark(g, C, x / FPS, min(n, x + PART) / FPS)}.mp4")) for x in range(0, n, PART)]; todo = [q_ for q_ in X_ if not os.path.isfile(q_[2])]; done = [n - sum(y - x for x, y, _ in todo)]; new = len(todo)
        def part(q_):
            x, y, to = q_; job.check(); P = B.mine(d, list(range(x, y)))[0]; r = os.path.dirname(P[x]); tmp = to + ".new.mp4"
            Y.ff("-framerate", FPS, "-start_number", x + 1, "-i", os.path.join(r, "f%05d.jpg"), "-frames:v", y - x, "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-crf", 17, "-preset", "medium", "-threads", 4, tmp, what="joining a part of the film")
            os.replace(tmp, to); [os.path.isfile(z) and os.remove(z) for z in P.values()]; done[0] += y - x; job.tell(f"Films every picture: {done[0]} of {n}", done[0] / n)
        job.tell(f"Films every picture: {done[0]} of {n}", done[0] / n)
        with concurrent.futures.ThreadPoolExecutor(max(1, min(4, (os.cpu_count() or 4) // 5))) as X: list(X.map(part, todo))      # parts side by side, three browsers each: twelve of them took half of 20 cores
        quiet, last = os.path.join(d, "silent.mp4"), os.path.join(q, f"film v{v}.mp4"); names = os.path.join(d, "parts.txt"); safe.write_text(names, "".join(f"file 'parts/{os.path.basename(z)}'\n" for _, _, z in X_)); Y.ff("-f", "concat", "-safe", 0, "-i", names, "-c", "copy", "-movflags", "+faststart", quiet, what="joining the film"); mus = music_for(k, job.run.name)
        [os.remove(z) for z in glob.glob(os.path.join(glob.escape(parts), "*.mp4")) if os.path.basename(z) not in {os.path.basename(y) for _, _, y in X_}]
        if not f["sound"]: shutil.copyfile(quiet, last)
        else: told = T.with_sound(job, quiet, last, os.path.join(d, f["sound"]), {"card": mus} if mus else {}, [{"do": "sound", "card": S[c["piece"]], "at": round(c["from"] * FPS) + 1, "exact": 14, "for": min(3, c["to"] - c["from"] + .5)} for c in g["calls"] if c["piece"] in S and c["seat"] != "code"], f["seconds"], {**T.LOOK, "music_under": (k.get("music") or {}).get("under", 20)})
    up = f["H"] > f["W"]; per, cols, w = (24, 8, 220) if up else (20, 5, 370); L = stills_of(d, last, f["seconds"]); sheets = [Y.sheet(d, L[y:y + per], cols, w, f"film v{v}, part {y // per + 1}") for y in range(0, len(L), per)]; shutil.rmtree(os.path.join(d, "frames"), ignore_errors=True); os.path.isfile(quiet) and quiet != last and os.remove(quiet); pack(d); words = "\n".join(f"{s[0][1]:.1f} s: " + " ".join(x[0] for x in s) for s in Y.sentences(f["words"])); res = {}
    for x in job.gives: res[x] = content(f"Version {v}: {f['seconds']:.1f} s, {f['W']} x {f['H']}, " + ("silent: no voice was made" if not f["sound"] else "with sound") + ("; laid under it: " + "; ".join(told) if told else "") + ".", [last], {"film_file": last, "version": v}) if job.run.Q[x]["kind"] == "video" else content(f"A finished video of {f['seconds']:.1f} seconds, one still for every second.\n\nWhat is said in it:\n{words or '(nothing)'}", sheets, {"stills": True})
    return {**res, "said": f"Version {v}: {f['seconds']:.1f} s" + (f", {new} of {len(X_)} parts filmed anew" if new < len(X_) else "")}
