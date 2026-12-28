# His workspace (places.SPACE): made ready when it is chosen and at each start, put right when it was moved or copied to another PC, a project
# renamed with everything in it, and the list to find things by.
# His files name other files of his by their full path (a video its footage, a step what it made). When the workspace, or one project, comes to
# lie elsewhere, those paths are written anew here, by code (follow), so nothing has to be given again.
import os, re, sys, json, glob, time, uuid, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import places, safe
LIST, MARK = "What is here.md", "workspace.json"
TEXTS = (".json", ".jsonl", ".flow", ".skill")                                 # the files that hold paths
_same = lambda p: os.path.normcase(os.path.abspath(p))

# ---------- paths that follow ----------
def _way(p):
    """a path as it can stand in a file: with / or with \\, however often it was written into a text inside a text, in any case of letters"""
    parts = [x for x in re.split(r"[\\/]+", p) if x]; one = lambda x: "(?:" + "|".join(dict.fromkeys((re.escape(x), re.escape(json.dumps(x)[1:-1])))) + ")"
    return re.compile(r"(?<![\w.])" + r"(/|\\+)".join(map(one, parts)) + r"(?![\w\-.()&',]| [\w\-(&'])", re.I) if len(parts) > 1 else None
def read_held(p, tries=20):
    """a text file another program holds for a moment is waited for; None: it is no text, or it is gone"""
    for k in range(tries):
        try:
            with open(p, encoding="utf-8", newline="") as h: return h.read()
        except PermissionError:
            if k == tries - 1: raise
            time.sleep(0.15)
        except (OSError, UnicodeDecodeError): return None
def follow(root, old, new, all_=False):
    """every text file under root: the folder old is called new now -> how many files were changed. A workflow this PC had signed stays signed"""
    import skills as S
    way, n, held = _way(old), 0, None; to = [x for x in re.split(r"[\\/]+", new) if x]
    if not way or _same(old) == _same(new) and old.replace("\\", "/") == new.replace("\\", "/"): return 0
    put = lambda m: (m[1] or "/").join(to)
    for top, dirs, files in os.walk(root):
        for f in files:
            p = os.path.join(top, f)
            if not f.lower().endswith(TEXTS): continue
            try: t = read_held(p)
            except PermissionError as e: held = e; continue
            if t is None: continue
            x = way.sub(put, t)
            if x == t: continue
            if f.lower().endswith((".flow", ".skill")):
                try: was = S.trusted(json.loads(t)); d = json.loads(x)
                except (ValueError, AttributeError): was = False
                if was: d["sig"] = S._sig(d); x = json.dumps(d, ensure_ascii=False, indent=1)
            try: safe.write_text(p, x); n += 1
            except PermissionError as e: held = e
    if held: print(f"put right, but one file is held by another program: {held}", flush=True)
    if held and all_: raise held                                               # who can come back to it later wants to know
    return n
def shift(a, b, tries=24):
    """a folder gets another name. Windows, a player or a scanner may hold a file in it for a moment"""
    for k in range(tries):
        try: return os.rename(a, b)
        except PermissionError:
            if k == tries - 1: raise
            time.sleep(0.25)
def rename(name, to):
    """a project with all its videos gets another name"""
    a, b = places.project(name), places.project(to)
    if _same(a) == _same(b) and a == b: return
    shift(a, b); places._seen.clear()
    follow(b, a, b); follow(b, f"workspace/Projects/{name}", f"workspace/Projects/{to}")

# ---------- made ready ----------
def settle(folder=None):
    """the folders are there, a workspace that came from elsewhere is put right, two videos never have one name -> what was done, in words"""
    s = os.path.abspath(folder or places.space()); did = []; f = os.path.join(s, MARK)
    os.makedirs(os.path.join(s, "Projects"), exist_ok=True)
    m = safe.read_json(f, {}) or {}; here = s.replace("\\", "/")
    if m.get("at") and m["at"] != here:
        n = follow(s, m["at"], here); did.append(f"it lay at {m['at']} before: {n} files were put right")
    if m.get("at") != here: safe.write_json(f, {"kind": "workspace of the video app", "format": 1, **({"pc": m["pc"]} if m.get("pc") else {}), "at": here})
    seen = {}
    for d in places.videos():                                                  # a project copied by hand brings the same names a second time
        i = os.path.basename(d); k = i.lower()
        if k in seen:
            n = 2
            while f"{k}_{n}" in seen or places.video(f"{i}_{n}"): n += 1
            to = os.path.join(os.path.dirname(d), f"{i}_{n}"); shift(d, to); was = places.project_of(seen[k]); mine = places.project_of(to)
            if was and mine: follow(to, os.path.join(places.project(was), places.VIDEOS, i), to)
            follow(to, d, to); did.append(f"{i} of {mine or places.LOOSE} is called {i}_{n} now: the name was there twice"); seen[f"{k}_{n}"] = to; places._seen.clear()
        else: seen[k] = d
    import by_project; did += by_project.bring()
    write_list(); return did
def moved():
    """the app's memory names files of its own and of the workspace beside it by their full path. When the data folder came to lie elsewhere, they are written anew, once, before anything of it is read -> how many files"""
    f = os.path.join(places.STATE, "memory.json"); top = places.DATA; here = top.replace("\\", "/"); was = (safe.read_json(f, {}) or {}).get("at"); n = 0
    if was and was != here:
        n = follow(places.STATE, was, here); print(f"memory: it lay at {was} before: {n} files were put right", flush=True)
    if was != here: safe.write_json(f, {"kind": "memory of the video app", "at": here})
    return n
def _pc():
    """this PC, told by its key and without giving the key away"""
    import skills as S; return hashlib.sha256(b"which pc" + S._key()).hexdigest()[:16]
def strangers():
    """projects whose workflow this PC has not signed and that are no import waiting for his yes: they came with the workspace from another PC.
    Asked only while the workspace still says it was used on another PC: a workflow changed behind the app's back on this one is never offered for a yes"""
    import flow_skill as FS; out = []; f = os.path.join(places.SPACE, MARK); m = safe.read_json(f, {}) or {}
    if m.get("pc") == _pc(): return out
    for n in FS.names():
        try: d = FS.read(n)
        except (FS.SkillError, OSError): continue
        if not d["trusted"] and not d.get("outside"): out.append(n)
    if not out and m: safe.write_json(f, {**m, "pc": _pc()})
    return out
def trust_all(names):
    """his one yes to the projects of a workspace he brought along: signed with this PC's key"""
    import flow_skill as FS; done = []
    for n in names:
        if n not in strangers(): continue
        with FS._locked(n): FS.write(n, FS.read(n), "trusted on this PC"); done.append(n)
    strangers(); return done

# ---------- the list to find things by ----------
clock = lambda s: "" if not s else f"{int(s) // 60}:{int(s) % 60:02d}" if s < 3600 else f"{int(s) // 3600}:{int(s) % 3600 // 60:02d}:{int(s) % 60:02d}"
line = lambda t, n=160: (lambda x: x if len(x) <= n else x[:n - 3].rstrip() + "...")(" ".join(str(t or "").split()))
def materials(project):
    """the project's own files -> [their names below Materials/]"""
    top = places.project(project, places.FIXED); out = []
    for d, dirs, files in os.walk(top):
        dirs[:] = sorted(x for x in dirs if not x.startswith("."))
        out += [os.path.relpath(os.path.join(d, f), top).replace("\\", "/") for f in sorted(files) if not f.startswith(".") and f.lower() not in ("desktop.ini", "thumbs.db")]
    return out
def told(project):
    """one line for each thing of a project: a cheap model reads this and opens only what it needs"""
    import footage
    out = ["# What is here", "One line for each thing of this project, written by the app. Open only what you need.", "", "## Footage", "Footage/<name>, Footage/<name>/Analysis/<what>"]
    for c in footage.cards(project): f = os.path.basename(footage.path(c)); s = footage.state(c); out.append(f"- {c['name']} | {clock(c.get('seconds')) or 'film'} | {line(c.get('what')) or 'not described yet'}" + (f" | file: {f}" if os.path.splitext(f)[0] != c["name"] else "") + f" | analysis: {', '.join(a['what'] for a in c.get('analysis') or []) or 'none'}" + ("" if s == "here" else " | the recording itself is not here any more"))
    out += ["", "## Materials", "Materials/<name>"] + [f"- {f}" for f in materials(project)]; V = places.videos(project)
    out += ["", "## Videos"] + [f"- {(safe.read_json(os.path.join(d, 'project.json'), {}) or {}).get('title') or os.path.basename(d)} ({os.path.basename(d)})" for d in V]
    return "\n".join(out) + "\n"
def write_list(project=None):
    """into each project, written only when something in it is different"""
    for p in [project] if project else places.projects():
        f = places.project(p, LIST); t = told(p)
        try:
            with open(f, encoding="utf-8") as h: same = h.read() == t
        except OSError: same = False
        if not same and os.path.isdir(places.project(p)): safe.write_text(f, t)
if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); write_list(); print("written")
