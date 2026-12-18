# What the app shows and starts about SKILLS (one skill = one file <Name>.skill): the list, the page "Create a skill", the skill chosen for a video,
# the chat's tool `skill`. The real functions are in engine/skills.py (skills/README.md is the authority); this file only turns them into what the
# pages read. There are no stand-ins: when skills.py says no, the owner is told why.
import os, re, json, time, hashlib
import formats, diary, formats_ui as FU
import skills as SK
APP = FU.APP; SKILLS = os.path.join(APP, "skills"); PLAIN_STATE = {"waiting": "waiting", "working": "working", "done": "done", "failed": "failed", "stopped": "stopped", "skipped": "skipped"}
def pretty(n): s = str(n).replace("_", " ").strip(); return s[:1].upper() + s[1:]
def slug(t): return re.sub(r"[^a-z0-9]+", "_", str(t or "").lower()).strip("_")[:60]
def default_file(name): return os.path.join(SKILLS, f"{slug(name)}.skill").replace("\\", "/")
def sure(fn, *a, **k):
    """calls skills.py; what it refuses comes out as a plain ValueError for the owner"""
    try: return getattr(SK, fn)(*a, **k)
    except SK.SkillError as e: raise ValueError(str(e))
    except (OSError, json.JSONDecodeError) as e: raise ValueError(f"this could not be read: {e}")

# ---------- the list: skill FILES only ----------
def listing():
    """([skills.list() items that have a file], a plain problem or None)"""
    try: return [x for x in SK.list() if isinstance(x, dict) and x.get("file")], None
    except Exception as e: print("skills.list:", repr(e), flush=True); return [], f"The list of skills could not be read ({e.__class__.__name__}: {str(e)[:160]})."
def listed(): return {slug(x.get("name")): x for x in listing()[0]}
def files(): return {n: str(x["file"]).replace("\\", "/") for n, x in listed().items()}
def file_of(name): return files().get(slug(name))
def known(name):
    n = slug(name)
    if n not in listed(): raise ValueError(f"there is no skill '{n}' in your list" if n else "say which skill")
    return n
def words_of(k, c):
    """a skill file says where it stands by its own path: {stage, stands, more, examples}"""
    st, stands = {"learn": ("learning", "Learning"), "first videos": ("flagship", "The first ones are made with the flagship"), "build": ("trial", "Built, not proven yet" if k.get("state") == "ready" else "To be built"),
                  "trial": ("trial", "On trial"), "automated": ("auto", "Automated")}.get(k.get("stage"), (c.get("stage"), c.get("stands")))
    r = {"stage": st, "stands": stands, "more": FU.plain(((k.get("next") or {}).get("words")) or ""), "examples": ((k.get("counts") or {}).get("examples") or [c.get("examples", 0)])[0]}
    if k.get("state") == "creating": r.update(stands="Being created", stage="learning")
    elif k.get("state") == "failed": r.update(stands="The creation did not work out", stage="learning")
    elif k.get("state") == "rules": r.update(stands="Rules only")
    if k.get("note") and k.get("state") in ("creating", "failed", "rules", "learning"): r["more"] = FU.plain(k["note"])
    return r
def gone(f): return bool(f) and not os.path.isfile(f)
def cards(reading=()):
    """one card for each skill file; the page's path is added"""
    out = []
    for n, k in listed().items():
        try: c = FU.card(n, reading)
        except (OSError, ValueError, KeyError) as e: print("card:", repr(e), flush=True); c = {"name": n, "channel": "", "about": "", "created": "", "stage": "learning", "stands": "", "more": "", "examples": 0, "runs": 0, "waiting": 0, "price": {"flagship": None, "now": None, "measured": False}, "version": None, "read": False}
        c["file"] = str(k["file"]).replace("\\", "/"); c["title"] = k.get("title") or pretty(n); c["gone"] = gone(c["file"]); c.update(words_of(k, c)); c["waiting"] = k.get("waiting", c["waiting"])
        pr = k.get("price") or {}
        for w in ("flagship", "now"):
            if c["price"][w] is None and pr.get(w) is not None: c["price"][w] = pr[w]
        try: c["path"] = path(n)
        except Exception as e: print("path:", repr(e), flush=True)
        out.append(c)
    return out

# ---------- opening and saving a file ----------
def open_file(path):
    path = str(path or "").strip().strip('"')
    if not os.path.isfile(path): raise ValueError(f"this file is not there: {path}")
    if not path.lower().endswith(".skill"): raise ValueError("this is not a skill file (a skill file ends with .skill)")
    r = sure("open", path); n = slug(r.get("name"))
    diary.note("skill", event="opened", skill=n, file=path.replace("\\", "/")); return n
def save_to(name, path=None, share=False):
    """writes the skill file (to its place, or to path: a copy the owner chose); returns the file written"""
    n = known(name)
    if path:
        path = str(path).replace("\\", "/")
        if not path.lower().endswith(".skill"): raise ValueError("a skill file must end with .skill")
        if os.path.exists(path) and not os.path.isfile(path): raise ValueError("that is a folder, not a file")
        if os.path.isfile(path):                                                  # only a skill file may be replaced
            try: d = json.load(open(path, encoding="utf-8")); ok = isinstance(d, dict) and "skill" in d
            except (OSError, ValueError): ok = False
            if not ok: raise ValueError("a file with that name is there already and it is not a skill file: choose another name")
    f = sure("save", n, path, share=True) if share else sure("save", n, path) if path else sure("save", n)
    f = f.get("file") if isinstance(f, dict) else f
    if not f or not os.path.isfile(f): raise ValueError("the file could not be written")
    diary.note("skill", event="saved", skill=n, file=str(f).replace("\\", "/")); return str(f).replace("\\", "/")
def brief(name):
    try: return str(SK.brief(slug(name)))[:900]
    except Exception as e: print("skills.brief:", repr(e), flush=True); return f"{pretty(name)} (its description could not be read)"

# ---------- the skill of a video ----------
def of(project_dir):
    """{"name", "file"} or None"""
    try: r = SK.of(project_dir)
    except Exception as e: print("skills.of:", repr(e), flush=True); return None
    if not isinstance(r, dict) or not (r.get("name") or r.get("file")): return None
    n = slug(r.get("name") or os.path.splitext(os.path.basename(r["file"]))[0]); f = str(r.get("file") or file_of(n) or "").replace("\\", "/")
    return {"name": n, "file": f, "gone": gone(f)}
def use(project_dir, name=None, file=None):
    """the video uses a skill from the list (name) or a file; None for no skill"""
    if file and not name: name = open_file(file)
    if not name: sure("use", project_dir, None); return None
    n = known(name); f = str(file or file_of(n) or save_to(n)); sure("use", project_dir, f); return of(project_dir)

# ---------- creating a skill (page "Create a skill") ----------
def projects_made(work_dir_projects):
    """the videos made in this app: [{name, title, example_of: [skill names]}]"""
    ex = {}
    for n in listed():
        for e in formats.examples(n):
            w = (formats.read(n, f"examples/{e}/where.json") or {}).get("project")
            if w: ex.setdefault(os.path.basename(str(w).rstrip("/\\")), []).append(n)
    return [{"name": p["name"], "title": p.get("title") or p["name"], "example_of": ex.get(os.path.basename(p["name"].rstrip("/\\")), []), "folder": os.path.dirname(p["path"]).replace("\\", "/") if p.get("path") else ""} for p in work_dir_projects]
def create_file(name): return os.path.join(formats.home(slug(name)), "create.json")
def progress(name):
    """create.json of the skill, or None"""
    try: return json.load(open(create_file(name), encoding="utf-8"))
    except (OSError, ValueError): return None
def interrupted(name, c):
    """create.json says "working" but nothing of this app is at it (the app was closed or crashed): it says so, truthfully, and can be gone on with"""
    c["state"] = "stopped"; c["updated"] = FU.now()
    for s in c.get("steps", []):
        if s.get("state") == "working": s["state"] = "waiting"; s["note"] = "It was at this step when the app was closed."
    c["interrupted"] = True
    try: formats.write(slug(name), "create.json", c)
    except OSError as e: print("create.json:", repr(e), flush=True)
    try: os.remove(formats.home(slug(name), "create", "stop.json"))
    except OSError: pass
    return c
def settle(live=()):
    """at the start of the app and before a page reads: every creation that says "working" and has no live work is stopped (skills.runs does the same for runs)"""
    for n in FU.names():
        c = progress(n)
        if c and c.get("state") == "working" and n not in live: interrupted(n, c)
def say(c, alive=None):
    """what the page reads; alive: True/False when this app knows whether work on it is running"""
    if not c: return c
    c = dict(c); name = c.get("name") or ""
    if alive is False and c.get("state") == "working": c = interrupted(name, dict(c))
    if c.get("kind") == "rules": c["steps"] = [s for s in c.get("steps", []) if s.get("id") not in ("take_apart", "test", "who")]       # your own words need no taking apart
    c["steps"] = [{**s, "title": FU.plain(s.get("title", "")), "note": FU.plain(s.get("note", "")), "state": PLAIN_STATE.get(s.get("state"), s.get("state"))} for s in c.get("steps", [])]
    c["spent"] = round(float(c.get("cost") or sum(float(s.get("cost") or 0) for s in c["steps"])), 3)
    c["starting"] = bool(alive and c.get("state") == "waiting")                     # the plan is written and the helper copy of the app is starting
    if c["starting"]: c["state"] = "working"
    if c.get("estimate"): c["estimate"] = {**c["estimate"], "why": FU.plain(c["estimate"].get("why", ""))}
    return c
def arguments(a):
    name = slug(a.get("name")); vids = [str(v) for v in a.get("videos") or []]; ex = [str(v) for v in a.get("examples") or []]
    if not name: raise ValueError("give the skill a name")
    return name, str(a.get("about") or "").strip(), vids, ex, str(a.get("words") or "").strip()
def allowed(a):
    """what the owner allowed this skill (storage, source, credits a video), checked; the defaults when the page sent nothing"""
    import sound_ui as SD
    return SD.clean_allowance(a.get("allowance"))
def taken(name):
    """a skill file of this name exists already (and it is not a creation that can go on)"""
    return slug(name) in listed() and (progress(name) or {}).get("state") not in ("waiting", "working", "stopped", "failed", "limit", "over")
def plan(a):
    """the plan and the cost, nothing started and nothing written: {"steps": [{title, cost}], "estimate": {low, high, why}}"""
    name, about, vids, ex, words = arguments(a)
    if not (vids or ex or words): raise ValueError("give it something to learn from: finished videos, videos made here, or your own words")
    if taken(name): raise ValueError(f"there is a skill called {pretty(name)} already: choose another name")
    for v in vids:
        if not os.path.isfile(v) and not os.path.isdir(v): raise ValueError(f"this video is not there: {v}")
    al = allowed(a); r = sure("estimate", vids, ex, words); steps = [{**x, "cost": (x.get("may_cost") or [0, 0])[1], "low": (x.get("may_cost") or [0, 0])[0]} for x in r["steps"] if x.get("state") != "skipped" and not (r.get("kind") == "rules" and x.get("id") in ("take_apart", "test", "who"))]      # your own words need no taking apart
    import sound_ui as SD
    r["estimate"] = {**r["estimate"], "why": FU.plain(r["estimate"].get("why", "")), "note": FU.plain(r["estimate"].get("note", ""))}
    return {"steps": steps, "estimate": r["estimate"], "kind": r.get("kind"), "lines": SD.lines_for_creation(al), "allowance": al}
def key_of(*parts):
    """what a plan was made for: the start must be the same thing the owner was shown"""
    return hashlib.sha1(json.dumps(parts, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")).hexdigest()[:16]
def plan_key(a):
    n, about, v, e, w = arguments(a); return key_of("create", n, v, e, w, allowed(a))
def payback(est, cards_):
    """the line under the cost: what creating costs, what one video costs with the flagship and with the skill, after how many it pays back"""
    if est.get("payback"): return str(est["payback"])
    hi = float(est.get("high") or 0)
    if hi <= 0: return ""
    v = est.get("video") or {}
    if v.get("flagship") is not None and v.get("skill") is not None:
        a = est.get("pays_back_after"); D = FU.dwords; return f"Creating it costs up to {D(hi)}. One video costs about {D(v['flagship'])} with the flagship and about {D(v['skill'])} with the skill." + (f" It pays back after about {a} video{'s' if a != 1 else ''}." if a else " It pays back only once it is built: first make one or two videos with it.")
    fl = [c["price"]["flagship"] for c in cards_ if c["price"]["flagship"]]; nw = [c["price"]["now"] for c in cards_ if c["price"]["now"]]
    f, k = (sum(fl) / len(fl)) if fl else 2.0, (sum(nw) / len(nw)) if nw else 0.10; n = max(1, -(-hi // max(0.01, f - k)))
    D = FU.dwords; return f"Creating it costs up to {D(hi)}. One video costs about {D(f)} with the flagship and about {D(k)} with the skill. It pays back after about {int(n)} video{'s' if n != 1 else ''}."
def command(a):
    """the tool of the creator, as the hidden helper runs it (the step of a Work); `--x=value` so a value that starts with a dash is still a value"""
    name, about, vids, ex, words = arguments(a)
    return ["skill_create.py", name, f"--about={about or pretty(name)}", *[f"--video={v}" for v in vids], *[f"--example={e}" for e in ex], *([f"--words={words}"] if words else []), "--go"]
def start(app, a):
    """starts the creation in the background (the hidden helper copy runs tools/skill_create.py); the page reads create.json"""
    name, about, vids, ex, words = arguments(a)
    if app.busy(): raise ValueError("Other skill work is still running. Wait for it, or stop it.")
    plan(a)                                                                      # refuses when there is nothing to learn from, or the name is taken
    import sound_ui as SD; SD.R.set_allowance(name, **allowed(a))                # what it may keep, fetch and spend: written before anything is made, and kept in the file when the file is written
    sure("create", name, about, videos=vids, examples=ex, words=words, go=False)     # writes the plan and the arguments the creator reads
    diary.note("skill", event="created", skill=name, how="the page Create a skill")
    try: app.skill_work(name, command(a))
    except Exception:                                                            # it did not start (another work won the race): the plan that was written for it goes away again
        c = progress(name)
        if c and c.get("state") == "waiting" and not c.get("started"):
            try: os.remove(create_file(name))
            except OSError: pass
        raise
    time.sleep(0.2); return say(progress(name) or {"name": name, "state": "working", "steps": [], "file": None}, True)
def status(name, alive=None):
    n = slug(name)
    try: c = SK.status(n)                                                          # it sees a creator that was killed, and says so in create.json
    except Exception as e: print("skills.status:", repr(e), flush=True); c = progress(n)
    if c and c.get("state") == "done": keep_allowance(n)
    return say(c, alive)
def keep_allowance(n):
    """the allowance was written beside the resources before the file existed: once the file is there it keeps it too"""
    import sound_ui as SD
    try:
        if n in listed() and not show(n).get("allowance"): SD.R.set_allowance(n)
    except Exception as e: print("allowance:", repr(e), flush=True)
def stop(name, alive=True):
    """asks the creation to stop after its step (what is done stays); alive: a background job of this app is still at it"""
    n = slug(name)
    if alive: sure("stop", n)
    c = progress(n)
    if c and c.get("state") == "working" and not alive: interrupted(n, c)
    return status(n, alive)
def go_on(app, a):
    """goes on from where it stopped (what is done is kept): the arguments are the ones the creation was started with, not what a page happens to send"""
    n = slug(a.get("name")); c = progress(n)
    if not c or c.get("state") not in ("stopped", "failed", "limit", "over"): raise ValueError("there is nothing to go on with")
    old = formats.read(n, "create/args.json") or {}
    if not old: raise ValueError("what it was started with is not there any more: start it again")
    try: os.remove(formats.home(n, "create", "stop.json"))
    except OSError: pass
    import sound_ui as SD
    return start(app, {"name": n, "about": old.get("about", ""), "videos": old.get("videos", []), "examples": old.get("examples", []), "words": old.get("words", ""), "allowance": SD.R.allowance(n)})
def running_name(app):
    """the skill that is being created now, if any"""
    return next((x.fmt for x in app.works.values() if x.state == "run" and x.kind == "create"), None)
# ---------- the path: Learn, First videos, Build, Trial, Automated (skills.path says it) ----------
TITLES = {"learn": "Learn", "first videos": "First videos", "build": "Build", "trial": "Trial", "automated": "Automated"}
def show(name):
    try: return SK.show(slug(name))
    except Exception as e: print("skills.show:", repr(e), flush=True); return {}
def path(name):
    n = slug(name); r = SK.path(n); cnt = r.get("counts") or {}; now = r.get("stage") or "learn"; order = list(SK.STAGES); at = order.index(now) if now in order else 0
    ex, tr = cnt.get("examples") or [0, 2], cnt.get("trial") or [0, 3]
    what = {"learn": ("Learnt from finished videos" if cnt.get("style") else "Optional: not learnt from finished videos yet"), "first videos": f"{ex[0]} of {ex[1]} first videos made",
            "build": "Built" if at > 2 else "Not built yet", "trial": f"{tr[0]} of {tr[1]} trial videos passed" if at >= 2 else "Starts after the build", "automated": "Makes videos by itself" if at >= 4 else "Not yet"}
    if now == "build" and (show(n).get("state") == "ready"): what["build"] = "Built, not proven on a whole video yet"
    steps = [{"id": k, "title": TITLES[k], "state": "done" if i < at or (k == "learn" and cnt.get("style")) else "now" if i == at else "later", "count": what[k]} for i, k in enumerate(order)]
    words = FU.plain((r.get("next") or {}).get("words") or "")
    NXT = {"learn": ("Learn from finished videos...", "learn"), "first videos": ("Make a first video with this skill", "video"), "build": ("Ask Claude to build it", "ask"), "trial": ("Make a video with this skill", "video"), "automated": ("Make a video with this skill", "video")}
    label, do = NXT.get(now, NXT["learn"])
    if "pair waiting" in words or "waiting for you" in words: label, do = "Look at what is waiting for you", "waiting"
    return {"now": {"learn": "learn", "first videos": "first", "build": "build", "trial": "trial", "automated": "auto"}.get(now, "learn"), "steps": [{**s, "id": {"first videos": "first", "automated": "auto"}.get(s["id"], s["id"])} for s in steps],
            "next": {"label": label, "do": do, "why": words, "text": f"Build the skill {pretty(n)}. Tell me the cost first."}}
# ---------- what it needs from the owner ----------
def needs(name):
    n = slug(name); d = show(n); out = []
    for m in d.get("material") or []:
        f = [x for x in [m.get("path")] if x]
        out.append({"id": m.get("id"), "what": m.get("what", ""), "why": m.get("why", ""), "kind": "file", "required": True, "many": (m.get("key") or m.get("id")) in ("meme", "voice", "sounds"), "files": f, "there": bool(m.get("have")),
                    "instead": m.get("used_instead", ""), "where": m.get("there_in", ""), "trusted": m.get("trusted") is not False, "note": FU.plain(m.get("note") or "")})
    if out: return out
    for x in d.get("needs") or []:
        files = [f for f in (x.get("files") or [])]
        out.append({"id": x.get("id"), "what": x.get("what", ""), "why": x.get("why", ""), "kind": x.get("kind", ""), "required": x.get("required", True), "many": x.get("many", False), "files": files, "there": bool(files or x.get("there") or x.get("have")), "trusted": x.get("trusted") is not False})
    return out
def give(name, nid, paths):
    n = known(name); paths = [str(p).replace("\\", "/") for p in paths]
    if not paths: raise ValueError("choose a file")
    if not any(x["id"] == nid for x in needs(n)): raise ValueError("this skill does not ask for that")
    for x in paths[:1]: sure("give", n, nid, x)
    diary.note("skill", event="given", skill=n, what=nid, files=len(paths)); return needs(n)
def jobs(name, old):
    """who does what, from the skill file when it has jobs: the fields the table reads; proven = on a whole video"""
    d = show(slug(name)); J = d.get("jobs") or []
    if not J: return [{**j, "proven": None} for j in old]
    fl = ((d.get("measured") or {}).get("flagship") or {}).get("price")
    return [{"id": j.get("id"), "what": j.get("what", ""), "who": j.get("who"), "level": None, "price": j.get("price"), "before": fl if j.get("id") in ("beats", "edit_list", "write") else None, "before_who": "opus" if fl and j.get("id") in ("beats", "edit_list", "write") else None,
             "score": j.get("score"), "best": None, "verdict": j.get("verdict") or ("done by code: free" if j.get("who") in ("code", "find") else ""), "runs": None, "proven": str(j.get("proven") or "").lower().startswith("whole")} for j in J]
def versions(name, old):
    """the versions of a skill: its history (what changed, when, what it cost)"""
    H = show(slug(name)).get("history") or []
    if not H: return old
    return [{"version": h.get("version"), "why": FU.plain(h.get("what", "")), "saved": h.get("when", ""), "who": {}, "price": None, "kept": True} for h in reversed(H)]
def extra(name):
    """what the page of one skill shows beside formats_ui.detail"""
    n = slug(name); d = show(n); pr = {}
    for j in d.get("jobs") or []: pr[j.get("id")] = str(j.get("proven") or "").lower().startswith("whole")
    k = listed().get(n) or {}; f = file_of(n); st = d.get("style") or {}; F = [x for x in st.get("findings") or [] if isinstance(x, dict)]
    ok = lambda x: str(x.get("sure", "")).lower().startswith("sure")
    import sound_ui as SD
    r = {"allowance": SD.allowance_page(n), "file": f, "gone": gone(f), "path": path(n), "needs": needs(n), "proven": pr, "title": k.get("title") or pretty(n), "about_skill": FU.plain(d.get("about") or ""), "made": runs_of(n), "privacy": [FU.plain(x) for x in ((d.get("privacy") or {}).get("left") or [])][:6], **{a: b for a, b in words_of(k, {}).items() if a != "examples"}}      # "examples" there is a number: the page needs the list of examples
    if st.get("summary"): r["summary"] = FU.plain(st["summary"])
    if F: r["sure"] = [{"id": x.get("id"), "area": "", "what": x.get("finding", ""), "why": x.get("why", ""), "videos": x.get("from", "")} for x in F if ok(x)]; r["unsure"] = [{"id": x.get("id"), "area": "", "what": x.get("finding", ""), "why": x.get("why", ""), "try": "", "videos": x.get("from", "")} for x in F if not ok(x)]
    B = d.get("beats") or {}
    if B: r["kinds"] = [{"name": pretty(i), "what": FU.plain(b.get("what", ""))} for i, b in B.items() if isinstance(b, dict) and b.get("what")][:14]
    if d.get("rules"): r["rules"] = [{"id": x.get("id"), "rule": FU.plain(x.get("rule", "")), "scope": x.get("scope", "from now on"), "jobs": x.get("jobs") or [], "sure": x.get("sure", "sure"), "source": x.get("source") or {}, "added": x.get("added", ""), "active": x.get("active", True)} for x in d["rules"] if isinstance(x, dict)]
    return r
# ---------- a video made with a skill (the form in the editor) ----------
def inputs(name):
    d = show(name); L = SK.inputs(d) or d.get("inputs")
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
    import sound_ui as SD
    n = known(name); r = sure("run", n, inp, go=False); pl = r.get("plan") or {}
    pl = {**pl, "estimate": {**(pl.get("estimate") or {}), "why": FU.plain((pl.get("estimate") or {}).get("why", ""))}, "note": FU.plain(pl.get("note", ""))}
    return {**pl, "lines": SD.lines_for_video(n, pl, inp.get("text") or ""), "command": r.get("command")}
def run_key(name, inp): return key_of("run", slug(name), [str(f) for f in inp.get("files") or []], str(inp.get("text") or ""), str(inp.get("title") or ""))
def run_command(name, inp):
    n = known(name); c = ["skill_run.py", n, f"--text={inp.get('text') or ''}", f"--title={inp.get('title') or pretty(n)}"]
    for f in inp.get("files") or []: c.append(f"--file={f}")
    return c + ["--go"]

# ---------- the videos made with a skill (runs/<id>/run.json) ----------
RUN_ID = re.compile(r"\d{4}_\d{6}")
def runs_of(name, limit=12):
    """the videos made with the skill, newest first, in the words the page shows; "Go on" is offered where a run stopped, failed, waits for the limit or went over its price"""
    out = []
    try: R = SK.runs(slug(name))
    except Exception as e: print("skills.runs:", repr(e), flush=True); return out
    for r in R[:limit]:
        est = r.get("estimate") or {}; left = max(0.0, float(est.get("high") or 0) - float(r.get("worth") or 0))
        out.append({"id": r.get("id"), "title": r.get("title") or "", "state": r.get("state") or "", "worth": round(float(r.get("worth") or 0), 3), "seconds": r.get("seconds"), "video": r.get("video_file") or "", "note": FU.plain(r.get("note") or r.get("asks") or ""),
                    "until": r.get("until"), "until_at": r.get("until_at"), "left": round(left, 3), "goes_on": r.get("state") in ("stopped", "failed", "limit", "over", "waiting") and bool(RUN_ID.fullmatch(str(r.get("id") or "")))})
    return out
def run_on_plan(name, rid):
    n = known(name)
    if not RUN_ID.fullmatch(str(rid or "")): raise ValueError("there is no such video")
    r = next((x for x in runs_of(n, 200) if x["id"] == rid), None)
    if not r or not r["goes_on"]: raise ValueError("this video cannot be gone on with")
    return r
def run_on_command(name, rid): return ["skill_run.py", known(name), f"--resume={rid}", "--go"]
