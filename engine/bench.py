# THE WORKBENCH OF ONE AGENT THAT MAKES A WHOLE PICTURE BY ITSELF (25 December 2026, the owner: "try assigning opus for that job. It will itself handle the job 100%").
# The agent looks at a film it is given (any second, any size, consecutive pictures), writes the page that draws its own picture, has it filmed, sees its own stills beside the film's
# at the same second, corrects, and keeps a log of its work. It calls these tools itself, as often as it wants, until it says that it is done (the step: engine/flow_tools_bench.py).
# They run beside the agent (engine/tools.py), not in the app: a new version of this file counts from the next agent on, without closing the app.
#   HOME of a video's bench: Made/workbench/ in the video's folder
#     bench.json  what it works on      page/    the page it writes, with its pictures       kept/     every version of every file it wrote
#     looked/     every picture it saw  frames/  the filmed pictures, by the page's state     calls.jsonl  every call   messages.jsonl  the tokens   log.jsonl  its production record
import base64, concurrent.futures, glob, hashlib, io, json, math, os, re, shutil, subprocess, sys, time
import safe, places
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); W, H = 1920, 1080; WIDE = 1560
class No(ValueError): """the agent asked for something that cannot be: told to it in plain words"""
EXTRA, LINES, REMIND = {}, {}, 25                                              # another bench on the same tools (engine/bench_talk.py) adds its own here: its tools, the words over its pictures, after how many calls the record is asked for
def home(video, agent=None):
    """agent: a video of raw talk has a bench for each agent (engine/bench_talk_work.py made its folder)"""
    top = bench_of(video); t = os.path.join(top, str(agent or ""))
    if agent and os.path.isdir(t): return t
    os.makedirs(top, exist_ok=True); return top
def bench_of(video):
    """the workbench of a video lies with the things its agents make; one of no video (a trial by hand) in the app's memory"""
    n = os.path.basename(str(video)); v = places.video(n); return os.path.join(v, places.MADE, "workbench") if v else os.path.join(places.STATE, "workbench", re.sub(r"[^\w \-().]", "_", n))
def dims(d): S = safe.read_json(os.path.join(d, "bench.json"), {}) or {}; return int(S.get("w") or W), int(S.get("h") or H)

s_, n_, b_ = {"type": "string"}, {"type": "number"}, {"type": "boolean"}; many = {"type": "array", "items": n_, "maxItems": 16}
WHEN = {"at": {**many, "description": "seconds, each one picture (at most 16)"}, "from": {**n_, "description": "with to: consecutive pictures, to see how something moves"}, "to": n_, "count": {**n_, "description": "how many pictures between from and to (at most 16; left out: every picture of the film, as far as 16 go)"}, "crop": {**many, "description": "[x, y, width, height] in the 1920 x 1080 picture: only that part, enlarged"}, "large": {**b_, "description": "each picture for itself and as large as it can be seen (at most 4)"}}
def spec(name, about, must=(), **p): return {"name": name, "description": about, "inputSchema": {"type": "object", "required": list(must), "properties": p}}
TOOLS = [
    spec("reference", "See the reference film at any second. One second alone is shown large; several side by side; from and to give consecutive pictures (it has 25 a second), which is how you see how things move, ease and blur.", **WHEN),
    spec("words", "The words spoken in the sound, each with the second it begins and ends.", **{"from": n_, "to": n_}),
    spec("files", "What lies in your page's folder."),
    spec("read", "Read a file of your page's folder (or some of its lines).", ["file"], file=s_, from_line=n_, to_line=n_),
    spec("write", "Write a file of your page's folder, whole. The film's page is index.html; as many other files (.js, .css, .json, .svg, .html) as you like, in folders too.", ["file", "text"], file=s_, text=s_),
    spec("change", "Change places in a file: each old text must be there exactly once (or say all).", ["file", "changes"], file=s_, changes={"type": "array", "items": {"type": "object", "required": ["old", "new"], "properties": {"old": s_, "new": s_, "all": b_}}}),
    spec("draw", "Makes picture files (PNG, see-through where the page draws nothing) from a page of yours, once, so that the film only has to show them: for what is too heavy to be computed for every picture of the film, like a lit thing in three dimensions. "
         "page: the file; to: the name of the PNG; width, height; query: what stands behind the ? of its address; at: several seconds for seek(t), then to gets a number for each (name_000.png, name_001.png ...); first: the number the first of them gets. One call has 10 minutes: try one picture first and see how long it takes. many: a list of {to, width, height, query, at} from the same page. You are shown what came out.", ["page"], page=s_, to=s_, width=n_, height=n_, query=s_, first=n_, at={"type": "array", "items": n_, "maxItems": 240}, many={"type": "array", "items": {"type": "object"}, "maxItems": 24}),
    spec("shelf", "Finished pictures of grey clay things that the app has (PNG, see-through). Nobody has to use them. No names: you see the shelf. names: these are copied into your page's folder, into shelf/.", names={"type": "array", "items": s_}),
    spec("look", "See your own picture at any second, the way it will be filmed, with the reference's picture of the same second above it (beside: false = only yours). Same ways to ask as for the reference. who: black = the version with the black place.", **WHEN, beside=b_, who={"enum": ["green", "black"]}),
    spec("film", "Films every picture of your page, whole or from second to second (about 1 to 2 minutes for the whole when a picture is light), and tells what code saw in them: standstills, single wrong pictures, empty ones, letters cut off by the edge. After it, look is fast until you change a file. What is filmed is kept: called again it goes on where it was.", **{"from": n_, "to": n_}),
    spec("log", "The production record of the film, like the one an editor keeps beside a cut: an entry whenever something was made, compared or changed; at least one for every moment. kind: the sort of work, in two or three words, the same words for the same sort. moment: a short name. seconds: which seconds of your film. made: what stands there now. reference: the seconds of the reference it answers to. checked: what was compared and the result. changed: what is different since. read: true = the whole record.",
         kind=s_, moment=s_, seconds=s_, made=s_, reference=s_, checked=s_, changed=s_, read=b_)]
NAMES = [t["name"] for t in TOOLS]

# ---------- small things ----------
def say(t, *pics): return {"content": [{"type": "text", "text": t}] + [{"type": "image", "data": base64.b64encode(p).decode(), "mimeType": "image/jpeg"} for p in pics]}
def line(d, name, x):
    with open(os.path.join(d, name), "a", encoding="utf-8") as h: h.write(json.dumps(x, ensure_ascii=False) + "\n")
def lines(d, name):
    try:
        with open(os.path.join(d, name), encoding="utf-8") as h: return [json.loads(l) for l in h if l.strip()]
    except OSError: return []
def inside(d, f):
    root = os.path.join(d, "page"); p = os.path.abspath(os.path.join(root, str(f or "").replace("\\", "/").lstrip("/")))
    if not f or os.path.commonpath([os.path.normcase(root), os.path.normcase(p)]) != os.path.normcase(root) or p == root: raise No(f"'{f}' is not a file inside your page's folder")
    return p
def page_files(d): root = os.path.join(d, "page"); return sorted(os.path.relpath(f, root).replace("\\", "/") for f in glob.glob(os.path.join(glob.escape(root), "**", "*"), recursive=True) if os.path.isfile(f))
def state(d):
    """the page as it is now, as a short mark: any changed file is another one"""
    h = hashlib.sha1()
    for f in page_files(d):
        h.update(f.encode())
        with open(os.path.join(d, "page", f), "rb") as q: h.update(hashlib.sha1(q.read()).digest())
    return h.hexdigest()[:12]
def seconds_of(d, a):
    """-> the picture numbers that are asked for, from 0"""
    S = safe.read_json(os.path.join(d, "bench.json"), {}); fps, last = S["fps"], int(S["seconds"] * S["fps"]) - 1; put = lambda t: max(0, min(last, round(float(t) * fps)))
    if a.get("from") is not None and a.get("to") is not None:
        x, y = put(a["from"]), put(a["to"]); y = max(x, y); n = max(2, min(16, int(a.get("count") or y - x + 1))); return sorted({round(x + (y - x) * k / (n - 1)) for k in range(n)})
    at = a.get("at") or ([a["from"]] if a.get("from") is not None else None)
    if not at: raise No("say at (seconds), or from and to")
    return [put(t) for t in at][:16]
def ffmpeg(*a):
    p = subprocess.run(["ffmpeg", "-y", "-v", "error", "-nostdin", *map(str, a)], capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if p.returncode: raise No("ffmpeg: " + p.stderr[-300:])
def ref_pictures(d, F):
    S = safe.read_json(os.path.join(d, "bench.json"), {}); r = os.path.join(d, "ref"); os.makedirs(r, exist_ok=True); name = lambda f: os.path.join(r, f"f{f + 1:05d}.jpg"); todo = [f for f in dict.fromkeys(F) if not os.path.isfile(name(f))]
    with concurrent.futures.ThreadPoolExecutor(4) as X: list(X.map(lambda f: ffmpeg("-ss", f"{max(0, (f - .5) / S['fps']):.4f}", "-i", S["video"], "-frames:v", "1", "-q:v", "2", "-threads", "2", name(f)), todo))
    return {f: name(f) for f in F}
def board(cells, cols, w):
    """[[(file, label), ...] rows] -> one picture"""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype("arialbd.ttf", 15); I = [[(p if isinstance(p, Image.Image) else Image.open(p)).convert("RGB") for p, _ in r] for r in cells]; q = I[0][0]; h = round(w * q.height / q.width); s = Image.new("RGB", (cols * (w + 4), len(cells) * (h + 22)), (60, 20, 60)); d = ImageDraw.Draw(s)
    for y, (r, P) in enumerate(zip(cells, I)):
        for x, ((_, t), p) in enumerate(zip(r, P)): s.paste(p.resize((w, h), Image.LANCZOS), (x * (w + 4) + 2, y * (h + 22) + 20)); d.text((x * (w + 4) + 5, y * (h + 22) + 2), t, font=f, fill=(255, 230, 0))
    return s
def jpg(d, im, what):
    b = io.BytesIO(); im.save(b, "JPEG", quality=88); L = os.path.join(d, "looked"); os.makedirs(L, exist_ok=True); n = len(os.listdir(L)) + 1
    with open(os.path.join(L, f"{n:04d} {what}.jpg"), "wb") as h: h.write(b.getvalue())
    return b.getvalue()
def cropped(f, c, size=(W, H)):
    from PIL import Image
    W, H = size
    im = Image.open(f).convert("RGB")
    if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS)
    if c:
        if len(c) != 4 or c[2] < 8 or c[3] < 8: raise No("crop is [x, y, width, height]")
        x, y = max(0, min(W - 8, c[0])), max(0, min(H - 8, c[1])); im = im.crop((int(x), int(y), int(min(W, x + c[2])), int(min(H, y + c[3]))))
    return im
def shown(d, rows, F, a, what):
    """rows: [(name, {picture number: file})] -> the pictures the agent sees"""
    fps = safe.read_json(os.path.join(d, "bench.json"), {})["fps"]; c = a.get("crop"); size = dims(d); up = size[1] > size[0]; cell = lambda name, P, f: (cropped(P[f], c, size), f"{name} {f / fps:.2f} s")
    if a.get("large") or len(F) == 1: return [jpg(d, board([[cell(n, P, f)] for n, P in rows], 1, (820 if up and not (c and c[2] > c[3]) else WIDE) if len(rows) == 1 else 620 if up else 1240), what) for f in F[:4]]
    cols = min(len(F), 2 if len(F) in (2, 4) and len(rows) == 1 else 3 if len(F) <= 6 or len(F) == 9 else 4)
    if up: cols = min(len(F), 4 if len(F) in (4, 7, 8) else 6 if len(F) > 8 else 5)
    w = WIDE // cols - 4; out = []; step = cols * ((3 if up else 4) if len(rows) == 1 else 2)
    for k in range(0, len(F), step): out.append(jpg(d, board([[cell(n, P, f) for f in F[i:i + cols]] for i in range(k, min(k + step, len(F)), cols) for n, P in rows], cols, w), what))
    return out

# ---------- the camera ----------
def camera(d, page, shots, w=None, h=None, who="", clear=False, probe=0, query="", moves=False, wait=900, measure=(), scale=1):
    """shots: [{t, file}] -> {ms, said, letters, measured}. measure: seconds for which the page's own window.measure(t) is asked, before the pictures"""
    import tempfile
    t0 = time.time(); w, h = w or dims(d)[0], h or dims(d)[1]
    with open(page, encoding="utf-8", errors="replace") as q: gpu = bool(re.search(r"<meta[^>]+name=[\"']camera[\"'][^>]+gpu", q.read(20000)))
    f = os.path.join(tempfile.gettempdir(), f"bench_{os.getpid()}_{time.time_ns()}.json"); safe.write_json(f, {"page": page, "w": int(w), "h": int(h), "who": who, "clear": clear, "gpu": gpu, "probe": probe, "query": query, "moves": moves, "shots": shots, "measure": list(measure), "scale": scale, "by": os.getpid()}, None)
    q = subprocess.Popen(["node", os.path.join(HERE, "bench_shot.mjs"), f], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    try: o, e = q.communicate(timeout=max(5, wait)); p = subprocess.CompletedProcess([], q.returncode, o, e)
    except subprocess.TimeoutExpired:                                          # with the browser it started
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(q.pid)], capture_output=True) if os.name == "nt" else q.kill(); q.communicate()
        n = sum(os.path.isfile(s["file"]) and os.path.getmtime(s["file"]) >= t0 for s in shots); raise No(f"the time was up after {wait / 60:.0f} minutes: {n} of {len(shots)} pictures are done and lie in the folder ({wait / max(1, n):.0f} seconds each)" + (f". Ask again only for the ones that are missing: the first is {os.path.basename(shots[n]['file'])}" if 0 < n < len(shots) else "") + ". Fewer rays, a smaller picture or fewer pictures make it quicker; a page that is filmed only shows what draw has drawn")
    finally: os.remove(f)
    try: r = json.loads(p.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError): raise No("the browser broke: " + (p.stderr or "")[-400:])
    if p.returncode: raise No("\n".join(r["said"]))
    return r
def index(d):
    f = os.path.join(d, "page", "index.html")
    if not os.path.isfile(f): raise No("there is no index.html yet")
    return f
def mine(d, F, who="green", probe=0, most=None):
    """the pictures of the page as it is now, filmed as far as they are not there yet -> ({number: file}, what the page said, letters, seconds a picture)"""
    page = index(d); r = os.path.join(d, "frames", state(d), who); os.makedirs(r, exist_ok=True); fps = safe.read_json(os.path.join(d, "bench.json"), {})["fps"]; name = lambda f: os.path.join(r, f"f{f + 1:05d}.jpg"); todo = [f for f in dict.fromkeys(F) if not os.path.isfile(name(f))]; said, letters, t0 = [], [], time.time()
    if todo:
        n = 3 if len(todo) > 40 else 1; parts = [todo[k * len(todo) // n:(k + 1) * len(todo) // n] for k in range(n)]
        with concurrent.futures.ThreadPoolExecutor(n) as X:
            for x in X.map(lambda P: camera(d, page, [{"t": round(f / fps, 5), "file": name(f)} for f in P], who=who, probe=probe, moves=True), parts): said += [q for q in x["said"] if q not in said]; letters += x["letters"]
    return {f: name(f) for f in F}, said, letters, (time.time() - t0) / max(1, len(todo))
def tidy(d, keep=3):
    """the filmed pictures of old states of the page are let go; the last ones stay"""
    L = sorted(glob.glob(os.path.join(glob.escape(d), "frames", "*")), key=os.path.getmtime)
    for f in L[:-keep]: shutil.rmtree(f, ignore_errors=True)

# ---------- what code sees in every picture ----------
def seen_by_code(P, letters, fps):
    """P: files in their order (with their numbers)"""
    import numpy as np
    from PIL import Image
    F = sorted(P); A = np.stack([np.asarray(Image.open(P[f]).convert("L").resize((192, 108), Image.BOX), np.float32) for f in F]); out = []; t = lambda f: f"{f / fps:.2f}"
    if len(F) > 2:
        D = np.abs(np.diff(A, axis=0)); m, top = D.mean((1, 2)), D.max((1, 2)); k = 0
        while k < len(top):
            j = k
            while j < len(top) and top[j] < 3: j += 1
            if j - k >= .5 * fps: out.append(f"{t(F[k])}-{t(F[j])} s: nothing at all moves")
            k = max(j, k + 1)
        for i in range(1, len(F) - 1):
            back = np.abs(A[i + 1] - A[i - 1]).mean()
            if m[i - 1] > 6 and m[i] > 6 and back < .35 * min(m[i - 1], m[i]): out.append(f"{t(F[i])} s: one single picture unlike the ones before and after it")
    k = 0; flat = A.std((1, 2)) < 1.5
    while k < len(F):
        j = k
        while j < len(F) and flat[j]: j += 1
        if j - k >= 3: out.append(f"{t(F[k])}-{t(F[j - 1])} s: the picture is empty (one even colour)")
        k = max(j, k + 1)
    cut = {}
    for s, L in sorted(letters):
        for w, x, y, a, b, gone in L:
            if gone > .04: cut.setdefault(w, []).append((s, gone))
    for w, L in cut.items():
        if len(L) >= 2: out.append(f"{L[0][0]:.2f}-{L[-1][0]:.2f} s: the letters \"{w}\" are cut by the edge (up to {max(g for _, g in L):.0%} of them outside)")
    return out

# ---------- the tools ----------
def reference(d, a): F = seconds_of(d, a); return say(f"{LINES.get('reference', 'The reference')}, {len(F)} picture{'s' * (len(F) > 1)}.", *shown(d, [(LINES.get("reference", "reference"), ref_pictures(d, F))], F, a, "reference"))
def words(d, a):
    S = safe.read_json(os.path.join(d, "bench.json"), {}); L = safe.read_json(S["words"], []); x, y = float(a.get("from") or 0), float(a.get("to") or 1e9); return say("\n".join(f"{b:.2f}-{e:.2f}  {w}" for w, b, e, *_ in L if e >= x and b <= y) or "nothing is said there")
def files(d, a): return say("\n".join(f"{f}  {os.path.getsize(os.path.join(d, 'page', f)):,} bytes" for f in page_files(d)) or "nothing yet")
def read(d, a):
    with open(inside(d, a["file"]), encoding="utf-8", errors="replace") as h: L = h.read().split("\n")
    x, y = max(1, int(a.get("from_line") or 1)), min(len(L), int(a.get("to_line") or len(L))); n = 0
    for k in range(x, y + 1):
        n += len(L[k - 1]) + 1
        if n > 45000: y = max(x, k - 1); break
    return say(f"{a['file']}, lines {x} to {y} of {len(L)}\n" + "\n".join(L[x - 1:y])[:60000])
def keep(d, f, t):
    p = inside(d, f)
    if not re.search(r"\.(html|js|mjs|css|json|svg|txt|glsl)$", p, re.I): raise No("only text files are written: .html .js .css .json .svg .glsl .txt. A picture comes from draw or from the shelf")
    os.makedirs(os.path.dirname(p), exist_ok=True); safe.write_text(p, t); k = os.path.join(d, "kept"); os.makedirs(k, exist_ok=True); safe.write_text(os.path.join(k, f"{len(os.listdir(k)) + 1:04d} {f.replace('/', '~')}"), t)
def write(d, a): keep(d, a["file"], a["text"]); return say(f"{a['file']} is written ({len(a['text']):,} letters)")
def change(d, a):
    with open(inside(d, a["file"]), encoding="utf-8") as h: t = h.read()
    C = a["changes"]; C = json.loads(C) if isinstance(C, str) else C
    for k, c in enumerate(C, 1):
        n = t.count(c["old"])
        if not n or n > 1 and not c.get("all"): raise No(f"change {k}: the old text is there {n} times. Nothing was changed. It begins: {c['old'][:80]!r}")
        t = t.replace(c["old"], c["new"])
    keep(d, a["file"], t); return say(f"{len(C)} place{'s' * (len(C) > 1)} changed in {a['file']}")
def draw(d, a):
    from PIL import Image
    page = inside(d, a["page"]); L = a.get("many") or [a]; L = json.loads(L) if isinstance(L, str) else L; made, said, t0 = [], [], time.time()
    if not os.path.isfile(page): raise No(f"there is no {a['page']}")
    with safe.heavy("drawing pictures for a film", sort="stills"):
        for x in L:
            to = str(x.get("to") or ""); w, h = int(x.get("width") or a.get("width") or 1000), int(x.get("height") or a.get("height") or 1000); at = x.get("at") or None
            if not to.lower().endswith(".png"): raise No("to is the name of a PNG, like things/tower.png")
            if w * h > 16_000_000: raise No("that is too large: at most 16 million points")
            base = inside(d, to); os.makedirs(os.path.dirname(base), exist_ok=True); shots = [{"t": t, "file": f"{base[:-4]}_{k:03d}.png"} for k, t in enumerate(at, int(x.get("first") or a.get("first") or 0))] if at else [{"t": 0, "file": base}]
            r = camera(d, page, shots, w, h, clear=True, query=str(x.get("query") or ""), wait=600 - (time.time() - t0)); said += [q for q in r["said"] if q not in said]; made += [s["file"] for s in shots]
    cells = []
    for f in made if len(made) <= 12 else [made[round(k * (len(made) - 1) / 11)] for k in range(12)]:
        im = Image.open(f).convert("RGBA"); q = Image.new("RGBA", im.size, (150, 150, 158, 255)); q.alpha_composite(im); q = q.convert("RGB"); q.thumbnail((900, 900)); z = Image.new("RGB", (900, 900), (90, 90, 96)); z.paste(q, ((900 - q.width) // 2, (900 - q.height) // 2)); cells.append((z, os.path.relpath(f, os.path.join(d, "page")).replace("\\", "/")))
    cols = 1 if len(cells) == 1 else 2 if len(cells) in (2, 4) else 3 if len(cells) <= 9 else 4
    return say(f"{len(made)} picture{'s' * (len(made) > 1)} drawn in {time.time() - t0:.0f} seconds: {', '.join(c[1] for c in cells)}" + (" ..." if len(made) > len(cells) else "") + ("\nThe page said: " + " | ".join(said) if said else ""), jpg(d, board([cells[k:k + cols] for k in range(0, len(cells), cols)], cols, 900 if cols == 1 else WIDE // cols - 4), "drawn"))
def shelf(d, a):
    from PIL import Image
    S = os.path.join(APP, "resources", "files", "objects"); F = sorted(glob.glob(os.path.join(glob.escape(S), "clay-*.png")))
    if a.get("names"):
        to = os.path.join(d, "page", "shelf"); os.makedirs(to, exist_ok=True); got = []
        for n in a["names"]:
            f = os.path.join(S, os.path.basename(str(n)).removesuffix(".png") + ".png")
            if not os.path.isfile(f): raise No(f"there is no {n} on the shelf")
            shutil.copyfile(f, os.path.join(to, os.path.basename(f))); w, h = Image.open(f).size; got.append(f"shelf/{os.path.basename(f)} ({w} x {h})")
        return say("In your folder now: " + ", ".join(got))
    out = []
    for k in range(0, len(F), 40):
        cells = []
        for f in F[k:k + 40]: im = Image.open(f).convert("RGBA"); q = Image.new("RGBA", im.size, (225, 225, 230, 255)); q.alpha_composite(im); q = q.convert("RGB"); q.thumbnail((300, 300)); z = Image.new("RGB", (300, 300), (225, 225, 230)); z.paste(q, ((300 - q.width) // 2, (300 - q.height) // 2)); cells.append((z, os.path.basename(f)[5:-4]))
        out.append(jpg(d, board([cells[j:j + 8] for j in range(0, len(cells), 8)], 8, 190), "shelf"))
    return say("The shelf. Every name begins with clay- (clay-man, clay-man-turned ...).", *out)
def look(d, a):
    F = seconds_of(d, a); who = a.get("who") or "green"; P, said, _, _ = mine(d, F, who); rows = ([("reference", ref_pictures(d, F))] if a.get("beside") is not False else []) + [("yours", P)]
    return say(("The reference above, yours below." if len(rows) > 1 else "Yours.") + ("\nThe page said: " + " | ".join(said) if said else ""), *shown(d, rows, F, a, "own"))
def film(d, a):
    S = safe.read_json(os.path.join(d, "bench.json"), {}); fps, n = S["fps"], int(S["seconds"] * S["fps"]); x, y = max(0, round(float(a.get("from") or 0) * fps)), min(n, round(float(a.get("to") or 1e9) * fps) + 1); F = list(range(x, y)); t0 = time.time(); P, said, letters = {}, [], []; now = state(d); tidy(d)
    known = os.path.join(d, "frames", now, "letters.json"); had = safe.read_json(known, []) or []
    with safe.heavy("filming a page", sort="stills"):
        for k in range(0, len(F), 240):
            if time.time() - t0 > 400: break
            p, s, l, _ = mine(d, F[k:k + 240], probe=4); P.update(p); said += [q for q in s if q not in said]; letters += l
    had += letters; safe.write_json(known, had, None); done = max(P); bad = seen_by_code(P, [l for l in had if x / fps - .01 <= l[0] <= done / fps + .01], fps)
    return say(f"Filmed {x / fps:.2f} to {done / fps:.2f} s in {time.time() - t0:.0f} seconds." + (f" The time was up: call film again, it goes on after {done / fps:.2f} s." if done < F[-1] else "") + ("\nThe page said: " + " | ".join(said) if said else "") + "\nWhat code saw in every picture (it does not know what is meant):\n" + ("\n".join("- " + b for b in bad[:60]) or "- nothing wrong"))
FIELDS = ("moment", "row", "seconds", "looked_at", "made", "reference", "checked", "changed")
def log_text(d): return "\n\n".join(f"{k}. {x['at']} | {x.get('kind') or '?'}" + "".join(f"\n   {f.replace('_', ' ')}: {x[f]}" for f in FIELDS if x.get(f)) for k, x in enumerate(lines(d, "log.jsonl"), 1))
def log(d, a):
    if a.get("read"): return say(log_text(d) or "nothing yet")
    if not a.get("kind") or not any(a.get(f) for f in FIELDS[2:]): raise No("an entry needs kind, and what was made, checked or changed")
    line(d, "log.jsonl", {"at": time.strftime("%H:%M:%S"), "t": round(time.time(), 1), "kind": str(a["kind"]), **{f: str(a[f]) for f in FIELDS if a.get(f)}}); return say(f"kept: entry {len(lines(d, 'log.jsonl'))}")
def do(name, a, who):
    """one call of the agent. who: "Flow [video, agent]" (engine/flow_work.py)"""
    d = home(*json.loads(who.split(" ", 1)[1])[:2]); t = time.time(); err = ""; busy = os.path.join(d, "busy.json"); safe.write_json(busy, {"t": t, "tool": name}, None)
    try: r = (EXTRA.get(name) or globals()[name])(d, a)
    except No as e: err = str(e)
    except Exception as e: import traceback; traceback.print_exc(file=sys.stderr); err = f"{type(e).__name__}: {e}"
    finally:
        try: os.remove(busy)
        except OSError: pass
    if err: r = {"content": [{"type": "text", "text": "Refused: " + err}], "isError": True}
    C, L = lines(d, "calls.jsonl"), lines(d, "log.jsonl"); since = sum(c["t"] > (L[-1]["t"] if L else 0) and c["tool"] not in ("words", "files", "read") for c in C)
    if not err and name != "log" and since >= REMIND: r["content"].append({"type": "text", "text": f"(The production record has no entry since {since} calls.)"})
    small = {k: (v if len(json.dumps(v, ensure_ascii=False)) < 400 else f"({len(json.dumps(v, ensure_ascii=False)):,} letters)") for k, v in a.items()}
    line(d, "calls.jsonl", {"at": time.strftime("%H:%M:%S"), "t": round(t, 1), "seconds": round(time.time() - t, 1), "tool": name, "asked": small, "pictures": sum(c["type"] == "image" for c in r["content"]), "letters_back": sum(len(c.get("text", "")) for c in r["content"]), **({"refused": err[:600]} if err else {})}); return r
