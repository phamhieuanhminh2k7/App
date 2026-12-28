# The recordings of ONE project (nothing is shared between projects), in two folders:
#   Footage\Raw\...              the recordings themselves. He may rename them, put them into folders of his own, take them away
#   Footage\Analysis\<name>\     what is known of one recording: card.json (which raw file, how long, its analyses) and <what>\ (result.json and its files)
#   cards(project)        looks at both: a new file in Raw gets its card, a renamed or moved one is known again by its content (print), a gone one is "missing"
#                         (or "cleared", when he cleared it himself). point() is his finger on the place where a missing one lies now
#   receive(file, video)  a file given to a video: a recording comes to its project once, however often it is given; everything else into the video's Given
#   once(job, work)       a step that looks at one recording (its tool says analysis=True, or the step says "once": true) is done one time for it.
#                         The next video of the project gets the same result from here: nothing is asked and nothing paid
# A finished analysis belongs to exactly what made it: the tool or the agent's words, and what else it read. Changed words make a new one, beside the old.
import os, re, sys, json, glob, time, shutil, hashlib, threading, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import places, safe
CLIPS = (".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v"); GUARD, WORKING = threading.RLock(), {}
same = lambda p: os.path.normcase(os.path.abspath(p))
now = lambda: time.strftime("%Y-%m-%d %H:%M")
of_video = lambda folder: places.project_of(folder) or places.LOOSE
def of_run(run): return str(run.d.get("skill") or "") if places.project_of(run.folder) == "" and run.d.get("skill") else of_video(run.folder)

# ---------- the cards ----------
def raw(project, *more): return places.project(project, "Footage", "Raw", *more)
def home(project, name, *more): return places.project(project, "Footage", "Analysis", name, *more)
def path(c):
    """where the recording of a card lies, or lay when it was last seen"""
    return os.path.abspath(c["at"]) if c.get("at") else raw(c["project"], *str(c.get("file") or "?").split("/"))
def there(c):
    try: return os.path.getsize(path(c)) == c.get("size", os.path.getsize(path(c)))      # another film under its name is not this one
    except OSError: return False
def state(c): return "here" if there(c) else "cleared" if c.get("cleared") else "missing"
def write(c): safe.write_json(home(c["project"], c["name"], "card.json"), {k: v for k, v in c.items() if k not in ("name", "project")}); return c
def known(project):
    """the cards as they are written, nothing is looked for"""
    out = []
    for n in places._dirs(places.project(project, "Footage", "Analysis")):
        c = safe.read_json(home(project, n, "card.json"))
        if isinstance(c, dict): out.append({**c, "name": n, "project": project})
    return out
def card(project, name): return next((c for c in cards(project) if c["name"] == name), None)
def _raws(project):
    out = []
    for d, dirs, files in os.walk(raw(project)):
        dirs[:] = sorted(x for x in dirs if not x.startswith("."))
        for f in sorted(files):
            p = os.path.join(d, f)
            try:
                if f.lower().endswith(CLIPS) and time.time() - max(os.path.getmtime(p), os.path.getctime(p)) > SETTLED: out.append(p)
            except OSError: pass                                               # it went away at this moment
    return out
SETTLED = 2                                                                    # seconds: a file that is only being copied there is taken the next time
def cards(project):
    """every recording of the project, with what became of its file meanwhile. A card whose file has another place now carries "was" until the project's files were put right (settle_paths)"""
    with GUARD:
        C = known(project); mine = {same(path(c)) for c in C if there(c)}; new = [f for f in _raws(project) if same(f) not in mine]; lost = [c for c in C if not there(c)]
        for f in list(new):
            n = os.path.getsize(f); L = [c for c in lost if c.get("size", n) == n]
            c = next((c for c in L if c.get("print") == print_of(f)), None) if L else None
            if c: lay_at(c, f); lost.remove(c); new.remove(f)
        for f in new: C.append(write({"project": project, "name": free(project, f), **facts(f), "file": rel(project, f), "size": os.path.getsize(f), "what": "", "added": now(), "analysis": []}))
        for c in C:
            if c.get("cleared") and there(c): c.pop("cleared"); write(c)       # it came back out of the trash
        return C
def rel(project, f): return os.path.relpath(f, raw(project)).replace("\\", "/")
def lay_at(c, f):
    """the recording of this card lies there now"""
    was = path(c); c.pop("at", None); c.pop("cleared", None)
    if safe.inside(f, raw(c["project"])): c["file"] = rel(c["project"], f)
    else: c["at"] = os.path.abspath(f).replace("\\", "/")
    if same(was) != same(path(c)): c["was"] = [x for x in dict.fromkeys([*(c.get("was") or []), was.replace("\\", "/")]) if same(x) != same(path(c))]
    return write(c)
def settle_paths(project):
    """what the videos of the project say of a recording that was renamed or moved leads to it again -> how many files were changed. Nothing of the project may be at work or held open"""
    import workspace; n = 0
    with GUARD:
        for c in known(project):
            try:
                for w in c.get("was") or []: n += workspace.follow(places.project(project), w, path(c), all_=True)
            except PermissionError: write(c); raise                            # its own card was put right too: what is still to be done is written down again
            if c.pop("was", None) is not None: write(c)
    return n
def point(project, name, f):
    """his finger on a missing recording: only the very same film is taken; it is used where it lies, and not copied"""
    c = card(project, name)
    if not c: raise ValueError("this recording is not known any more")
    if there(c): return c
    if os.path.getsize(f) != c.get("size", os.path.getsize(f)) or print_of(f) != c.get("print"): raise ValueError(f"This is another film than {os.path.basename(path(c))}. Its analysis would not fit.")
    with GUARD: return lay_at(c, f)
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
def free(project, file):
    n = " ".join(re.sub(r"[^\w \-().&,']+", " ", os.path.splitext(os.path.basename(file))[0]).split()).strip(" .")[:60].strip(" .") or "Recording"; n = f"_{n}" if safe.device(n) else n; base, k = n, 2
    while os.path.exists(home(project, n)): n = f"{base} {k}"; k += 1
    return n
def of(f):
    """the recording a file is -> (its project, the name of its card), None when it is none"""
    f = same(f)
    for p in places.projects():
        if f.startswith(same(places.project(p, "Footage", "Analysis")) + os.sep): return p, os.path.relpath(f, same(places.project(p, "Footage", "Analysis"))).split(os.sep)[0]
        inside = f.startswith(same(raw(p)) + os.sep)
        for c in cards(p) if inside else known(p):
            if f == same(path(c)): return p, c["name"]
    return None
def describe(project, name, what):
    """what it is, in one or two sentences: this stands in the list agents read"""
    with GUARD:
        c = card(project, name)
        if c: c["what"] = " ".join(str(what or "").split())[:400]; write(c)
    return c
def used(project):
    """which video works with which recording -> {name of the card: [the folder of a video]}"""
    W = {same(w): c["name"] for c in known(project) for w in [path(c), *(c.get("was") or [])]}; out = {}
    for d in places.videos(project):
        for m in (safe.read_json(os.path.join(d, "flow.json"), {}) or {}).get("materials") or []:
            n = W.get(same(m.get("path") or "?"))
            if n and d not in out.setdefault(n, []): out[n].append(d)
    return out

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
def beside(folder, f):
    """a free place for a file in a folder; the very same file that lies there already: that one -> (the place, it is there)"""
    (stem, ext), to, k = os.path.splitext(os.path.basename(f)), os.path.join(folder, os.path.basename(f)), 2
    while os.path.exists(to):
        if os.path.isfile(to) and os.path.getsize(to) == os.path.getsize(f) and print_of(to) == print_of(f): return to, True
        to = os.path.join(folder, f"{stem} {k}{ext}"); k += 1
    return to, False
def take(project, f, move=False):
    """a recording comes into a project, once -> where it lies"""
    p = print_of(f)
    with GUARD:
        c = next((c for c in cards(project) if c.get("print") == p), None)
        if c and there(c): move and os.remove(f); return path(c)
        to, had = beside(raw(project), f); had or lay(f, to, move)
        if c: return path(lay_at(c, to))
        write({"project": project, "name": free(project, to), **facts(to), "file": rel(project, to), "size": os.path.getsize(to), "what": "", "added": now(), "analysis": []}); return to
def receive(f, video):
    """-> (where it lies now, whether it came in only now)"""
    f = os.path.abspath(f); p = of_video(video); given = os.path.join(video, places.GIVEN); inside = lambda d: same(f).startswith(same(d) + os.sep); mine = inside(given)
    if inside(places.project(p)) and not mine: return f, False                  # the project's own materials, a thing of another video of it: used where it lies
    if any(same(f) == same(path(c)) for c in known(p)): return f, False
    if f.lower().endswith(CLIPS): to = take(p, f, mine); return to, True
    if mine: return f, False
    to, had = beside(given, f); had or lay(f, to); return to, not had

# ---------- never analysed twice ----------
class Loose(ValueError): pass
def about(job):
    """the one recording a step looks at -> ((its project, its name), the resources that hold it) or None"""
    N, R = set(), set()
    for x in job.used:
        for f in job.read(x).get("files") or []:
            if (n := of(f)): N.add(n); R.add(x)
    return (N.pop(), R) if len(N) == 1 else None
def wanted(job, tool): return bool(job.step.get("once") or tool and tool.get("analysis"))
def key(job, i, held):
    """what the result hangs on besides the recording itself"""
    a = job.agent; own = [i or [a.get("instructions"), a.get("rules"), a.get("model"), a.get("effort"), a.get("examples"), job.step.get("works"), job.step.get("check")], a.get("fixed"), a.get("text")]
    return hashlib.sha1(json.dumps([own, [[x, job.read(x)] for x in sorted(job.used) if x not in held], [job.run.Q[g]["kind"] for g in job.gives]], sort_keys=True, default=str).encode()).hexdigest()[:16]
def once(job, work, i=None, tool=None):
    """the work itself, or what it gave the first time"""
    got = about(job) if wanted(job, tool) and not (job.notes or job.problems or job.requests or job.decided or job.leave) else None
    if not got: return work()
    who, held = got; k = key(job, i, held); what = re.sub(r"[^\w \-]+", " ", str(i or job.agent["name"])).strip()[:50] or "analysis"
    with GUARD: lock = WORKING.setdefault((who, k), threading.Lock())
    while not lock.acquire(timeout=0.5): job.tell(f"Another video has this recording looked at: waits for it")      # two videos that began together: one works, both get it
    try:
        if not job.again and (had := kept(job, who, k)): return had
        out = work(); keep(job, who, k, what, out); return out
    finally: lock.release()
def kept(job, who, k):
    c = card(*who)
    for a in reversed((c or {}).get("analysis") or []):
        if a.get("key") != k: continue
        d = home(*who, a["folder"]); r = safe.read_json(os.path.join(d, "result.json")) or {}; G = r.get("gives") or []
        if len(G) != len(job.gives): continue
        G = json.loads(json.dumps(G).replace("<here>", json.dumps(d.replace("\\", "/"))[1:-1]))
        if any(not os.path.isfile(f) for g in G for f in (g or {}).get("files") or []): continue
        return {**{g: x for g, x in zip(job.gives, G) if x}, "said": f"This recording was looked at before ({a['at']}): taken from there"}
def keep(job, who, k, what, out):
    """the result and its files lie with the recording's analysis from now on, and the video's own step names them there"""
    G = [out.get(g) for g in job.gives] if isinstance(out, dict) else []
    if not any(G) or any(isinstance(x, dict) and x.get("none") for x in G): return
    with GUARD:
        folder, n = what, 2
        while os.path.exists(home(*who, folder)): folder = f"{what} {n}"; n += 1
        d = home(*who, folder); os.makedirs(d); mine = same(job.run.folder) + os.sep; moved = {}
        def there_(v):
            """every file of the video that the result names, copied beside it once"""
            if isinstance(v, dict): return {a: there_(b) for a, b in v.items()}
            if isinstance(v, list): return [there_(x) for x in v]
            if isinstance(v, str) and len(v) < 400 and os.path.isabs(v) and same(v).startswith(mine) and os.path.isdir(v): raise Loose(v)      # it leans on a whole folder of this one video: it stays this video's own
            if isinstance(v, str) and len(v) < 400 and os.path.isabs(v) and same(v).startswith(mine) and os.path.isfile(v):
                if same(v) not in moved:
                    b, (s, e), q = os.path.basename(v), os.path.splitext(os.path.basename(v)), 2
                    while os.path.exists(os.path.join(d, b)) or b == "result.json": b = f"{s} {q}{e}"; q += 1
                    lay(v, os.path.join(d, b), link=False); moved[same(v)] = b
                return "<here>/" + moved[same(v)]
            return v
        try: safe.write_json(os.path.join(d, "result.json"), {"made": now(), "by": what, "in": job.run.name, "gives": there_(json.loads(json.dumps(G)))})
        except Loose as e: shutil.rmtree(d, ignore_errors=True); print("footage: not kept", who, what, e, flush=True); return
        c = card(*who); c["analysis"] = [*(c.get("analysis") or []), {"what": what, "folder": folder, "key": k, "at": now()}]; write(c)
