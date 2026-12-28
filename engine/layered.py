# A FILM MADE OF LAYERS (28 December 2026): what the code tools of engine/flow_tools_layered.py do. General: any footage, any size, any agents; nothing here knows a kind of video.
# The workflows made on the page (engine/flow_maker.py) stand on it. One agent = one thing a viewer sees = one layer file; code runs, measures, joins and films.
#   read     the given footage -> its pictures, words with their seconds, faces; the other pictures and clips he gave
#   voice    a script -> the voice service speaks it; every word with its second (a film without footage)
#   cut      the passages an agent chose -> the footage cut to them, its words moved along
#   person   the person in the footage without his background, picture by picture
#   layer    one agent writes its layer file; code runs it with the layers it comes after, says what is wrong, writes down where its things stand (the change log)
#   join     all layers on one stage: stills of every moment, and what code found
#   film     every picture filmed, the footage's own sound (or the voice) under it, and the app's own sounds an agent chose
# HOME of a video: Made/workbench/film/: film.json (what the stage gets), footage/, person/, clips/, given/, layers/<id>.js and .log, page/, sheets/, films/
import concurrent.futures, glob, hashlib, json, os, re, shutil, time
import bench as B, safe, programs
from flow import Broke, content, clock
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); KIND = os.path.join(HERE, "kinds", "layers"); FPS = 30; LONGEST = 300
VIDEO, PICTURE = (".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi"), (".jpg", ".jpeg", ".png", ".webp", ".bmp"); SHAPE = {"wide": (1920, 1080), "upright": (1080, 1920), "short": (1080, 1920)}
def text_of(f):
    with open(f, encoding="utf-8") as h: return h.read()
def home(job): d = os.path.join(B.bench_of(job.run.name), "film"); os.makedirs(os.path.join(d, "page"), exist_ok=True); return d
def ff(*a, seconds=1800, what="the picture program"):
    r = programs.run(["ffmpeg", "-y", "-v", "error", "-nostdin", *map(str, a)], seconds, what)
    if r.returncode: raise Broke(f"{what}: " + (r.stderr or "")[-300:])
def data(job, key):
    """what an earlier code tool left for the next, out of what this step reads"""
    for x in job.used:
        c = job.read(x).get("data")
        if isinstance(c, dict) and c.get(key): return c[key]
def film_of(job):
    """the film as it stands for this step: the last one made by read, voice, cut or person among what it reads, else the one kept with the video"""
    L = [c["data"]["film"] for x in job.used if isinstance((c := job.read(x)).get("data"), dict) and c["data"].get("film")]; last = safe.read_json(os.path.join(home(job), "film.json")); f = max(L, key=lambda x: x.get("state", 0)) if L else last
    if f and last and last.get("person") and not f.get("person") and all(last.get(k) == f.get(k) for k in ("video", "n", "seconds")): f = {**f, "person": last["person"], "cut": last["cut"]}      # who reads only the words still sees the person that a layer under his shows
    if not f: raise Broke("there is no footage and no voice yet: this work reads neither", True)
    return f
def keep(job, f, state): f = {**f, "state": state}; safe.write_json(os.path.join(home(job), "film.json"), f); return f
def name_of(f): return re.sub(r"[^\w\- ]", "", os.path.splitext(os.path.basename(f))[0]).strip()[:40] or "picture"
def given(job): return [f for x in job.used if job.run.Q[x]["type"] == "variable" for f in job.read(x).get("files") or [] if os.path.isfile(f)]
def sentences(N):
    out, L = [], []
    for w, a, b in N:
        L.append((w, a, b))
        if w.strip()[-1:] in ".?!" or len(L) >= 24: out.append(L); L = []
    return out + [L] * bool(L)
def told_words(N): return "\n".join(f"{L[0][1]:.2f}-{L[-1][2]:.2f}: " + " ".join(f"{w}[{a:.2f}]" for w, a, _ in L) for L in sentences(N)) or "(nobody speaks)"
def sheet(d, cells, cols, w, name):
    q = os.path.join(d, "sheets"); os.makedirs(q, exist_ok=True); f = os.path.join(q, name + ".jpg"); B.board([cells[k:k + cols] for k in range(0, len(cells), cols)], cols, w).save(f, quality=86); return f
def frame(d, f, t): return os.path.join(d, f["footage"], f"f{min(f['n'], max(1, int(t * FPS + .5) + 1)):05d}.jpg")
def overview(d, f, name="footage"):
    n = max(8, min(30, round(f["seconds"] / 2))); return sheet(d, [(frame(d, f, t), f"{t:.1f} s") for t in [(k + .5) * f["seconds"] / n for k in range(n)]], 6 if f["w"] < f["h"] else 5, 220 if f["w"] < f["h"] else 340, name)

# ---------- the footage ----------
def words_of(wav, out):
    with safe.heavy("listening to the footage", sort="speech"): r = programs.run([programs.PY, os.path.join(HERE, "bench_talk_work.py"), "hear", wav, out], 3600, "the listener")
    if not os.path.isfile(out): raise Broke("the footage could not be heard: " + (r.stderr or "")[-300:])
def faces_of(film, d):
    f = os.path.join(d, "faces.json"); tool = os.path.join(APP, "research", "night of roles", "tools for the speaker", "face.py")
    with safe.heavy("finding the faces", sort="cut"): programs.run([programs.PY, tool, film, "-o", f[:-5] + ".txt", "--json", f], 900, "finding the faces", env={"HEAVY_LOCK": os.path.join(d, "own lock")})
    return [[round(x["t"], 2), *[[round(q) for q in b[:4]] for b in x["faces"]]] for x in (safe.read_json(f) or {}).get("rows") or [] if x["faces"]]
def pictures_of(d, src, to, w, h): shutil.rmtree(os.path.join(d, to), ignore_errors=True); os.makedirs(os.path.join(d, to)); ff("-i", src, "-vf", f"fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}", "-q:v", 2, "-threads", 6, os.path.join(d, to, "f%05d.jpg"), what="the footage picture by picture"); return len(os.listdir(os.path.join(d, to)))
def size_of(i):
    """the film is as large as the footage, no larger than 1920 along its long side"""
    w, h = i["width"], i["height"]; k = min(1, 1920 / max(w, h)); return round(w * k / 2) * 2, round(h * k / 2) * 2
def beside(job, d, f, but=()):
    """the pictures and clips he gave beside the footage, under names the agents can write"""
    import watch_reference as R
    f.update(pictures={}, clips={}); G = [x for x in given(job) if x not in but]; os.makedirs(os.path.join(d, "given"), exist_ok=True)
    for x in G:
        n = name_of(x)
        while n in f["pictures"] or n in f["clips"]: n += " b"
        if x.lower().endswith(PICTURE):
            from PIL import Image, ImageOps
            with Image.open(x) as im: q = ImageOps.exif_transpose(im); q.thumbnail((1920, 1920)); to = os.path.join(d, "given", f"{n}.png" if q.mode in ("RGBA", "LA", "P") else f"{n}.jpg"); q.save(to) if to.endswith(".png") else q.convert("RGB").save(to, quality=92)
            f["pictures"][n] = "../given/" + os.path.basename(to)
        elif x.lower().endswith(VIDEO): w, h = size_of(R.probe(x)); k = min(1, 1280 / max(w, h)); w, h = round(w * k / 2) * 2, round(h * k / 2) * 2; to = "clips/" + n; m = pictures_of(d, x, to, w, h); f["clips"][n] = {"folder": "../" + to, "n": m, "w": w, "h": h}
    return f
def told_given(d, f): return [f"- picture \"{n}\"" for n in f["pictures"]] + [f"- clip \"{n}\", {c['n'] / FPS:.1f} s, {c['w']} x {c['h']}" for n, c in f["clips"].items()]
def sheet_given(d, f):
    C = [(os.path.join(d, "page", p), n) for n, p in f["pictures"].items()] + [(os.path.join(d, "page", c["folder"], f"f{max(1, round(c['n'] * q)):05d}.jpg"), f"{n}, {c['n'] * q / FPS:.1f} s") for n, c in f["clips"].items() for q in (.15, .5, .85)]
    if not C: return []
    from PIL import Image, ImageOps
    out = []
    for p, n in C[:60]:
        with Image.open(p) as im: out.append((ImageOps.pad(im.convert("RGB"), (320, 240), color=(40, 40, 46)), n))
    return [sheet(d, out, 6, 240, "given")]
def told_film(d, f):
    F = f.get("faces") or []; w, h = f["w"], f["h"]; every = {}
    for t, *L in F: every.setdefault(int(t), L)
    face = "\n".join(f"{t} s: " + " and ".join(f"x {b[0]} to {b[0] + b[2]}, y {b[1]} to {b[1] + b[3]}" for b in L) for t, L in sorted(every.items())[:120])
    return "\n\n".join(x for x in [f"The film is {f['seconds']:.2f} s long, {w} x {h} points, {FPS} pictures a second" + (", made on the given footage with its own sound." if f["footage"] else ", with a voice and no footage."),
        "The words were heard by a program: names and rare words can be wrong. In brackets the second each begins.\n" + told_words(f["words"]), "Where the face is in the footage:\n" + face if face else "", "Also given:\n" + "\n".join(told_given(d, f)) if f["pictures"] or f["clips"] else "Nothing else was given."] if x)
def out(job, d, f, said, files=()):
    """what a tool of the footage gives: words for a text, sheets for a list"""
    t = told_film(d, f); P = [*files, *([overview(d, f)] if f["footage"] else []), *sheet_given(d, f)]
    return {**{g: content(t if job.run.Q[g]["kind"] != "video" else f"{f['seconds']:.1f} s", P if job.run.Q[g]["kind"] != "video" else [os.path.join(d, f["video"])], {"film": f}) for g in job.gives}, "said": said}
def read(job, maker):
    import watch_reference as R
    G = [x for x in given(job) if x.lower().endswith(VIDEO)]; main = next((x for r in job.used if job.run.Q[r]["kind"] == "video" for x in job.read(r).get("files") or [] if x in G), None) or (G[0] if G else None)
    if not main: raise Broke("no footage was given", True)
    d = home(job); i = R.probe(main)
    if i["seconds"] > LONGEST * 12: raise Broke(f"the footage is {i['seconds'] / 60:.0f} minutes long; one hour is the most", True)
    w, h = size_of(i); job.tell("Reads the footage")
    with safe.heavy("reading the footage", sort="stills"):
        ff("-i", main, "-vf", f"fps={FPS},scale={w}:{h}", "-c:v", "libx264", "-crf", 14, "-preset", "veryfast", "-g", 30, "-pix_fmt", "yuv420p", "-an", "-threads", 6, os.path.join(d, "read.mp4"), what="reading the footage")
        if i["has_sound"]: ff("-i", main, "-vn", "-c:a", "pcm_s16le", "-ar", 48000, "-ac", 2, os.path.join(d, "read.wav"), what="reading its sound")
        long = i["seconds"] > LONGEST; n = 0 if long else pictures_of(d, os.path.join(d, "read.mp4"), "footage", w, h)      # a long one is cut first
    job.check(); W_ = []
    if i["has_sound"]: job.tell("Listens to it"); q = os.path.join(d, "words.json"); os.path.isfile(q) and os.remove(q); words_of(os.path.join(d, "read.wav"), q); W_ = safe.read_json(q, []) or []
    job.check(); job.tell("Finds the faces"); L = n / FPS if n else i["seconds"]
    f = {"w": w, "h": h, "fps": FPS, "seconds": round(L, 3), "n": n or int(L * FPS), "video": "read.mp4", "sound": "read.wav" if i["has_sound"] else "", "footage": "footage", "person": "", "cut": [], "words": W_, "faces": faces_of(os.path.join(d, "read.mp4"), d)}
    if long: f["long"] = True; pictures_at(d, f)
    return out(job, d, keep(job, beside(job, d, f, (main,)), time.time()), f"{L:.0f} s, {len(W_)} words")
def pictures_at(d, f):
    """of footage too long for every picture: one a second, under the number it has"""
    os.makedirs(os.path.join(d, "footage"), exist_ok=True); [os.remove(x) for x in glob.glob(os.path.join(glob.escape(d), "footage", "*.jpg"))]; q = os.path.join(d, "one a second"); shutil.rmtree(q, ignore_errors=True); os.makedirs(q); ff("-i", os.path.join(d, f["video"]), "-vf", "fps=1", "-q:v", 3, "-threads", 6, os.path.join(q, "s%05d.jpg"), what="a picture a second")
    S = sorted(os.listdir(q)); [shutil.copyfile(os.path.join(q, S[min(len(S) - 1, int((k + .5) * f["seconds"] / 30))]), frame(d, f, (k + .5) * f["seconds"] / 30)) for k in range(30)]
def voice(job, maker):
    import voice as V
    t = next((c["text"] for x in job.used if (c := job.read(x))["text"].strip() and job.run.Q[x]["kind"] == "text"), ""); g = lambda k, d_: (re.search(rf"(?mi)^{k}:\s*(.+)$", t) or [0, d_])[1].strip(); who, how = g("voice", "Puck"), g("style", "a clear, lively narrator, close to the microphone, short breaths between the sentences"); say = re.sub(r"(?mi)^(voice|style):.*$", "", t).strip()
    if not say: raise Broke("there is no script to speak", True)
    svc = V.service(); f0 = os.path.join(V.CACHE, V._hash(svc, say, who, how) + ".wav"); os.path.isfile(f0) or job.room(svc.price(len(say)), "google_voice"); job.tell("The voice speaks")
    try: r = V.make(say, who, how, 1.0, "google", None, job.run.name)
    except V.VoiceStopped as e: raise Broke(e.plain()["words"], True)
    job.spend(r["dollars"], "google_voice"); d = home(job); shutil.copyfile(r["file"], os.path.join(d, "voice.wav")); w, h = SHAPE.get(job.run.d.get("shape") or "wide", SHAPE["wide"]); L = round(r["length"] + .6, 2)
    ff("-f", "lavfi", "-i", f"color=c=black:s={w}x{h}:r={FPS}:d={L}", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", os.path.join(d, "read.mp4"))
    f = {"w": w, "h": h, "fps": FPS, "seconds": L, "n": int(L * FPS), "video": "read.mp4", "sound": "voice.wav", "footage": "", "person": "", "cut": [], "words": [[x.get("w") or x.get("word"), x.get("s", x.get("start")), x.get("e", x.get("end"))] for x in r["words"]], "faces": []}; return out(job, d, keep(job, beside(job, d, f), time.time()), f"{r['length']:.1f} s of voice")

# ---------- its passages ----------
def passages(t):
    out = []
    for l in (t or "").splitlines():
        m = re.match(r"\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|", l)
        if m: out.append((float(m[1]), float(m[2])))
    return out
def cut_faults(job, t):
    f = film_of(job); P = passages(t); bad = []
    if not P: return ["there is no table with rows like | 12.40 | 18.95 | why |"]
    for a, b in P:
        if b - a < .2: bad.append(f"the passage {a} to {b} is shorter than 0.2 s")
        if b > f["seconds"] + .3: bad.append(f"the passage {a} to {b} ends after the footage, which is {f['seconds']:.1f} s long")
        for w, x, y in f["words"]:
            if x + .06 < a < y - .06: bad.append(f"the passage {a} to {b} begins inside the word \"{w}\" ({x:.2f} to {y:.2f})")
            if x + .06 < b < y - .06: bad.append(f"the passage {a} to {b} ends inside the word \"{w}\" ({x:.2f} to {y:.2f})")
    long = sum(b - a for a, b in P)
    if long > LONGEST: bad.append(f"together they are {long:.0f} s long; {LONGEST} s is the most")
    return bad[:10]
def cut(job, maker):
    f = film_of(job); d = home(job); t = next((job.read(x)["text"] for x in job.used if passages(job.read(x)["text"])), ""); P = [(max(0, a), min(b, f["seconds"])) for a, b in passages(t)]
    if not P: raise Broke("no passages were chosen", True)
    g = cut_film(job, d, f, P); return out(job, d, keep(job, g, time.time()), f"{len(P)} passages, {g['seconds']:.1f} s")
def cut_film(job, d, f, P):
    """the footage cut to these passages (P: [(from, to)]) -> the film as it stands then"""
    n = [max(1, round((b - a) * FPS)) for a, b in P]; job.tell("Cuts the footage"); snd = bool(f["sound"])
    each = [x for (a, b), k in zip(P, n) for x in (["-ss", f"{a:.4f}", "-t", f"{b - a + .1:.4f}", "-i", os.path.join(d, f["video"])] + (["-ss", f"{a:.4f}", "-t", f"{k / FPS:.4f}", "-i", os.path.join(d, f["sound"])] if snd else []))]; s = 2 if snd else 1
    fc = "".join(f"[{s * i}:v]setpts=PTS-STARTPTS,trim=end_frame={k}[v{i}];" + (f"[{s * i + 1}:a]asetpts=PTS-STARTPTS,apad,atrim=end={k / FPS:.4f},afade=t=in:d=0.012,afade=t=out:st={max(0, k / FPS - .02):.4f}:d=0.02[a{i}];" if snd else "") for i, k in enumerate(n)) + "".join(f"[v{i}]" + (f"[a{i}]" if snd else "") for i in range(len(P))) + f"concat=n={len(P)}:v=1:a={int(snd)}[v]" + ("[a]" if snd else "")
    with safe.heavy("cutting the footage", sort="cut"):
        ff(*each, "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-crf", 14, "-preset", "veryfast", "-g", 15, "-pix_fmt", "yuv420p", "-r", FPS, "-threads", 6, os.path.join(d, "cut.mp4"), *(["-map", "[a]", "-c:a", "pcm_s16le", os.path.join(d, "cut.wav")] if snd else []), what="cutting the footage"); m = pictures_of(d, os.path.join(d, "cut.mp4"), "footage cut", f["w"], f["h"])
    W_, F, at = [], [], 0.0
    for (a, b), k in zip(P, n): W_ += [[w, round(max(x, a) - a + at, 3), round(min(y, b) - a + at, 3)] for w, x, y in f["words"] if a - .01 <= (x + y) / 2 < b]; F += [[round(t - a + at, 2), *L] for t, *L in f["faces"] if a <= t < b]; at += k / FPS
    g = {**f, "seconds": round(m / FPS, 3), "n": m, "video": "cut.mp4", "sound": "cut.wav" if snd else "", "footage": "footage cut", "words": W_, "faces": F, "person": "", "cut": []}; g.pop("long", None); return g

# ---------- the person without his background ----------
def whole_faces(d, f, q, N):
    """the quick tool loses a dark beard or an open mouth before a dark room: inside the face, whose place is known, the person is whole"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    B_ = [(x[0], max(x[1:], key=lambda b: b[2] * b[3])) for x in f["faces"]]; A = np.array([t for t, _ in B_])
    if not len(A): return
    def one(k):
        t = (k - 1) / FPS; i = int(np.searchsorted(A, t)); near = [B_[j] for j in (i - 1, i) if 0 <= j < len(B_) and abs(B_[j][0] - t) <= .6]
        if not near: return
        (t0, a), (t1, b) = near[0], near[-1]; s = (t - t0) / (t1 - t0) if t1 > t0 else 0; x, y, w, h = (p + (r - p) * s if abs(b[0] - a[0]) < a[2] else p for p, r in zip(a, b)); p = os.path.join(q, f"f{k:05d}.png")
        with Image.open(p) as im: P = np.asarray(im.convert("RGBA")).copy()
        H, W = P.shape[:2]; z = W / f["w"]; m = Image.new("L", (W, H)); ImageDraw.Draw(m).ellipse([(x + w * .04) * z, (y + h * .03) * z, (x + w * .96) * z, (y + h * .97) * z], fill=255); m = np.asarray(m.filter(ImageFilter.GaussianBlur(max(1, h * z * .012)))); hole = m > P[..., 3]
        if not hole.any(): return
        with Image.open(os.path.join(d, f["footage"], f"f{k:05d}.jpg")) as im: C = np.asarray(im.convert("RGB").resize((W, H)))
        P[..., :3][hole] = C[hole]; P[..., 3] = np.maximum(P[..., 3], m); Image.fromarray(P).save(p + ".new", "PNG", compress_level=1); os.replace(p + ".new", p)
    with concurrent.futures.ThreadPoolExecutor(4) as X: list(X.map(one, N))
def person(job, maker):
    f = film_of(job); d = home(job)
    if not f["footage"]: raise Broke("there is no footage to cut a person out of", True)
    import bench_talk as BT
    mark = hashlib.sha1(json.dumps([f["video"], f["n"], f["seconds"], os.path.getsize(os.path.join(d, f["video"])), "whole faces"]).encode()).hexdigest()[:10]; to = f"person {mark}"; q = os.path.join(d, to); os.makedirs(q, exist_ok=True); have = lambda: [k + 1 for k in range(f["n"]) if os.path.isfile(os.path.join(q, f"f{k + 1:05d}.png"))]
    todo = [k for k in range(f["n"]) if not os.path.isfile(os.path.join(q, f"f{k + 1:05d}.png"))]; job.tell("Cuts the person out")
    if todo:
        half = [todo[:len(todo) // 2], todo[len(todo) // 2:]] if len(todo) > 200 else [todo]; one = lambda L: programs.run([BT.CUT_PY, os.path.join(HERE, "bench_cutout.py"), "quick", os.path.join(d, f["video"]), q, "1500", str(os.getpid()), *map(str, L)], 1800, "cutting the person out") if L else None
        with safe.heavy("cutting the person out", sort="stills"), concurrent.futures.ThreadPoolExecutor(2) as X: R = [r for r in X.map(one, half) if r]
        if not have(): raise Broke("the person could not be cut out: " + (R[0].stderr or R[0].stdout or "")[-300:])
        with safe.heavy("making the faces whole", sort="stills"): whole_faces(d, f, q, [k + 1 for k in todo if os.path.isfile(os.path.join(q, f"f{k + 1:05d}.png"))])
    got = have(); g = keep(job, {**f, "person": to, "cut": got}, time.time())
    from PIL import Image
    C = []
    for k in [got[round(i * (len(got) - 1) / 9)] for i in range(10)]:
        with Image.open(os.path.join(q, f"f{k:05d}.png")) as im: a = im.convert("RGBA"); a.thumbnail((640, 640)); b = Image.new("RGBA", a.size, (208, 208, 212, 255)); b.alpha_composite(a); C.append((b.convert("RGB"), f"{(k - 1) / FPS:.1f} s"))
    p = sheet(d, C, 5, 300, "person"); return {**{r: content(f"The person without his background stands ready for {len(got) / FPS:.1f} of {f['seconds']:.1f} s (K.person). The edge is a quick one: hair and fast hands can be rough.\n\n" + told_film(d, g), [p], {"film": g}) for r in job.gives}, "said": f"{len(got)} pictures"}

# ---------- the assignments ----------
def table(t, head):
    """the rows of the table under a heading -> [[cells]]"""
    m = re.search(rf"(?ms)^##\s*{head}\b.*?$(.*?)(?=^##\s|\Z)", t or ""); R = [[c.strip() for c in l.strip().strip("|").split("|")] for l in (m[1] if m else "").splitlines() if l.strip().startswith("|")]; return [r for r in R if not all(re.fullmatch(r":?-*:?", c) for c in r)][1:]
def number(x): m = re.search(r"\d+(?:\.\d+)?", str(x)); return float(m[0]) if m else None
def moments(t): return [{"n": r[0], "from": number(r[1]), "to": number(r[2]), "sees": " ".join(r[3:])} for r in table(t, "Moments") if len(r) >= 4 and number(r[1]) is not None and number(r[2]) is not None]
def orders(t): return [{"moment": r[0], "agent": r[1].strip("`* "), "from": number(r[2]), "to": number(r[3]), "order": " ".join(r[4:])} for r in table(t, "Orders") if len(r) >= 5 and number(r[2]) is not None and number(r[3]) is not None]
def workers(run):
    """the agents that make a layer: they are the ones the assigning seat can call"""
    return [a for a in run.A.values() if any((s.get("tool") or a.get("tool")) == "film_layer" for s in a["steps"])]
def plan_faults(job, t):
    f = film_of(job); M, O = moments(t), orders(t); ids = {a["id"] for a in workers(job.run)}; bad = []
    if not M: return ["the table under ## Moments is missing or cannot be read"]
    if not O: return ["the table under ## Orders is missing or cannot be read"]
    at = 0.0
    for m in M:
        if abs(m["from"] - at) > .15: bad.append(f"moment {m['n']} begins at {m['from']}, the one before it ended at {at}")
        if m["to"] <= m["from"]: bad.append(f"moment {m['n']} ends before it begins")
        at = m["to"]
    if abs(at - f["seconds"]) > .4: bad.append(f"the last moment ends at {at}, the film at {f['seconds']:.2f}")
    N = {m["n"]: m for m in M}
    for o in O:
        if o["agent"] not in ids: bad.append(f"there is no agent '{o['agent']}' that can be called; there are: {', '.join(sorted(ids))}")
        if o["moment"].lower() != "all" and o["moment"] not in N: bad.append(f"an order of {o['agent']} names the moment '{o['moment']}', which is not in the list")
        if o["to"] <= o["from"] or o["to"] > f["seconds"] + .4: bad.append(f"the order of {o['agent']} for moment {o['moment']} has the seconds {o['from']} to {o['to']}")
    return list(dict.fromkeys(bad))[:12]
def called(job):
    """for the assigning seat: whom it can call, and the form its assignments have"""
    return "THE AGENTS YOU CAN CALL (id: what it makes; what it sees before it begins)\n" + "\n".join(f"- {a['id']} ({a['name']}): {a.get('about') or '; '.join(w for s in a['steps'] for w in s['works'])}" + (f" Begins after it has read: {', '.join(N)}." if (N := [job.run.Q[x]["name"] for x in a["reads"] if (g := job.run.Q.get(x)) and g["type"] == "made"]) else "") for a in workers(job.run)) + "\n\nTHE FORM\n" + text_of(os.path.join(KIND, "assign.md"))
def plan_of(job): return next((t for x in job.used if moments(t := job.read(x)["text"]) and orders(t)), None)

# ---------- the stage ----------
def fonts():
    out = {}
    for c in safe.read_json(os.path.join(APP, "resources", "cards", "fonts.json"), []) or []:
        f = os.path.join(APP, "resources", c["use"]["file"]); out[c["id"].replace("font-", "").replace("-", " ").title()] = (f, c["what"])
    return out
LETTERS = "Arial, Arial Black, Bahnschrift (also font-stretch 75% to 100%), Cambria, Consolas, Constantia, Franklin Gothic Medium, Georgia, Impact, Palatino Linotype, Segoe UI (300 to 900), Sitka, Trebuchet MS, Verdana"
def material(d, f):
    return "\n".join(["THE MATERIAL", "- the footage: K.footage" if f["footage"] else "- there is no footage", "- the person without his background: K.person" if f["person"] else "- the person was not cut out: K.person is empty", *(told_given(d, f) or ["- no other pictures or clips were given: what is needed beyond the footage is drawn (K.svg, css, canvas)"]), "- letters on this PC: " + LETTERS + "; and of the app: " + "; ".join(f"'{n}' ({w})" for n, (_, w) in fonts().items())])
def stage(d, f, L, name="page"):
    """an index.html with these layer files (ids) -> its place"""
    p = os.path.join(d, name); os.makedirs(p, exist_ok=True); put = lambda n, t: safe.write_text(os.path.join(p, n), t); [os.remove(x) for x in glob.glob(os.path.join(glob.escape(p), "*.js"))]
    F = {**{k: f[k] for k in ("w", "h", "fps", "seconds", "n", "words", "pictures", "clips", "cut")}, "footage": f["footage"] and "../" + f["footage"], "person": f["person"] and "../" + f["person"]}; put("stage.js", "window.FILM = " + json.dumps(F, ensure_ascii=False) + ";\n" + text_of(os.path.join(KIND, "stage.js")))
    for i in L: put(f"{i}.js", text_of(os.path.join(d, "layers", f"{i}.js")))
    face = "".join(f"@font-face{{font-family:'{n}';src:url('file:///{x.replace(os.sep, '/')}')}}" for n, (x, _) in fonts().items())
    put("index.html", f"<!doctype html><meta charset=utf-8><style>{face}html,body{{margin:0;background:#000;overflow:hidden;width:{f['w']}px;height:{f['h']}px}}#stage{{position:absolute;left:0;top:0;width:{f['w']}px;height:{f['h']}px;overflow:hidden}}</style><body><div id=stage></div><script src=stage.js></script>" + "".join(f'<script src="{i}.js"></script>' for i in L)); return os.path.join(p, "index.html")
def seen(d, f, page, T, name, measure):
    q = os.path.join(d, "stills", name); shutil.rmtree(q, ignore_errors=True); os.makedirs(q, exist_ok=True); files = {t: os.path.join(q, f"{t:07.2f}.jpg") for t in T}; measure = sorted(set(measure)); r = B.camera(d, page, [{"t": t, "file": x} for t, x in files.items()], w=f["w"], h=f["h"], measure=measure, wait=420)
    return files, [x for x in r["said"] if not x.startswith("log")], dict(zip(measure, r["measured"]))
def base(x): return x["layer"].split("/")[0]
def face_at(f, t, L):
    """the faces as they stand on the stage at t: where the footage, or the person, is laid"""
    G = next((q for s, *q in f["faces"] if abs(s - t) < .4), []); S = [x for x in L if x["src"] and x["o"] > .5]; top = max(S, key=lambda x: x["z"], default=None)
    if not top: return []
    kx, ky = (top["x1"] - top["x0"]) / f["w"], (top["y1"] - top["y0"]) / f["h"]; return [(top["x0"] + b[0] * kx, top["y0"] + b[1] * ky, top["x0"] + (b[0] + b[2]) * kx, top["y0"] + (b[1] + b[3]) * ky, top["z"]) for b in G]
def over(a, b): w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1]); return max(0, w) * max(0, h)
def faults(f, M, i=None, turns=(), O=None):
    """what code can see: letters out of the picture, on the face, on other letters; the same words twice; an order with nothing on the picture. i: only this agent's"""
    bad = {}; calm = lambda t: not any(-.1 <= t - s < .6 for s in turns); R = lambda x: (x["x0"], x["y0"], x["x1"], x["y1"]); size = lambda x: max(1, (x["x1"] - x["x0"]) * (x["y1"] - x["y0"])); parent = lambda a, b: a["layer"] == b["layer"] and (a["text"] in b["text"] or b["text"] in a["text"])
    for t, L in M.items():
        T = [x for x in L if x["text"] and x["o"] >= .5]
        for x in T:
            if i and base(x) != i: continue
            if calm(t) and (x["x0"] < -2 or x["y0"] < -2 or x["x1"] > f["w"] + 2 or x["y1"] > f["h"] + 2): bad.setdefault((x["name"], "out"), (t, f"\"{x['name']}\" ({x['text'][:30]}) reaches out of the picture: x {x['x0']} to {x['x1']}, y {x['y0']} to {x['y1']}"))
            for q in face_at(f, t, L):
                if x["z"] > q[4] and over(R(x), q) > .25 * (q[2] - q[0]) * (q[3] - q[1]): bad.setdefault((x["name"], "face"), (t, f"\"{x['name']}\" ({x['text'][:30]}) lies on the face, which is at x {q[0]:.0f} to {q[2]:.0f}, y {q[1]:.0f} to {q[3]:.0f}"))
            for y in T:
                if y is x or parent(x, y) or not calm(t) or base(x) == base(y) and (x["name"], x["x0"]) >= (y["name"], y["x0"]): continue
                same = len(x["text"]) > 3 and base(x) != base(y) and x["text"].lower() == y["text"].lower()
                if same: bad.setdefault((x["name"], "twice"), (t, f"the words \"{x['text'][:30]}\" stand there twice, from {base(x)} and from {base(y)}"))
                elif over(R(x), R(y)) > .15 * min(size(x), size(y)): bad.setdefault((x["name"], "on", y["name"]), (t, f"\"{x['name']}\" ({x['text'][:30]}) and \"{y['name']}\" of {base(y)} ({y['text'][:30]}) stand on each other"))
    for o in O or []:
        if i and o["agent"] != i: continue
        T = [t for t in M if o["from"] + .25 < t < o["to"] - .1]
        if len(T) > 1 and not any(base(x) == o["agent"] for t in T for x in M[t]): bad.setdefault((o["agent"], o["from"]), (T[0], f"nothing of {o['agent']} with a name is on the picture from {o['from']} to {o['to']} s, where this was ordered: {o['order'][:80]}"))
    return [f"at {t:.1f} s: {x}" for t, x in bad.values()][:12]
def log_of(M, i):
    """the change log, by code: where everything this agent put there stands, and from when to when"""
    A = {}
    for t in sorted(M):
        for x in M[t]:
            if base(x) == i: A.setdefault((x["name"], x["layer"]), []).append((t, x))
    rows = []
    for (n, layer), L in A.items():
        runs, k = [], 0
        for a in range(1, len(L) + 1):
            if a == len(L) or L[a][0] - L[a - 1][0] > .8: runs.append(L[k:a]); k = a
        for q in runs: m = q[len(q) // 2][1]; rows.append((q[0][0], f"- {n}: {q[0][0]:.1f} to {q[-1][0]:.1f} s, x {m['x0']} to {m['x1']}, y {m['y0']} to {m['y1']}, depth {m['z']}" + (f", words \"{m['text']}\"" if m["text"] else "")))
    return "\n".join(x for _, x in sorted(rows)[:160])
def grid(f, M): return sorted({round(k * .5 + .25, 2) for k in range(int(f["seconds"] * 2))} | {round(m["from"] + q, 2) for m in M for q in (.7,) if m["from"] + q < m["to"]})
def fence(a): L = re.findall(r"```(?:js|javascript)\s*\n(.*?)```", a, re.S); return max(L, key=len) if L else ""
def wrong_code(c, i):
    if "LAYER(" not in c: return ["the answer has no ```js block with a LAYER(...) call"]
    return [f"LAYER is called with \"{x}\"; it is \"{i}\" or begins with \"{i}/\"" for x in re.findall(r"LAYER\(\s*[\"'`]([^\"'`]+)", c) if x.split("/")[0] != i][:1] + [f"{w} may not be used: every picture follows from t alone" for w in ("Math.random", "setTimeout", "setInterval", "requestAnimationFrame", "Date.now", "performance.now") if w in c]
def before_me(job, d, f):
    """the ids of the layers this agent comes after: those whose logs it reads, and all that those came after (else it works on black where the footage will stand)"""
    run, todo, been = job.run, list(job.used), set()
    while todo:
        m = run.maker_of.get(todo.pop())
        if m and m[0] not in been and m[0] != job.agent["id"]: been.add(m[0]); a = run.A[m[0]]; todo += [*a["reads"], *(x for s in a["steps"] for x in s.get("reads") or [])]
    return [i for i in all_layers(d, run) if i in been]

# ---------- one agent, one layer ----------
def layer(job, maker):
    import flow_work as FW
    d, f, i, plan = home(job), film_of(job), job.agent["id"], plan_of(job); os.makedirs(os.path.join(d, "layers"), exist_ok=True); mine = os.path.join(d, "layers", f"{i}.js"); g = job.gives[0]
    if not plan: raise Broke("this agent reads no assignments", True)
    O, M = orders(plan), moments(plan); own = [o for o in O if o["agent"] == i]; turns = [m["from"] for m in M[1:]]
    if not own: [os.remove(x) for x in (mine, mine[:-3] + ".log") if os.path.isfile(x)]; return {g: content("Not needed in this film.", [], {"layer": i, "none": True}), "said": "not needed"}
    under = before_me(job, d, f); T = pick(own, f); had = text_of(mine) if os.path.isfile(mine) else ""; mark = hashlib.sha1(json.dumps([own, f["video"], f["seconds"], len(f["cut"])]).encode()).hexdigest(); kept = os.path.join(d, "layers", f"{i}.of")
    def tried(c, what):
        safe.write_text(mine, c)
        try: S, said, m = seen(d, f, stage(d, f, [*under, i], f"try {i}"), T, f"{i} {what}", grid(f, M))
        except B.No as e: return [f"the page broke: {str(e)[:600]}"], {}, {}
        return [f"the page said: {x[:400]}" for x in said][:6] + faults(f, m, i, turns, own), S, m
    done = lambda m: (safe.write_text(mine[:-3] + ".log", log_of(m, i)), safe.write_json(kept, mark), {g: content("WHERE MY THINGS STAND (measured by code)\n" + (log_of(m, i) or "nothing with a name"), [], {"layer": i, "of": mark_of(d, [i])}), "said": f"{len(own)} orders"})[2]
    if had and not job.notes and not job.problems and not job.again and safe.read_json(kept) == mark:      # what lies under it moved: it is run again, and only rewritten when that broke it
        bad, S, m = tried(had, "again")
        if not bad: return done(m)
        why = "WHAT LIES UNDER YOUR LAYER HAS CHANGED, and code found:\n- " + "\n- ".join(bad)
    else: why = ""
    system = (job.agent["instructions"].strip() or "Do your work as well as you can.") + "\n\n---\n" + text_of(os.path.join(KIND, "agent.md")).replace("{ID}", i); near = {o["moment"] for o in own}; row = lambda o: f"- moment {o['moment']}, {o['from']:.2f} to {o['to']:.2f} s: " + ("" if o["agent"] == i else o["agent"] + ": ") + o["order"]
    text = FW.own_things(job.agent) + [FW.told(job.run.Q[x], job.read(x)) for x in job.used if job.read(x)["text"] != plan and not (job.read(x).get("data") or {}).get("film")]
    text += ["THE FILM\n" + told_film(d, f), material(d, f), "WHAT THE FILM IS\n" + plan.split("## Moments")[0].strip(), "ITS MOMENTS\n" + "\n".join(f"- moment {m['n']}, {m['from']:.2f} to {m['to']:.2f} s: {m['sees']}" for m in M),
             "WHAT THE OTHERS PUT INTO YOUR MOMENTS (not yours)\n" + ("\n".join(row(o) for o in O if o["agent"] != i and (o["moment"] in near or "all" in (o["moment"].lower(), *map(str.lower, near)))) or "nothing"), "YOUR ORDERS\n" + "\n".join(map(row, own))]
    if had: text.append("YOUR FILE AS IT IS\n```js\n" + had + "\n```")
    if job.problems: text.append("SOMEBODY WHO SAW THE WHOLE FILM IN STILLS SENDS THIS BACK\n" + "\n".join("- " + (f"at {p['at']} s: " if p.get("at") is not None else "") + str(p["problem"]) + (f" What to do: {p['fix']}" if p.get("fix") else "") for p in job.problems))
    if job.notes: text.append("THE USER'S NOTE\n" + "\n".join("- " + (f"at {x['at']} s: " if x.get("at") is not None else "") + x["text"] for x in job.notes))
    if why: text.append(why)
    pics = [open(x, "rb").read() for x in [*([overview(d, f, f"footage for {i}")] if f["footage"] else []), *sheet_given(d, f)]]
    if had and (job.problems or job.notes): at = sorted({round(float(p["at"]), 2) for p in [*(job.problems or []), *(job.notes or [])] if isinstance(p.get("at"), (int, float)) and p["at"] < f["seconds"]})[:6] or T[:6]; S, _, _ = seen(d, f, stage(d, f, all_layers(d, job.run)), at, f"{i} as it is", []); pics.append(B.jpg(d, B.board([[(S[t], f"now, {t:.1f} s") for t in at[k:k + 3]] for k in range(0, len(at), 3)], 3, 600), "as it is"))
    text.append("YOUR JOB NOW: " + ("change your layer so that this is put right; what it does not touch stays as it is" if had and (job.problems or job.notes or why) else "write your layer for the whole film") + ". Answer with one ```js block: your whole file.")
    w = maker.plain(job, job.agent["model"], system, i, "mend" if had else "first", job.agent.get("effort") or "medium"); best = None
    try:
        a = maker.talk(job, w, "\n\n".join(text), pics); looked = False
        for k in range(5):
            c = fence(a); bad = wrong_code(c, i); S, m = {}, {}
            if not bad: job.tell("Code runs it"); bad, S, m = tried(c, f"try {k + 1}")
            if c and (best is None or len(bad) <= len(best[1])): best = (c, bad, m)
            if k == 4 or not bad and looked: break
            L = list(S.items()); show = [B.jpg(d, B.board([[(q, f"{t:.1f} s") for t, q in L[z:z + 3]] for z in range(k_, min(k_ + 12, len(L)), 3)], 3, 600), "layer") for k_ in range(0, len(L), 12)]
            if bad: a = maker.talk(job, w, "Code ran your layer together with those it comes after and found:\n- " + "\n- ".join(bad) + ("\nThe stills show it." if show else "") + "\n\nMend it. Answer with the whole ```js block again.", show)
            else: a = maker.talk(job, w, "It runs. These are stills of it with the layers under it (those after you are not there yet). Look as a viewer would: is it what was ordered, can everything be read, is it as good as your skill asks for? If it is right as it stands, answer only: KEEP. Else mend it and answer with the whole ```js block again.", show)
            looked = looked or not bad
            if looked and re.fullmatch(r"\W*KEEP\W*", a.strip()): break
    finally: w.close()
    if not best or not best[2]: raise Broke(f"it wrote no layer that runs: {'; '.join((best or ('', ['no code']))[1])[:300]}")
    bad, S, m = tried(best[0], "last"); return done(m or best[2])
def pick(O, f):
    """the seconds an agent sees of its own work: soon after each order begins, and in its middle; twelve at most"""
    T = sorted({round(min(f["seconds"] - .05, o["from"] + (o["to"] - o["from"]) * q), 2) for o in O for q in ((.35, .85) if o["to"] - o["from"] < 12 else (.05, .3, .6, .9))}); return T if len(T) <= 18 else [T[round(k * (len(T) - 1) / 17)] for k in range(18)]
def all_layers(d, run): return [a["id"] for a in workers(run) if os.path.isfile(os.path.join(d, "layers", f"{a['id']}.js"))]

# ---------- together ----------
def mark_of(d, L):
    """what really stands in these layers: a picture that is made again has the same name, and the engine takes what looks the same for unchanged (then the reviewer would not see a correction)"""
    return hashlib.sha1("\n".join(text_of(os.path.join(d, "layers", f"{i}.js")) for i in L).encode()).hexdigest()[:12]
def join(job, maker):
    d, f, plan = home(job), film_of(job), plan_of(job) or next((t for k, v in job.run.R.items() if v.get("v") and orders(t := (job.run.load_content(k, v["v"]) or {}).get("text", ""))), None)
    if not plan: raise Broke("the assignments are not among what this reads", True)
    M, O = moments(plan), orders(plan); T = sorted({round(m["from"] + (m["to"] - m["from"]) * q, 2) for m in M for q in ((.5,) if m["to"] - m["from"] < 1.2 else (.25, .8) if m["to"] - m["from"] < 5 else (.15, .5, .9))}); job.tell("All layers on one stage"); L = all_layers(d, job.run)
    if not L: raise Broke("no agent has made a layer", True)
    S, said, m = seen(d, f, stage(d, f, L), T, "together", grid(f, M)); C = [(S[t], f"{t:.1f} s, moment {next((x['n'] for x in M if x['from'] <= t <= x['to']), '')}") for t in T]; up = f["h"] > f["w"]; per = 10 if up else 9
    P = [sheet(d, C[k:k + per], 5 if up else 3, 300 if up else 520, f"together {k // per + 1}") for k in range(0, len(C), per)]; bad = [f"the page said: {x[:300]}" for x in said] + faults(f, m, None, [x["from"] for x in M[1:]], O)
    return {**{g: content("Stills of every moment, all layers together.\n\nWhat code found:\n" + ("\n".join("- " + b for b in bad) or "- nothing"), P, {"stills": True, "of": mark_of(d, L)}) for g in job.gives}, "said": f"{len(T)} stills, {len(bad)} faults seen by code"}

# ---------- sounds, and the film ----------
def sounds_told(job):
    import flow_tools_short as T
    f = film_of(job); one = lambda c: f"- {c['id']}: {c['what']}. For: {c['fits']}. Not for: {c['not_for']}"
    return "WHAT THE APP OWNS (chosen by their cards; nobody has listened to them)\nSounds:\n" + "\n".join(map(one, T.cards("sounds").values())) + "\nMusic:\n" + "\n".join(map(one, T.cards("music").values())) + f"\n\nTHE FORM: a line \"Music: <id>\" or \"Music: none\", then a table | second | sound | dB under the voice | seconds at most | what it goes with |, one row for each sound; code sets each to that loudness (3 to 30) and ends it softly after those seconds. Seconds from 0 to {f['seconds']:.1f}. No sound is needed where none helps."
def chosen(t): m = re.search(r"(?mi)^\W*music:\W*([\w-]+)", t or ""); return (m[1] if m else "none"), [(float(x[1]), x[2], *loud(x[3])) for l in (t or "").splitlines() if (x := re.match(r"\s*\|\s*([\d.]+)\s*(?:s)?\s*\|\s*`?([\w-]+)`?\s*\|(.*)", l))]
def loud(rest):
    """how far under the voice a sound lies and how long it may be, from the rest of its row -> (dB, seconds or None)"""
    C = [c.strip() for c in rest.split("|")]; n = lambda k, u: float(m[1]) if len(C) > k and (m := re.fullmatch(r"(\d+(?:\.\d+)?)\s*" + u, C[k])) else None; db, s = n(0, "(?:dB)?"), n(1, "s?")
    if db is None: db = float(m[1]) if (m := re.search(r"(\d+(?:\.\d+)?)\s*dB", rest)) else 10
    return min(30.0, max(3.0, db)), max(.3, s) if s else None
def sound_faults(job, t):
    import flow_tools_short as T
    f = film_of(job); mus, L = chosen(t); bad = [] if re.search(r"(?mi)^\W*music:", t) else ["the line \"Music: ...\" is missing"]; S = T.cards("sounds")
    if mus != "none" and mus not in T.cards("music"): bad.append(f"there is no music '{mus}'")
    return bad + [f"there is no sound '{n}'" for _, n, *_ in L if n not in S][:6] + [f"{a} s is after the end of the film" for a, *_ in L if a >= f["seconds"]][:3]
def film(job, maker):
    import flow_tools_short as T
    d, f = home(job), film_of(job); L = all_layers(d, job.run); stage(d, f, L); n = f["n"]; safe.write_json(os.path.join(d, "bench.json"), {"w": f["w"], "h": f["h"], "fps": FPS, "seconds": f["seconds"], "video": os.path.join(d, f["video"])}); q = os.path.join(d, "films"); os.makedirs(q, exist_ok=True); v = len(glob.glob(os.path.join(glob.escape(q), "film v*.mp4"))) + 1; job.tell("Films every picture"); P = {}
    with safe.heavy("filming the page", sort="stills"):
        for k in range(0, n, 300): P.update(B.mine(d, list(range(k, min(n, k + 300))))[0]); job.check(); job.tell(f"Films every picture: {min(n, k + 300)} of {n}", min(n, k + 300) / n)
        silent, last = os.path.join(d, "silent.mp4"), os.path.join(q, f"film v{v}.mp4")
        ff("-framerate", FPS, "-i", os.path.join(os.path.dirname(P[0]), "f%05d.jpg"), "-frames:v", n, "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-crf", 17, "-preset", "medium", "-threads", 6, "-movflags", "+faststart", silent, what="joining the film")
        t = next((job.read(x)["text"] for x in job.used if re.search(r"(?mi)^\W*music:", job.read(x)["text"])), ""); mus, X = chosen(t); told = []
        if not f["sound"]: shutil.copyfile(silent, last)
        elif X or mus != "none": told = T.with_sound(job, silent, last, os.path.join(d, f["sound"]), {"card": mus} if mus != "none" else {}, [{"do": "sound", "card": c, "at": round(a * FPS) + 1, "exact": db, **({"for": s} if s else {})} for a, c, db, s in X], f["seconds"], {**T.LOOK, "music_under": 20})
        else: ff("-i", silent, "-i", os.path.join(d, f["sound"]), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{f['seconds']:.3f}", "-movflags", "+faststart", last, what="laying the sound")
    up = f["h"] > f["w"]; S = list(range(FPS // 2, n, FPS)); per = 24 if up else 20; P2 = [sheet(d, [(P[x], f"{x / FPS:.1f} s") for x in S[k:k + per]], 8 if up else 5, 220 if up else 370, f"film v{v}, part {k // per + 1}") for k in range(0, len(S), per)]; bad = B.seen_by_code(P, [], FPS); B.tidy(d, 2); res = {}
    for g in job.gives: k = job.run.Q[g]["kind"]; res[g] = content(f"Version {v}: {f['seconds']:.1f} s, {f['w']} x {f['h']}" + (", with " + ("the footage's own sound" if f["footage"] else "the voice") if f["sound"] else ", without sound") + ("; laid under it: " + "; ".join([*told, *([mus] if mus != "none" else [])]) if told or mus != "none" else "") + ".", [last], {"film_file": last, "version": v}) if k == "video" else content("One picture for every second.", P2) if k == "list" else content("What code saw in every picture (it does not know what is meant):\n" + ("\n".join("- " + b for b in bad) or "- nothing"))
    return {**res, "said": f"Version {v}: {f['seconds']:.1f} s"}
