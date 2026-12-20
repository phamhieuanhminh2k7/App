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
    if taken(name) and not (ex and SK.buildable(name)): raise ValueError(f"there is a skill called {pretty(name)} already: choose another name")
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
    if now == "build" and show(n).get("state") == "ready": label, do = "Make a video to prove it", "video"      # built: the proof is a video from a first video's recording
    if "pair waiting" in words or "waiting for you" in words: label, do = "Look at what is waiting for you", "waiting"
    return {"now": {"learn": "learn", "first videos": "first", "build": "build", "trial": "trial", "automated": "auto"}.get(now, "learn"), "steps": [{**s, "id": {"first videos": "first", "automated": "auto"}.get(s["id"], s["id"])} for s in steps],
            "next": {"label": label, "do": do, "why": words, "text": f"Build the skill {pretty(n)}. Tell me the cost first."}}
# ---------- what it needs from the owner ----------
def needs(name):
    n = slug(name); d = show(n); out = []
    for m in d.get("material") or []:
        f = [x for x in [m.get("path")] if x]
        key = m.get("key") or m.get("id"); held = _held(n, RES_KINDS.get(key, ())) if key != "voice" else []
        there = bool(m.get("have")) or bool(held) or (key == "voice" and bool((d.get("sound") or {}).get("voice")))
        where = m.get("there_in", "") or (f"its resources ({len(held)})" if held else "the voice service makes them" if key == "voice" and there else "")
        out.append({"id": m.get("id"), "what": m.get("what", ""), "why": m.get("why", ""), "kind": "file", "required": True, "many": key in ("meme", "voice", "sounds"), "files": f, "there": there,
                    "instead": re.sub(r"\s*\(a voice from a paid service only with your yes\)", "", m.get("used_instead", "")), "where": where, "trusted": m.get("trusted") is not False, "note": FU.plain(m.get("note") or "")})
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
    d_ = None
    for r in [x for x in R if not x.get("tryout")][:limit]:                   # a try-out of one job is not a video made with the skill
        est = r.get("estimate") or {}; left = max(0.0, float(est.get("high") or 0) - float(r.get("worth") or 0))
        if r.get("workflow") and r.get("state") not in ("done", "working"):    # a workflow goes on to its next stop: what that part may cost, from each job's own runs
            try: d_ = d_ or show(slug(name)); left = float(SK.wf_plan(slug(name), d_, r)["estimate"]["high"])
            except Exception: pass
        out.append({"id": r.get("id"), "title": r.get("title") or "", "state": r.get("state") or "", "worth": round(float(r.get("worth") or 0), 3), "seconds": r.get("seconds"), "video": r.get("video_file") or "", "note": FU.plain(r.get("note") or r.get("asks") or ""),
                    "until": r.get("until"), "until_at": r.get("until_at"), "left": round(left, 3), "goes_on": (r.get("state") in ("stopped", "failed", "limit", "over", "waiting") or (r.get("state") == "waiting for you" and (SK.stop_answer(slug(name), r, (r.get("waiting") or {}).get("step")) or "") in SK.STOP_GO_ON)) and bool(RUN_ID.fullmatch(str(r.get("id") or ""))),
                    **({"waiting": r["waiting"]} if r.get("state") == "waiting for you" and r.get("waiting") else {})})
    return out
def run_on_plan(name, rid):
    n = known(name)
    if not RUN_ID.fullmatch(str(rid or "")): raise ValueError("there is no such video")
    r = next((x for x in runs_of(n, 200) if x["id"] == rid), None)
    if not r or not r["goes_on"]: raise ValueError("this video cannot be gone on with")
    return r
def run_on_command(name, rid): return ["skill_run.py", known(name), f"--resume={rid}", "--go"]

# ---------- the canvas: a skill drawn as boxes joined by lines (plugs on the left, what it does in the middle, what comes out on the right) ----------
# A new skill starts as a DRAFT (no file yet: skills.py makes a file only from something to learn from). The draft and the owner's "run without it"
# choices are kept in the app's own state folder, beside app.json; nothing of the skill file is changed here.
def canvas_dir(): return os.path.join(os.path.dirname(os.environ.get("APP_NOTE") or os.path.join(APP, "cache", "app.json")), "skill_canvas")
def _cfile(n): return os.path.join(canvas_dir(), f"{slug(n)}.json")
def canvas_state(n):
    try:
        with open(_cfile(n), encoding="utf-8") as f: d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError): return {}
def _csave(n, d):
    os.makedirs(canvas_dir(), exist_ok=True); t = _cfile(n) + ".tmp"
    with open(t, "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(t, _cfile(n))
def is_draft(n): return bool(canvas_state(n).get("draft")) and not file_of(n)
def drafts():
    """the skills started on the canvas whose file is not made yet -> [card]"""
    out = []
    try: L = sorted(os.listdir(canvas_dir()))
    except OSError: return out
    have = listed()
    for f in L:
        if not f.endswith(".json"): continue
        n = f[:-5]; d = canvas_state(n)
        if not d.get("draft") or n in have: continue
        out.append({"name": n, "title": d.get("title") or pretty(n), "about": d.get("about") or "", "draft": True, "created": d.get("created", ""), "missing": len(graph(n)["build"]["missing"])})
    return out
def new_draft():
    """an empty skill at once, with a name the owner changes in the top bar"""
    have = set(listed()) | {x["name"] for x in drafts()}; i = 1
    while (n := "new_skill" + (f"_{i}" if i > 1 else "")) in have or os.path.isfile(_cfile(n)) or progress(n): i += 1
    _csave(n, {"draft": True, "title": "New skill" + (f" {i}" if i > 1 else ""), "about": "", "videos": [], "examples": [], "words": "", "created": time.strftime("%Y-%m-%d %H:%M"), "without": []}); return n
def draft_set(n, a):
    """what the owner plugged in or typed on the canvas. A draft keeps name, about, videos, examples, words, allowance; any skill keeps 'run without it'"""
    n = slug(n); d = canvas_state(n); draft = is_draft(n)
    if not draft and not file_of(n): raise ValueError("there is no skill called that")
    if "without" in a:
        d["without"] = sorted({str(x)[:80] for x in a.get("without") or []})
    if draft:
        for k in ("about", "words"):
            if k in a: d[k] = str(a.get(k) or "")[:8000 if k == "words" else 200]
        for k in ("videos", "examples"):
            if k in a: d[k] = [str(x).replace("\\", "/") for x in a.get(k) or []][:200]
        if isinstance(a.get("allowance"), dict): d["allowance"] = a["allowance"]
        if "title" in a:
            t = " ".join(str(a.get("title") or "").split())[:60]; m = slug(t)
            if not m: raise ValueError("give it a name")
            if m != n:
                if m in listed() or os.path.isfile(_cfile(m)) or progress(m): raise ValueError(f"there is a skill called {t} already: choose another name")
                d["title"] = t; _csave(m, d)
                try: os.remove(_cfile(n))
                except OSError: pass
                return m
            d["title"] = t
    _csave(n, d); return n
def draft_drop(n):
    n = slug(n)
    if not is_draft(n): raise ValueError("only a skill that is not made yet can be thrown away here")
    os.remove(_cfile(n))
def draft_body(n):
    d = canvas_state(n); return {"name": slug(n), "about": d.get("about") or "", "videos": d.get("videos") or [], "examples": d.get("examples") or [], "words": d.get("words") or "", **({"allowance": d["allowance"]} if isinstance(d.get("allowance"), dict) else {})}

RES_KINDS = {"meme": ("picture", "clip"), "sounds": ("sound",), "watermark": ("watermark", "picture"), "music": ("music",)}
def _held(n, kinds, tags=()):
    try:
        import resources as R
        return [x for x in R.items("skill", n) if x.get("kind") in kinds and (not tags or set(tags) & set(x.get("tags") or []))]
    except Exception: return []
def _short(t, most=70):
    t = " ".join(str(t or "").split()); t = re.sub(r"\byour own\b|\bthe owner's\b", "your", t); return t if len(t) <= most else t[:most - 1].rsplit(" ", 1)[0] + "..."
def key_there():
    try: import voice as V; return os.path.isfile(V.key_file())
    except Exception: return False
MODEL = {"opus": "Opus", "sonnet": "Sonnet", "haiku": "Haiku", "fable": "Fable", "code": "code"}
# The boxes come from DATA: skills/CANVAS.json (lanes, box kinds, `when` and `need` words, the bar's sentences; why: skills/CANVAS.md). This file only makes
# one small real check for every word of `when` and `need`, and fills the boxes the file names; the page draws whatever comes out.
def canvas_spec():
    f = os.path.join(SK.SKILLS, "CANVAS.json")
    with open(f if os.path.isfile(f) else os.path.join(SKILLS, "CANVAS.json"), encoding="utf-8") as h: return json.load(h)
def claude_there():
    import shutil
    return bool(shutil.which("claude") or shutil.which("claude.exe") or os.path.isfile(os.path.join(os.environ.get("APPDATA", ""), "npm", "claude.cmd")))
def _uses(n):
    """how many skills use each service"""
    out = {"claude": 0, "voice": 0}
    for m in listed():
        try: d = show(m)
        except Exception: continue
        out["claude"] += 1; out["voice"] += bool((d.get("sound") or {}).get("voice"))
    return out
class Facts:
    """the skill's real facts, measured once per drawing"""
    def __init__(self, n, draft, cs, d):
        self.n, self.draft, self.cs, self.d = n, draft, cs, d
        self.videos = cs.get("videos") or [] if draft else []
        self.examples = (cs.get("examples") or []) if draft else (d.get("examples") or [])
        self.words = (cs.get("words") or "").strip() if draft else ""
        self.rules = [] if draft else [r for r in d.get("rules") or [] if r.get("active", True)]
        self.findings = [] if draft else (d.get("style") or {}).get("findings") or []
        self.snd = {} if draft else d.get("sound") or {}
        self.built = (not draft) and d.get("state") in ("ready", "trial", "automated") and bool(d.get("pieces"))
        self.jobs = [] if draft else [j for j in d.get("jobs") or [] if isinstance(j, dict)]
        self.w = None if draft else SK.wf(d); self.built = self.built or bool(self.w and d.get("state") == "ready")
        self.key = key_there(); self.claude = claude_there(); self.without = set(cs.get("without") or [])
        self.material = [] if draft else self.items()
    def items(self):
        out = []
        for r in (self.w or {}).get("resources") or []:                     # a workflow's resources: each a real check (the skill keeps such files, or the app's folder holds files)
            H = [x for x in _held(self.n, tuple(r.get("held") or ()), tuple(r.get("tags") or ())) if not set(r.get("tags_not") or ()) & set(x.get("tags") or [])]
            there_app = bool(r.get("app")) and os.path.isdir(os.path.join(APP, r["app"])) and any(os.scandir(os.path.join(APP, r["app"])))
            out.append({"id": r["id"], "what": r.get("what") or r["id"], "there": bool(H) or there_app, "count": len(H), "mb": round(sum(float(x.get("size_mb") or 0) for x in H), 1),
                        "fallback": "taken from the video's folder when it holds it" if r.get("or_input") else "the agent works without it", "or_input": r.get("or_input"), "why": r.get("why", "")})
        for m in self.d.get("material") or []:
            key = m.get("key") or m.get("id")
            if key == "voice" and self.snd.get("voice"): continue                   # voices come from the voice service: its own plug
            H = _held(self.n, RES_KINDS.get(key, ()))
            out.append({"id": str(m.get("id")), "what": m.get("what") or key, "there": bool(m.get("have")) or bool(H), "count": len(H), "mb": round(sum(float(x.get("size_mb") or 0) for x in H), 1), "fallback": m.get("used_instead") or "nothing in its place"})
        if self.snd.get("music") or self.snd.get("effects"):
            try:
                import skill_sound; miss = skill_sound.needs(self.d, self.n)
            except Exception: miss = []
            for k, label, on in (("music", "Music", self.snd.get("music")), ("sound", "Sound effects", self.snd.get("effects"))):
                if not on: continue
                mk = [x for x in miss if x[0] == k]; H = _held(self.n, (k,))
                out.append({"id": k, "what": label, "there": not mk, "count": len(H), "mb": round(sum(float(x.get("size_mb") or 0) for x in H), 1), "fallback": "the video has no " + label.lower(), "lack": mk})
        for x in out: x["without"] = ("res:" + x["id"]) in self.without
        return out
    def when(self, w):
        """a `when` of CANVAS.json: words joined by |"""
        def one(t):
            t = t.strip()
            if t == "always": return True
            if t == "built": return self.built
            if t == "learning": return not self.built
            if t == "pieces": return self.built and not self.w
            if t == "has:workflow": return bool(self.w)
            if t == "no:workflow": return not self.w
            if t.startswith("uses:"): return any(t[5:] in (x.get("uses") or []) for st in (self.w or {}).get("stages") or [] for x in [st, *(st.get("steps") or [])])
            if t.startswith("has:sound."): return bool(self.snd.get(t[10:]))
            if t == "has:find": return any(j.get("id") == "find" for j in self.jobs) or any(isinstance(b, dict) and b.get("find") for b in (self.d.get("beats") or {}).values()) if isinstance(self.d.get("beats"), dict) else any(j.get("id") == "find" for j in self.jobs)
            if t == "has:style": return bool(self.findings)
            if t == "missing:material": return any(not x["there"] and not x["without"] for x in self.material)
            print("CANVAS.json: unknown when", t, flush=True); return False
        return any(all(one(x) for x in t.split("&")) for t in str(w or "always").split("|"))
    def need(self, k):
        """one `need` of CANVAS.json -> (met, plain words of what is missing)"""
        if k == "name": return True, ""
        if k == "videos": return bool(self.videos or self.findings), "finished videos to learn from"
        if k == "examples>=2": return len(self.examples) >= 2, f"two videos made in the app as examples ({len(self.examples)} of 2)"
        if k == "words": return bool(self.words or self.rules), "your own words"
        if k == "style|words": return bool(self.findings or self.words or self.rules), "a style (from finished videos) or your own words"
        if k == "service:claude": return self.claude, "Claude signed in for this app"
        if k == "service:voice": return self.key, "the voice key file (its path is set and a file is there)"
        if k == "allowance": return True, ""
        if k == "built": return self.built, "it is built"
        if k == "writer": return any(j.get("who") in ("opus", "sonnet", "haiku", "fable", "code") for j in self.jobs if j.get("id") in ("beats", "edl", "words")) or bool(self.d.get("writer")), "a model for its writer"
        if k == "inputs": return True, ""                                          # asked in the form of every video
        if k == "material":
            L = [x["what"] for x in self.material if not x["there"] and not x["without"]]
            return not L, "every resource there, or switched to run without it"
        print("CANVAS.json: unknown need", k, flush=True); return False, k
PROOF = {"whole video": "proven on a whole video", "tested alone": "tested alone", None: "not tested", "": "not tested"}
def _job_words(j): return f"{MODEL.get(j.get('who'), j.get('who') or 'nobody')}, {PROOF.get(j.get('proven'), str(j.get('proven')))}"
# ---------- a skill's own WORKFLOW drawn in the lane "Making one video": a box per agent, code step, service step and stop for the owner ----------
def _secs(x):
    if not isinstance(x, (int, float)): return ""
    return f"{int(x)} s" if x < 90 else f"{round(x / 60)} min"
def _cr(x):
    try: return "under 1 credit" if 0 < float(x) < 1 else f"{int(round(float(x))):,} credits"
    except (TypeError, ValueError): return ""
def tryout_words(t):
    """one try-out in the words a box shows"""
    m = MODEL.get(t.get("model"), t.get("model")); v = t.get("verdict")
    return {"held": f"{m} held on 1 whole video", "lost": f"{m} lost on 1 whole video", "waiting": f"{m}: waiting for the judge or you", "alone": f"{m}: tried alone ({(t.get('score') or {}).get('issues', 0)} problems found; {_cr(t.get('credits'))})", "failed": f"{m}: the try-out failed", "working": f"{m}: being tried"}.get(v, f"{m}: {v}")
def code_there(name):
    try: import crew; return hasattr(crew.Run, "code_" + str(name))
    except Exception: return False
def wf_boxes(n, d, F):
    """-> (boxes, lines): the workflow's own steps, in order, with their model, last cost, proof, state and plugs; every warning is one real check"""
    w = F.w; J = w.get("jobs") or {}; B, L = [], []; trusted = bool(w.get("trusted"))
    try: R = [r for r in SK.runs(n) if not r.get("tryout")]
    except Exception: R = []
    r0 = R[0] if R else None; live = (r0 or {}).get("live") if (r0 or {}).get("state") == "working" else None
    prev_end = []
    lane = ["video"]; lanes = []
    def box(bid, label, kind, line, state, missing, job=None, extra=None):
        B.append({"id": bid, "lane": lane[0], "kind": kind, "group": "", "label": label, "line": line, "state": state, "panel": "wfjob", "compulsory": "for_run", "missing": missing, "gives": [], "drop": False,
                  "can_without": False, "faint": False, "job": job, **(extra or {})})
    for st in w.get("stages") or []:
        rec = ((r0 or {}).get("steps") or {}).get(st["id"]) or {}
        if st.get("steps") or not lanes:                                     # a lane per crew stage; the stops and services after it join its lane (what runs before you are asked)
            lane[0] = f"wf_{st['id']}"; lanes.append({"id": lane[0], "title": f"Making one video, {len(lanes) + 1}: {st.get('title') or st['id']}", "note": "left to right; it runs until it asks you", "wide": True})
        gone_by = "Given: it was in the folder" if rec.get("given") else ("Not needed this time" if rec.get("skipped") else "")
        if st.get("stop"):
            bid = f"wf:{st['id']}"; waiting = (r0 or {}).get("state") == "waiting for you" and ((r0 or {}).get("waiting") or {}).get("step") == st["id"]
            asks = ((r0.get("waiting") or {}).get("asks") if waiting else None) or st["stop"]["asks"]       # what was asked this time (an approved script in the folder is asked otherwise)
            box(bid, st.get("title") or st["id"], "stop", ("Waiting for you: " + _short(asks, 80)) if waiting else ("Done: " + str(rec.get("answer"))) if rec.get("answer") else gone_by if gone_by else "You: " + _short(st["stop"].get("gives") or st["stop"]["asks"], 60),
                "waiting" if waiting else "ready", [], st["id"], {"asks": asks, "stop_kind": st["stop"]["kind"], **({"queue": (r0.get("waiting") or {}).get("queue"), "run": r0.get("id")} if waiting else {})})
            L += [[p, bid] for p in prev_end]; prev_end = [bid]
            for u in st.get("uses") or []: L.append([u.replace("service:", "svc_"), bid])
            continue
        if st.get("service"):
            bid = f"wf:{st['id']}"; sv = st["service"]; ok = F.key if sv["name"] == "voice" else True; j = J.get(st["id"]) or {}; last = j.get("last") or {}
            box(bid, st.get("title") or st["id"], "step", ("Voice service" if sv["name"] == "voice" else sv["name"]) + (f"; {gone_by}" if gone_by else f"; last: {_cr(last.get('credits'))}, {_secs(last.get('seconds'))}" if last else "; paid in credits"),
                "failed" if rec and rec.get("done") is False else "ready" if ok else "needs", [] if ok else ["the voice key file (its path is set and a file is there)"], st["id"], {"service": sv["name"], "who": "service"})
            L += [[p, bid] for p in prev_end]; prev_end = [bid]
            for u in st.get("uses") or []: L.append([{"service:voice": "svc_voice"}.get(u, u), bid])
            continue
        ids = [x["id"] for x in st["steps"]]; needed = {nn for x in st["steps"] for nn in x.get("needs") or []}
        for x in st["steps"]:
            key = f"{st['id']}/{x['id']}"; bid = f"wf:{key}"; j = J.get(key) or {}; last = j.get("last") or {}; miss = []
            if x.get("agent"):
                model = SK.job_model(w, key); draft = (j.get("draft") or {}).get("model")
                if not trusted: miss.append("the workflow adopted again on this PC (it was not written here)")
                who = MODEL.get(model, model) + (f" (draft: {MODEL.get(draft, draft)})" if draft else "")
            else:
                who = "code"
                if not code_there(x["code"]): miss.append(f"the app's own code step '{x['code']}'")
            proof = PROOF.get(j.get("proven"), str(j.get("proven") or "not tested")) if x.get("agent") and not gone_by else ""
            cost = gone_by if gone_by else (f"last: {_cr(last.get('credits'))}, {_secs(last.get('seconds'))}" if last else "not run yet")
            T = j.get("tryouts") or []; tline = tryout_words(T[-1]) if T else ""
            state = "needs" if miss else "ready"
            if rec.get("jobs"):
                me = next((q for q in rec["jobs"] if q["key"] == key), None)
                if me and me.get("state") == "failed": state = "failed"
            if live and live.get("stage") == st["id"]:
                Lj = [q for q in live.get("jobs") or [] if q.get("step") == x["id"]]
                if any(q["state"] == "run" for q in Lj): state = "working"; cost = _short(next(q["now"] for q in Lj if q["state"] == "run") or "Working...", 60)
            box(bid, x.get("title") or x["id"], "step", f"{who}" + (f"; {proof}" if proof else "") + f"; {cost}", state, miss, key,
                {"who": who, "model": SK.job_model(w, key), "draft": (j.get("draft") or {}).get("model"), "proven": j.get("proven"), "cost": cost, "tryout": tline, "each": bool(x.get("each")), "back_to": f"wf:{st['id']}/{x['back_to']}" if x.get("back_to") else None,
                 **({"changed": "Its instructions changed since it was proven" } if j.get("instructions_changed") and j.get("proven") == "whole video" else {})})
            if x.get("needs"): L += [[f"wf:{st['id']}/{nn}", bid] for nn in x["needs"]]
            else: L += [[p, bid] for p in prev_end]
            for u in x.get("uses") or []: L.append([{"service:voice": "svc_voice"}.get(u, u), bid])
        prev_end = [f"wf:{st['id']}/{i}" for i in ids if i not in needed]
    L += [[p, "out_video"] for p in prev_end]
    return B, L, lanes
def wf_job(name, key):
    """what the panel of one box shows: its instructions in plain words, the model now and the draft, the proof, the last runs, the try-outs"""
    d = show(known(name)); w = SK.wf(d)
    if not w: raise ValueError("this skill has no workflow")
    st, x = next(((s_, x_) for k, s_, x_ in SK.job_keys(w) if k == key), (None, None))
    if not st: raise ValueError(f"there is no job {key}")
    j = (w.get("jobs") or {}).get(key) or {}; a = (w.get("agents") or {}).get((x or {}).get("agent") or "") or {}
    try: R = [r for r in SK.runs(slug(name)) if not r.get("tryout") and ((r.get("steps") or {}).get(st["id"]) or {}).get("done")]
    except Exception: R = []
    return {"key": key, "title": (x or st).get("title") or key, "kind": "stop" if st.get("stop") else "service" if st.get("service") else "agent" if (x or {}).get("agent") else "code",
            "about": a.get("about") or (x or {}).get("about") or st.get("about") or "", "task": (x or {}).get("task") or "", "instructions": a.get("prompt") or "", "from": a.get("from") or st.get("from_flow") or "",
            "model": SK.job_model(w, key), "agent_model": a.get("model"), "draft": j.get("draft"), "proven": j.get("proven"), "proof": j.get("proof"), "runs": (j.get("runs") or [])[-5:], "tryouts": [{**t, "words": tryout_words(t)} for t in (j.get("tryouts") or [])[-6:]],
            "models": list(SK.MODELS), "each": bool((x or {}).get("each")), "needs": (x or {}).get("needs") or [], "back_to": (x or {}).get("back_to"), "rounds": (x or {}).get("rounds"), "tools": a.get("tools") or [],
            "record": next(({"file": (r.get("steps") or {}).get(st["id"], {}).get("record"), "rows": q.get("record") or []} for r in R for q in (r.get("steps") or {}).get(st["id"], {}).get("jobs") or [] if q.get("key") == key and (q.get("record") or (r.get("steps") or {}).get(st["id"], {}).get("record"))), None),
            "stop": st.get("stop"), "base": R[0]["id"] if R else None, "trusted": bool(w.get("trusted")), "rule": "A change of model is a draft: the job runs with its proven model until a try-out holds on a whole video."}
def graph(name, live=(), work=()):
    """the canvas of one skill, from skills/CANVAS.json and real checks: lanes, boxes {id, lane, kind, label, line, state, panel, missing, compulsory, ...},
    lines [from, to], the bar's sentence and what is missing to build and to run. state: plugged | ready | needs | unbuilt | working | failed | limit | optional | without | add"""
    n = slug(name); draft = is_draft(n); cs = canvas_state(n)
    d = {} if draft else show(n)
    if not draft and not d: raise ValueError(f"there is no skill called {pretty(n)}")
    spec = canvas_spec(); F = Facts(n, draft, cs, d); B = []; uses = _uses(n); extra_lines, extra_lanes = [], []
    claimed = {x for k in spec["boxes"] for x in k.get("jobs") or []}
    hist = (d.get("history") or [])[-1:] if not draft else []
    last = hist[0] if hist else {}
    def add(k, bid, label, line, extra=None):
        need = [(x, *F.need(x)) for x in k.get("needs") or []]; miss = [w for _, ok, w in need if not ok]; comp = k.get("compulsory", "optional"); kind = k.get("kind")
        if extra and extra.get("state"): st = extra["state"]
        elif kind in ("plug", "each_material", "each_input"): st = "plugged" if not miss else "without" if (extra or {}).get("without") else "optional" if comp in ("optional", "required_flag") else "needs"
        elif kind == "out": st = "ready"
        elif kind == "step" and comp == "for_build" and not F.built: st = "unbuilt"
        elif miss and F.built and comp == "for_follow": st = "optional"
        else: st = "ready" if not miss else "unbuilt" if not F.built and comp in ("for_build", "for_run") and miss != [F.need("service:claude")[1]] else "optional" if comp == "optional" else "needs"
        B.append({"id": bid, "lane": k.get("lane"), "kind": "plug" if kind in ("plug", "each_material", "each_input") else kind, "group": k.get("group", ""), "label": label, "line": line, "state": st,
                  "panel": k.get("panel", "what"), "compulsory": comp, "missing": miss, "gives": list(k.get("gives") or []), "drop": bool(k.get("drop")), "can_without": comp == "for_run_or_without",
                  "creation_step": k.get("creation_step"), "run_step": k.get("run_step"), "faint": False, **{x: y for x, y in (extra or {}).items() if x not in ("state", "without")}})
    for k in spec["boxes"]:
        kind = k.get("kind"); bid = k["id"]
        if kind == "group": continue
        if not F.when(k.get("when")):
            if k.get("else") == "add": B.append({"id": bid, "lane": k.get("lane"), "kind": "plug", "group": k.get("group", ""), "label": k.get("add_title") or "+", "line": "Add it to this skill", "state": "add", "panel": k.get("panel"), "compulsory": "optional", "missing": [], "gives": [], "drop": False, "can_without": False, "faint": True})
            continue
        if kind == "each_material":
            for x in F.material:
                line = (f"There: {x['count']} file{'s' if x['count'] != 1 else ''}, {x['mb']:g} MB" if x["count"] else "There") if x["there"] else f"Runs without it: {_short(x['fallback'], 60)}" if x["without"] else (f"{len(x['lack'])} missing: {_short(x['lack'][0][2], 44)}" if x.get("lack") else "Missing")
                if not x["there"] and x.get("or_input") and not x["without"]: line = "None kept: " + _short(x["fallback"], 50)
                add(k, "res:" + x["id"], _short(x["what"], 48), line, {"state": "plugged" if x["there"] else "without" if x["without"] else "optional" if x.get("or_input") else "needs", "missing": [] if x["there"] or x["without"] or x.get("or_input") else [_short(x["what"], 60)], "fallback": x["fallback"]})
            if not F.material and not draft: add(k, "res:add", "+ Resources", "Sounds, pictures, clips, music", {"state": "add", "faint": True})
            continue
        if kind == "each_input":
            try: I = [] if draft else SK.inputs(d)
            except Exception: I = []
            for x in I: add(k, "in:" + str(x.get("id")), _short(x.get("what") or x.get("id"), 48), f"{'Required' if x.get('required', True) else 'Optional'}, {x.get('type')}: given for each video", {"state": "plugged" if x.get("required", True) else "optional"})
            if not I: add(k, "in:none", "Asked for each video", "Worked out when it is built", {"state": "unbuilt"})
            continue
        if kind == "each_workflow_step":
            wb, wl, wlanes = wf_boxes(n, d, F); B.extend(wb); extra_lines.extend(wl); extra_lanes.extend(wlanes); continue
        if kind == "workflow_from":
            w = F.w; ok = bool(w.get("trusted")); fl = ", ".join(w.get("from") or []) or "its own stages"
            add(k, bid, k.get("title", bid), (f"From {fl}; adopted {w.get('adopted', '')}" if ok else "Not written by this app: adopt it again here before it runs")[:120], {"state": "plugged" if ok else "needs", "missing": [] if ok else ["the workflow adopted again on this PC"]}); continue
        if kind == "each_other_job":
            for j in F.jobs:
                if j.get("id") in claimed: continue
                add(k, "job:" + str(j.get("id")), _short(j.get("what") or j.get("does") or j.get("id"), 48), _job_words(j), {"state": "ready" if F.built else "unbuilt", "faint": not F.built})
            continue
        line = ""
        if bid == "src_videos": line = f"{len(F.videos)} chosen" if F.videos else f"The style is learnt ({len(F.findings)} findings)" if F.findings else "Optional: none given"
        elif bid == "learn": line = "Done" if F.findings else "Watches the finished videos" if F.videos else "Nothing to watch yet"
        elif bid == "style":
            sure = sum(1 for f in F.findings if str(f.get("sure", "sure")) in ("sure", "True", "true")); line = f"{sure} sure, {len(F.findings) - sure} to try; {len(F.rules)} rules" if F.findings else f"From your {len(F.rules) or ''} rules".replace("  ", " ") if F.rules or F.words else "Needs finished videos or your words"
        elif bid == "src_words": line = (f"{len(F.rules)} rule{'s' if len(F.rules) != 1 else ''}; newest: {_short(F.rules[-1].get('rule'), 50)}" if F.rules else _short(F.words, 60) if F.words else "Optional: always, never, what you like")
        elif bid == "src_made": line = f"{len(F.examples)} of 2 first videos"
        elif bid in ("take_apart", "test", "who"): line = "Done" if F.built else "Needs two first videos" if len(F.examples) < 2 else "Ready to build"
        elif bid == "pieces": p = d.get("pieces") or []; bt = d.get("beats") or {}; line = f"{len(p)} pieces, {len(bt)} kinds of moments; version {d.get('version', 1)}: {_short(last.get('what'), 40)}" if F.built else "Not built yet"
        elif bid == "svc_claude": line = ("Signed in" if F.claude else "Not signed in") + f"; used by {uses['claude']} skill{'s' if uses['claude'] != 1 else ''}"
        elif bid == "svc_voice":
            roles = ((F.snd.get("voice") or {}).get("roles") or {}); line = f"Key file {'there' if F.key else 'NOT there'}; {len(roles)} voice{'s' if len(roles) != 1 else ''}; used by {uses['voice']} skill{'s' if uses['voice'] != 1 else ''}"
        elif bid == "allowance":
            try:
                import resources as R
                al = (cs.get("allowance") if draft and isinstance(cs.get("allowance"), dict) else None) or R.allowance(None if draft else n); used = 0 if draft else R.used(n)["storage_mb"]
                src = {"given": "only what you give", "free_licence": "non-copyrighted only", "public": "free to download"}.get(al.get("source"), al.get("source"))
                line = f"{used:.0f} of {al['storage_mb']:g} MB; {src}; {int(al.get('credits_per_video') or 0):,} credits a video"
            except Exception as e: line = f"Could not be read ({e.__class__.__name__})"
        elif bid == "follow":
            G = [j for j in F.jobs]; line = "Ready: ask for a video in the chat" if F.need("style|words")[0] else "Needs a style or your words"
            add(k, bid, k["title"], line, {"jobs": [_job_words(j) and {"label": _short(j.get("what") or j.get("id"), 40), "who": MODEL.get(j.get("who"), j.get("who") or "")} for j in G]}); continue
        elif bid in ("write", "find", "build", "music_fx", "check", "judge"):
            j = next((j for j in F.jobs if j.get("id") in (k.get("jobs") or [])), None); line = _job_words(j) if j else "By code"
        elif bid == "voice_file": vw = (F.snd.get("voice") or {}).get("writer"); line = f"{MODEL.get(vw, vw)} writes the lines" if vw else "Writes what is said"
        elif bid == "voices":
            try:
                import resources as R
                line = f"Paid in credits: at most {int(R.allowance(n)['credits_per_video']):,} a video" + ("" if F.key else "; the key file is not there")
            except Exception: line = "Paid in credits, within the allowance"
        elif bid == "fetch": line = "Fetches what is missing, within the allowance"
        elif bid == "sound_check": line = "Measured only: nobody but you can hear it"
        elif bid == "out_video":
            try: R_ = runs_of(n, 200) if not draft else []
            except Exception: R_ = []
            fl = ((d.get("measured") or {}).get("flagship") or {}).get("price"); line = f"{len(R_)} made with this skill" if R_ else "None made yet"
        elif bid == "out_waiting":
            try: w = 0 if draft else len(formats.queue(n, waiting=True))
            except Exception: w = 0
            add(k, bid, k["title"], f"{w} thing{'s' if w != 1 else ''} to look at" if w else "Nothing waits", {"state": "needs" if w else "ready", "count": w}); continue
        add(k, bid, k.get("title", bid), line)
    # a mark on boxes the newest version changed (by the words of its history line)
    CHANGE_WORDS = {"voices": r"voice", "voice_file": r"voice", "svc_voice": r"voice", "music_fx": r"music|effect", "allowance": r"allowance", "pieces": r"piece|frame|beat", "write": r"writer|edit list|beats", "src_words": r"\brule", "find": r"\bfind", "check": r"\bcheck", "judge": r"judge"}
    if last.get("what"):
        lw = str(last["what"]).lower()
        for b in B:
            pat = CHANGE_WORDS.get(b["id"]) or (r"resource|sound|material" if b["id"].startswith("res:") else None)
            if pat and re.search(pat, lw): b["changed"] = f"Changed in version {last.get('version')}: {_short(last['what'], 60)}"
    ids = {b["id"] for b in B}
    def targets(g):
        return [x for x in ids if x == g or x.split(":")[0] == g]
    L = [[b["id"], t] for b in B for g in b["gives"] for t in targets(g) if t != b["id"]]
    L += [l for k_, l in enumerate(extra_lines) if l[0] in ids and l[1] in ids and l not in extra_lines[:k_] and l not in L]
    for b in B:                                                              # boxes repeated per item give where their kind gives
        if ":" in b["id"] and b["kind"] == "plug": pass
    # live: the creation and a video being made
    try: cr = status(n, n in live) if progress(n) else None
    except Exception: cr = None
    creating = cr if cr and cr.get("state") in ("working", "failed", "limit", "over", "stopped") else None
    if creating:
        for s_ in creating.get("steps") or []:
            bx = next((x for x in B if x.get("creation_step") == s_.get("id")), None)
            if not bx: continue
            if s_.get("state") == "working": bx.update(state={"limit": "limit", "failed": "failed", "over": "failed"}.get(creating["state"], "working"), line=_short((creating.get("problem") or creating.get("asks")) if creating["state"] in ("failed", "over") else ("Waiting for your usage limit" if creating["state"] == "limit" else s_.get("note") or "Working..."), 60) or "Working...")
            elif s_.get("state") == "failed": bx.update(state="failed", line=_short(creating.get("problem") or s_.get("note") or "Did not work", 60))
            elif s_.get("state") == "done" and bx["state"] in ("unbuilt", "needs"): bx.update(state="ready", line="Done")
    for w in work:
        if w.get("format") != n or w.get("kind") != "run": continue
        bx = next((x for x in B if x["id"] == "build"), None)
        if bx and w.get("state") == "run": bx.update(state="working", line=_short(w.get("now") or "Making a video...", 60))
        elif bx and w.get("state") == "failed": bx.update(state="failed", line=_short(w.get("now") or "The last video did not work", 60))
    # what is missing, per purpose
    def lst(L): seen = []; [seen.append(x) for x in L if x not in seen]; return seen
    def gaps(purposes):
        out = []
        for b in B:
            if b["compulsory"] in purposes and b["state"] in ("needs", "unbuilt") and b["missing"]:
                for m in b["missing"]: out.append({"id": b["id"], "label": m[:1].upper() + m[1:]})
        if any(b["id"].startswith("res:") and b["state"] == "needs" for b in B): out = [x for x in out if not x["id"].startswith(("build", "music_fx")) or x["label"] != "Every resource there, or switched to run without it"]
        u = {}
        for x in out: u.setdefault(x["label"], x)
        return list(u.values())
    follow = gaps(("for_follow",)); bmiss = gaps(("for_build",))
    if draft: bmiss = []                                                     # a new skill is first made from what it learns from (skills.create): two examples are for the full build later
    rmiss = gaps(("for_run", "for_run_or_without")) if F.built else bmiss + [{"id": "take_apart", "label": "It is built"}]
    if not F.built and not bmiss: rmiss = [{"id": "take_apart", "label": "It is built (press Build)"}]
    bar = spec.get("bar") or {}; fl = lambda t, L: str(t).replace("{n}", str(len(L))).replace("{list}", "; ".join(x["label"] for x in L)).replace("1 things are", "1 thing is")
    nothing = draft and not (F.videos or F.examples or F.words)
    if creating and creating["state"] == "working": words, show_ = "It is being built right now.", []
    elif nothing: words, show_ = bar.get("empty", ""), follow
    elif draft: words, show_ = (fl(bar.get("missing_build", ""), follow), follow) if follow else (bar.get("build", ""), [])
    elif F.built: words, show_ = (fl(bar.get("missing_run", ""), rmiss), rmiss) if rmiss else (bar.get("run", ""), [])
    elif follow: words, show_ = fl(bar.get("missing_build", ""), follow + bmiss), follow + bmiss
    elif bmiss: words, show_ = str(bar.get("follow", "")).replace("{missing_for_build}", "; ".join(x["label"] for x in bmiss)), bmiss
    else: words, show_ = bar.get("build", ""), []
    for b in B: b.pop("creation_step", None)
    return {"name": n, "title": (cs.get("title") if draft else d.get("title")) or pretty(n), "about": (cs.get("about") if draft else d.get("about")) or "", "draft": draft, "built": F.built,
            "lanes": [x for ln in spec.get("lanes") or [] for x in ([*extra_lanes, {**ln, "title": "The video", "note": "what comes out", "wide": True}] if ln.get("id") == "video" and extra_lanes else [ln])], "states": spec.get("states") or {}, "boxes": B, "lines": L, "words": words, "missing": show_,
            "build": {"ok": not bmiss and not follow and not (creating and creating["state"] == "working"), "missing": follow + bmiss}, "run": {"ok": not rmiss and F.built, "missing": rmiss},
            "follow": {"ok": not follow}, "creating": creating["state"] if creating else None, "body": draft_body(n) if draft else None, "allowance": cs.get("allowance") if draft else None,
            "version": d.get("version"), "last_change": last.get("what") or ""}
def run_missing(name):
    """what must be plugged in before a video is made with this skill (the canvas and the server say the same)"""
    try: return graph(name)["run"]["missing"]
    except ValueError: return []
