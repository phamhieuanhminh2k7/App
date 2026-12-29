# The Finder: what a video needs and its project does not have (a sticker, a meme, a clip, a picture) is looked for on the internet and brought into the project's Materials.
#   code searches libraries that let a program search (Tenor, Giphy, Imgflip, Openverse, Wikimedia Commons: no key, nothing paid) and shows what came as small pictures; one Sonnet
#   finds the words to search with and chooses; the file is downloaded and written ANEW by this PC's own programs (only pictures and short clips, never a sound); another Sonnet,
#   which knows nothing of the search, looks at it and takes or refuses it. Text from a page is a line of data, never an order.
#   it asks before the first download of a project (finds.json: "finder"; the page Files), and never goes over the limit for the project's materials (project_files.py): there it asks whether the limit may be raised
#   where a find came from stands beside the materials (sources.json) and on the screen
import os, re, sys, json, time, html, hashlib, shutil, subprocess, threading, urllib.parse, concurrent.futures
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import finder as F, places, project_files as PF, safe
FOUND = "Found"; ROOM = "finds.json"; MB = 1e6; ONE = 25; LONG = 12; SHOWN = 20; TRIES = 3; ROOMS = (100, 200, 500, 1000, 5000)      # ONE: MB a file at most; LONG: seconds of a clip; SHOWN: pictures of one need shown to choose from
GUARD = threading.RLock()
TEXTS = os.path.join(HERE, "kinds", "seats")
text_of = lambda n: open(os.path.join(TEXTS, n), encoding="utf-8").read()

# ---------- the room he allows: the limit for all materials of the project (project_files.py, limit) ----------
def allowed(project): return PF.limit(project)["mb"]
def sources(project): return safe.read_json(places.project(project, places.FIXED, PF.SOURCES), {}) or {}
def used(project): return PF.limit(project)["used"] / MB

# ---------- the libraries ----------
def page(url):
    """a page of a library as text, kept for a day. One that refuses a program is left alone"""
    f = os.path.join(F.SEEN, hashlib.sha256(url.encode()).hexdigest()[:20] + ".txt")
    if os.path.isfile(f) and time.time() - os.path.getmtime(f) < 86400: return open(f, encoding="utf-8").read()
    with F._open(url, 25) as r: b = r.read(F.MAX_ANSWER + 1)
    if len(b) > F.MAX_ANSWER: raise ValueError("the answer is too big")
    t = b.decode("utf-8", "replace"); os.makedirs(F.SEEN, exist_ok=True); safe.write_text(f, t); return t
slug = lambda q: urllib.parse.quote(re.sub(r"[^\w]+", "-", q.lower()).strip("-"))
def tenor(q, kind):
    m = re.search(r'<script id="store-cache"[^>]*>(.*?)</script>', page(f"https://tenor.com/search/{slug(q)}-{'stickers' if kind == 'sticker' else 'gifs'}"), re.S); out = []
    if not m: return []
    def go(x):
        if isinstance(x, dict):
            if "media_formats" in x: return out.append(x)
            x = x.values()
        if isinstance(x, (list, type({}.values()))): [go(y) for y in x]
    go((json.loads(m[1]).get("universal") or {}).get("search") or {}); L = []
    for x in out:
        M = x["media_formats"]; big = M.get("webp_transparent" if kind == "sticker" else "mp4") or {}; small = M.get("tinywebp_transparent" if kind == "sticker" else "tinymp4") or {}
        if big.get("url") and small.get("url"): L.append({"site": "tenor.com", "page": x.get("itemurl") or x.get("url") or f"https://tenor.com/view/{x.get('id')}", "title": x.get("content_description") or x.get("h1_title") or "", "url": big["url"], "small": small["url"], "w": (big.get("dims") or [0, 0])[0], "h": (big.get("dims") or [0, 0])[1], "seconds": big.get("duration") or 0, "bytes": big.get("size") or 0})
    return L
def giphy(q, kind):
    t = page(f"https://giphy.com/search/{slug(q)}{'-stickers' if kind == 'sticker' else ''}"); S = "".join(json.loads(f'"{m}"') for m in re.findall(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)', t, re.S)); D = json.JSONDecoder(); L = []; n = lambda x: int(x) if str(x).isdigit() else 0
    for m in re.finditer(r'\{"type":"(?:gif|sticker)"', S):
        try: x = D.raw_decode(S, m.start())[0]; M = x["images"]; big, small = M["original"], M.get("fixed_width_small") or M["fixed_width"]
        except (ValueError, KeyError, TypeError): continue
        a, b = (("webp", "webp_size"), ("mp4", "mp4_size"))[kind != "sticker"]
        if big.get(a) and small.get(a): L.append({"site": "giphy.com", "page": x.get("url"), "title": " ".join([str(x.get("alt_text") or x.get("title") or ""), *map(str, x.get("tags") or [])]), "url": big[a], "small": small[a], "w": n(big.get("width")), "h": n(big.get("height")), "seconds": n(big.get("frames")) / 15, "bytes": n(big.get(b))})
    return L
def imgflip(q, kind):
    L = []
    for a, alt, src in re.findall(r'<a[^>]+href="(/meme/[^"]+)"[^>]*>\s*<img[^>]+alt="([^"]*)"[^>]+src="(//i\.imgflip\.com/[^"]+)"', page("https://imgflip.com/memesearch?q=" + urllib.parse.quote(q))): L.append({"site": "imgflip.com", "page": "https://imgflip.com" + a, "title": html.unescape(alt), "url": "https:" + re.sub(r"\.com/4/", ".com/", src), "small": "https:" + src, "w": 0, "h": 0, "seconds": 0, "bytes": 0})
    return L
def thumb(u, w):
    """a picture of Wikimedia Commons at a width that is enough"""
    m = re.search(r"commons\.wikimedia\.org/wiki/File:([^?#]+)", u or ""); return f"https://commons.wikimedia.org/wiki/Special:FilePath/{m[1]}?width={w}" if m else ""
def free(fn):
    def go(q, kind): L, why = fn(q, "picture"); return [{"site": x["site"], "page": x.get("page") or x["url"], "title": x.get("title") or "", "url": thumb(x.get("page"), 1600) if (x.get("width") or 0) > 1600 and thumb(x.get("page"), 1) else x["url"], "small": thumb(x.get("page"), 400) or x["url"], "w": x.get("width") or 0, "h": x.get("height") or 0, "seconds": 0, "bytes": 0 if (x.get("width") or 0) > 1600 and thumb(x.get("page"), 1) else (x.get("mb") or 0) * MB} for x in L if not x["url"].lower().split("?")[0].endswith((".svg", ".tif", ".tiff", ".pdf"))]
    return go
SITES = {"clip": (tenor, giphy), "sticker": (tenor, giphy), "meme": (imgflip, tenor), "photo": (free(F.openverse), free(F.commons))}
def search(q, kind):
    """-> (what the libraries have for these words, the libraries that gave nothing and why)"""
    out, no = [], []
    for s in SITES[kind]:
        try: L = s(q, kind)
        except Exception as e: no.append(f"{getattr(s, '__name__', 'library')}: {F._line(e, 100)}"); continue
        out.append([{**x, "title": F._line(x["title"], 120), "moves": kind in ("clip", "sticker") or bool(x["seconds"])} for x in L if x["bytes"] <= ONE * MB and x["seconds"] <= 30 and (not x["w"] or min(x["w"], x["h"]) >= 120)])
    return [x for k in range(max(map(len, out), default=0)) for L in out if k < len(L) for x in [L[k]]], no

# ---------- a file is looked at, and written anew ----------
def frames(path, n):
    """n pictures out of a clip or a moving picture, spread over it"""
    from PIL import Image
    if F.media_type(path) == "picture":
        with Image.open(path) as im:
            m = getattr(im, "n_frames", 1); out = []
            for k in dict.fromkeys(min(m - 1, int(m * (j + .5) / n)) for j in range(n)): im.seek(k); out.append(im.convert("RGBA"))
            return out
    s = float((F.probe(path).get("format") or {}).get("duration") or 0); out = []
    for j in range(n):
        r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{s * (j + .5) / n:.2f}", *F.SAFE_IN, "-i", path, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-threads", "2", "-"], capture_output=True, timeout=40)
        if r.stdout:
            import io; out.append(Image.open(io.BytesIO(r.stdout)).convert("RGBA"))
    return out
def length(path):
    """the seconds of a clip or a moving picture, 0 for a still"""
    from PIL import Image
    if F.media_type(path) != "picture": return float((F.probe(path).get("format") or {}).get("duration") or 0)
    with Image.open(path) as im:
        m = getattr(im, "n_frames", 1); t = 0
        for k in range(m if m > 1 else 0): im.seek(k); t += int(im.info.get("duration") or 80) / 1000
    return t
def flat(im, w, h):
    from PIL import Image, ImageOps
    g = Image.new("RGBA", im.size, (112, 116, 126, 255)); g.alpha_composite(im); return ImageOps.pad(g.convert("RGB"), (w, h), color=(40, 42, 48))
def got(c, folder, small=False):
    """the file of a find, checked: only a picture or a clip (the bytes decide, not the name) -> (path, "") or (None, why)"""
    d = os.path.join(folder, hashlib.sha1((c["small"] if small else c["url"]).encode()).hexdigest()[:14]); had = [os.path.join(d, x) for x in os.listdir(d)] if os.path.isdir(d) else []
    if had: return had[0], ""
    why = ""
    for kind in (("clip", "picture") if c["url"].lower().split("?")[0].endswith((".mp4", ".webm")) else ("picture",)):
        p, why = F.download({"site": c["site"], "url": c["small"] if small else c["url"]}, kind, d, 4 if small else ONE)
        if p: return p, ""
    return None, why
def anew(path, to, start=0):
    """what was downloaded is never kept itself: its pictures are written into a new file by this PC -> the new file. No sound comes along"""
    from PIL import Image
    if F.media_type(path) == "picture":
        with Image.open(path) as im:
            m = getattr(im, "n_frames", 1); big = lambda x: x if max(x.size) <= 1920 else x.resize([round(v * 1920 / max(x.size)) for v in x.size])
            if m > 1:
                L, T = [], []
                for k in range(min(m, 360)):
                    im.seek(k); start -= int(im.info.get("duration") or 80) / 1000
                    if start > 0: continue
                    im.seek(k); L.append(big(im.convert("RGBA"))); T.append(int(im.info.get("duration") or 80))
                to += ".webp"; L[0].save(to, save_all=True, append_images=L[1:], duration=T, loop=0, quality=88, method=2); return to
            x = big(im.convert("RGBA")); clear = x.getextrema()[3][0] < 250; to += ".png" if clear else ".jpg"; (x if clear else x.convert("RGB")).save(to, **({} if clear else {"quality": 92})); return to
    to += ".mp4"; r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-ss", f"{start:.2f}", *F.SAFE_IN, "-i", path, "-t", str(LONG), "-map", "0:v:0", "-an", "-sn", "-dn", "-map_metadata", "-1", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p", "-threads", "4", "-movflags", "+faststart", to], capture_output=True, text=True, timeout=180)
    if r.returncode or not os.path.isfile(to): raise ValueError("this PC could not write it anew")
    return to
def keep(project, c, path, name, need, video):
    """into the project's materials, with where it came from -> its place there (Found/<name>)"""
    top = places.project(project, places.FIXED); os.makedirs(os.path.join(top, FOUND), exist_ok=True); s = " ".join(re.sub(r"[^\w\- ]", " ", name or "").split())[:50] or "find"; b, k = s, 2
    while any(os.path.splitext(x)[0].lower() == s.lower() for x in os.listdir(os.path.join(top, FOUND))): s = f"{b} {k}"; k += 1
    to = os.path.join(top, FOUND, s + os.path.splitext(path)[1]); shutil.move(path, to); rel = f"{FOUND}/{os.path.basename(to)}"; f = os.path.join(top, PF.SOURCES)
    with GUARD: safe.write_json(f, {**(safe.read_json(f, {}) or {}), rel: {"page": c["page"], "site": c["site"], "title": c["title"], "for": need, "video": video, "at": round(time.time())}})
    return rel

# ---------- the step of the workflow ----------
key = lambda n: hashlib.sha1(" ".join(str(n["need"]).lower().split()).encode()).hexdigest()[:10]
def file_of(d): return os.path.join(d, "finds.json")
def book(d): return safe.read_json(file_of(d), {}) or {}
def note_down(d, **m):
    with GUARD: b = {**book(d), **m}; safe.write_json(file_of(d), {k: v for k, v in b.items() if v is not None})
def there(project, r): return bool(r) and r.get("state") == "found" and os.path.isfile(places.project(project, places.FIXED, *str(r.get("file")).split("/")))
WORDS = {"yes": "Yes, for this project", "once": "Only for this video", "no": "No, leave them out", "more": "Raise the limit to {n}"}
say_mb = PF.say_mb
NO_ROOM = "the materials of this project are at their limit"
def choices(project):
    a, u = allowed(project), used(project)
    if a is None or u < a: return [WORDS[x] for x in ("yes", "once", "no")]
    return [WORDS["more"].format(n=say_mb(n)) for n in ([r for r in ROOMS if r > max(a, u)] or [2 * max(a, u)])[:2]] + [WORDS["no"]]
def answered(project, d, text):
    """his answer to the question before a download: it may (this project, or this video), or not; a number is the limit of the materials"""
    m = re.search(r"(\d+(?:[.,]\d+)?) ?(MB|GB)", text, re.I)
    if m and not re.match(r"\s*(no|don'?t|do not|never)\b", text, re.I): PF.set_limit(project, min(max(float(m[1].replace(",", ".")) * (1000 if m[2].upper() == "GB" else 1), 1), 1e6)); PF.let_finder(project, True); note_down(d, _room=None)
    elif re.match(r"\s*(no|not|don'?t|do not|never|leave|stop)\b", text, re.I): note_down(d, _room="no")
    elif text.strip() == WORDS["yes"]: PF.let_finder(project, True); note_down(d, _room=None)
    else: note_down(d, _room="once")
def lines(t):
    out = []
    for l in t.splitlines():
        l = l.strip().rstrip(",")
        if l.startswith("{"):
            try: x = json.loads(l)
            except ValueError: continue
            isinstance(x, dict) and out.append(x)
    return out
def wanted(needs, k): P = {p["name"]: p for p in (k or {}).get("pieces") or []}; return "\n".join(f"{n}. ({x['kind']}, on the screen for {x['to'] - x['from']:.1f} s" + (f"; shown by: {P[x['piece']]['about']}" if x.get("piece") in P else "") + f") {x['need']}" + (f" | the moment: {x['why']}" if x.get("why") else "") for n, x in needs)
def look(L, folder, label):
    """the small pictures of what a search gave, on one sheet with their numbers"""
    import bench as B
    def one(k):
        try: p, _ = got(L[k], folder, True); f = frames(p, 1) if p else []; return (k, flat(f[0], 240, 180)) if f else None
        except Exception: return None                                          # noqa: one that cannot be read is not shown
    with concurrent.futures.ThreadPoolExecutor(6) as X: S = [x for x in X.map(one, range(len(L))) if x]
    C = [(im, f"{label}-{k + 1}" + (f"  {L[k]['w']}x{L[k]['h']}" if L[k]["w"] else "") + (f"  {L[k]['seconds']:.1f} s" if L[k]["seconds"] else "")) for k, im in S]
    return B.board([C[q:q + 5] for q in range(0, len(C), 5)], 5, 240) if C else None
def hunt(job, maker, project, needs, k, d):
    """needs: {number: need} -> {number: {candidate, path of the file written anew, name} or {why}}"""
    import bench as B
    model = job.agent["model"]; tmp = os.path.join(d, "looking"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp); gone = {x["url"] for r in book(d).values() if isinstance(r, dict) for x in r.get("not") or []}; out, why, C = {}, {}, {n: [] for n in needs}; room = lambda: 1e9 if (a_ := allowed(project)) is None else a_ - used(project)
    w = maker.plain(job, model, text_of("finder.md"), "finder", "search", job.agent.get("effort") or "medium"); eye = maker.plain(job, model, text_of("finder check.md"), "finder eye", "check", "medium"); taken = set()
    def searched(L):
        """[{n, q: [words], in: clip | sticker | meme | photo}] -> the sheets of what came"""
        Q = [(int(x["n"]), str(q)[:80], x.get("in") if x.get("in") in SITES else "clip") for x in L if str(x.get("n")).isdigit() and int(x["n"]) in needs for q in ([x["q"]] if isinstance(x.get("q"), str) else x.get("q") or [])[:3]]
        job.tell(f"Searches: {', '.join(q for _, q, _ in Q)}"[:160]); new = {n: [] for n in needs}
        with concurrent.futures.ThreadPoolExecutor(3) as X: R = list(X.map(lambda x: search(x[1], x[2]), Q))
        for n in new:
            G = [r[0] for (m, _, _), r in zip(Q, R) if m == n]; had = {c["url"] for c in C[n]} | gone
            for x in [L_[j] for j in range(max(map(len, G), default=0)) for L_ in G if j < len(L_)]:
                if x["url"] not in had and len(new[n]) < SHOWN: had.add(x["url"]); new[n].append(x)
        job.check(); S = []
        for n in new:
            if new[n]: a = len(C[n]); C[n] += new[n]; im = look(C[n][a:], tmp, str(n)); im and S.append((n, a, im))
        return S, [z for r in R for z in r[1]]
    def shown_(S): return [B.jpg(d, im, "finder") for _, _, im in S]
    try:
        a = maker.talk(job, w, "NEEDED\n" + wanted(needs.items(), k) + "\n\nAnswer with one line for each: the words to search with.", []); open_, take, name, turn = set(needs), {n: [] for n in needs}, {}, 0
        for turn in range(2):
            S, no = searched([x for x in lines(a) if x.get("q")])
            if not S and no: why.update({n: "the libraries could not be reached: " + "; ".join(dict.fromkeys(no))[:200] for n in open_ if not take[n]}); break
            first = {n: at for n, at, _ in S}; a = maker.talk(job, w, ("These came (one sheet for each need: " + ", ".join(f"need {n}" for n, _, _ in S) + "; every picture has its number). Choose for each need the up to three best, the best first: {\"n\": 1, \"take\": [7, 3], \"name\": \"...\"}." if S else "Nothing came.") + (" Where nothing is right, other words: {\"n\": 1, \"q\": [\"...\"], \"in\": \"...\"}." if not turn else " Where nothing is right: {\"n\": 1, \"none\": \"why, in a few words\"}."), shown_(S))
            again = []
            for x in lines(a):
                n = x.get("n")
                if n not in open_: continue
                if isinstance(x.get("take"), list) and n in first:
                    take[n] = [C[n][first[n] + q - 1] for q in x["take"][:TRIES] if isinstance(q, int) and 0 < q <= len(C[n]) - first[n]]; name[n] = str(x.get("name") or "")
                elif x.get("q"): again.append(x)
                elif x.get("none"): why[n] = str(x["none"])[:200]
            # ---------- the eyes that do not know the search ----------
            while (L := {n: take[n].pop(0) for n in list(open_) if take[n]}):
                job.check(); job.tell("Looks closely at what was chosen"); ready = {}
                for n, c in L.items():
                    if c["url"] in taken: continue
                    p, bad = got(c, tmp)
                    if not p: why[n] = f"it could not be loaded ({bad})"; continue
                    try: q = anew(p, os.path.join(tmp, f"new {n} {len(why)} {hashlib.sha1(c['url'].encode()).hexdigest()[:6]}"))
                    except Exception as e: why[n] = f"it could not be used ({F._line(e, 80)})"; continue
                    if os.path.getsize(q) / MB > room(): why[n] = NO_ROOM; os.remove(q); continue
                    f = frames(q, 6); ready[n] = (c, q, f, length(q), p)
                if not ready: continue
                P = [B.jpg(d, B.board([[(flat(x, 480, 300), f"find {n}" + (f", at {s * (k_ + .5) / len(f):.1f} s" if len(f) > 1 else "")) for k_, x in enumerate(f)][j:j + 3] for j in range(0, len(f), 3)], min(3, len(f)), 480), "finder eye") for n, (_, _, f, s, _) in ready.items()]
                b = maker.talk(job, eye, "\n".join(f"Find {n}: {f[0].size[0]} x {f[0].size[1]} points{f', {s:.1f} s long' if s else ''}; it stands {needs[n]['to'] - needs[n]['from']:.1f} s on the screen. Asked for: {needs[n]['need']}" for n, (_, _, f, s, _) in ready.items()) + "\n\nOne line for each find.", P); V = {x.get("n"): x for x in lines(b)}
                for n, (c, q, f, s, p) in ready.items():
                    v = V.get(n) or {}; at = v.get("start")
                    if v.get("ok") is True and isinstance(at, (int, float)) and .1 < at < s - .3:
                        try: r = anew(p, q.rsplit(".", 1)[0] + " cut", at); os.remove(q); q = r
                        except Exception as e: print("finder: cut", repr(e), flush=True)      # then it begins at its beginning
                    if v.get("ok") is True: out[n] = {"c": c, "path": q, "name": name.get(n) or needs[n]["need"][:40], "note": str(v.get("why") or "")[:200]}; open_.discard(n); taken.add(c["url"]); why.pop(n, None)
                    else: why[n] = str(v.get("why") or "it was not judged")[:200]; os.remove(q)
            if turn or not open_: break
            left = [n for n in open_ if not any(x["n"] == n for x in again)]
            if left: a = maker.talk(job, w, "Taken so far: " + (", ".join(map(str, out)) or "none") + ". Refused by the one who looks at the finished files:\n" + "\n".join(f"{n}: {why.get(n, 'nothing chosen')}" for n in left) + "\n\nOther words for these: one line each with q and in.", []); again += lines(a)
            a = "\n".join(json.dumps(x) for x in again if x.get("n") in open_ and x.get("q"))
            if not a: break
        for n in open_: out[n] = {"why": why.get(n) or "nothing that fits was found"}
        return out, tmp
    finally: w.close(); eye.close()

def find(job, maker):
    """what the stickers' agent found missing -> found, brought into the Materials and laid where it was wanted"""
    import layered as Y, seats as Z, kit as K
    i, k = Z.way(job); d, f = Y.home(job), Y.film_of(job); Z.unpack(d); project = Z.project_of(job); needs = {key(n): n for x in job.used if isinstance((c := job.read(x)).get("data"), dict) for n in c["data"].get("needs") or []}; b = book(d)
    for x in job.answers: x.get("what") == "question" and answered(project, d, x.get("answer") or "")
    todo = {q: n for q, n in needs.items() if not there(project, b.get(q)) and (b.get(q) or {}).get("state") not in ("out", "none")}
    for q in list(todo):                                                       # found once for this project already: taken again, nothing asked and nothing loaded
        s = next((x for x, v in sources(project).items() if v.get("for") == todo[q]["need"] and os.path.isfile(places.project(project, places.FIXED, *x.split("/"))) and x not in ((b.get(q) or {}).get("files") or [])), None)
        if s: note_down(d, **{q: {"state": "found", "file": s, **{x: sources(project)[s].get(x) for x in ("site", "page", "title")}}}); todo.pop(q)
    if todo:
        a, u, say = allowed(project), used(project), book(d).get("_room")
        full = a is not None and u >= a; may = say == "once" or PF.finder_may(project)
        if say != "no" and (full or not may):
            if job.questions_left:
                n = len(todo); what = f"{n} picture{'s' * (n > 1)} or clip{'s' * (n > 1)} {'are' if n > 1 else 'is'} missing in this video. They stand under Materials. " + ("May I look on the internet and download what fits? It goes into this project's Materials." if not full else f"The materials of this project take {say_mb(u)}, and the limit is {say_mb(a)}. May I raise it and look on the internet for them?")
                return {"asks": [{"what": "question", "text": what, "choices": choices(project), "guess": None, "name": "room"}]}
            say = "no"
        if say == "no": note_down(d, **{q: {**(b.get(q) or {}), "state": "out", "why": NO_ROOM if full and book(d).get("_room") != "no" else "you left it out"} for q in todo})
        else:
            N = dict(enumerate(todo.items(), 1)); R, tmp = hunt(job, maker, project, {n: x for n, (_, x) in N.items()}, k, d)
            for n, (q, x) in N.items():
                r = R.get(n) or {"why": "nothing that fits was found"}; had = {y: v for y, v in (book(d).get(q) or {}).items() if y in ("not", "files")}
                if r.get("path") and (a_ := allowed(project)) is not None and used(project) + os.path.getsize(r["path"]) / MB > a_: r = {"why": NO_ROOM}      # several came at once, or he lowered it meanwhile
                if r.get("path"): c = r["c"]; rel = keep(project, c, r["path"], r["name"], x["need"], job.run.name); note_down(d, **{q: {**had, "state": "found", "file": rel, "site": c["site"], "page": c["page"], "title": c["title"], "url": c["url"], "note": r["note"]}})
                else: note_down(d, **{q: {**had, "state": "none", "why": r["why"]}})
            shutil.rmtree(tmp, ignore_errors=True)
    # ---------- laid where it was wanted, by code ----------
    b = book(d); have = Z.materials(job); names = {os.path.normcase(os.path.abspath(p)): n for n, p in have.items()}; S = [p for p in k["pieces"] if p["seat"] == "stickers"]; pic = lambda p: next((n for n, s in p["slots"].items() if s["is"] == "picture"), None); calls, told = [], []; laid = [(x, c["from"], c["to"]) for c in Z.kept(d, "stickers").get("calls") or [] for pp in S if pp["name"] == c["piece"] for x in Z.used_pictures(pp, c["o"])]; m = lambda x: f"{x:.2f}"
    for q, x in needs.items():
        r = b.get(q) or {}; ok = there(project, r); p = next((p for p in S if p["name"] == x.get("piece") and pic(p)), None) or next((p for p in S if pic(p)), None); at = f"{m(x['from'])} to {m(x['to'])} s"
        name = names.get(os.path.normcase(os.path.abspath(places.project(project, places.FIXED, *r["file"].split("/"))))) if ok else None
        if ok and p and not any(y == name and a_ < x["to"] and x["from"] < b_ for y, a_, b_ in laid):      # (the agent of the stickers may have laid it there itself)
            name = names.get(os.path.normcase(os.path.abspath(places.project(project, places.FIXED, *r["file"].split("/"))))); base = {n: v for n, v in p["example"].items() if n != pic(p)}
            for o in ({**base, **(x.get("with") or {}), pic(p): name}, {**base, pic(p): name}):
                if name and not K.filled_faults("x", p["slots"], o, have): calls.append({"id": f"found_{q[:5]}", "piece": p["name"], "from": x["from"], "to": min(x["to"], f["seconds"]), "o": o, "why": x["need"]}); break
        told.append(f"- {at}: FOUND {os.path.basename(r['file'])}, from {r.get('site') or 'your own files'} | {x['need']}" if ok else f"- {at}: MISSING | {x['need']}" + (f" | {r['why']}" if r.get("why") else ""))
    safe.write_json(os.path.join(d, "calls", "finder.json"), {"calls": calls, "views": {}, "words": {}, "needs": []}); files = []; where = ""
    if calls:
        g = Z.together(job, d, f, k, Z.makers(job)); page_ = Z.stage(d, g, Z.codes(job, i, g), "try finder"); T = sorted({round((c["from"] + c["to"]) / 2, 2) for c in calls}); P, _, M = Z.seen(d, g, page_, T, "finder", Z.grid(f)); where = Z.logs("stickers", {"calls": calls}, M, f)[1]; up = f["H"] > f["W"]
        files = [Y.sheet(d, [(P[t], f"{int(t // 60)}:{t % 60:04.1f}") for t in T[y:y + 16] if t in P], min(4 if up else 3, len(T) - y), 300 if up else 420, f"finder seen {time.time_ns() // 10 ** 6} {y}") for y in range(0, len(T), 16)]
    from flow import content
    n = sum(there(project, b.get(q)) for q in needs); return {**{g: content(("WHAT WAS MISSING, AND WHAT WAS FOUND FOR IT\n" + "\n".join(told) + ("\n\nHOW IT LIES IN THE FILM\n" + where if where else "")) if needs else "Nothing was missing.", files, {"finds": True}) for g in job.gives}, "said": f"{n} of {len(needs)} found" if needs else "nothing was missing"}

def told(d, project, needs):
    """for the agent of the stickers, when it works again: what came of its needs"""
    b = book(d); return "\n".join(f"- {n['from']:.2f} to {n['to']:.2f} s: " + (f"found and laid there by code ({os.path.splitext(os.path.basename(r['file']))[0]})" if there(project, r) else "left out by the user" if r.get("state") == "out" else "nothing found") + f", for: {n['need'][:90]}" for n in needs if (r := b.get(key(n)) or {}))
# ---------- what he sees on the video's page ----------
def shown(run):
    """every thing this video needed and the project did not have: where it is wanted, what was found, where it came from"""
    import bench as B
    if "finder" not in run.A: return []
    project = run.d.get("skill"); r = run.R.get("stickers_places") or {}; c = run.load_content("stickers_places", r["v"]) if r.get("v") else None; b = book(os.path.join(B.bench_of(run.name), "film")); s = run.S.get("finder.0") or {}; out = []
    for x in ((c or {}).get("data") or {}).get("needs") or []:
        q = key(x); v = b.get(q) or {}; ok = there(project, v)
        out.append({"id": q, "need": x["need"], "kind": x["kind"], "from": x["from"], "to": x["to"], "state": "found" if ok else "searching" if s.get("state") == "working" and v.get("state") not in ("out", "none") else v["state"] if v.get("state") in ("out", "none") else "missing", **({y: v.get(y) or "" for y in ("file", "site", "page", "title")} if ok else {}), "why": "" if ok else v.get("why") or ""})
    return out
def change(run, q, do, files=()):
    """his word on one need: own = his own file, again = look for another, out = leave it out. Then the Finder goes over it (nothing is asked of a model for what stands)"""
    import bench as B
    d = os.path.join(B.bench_of(run.name), "film"); project = run.d["skill"]
    if q not in {x["id"] for x in shown(run)}: raise ValueError("this is not needed any more")
    v = book(d).get(q) or {}; had = {"not": [*(v.get("not") or []), *([{"url": v["url"]}] if v.get("url") else [])], "files": [*(v.get("files") or []), *([v["file"]] if v.get("file") else [])]}
    if do == "own":
        if not files: return False
        had_ = set(x["file"] for x in PF.materials(project)); PF.add_materials(project, files[:1]); new = next((x["file"] for x in PF.materials(project) if x["file"] not in had_), None) or next((x["file"] for x in PF.materials(project) if x["name"] == os.path.basename(files[0])), None)
        note_down(d, **{q: {**had, "state": "found", "file": new, "site": "", "page": "", "title": "", "by": "you"}})
    elif do == "again": note_down(d, **{q: {**had, "state": "missing"}, **({"_room": None} if book(d).get("_room") == "no" else {})})
    elif do == "out": note_down(d, **{q: {**had, "state": "out", "why": "you left it out"}})
    else: raise ValueError("there is no such thing to do")
    return True
