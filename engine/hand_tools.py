# The app's own tools of an agent with hands and of a project's chat (engine/hands.py): searching the free libraries, downloading into the project's Materials, watching a video, comparing two.
# They work here, beside the agent (engine/tools.py starts this). HANDS = {project, video, folder} says whose they are. What is downloaded is checked by its content and written anew by this PC.
import os, re, sys, json, time, base64, shutil, hashlib, subprocess, tempfile, threading, concurrent.futures
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "tools")]
import places, safe
ME = json.loads(os.environ.get("HANDS") or "{}"); KINDS = ["clip", "sticker", "meme", "photo", "map", "icon", "sound", "music"]; HEARD = ("sound", "music")
TOOLS = [
    {"name": "search_online", "description": "Search free libraries on the internet for something a video needs: clip (short moving clips: Tenor, Giphy), sticker (moving, see-through), meme (meme pictures), photo, map, icon (see-through pictures), sound (sound effects), music. words: 1 to 4 plain English words work best; try other words when nothing fits. Pictures come as one numbered sheet, sounds as a numbered list. Take one with download (n). For anything these libraries lack use WebSearch and download by url.",
     "inputSchema": {"type": "object", "required": ["words", "kind"], "properties": {"words": {"type": "string"}, "kind": {"enum": KINDS}}}},
    {"name": "download", "description": "Download into the project's materials, checked and ready to use, with where it came from noted. n: a number of your searches with search_online (a list takes several), or url: the direct address of a picture, clip, sound or piece of music (a page of YouTube works for sound, music and clips when YouTube allows it), a list takes several. Several files: ALL in ONE call as a list, then they load side by side; separate calls wait for one another. What hangs is given up after about a minute: take another one. kind is needed with url. name: a few words for the file (with a list of url also a list, one for each). Answers the file, its size or length, and for sounds the measured loudness (nobody can listen here).",
     "inputSchema": {"type": "object", "properties": {"n": {"type": ["integer", "array"], "items": {"type": "integer"}}, "url": {"type": ["string", "array"], "items": {"type": "string"}}, "kind": {"enum": KINDS}, "name": {"type": ["string", "array"], "items": {"type": "string"}}}}},
    {"name": "watch_video", "description": "Watch a video file. Without from/to: its size, length, cuts, spoken words with seconds, measured sound, and stills over the whole length. With from and to (one shot is best, at most 60 s): stills close together in that stretch and the measured camera (sideways, up and down, zoom, roll, second by second, how it speeds up and slows down, whether it travels through space or only turns). every: seconds between stills (0.1 shows a quick movement). at: exact seconds, large stills (at most 12).",
     "inputSchema": {"type": "object", "required": ["file"], "properties": {"file": {"type": "string"}, "from": {"type": "number"}, "to": {"type": "number"}, "every": {"type": "number"}, "at": {"type": "array", "items": {"type": "number"}}}}},
    {"name": "compare_videos", "description": "Put a stretch of your own video beside a stretch of the video you learn from, at the same share of their time: stills above each other and both measured cameras side by side. Use it after every try, correct what differs, compare again.",
     "inputSchema": {"type": "object", "required": ["theirs", "mine"], "properties": {"theirs": {"type": "string"}, "theirs_from": {"type": "number"}, "theirs_to": {"type": "number"}, "mine": {"type": "string"}, "mine_from": {"type": "number"}, "mine_to": {"type": "number"}}}},
]
TOOLS.append({"name": "voice", "description": "The only way to a voice: Google's voice service speaks your text. voice: a stock voice name (list: true gives them all). style: how it is spoken, in plain words (who speaks, mood, pace, where it rises). speed: 1.0 is natural. Answers a wav file in your folder and its length, in seconds. words: true also listens to it: every word with the second it begins, and words that were not heard back. That takes a minute or two, so ask for it once, for the take you keep (the same call again with words: true). A long text may be given whole. model: flash (Gemini 3.8 Flash, the usual one) or flash lite (Gemini 3.8 Flash Lite): each has a daily limit of its own, so when one says its limit is reached, go on with the other; all that one speaker says in a video is spoken by one model. The same text and settings are never paid twice. If it says there is no voice now, say so in your answer and make none any other way.",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}, "voice": {"type": "string"}, "style": {"type": "string"}, "speed": {"type": "number", "minimum": 0.5, "maximum": 2}, "model": {"enum": ["flash", "flash lite"]}, "words": {"type": "boolean"}, "list": {"type": "boolean"}}}})
TOOLS.append({"name": "ask_astra", "description": "Ask GPT-6.3 Astra, which can really SEE a video and HEAR its sound (you cannot hear). For when you do not know or are not sure and it needs eyes or ears: what is seen or heard in a stretch, which of several voices fits, whether music covers a voice, what a sound is. question: everything it must know, for it sees nothing else; ask for what is there, not whether something is good. files: videos, sounds or pictures (up to 8). from, to: seconds, only that stretch of them (short stretches are seen best: under a minute; at most five). It decides nothing: you do. A question takes about a minute; ask only what matters. The person sees what was asked and answered.",
              "inputSchema": {"type": "object", "required": ["question"], "properties": {"question": {"type": "string"}, "files": {"type": "array", "items": {"type": "string"}, "maxItems": 8}, "from": {"type": "number"}, "to": {"type": "number"}}}})
TOOLS.append({"name": "studio", "description": "The film studio: films people, armies, fights and places in Minecraft's look from a plain text, film.txt, in which you only pick names (figures, movements, cameras). No game, no code. do: guide (read it first: the whole language on one page) | look (a sheet with stills of every shot, which you see at once, and the faults found by code; draft: true = grey, shots: \"3,4\", at: \"12.3,12.6\", each: stills for a shot) | draft (the grey film draft.mp4) | film (film.mp4 in full size with the voice; only changed shots are filmed again) | still (t: second) | check | log (writes the change log of every shot) | names (everything that can be picked; long) | people (soldiers of any war by picking: words \"list\" shows how). film: path of the text, if not film.txt in your folder.",
              "inputSchema": {"type": "object", "required": ["do"], "properties": {"do": {"enum": list(__import__("studio").DO)}, "film": {"type": "string"}, "draft": {"type": "boolean"}, "shots": {"type": "string"}, "at": {"type": "string"}, "all": {"type": "boolean", "description": "for check: every line that cannot be read, in one go"}, "each": {"type": "integer", "minimum": 1, "maximum": 12}, "t": {"type": "number"}, "words": {"type": "string", "description": "for people: list, or make order.txt"}}}})
NAMES = {t["name"] for t in TOOLS}
VIDEO = {"name": "video", "description": "The videos of this project. do: list | new (title; words: {id of a given text resource: its words}; files: {id of a given resource: path of a file}; keep: {video: an older one, things: [ids]} takes over what that video made, for example its script and its voice, and whoever made it does not work again; run: true starts it at once) | run (video) | state (video: every agent, what it made, what waits for the person) | read (video, thing: the text of one resource) | note (video, thing: what it is about, text: the person's words) | stop (video). Approvals are the person's: they give them on the video's page. Start a video only when the person wants one.",
         "inputSchema": {"type": "object", "required": ["do"], "properties": {"do": {"enum": ["list", "new", "run", "state", "read", "note", "stop"]}, "video": {"type": "string"}, "title": {"type": "string"}, "words": {"type": "object"}, "files": {"type": "object"}, "keep": {"type": "object", "properties": {"video": {"type": "string"}, "things": {"type": "array", "items": {"type": "string"}}}}, "run": {"type": "boolean"}, "thing": {"type": "string"}, "text": {"type": "string"}}}}      # of a project's chat; the app does it (engine/project_chat.py)
class No(ValueError): pass
def say(*parts, bad=False): return {"content": [{"type": "image", "data": base64.b64encode(p).decode(), "mimeType": "image/jpeg"} if isinstance(p, bytes) else {"type": "text", "text": p} for p in parts], **({"isError": True} if bad else {})}
MOST = {"studio": 7200, "voice": 1500, "watch_video": 1500, "compare_videos": 600, "download": 1200, "search_online": 240, "ask_astra": 1500, "ask_model": 900}      # seconds a call may take
def apart(name, a):
    """a call in a process of its own: several work side by side, one that hangs is ended, and nothing is loaded in the process that waits for the agent's orders (on Windows that stands still for good)"""
    d = tempfile.mkdtemp(); q, r = os.path.join(d, "ask.json"), os.path.join(d, "answer.json")
    try:
        safe.write_json(q, {"name": name, "args": a}); p = subprocess.run([sys.executable, os.path.abspath(__file__), q, r], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", timeout=MOST[name], creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); return safe.read_json(r) or say(f"{name} broke: {(p.stderr or '').strip()[-400:]}", bad=True)
    except subprocess.TimeoutExpired: return say(f"{name} did not finish in {MOST[name] // 60} minutes and was ended. Try something smaller.", bad=True)
    finally: shutil.rmtree(d, ignore_errors=True)
def do(name, a):
    try: return {"search_online": searched, "download": downloaded, "watch_video": watched, "compare_videos": compared, "voice": spoken, "ask_astra": asked, "studio": filmed, "ask_model": small}[name](a)
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as e: return say(f"{name}: {str(e)[:500] or type(e).__name__}", bad=True)
def folder(): d = ME.get("folder") or os.getcwd(); os.makedirs(d, exist_ok=True); return d
class once:
    """one process after the other"""
    def __init__(self, f): self.f = f + ".lock"
    def __enter__(self):
        for _ in range(200):
            try: os.close(os.open(self.f, os.O_CREAT | os.O_EXCL)); return
            except FileExistsError:
                if time.time() - os.path.getmtime(self.f) > 10: os.path.exists(self.f) and os.remove(self.f)
                time.sleep(.05)
            except PermissionError: time.sleep(.05)
    def __exit__(self, *a):
        try: os.remove(self.f)
        except OSError: pass
def book(): return os.path.join(folder(), ".search.json")
def noted(L, kind):
    """what was found gets numbers that go on from search to search, so that several searches at once never mix -> [(number, find)]"""
    with once(book()): o = safe.read_json(book(), {}) or {}; n = int(o.get("next") or 1); N = list(enumerate(L, n)); o = {"next": n + len(L), "L": {**dict(list((o.get("L") or {}).items())[-400:]), **{str(k): [x, kind] for k, x in N}}}; safe.write_json(book(), o); return N
def all_at_once(jobs, wait=40):
    """[(name, fn)] side by side; a library that does not answer in time is left out -> [[finds]], [why not]"""
    out, no = [None] * len(jobs), [None] * len(jobs)
    def one(k, name, fn):
        try: out[k] = fn()
        except Exception as e: no[k] = f"{name}: {str(e)[:100]}"
    T = [threading.Thread(target=one, args=(k, *j), daemon=True) for k, j in enumerate(jobs)]; [t.start() for t in T]; end = time.time() + wait; [t.join(max(.1, end - time.time())) for t in T]
    return [x or [] for x in out], [why or f"{jobs[k][0]}: no answer in time" for k, why in enumerate(no) if why or out[k] is None]

# ---------- searching ----------
def drawings(q, kind):
    """Wikimedia Commons with its drawings too (maps, signs, icons as SVG: it gives them as a picture)"""
    import finder as F, finds, urllib.parse as U
    d = F._get_json("https://commons.wikimedia.org/w/api.php?" + U.urlencode({"action": "query", "generator": "search", "gsrsearch": f"{q} filetype:bitmap|drawing", "gsrnamespace": 6, "gsrlimit": 24, "prop": "imageinfo", "iiprop": "url|size", "format": "json", "maxage": int(time.time()) // 600})); out = []
    if d.get("error"): raise No(f"Wikimedia Commons: {d['error'].get('info')}")
    for p in sorted((d.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 0)):
        i = (p.get("imageinfo") or [{}])[0]; u = i.get("descriptionurl")
        if u: out.append({"site": "commons.wikimedia.org", "page": u, "title": re.sub(r"^File:|\.\w+$", "", str(p.get("title", ""))), "url": finds.thumb(u, 2560) if i["url"].lower().endswith(".svg") or i.get("width", 0) > 2560 else i["url"], "small": finds.thumb(u, 400), "w": i.get("width") or 0, "h": i.get("height") or 0, "seconds": 0, "bytes": 0})
    return out
def emoji(q, kind):
    import finder as F; L = F.emoji(q, "picture", 8)[0]; return [{"site": x["site"], "page": x.get("page") or x["url"], "title": x.get("title") or "", "url": x["url"], "small": x["url"], "w": 512, "h": 512, "seconds": 0, "bytes": 0} for x in L]
def searched(a):
    import finds, finder as F
    q, kind = " ".join(str(a.get("words") or "").split()), a.get("kind")
    if not q or kind not in KINDS: raise No("say words and kind (" + ", ".join(KINDS) + ")")
    no = []
    if kind in HEARD:
        def ask(f):
            g, why = f(q + (" sound effect" if f is F.youtube and kind == "sound" else ""), kind)
            if why and not g: raise No(why)
            return g[:12]
        L, no = all_at_once([(f.__name__, lambda f=f: ask(f)) for f in (F.openverse, F.commons, F.archive, F.youtube)]); L = [x for k in range(max(map(len, L), default=0)) for g in L if k < len(g) for x in [g[k]]][:28]
        if not L: return say(f"Nothing for \"{q}\"." + (" " + "; ".join(no) if no else "") + " Try other words.")
        return say(f"{kind} for \"{q}\" (titles and lengths only: nobody has listened):\n" + "\n".join(f"{n}. {x['title']} | {x['length'] or '?'} s | {x['site']} | {x.get('licence_words') or ''}" + (f" | {', '.join(x['tags'][:6])}" if x.get("tags") else "") for n, x in noted(L, kind)) + ("\nNo answer: " + "; ".join(no) if no else ""))
    W = {**{k: list(v) for k, v in finds.SITES.items()}, "map": [drawings, *finds.SITES["photo"][:1]], "icon": [emoji, finds.giphy, drawings], "sticker": [finds.tenor, finds.giphy, emoji], "photo": [finds.SITES["photo"][0], drawings]}[kind]; say_ = q + " map" if kind == "map" and "map" not in q.lower() else q
    fits = lambda x: x["bytes"] <= 60e6 and x["seconds"] <= 60 and (not x["w"] or min(x["w"], x["h"]) >= 120)
    G, no = all_at_once([(getattr(f, "__name__", "library").replace("drawings", "commons").replace("go", "openverse"), lambda f=f: [{**x, "title": F._line(x["title"], 120)} for x in f(say_, "sticker" if kind == "icon" and f is finds.giphy else "photo" if kind == "map" and f is not drawings else kind) if fits(x)][:16]) for f in W]); L = [x for k in range(max(map(len, G), default=0)) for g in G if k < len(g) for x in [g[k]]]
    from PIL import Image, ImageDraw, ImageFont; from concurrent.futures import ThreadPoolExecutor
    tmp = os.path.join(folder(), ".small"); two = kind in ("clip", "sticker"); w, h = (380 if two else 300), 230
    def small(c):
        try:
            p, _ = finds.got(c, tmp, small=True); P = finds.frames(p, 2 if two and finds.length(p) else 1) if p else []
            if not P: return
            im = Image.new("RGB", (w, h), (40, 42, 48)); [im.paste(finds.flat(q_, w // len(P), h - 26), (k * (w // len(P)), 0)) for k, q_ in enumerate(P)]; return im
        except Exception: return
    with ThreadPoolExecutor(6) as X: P = list(X.map(small, L[:24]))
    L = [(c, p) for c, p in zip(L, P) if p][:20]; N = [k for k, _ in noted([c for c, _ in L], kind)] if L else []
    if not L: return say(f"Nothing for \"{q}\"." + (" " + "; ".join(no) if no else "") + " Try other words.")
    cols = 4 if two else 5; S = Image.new("RGB", (cols * w, -(-len(L) // cols) * h), (20, 20, 20)); D = ImageDraw.Draw(S)
    try: f = ImageFont.truetype("arialbd.ttf", 18)
    except OSError: f = ImageFont.load_default()
    for k, (c, p) in enumerate(L): x, y = k % cols * w, k // cols * h; S.paste(p, (x, y)); D.text((x + 6, y + h - 23), f"{N[k]}  {c['title'][:30]}", fill=(255, 220, 60), font=f)
    import eyes; return say(eyes.jpg(S), f"{kind} for \"{q}\":\n" + "\n".join(f"{k}. {c['title'][:90]} | {c['site']}" + (f" | {c['w']}x{c['h']}" if c["w"] else "") + (f" | {c['seconds']:.1f} s" if c["seconds"] else "") for k, (c, _) in zip(N, L)) + ("\nNo answer: " + "; ".join(no) if no else ""))

# ---------- downloading ----------
IN = lambda: __import__("finder").SAFE_IN
def ff(*a, t=600):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-nostdin", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=t)
    if r.returncode: raise No("this PC could not write it anew: " + (r.stderr or "")[-200:])
def written(path, kind, to):
    """the downloaded file written anew, as large as it is good -> [files]"""
    import finder as F; from PIL import Image
    if kind in HEARD: to += ".wav"; ff(*IN(), "-i", path, "-vn", "-map_metadata", "-1", "-t", "60" if kind == "sound" else "900", "-ar", "48000", "-ac", "2", to); return [to]
    if F.media_type(path) == "video": to += ".mp4"; ff(*IN(), "-i", path, "-t", "120", "-map", "0:v:0", "-map", "0:a:0?", "-map_metadata", "-1", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-threads", "6", "-movflags", "+faststart", to); return [to]
    with Image.open(path) as im:
        n = getattr(im, "n_frames", 1)
        if n == 1:
            x = im.convert("RGBA"); x.thumbnail((4096, 4096)); clear = x.getextrema()[3][0] < 250; to += ".png" if clear else ".jpg"; (x if clear else x.convert("RGB")).save(to, **({} if clear else {"quality": 94})); return [to]
    import finds; w = finds.anew(path, to); mov = to + ".mov"; tmp = tempfile.mkdtemp()      # a moving picture: as webp for a web page, and as mov for ffmpeg, both see-through
    try:
        with Image.open(w) as im:
            L = []
            for k in range(im.n_frames): im.seek(k); f = os.path.join(tmp, f"{k:04d}.png"); im.convert("RGBA").save(f); L += [f"file '{f.replace(os.sep, '/')}'", f"duration {int(im.info.get('duration') or 80) / 1000}"]
        open(os.path.join(tmp, "l.txt"), "w").write("\n".join(L + [L[-2]])); ff("-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-vf", "fps=30,format=rgba", "-c:v", "png", "-threads", "6", mov)
    finally: shutil.rmtree(tmp, ignore_errors=True)
    return [w, mov]
def loud(f):
    import finder as F, numpy as np
    s = F.sound_facts(f); _, env, step = F.envelope(f); n = max(1, int((5 if s["length"] > 20 else .5) / step)); L = [round(float(20 * np.log10(np.sqrt((env[k:k + n] ** 2).mean()) + 1e-6))) for k in range(0, len(env), n)][:60]
    return f"{s['length']} s, {s.get('lufs')} LUFS, peak {s.get('peak')} dB, begins to sound at {s.get('starts_at')} s, loudest at {s.get('peak_at')} s; dB every {'5' if s['length'] > 20 else '0.5'} s: {' '.join(map(str, L))}" if not s.get("silent") else "it is silent"
def downloaded(a):
    import finder as F, finds, project_files as PF
    n = a.get("n")
    if n is not None:
        o = (safe.read_json(book(), {}) or {}).get("L") or {}; N = n if isinstance(n, list) else [n]; bad = [k for k in N if str(k) not in o]
        if bad: raise No(f"there is no number {bad[0]} in your searches: search again")
        W = [tuple(o[str(k)]) for k in N]
    elif (U := a.get("url") if isinstance(a.get("url"), list) else [a.get("url") or ""]) and all(re.match(r"https?://", str(u).strip()) for u in U) and a.get("kind") in KINDS:
        N = a.get("name") if isinstance(a.get("name"), list) else [a.get("name")] * len(U); W = []
        if len(N) != len(U): raise No(f"{len(U)} addresses and {len(N)} names: one name for each, or one for all")
        for u, name in zip(U, N):
            u = str(u).strip(); y = re.search(r"(?:youtube\.com/(?:watch\?(?:.*&)?v=|shorts/)|youtu\.be/)([\w-]{11})", u); u = f"https://www.youtube.com/watch?v={y[1]}" if y else u; W.append(({"site": "youtube" if y else re.sub(r"^https?://([^/]+).*", r"\1", u), "url": u, "page": u, "title": name or os.path.basename(u.split("?")[0]) or "find", "name": name}, a["kind"]))
    else: raise No("give n (a number of your last search), or url and kind")
    if len(W) > 24: raise No("at most 24 at once")
    def load(w, tmp):
        c, kind = w; p = why = None
        for k in ((kind,) if kind in HEARD or kind == "clip" and c["site"] == "youtube" else ("clip", "picture") if kind == "clip" or c["url"].lower().split("?")[0].endswith((".mp4", ".webm")) else ("picture", "clip")):
            p, why = F.download(c, k, os.path.join(tmp, k))
            if p: break
        return p, why
    T = [tempfile.mkdtemp() for _ in W]; out = []
    try:
        with concurrent.futures.ThreadPoolExecutor(6) as X: L = [X.submit(load, w, d) for w, d in zip(W, T)]      # side by side: one that hangs holds up none of the others
        for (c, kind), tmp, x in zip(W, T, L):
            p, why = x.result()
            if not p: out.append(f"Not loaded: {c['title'][:60]}: {why}"); continue
            name = " ".join(re.sub(r"[^\w\- ]", " ", c.get("name") or (a.get("name") if isinstance(a.get("name"), str) else "") or c["title"] or kind).split())[:50].strip() or kind; G = written(p, kind, os.path.join(tmp, "new")); PF.fits(ME["project"], sum(os.path.getsize(g) for g in G))
            top = places.project(ME["project"], places.FIXED); os.makedirs(top, exist_ok=True)
            with once(os.path.join(tempfile.gettempdir(), "video app " + hashlib.sha1(os.path.abspath(top).encode()).hexdigest()[:12])): R = [finds.keep(ME["project"], c, G[0], name, kind, ME.get("video") or "")]
            first = os.path.join(top, R[0])
            for g in G[1:]: to = os.path.splitext(first)[0] + os.path.splitext(g)[1]; shutil.move(g, to); R.append(to)
            F_ = first.replace("\\", "/")
            if kind in HEARD: what = loud(first)
            elif first.endswith(".mp4"): import eyes; i = eyes.info(first); what = f"{i['w']}x{i['h']}, {i['seconds']} s, {'with sound' if i['has_sound'] else 'no sound'}"
            else:
                from PIL import Image
                with Image.open(first) as im: what = f"{im.width}x{im.height}" + (f", moves ({im.n_frames} pictures); for ffmpeg, see-through: {os.path.splitext(F_)[0]}.mov" if getattr(im, "n_frames", 1) > 1 else ", see-through" if first.endswith(".png") else "")
            out.append(f"{F_}\n  {what}\n  from {c['page']}")
    finally:
        for d in T: shutil.rmtree(d, ignore_errors=True)
    return say("\n".join(out), bad=all(x.startswith("Not loaded") for x in out))

def spoken(a):
    import voice as V, tools
    if a.get("list"): return say("Stock voices: " + ", ".join(f"{v['name']} ({v['about']})" for v in V.service("google").voices()))
    if not a.get("text") or not a.get("voice"): raise No("voice needs text and voice (list: true gives the voices)")
    try: r = V.make(a["text"], a["voice"], a.get("style") or "", float(a.get("speed") or 1), svc=V.service("google", model_name=V.Google.MODELS[1] if a.get("model") == "flash lite" else None), video=ME.get("video") or f"chat of {ME.get('project')}", folder=os.path.join(folder(), "voice"), words=bool(a.get("words")))      # listening is slow: a trial take is only made
    except V.VoiceStopped as e: return say(f"No voice: {e}. Nothing was made; make none any other way." + ("" if e.state != "daily_limit" else f" The other model has a limit of its own: call again with model: \"{'flash' if a.get('model') == 'flash lite' else 'flash lite'}\", for all lines of this speaker."), bad=True)
    if r["dollars"] and os.environ.get("HANDS_SPENT"):                         # called by an agent's own program (engine/own_skill.py): the step pays when it ends
        with open(os.environ["HANDS_SPENT"], "a") as h: h.write(f"{r['dollars']}\n")
    elif r["dollars"]: tools.app("spent", {"dollars": r["dollars"]})
    return say(f"{r['file']}\n  {r['length']} s" + ("\nThe same call with words: true gives the second of every word." if not a.get("words") else "\nWords: ") + " ".join(f"{w['w']}@{w['s']:.2f}" if "s" in w else str(w.get("w")) for w in r.get("words") or []) + (f"\nNot heard back: {' '.join(r['not_heard'])}" if r.get("not_heard") else ""))

def small(a):
    """only for an agent's own program, never a tool an agent is offered: one short question to a model (engine/small.py); the step pays"""
    import small as S; d = folder(); up = os.path.dirname(d); who = os.path.basename(up if os.path.basename(d).startswith("program") else d)
    if not os.environ.get("HANDS_SPENT"): raise No("ask_model is for the program of an agent")
    t, dollars, s, use = S.ask(a["text"], a.get("model") or "haiku", a.get("system") or "", [path_of(f) for f in a.get("pictures") or []], a.get("think", True), a.get("effort"), str(a.get("why") or ""), (ME.get("video") or "other", who))
    with open(os.environ["HANDS_SPENT"], "a") as h: h.write(f"{dollars} {a.get('model') or 'haiku'}\n")
    return {**say(t), "dollars": dollars, "seconds": round(s, 1), "tokens": use}

# ---------- eyes and ears ----------
def asked(a):
    import astra; from flow import Broke
    q = str(a.get("question") or "").strip(); F = [path_of(f) for f in a.get("files") or []][:8]; x, y = a.get("from"), a.get("to")
    if len(q) < 8: raise No("ask a whole question")
    if x and y and y <= x: raise No("to must lie after from")
    for f in F:
        if f.lower().endswith((".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v")):
            import eyes
            if (min(float(y or 1e9), eyes.info(f)["seconds"]) - float(x or 0)) > 301: raise No("at most five minutes at once: give from and to")
    try: said, took = astra.ask(q, F, x, y)
    except (Broke, safe.LimitReached) as e: return say(f"Astra cannot be asked now: {e}. Decide by yourself, by looking and measuring.", bad=True)
    astra.note(folder(), q, F, said, x, y, took)
    if os.environ.get("EDITOR_APP"):
        import tools; tools.app("asked", {})
    return say(said)

# ---------- watching ----------
def path_of(f):
    f = str(f or "").strip().strip('"'); p = f if os.path.isabs(f) else os.path.join(folder(), f)
    if not os.path.isfile(p): raise No(f"there is no file {f}")
    return p
def words_in(W, a, b): return " ".join(f"{w[0]}@{w[1]:.2f}" for w in W if a - .05 <= w[1] < b)
def watched(a):
    import eyes
    f = path_of(a["file"]); i = eyes.info(f); at = a.get("at")
    if at: at = [float(t) for t in at][:12]; return say(eyes.jpg(eyes.sheet(f, at)), "Stills at " + ", ".join(f"{t:.2f}" for t in at) + f" s of {i['seconds']} s.")
    if a.get("from") is None and a.get("to") is None:
        with safe.heavy("watching a video", sort="speech"): o = eyes.facts(f)
        n = min(40, max(8, round(i["seconds"] / 2))); T = [i["seconds"] * (k + .5) / n for k in range(n)]; P = [eyes.jpg(eyes.sheet(f, T[k:k + 20])) for k in range(0, n, 20)]; W = o["words"]; S = []
        for w in W:
            if not S or w[1] - S[-1][1] > .7 or len(S[-1][2]) > 16: S.append([w[1], w[2], []])
            S[-1][1] = w[2]; S[-1][2].append(w[0])
        C = o["cuts"]; e = [0, *C, i["seconds"]]; L = [y - x for x, y in zip(e, e[1:])]
        return say(*P, f"{os.path.basename(f)}: {i['w']}x{i['h']}, {i['fps']} pictures a second, {i['seconds']} s.\n{len(C)} hard cuts" + (f" (a picture stands {min(L):.1f} to {max(L):.1f} s, in the middle {sorted(L)[len(L) // 2]:.1f} s): " + ", ".join(f"{c:.2f}" for c in C[:150]) if C else "") + (f"\nSofter changes: " + ", ".join(f"{x['from']:.2f}-{x['to']:.2f}" for x in o["soft"][:40]) if o["soft"] else "") + "\nTHE SOUND, measured (nobody can hear it here): " + " ".join(o["sound"]) + ("\nTHE WORDS\n" + "\n".join(f"{x:.2f}-{y:.2f} {' '.join(w)}" for x, y, w in S) if S else "") + "\nNow watch single shots with from and to: how they move is only seen there.")
    x, y = max(0, float(a.get("from") or 0)), min(i["seconds"], float(a.get("to") or i["seconds"]))
    if y - x < .1: raise No("to must lie after from")
    if y - x > 60: raise No("at most 60 seconds at once: take one shot, or a few")
    n = max(2, min(40, round((y - x) / float(a["every"])) + 1 if a.get("every") else min(20, max(6, round((y - x) * 4))))); T = [x + (y - x) * k / (n - 1) for k in range(n)]
    P = [eyes.jpg(eyes.sheet(f, T[k:k + 20])) for k in range(0, n, 20)]; cam = eyes.camera(f, x, y)["told"]; k = safe.read_json(os.path.join(eyes.KEPT, eyes.print_of(f), "facts.json"), {}) or {}; w = words_in(k.get("words") or [], x, y); c = [c for c in k.get("cuts") or [] if x < c < y]
    return say(*P, cam + (f"\n\nCuts inside this stretch: {', '.join(f'{q:.2f}' for q in c)} s" if c else "") + (f"\nWords: {w}" if w else ""))
def compared(a):
    import eyes; from PIL import Image
    A, B = path_of(a["theirs"]), path_of(a["mine"]); span = lambda f, q: (float(a.get(q + "_from") or 0), min(eyes.info(f)["seconds"], float(a.get(q + "_to") or 1e9))); (a0, a1), (b0, b1) = span(A, "theirs"), span(B, "mine")
    if min(a1 - a0, b1 - b0) < .2 or max(a1 - a0, b1 - b0) > 60: raise No("each stretch must be between 0.2 and 60 seconds")
    P = []
    for part in (range(0, 6), range(6, 12)):
        s = [k / 11 for k in part]; i, j = eyes.sheet(A, [a0 + (a1 - a0) * q for q in s], 1900 * 6 // 6), eyes.sheet(B, [b0 + (b1 - b0) * q for q in s], 1900); w = max(i.width, j.width); im = Image.new("RGB", (w, i.height + j.height + 12), (255, 220, 60)); im.paste(i, (0, 0)); im.paste(j, (0, i.height + 12)); P.append(eyes.jpg(im))
    x, y = eyes.camera(A, a0, a1), eyes.camera(B, b0, b1); n = 12; near = lambda o, p, q, t: min(o["rows"], key=lambda r: abs(r["t"] - (p + (q - p) * t))); R = []
    for k in range(n + 1): t = k / n; u, v = near(x, a0, a1, t), near(y, b0, b1, t); R.append(f"{t * 100:3.0f}% | {u['x']:+.1f} / {v['x']:+.1f} | {u['y']:+.1f} / {v['y']:+.1f} | {u['zoom']:.3f} / {v['zoom']:.3f} | {u['roll']:+.1f} / {v['roll']:+.1f}")
    top = lambda o: o["told"].split("\n\n")[0]; return say(*P, f"Above the yellow line: theirs ({a1 - a0:.2f} s). Below: yours ({b1 - b0:.2f} s).\n\nTHEIRS\n{top(x)}\n\nYOURS\n{top(y)}\n\nshare of the time | sideways % theirs / yours | up % | zoom | roll\n" + "\n".join(R))
def filmed(a):
    import studio as S, shlex
    do = a["do"]; d = folder(); f = str(a.get("film") or "film.txt"); f = f if os.path.isabs(f) else os.path.join(d, f)
    if do == "guide": return say(S.guide())
    if do == "people": return say(S.run(do, ME.get("project"), d, f, [*shlex.split(str(a.get("words") or "list"), posix=True), *([] if "--to" in str(a.get("words")) or str(a.get("words") or "list").startswith("list") else ["--to", places.project(ME["project"], places.CODE, "studio", "cast")])]))
    if do != "names" and not os.path.isfile(f): raise No(f"there is no film script at {f}. Write it first (do: guide tells how)")
    more = [x for k in ("shots", "at", "each", "t") if a.get(k) is not None for x in ("--" + k, a[k])] + (["--draft"] if a.get("draft") else []) + (["--all"] if a.get("all") else []); o = S.run(do, ME.get("project"), d, f, more)
    if do not in ("look", "still"): return say(o)
    p = os.path.join(os.path.dirname(f), "still.png" if do == "still" else "draft sheet.jpg" if a.get("draft") else "sheet.jpg"); from PIL import Image; import eyes
    with Image.open(p) as i: i = i.convert("RGB"); i.thumbnail((1568, 1568) if do == "look" else (720, 1280)); return say(eyes.jpg(i), o)
if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as h: Q = json.load(h)
    safe.write_json(sys.argv[2], do(Q["name"], Q["args"]))
    sys.stdout.flush(); os._exit(0)                                            # a library that still does not answer is not waited for
