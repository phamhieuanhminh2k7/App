# All footage of all projects lies in one folder, Footage\, each in a folder of its own:
#   Footage\<name>\<the file>, card.json (what it is, how long, its analyses), Analysis\<what>\ (result.json and its files)
#   receive(file, video)  a file given to a video: footage comes here once, however often it is given; everything else into the video's Given
#   once(job, work)       a step that looks at one footage (its tool says analysis=True, or the step says "once": true) is done one time for this footage.
#                         The next video, of whichever project, gets the same result from here: nothing is asked and nothing paid
# A finished analysis belongs to exactly what made it: the tool or the agent's words, and what else it read. Changed words make a new one, beside the old.
import os, re, sys, json, glob, time, shutil, hashlib, threading, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import places, safe
CLIPS = (".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v"); GUARD, WORKING = threading.RLock(), {}
same = lambda p: os.path.normcase(os.path.abspath(p))
now = lambda: time.strftime("%Y-%m-%d %H:%M")

# ---------- the cards ----------
def home(name, *more): return os.path.join(places.FOOTAGE, name, *more)
def card(name):
    """what is known of one footage. A folder he put there by hand gets its card here, by itself"""
    f = home(name, "card.json"); c = safe.read_json(f)
    if isinstance(c, dict) and os.path.isfile(home(name, str(c.get("file") or "?"))): return {**c, "name": name}
    F = [x for x in sorted(glob.glob(home(glob.escape(name), "*"))) if x.lower().endswith(CLIPS)]
    if not F: return None
    return write(name, {**facts(F[0]), "file": os.path.basename(F[0]), "what": (c or {}).get("what") or "", "added": now(), "analysis": (c or {}).get("analysis") or []})
def write(name, c): safe.write_json(home(name, "card.json"), {k: v for k, v in c.items() if k != "name"}); return {**c, "name": name}
def cards():
    """every footage. A film lying loose in Footage\\ gets a folder of its own first"""
    top = places.FOOTAGE
    for f in sorted(os.listdir(top)) if os.path.isdir(top) else []:
        p = os.path.join(top, f)
        if os.path.isfile(p) and f.lower().endswith(CLIPS) and time.time() - os.path.getmtime(p) > 5:
            try: d = free(f); os.makedirs(home(d)); os.replace(p, home(d, f))
            except OSError: pass                                               # it is still being copied there: the next time
    return [c for n in places._dirs(top) if (c := card(n))]
def facts(f):
    try:
        j = json.loads(subprocess.run(["ffprobe", "-v", "error", *safe.SAFE_IN, "-show_entries", "format=duration:stream=codec_type,width,height,avg_frame_rate", "-of", "json", f], capture_output=True, text=True, timeout=60).stdout or "{}")
        v = next((s for s in j.get("streams") or [] if s.get("codec_type") == "video"), {}); a, _, b = str(v.get("avg_frame_rate") or "0/1").partition("/"); fps = round(float(a) / float(b or 1), 2) if float(b or 1) else 0
        return {"seconds": round(float((j.get("format") or {}).get("duration") or 0), 1), "width": v.get("width"), "height": v.get("height"), "fps": fps, "sound": any(s.get("codec_type") == "audio" for s in j.get("streams") or []), "print": print_of(f)}
    except (OSError, ValueError, subprocess.SubprocessError): return {"seconds": 0, "print": print_of(f)}
def print_of(f):
    """the same film under another name is known by its size and by its first, middle and last megabyte"""
    n = os.path.getsize(f); h = hashlib.sha1(str(n).encode())
    with open(f, "rb") as x:
        for at in (0, n // 2, max(0, n - (1 << 20))): x.seek(at); h.update(x.read(1 << 20))
    return h.hexdigest()[:20]
def free(file):
    n = " ".join(re.sub(r"[^\w \-().&,']+", " ", os.path.splitext(os.path.basename(file))[0]).split()).strip(" .")[:80] or "Footage"; n = f"_{n}" if safe.device(n) else n; base, k = n, 2
    while os.path.exists(home(n)): n = f"{base} {k}"; k += 1
    return n
def of(path):
    """the footage a file belongs to, "" when it is none"""
    try: r = os.path.relpath(os.path.abspath(path), places.FOOTAGE).split(os.sep)
    except ValueError: return ""
    return r[0] if r[0] not in ("..", ".") and len(r) > 1 else ""
def describe(name, what):
    """what it is, in one or two sentences: this stands in the list agents read"""
    with GUARD:
        c = card(name)
        if c: write(name, {**c, "what": " ".join(str(what or "").split())[:400]})
    return c

# ---------- a file he gives ----------
def lay(a, b, move=False, link=True):
    """on the same disk a second name for the same bytes: at once, and no more room; else a copy. link=False: a copy in any case, of what somebody may still write over"""
    os.makedirs(os.path.dirname(b), exist_ok=True)
    if move: return os.replace(a, b)
    try:
        if link: return os.link(a, b)
    except OSError: pass
    if os.path.getsize(a) > shutil.disk_usage(os.path.dirname(b)).free - 2e9: raise OSError(28, f"There is not enough free space on the disk for {os.path.basename(a)}.")
    shutil.copy2(a, b + ".part"); os.replace(b + ".part", b)
def receive(f, video):
    """-> (where it lies now, the name of the footage when it is new)"""
    f, s = os.path.abspath(f), same(places.SPACE) + os.sep; given = os.path.join(video, places.GIVEN); mine = same(f).startswith(same(given) + os.sep)
    if of(f) or same(f).startswith(s) and not mine: return f, ""               # his Materials, a thing of another video: used where it lies
    if not f.lower().endswith(CLIPS):
        if mine: return f, ""
        to, (stem, ext), k = os.path.join(given, os.path.basename(f)), os.path.splitext(os.path.basename(f)), 2
        while os.path.exists(to):
            if os.path.getsize(to) == os.path.getsize(f) and print_of(to) == print_of(f): return to, ""
            to = os.path.join(given, f"{stem} {k}{ext}"); k += 1
        lay(f, to); return to, ""
    p = print_of(f)
    with GUARD:
        for c in cards():
            if c.get("print") == p: mine and os.remove(f); return home(c["name"], c["file"]), ""
        n = free(f); to = home(n, os.path.basename(f)); lay(f, to, mine); write(n, {**facts(to), "file": os.path.basename(to), "what": "", "added": now(), "analysis": []}); return to, n

# ---------- never analysed twice ----------
class Loose(ValueError): pass
def about(job):
    """the one footage a step looks at -> (its name, the resources that hold it) or None"""
    N, R = set(), set()
    for x in job.used:
        for f in job.read(x).get("files") or []:
            if (n := of(f)): N.add(n); R.add(x)
    return (N.pop(), R) if len(N) == 1 else None
def wanted(job, tool): return bool(job.step.get("once") or tool and tool.get("analysis"))
def key(job, i, held):
    """what the result hangs on besides the footage itself"""
    a = job.agent; own = [i or [a.get("instructions"), a.get("rules"), a.get("model"), a.get("effort"), a.get("examples"), job.step.get("works"), job.step.get("check")], a.get("fixed"), a.get("text")]
    return hashlib.sha1(json.dumps([own, [[x, job.read(x)] for x in sorted(job.used) if x not in held], [job.run.Q[g]["kind"] for g in job.gives]], sort_keys=True, default=str).encode()).hexdigest()[:16]
def once(job, work, i=None, tool=None):
    """the work itself, or what it gave the first time"""
    got = about(job) if wanted(job, tool) and not (job.notes or job.problems or job.requests or job.decided or job.leave) else None
    if not got: return work()
    name, held = got; k = key(job, i, held); what = re.sub(r"[^\w \-]+", " ", str(i or job.agent["name"])).strip()[:50] or "analysis"
    with GUARD: lock = WORKING.setdefault((name, k), threading.Lock())
    while not lock.acquire(timeout=0.5): job.tell(f"Another video has this footage looked at: waits for it")      # two videos that began together: one works, both get it
    try:
        if not job.again and (had := kept(job, name, k)): return had
        out = work(); keep(job, name, k, what, out); return out
    finally: lock.release()
def kept(job, name, k):
    c = card(name)
    for a in reversed((c or {}).get("analysis") or []):
        if a.get("key") != k: continue
        r = safe.read_json(home(name, "Analysis", a["folder"], "result.json")) or {}; G = r.get("gives") or []; d = home(name, "Analysis", a["folder"])
        if len(G) != len(job.gives): continue
        G = json.loads(json.dumps(G).replace("<here>", json.dumps(d.replace("\\", "/"))[1:-1]))
        if any(not os.path.isfile(f) for g in G for f in (g or {}).get("files") or []): continue
        return {**{g: x for g, x in zip(job.gives, G) if x}, "said": f"This footage was looked at before ({a['at']}): taken from there"}
def keep(job, name, k, what, out):
    """the result and its files lie with the footage from now on, and the video's own step names them there"""
    G = [out.get(g) for g in job.gives] if isinstance(out, dict) else []
    if not any(G) or any(isinstance(x, dict) and x.get("none") for x in G): return
    with GUARD:
        folder, n = what, 2
        while os.path.exists(home(name, "Analysis", folder)): folder = f"{what} {n}"; n += 1
        d = home(name, "Analysis", folder); os.makedirs(d); mine = same(job.run.folder) + os.sep; moved = {}
        def there(v):
            """every file of the video that the result names, copied beside it once"""
            if isinstance(v, dict): return {a: there(b) for a, b in v.items()}
            if isinstance(v, list): return [there(x) for x in v]
            if isinstance(v, str) and len(v) < 400 and os.path.isabs(v) and same(v).startswith(mine) and os.path.isdir(v): raise Loose(v)      # it leans on a whole folder of this one video: it stays this video's own
            if isinstance(v, str) and len(v) < 400 and os.path.isabs(v) and same(v).startswith(mine) and os.path.isfile(v):
                if same(v) not in moved:
                    b, (s, e), q = os.path.basename(v), os.path.splitext(os.path.basename(v)), 2
                    while os.path.exists(os.path.join(d, b)) or b == "result.json": b = f"{s} {q}{e}"; q += 1
                    lay(v, os.path.join(d, b), link=False); moved[same(v)] = b
                return "<here>/" + moved[same(v)]
            return v
        try: safe.write_json(os.path.join(d, "result.json"), {"made": now(), "by": what, "in": job.run.name, "gives": there(json.loads(json.dumps(G)))})
        except Loose as e: shutil.rmtree(d, ignore_errors=True); print("footage: not kept", name, what, e, flush=True); return
        c = card(name); write(name, {**c, "analysis": [*(c.get("analysis") or []), {"what": what, "folder": folder, "key": k, "at": now()}]})
