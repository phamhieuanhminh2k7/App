# What the app shows and starts about SKILLS (one skill = one file <Name>.skill): the list, the page "Create a skill", the skill chosen for a video,
# the chat's tool `skill`. The real functions are in engine/skills.py (skills/README.md is the authority); each call goes through a small
# function here, so a missing function falls back to a stand-in marked "stand-in" (it writes the same create.json, but learns nothing).
import os, re, json, time, glob, shutil, threading
import formats, diary, formats_ui as FU
try: import skills as SK
except ImportError: SK = None
APP = FU.APP; SKILLS = os.path.join(APP, "skills"); PLAIN_STATE = {"waiting": "waiting", "working": "working", "done": "done", "failed": "failed", "stopped": "stopped", "skipped": "skipped"}
def has(fn): return SK is not None and callable(getattr(SK, fn, None))
def pretty(n): s = str(n).replace("_", " ").strip(); return s[:1].upper() + s[1:]
def slug(t): return re.sub(r"[^a-z0-9]+", "_", str(t or "").lower()).strip("_")[:60]
def default_file(name): return os.path.join(SKILLS, f"{pretty(name)}.skill").replace("\\", "/")

# ---------- the list ----------
def files():
    """name -> the skill file, as skills.list() says (a stand-in: skills\\<Name>.skill when it is there)"""
    out = {}
    if has("list"):
        try:
            for s in SK.list() or []:
                n = s.get("name") if isinstance(s, dict) else str(s)
                if n and isinstance(s, dict) and s.get("file"): out[slug(n)] = str(s["file"]).replace("\\", "/")
        except Exception as e: print("skills.list:", repr(e), flush=True)
    for n in FU.names():
        if n not in out:
            f = default_file(n)
            if os.path.isfile(f): out[n] = f
    return out
def cards(reading=()):
    F = files(); out = []
    for n in FU.names():
        c = FU.card(n, reading); c["file"] = F.get(n); out.append(c)
    return out
def file_of(name): return files().get(slug(name))

# ---------- opening and saving a file ----------
def open_file(path):
    path = str(path or "").strip().strip('"')
    if not os.path.isfile(path): raise ValueError(f"this file is not there: {path}")
    if not path.lower().endswith(".skill"): raise ValueError("this is not a skill file (a skill file ends with .skill)")
    if has("open"):
        r = SK.open(path); n = r.get("name") if isinstance(r, dict) else r
        n = slug(n or os.path.splitext(os.path.basename(path))[0])
    else:                                                                        # stand-in: the file is kept as it is; its name is the file's
        n = slug(os.path.splitext(os.path.basename(path))[0]); formats.create(n, "", ""); os.makedirs(SKILLS, exist_ok=True)
        if os.path.abspath(path) != os.path.abspath(default_file(n)): shutil.copyfile(path, default_file(n))
    diary.note("skill", event="opened", skill=n, file=path.replace("\\", "/")); return n
def save_to(name, path=None):
    """writes the skill file (to its place in skills\\, or to path: a copy the owner chose); returns the file written"""
    FU.known(slug(name))
    if has("save"): r = SK.save(slug(name), path) if path else SK.save(slug(name)); f = r.get("file") if isinstance(r, dict) else r
    else:                                                                        # stand-in
        f = path or default_file(name); os.makedirs(os.path.dirname(f), exist_ok=True)
        with open(f, "w", encoding="utf-8") as h: json.dump({"name": slug(name), "saved": FU.now(), "stand-in": True}, h)
    if not f or not os.path.isfile(f): raise ValueError("the file could not be written")
    diary.note("skill", event="saved", skill=slug(name), file=str(f).replace("\\", "/")); return str(f).replace("\\", "/")
def brief(name):
    n = slug(name)
    if has("brief"):
        try: return str(SK.brief(n))[:900]
        except Exception as e: print("skills.brief:", repr(e), flush=True)
    c = FU.card(n); return f"{pretty(n)}: {c['stands']}. {c['about']}"[:600]

# ---------- the skill of a video ----------
def of(project_dir):
    """{"name", "file"} or None"""
    r = None
    if has("of"):
        try: r = SK.of(project_dir)
        except Exception as e: print("skills.of:", repr(e), flush=True)
    if isinstance(r, str): r = {"name": r}
    if isinstance(r, dict) and (r.get("name") or r.get("file")):
        n = slug(r.get("name") or os.path.splitext(os.path.basename(r["file"]))[0]); return {"name": n, "file": str(r.get("file") or file_of(n) or "").replace("\\", "/")}
    n = FU.belongs(project_dir)
    try: f = json.load(open(os.path.join(project_dir, "belongs.json"), encoding="utf-8")).get("file")
    except (OSError, ValueError): f = None
    return {"name": n, "file": (f or file_of(n) or "").replace("\\", "/")} if n else None
def use(project_dir, name=None, file=None):
    """the video uses a skill from the list (name) or a file; None for no skill"""
    if file and not name: name = open_file(file)
    if name: FU.known(slug(name)); name = slug(name)
    if has("use"):
        try: SK.use(project_dir, (file or file_of(name) or name) if name else None)
        except Exception as e: print("skills.use:", repr(e), flush=True); FU.belong(project_dir, name)
    else: FU.belong(project_dir, name)
    if name and file:                                                          # kept beside the name, so the chip can show where the file is
        p = os.path.join(project_dir, "belongs.json")
        try: d = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError): d = {}
        d["file"] = str(file).replace("\\", "/"); json.dump(d, open(p, "w", encoding="utf-8"))
    return of(project_dir)

# ---------- creating a skill (page "Create a skill") ----------
def projects_made(work_dir_projects):
    """the videos made in this app: [{name, title, example_of: [skill names]}]"""
    ex = {}
    for n in FU.names():
        for e in formats.examples(n):
            w = (formats.read(n, f"examples/{e}/where.json") or {}).get("project")
            if w: ex.setdefault(os.path.basename(str(w).rstrip("/\\")), []).append(n)
    return [{"name": p["name"], "title": p.get("title") or p["name"], "example_of": ex.get(os.path.basename(p["name"].rstrip("/\\")), []), "folder": os.path.dirname(p["path"]).replace("\\", "/") if p.get("path") else ""} for p in work_dir_projects]
def create_file(name): return os.path.join(formats.home(slug(name)), "create.json")
def progress(name):
    """create.json of the skill, or None"""
    try: return json.load(open(create_file(name), encoding="utf-8"))
    except (OSError, ValueError): return None
def say(c):
    c = dict(c or {})
    c["steps"] = [{**s, "title": FU.plain(s.get("title", "")), "note": FU.plain(s.get("note", "")), "state": PLAIN_STATE.get(s.get("state"), s.get("state"))} for s in c.get("steps", [])]
    c["spent"] = round(sum(float(s.get("cost") or 0) for s in c["steps"]), 3)
    if c.get("estimate"): c["estimate"] = {**c["estimate"], "why": FU.plain(c["estimate"].get("why", ""))}
    return c
def arguments(a):
    name = slug(a.get("name")); vids = [str(v) for v in a.get("videos") or []]; ex = [str(v) for v in a.get("examples") or []]
    if not name: raise ValueError("give the skill a name")
    return name, str(a.get("about") or "").strip(), vids, ex, str(a.get("words") or "").strip()
def plan(a):
    """the plan and the cost, nothing started: {"steps": [{title, cost}], "estimate": {low, high, why}, "words": plain}"""
    name, about, vids, ex, words = arguments(a)
    if not (vids or ex or words): raise ValueError("give it something to learn from: finished videos, videos made here, or your own words")
    if has("create"):
        r = SK.create(name, about, videos=vids, examples=ex, words=words, go=False)
        if isinstance(r, dict) and ("steps" in r or "estimate" in r or "plan" in r): return r
    est = FU.estimate(vids) if vids else {"low": 0.0, "high": 0.0, "minutes": 0, "videos": 0}                      # stand-in
    steps = ([{"id": "watch", "title": "Watch the finished videos and write down how they are made", "cost": est["high"]}] if vids else []) + \
            ([{"id": "examples", "title": "Take the videos made here apart", "cost": 0.3 * len(ex)}] if ex else []) + \
            ([{"id": "words", "title": "Turn your words into rules", "cost": 0.01}] if words else []) + [{"id": "file", "title": "Write the skill file", "cost": 0}]
    low, high = round(est["low"] + 0.3 * len(ex) * 0.5 + (0.01 if words else 0), 2), round(est["high"] + 0.3 * len(ex) + (0.01 if words else 0), 2)
    return {"steps": steps, "estimate": {"low": low, "high": high, "why": est.get("words", "") if vids else "Taking apart a video made here costs about the same as making it did."}}
_threads = {}
def start(app, a):
    """starts the creation in the background; the page reads create.json"""
    name, about, vids, ex, words = arguments(a)
    if not formats.read(name, "format.json"):
        formats.create(name, str(a.get("channel") or ""), about); diary.note("skill", event="created", skill=name, how="the page Create a skill")
    pl = plan(a); old = progress(name)
    if old and old.get("state") == "working": raise ValueError("this skill is being made right now")
    if has("create"):
        r = SK.create(name, about, videos=vids, examples=ex, words=words, go=True)
        app.tell({"type": "formats"}); return say(progress(name) or r if isinstance(r, dict) else {})
    steps = [{"id": s["id"], "title": s["title"], "state": "waiting", "cost": None, "note": ""} for s in pl["steps"]]                      # stand-in
    c = {"name": name, "state": "working", "steps": steps, "estimate": pl["estimate"], "file": None}; formats.write(name, "create.json", c)
    def work():
        for s in c["steps"]:
            if (progress(name) or {}).get("state") == "stopped": return
            s["state"] = "working"; formats.write(name, "create.json", c); app.tell({"type": "formats"}); time.sleep(2)
            s["state"] = "done"; s["cost"] = 0.0; s["note"] = "Stand-in: nothing was learnt"; formats.write(name, "create.json", c)
        c["file"] = save_to(name); c["state"] = "done"; formats.write(name, "create.json", c); app.tell({"type": "formats"})
    t = threading.Thread(target=work, daemon=True); _threads[name] = t; t.start(); return say(c)
def status(name):
    if has("status"):
        try: r = SK.status(slug(name)); return say(progress(name) or (r if isinstance(r, dict) else {}))
        except Exception as e: print("skills.status:", repr(e), flush=True)
    return say(progress(name))
def stop(name):
    if has("stop"): SK.stop(slug(name))
    else:
        c = progress(name)
        if c and c.get("state") == "working": c["state"] = "stopped"; formats.write(slug(name), "create.json", c)
    return status(name)
def go_on(app, a):
    name = slug(a.get("name")); c = progress(name)
    if not c or c.get("state") not in ("stopped", "failed"): raise ValueError("there is nothing to go on with")
    return start(app, a)
