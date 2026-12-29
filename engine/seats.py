# HIS STRUCTURE STANDS IN kinds/structure.md, once, in his own words; engine/structure.py refuses a workflow that breaks it. What follows are the reasons of this kind of workflow, not another wording of it.
# A WORKFLOW IS SPLIT BY KIND OF WORK, AND EVERY LINE IN IT IS A REAL DEPENDENCE (29 December 2026, the owner's word and drawing; his model: "Among Us Short", tag before-the-workspace).
#   reading -> (script -> voice) -> ALLOCATOR -> "Assignments" -> effects | animation -> side things -> words -> workflow reviewer;  apart from all: the whole video -> final reviewer
# THE REASONS (for every kind of video; which seats stand follows from them, workflow() below):
#   1. The video is one thing that every agent changes. Each maker leaves two things: its CHANGE of the video (a film of the video as it stands now: for the owner, no agent reads it) and its CHANGE LOG
#      (what, where, at which frames, measured by code: for the models after it).
#   2. A line is a real dependence. Who works at other moments works at the same time and reads nothing of the other. What lies ON TOP of another's work waits for that one's log. Nothing links to an output that it does not need.
#   3. The Allocator starts all the work with ONE box, "Assignments": the cut, who is responsible for what and when, the materials, the music. Everybody reads only his own part of it.
#   4. The voice is made by a model, from an instruction an agent wrote. It is the first thing he hears.
#   5. Two reviewers: one reads only the change logs (code counts what lies on each other and where too much comes at once); one knows only the finished video and the video the workflow was made from.
#   6. The Finder makes nothing in the video, so it is no seat in the row: it has no change, no log, and no reviewer hears of it. The agent that lacks a picture calls it in the middle of its own work,
#      gets the file, lays it and answers for it in its own log (engine/flow.py called, engine/finds.py fetch).
#   7. A seat is there only when this kind of video needs it: no script where the recording speaks, no Finder where nothing can be missing, no agent for words where they do not run through the whole video.
# A finished video creates no agent. It fills the seats: their skills (engine/flow_maker.py writes them) and their kit of finished pieces (engine/kit.py).
# Each maker (Sonnet) answers with DATA: which piece of the kit, when, filled how. Code lays it, runs the page, measures it, films it.
# HOME of a video: Made/workbench/film/: film.json, base/ (the footage as the Allocator cut it), calls/<seat>.json, page/, stills/, sheets/, so far/ (the video after each agent), films/
import concurrent.futures, copy, glob, hashlib, json, os, pathlib, re, shutil, threading, time
import bench as B, kit as K, layered as Y, places, programs, safe
from flow import Broke, content
HERE = os.path.dirname(os.path.abspath(__file__)); KIND = os.path.join(HERE, "kinds", "seats"); FPS = Y.FPS; MAKERS = ("effects", "animation", "side", "words"); FIRST = ("effects", "animation"); LOOKS = 4; ASTRA = "GPT-6.3 Astra"
text_of = K.text_of

# ---------- the seats of a workflow: resources and agents, from the way of its kind ----------
SAY = {"effects": ("Effects", "The camera, and what is laid over the footage.", ["the camera", "light and marks"]), "animation": ("Animation", "What was not filmed, as whole pictures.", ["what was not filmed"]),
       "side": ("Side things", "What comes on top: a headline, faces, memes.", ["what comes on top"]), "words": ("Words on screen", "The words that run through the whole video.", ["the words all through"])}
def seats_of(k): on = {p["seat"] for p in k["pieces"]}; return [s for s in MAKERS if s in on or s == "effects" and k["recording"] or s == "words" and k["captions"].get("on")]
def lacks_pictures(k): return [s for s in seats_of(k) if any(p["seat"] == s and K.picture_slots(p["slots"]) for p in k["pieces"])]      # who can miss a picture the project does not have
def waits_of(k):
    """whose change log each one waits for, from the one reason there is: it lies on top of the other's work at the same moments -> {seat: [seats]}"""
    M = seats_of(k); W = {s: [] for s in M}
    for a, b in k.get("over") or []:                                               # the two that work at the same time as a rule, in a kind where one lies on the other
        if a in M and b in M and a in FIRST and b in FIRST: W[a] = [b]
    if "side" in M: W["side"] = [s for s in FIRST if s in M]
    if "words" in M: W["words"] = [s for s in ("effects", "animation", "side") if s in M]
    return W
def workflow(k, i):
    """k: the way of the kind (engine/kit.py), i: the date of its kit -> (resources, agents), not laid out yet. The skills are empty: they are written after"""
    import voice as V
    R, A = [], []; own = [{"name": "kit", "text": i}]; M = seats_of(k); speech = k["told_by"] == "speech"; film = k["recording"]; W = waits_of(k); more = bool(k.get("side_footage"))
    def res(i, name, kind="text", about="", **m): R.append({"id": i, "name": name, "type": "made", "kind": kind, "about": about, "gate": False, **m}); return i
    def give(i, name, kind, about, **m): R.append({"id": i, "name": name, "type": "variable", "kind": kind, "about": about, **m}); return i
    def agent(i, name, about, reads, *steps, **m): A.append({"id": i, "name": name, "about": about, "kind": "one", "model": "sonnet", "effort": "medium", "reads": reads, "tools": [], "steps": [{"after": None, **s} for s in steps], **m})
    def code(i, name, about, reads, tool, works, *gives, **m): A.append({"id": i, "name": name, "about": about, "kind": "tool", "tool": tool, "model": None, "tools": None, "reads": reads, "steps": [{"works": works, "gives": list(gives), "after": None}], **m})
    if film: give("recording", "Recording", "video", "What was filmed or recorded for this video.")
    else: give("topic", "What it is about", "text", "The subject of this video, and what must be in it.")
    if speech: code("reading", "Recording read", "Everybody needs the words of the recording with their seconds.", ["recording"], "film_read", ["every word with its second", "where the face is"], res("notes", "Words, timed"), made_with="Whisper, a model that hears"); plan = ["notes"]
    elif film: agent("reading", "Footage analysis", "It watches the recording and writes down what happens at which second.", ["recording"], {"works": ["what happens when"], "gives": [res("notes", "Footage notes")], "tool": "seat_watch"})
    if not speech:
        first = ["notes"] if film else ["topic"]; after = [res("voice_say", "Voice instruction", about="Who speaks and how, and the text that is spoken. The voice is made from this alone.")]; plan = ["script", "voice_time"]
        R.append({"id": "script", "name": "Script", "type": "made", "kind": "text", "about": "Read it before the voice is made.", "gate": True})
        if film: after.append(res("story", "Footage for the story", about="Which seconds of the recording the story needs, and what is seen there.")); plan.append("story")
        if more: after.append(res("side_ask", "What you still film", about="The clips the story needs and the recording does not have.")); give("side_footage", "Side footage", "video", "The clips the script asks for.", asked_by="side_ask"); plan.append("side_footage")
        agent("script_writer", "Script writer", "It writes what the narrator says. Everything after stands on it.", first, {"works": ["the script"], "gives": ["script"], "before": ["seat_script"], "check": ["seat_script"]},
              {"works": ["how it is spoken"] + ["which footage it needs"] * film + ["what is still to be filmed"] * more, "gives": after, "after": "script", "before": ["seat_story"], "check": ["seat_story"], "then": "seat_story"}, model="opus", effort="high")
        code("voice", "Voice", "Google's voice model speaks the instruction. Every word gets its second.", ["voice_say"], "seat_voice", ["speaks the instruction"], res("spoken", "Voice", "sound"), res("voice_time", "Voice timeline"), made_with=f"{V.Google.TITLE}, Google's voice model")
    elif more: give("side_footage", "Side footage", "video", "Clips that are shown while the talk goes on."); plan.append("side_footage")
    res("assignments", "Assignments", "text", "Everything is made from it: the cut, who does what and when, the materials, the music. Each agent reads only its own part.", gate=True, view="seat_plan", holds=["who does what, and when", ("the cut, person cut out" if k["person"] and film else "the cut") if film else "the length of every picture", "materials and music" if (k.get("music") or {}).get("cards") else "materials"])
    agent("allocator", "Allocator", "It starts all the work: what is seen at every moment, who is responsible for it, with what.", plan, {"works": ["who does what, and when"] + ["cuts the video"] * film, "gives": ["assignments"], "before": ["seat_plan"], "check": ["seat_plan"], "then": "seat_plan"}, model="opus", effort="high", sees=[x for x in ("story", "notes") if x in plan], fixed=own)
    logs = []
    def two(s, n): res(f"{s}_change", f"{n}: change", "change", "The video as it stands with this change. For you; no agent reads it."); logs.append(res(f"{s}_log", f"{n}: change log", "log", "What was changed, where and at which frames. For the agents after it.", view="seat_log")); return [f"{s}_change", f"{s}_log"]
    for s in M:
        n, about, works = SAY[s]; q = (k.get("seats") or {}).get(s) or {}; n, works = q.get("name") or n, q.get("does") or works; on = [f"{x}_log" for x in W[s]]
        agent(s, n, about, ["assignments", *on], {"works": works, "gives": two(s, n), "tool": "seat_lay"}, fixed=own, waits=on)
    if (L := lacks_pictures(k)): agent("finder", "Finder", "An agent that lacks a picture or a clip sends it to search the internet, and it brings the file back to that agent. It changes nothing in the video.", [], {"works": ["searches the internet", "sends the file back"], "gives": []}, helps=L, instructions=text_of("finder.md"), fixed=[])
    agent("workflow_reviewer", "Workflow reviewer", "It reads only the change logs. Code counts, it decides what goes back to whom.", list(logs), {"works": ["what lies on each other", "too much at one moment", "sends it back"], "gives": [res("review", "Review")], "before": ["seat_fit"]}, finds="send_back", back=list(M), instructions=text_of("reviewer.md"), fixed=own)
    code("film", "The whole video", "Code puts all changes into one film, once nothing goes back any more.", ["assignments", "review", *logs], "seat_film", ["every picture, voice, music and sounds"], res("video", "The whole video", "video", "All changes together, in full size."), res("reference", "The reference", "text", "The finished video this workflow was made from, as it was found when it was taken apart."), hidden=True)
    agent("final_reviewer", "Final reviewer", f"It knows nothing of the workflow: it sees the whole video and compares it with the reference. It changes nothing. The seat is meant for {ASTRA}, which sees and hears. It is not used until you have it, and nobody takes its place.", ["video", "reference"], {"works": ["watches the whole video", "compares, changes nothing"], "gives": [res("final", "Feedback for you")], "then": "seat_final"}, fresh=True, effort="medium", rests=True, wants=ASTRA, gets=[{"give": "seat_film", "instead": "video"}, {"give": "seat_reference", "instead": "reference"}]); return R, A
WRITTEN = lambda a: a["kind"] != "tool" and a["id"] not in ("workflow_reviewer", "finder")      # whose skill the one who makes the workflow writes; the work of these two is the same in every kind

# ---------- the film as data ----------
def project_of(job): return job.run.d.get("skill") or ""
def way(job):
    i = K.of_run(job.run); k = K.read(project_of(job), i) if i else {}
    if not k: raise Broke("the kit of this workflow is not in the project any more. \"Make the workflow anew\" on the project's page builds one.", True)
    if (n := K.ready(project_of(job), i)): raise Broke("pieces of the kit are not drawn yet: " + ", ".join(n) + ". On the project's page, open the agent and press Draw what is missing.", True)
    return i, k
def empty(k, seconds): W, H = K.SIZE[k["shape"]]; return {"w": W, "h": H, "W": W, "H": H, "fps": FPS, "seconds": round(seconds, 3), "n": max(1, round(seconds * FPS)), "words": [], "faces": [], "footage": "", "person": "", "cut": [], "sound": "", "slots": [{"id": "all", "kind": "footage", "from": 0, "to": seconds}], "windows": k["windows"], "views": {}, "calls": [], "pictures": {}, "clips": {}}
def call(p, i, a, b, o, **m): return {"seat": p["seat"], "id": i, "piece": p["name"], "from": round(a, 3), "to": round(b, 3), "space": p["space"], "depth": 10 if p.get("behind") else K.DEPTH[p["seat"]] if p["name"] != "captions" else K.DEPTH["words"], "o": o, **m}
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
# ---------- the script, the voice instruction, the footage the story needs ----------
def spoken(t): return re.sub(r"(?mi)^(voice|style):.*$", "", t).strip()
def script_told(job): return text_of("script.md")
def script_faults(job, t):
    s = spoken(t); n = len(s.split()); return (["there is nothing to speak in it"] if n < 10 else [f"{n} words are more than three minutes of voice"] if n > 700 else []) + (["only what is spoken stands there: no headings, lists or brackets"] if re.search(r"(?m)^\s*(#|\||[-*] )|\[[^\]]+\]", s) else [])
def read_of(job, i): return job.read(i)["text"] if i in job.used else ""
def story_told(job): r = next((c["recording"] for x in job.used if isinstance((c := job.read(x).get("data")), dict) and c.get("recording")), None); return text_of("voice.md") + ("\n\n" + text_of("story.md").replace("{LENGTH}", f"{r['seconds']:.1f}") if r else "") + ("\n\n" + text_of("side ask.md") if "side_ask" in job.gives else "")
def story_faults(job, out):
    import voice as V
    bad = []; T = {g: v["text"] if isinstance(v, dict) else v for g, v in out.items()}
    if "voice_say" in T:
        w = re.search(r"(?mi)^voice:\s*(\w+)", T["voice_say"]); s = re.search(r"(?mi)^style:\s*(\S.+)$", T["voice_say"])
        if not w or w[1] not in V.Google.VOICES: bad.append(f"Voice: one of {', '.join(V.Google.VOICES)}")
        if not s: bad.append("Style: how it is spoken, on one line")
    if "story" in T:
        r = recorded(job); S, wrong = rows(T["story"]); bad += wrong; bad += [] if S else ["Footage for the story: there is no line in it"]
        bad += [f"Footage for the story, line {n}: from and to are seconds of the recording ({r['seconds']:.1f} s), and what says what is seen" for n, s in enumerate(S, 1) if not (num(s.get("from")) and num(s.get("to")) and 0 <= s["from"] < s["to"] <= r["seconds"] + .05 and str(s.get("what") or "").strip())]
    return bad[:12]
def recorded(job):
    r = next((c["recording"] for x in job.used if isinstance((c := job.read(x).get("data")), dict) and c.get("recording")), None)
    if not r: raise Broke("the recording was not watched yet", True)
    return r
def story_done(job, out, maker):
    """what only code can add to it: the approved words stand in the voice's instruction, and the footage the story needs is seen on stills"""
    S = spoken(read_of(job, "script")); v = out.get("voice_say") or job.earlier("voice_say")
    if v and "voice_say" in job.gives: head = "\n".join(l for l in v["text"].splitlines() if re.match(r"(?i)(voice|style):", l.strip())); out["voice_say"] = content(head + "\n\n" + S)      # the voice needs nothing but this
    w = out.get("story") or job.earlier("story")
    if w and "story" in job.gives and "story" in out:
        r = recorded(job); d = Y.home(job); q = os.path.join(d, "story"); shutil.rmtree(q, ignore_errors=True); os.makedirs(q); L = []
        with safe.heavy("stills of the footage", sort="stills"):
            for n, s in enumerate(rows(w["text"])[0]):
                for m, p in enumerate((.1, .5, .9) if s["to"] - s["from"] > 1.2 else (.5,)):
                    t = s["from"] + (s["to"] - s["from"]) * p; f = os.path.join(q, f"{n:03d} {m}.jpg"); Y.ff("-ss", f"{min(t, r['seconds'] - .1):.2f}", "-i", r["file"], "-frames:v", 1, "-vf", "scale=520:-2", "-q:v", 4, f, what="stills of the footage"); os.path.isfile(f) and L.append((f, f"{t:.1f} s"))
        L = L if len(L) <= 100 else [x for x in L if " 1.jpg" in x[0]][:100]; up = r["h"] > r["w"]; per, cols, wide = (24, 8, 230) if up else (20, 5, 380); out["story"] = content(w["text"], [Y.sheet(d, L[n:n + per], cols, wide, f"story {n // per + 1}") for n in range(0, len(L), per)], {"recording": r})
    return out
def story_view(t): m = clock; S, _ = rows(t); return "\n".join(f"- {m(s['from'])} to {m(s['to'])}  {s.get('what', '')}" for s in S if num(s.get("from")) and num(s.get("to"))) or t
def clock(x): return f"{int(float(x) // 60)}:{float(x) % 60:04.1f}"
def silent(job, k):
    """a try without the voice service (only the checks and the builders of the app ask for it): every word gets the time a voice would need, nothing is heard"""
    t = spoken(next(c["text"] for x in job.used if (c := job.read(x))["text"].strip())); at, W = .2, []
    for w in t.split(): n = .07 + .045 * len(re.sub(r"\W", "", w)); W.append([w, round(at, 2), round(at + n, 2)]); at += n + (.34 if w[-1] in ".?!" else .14 if w[-1] in ",;:" else .02)
    f = {**empty(k, at + .6), "words": W, "silent": True}; d = Y.home(job); return Y.out(job, d, Y.keep(job, f, time.time()), f"{at:.1f} s, silent")
def voice(job, maker):
    """Google's voice model speaks the instruction -> the voice, to be heard at once, and the second of every word"""
    _, k = way(job); quiet = bool(os.environ.get("FILM_SILENT")); o = silent(job, k) if quiet else Y.voice(job, maker); f = safe.read_json(os.path.join(Y.home(job), "film.json")); W = "\n".join(f"{s[0][1]:.1f} s: " + " ".join(x[0] for x in s) for s in Y.sentences(f["words"])); files = []
    if not quiet: q = os.path.join(Y.home(job), "voices"); os.makedirs(q, exist_ok=True); v = os.path.join(q, f"voice {len(os.listdir(q)) + 1}.wav"); shutil.copyfile(os.path.join(Y.home(job), f["sound"]), v); files = [v]      # its own file: an earlier version is heard as it was
    if "spoken" in job.gives: o["spoken"] = content(("" if files else "No voice was made: this is a try without sound.\n\n") + W, files)
    return o

# ---------- the Allocator: one box, "Assignments" ----------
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
def side_clips(job):
    """the clips he filmed because the script asked for them -> {name: {file, seconds}}"""
    import watch_reference as W
    out = {}
    for x in job.read("side_footage").get("files") or [] if "side_footage" in job.used else []:
        if not x.lower().endswith(Y.VIDEO) or not os.path.isfile(x): continue
        n = b = Y.name_of(x); q = 2
        while n in out: n = f"{b} {q}"; q += 1
        out[n] = {"file": x, "seconds": W.probe(x)["seconds"]}
    return out
def holds(p):
    """what one of its pieces can take at most, so that nothing is planned that it cannot show"""
    L = [f"{n}: at most {s['most']}" if s["is"] == "rows" else f"{n}: one of {', '.join(s['of'])}" for n, s in p["slots"].items() if s["is"] in ("rows", "choice")]; return f" It holds: {'; '.join(L)}." if L else ""
def names_of(k): return {s: ((k.get("seats") or {}).get(s) or {}).get("name") or SAY[s][0] for s in seats_of(k)}
def card_of(x): import flow_tools_short as T; c = T.cards("music").get(x) or {}; return f"- {x}: {c.get('what', '')}. For: {c.get('fits', '')}"
def plan_told(job):
    i, k = way(job); f, r = source(job); speech = k["told_by"] == "speech"; P = lambda s: [p for p in k["pieces"] if p["seat"] == s]; t = text_of("assignments speech.md" if speech else "assignments.md"); C = side_clips(job); N = names_of(k); on_top = [s for s in seats_of(k) if s != "animation"]
    t = t.replace("{LENGTH}", f"{f['seconds']:.2f}" if f else "").replace("{RECORDING}", f"The recording is {r['seconds']:.1f} s long." if r else "" if speech else "There is no recording: every slot is an animation.")
    t += "\n\n" + text_of("who does what.md").replace("{AT}", "second of the recording" if speech else "second of the film").replace("{WHO}", ", ".join(f"\"{s}\" ({N[s]})" for s in on_top) or "nobody")
    t += "\n\nWHAT THE AGENT ANIMATION CAN SHOW (its kit; ask for nothing else)\n" + ("\n".join(f"- {p['about']} When: {p['when']}{holds(p)}" for p in P("animation")) or "nothing: there are no animation slots in this kind of video")
    for s in on_top: t += f"\n\nWHAT \"{s}\" HAS\n" + ("The camera of every footage slot is its own work: write no line for it.\n" if s == "effects" and k["recording"] else "The running subtitles are laid by code and put right by it: write no line for them.\n" if s == "words" and k["captions"].get("on") else "") + ("\n".join(f"- {p['about']} When: {p['when']}" for p in P(s)) or "no pieces: write no line for it")
    if C: t += "\n\nCLIPS FILMED FOR THIS VIDEO (in a footage slot: \"clip\": the name)\n" + "\n".join(f"- {n}, {c['seconds']:.1f} s" for n, c in C.items())
    m = (k.get("music") or {}).get("cards") or []; return t + "\n\nMATERIALS OF THE PROJECT (pictures and clips): " + (", ".join(list(materials(job))[:80]) or "none") + "." + ("\n\nMUSIC (one line: {\"music\": \"<its id>\"}; the one whose feeling carries this video)\n" + "\n".join(map(card_of, m)) if m else "")
def parts_of(t): L, bad = rows(t); return [s for s in L if "for" not in s and "music" not in s], [s for s in L if "for" in s], next((s["music"] for s in L if "music" in s), ""), bad
def plan_of(t, f, r, k):
    """the plan as slots with their seconds in the film -> [{id, kind, from, to, note, and of a footage: a, b (seconds of the recording) or hold}]"""
    S = parts_of(t)[0]; out = []; clip = lambda s: {"clip": s["clip"], **({"start": s["start"]} if num(s.get("start")) else {})} if s.get("clip") else {}
    if k["told_by"] == "speech":
        at = 0.0
        for s in S: n = max(1, round((s["to"] - s["from"]) * FPS)) / FPS; out.append({"id": s["id"], "kind": s["kind"], "from": round(at, 3), "to": round(at + n, 3), "a": s["from"], "b": s["to"], "note": s.get("note", ""), **clip(s)}); at += n
        return out
    S = [s for s in S if "t" in s]
    for n, s in enumerate(S): q = {"id": s["id"], "kind": s["kind"], "from": round(float(s["t"]), 3), "to": round(float(S[n + 1]["t"]) if n + 1 < len(S) else f["seconds"], 3), "note": s.get("note", ""), **clip(s)}; out.append({**q, **({"hold": s["hold"]} if "hold" in s else {"a": s["from"], "b": s["to"]} if s["kind"] == "footage" else {})})
    return out
def film_second(S, at):
    """a second of the recording -> where it lies in the cut film, or None: it was left out"""
    s = next((s for s in S if s["a"] - .02 <= at < s["b"] + .02), None); return None if not s else round(s["from"] + min(max(0, at - s["a"]), s["to"] - s["from"]), 2)
def own_parts(t, S, k):
    """what each agent is responsible for, with the seconds of the film -> {seat: [{at, do, with}]}"""
    out = {}
    for x in parts_of(t)[1]:
        at = film_second(S, float(x["at"])) if k["told_by"] == "speech" else float(x["at"])
        if at is not None: out.setdefault(x["for"], []).append({"at": at, "do": str(x["do"]), **({"with": str(x["with"])} if x.get("with") else {})})
    return {s: sorted(L, key=lambda x: x["at"]) for s, L in out.items()}
def plan_faults(job, t):
    i, k = way(job); f, r = source(job); speech = k["told_by"] == "speech"; S, mine, music, bad = parts_of(t); film = any(p["seat"] == "animation" for p in k["pieces"]); long = f["seconds"] if speech else r["seconds"] if r else 0; clips = side_clips(job); bad = list(bad)
    if not S: return ["there is no line with a slot in it"] + bad
    ids = [s.get("id") for s in S]
    for n, s in enumerate(S):
        w = f"slot {s.get('id') or n + 1}"; own = clips.get(s.get("clip")) if s.get("clip") else None; end = own["seconds"] if own and not speech else long
        if not isinstance(s.get("id"), str) or not K.NAME.match(s["id"]): bad.append(f"{w}: id is two or three small words joined by _")
        elif ids.count(s["id"]) > 1: bad.append(f"{w}: this id stands twice")
        if s.get("kind") not in ("footage", "animation"): bad.append(f"{w}: kind is footage or animation"); continue
        if s.get("clip") and not own: bad.append(f"{w}: there is no clip '{s['clip']}'; there are: {', '.join(clips) or 'none'}"); continue
        if s["kind"] == "animation" and not film: bad.append(f"{w}: this kind of video has no animations")
        if s["kind"] == "footage" and not r and not speech and not own: bad.append(f"{w}: there is no recording")
        if s["kind"] == "animation" and len(str(s.get("note") or "").split()) < 4: bad.append(f"{w}: its note is all the agent Animation gets: say what must be seen")
        need = ("from", "to") if speech or s["kind"] == "footage" and "hold" not in s else ("hold",) if s["kind"] == "footage" else ()
        if not all(num(s.get(q)) and 0 <= s[q] <= end + .05 for q in need): bad.append(f"{w}: {' and '.join(need)} are seconds of {'the clip' if own and not speech else 'the recording'}, which is {end:.1f} s long"); continue
        if speech and s["to"] - s["from"] < .3: bad.append(f"{w}: shorter than 0.3 s")
        if not speech and not num(s.get("t")): bad.append(f"{w}: t is the second of the film it begins at")
    who = [s for s in seats_of(k) if s != "animation"]
    for n, x in enumerate(mine, 1):
        w = f"assignment {n} (for {x.get('for')})"
        if x.get("for") not in who: bad.append(f"{w}: for is one of {', '.join(who) or 'nobody'}; what Animation shows stands in the note of its slot"); continue
        if not num(x.get("at")) or not 0 <= x["at"] <= (long if speech else f["seconds"]) + .05: bad.append(f"{w}: at is the second it begins at"); continue
        if len(str(x.get("do") or "").split()) < 3: bad.append(f"{w}: do says what it is to do there")
    cards = (k.get("music") or {}).get("cards") or []
    if cards and music not in cards: bad.append(f"one line says which music: {{\"music\": \"<one of {', '.join(cards)}>\"}}")
    if bad: return bad[:14]
    if speech:
        T = "\n".join(f"| {s['from']} | {s['to']} | x |" for s in S); P = plan_of(t, f, r, k); return (Y.cut_faults(job, T) + [f"assignment for {x['for']} at {x['at']} s: this second of the recording is not in your film" for x in mine if film_second(P, x["at"]) is None])[:14]
    P = plan_of(t, f, r, k)
    if P[0]["from"] > .01: bad.append("the first slot begins at t 0")
    for q in P:
        n = q["to"] - q["from"]
        if n < .18: bad.append(f"slot {q['id']} stands {n:.2f} s: the next one begins too early, or after the end ({f['seconds']:.1f} s)")
        elif q["kind"] == "footage" and "a" in q and q["b"] >= q["a"] and not .45 <= (q["b"] - q["a"]) / n <= 2.05: bad.append(f"slot {q['id']} plays {q['b'] - q['a']:.1f} s of the recording in {n:.1f} s: between half and twice its speed is right; take {n * .8:.1f} to {n * 1.5:.1f} s, or hold one second of it")
    H = [(round(min(q["a"], q["b"]), 1), q["id"]) for q in P if "a" in q and q["b"] > q["a"] and not q.get("clip")]; bad += [f"{x[1]} and {y[1]} show the same moment of the recording" for n, x in enumerate(H) for y in H[n + 1:] if abs(x[0] - y[0]) < .2][:3]
    return bad[:14]
def plan_view(t):
    """how the owner reads the assignments: moment by moment, what is seen and who does what there"""
    S, mine, music, _ = parts_of(t); m = clock; out = []
    for s in S: at = s["t"] if num(s.get("t")) else s.get("from") if num(s.get("from")) else 0; out.append((float(at), 0, f"**{m(at)}**  {'Animation' if s.get('kind') == 'animation' else 'Footage'}" + (f", the clip {s['clip']}" if s.get("clip") else f", {m(s['from'])} to {m(s['to'])} of the recording" if num(s.get("from")) and num(s.get("to")) else f", {m(s['hold'])} of the recording, still" if num(s.get("hold")) else "") + f": {s.get('note') or str(s.get('id', '')).replace('_', ' ')}"))
    out += [(float(x["at"]), 1, f"- {m(x['at'])}  {SAY[x['for']][0] if x['for'] in SAY else x['for']}: {x.get('do', '')}" + (f" ({x['with']})" if x.get("with") else "")) for x in mine if num(x.get("at"))]
    if music: import flow_tools_short as T; out.append((1e9, 2, "**Music**  " + str((T.cards("music").get(music) or {}).get("what") or music)))
    return "\n".join(x for _, _, x in sorted(out)) if out else t
def log_view(t):
    """how the owner reads a change log: when, why, and what is in it, without the form code needs"""
    out = []
    def of(o): return [y for x in (o.values() if isinstance(o, dict) else o) for y in of(x)] if isinstance(o, (dict, list)) else [o] if isinstance(o, str) and o and o[0] != "#" and o not in ("none", "in", "out") else []
    for l in t.split("\n"):
        q = re.match(r"- frames (\d+) to (\d+) \(([\d.]+) to ([\d.]+) s\), (.*?): \S+ \((\w+)\); filled with (\{.*?\})((?:; (?:MISSING|found: [^:]+): [^;]*)*)(?:; why: (.*))?$", l)
        if not q: l.startswith("The film is ") or out.append(l); continue
        try: w = ", ".join(dict.fromkeys(of(json.loads(q[7]))))[:160]
        except ValueError: w = ""
        out.append(f"- {clock(q[3])} to {clock(q[4])}  {q[9] or q[6].replace('_', ' ')}" + (f" ({w})" if w else "") + (" · a picture is missing" if "MISSING" in q[8] else "") + f" · frames {q[1]} to {q[2]}, {q[5]}")
    return "\n".join(out).strip() or t
def words_in(f, a, b): return " ".join(w for w, x, _ in f["words"] if a - .05 <= x < b - .05)
def slots_told(f, S=None): return "\n".join(f"- {s['id']} | {s['kind']} | {s['from']:.2f} to {s['to']:.2f} s | {s['note']} | said: \"{words_in(f, s['from'], s['to'])}\"" for s in (f["slots"] if S is None else S))
def black(f, w, h): from PIL import Image; Image.new("RGB", (w, h)).save(f, quality=60)
def cut(job, t):
    """the recording cut to the plan, by code -> the film as data. The same plan of the same footage is not cut again"""
    i, k = way(job); f, r = source(job); d = Y.home(job); S = plan_of(t, f, r, k); W, H = K.SIZE[k["shape"]]; clips = side_clips(job); geo = [{x: s.get(x) for x in ("id", "kind", "from", "to", "a", "b", "hold", "clip", "start")} for s in S]; src = r["file"] if r else f.get("video") or ""
    mark = hashlib.sha1(json.dumps([geo, src, {n: c["file"] for n, c in clips.items()}, f["words"], k["shape"]]).encode()).hexdigest()[:10]; old = safe.read_json(os.path.join(d, "film.json"), {}) or {}; more = {"slots": S, "windows": k["windows"], "for": own_parts(t, S, k), "music": parts_of(t)[2]}
    if old.get("mark") == mark and (not old.get("footage") or os.path.isdir(os.path.join(d, "base")) or os.path.isdir(os.path.join(d, old["footage"])) or os.path.isfile(os.path.join(d, "base.mp4"))): return Y.keep(job, {**old, **more}, time.time())
    name = lambda to: lambda x: os.path.join(to, f"f{x + 1:05d}.jpg")
    def lay(s, w, h, n, to):
            own = clips.get(s.get("clip")); file, long = (own["file"], own["seconds"]) if own else (r and r["file"], r and r["seconds"]); a, b = round(s["from"] * FPS), min(n, round(s["to"] * FPS)); q = b - a; tmp = os.path.join(d, "cutting", s["id"]); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp); fit = f"scale={w}:{h}" if not own else f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"; x, y = sorted((s["a"], s["b"])) if "a" in s else (0, 0)
            if own and k["told_by"] == "speech": x = min(float(s.get("start") or 0), max(0, long - .3)); y = min(long, x + s["to"] - s["from"])
            if s["kind"] == "animation": black(os.path.join(tmp, "00001.jpg"), 64, 64)
            elif "hold" in s: Y.ff("-ss", min(s["hold"], long - .1), "-i", file, "-frames:v", 1, "-vf", fit, "-q:v", 2, os.path.join(tmp, "%05d.jpg"), what="cutting the recording")
            else: Y.ff("-ss", f"{x:.3f}", "-t", f"{max(.05, y - x) + .2:.3f}", "-i", file, "-vf", f"setpts=(PTS-STARTPTS)*{q / FPS / max(.05, y - x):.5f},fps={FPS},{fit}", "-frames:v", q, "-q:v", 2, "-threads", 4, os.path.join(tmp, "%05d.jpg"), what="cutting the recording")
            P = sorted(glob.glob(os.path.join(glob.escape(tmp), "*.jpg")))
            if not P: raise Broke(f"nothing could be cut for the slot {s['id']}")
            if "a" in s and s["a"] > s["b"]: P.reverse()
            for x in range(q): shutil.copyfile(P[min(x, len(P) - 1)], name(to)(a + x))
            shutil.rmtree(tmp, ignore_errors=True)
    os.path.isfile(os.path.join(d, "base.mp4")) and os.remove(os.path.join(d, "base.mp4"))
    if k["told_by"] == "speech":
        g = Y.cut_film(job, d, f, [(s["a"], s["b"]) for s in S]); C = [s for s in S if s.get("clip") and s["kind"] == "footage"]
        if C:
            with safe.heavy("laying your clips", sort="cut"): [lay(s, g["w"], g["h"], g["n"], os.path.join(d, g["footage"])) for s in C]
    elif not r and not clips: g = {**f, "footage": "", "w": W, "h": H}
    else:
        a, b = (r["w"], r["h"]) if r else (W, H); z = min(1, 1920 / max(a, b)); w, h = round(a * z / 2) * 2, round(b * z / 2) * 2; n = round(f["seconds"] * FPS); to = os.path.join(d, "base"); shutil.rmtree(to, ignore_errors=True); os.makedirs(to); job.tell("Cuts the recording")
        with safe.heavy("cutting the recording", sort="cut"), concurrent.futures.ThreadPoolExecutor(3) as X: list(X.map(lambda s: lay(s, w, h, n, to), S))
        g = {**f, "w": w, "h": h, "n": n, "footage": "base", "faces": []}
        if k["person"]: Y.ff("-framerate", FPS, "-i", os.path.join(to, "f%05d.jpg"), "-vf", f"scale={w}:{h}", "-c:v", "libx264", "-crf", 14, "-preset", "veryfast", "-pix_fmt", "yuv420p", "-threads", 6, os.path.join(d, "cut.mp4"), what="joining the cut"); g["video"] = "cut.mp4"
    return Y.keep(job, {**empty(k, g["seconds"]), **g, "W": W, "H": H, "person": "", "cut": [], "views": {}, "calls": [], "pictures": {}, "clips": {}, "src": src, "mark": mark, **more}, time.time())
def planned(job, out, maker):
    """the Allocator has written: code cuts the recording to it and films it with the voice. Animations are still blank"""
    i, k = way(job); t = (out.get("assignments") or job.earlier("assignments") or {"text": ""})["text"]
    if not t: return out
    unpack(Y.home(job)); g = cut(job, t); d = Y.home(job); job.tell("Shows the cut"); film = so_far(job, d, g, k, i, [], "cut"); return {**out, "assignments": content(t, [film], {"film": g})}
def ready_person(job, maker, d, f, k):
    """the cut belongs to the Assignments with the person cut out: done once, when the first agent that needs it begins (not before his yes: a changed cut would do it again)"""
    if not (k["person"] and f["footage"]): return f
    with LOCKS.setdefault(d, threading.Lock()):
        now = safe.read_json(os.path.join(d, "film.json"), {}) or {}
        if now.get("mark") == f["mark"] and now.get("person") and os.path.isdir(os.path.join(d, now["person"])): return {**f, "person": now["person"], "cut": now["cut"]}
        q = types_job(job, f); Y.person(q, maker); now = safe.read_json(os.path.join(d, "film.json")); off = {n for s in f["slots"] if s.get("clip") or s["kind"] == "animation" for n in range(round(s["from"] * FPS) + 1, round(s["to"] * FPS) + 1)}
        g = {**f, "person": now["person"], "cut": [n for n in now["cut"] if n not in off]}; Y.keep(job, g, f.get("state") or time.time()); return g
LOCKS = {}
def types_job(job, f):
    """the same step, reading this film and nothing else"""
    class J:
        used = {"it": 1}; gives = ["it"]
        def __getattr__(s, n): return getattr(job, n)
        def read(s, x): return content("", [], {"film": f})
    j = J(); j.run = type("R", (), {"Q": {"it": {"kind": "text", "type": "made"}}, "name": job.run.name, "d": job.run.d})(); return j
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
def missing(p, o):
    """the pictures a filled piece asks for and does not have -> [need]"""
    out = []
    def go(S, v):
        for n, s in S.items():
            if s["is"] == "picture" and isinstance(v.get(n), dict): out.append(v[n])
            if s["is"] == "rows": [go(s["of"], q) for q in v.get(n) or [] if isinstance(q, dict)]
    go(p["slots"], o); return out
def whole(p, o, find):
    """a filled piece with what was found in the place of what was missing. find(need) -> a material's name or None -> the filling, or None: without its picture it is nothing. A whole picture (Animation) goes on without"""
    o = copy.deepcopy(o); lost = []
    def go(S, v):
        for n, s in S.items():
            if s["is"] == "picture" and isinstance(v.get(n), dict):
                x = find(v[n])
                if x: v[n] = x
                else: v.pop(n); lost.append(n)
            if s["is"] == "rows" and isinstance(v.get(n), list):
                R = []
                for q in v[n]: m = len(lost); go(s["of"], q); (len(lost) == m or all(z.get("can_miss") for z in s["of"].values() if z["is"] == "picture")) and R.append(q)
                v[n] = R
    go(p["slots"], o); return o if not lost or p["seat"] == "animation" else None
def together(job, d, f, k, which, trying=None):
    """the film with what these seats laid, and with what code lays in every film of this kind. trying: this seat looks at its own work, so a plain card stands for each picture the Finder was not asked for yet"""
    import finds
    g = {**f, "calls": [], "views": {}, "pictures": {}, "clips": {}}; P = {p["name"]: p for p in k["pieces"]}; have = materials(job); sub = kept(d, "words").get("words") if "words" in which else {}; found = finds.found_here(project_of(job), d, have)
    for p in k["pieces"]:
        if p["seat"] == "code" and (p["name"] != "captions" or "words" in which): g["calls"].append(call(p, p["name"], 0, f["seconds"], {"lines": caption_lines(f["words"], k["captions"], sub)} if p["name"] == "captions" else p["example"]))
    def card(n): f_ = os.path.join(d, "card.png"); from PIL import Image; os.path.isfile(f_) or Image.new("RGB", (960, 640), (122, 126, 134)).save(f_); g["pictures"]["(missing)"] = uri(f_); return "(missing)"
    for s in which:
        q = kept(d, s); g["views"].update({a: b for a, b in (q.get("views") or {}).items() if a in {x["id"] for x in f["slots"]}})
        for c in q.get("calls") or []:
            p = P.get(c["piece"]); o = p and whole(p, c["o"], lambda n: found(n) or (card(n) if s == trying and finds.open_(d, n) else None))
            if o is not None and p: g["calls"].append(call(p, c["id"], c["from"], min(c["to"], f["seconds"]), o)); bring(job, d, g, [x for x in used_pictures(p, o) if x != "(missing)"], have)
    g["calls"] = [c for c in g["calls"] if c["id"] != "captions" or c["o"]["lines"]]; return g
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
        if seat == "words" and "piece" not in o:
            if "word" in o: out["words"]["is"][str(o["word"])] = str(o.get("is", "")) if isinstance(o["word"], int) and 0 <= o["word"] < len(f["words"]) else bad.append(f"{w}: there is no word {o['word']}")
            elif isinstance(o.get("strong"), list): out["words"]["strong"] += [x for x in o["strong"] if isinstance(x, int)]
            elif isinstance(o.get("hide"), list) and len(o["hide"]) == 2 and all(map(num, o["hide"])): out["words"]["hide"].append(o["hide"])
            else: bad.append(f"{w}: not one of the forms")
            continue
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
        ids.add(i); wrong = K.filled_faults(f"{w} ({p['name']})", p["slots"], o, have); bad += wrong
        if not wrong: c = {"id": i, "piece": p["name"], "from": round(a, 3), "to": round(min(b, end), 3), "o": o, "why": why}; out["calls"].append(c); out["needs"] += [{"need": str(x["need"])[:200], "kind": "clip" if x.get("kind") == "clip" else "picture", "from": c["from"], "to": c["to"], "why": why, "piece": p["name"], "id": i} for x in missing(p, o)]
    if len(out["needs"]) > 12: bad.append(f"{len(out['needs'])} pictures are missing; twelve is the most: keep the ones that matter")
    if not R and not re.search(r"\bNOTHING\b", t): bad.append("there is no line in the answer (nothing needed at all: answer NOTHING)")
    if seat == "animation": bad += [f"the slot {s} is still empty" for s in S if S[s]["kind"] == "animation" and s not in ids]
    return out, bad[:14]
def merged(old, new):
    """the lines of before with the changed ones of an answer in their place: who corrects one thing writes one line, and nothing else can change by the way"""
    def key(o): return ("it", o.get("slot") or o.get("id") or f"{o['piece']} {o.get('from')}") if "piece" in o else ("view", o.get("slot")) if "view" in o else ("word", o["word"]) if "word" in o else ("strong",) if "strong" in o else ("hide",) if "hide" in o else ("it", o.get("slot") or o.get("id"))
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
def logs(seat, own, M, f, k, found=None):
    """the change log, by code -> (short, for the agents after it: what stands where; whole, for the reviewer: also how it is filled and why). Every line: at which frames, which seconds, which place of the picture"""
    A = {}; P = {p["name"]: p for p in k["pieces"]}; n = lambda t: round(t * FPS); found = found or (lambda x: None)
    for t in sorted(M):
        for x in M[t]:
            if x["seat"] == seat: q = A.setdefault(x["id"], dict(x)); q.update(x0=min(q["x0"], x["x0"]), y0=min(q["y0"], x["y0"]), x1=max(q["x1"], x["x1"]), y1=max(q["y1"], x["y1"]))
    where = lambda i: f"x {max(0, A[i]['x0'])} to {min(f['W'], A[i]['x1'])}, y {max(0, A[i]['y0'])} to {min(f['H'], A[i]['y1'])}" if i in A else "nowhere to be seen"; C = sorted((c for c in own.get("calls") or [] if c["piece"] not in P or whole(P[c["piece"]], c["o"], found) is not None), key=lambda c: c["from"]); short = [f"- frames {n(c['from'])} to {n(c['to'])} ({c['from']:.2f} to {c['to']:.2f} s), {where(c['id'])}: {c['id']} ({c['piece']})" for c in C]
    lack = lambda c: "".join(f"; MISSING: {x['need']}" for x in (missing(P[c["piece"]], c["o"]) if c["piece"] in P else []) if not found(x))
    long = [x + "; filled with " + json.dumps(whole(P[c["piece"]], c["o"], found) if c["piece"] in P else c["o"], ensure_ascii=False) + lack(c) + (f"; why: {c['why']}" if c.get("why") else "") for x, c in zip(short, C)]; S = {s["id"]: s for s in f["slots"]}
    long += [f"- frames {n(S[s]['from'])} to {n(S[s]['to'])}, camera in {s}: " + ", ".join(f"at {q[0]:g} of it ({q[1]:g}, {q[2]:g}) x{q[3]:g}" for q in v) for s, v in (own.get("views") or {}).items() if s in S]; w = own.get("words") or {}
    long += [f"- word {a} is written \"{b}\"" for a, b in (w.get("is") or {}).items()] + ([f"- strong words: {', '.join(map(str, w['strong']))}"] if w.get("strong") else []) + [f"- no subtitles from {a} to {b} s" for a, b in w.get("hide") or []]
    head = f"The film is {f['W']} x {f['H']} points, {FPS} frames a second.\n"; return head + ("\n".join(short) or "It laid nothing."), head + ("\n".join(long) or "It laid nothing.")
def grid(f): return sorted({round(n * .5 + .25, 2) for n in range(int(f["seconds"] * 2))})
def own_mark(f, seat, i):
    """what a maker's work stands on: its own part of the Assignments. As long as this is the same, its work stands and is not paid again"""
    S = [s for s in f["slots"] if s["kind"] == ("animation" if seat == "animation" else "footage")] if seat in FIRST else [[s["from"], s["to"]] for s in f["slots"]] if not (f.get("for") or {}).get(seat) else []; return hashlib.sha1(json.dumps([S, (f.get("for") or {}).get(seat), f["words"], i], sort_keys=True).encode()).hexdigest()
def done_now(d, f, i, A): return [s for s in MAKERS if s in A and (q := kept(d, s)).get("mark") == own_mark(f, s, i) and not q.get("trying")]      # whose work is in the video at this moment
ONLY = "Answer only with the lines that change or are new; a line with the same slot or id takes the place of the old one, {\"drop\": \"<its id>\"} takes one away. Every other line stays as it is; do not write it again."
def lay(job, maker):
    import finds, flow_work as FW
    seat = job.agent["id"]; i, k = way(job); d, f = Y.home(job), Y.film_of(job); unpack(d); before = [s for s in MAKERS if s != seat and f"{s}_log" in job.used]; have = materials(job); own = kept(d, seat); P = [p for p in k["pieces"] if p["seat"] == seat]; turns = [s["from"] for s in f["slots"][1:]]; os.makedirs(os.path.join(d, "calls"), exist_ok=True); file = os.path.join(d, "calls", seat + ".json")
    if any(p.get("behind") for p in P): f = ready_person(job, maker, d, f, k)
    mark = own_mark(f, seat, i); mine = (f.get("for") or {}).get(seat) or []; needy = any(K.picture_slots(p["slots"]) for p in P); kit_ = {p["name"]: p for p in P}; heard, came, base = dict(own.get("heard") or {}), set(), own.get("calls") or []      # heard: what it was told of its needs. came: what lies there because the Finder brought it
    def new(o): form = lambda c: json.dumps([c["piece"], c["from"], c["to"], c["o"]], sort_keys=True); was = {form(c) for c in base}; return [c for c in o.get("calls") or [] if form(c) not in was]
    def pictures(o, S):
        """under the film of its change: a still of each thing that is new in it, the changed ones alone after a note"""
        at = sorted({min(T, key=lambda t: abs(t - (c["from"] + c["to"]) / 2)) for c in [*new(o), *(c for c in o.get("calls") or [] if c["id"] in came)] if (T := [t for t in S if c["from"] - .05 <= t <= c["to"] + .05])}); up = f["H"] > f["W"]; per, cols, w = (16, 4, 300) if up else (15, 3, 420); return [Y.sheet(d, [(S[t], clock(t)) for t in at[q:q + per]], min(cols, len(at) - q), w, f"{seat} seen {time.time_ns() // 10 ** 6} {q // per + 1}") for q in range(0, len(at), per)]
    def give(o, M, said, S=None):
        short, long = logs(seat, o, M, f, k, finds.found_here(project_of(job), d, have)); see = pictures(o, S) if S else [x for x in own.get("seen") or [] if os.path.isfile(x)]; S and safe.write_json(file, {**(safe.read_json(file) or {}), "seen": see}); of = hashlib.sha1(json.dumps(o, sort_keys=True).encode()).hexdigest()[:12]; job.tell("Shows its change"); film = so_far(job, d, f, k, i, [*(s for s in done_now(d, f, i, job.run.A) if s != seat), seat], seat)
        return {f"{seat}_change": content(said, [film, *see], {"seat": seat, "of": of}), f"{seat}_log": content(long, [], {"seat": seat, "of": of, "short": short, **({"needs": o["needs"]} if o.get("needs") else {})}), "said": said}
    if seat == "animation" and not any(s["kind"] == "animation" for s in f["slots"]) or seat in ("side", "effects") and not mine and not (seat == "effects" and f["footage"]) and not (job.notes or job.problems) or seat == "words" and not mine and not k["captions"].get("on") and not (job.notes or job.problems): safe.write_json(file, {"mark": mark}); return give({}, {}, "not needed")
    def tried(o, what, stills=True, of=None):
        safe.write_json(file, {**o, "mark": mark, "trying": True, "heard": heard}); g = together(job, d, f, k, [*before, seat], seat); page = stage(d, g, codes(job, i, g), f"try {seat}"); S, said, M = seen(d, g, page, looks(new(o) if of is None else of, f, {s: v for s, v in o["views"].items() if v != (own.get("views") or {}).get(s)}) if stills else [], f"{seat} {what}", grid(f)); return [f"the page said: {x[:300]}" for x in said][:6] + faults(g, M, seat, turns), S, M
    said_to = hashlib.sha1(json.dumps([[x.get("id") for x in job.notes], job.problems], sort_keys=True, default=str).encode()).hexdigest(); asked = own.get("mark") == mark and own.get("asked") == said_to and any(x.get("what") == "question" for x in job.answers)      # its lines stand, and he has answered whether the Finder may look
    bad, best, w = [], None, None
    if asked or own.get("mark") == mark and not job.notes and not job.problems and not job.again:
        bad, _, M = tried(own, "again", False)
        if asked or not bad: best = ({x: v for x, v in own.items() if x not in ("trying", "asked")}, bad, M, {})
    W = k["windows"][-1]; system = (job.agent["instructions"].strip() or "Do your work as well as you can.") + "\n\n---\n" + text_of("maker.md") + "\n\n" + text_of(seat + ".md") + ("\n\n" + text_of("need.md") if needy else ""); text = [f"THE FILM is {f['seconds']:.2f} s long, {f['W']} x {f['H']} points. The picture stands in it at x {round(W['x'] * f['W'])} to {round((W['x'] + W['w']) * f['W'])}, y {round(W['y'] * f['H'])} to {round((W['y'] + W['h']) * f['H'])}."]
    under = lambda at: next((s["id"] for s in f["slots"] if s["from"] - .01 <= at < s["to"]), "the end"); seen_ = [s for s in f["slots"] if s["kind"] == ("animation" if seat == "animation" else "footage")] if seat in FIRST else f["slots"]
    text.append("YOUR PART OF THE ASSIGNMENTS\n" + "\n\n".join(x for x in (("Your slots (id | kind | seconds | what is seen | what is said)\n" + slots_told(f, seen_) if seat in FIRST else ""), ("What you are responsible for (the second at which it begins: what to do)\n" + "\n".join(f"- {x['at']:.2f} s, over {under(x['at'])}: {x['do']}" + (f" | with: {x['with']}" if x.get("with") else "") for x in mine)) if mine else "Beside your slots nothing is asked of you." if seat in FIRST else "Nothing is asked of you beside the running subtitles." if seat == "words" else "Nothing is asked of you.") if x))
    if seat not in FIRST: text.append("WHAT LIES UNDER IT (id | kind | seconds | what is seen | what is said)\n" + slots_told(f, f["slots"] if seat == "words" else [s for s in f["slots"] if any(s["from"] - 1 <= x["at"] < s["to"] + 1 for x in mine)] or f["slots"]))
    text.append("EVERY WORD WITH ITS SECOND" + (" (before it: its number)\n" + " ".join(f"{n}:{w}[{a:.2f}]" for n, (w, a, _) in enumerate(f["words"])) if seat == "words" else "\n" + " ".join(f"{w}[{a:.2f}]" for w, a, _ in f["words"])))
    if seat == "words" and k["captions"].get("on"): text.append("THE SUBTITLES AS CODE LAYS THEM\n" + "\n".join(f"{l['from']:.2f}: " + " ".join(w[0] for w in l["words"]) for l in caption_lines(f["words"], k["captions"])))
    text += [f"{job.run.Q[x]['name'].upper()} (it lies there already)\n" + ((c := job.read(x)).get("data") or {}).get("short", c["text"]) for x in job.used if x.endswith("_log")]; text.append("YOUR KIT\n" + ("\n".join(map(K.told, P)) or "no pieces"))
    if needy: text.append("WHAT LIES IN THE PROJECT'S MATERIALS (their names; the picture shows them)\n" + ("\n".join(f"- {n}{' (a clip)' if not x.lower().endswith(Y.PICTURE) else ''}" for n, x in have.items()) or "nothing yet"))
    note = lambda x: "- " + (f"at {x['at']} s: " if x.get("at") is not None else "") + str(x.get("text") or x.get("problem")) + (f" What to do: {x['fix']}" if x.get("fix") else "")
    if own.get("answer"): text.append("WHAT YOU LAID BEFORE\n" + own["answer"])
    if needy and (w_ := finds.told(d, project_of(job), own.get("needs") or [])): text.append("WHAT THE FINDER SENT YOU BEFORE (it lies where your line stands. To have it elsewhere or smaller, write the line again with the need word for word)\n" + w_)
    if job.problems: text.append("THE WORKFLOW REVIEWER SENDS THIS BACK\n" + "\n".join(map(note, job.problems)))
    text += FW.standing(job)
    if job.notes: text.append("THE USER'S NOTE\n" + "\n".join(map(note, job.notes)))
    if bad: text.append("CODE FOUND IN IT NOW\n- " + "\n- ".join(bad))
    mend = bool(own.get("answer") and (job.problems or job.notes or bad))
    pics = lambda: [safe_bytes(x) for x in [*(mids(d, f) if seat != "animation" else []), *K.pictures(project_of(job), i, seat), *(shown(job, d, have) if needy and have else [])]]
    def ask(t, P_=()):
        """one talk with the maker: it opens with everything it has to know"""
        nonlocal w
        if w: return maker.talk(job, w, t, P_)
        w = maker.plain(job, job.agent["model"], system, seat, "mend" if own.get("answer") else "first", job.agent.get("effort") or "medium"); return maker.talk(job, w, "\n\n".join([*text, t]), [*pics(), *P_])
    def worked(a):
        """its lines: code lays them, looks, shows them, until they are right -> (filled, what is still wrong, measured, stills) or None"""
        nonlocal bad
        best = None; looked = False
        for n in range(LOOKS + 1):
            o, bad = taken(seat, a, f, k, have); o["answer"] = "\n".join(l for l in a.splitlines() if l.strip().startswith("{")); S, M = {}, {}; form = bool(bad)
            if not bad: job.tell("Code lays it"); bad, S, M = tried(o, f"try {n + 1}")
            if not form and (best is None or len(bad) <= len(best[1])): best = (o, bad, M, S)
            if n == LOOKS or not bad and n and looked: break
            L = [(S[t], f"{t:.1f} s") for t in S]; show = [B.jpg(d, board(L[q:q + 12]), seat) for q in range(0, len(L), 12)]; looked = not bad
            if not bad and not L: break
            t = ask(("Code found:\n- " + "\n- ".join(bad) + ("\nThe stills show it." if show else "") + "\n\nPut it right. " + ONLY if bad else "It lies there, and code finds nothing wrong. These are stills of it. Look as a viewer would: is it what the moment needs, does it lie right, is something too much? If it is right, answer only: KEEP. Else: " + ONLY), show)
            if not bad and re.fullmatch(r"\W*KEEP\W*", t.strip()): break
            a = merged(a if rows(a)[0] else "", t) or t
        return best
    try:
        if best is None: t = ask("YOUR JOB NOW: " + ("put this right. " + ONLY if mend else "your whole part of the film. Answer with your lines and nothing else.")); best = worked(merged(own["answer"] if mend else "", t) or t)
        if not best: raise Broke("its answer could not be used: " + "; ".join(bad)[:300])
        for n in range(2):                                                     # what it lacks: it sends the Finder, gets the files, and lays them itself. Once more when it then wants something else
            o, _, M, S = best
            if not o.get("needs"): break
            if (z := finds.fetch(job, maker, o["needs"])): safe.write_json(file, {**o, "mark": mark, "trying": True, "asked": said_to, "heard": heard}); return z
            have = materials(job); now = finds.heard(d, project_of(job), o["needs"]); news = {q for q, v in now.items() if heard.get(q) != v}; heard = now
            if not news: break
            here = [c for c in o["calls"] if c["piece"] in kit_ and any(finds.key(x) in news for x in missing(kit_[c["piece"]], c["o"]))]; came |= {c["id"] for c in here}; job.tell("Lays what the Finder sent"); bad, S2, M = tried(o, f"sent {n + 1}", of=here); S = {**{t: x for t, x in S.items() if not any(c["from"] - .1 <= t <= c["to"] + .1 for c in here)}, **S2}; best = (o, bad, M, S)
            if finds.his(d, news) and not bad: break                           # he chose the file himself, or wants none: nothing to judge
            L = [(S2[t], f"{t:.1f} s") for t in S2]; t = ask("THE FINDER IS BACK\n" + finds.told(d, project_of(job), [x for x in o["needs"] if finds.key(x) in news]) + ("\nCode found:\n- " + "\n- ".join(bad) if bad else "") + "\n\n" + text_of("sent.md"), [B.jpg(d, board(L[q:q + 12]), seat) for q in range(0, len(L), 12)])
            if re.fullmatch(r"\W*KEEP\W*", t.strip()): break
            base = o.get("calls") or []; more_ = worked(merged(o["answer"], t) or t); best = (*more_[:3], {**S, **more_[3]}) if more_ else best
    finally: w and w.close()
    o = best[0]; safe.write_json(file, {**{x: v for x, v in o.items() if x not in ("trying", "asked")}, "mark": mark, "heard": heard}); finds.wants(d, seat, o.get("needs") or []); return give(o, best[2], f"{len(o.get('calls') or [])} laid" + (f"; the Finder brought {q_} of {len(o['needs'])}" if o.get("needs") and (q_ := finds.brought(d, project_of(job), o["needs"])) is not None else ""), best[3])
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

# ---------- the video as it stands: what he sees while it is made ----------
SMALL, SMALL_FPS = .5, 15                                                      # half as large and every second picture: there in seconds, not in minutes
def sounded(job, d, f, k, g, quiet, last):
    """voice, music and the sounds of the pieces under a silent film -> what was laid"""
    import flow_tools_short as T
    if not f["sound"]: shutil.copyfile(quiet, last); return []
    S = {p["name"]: p["sound"] for p in k["pieces"] if p["sound"]}; mus = music_for(k, f, job.run.name)
    return T.with_sound(job, quiet, last, os.path.join(d, f["sound"]), {"card": mus} if mus else {}, [{"do": "sound", "card": S[c["piece"]], "at": round(c["from"] * FPS) + 1, "exact": 14, "for": min(3, c["to"] - c["from"] + .5)} for c in g["calls"] if c["piece"] in S and c["seat"] != "code"], f["seconds"], {**T.LOOK, "music_under": (k.get("music") or {}).get("under", 20)})
def so_far(job, d, f, k, i, which, name):
    """the video with the changes of these seats, small, with its sound -> the film. What nobody has made yet stays blank. Only the ten seconds a change touches are filmed anew"""
    unpack(d); g = together(job, d, f, k, which); C = codes(job, i, g); page = stage(d, g, C, f"so far {name}"); n = f["n"]; q, parts = os.path.join(d, "so far"), os.path.join(d, "so far", "parts"); os.makedirs(parts, exist_ok=True)
    X_ = [(x, min(n, x + PART), os.path.join(parts, f"{part_mark(g, C, x / FPS, min(n, x + PART) / FPS)}.mp4")) for x in range(0, n, PART)]; todo = [x for x in X_ if not os.path.isfile(x[2])]
    def part(x):
        a, b, to = x; job.check(); tmp = to + f" {name}"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp); T = range(a, b, FPS // SMALL_FPS)
        try:
            B.camera(d, page, [{"t": round(t / FPS, 5), "file": os.path.join(tmp, f"p{m + 1:04d}.jpg")} for m, t in enumerate(T)], w=f["W"], h=f["H"], scale=SMALL, moves=True)
            Y.ff("-framerate", SMALL_FPS, "-i", os.path.join(tmp, "p%04d.jpg"), "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-crf", 24, "-preset", "veryfast", "-r", SMALL_FPS, "-threads", 3, tmp + ".mp4", what="joining a part of the preview"); os.replace(tmp + ".mp4", to)
        except B.No as e: raise Broke(f"the preview could not be filmed: {str(e)[:300]}")
        finally: shutil.rmtree(tmp, ignore_errors=True)
    if todo:
        with safe.heavy("showing the video so far", sort="stills"), concurrent.futures.ThreadPoolExecutor(max(1, min(8, (os.cpu_count() or 4) // 2))) as X: list(X.map(part, todo))
    v = 1 + max([int(m[1]) for x in os.listdir(q) if (m := re.search(r" (\d+)\.mp4$", x))] or [0]); names = os.path.join(q, f"{name}.txt"); quiet, last = os.path.join(q, f"{name} silent.mp4"), os.path.join(q, f"{name} {v}.mp4"); safe.write_text(names, "".join(f"file 'parts/{os.path.basename(z)}'\n" for _, _, z in X_))
    Y.ff("-f", "concat", "-safe", 0, "-i", names, "-c", "copy", "-movflags", "+faststart", quiet, what="joining the preview"); sounded(job, d, f, k, g, quiet, last); os.remove(quiet); os.remove(names); shutil.rmtree(os.path.dirname(page), ignore_errors=True); return last

# ---------- after the makers ----------
def makers(job): return [s for s in MAKERS if s in job.run.A]
def crowd(g, f, k):
    """what code counts for the reviewer: where more stands beside the picture than a viewer can take in, and where too much changes at once"""
    L = [c for c in g["calls"] if c["seat"] in ("effects", "side", "words") and c["id"] != "captions"]; out = []; one = lambda c: f"{c['seat']}: {c['id']}"
    def stretches(T, say):
        run = []
        for t in T:
            if run and t - run[-1] > .75: out.append(say(run[0], run[-1])); run = []
            run.append(t)
        if run: out.append(say(run[0], run[-1]))
    on = lambda t: [c for c in L if c["from"] <= t < c["to"]]; stretches([t for t in grid(f) if len(on(t)) > 2], lambda a, b: f"{a:.1f} to {b:.1f} s: {len(on(a))} things stand beside the picture at once: " + ", ".join(map(one, on(a))))
    side = sorted((c for c in L if c["seat"] == "side"), key=lambda c: c["from"]); m = lambda t: [c for c in side if t <= c["from"] < t + 6]; last = -9
    for c in side:
        if len(m(c["from"])) > 3 and c["from"] - last > 6: last = c["from"]; out.append(f"{last:.1f} to {last + 6:.1f} s: {len(m(last))} side things begin within 6 seconds: " + ", ".join(x["id"] for x in m(last)))
    cuts = [s["from"] for s in g["slots"][1:]]; last = -9
    for t in cuts:
        n = sum(t <= x < t + 2 for x in cuts); c = [x for x in L if t <= x["from"] < t + 2]
        if n >= 4 and len(c) >= 2 and t - last > 2: last = t; out.append(f"{t:.1f} to {t + 2:.1f} s: {n} new pictures and {len(c)} new things within 2 seconds: " + ", ".join(map(one, c)))
    return out[:12]
def fit(job):
    """what code finds when everything lies together: for the workflow reviewer, before it reads the logs"""
    i, k = way(job); d = Y.home(job); unpack(d); f = safe.read_json(os.path.join(d, "film.json")); g = together(job, d, f, k, makers(job)); page = stage(d, g, codes(job, i, g), "page"); _, said, M = seen(d, g, page, [], "fit", grid(f)); bad = [f"the page said: {x[:200]}" for x in said][:8] + faults(g, M, None, [s["from"] for s in f["slots"][1:]]); L = [c for c in g["calls"] if c["id"] == "captions"]
    cap = [x for m in M.values() for x in m if x["id"] == "captions"]; return "WHAT CODE COUNTED (it laid all of it together and looked every half second)\nOn each other:\n" + ("\n".join("- " + x for x in bad) or "- nothing lies on anything else, nothing sticks out") + "\nToo much at once:\n" + ("\n".join("- " + x for x in crowd(g, f, k)) or "- nowhere") + (f"\nThe subtitles stand at x {min(x['x0'] for x in cap)} to {max(x['x1'] for x in cap)}, y {min(x['y0'] for x in cap)} to {max(x['y1'] for x in cap)}." if L and cap else "\nThis video has no running subtitles.") + "\nFrames and seconds in all logs are those of the film. WHO IS WHO: " + "; ".join(f"{s} = {n}" for s, n in names_of(k).items())
def music_for(k, f, name):
    """the music the Allocator chose; a video from before he did gets one by its name"""
    C = (k.get("music") or {}).get("cards") or []; return f.get("music") if f.get("music") in C else C[int(hashlib.sha1(name.encode()).hexdigest(), 16) % len(C)] if C else ""
PART = 300                                                                      # pictures: the film is made in parts of ten seconds
def part_mark(g, C, a, b):
    """what the pictures from a to b hang on: the same mark = the same pictures, so a correction films only the parts it touches"""
    lies = lambda x, y: x < b + .1 and y > a - .1; calls = [{**c, "o": {**c["o"], "lines": [l for l in c["o"]["lines"] if lies(l["from"], l["to"])]} if c["id"] == "captions" else c["o"]} for c in g["calls"] if lies(c["from"], c["to"])]; S = [{z: s.get(z) for z in ("id", "kind", "from", "to", "a", "b", "hold", "clip", "start")} for s in g["slots"] if lies(s["from"], s["to"])]; used = {c["piece"] for c in calls}
    return hashlib.sha1(json.dumps([a, b, g.get("src"), g["footage"], g["windows"], S, {s["id"]: g["views"].get(s["id"]) for s in S}, calls, [w for w in g["words"] if lies(w[1], w[2])], {n: z for n, z in C.items() if n in used or n == "world"}, [z for z in [*g["pictures"].items(), *g["clips"].items()] if json.dumps(z[0]) in json.dumps(calls)], g.get("faces"), g.get("cut"), g.get("person"), text_of("stage.js")], sort_keys=True, default=str).encode()).hexdigest()[:16]
def stills_of(d, film, seconds):
    """one still for every second of the finished film -> [(file, its second)]"""
    q = os.path.join(d, "seen"); shutil.rmtree(q, ignore_errors=True); os.makedirs(q); Y.ff("-ss", .5, "-i", film, "-vf", "fps=1,scale=440:-2", "-q:v", 3, "-threads", 6, os.path.join(q, "s%04d.jpg"), what="stills of the film")
    return [(os.path.join(q, x), f"{k + .5:.1f} s") for k, x in enumerate(sorted(os.listdir(q))) if k + .5 < seconds]
def film(job, maker):
    """all changes together, every picture in full size, with voice, music and sounds: the whole video. And what the final reviewer compares it with"""
    i, k = way(job); d, f = Y.home(job), Y.film_of(job); unpack(d); f = {**f, **{x: (safe.read_json(os.path.join(d, "film.json")) or f)[x] for x in ("person", "cut")}}; g = together(job, d, f, k, makers(job)); stage(d, g, codes(job, i, g)); n = f["n"]; q = os.path.join(d, "films"); os.makedirs(q, exist_ok=True); v = len(glob.glob(os.path.join(glob.escape(q), "film v*.mp4"))) + 1; job.tell("Films every picture")
    safe.write_json(os.path.join(d, "bench.json"), {"w": f["W"], "h": f["H"], "fps": FPS, "seconds": f["seconds"], "video": ""})
    with safe.heavy("filming the page", sort="stills"):
        parts, C = os.path.join(d, "parts"), codes(job, i, g); os.makedirs(parts, exist_ok=True); X_ = [(x, min(n, x + PART), os.path.join(parts, f"{part_mark(g, C, x / FPS, min(n, x + PART) / FPS)}.mp4")) for x in range(0, n, PART)]; todo = [q_ for q_ in X_ if not os.path.isfile(q_[2])]; done = [n - sum(y - x for x, y, _ in todo)]; new = len(todo)
        def part(q_):
            x, y, to = q_; job.check(); P = B.mine(d, list(range(x, y)))[0]; r = os.path.dirname(P[x]); tmp = to + ".new.mp4"
            Y.ff("-framerate", FPS, "-start_number", x + 1, "-i", os.path.join(r, "f%05d.jpg"), "-frames:v", y - x, "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-crf", 17, "-preset", "medium", "-threads", 4, tmp, what="joining a part of the film")
            os.replace(tmp, to); [os.path.isfile(z) and os.remove(z) for z in P.values()]; done[0] += y - x; job.tell(f"Films every picture: {done[0]} of {n}", done[0] / n)
        job.tell(f"Films every picture: {done[0]} of {n}", done[0] / n)
        with concurrent.futures.ThreadPoolExecutor(max(1, min(4, (os.cpu_count() or 4) // 5))) as X: list(X.map(part, todo))      # parts side by side, three browsers each: twelve of them took half of 20 cores
        quiet, last = os.path.join(d, "silent.mp4"), os.path.join(q, f"film v{v}.mp4"); names = os.path.join(d, "parts.txt"); safe.write_text(names, "".join(f"file 'parts/{os.path.basename(z)}'\n" for _, _, z in X_)); Y.ff("-f", "concat", "-safe", 0, "-i", names, "-c", "copy", "-movflags", "+faststart", quiet, what="joining the film")
        [os.remove(z) for z in glob.glob(os.path.join(glob.escape(parts), "*.mp4")) if os.path.basename(z) not in {os.path.basename(y) for _, _, y in X_}]; told = sounded(job, d, f, k, g, quiet, last)
    up = f["H"] > f["W"]; per, cols, w = (24, 8, 220) if up else (20, 5, 370); L = stills_of(d, last, f["seconds"]); sheets = [Y.sheet(d, L[y:y + per], cols, w, f"film v{v}, part {y // per + 1}") for y in range(0, len(L), per)]; shutil.rmtree(os.path.join(d, "frames"), ignore_errors=True); os.path.isfile(quiet) and os.remove(quiet); pack(d)
    clean = {os.path.basename(x) for r in job.run.R for v_ in range(1, (job.run.R[r].get("v") or 0) + 1) for x in (job.run.load_content(r, v_) or {}).get("files") or []}; [os.remove(x) for x in glob.glob(os.path.join(glob.escape(d), "so far", "parts", "*.mp4")) if os.path.basename(x) not in {os.path.basename(y) for _, _, y in X_}];      # the small parts of the film as it is stay: after a note only the touched ones are filmed again
    [os.remove(x) for x in glob.glob(os.path.join(glob.escape(d), "so far", "*.mp4")) if os.path.basename(x) not in clean]
    words = "\n".join(f"{s[0][1]:.1f} s: " + " ".join(x[0] for x in s) for s in Y.sentences(f["words"])); res = {}
    if "video" in job.gives: res["video"] = content(f"Version {v}: {f['seconds']:.1f} s, {f['W']} x {f['H']}, " + ("silent: no voice was made" if not f["sound"] else "with sound") + ("; laid under it: " + "; ".join(told) if told else "") + ".", [last], {"film_file": last, "version": v, "sheets": sheets, "said": words, "measured": measured(f["seconds"], joins_in(last), len(f["words"]))})
    if "reference" in job.gives: res["reference"] = content(reference_told(project_of(job)))
    return {**res, "said": f"Version {v}: {f['seconds']:.1f} s" + (f", {new} of {len(X_)} parts filmed anew" if new < len(X_) else "")}
def joins_in(film):
    """where one picture becomes another, seen the same way as in a reference (engine/take_apart.py), so that both numbers mean the same"""
    import take_apart as A, watch_reference as W
    with safe.heavy("measuring the film", sort="stills"): return [s["at"] for s in A.scenes(W.small_frames(film, W.probe(film), 30.0), 30.0)]
def measured(seconds, cuts, words):
    """the numbers both videos are compared by"""
    E = [0, *cuts, seconds]; L = sorted(b - a for a, b in zip(E, E[1:])); return f"{seconds:.0f} s long; the picture becomes another one {len(cuts) / max(1, seconds) * 60:.0f} times a minute, one stands {L[len(L) // 2]:.1f} s as a rule and {L[-1]:.1f} s at the longest; {words / max(1, seconds) * 60:.0f} words a minute"
def reference_of(project):
    """what is still known of the finished video the workflow was made from -> its Apart, or None: he cleared it, or the project came from another PC"""
    import take_apart as A
    i = str(A.told(project).get("id") or ""); x = A.Apart(None, project, i) if re.fullmatch(r"\w+", i) and A.found_in(i).get("state") == "done" else None; return x if x and os.path.isdir(os.path.join(x.watch, "stills")) else None
def reference_told(project):
    import take_apart as A
    x = reference_of(project); t = A.told(project).get("title") or ""
    if not x: return f"What was found in the reference{f' (\"{t}\")' if t else ''} is not on this PC any more. The feedback is given without a comparison."
    c = safe.read_json(os.path.join(x.watch, "code.json"), {}) or {}; return f"{t}\n{measured(x.d['video']['seconds'], [s['at'] for s in c.get('scenes') or []], len((c.get('sound') or {}).get('words') or []))}\n\n{x.found('?')}"
def film_seen(job):
    c = job.read("video"); m = c.get("data") or {}; return f"THE WHOLE VIDEO, one still for every second with its second above it. You do not hear it.\nMeasured: {m.get('measured', '')}\n\nWhat is said in it:\n{m.get('said') or '(nothing)'}", [safe_bytes(x) for x in m.get("sheets") or [] if os.path.isfile(x)]
def reference_seen(job):
    import io
    x = reference_of(project_of(job)); t = job.read("reference")["text"] if "reference" in job.used else ""
    if not x: return "THE REFERENCE\n" + t, []
    n = x.d["video"]["seconds"]; T = [round((q + .5) * n / 40, 2) for q in range(40)]; return "THE REFERENCE: a finished video of this kind, at the level that is wanted. Its stills come after those of the video, with their seconds.\n" + t + "\n\n" + text_of("final.md"), [x.pictures_at(T[:20]), x.pictures_at(T[20:])]
