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
def default_file(name): return os.path.join(SKILLS, f"{slug(name)}.skill").replace("\\", "/")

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
def listed():
    try: return {slug(x.get("name")): x for x in (SK.list() if has("list") else []) if isinstance(x, dict)}
    except Exception as e: print("skills.list:", repr(e), flush=True); return {}
def words_of(k, c):
    """a skill file says where it stands by its own path (not by the older formats): {stage, stands, more, examples} or {}"""
    if not k.get("stage"): return {}
    st, stands = {"learn": ("learning", "Learning"), "first videos": ("flagship", "The first ones are made with the flagship"), "build": ("trial", "Built, not proven yet" if k.get("state") == "ready" else "To be built"),
                  "trial": ("trial", "On trial"), "automated": ("auto", "Automated")}.get(k["stage"], (c.get("stage"), c.get("stands")))
    r = {"stage": st, "stands": stands, "more": FU.plain(((k.get("next") or {}).get("words")) or ""), "examples": ((k.get("counts") or {}).get("examples") or [c.get("examples", 0)])[0]}
    if k.get("state") == "creating": r.update(stands="Being created", stage="learning")
    elif k.get("state") == "failed": r.update(stands="The creation did not work out", stage="learning")
    elif k.get("state") == "rules": r.update(stands="Rules only")
    if k.get("note") and k.get("state") in ("creating", "failed", "rules", "learning"): r["more"] = FU.plain(k["note"])
    return r
def _cards(reading=()):
    F = files(); L = listed(); out = []
    for n in FU.names():
        c = FU.card(n, reading); c["file"] = F.get(n); k = L.get(n) or {}
        if k.get("title"): c["title"] = k["title"]
        c.update(words_of(k, c))
        pr = k.get("price") or {}
        if c["price"]["flagship"] is None and pr.get("flagship") is not None: c["price"]["flagship"] = pr["flagship"]
        if c["price"]["now"] is None and pr.get("now") is not None: c["price"]["now"] = pr["now"]
        out.append(c)
    return out
def file_of(name): return files().get(slug(name))

# ---------- opening and saving a file ----------
def open_file(path):
    path = str(path or "").strip().strip('"')
    if not os.path.isfile(path): raise ValueError(f"this file is not there: {path}")
    if not path.lower().endswith(".skill"): raise ValueError("this is not a skill file (a skill file ends with .skill)")
    if has("open"):
        try: r = SK.open(path)
        except SK.SkillError as e: raise ValueError(str(e))
        except (OSError, ValueError) as e: raise ValueError(f"this file could not be read as a skill: {e}")
        n = r.get("name") if isinstance(r, dict) else r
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
        f = None
        if name: f = str(file or file_of(name) or save_to(name))
        SK.use(project_dir, f)
        return of(project_dir)
    FU.belong(project_dir, name)                                                  # stand-in: belongs.json holds the name and, beside it, the file
    if name:
        p = os.path.join(project_dir, "belongs.json")
        try: d = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError): d = {}
        d["file"] = str(file or file_of(name) or "").replace("\\", "/"); json.dump(d, open(p, "w", encoding="utf-8"))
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
    c["spent"] = round(float(c.get("cost") or sum(float(s.get("cost") or 0) for s in c["steps"])), 3)
    if c.get("estimate"): c["estimate"] = {**c["estimate"], "why": FU.plain(c["estimate"].get("why", ""))}
    return c
def arguments(a):
    name = slug(a.get("name")); vids = [str(v) for v in a.get("videos") or []]; ex = [str(v) for v in a.get("examples") or []]
    if not name: raise ValueError("give the skill a name")
    return name, str(a.get("about") or "").strip(), vids, ex, str(a.get("words") or "").strip()
def taken(name):
    """a skill of this name exists already, and it is not a creation that can go on"""
    if slug(name) not in FU.names(): return False
    return (progress(name) or {}).get("state") not in ("waiting", "working", "stopped", "failed")
def plan(a):
    """the plan and the cost, nothing started and nothing written: {"steps": [{title, cost}], "estimate": {low, high, why}}"""
    name, about, vids, ex, words = arguments(a)
    if not (vids or ex or words): raise ValueError("give it something to learn from: finished videos, videos made here, or your own words")
    if taken(name): raise ValueError(f"there is a skill called {pretty(name)} already: choose another name")
    if has("estimate"):
        for v in vids:
            if not os.path.isfile(v) and not os.path.isdir(v): raise ValueError(f"this video is not there: {v}")
        r = SK.estimate(vids, ex, words); steps = [{**x, "cost": (x.get("may_cost") or [0, 0])[1], "low": (x.get("may_cost") or [0, 0])[0]} for x in r["steps"] if x.get("state") != "skipped"]
        return {"steps": steps, "estimate": r["estimate"], "kind": r.get("kind")}
    est = FU.estimate(vids) if vids else {"low": 0.0, "high": 0.0, "minutes": 0, "videos": 0}                      # stand-in
    steps = ([{"id": "gather", "title": "Watch the finished videos and write down how they are made", "cost": est["high"]}] if vids else []) + \
            ([{"id": "take_apart", "title": "Take the videos made here apart", "cost": 0.3 * len(ex)}] if ex else []) + \
            ([{"id": "words", "title": "Turn your words into rules", "cost": 0.01}] if words else []) + [{"id": "save", "title": "Write the skill file", "cost": 0}]
    low, high = round(est["low"] + 0.3 * len(ex) * 0.5 + (0.01 if words else 0), 2), round(est["high"] + 0.3 * len(ex) + (0.01 if words else 0), 2)
    return {"steps": steps, "estimate": {"low": low, "high": high, "why": est.get("words", "") if vids else "Taking apart a video made here costs about the same as making it did."}}
def payback(est, cards_):
    """the line under the cost: what creating costs, what one video costs with the flagship and with the skill, after how many it pays back"""
    if est.get("payback"): return str(est["payback"])
    hi = float(est.get("high") or 0)
    if hi <= 0: return ""
    v = est.get("video") or {}
    if v.get("flagship") is not None and v.get("skill") is not None:
        a = est.get("pays_back_after"); return f"Creating it costs up to ${hi:.2f}. One video costs about ${v['flagship']:.2f} with the flagship and about ${v['skill']:.2f} with the skill." + (f" It pays back after about {a} video{'s' if a != 1 else ''}." if a else " It pays back only once it is built: first make one or two videos with it.")
    fl = [c["price"]["flagship"] for c in cards_ if c["price"]["flagship"]]; nw = [c["price"]["now"] for c in cards_ if c["price"]["now"]]
    f, k = (sum(fl) / len(fl)) if fl else 2.0, (sum(nw) / len(nw)) if nw else 0.10; n = max(1, -(-hi // max(0.01, f - k)))
    return f"Creating it costs up to ${hi:.2f}. One video costs about ${f:.2f} with the flagship and about ${k:.2f} with the skill. It pays back after about {int(n)} video{'s' if n != 1 else ''}."
def command(a):
    """the tool of the creator, as the hidden helper runs it (the step of a Work)"""
    name, about, vids, ex, words = arguments(a)
    return ["skill_create.py", name, "--about", about or pretty(name), *[x for v in vids for x in ("--video", v)], *[x for e in ex for x in ("--example", e)], *(["--words", words] if words else []), "--go"]
def start(app, a):
    """starts the creation in the background (the hidden helper copy runs tools/skill_create.py); the page reads create.json"""
    name, about, vids, ex, words = arguments(a)
    old = progress(name)
    if old and old.get("state") == "working" and any(w.state == "run" and w.fmt == name for w in app.works.values()): raise ValueError("this skill is being made right now")
    pl = plan(a)                                                                 # refuses when there is nothing to learn from, or the name is taken
    if not formats.read(name, "format.json"):
        formats.create(name, str(a.get("channel") or ""), about); diary.note("skill", event="created", skill=name, how="the page Create a skill")
    if has("create"):
        try: SK.create(name, about, videos=vids, examples=ex, words=words, go=False)     # writes the plan and the arguments the creator reads
        except SK.SkillError as e: raise ValueError(str(e))
        app.skill_work(name, command(a)); time.sleep(0.2); return say(progress(name) or {"name": name, "state": "working", "steps": [], "file": None})
    steps = [{"id": s["id"], "title": s["title"], "state": "waiting", "cost": None, "note": ""} for s in pl["steps"]]                      # stand-in
    c = {"name": name, "state": "working", "steps": steps, "estimate": pl["estimate"], "file": None}; formats.write(name, "create.json", c)
    def work():
        for s in c["steps"]:
            if (progress(name) or {}).get("state") == "stopped": return
            s["state"] = "working"; formats.write(name, "create.json", c); app.tell({"type": "formats"}); time.sleep(2)
            s["state"] = "done"; s["cost"] = 0.0; s["note"] = "Stand-in: nothing was learnt"; formats.write(name, "create.json", c)
        c["file"] = save_to(name); c["state"] = "done"; formats.write(name, "create.json", c); app.tell({"type": "formats"})
    threading.Thread(target=work, daemon=True).start(); return say(c)
def status(name):
    c = progress(name)
    if c is None and has("status"):
        try: c = SK.status(slug(name))
        except Exception as e: print("skills.status:", repr(e), flush=True)
    return say(c)
def stop(name, alive=True):
    """asks the creation to stop after its step (what is done stays); alive: a background job of this app is still at it"""
    n = slug(name)
    if has("stop") and alive:
        try: SK.stop(n)
        except Exception as e: print("skills.stop:", repr(e), flush=True)
    c = progress(n)
    if c and c.get("state") == "working" and (not alive or not has("stop")):
        c["state"] = "stopped"; formats.write(n, "create.json", c)
        try: os.remove(formats.home(n, "create", "stop.json"))
        except OSError: pass
    return status(n)
def go_on(app, a):
    c = progress(slug(a.get("name")))
    if not c or c.get("state") not in ("stopped", "failed"): raise ValueError("there is nothing to go on with")
    return start(app, a)

# ---------- the path: Learn, First videos, Build, Trial, Automated (worked out from what exists; skills.show may say it itself later) ----------
def show(name):
    try: return SK.show(slug(name)) if has("show") else {}
    except Exception as e: print("skills.show:", repr(e), flush=True); return {}
def path(name):
    n = slug(name); d = show(n); c = FU.card(n); R = FU.runs(n); wf = formats.read(n, "workflow.json")
    jobs = (d.get("jobs") or []) or ((wf or {}).get("jobs") or [])
    learnt = bool((d.get("style") or {}).get("findings") or (d.get("style") or {}).get("summary") or c["read"])
    built = bool(wf) or (d.get("state") == "ready" and bool(jobs))
    mine = [r for r in R if wf and r.get("workflow") == wf.get("version")]; passed = [r for r in mine if str((r.get("judged") or {}).get("decision", "")).startswith("pass")]
    ex = c["examples"]; auto = c["stage"] == "auto"
    S = [("learn", "Learn", learnt, "Learnt from finished videos" if learnt else "Optional: not learnt from finished videos yet"),
         ("first", "First videos", ex >= 2, f"{min(ex, 2)} of 2 first videos made"),
         ("build", "Build", built, "Built" + (f", version {c['version']}" if c["version"] else "") if built else "Not built yet"),
         ("trial", "Trial", auto or (built and len(passed) >= 3), f"{len(passed)} of 3 trial videos passed" if built else "Starts after the build"),
         ("auto", "Automated", auto, "Makes videos by itself" if auto else "Not yet")]
    now = next((k for k, _, ok, _ in S[1:] if not ok), "auto")
    if not learnt and ex == 0 and not built and d.get("state") != "rules": now = "learn"
    NXT = {"learn": ("Learn from finished videos...", "learn", "Choose finished videos; the crew watches them and writes down how they are made."),
           "first": ("Make a first video with this skill", "video", "The flagship makes it with your notes, in a fresh chat. Keep it as an example when it is good."),
           "build": ("Ask Claude to build it", "ask", "Claude takes the first videos apart and tells you the cost before anything is paid."),
           "trial": ("Make a video with this skill", "video", "Watch it: your notes teach the skill."),
           "auto": ("Make a video with this skill", "video", "")}
    nxt = NXT[now]
    if has("path"):                                                              # the other side says it too: its words and counts win
        try:
            r = SK.path(n); k = {"learn": "learn", "first videos": "first", "build": "build", "trial": "trial", "automated": "auto"}.get(r.get("stage"), now); now = k
            order = [x[0] for x in S]; cnt = r.get("counts") or {}
            S = [(a, b, order.index(a) < order.index(k) or (a == "learn" and learnt), (f"{cnt['examples'][0]} of {cnt['examples'][1]} first videos made" if a == "first" and cnt.get("examples") else f"{cnt['trial'][0]} of {cnt['trial'][1]} trial videos passed" if a == "trial" and cnt.get("trial") and built else w)) for a, b, ok, w in S]
            S = [(a, b, ok, "Built, not proven on a whole video yet" if a == "build" and k == "build" and built else w) for a, b, ok, w in S]
            nxt = NXT[now]
            if (r.get("next") or {}).get("words"): nxt = (nxt[0], nxt[1], r["next"]["words"])
            if "pair waiting" in ((r.get("next") or {}).get("words") or ""): nxt = ("Look at the pair waiting for you", "waiting", r["next"]["words"])
        except Exception as e: print("skills.path:", repr(e), flush=True)
    return {"now": now, "steps": [{"id": k, "title": t, "state": "done" if ok else "now" if k == now else "later", "count": w} for k, t, ok, w in S], "next": {"label": nxt[0], "do": nxt[1], "why": nxt[2], "text": f"Build the skill {pretty(n)}. Tell me the cost first."}}
def cards(reading=()):
    out = _cards(reading)
    for c in out:
        try: c["path"] = path(c["name"])
        except Exception as e: print("path:", repr(e), flush=True)
    return out
# ---------- what it needs from the owner ----------
def needs(name):
    n = slug(name); d = show(n); given = formats.read(n, "given.json", {}) or {}; out = []
    for m in d.get("material") or []:
        f = [x for x in [m.get("path")] if x]
        out.append({"id": m.get("id"), "what": m.get("what", ""), "why": m.get("why", ""), "kind": "file", "required": True, "many": (m.get("key") or m.get("id")) in ("meme", "voice", "sounds"), "files": f, "there": bool(m.get("have")),
                    "instead": m.get("used_instead", ""), "where": m.get("there_in", "")})
    if out: return out
    for x in d.get("needs") or []:
        files = [f for f in (given.get(x.get("id")) or x.get("files") or [])]
        out.append({"id": x.get("id"), "what": x.get("what", ""), "why": x.get("why", ""), "kind": x.get("kind", ""), "required": x.get("required", True), "many": x.get("many", False), "files": files, "there": bool(files or x.get("there") or x.get("have"))})
    return out
def give(name, nid, paths):
    n = slug(name); paths = [str(p).replace("\\", "/") for p in paths]
    if not paths: raise ValueError("choose a file")
    if not any(x["id"] == nid for x in needs(n)): raise ValueError("this skill does not ask for that")
    if has("give"):
        for x in paths[:1] if any(m.get("id") == nid for m in show(n).get("material") or []) else paths: SK.give(n, nid, x)
    else:                                                                        # stand-in: the choice is kept beside the skill
        g = formats.read(n, "given.json", {}) or {}; g[nid] = sorted(set(g.get(nid, []) + paths)); formats.write(n, "given.json", g)
    diary.note("skill", event="given", skill=n, what=nid, files=len(paths)); return needs(n)
def jobs(name, old):
    """who does what, from the skill file when it has jobs (else the older workflow's): the fields the table reads; proven = on a whole video"""
    d = show(slug(name)); J = d.get("jobs") or []
    if not J: return [{**j, "proven": None} for j in old]
    fl = ((d.get("measured") or {}).get("flagship") or {}).get("price")
    return [{"id": j.get("id"), "what": j.get("what", ""), "who": j.get("who"), "level": None, "price": j.get("price"), "before": fl if j.get("id") in ("beats", "edit_list", "write") else None, "before_who": "opus" if fl and j.get("id") in ("beats", "edit_list", "write") else None,
             "score": j.get("score"), "best": None, "verdict": j.get("verdict") or ("done by code: free" if j.get("who") in ("code", "find") else ""), "runs": None, "proven": str(j.get("proven") or "").lower().startswith("whole")} for j in J]
def versions(name, old):
    """the versions of a skill: its history (what changed, when, what it cost); the older workflow's list when it has no file"""
    d = show(slug(name)); H = d.get("history") or []
    if not H: return old
    return [{"version": h.get("version"), "why": FU.plain(h.get("what", "")), "saved": h.get("when", ""), "who": {}, "price": None, "kept": True} for h in reversed(H)]
def extra(name):
    """what the page of one skill shows beside formats_ui.detail"""
    n = slug(name); d = show(n); pr = {}
    for j in d.get("jobs") or []: pr[j.get("id")] = str(j.get("proven") or "").lower().startswith("whole")
    return {"file": file_of(n), "path": path(n), "needs": needs(n), "proven": pr, **words_of(listed().get(n) or {}, {})}
# ---------- a video made with a skill (the form in the editor) ----------
def inputs(name):
    d = show(name); L = SK.inputs(d) if has("inputs") else d.get("inputs")
    if not L: L = [{"id": x.get("id"), "what": x.get("what"), "kind": x.get("kind"), "required": x.get("required", True), "many": x.get("many", False)} for x in d.get("needs") or []]
    return [{"id": x["id"], "what": x.get("what", ""), "kind": x.get("kind") or x.get("type") or "text", "required": bool(x.get("required", True)), "many": bool(x.get("many")) or x.get("type") == "files", **({"pattern": x["pattern"]} if x.get("pattern") else {})} for x in L if x.get("id")]
def files_in(folder, kind=None, pattern=None, limit=300):
    """the files of a folder that fit an input (its kind of file and its name pattern) -> absolute paths, sorted (not the folders inside)"""
    import fnmatch
    ext = {"video": (".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"), "audio": (".wav", ".mp3", ".m4a", ".ogg", ".flac", ".aac"), "picture": (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp")}.get(str(kind or ""), ())
    if not os.path.isdir(str(folder)): raise ValueError(f"this folder is not there: {folder}")
    out = [os.path.join(folder, f).replace("\\", "/") for f in sorted(os.listdir(folder)) if os.path.isfile(os.path.join(folder, f)) and (not ext or f.lower().endswith(ext)) and (not pattern or fnmatch.fnmatch(f.lower(), str(pattern).lower()))]
    return out[:limit]
def run_plan(name, inp):
    n = slug(name)
    if not has("run"): return {"steps": [], "estimate": {"low": 0, "high": 0, "why": "stand-in"}}
    try: r = SK.run(n, inp, go=False)
    except SK.SkillError as e: raise ValueError(str(e))
    return {**(r.get("plan") or {}), "command": r.get("command")}
def run_command(name, inp):
    n = slug(name); c = ["skill_run.py", n, "--text", str(inp.get("text") or ""), "--title", str(inp.get("title") or pretty(n))]
    for f in inp.get("files") or []: c += ["--file", str(f)]
    return c + ["--go"]
