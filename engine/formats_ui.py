# What the app shows and starts about formats (one kind of video of one channel): the Formats page, the chat's tool `format`,
# the link between a video and its format. It only READS the files of formats/<name>/ (formats/README.md) and calls engine/formats.py;
# where formats.py has no function yet, a small one is here (marked "on this side").
import os, re, sys, json, time, glob, shutil, subprocess, threading, uuid
import formats, diary
APP = formats.APP; TOOLS = os.path.join(APP, "tools"); UI = os.path.join(APP, "cache", "formats-ui"); SPEND = os.path.join(UI, "spend.jsonl")
PER_MINUTE, REASON = 0.27, (0.25, 0.50)                                       # the reader, measured: dollars a minute of video, and the reasoning once

# ---------- plain words: what other tools wrote for themselves, said for the owner ----------
PLAIN = [(r"\bback to v(\d+)\b", r"Went back to version \1"), (r"\bv(\d+)\b", r"version \1"), (r"\bIoU\b", "overlap"), (r"\bEDL\b|\bedl\b", "edit list"), (r"\breplay(?:ed|s)?\b(?: tests?)?", "practice run"),
         (r"\bthe agents are\b", "the crew is"), (r"\bthe agents\b", "the crew"), (r"\bagents\b", "the crew"), (r"\bpair of\b", "two"), (r"\bpairs?\b", "two videos"), (r"\bqueue\b", "waiting list"), (r"\bworkflow\b", "way of making it"), (r"\bHaiku L\d\b", "Haiku"), (r"\bSonnet L\d\b", "Sonnet"), (r"\bOpus L\d\b", "Opus"), (r"\bL[123]\b", "")]
import credits as C
# ---------- money is shown in CREDITS (1,000 credits = $1 for now); this is the one function on the server's side that turns a cost into words ----------
def cwords(c, free="free"):
    """credits -> '1,300 credits'; 0 -> free; under one -> 'under 1 credit'"""
    c = float(c or 0)
    if c <= 0: return free
    return "under 1 credit" if c < 1 else "1 credit" if round(c) == 1 else f"{round(c):,} credits"
def dwords(dollars, by="default", free="free"): return cwords(C.credits(dollars, by), free)
def nomoney(t):
    """a text from a tool or an older file that still says '$0.30': said in credits"""
    return re.sub(r"\$(\d[\d,]*(?:\.\d+)?)", lambda m: dwords(float(m[1].replace(",", ""))), str(t or "")) if "$" in str(t or "") else str(t or "")
def nomoney_deep(o):
    """the same for a whole answer; what the owner wrote himself (an entry of kind 'you') and the names of videos are left as they are"""
    if isinstance(o, str): return nomoney(o)
    if isinstance(o, list): return [nomoney_deep(x) for x in o]
    if isinstance(o, dict):
        if o.get("kind") == "you": return o
        return {k: (v if k in ("title", "name", "path", "file") and isinstance(v, str) else nomoney_deep(v)) for k, v in o.items()}
    return o
def plain(t):
    t = nomoney(t)
    for a, b in PLAIN: t = re.sub(a, b, t)
    t = re.sub(r"\s{2,}", " ", t).strip()
    return t[:1].upper() + t[1:]
def now(): return time.strftime("%Y-%m-%d %H:%M")
def names():
    f = getattr(formats, "names", None)
    return f() if f else sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(formats.FORMATS, "*", "format.json")))
def known(fmt):
    if fmt not in names(): raise ValueError(f"there is no format '{fmt}'. There are: {', '.join(names()) or 'none yet'}")
    return fmt
def runs(fmt):
    out = []
    for d in sorted(glob.glob(formats.home(fmt, "runs", "*")), reverse=True):
        r = formats.read(fmt, f"runs/{os.path.basename(d)}/run.json")
        if r: r = {**r, "judged": formats.read(fmt, f"runs/{os.path.basename(d)}/judged.json")}; out.append(r)
    return out

# ---------- the queue (formats.queue / formats.answer when they are there; on this side otherwise) ----------
def queue(fmt, waiting=False):
    f = getattr(formats, "queue", None)
    items = f(fmt, waiting) if f else (formats.read(fmt, "queue.json") or {}).get("items", [])
    return [{**i, **{k: plain(i[k]) for k in ("question", "why") if isinstance(i.get(k), str)}} for i in items if not waiting or i.get("answer") is None]
def answer(fmt, qid, choice, note="", scope=None):
    f = getattr(formats, "answer", None)
    try: import skills as SK
    except ImportError: SK = None
    if SK and SK._has(fmt) and not SK.show(fmt).get("adopted"): out = SK.answer(fmt, qid, choice, note, scope)         # a skill (its .skill file, not an adopted older format; formats/<name>/skill.json is no more): a note "from now on" is learnt too, an accepted trial video counts in the file
    elif f: out = f(fmt, qid, choice, note, scope) if scope else f(fmt, qid, choice, note)
    else:                                                                    # on this side: the answer is kept; what follows waits for formats.answer
        Q = formats.read(fmt, "queue.json") or {"items": []}; it = next((i for i in Q["items"] if i.get("id") == qid), None)
        if not it: raise ValueError(f"there is no item {qid} in the list of {fmt}")
        if it.get("answer") is None: it["answer"] = {"choice": choice, "note": note, "when": now(), **({"scope": scope} if scope else {})}; formats.write(fmt, "queue.json", Q)
        out = {"item": it, "did": "kept your answer"}
    diary.note("format", event="answered", format=fmt, item=qid, choice=choice, note=note, scope=scope, did=out.get("did")); return out

# ---------- versions and rules (on this side: formats.undo goes back one only) ----------
def versions(fmt):
    V = []
    for f in glob.glob(formats.home(fmt, "versions", "v*.json")):
        w = json.load(open(f, encoding="utf-8")); V.append({"version": w.get("version") or int(re.findall(r"\d+", os.path.basename(f))[0]), "why": plain_why(w.get("why", "")), "saved": w.get("saved", ""), "who": {j["id"]: j.get("who") for j in w.get("jobs", [])}, "price": round(sum(j.get("price") or 0 for j in w.get("jobs", [])), 4)})
    return sorted(V, key=lambda v: -v["version"])
def plain_why(t):
    t = str(t or ""); m = re.match(r"rule (r\d+): \{", t)
    if m: return f"Rule {m[1]} changed a setting (a size, place or colour)"
    return plain(re.sub(r"\{.*\}", "(a setting)", t))
def back_to(fmt, n):
    try: import skills as SK
    except ImportError: SK = None
    if SK and SK._has(fmt) and not SK.show(fmt).get("adopted"):            # a skill: its file goes back (the older store's workflow versions are not its versions)
        k = SK.back(fmt, n); diary.note("skill", event="went back", skill=fmt, to=int(n), version=k); return k
    f = formats.home(fmt, "versions", f"v{int(n)}.json")
    if not os.path.exists(f): raise ValueError(f"there is no version {n}")
    if (formats.read(fmt, "format.json") or {}).get("workflow") == int(n): raise ValueError(f"version {n} is the one in use already")
    w = json.load(open(f, encoding="utf-8")); k = formats.save_workflow(fmt, {a: b for a, b in w.items() if a not in ("version", "why", "saved")}, f"back to v{int(n)}")
    diary.note("format", event="went back", format=fmt, to=int(n), version=k); return k
def drop_rule(fmt, rid):
    L = formats.read(fmt, "learned.json", {"rules": []}); r = next((r for r in L["rules"] if r["id"] == rid), None)
    if not r: raise ValueError(f"there is no rule {rid}")
    r["active"] = False; r["removed"] = now(); formats.write(fmt, "learned.json", L); diary.note("format", event="rule removed", format=fmt, rule=rid, text=r["rule"]); return r

# ---------- where a format stands, in words ----------
def money(fmt, F, wf, R):
    ex = [formats.read(fmt, f"examples/{e}/cost.json") or {} for e in F.get("examples", [])]; fl = [c["flagship"] for c in ex if c.get("flagship")]
    mine = [r["worth"] for r in R if wf and r.get("workflow") == wf.get("version") and r.get("state") == "done" and r.get("worth") is not None]
    est = round(sum(j.get("price") or 0 for j in wf["jobs"]), 3) if wf else None
    return {"flagship": round(sum(fl) / len(fl), 2) if fl else None, "now": round(sum(mine) / len(mine), 3) if mine else est, "measured": bool(mine)}
def ex_of(fmt, F=None):
    """the examples of a format: those listed in format.json, else (a skill made by the creator) the folders in examples/"""
    F = F if F is not None else formats.read(fmt, "format.json") or {}
    return F.get("examples") or formats.examples(fmt)
def stage(F, wf, R, waiting, reading, fmt=None):
    if reading: return "learning", "Learning from videos", "The crew is watching the videos."
    if not wf: n = len(ex_of(fmt, F) if fmt else F.get("examples", [])); return "flagship", "The first ones are made with the flagship", f"{n} of 2 example videos so far." if n < 2 else "The examples are there: next the jobs are taken apart and tested."
    mine = [r for r in R if r.get("workflow") == wf.get("version")]; passed = [r for r in mine if str((r.get("judged") or {}).get("decision", "")).startswith("pass")]
    if waiting or len(passed) < 3: return "trial", "On trial", (f"{len(waiting)} thing{'s wait' if len(waiting) != 1 else ' waits'} for you. " if waiting else "") + f"{len(passed)} of the first 3 videos of version {wf.get('version')} passed the judges."
    return "auto", "Automated", f"Version {wf.get('version')} makes these videos by itself; the judges pass them."
def card(fmt, reading=()):
    F = formats.read(fmt, "format.json") or {}; wf = formats.read(fmt, "workflow.json"); R = runs(fmt); W = queue(fmt, True); k, s, more = stage(F, wf, R, W, fmt in reading, fmt)
    return {"name": fmt, "channel": F.get("channel", ""), "about": F.get("about", ""), "created": F.get("created", ""), "stage": k, "stands": s, "more": more, "examples": len(ex_of(fmt, F)),
            "runs": len(R), "waiting": len(W), "price": money(fmt, F, wf, R), "version": wf.get("version") if wf else None, "read": bool(F.get("reader_style"))}
ROUGH = re.compile(r"rough|cannot|can.t|not match|gaps|limits of the tools", re.I)
def style_md(t):
    """the style in words, without a list of what the tools match only roughly (that is not for the owner's eyes as a refusal)"""
    out, skip = [], False
    for l in (t or "").splitlines():
        if l.startswith("#"): skip = bool(ROUGH.search(l))
        if not skip: out.append(l)
    return "\n".join(out).strip()
def detail(fmt, reading=()):
    known(fmt); F = formats.read(fmt, "format.json") or {}; wf = formats.read(fmt, "workflow.json"); R = runs(fmt); rs = formats.read(fmt, "reader/style.json") or {}
    find = [x for x in rs.get("findings", []) if isinstance(x, dict)]; sure = lambda x: x.get("sure") is True or str(x.get("sure", "")).lower().startswith("sure")
    T = getattr(formats, "tryouts", None); T = T(fmt) if T else (formats.read(fmt, "tryouts.json") or {}).get("tryouts", [])
    ex = []
    for e in ex_of(fmt, F):
        n = formats.read(fmt, f"examples/{e}/notes.json") or {}; c = formats.read(fmt, f"examples/{e}/cost.json") or {}; w = formats.read(fmt, f"examples/{e}/where.json") or {}; i = formats.read(fmt, f"examples/{e}/input.md") or ""
        p = formats.read(fmt, f"examples/{e}/project.json") or {}
        ex.append({"n": e, "title": p.get("title") or f"Example {e}", "brief": ((n.get("brief") or {}).get("text") or i)[:600], "notes": [x.get("text", "")[:300] for x in n.get("notes", [])], "cost": c.get("flagship"), "seconds": c.get("seconds"), "project": w.get("project"), "length": p.get("end"), "video": first_video(fmt, f"examples/{e}")})
    jobs = []
    for j in (wf or {}).get("jobs", []):
        y = j.get("yardstick") or {}; jobs.append({"id": j["id"], "what": j.get("owns") or j.get("what", ""), "who": j.get("who"), "level": j.get("level"), "price": j.get("price"), "before": y.get("price"), "before_who": y.get("who"), "score": j.get("score"), "best": y.get("score"), "verdict": j.get("verdict", ""), "runs": j.get("runs")})
    return {**card(fmt, reading), "style": style_md(formats.read(fmt, "style.md")), "reader": style_md(formats.read(fmt, "reader/style.md")), "summary": rs.get("summary", ""),
            "sure": [{"id": x.get("id"), "area": x.get("area", ""), "what": x.get("what") or x.get("finding", ""), "why": x.get("why", ""), "videos": x.get("videos", "")} for x in find if sure(x)],
            "unsure": [{"id": x.get("id"), "area": x.get("area", ""), "what": x.get("what") or x.get("finding", ""), "why": x.get("why", ""), "try": x.get("try", ""), "videos": x.get("videos", "")} for x in find if not sure(x)],
            "open": (formats.read(fmt, "jobs.json") or {}).get("open_questions", []), "tryouts": T, "examples": ex, "jobs": jobs, "versions": versions(fmt), "current": F.get("workflow"),
            "rules": (formats.read(fmt, "learned.json") or {"rules": []})["rules"], "queue": queue(fmt), "runs": [{k: r.get(k) for k in ("id", "title", "workflow", "worth", "seconds", "state", "video")} | {"decision": (r.get("judged") or {}).get("decision")} for r in R[:20]]}
def first_video(fmt, rel):
    v = glob.glob(formats.home(fmt, rel, "*.mp4")); return v[0].replace("\\", "/") if v else None
def waiting_all():
    f = getattr(formats, "waiting", None)
    if f: return f()
    return [{"format": n, "item": i} for n in names() for i in queue(n, True)]

# ---------- a video and its format: <project folder>/belongs.json (project.json's own "format" is its file version) ----------
def belongs(project_dir):
    try: return json.load(open(os.path.join(project_dir, "belongs.json"), encoding="utf-8")).get("format")
    except (OSError, ValueError): return None
def belong(project_dir, fmt):
    if fmt: known(fmt)
    with open(os.path.join(project_dir, "belongs.json"), "w", encoding="utf-8") as h: json.dump({"format": fmt or None, "since": now()}, h)
    return fmt
def keep_example(fmt, project_dir, logs):
    """the open video becomes the next example of its format (formats.add_example needs measured.json and an input: made here if missing)"""
    known(fmt); p = json.load(open(os.path.join(project_dir, "project.json"), encoding="utf-8")); base = os.path.basename(project_dir.rstrip("/\\"))
    for e in formats.examples(fmt):
        if os.path.normcase(os.path.abspath((formats.read(fmt, f"examples/{e}/where.json") or {}).get("project") or "")) == os.path.normcase(os.path.abspath(project_dir)): raise ValueError(f"this video is example {e} of {fmt} already")
    stage_dir = os.path.join(UI, "stage", base); shutil.rmtree(stage_dir, ignore_errors=True); os.makedirs(stage_dir)
    shutil.copyfile(os.path.join(project_dir, "project.json"), os.path.join(stage_dir, "project.json"))
    m = os.path.join(project_dir, "measured.json"); shutil.copyfile(m, os.path.join(stage_dir, "measured.json")) if os.path.exists(m) else open(os.path.join(stage_dir, "measured.json"), "w").write("{}")
    lines = formats.session(logs, base); notes = formats.notes_of(lines); inp = os.path.join(stage_dir, "input.md")
    with open(inp, "w", encoding="utf-8") as h: h.write(f"# {p.get('title', base)}\n\n" + (notes[0]["text"] if notes else "(the brief was not found in the diary)") + "\n")
    folders = p.get("folders") or {}; media = []
    for r in (p.get("resources") or {}).values():
        f = str(r.get("file") or "")
        if ":" in f and f.split(":", 1)[0] in folders: f = folders[f.split(":", 1)[0]].rstrip("/") + "/" + f.split(":", 1)[1]
        if f: media.append(f if os.path.isabs(f) else os.path.join(project_dir, f).replace("\\", "/"))
    n = str(max([int(e) for e in formats.examples(fmt) if e.isdigit()] + [0]) + 1); formats.add_example(fmt, n, stage_dir, logs, inp, media)
    formats.write(fmt, f"examples/{n}/where.json", {"project": os.path.abspath(project_dir).replace("\\", "/")}); shutil.rmtree(stage_dir, ignore_errors=True)
    c = formats.read(fmt, f"examples/{n}/cost.json") or {}; diary.note("format", event="example kept", format=fmt, example=n, video=base, cost=c.get("flagship")); return n, c

# ---------- learning from finished videos (the reader crew, flow read_video) ----------
def seconds(f):
    try: return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True, timeout=30, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.strip() or 0)
    except (OSError, ValueError, subprocess.SubprocessError): return 0.0
def estimate(videos):
    bad = [v for v in videos if not os.path.isfile(v)]
    if bad: raise ValueError(f"these files are not there: {', '.join(bad)}")
    m = sum(seconds(v) for v in videos) / 60; return {"videos": len(videos), "minutes": round(m, 1), "low": round(m * PER_MINUTE + REASON[0], 2), "high": round(m * PER_MINUTE + REASON[1], 2),
            "words": f"{len(videos)} video{'s' if len(videos) != 1 else ''}, {m:.1f} minutes in all: about {dwords(m * PER_MINUTE + REASON[0])} to {dwords(m * PER_MINUTE + REASON[1])} (about {dwords(PER_MINUTE)} a minute of video, plus {dwords(REASON[0])} to {dwords(REASON[1])} for finding the rules). Two videos are enough for most rules; more make the unsure ones sure."}
def learn_given(fmt, videos, titles=None):
    if len(videos) < 1: raise ValueError("give at least one video file")
    est = estimate(videos); work = os.path.join(APP, "cache", "reader", "style", fmt)
    if os.path.isdir(work) and os.listdir(work) and not os.path.exists(os.path.join(work, "style.json")): work = os.path.join(APP, "cache", "reader", "style", f"{fmt}_{time.strftime('%m%d_%H%M%S')}")
    elif os.path.exists(os.path.join(work, "style.json")): work = os.path.join(APP, "cache", "reader", "style", f"{fmt}_{time.strftime('%m%d_%H%M%S')}")
    return {"flow": "read_video", "recording": "|".join(v.replace("\\", "/") for v in videos), "title": fmt, "work": work.replace("\\", "/"), "format": fmt, **({"titles": titles} if titles else {})}, est
def learnt(fmt, work):
    """after the reader crew: its style comes into the format (formats.take_style)"""
    if not os.path.exists(os.path.join(work, "style.json")): return None
    r = formats.take_style(fmt, work); diary.note("format", event="learnt", format=fmt, findings=r["findings"], sure=r["sure"], work=work); return r

# ---------- long work in the background: the format tools (tools/format_*.py), one after the other ----------
SCRIPT = re.compile(r"format_[a-z]+\.py")
def checked(fmt, steps):
    """steps: [[script, arg...]] of tools/format_*.py, each about this format"""
    if not isinstance(steps, list) or not steps: raise ValueError('give steps: a list like [["format_build.py", "apart", "<format>"]] (the skill workflow-builder names them)')
    out = []
    for s in steps:
        s = [str(x) for x in (s if isinstance(s, list) else str(s).split())]
        if s and s[0] in ("python", "python.exe"): s = s[1:]
        if s and s[0].replace("\\", "/").startswith("tools/"): s[0] = s[0][6:]
        if not s or not SCRIPT.fullmatch(s[0]) or not os.path.exists(os.path.join(TOOLS, s[0])): raise ValueError(f"not a format tool: {' '.join(s)[:120]}")
        if fmt not in s[1:]: raise ValueError(f"each step must be about the format {fmt}: {' '.join(s)[:120]}")
        out.append(s)
    return out
def spent(start):
    try:
        with open(SPEND, encoding="utf-8") as h: L = h.readlines()[start:]
        return round(sum(json.loads(l).get("worth", 0) for l in L if l.strip()), 4)
    except (OSError, ValueError): return 0.0
def spend_lines():
    try:
        with open(SPEND, encoding="utf-8") as h: return sum(1 for _ in h)
    except OSError: return 0
# ---------- the hidden helper app: format work never touches the video the owner has open ----------
def free_port():
    import socket
    with socket.socket() as k: k.bind(("127.0.0.1", 0)); return k.getsockname()[1]
RUNNING = os.path.join(UI, "running.json")
def alive(pid):
    """a program with this process id is still running (ctypes: os.kill(pid, 0) would send Ctrl+C on Windows)"""
    try:
        import ctypes; k = ctypes.windll.kernel32; h = k.OpenProcess(0x1000, False, int(pid))
        if not h: return False
        code = ctypes.c_ulong(); k.GetExitCodeProcess(h, ctypes.byref(code)); k.CloseHandle(h); return code.value == 259
    except (OSError, ValueError, AttributeError): return False
def is_python(pid):
    try:
        import ctypes; k = ctypes.windll.kernel32; h = k.OpenProcess(0x1000, False, int(pid))
        if not h: return False
        buf = ctypes.create_unicode_buffer(520); n = ctypes.c_ulong(520); ok = k.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)); k.CloseHandle(h); return bool(ok) and "python" in os.path.basename(buf.value).lower()
    except (OSError, ValueError, AttributeError): return False
def record(**kw):
    """the process ids of what this app started for long work (a helper copy, a step), so a later start can end what a crash left behind"""
    try:
        d = json.load(open(RUNNING, encoding="utf-8")) if os.path.isfile(RUNNING) else {}
    except (OSError, ValueError): d = {}
    d.update(kw); d["app"] = os.getpid(); os.makedirs(UI, exist_ok=True)
    try: json.dump(d, open(RUNNING, "w", encoding="utf-8"))
    except OSError: pass
def orphans():
    """at the start of the app: a helper copy or a step that an earlier run of the app left behind is ended (only python programs, by process id)"""
    try: d = json.load(open(RUNNING, encoding="utf-8"))
    except (OSError, ValueError): return []
    ended = []
    if d.get("app") != os.getpid() and not (d.get("app") and alive(d["app"]) and is_python(d["app"])):
        for k in ("step", "helper"):
            if d.get(k) and d[k] != os.getpid() and alive(d[k]) and is_python(d[k]): subprocess.run(["taskkill", "/T", "/F", "/PID", str(d[k])], capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); ended.append(d[k])
        try: os.remove(RUNNING)
        except OSError: pass
    return ended
class Helper:
    """a second copy of this app, hidden, on a port of its own with its own state: the tools of formats open their copies of videos in IT"""
    def __init__(self): self.proc = None; self.dir = os.path.join(UI, "helper"); self.note = os.path.join(self.dir, "app.json")
    def start(self, wait=60):
        os.makedirs(self.dir, exist_ok=True)
        for n in ("app.json", "app.log"):
            try: os.remove(os.path.join(self.dir, n))
            except OSError: pass
        for n in ("claude.json", "settings.json"):                            # what the owner's app knows about Claude Code: no need to ask again
            src = os.path.join(APP, "cache", n)
            if os.path.isfile(src) and not os.path.isfile(os.path.join(self.dir, n)): shutil.copyfile(src, os.path.join(self.dir, n))
        with open(self.note, "w", encoding="utf-8") as f: json.dump({"work": APP, "recent": [APP]}, f)          # its own folder: it needs one, and it must not be the owner's
        env = {**os.environ, "APP_NOTE": self.note, "PYTHONIOENCODING": "utf-8", "APP_PARENT": str(os.getpid())}
        log = open(os.path.join(self.dir, "app.log"), "w", encoding="utf-8")
        self.proc = subprocess.Popen([sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(APP, "engine", "app.py"), "--no-open", "--port", str(free_port())], cwd=APP, env=env, stdout=log, stderr=subprocess.STDOUT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); record(helper=self.proc.pid)
        end = time.time() + wait
        while time.time() < end:
            if self.proc.poll() is not None: raise OSError("the background copy of the app did not start")
            try:
                d = json.load(open(self.note, encoding="utf-8"))
                if d.get("pid") == self.proc.pid and d.get("address"):
                    import urllib.request
                    with urllib.request.urlopen(urllib.request.Request(d["address"] + "/videos", headers={"X-Key": d["key"]}), timeout=3) as r:
                        if r.status == 200: return self.note
            except (OSError, ValueError, KeyError): pass
            time.sleep(0.5)
        self.stop(); raise OSError("the background copy of the app took too long to start")
    def stop(self):
        if self.proc and self.proc.poll() is None: subprocess.run(["taskkill", "/T", "/F", "/PID", str(self.proc.pid)], capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        self.proc = None; record(helper=None)
    @staticmethod
    def kill_all():
        """the app is closing: any helper copy it started goes with it"""
        try: d = json.load(open(RUNNING, encoding="utf-8"))
        except (OSError, ValueError): return
        for k in ("step", "helper"):
            if d.get(k) and alive(d[k]) and is_python(d[k]) and d[k] != os.getpid(): subprocess.run(["taskkill", "/T", "/F", "/PID", str(d[k])], capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

RUN_STEPS = {"write": "writing the list of moments", "find": "finding things on screen", "build": "building the video", "check": "checking the video"}
def said(l):
    """the tools print one JSON line for every change (create.json, run.json); the owner reads what it means, not the data"""
    if not l.startswith("{"): return l
    try: d = json.loads(l)
    except ValueError: return l
    if not isinstance(d, dict): return l
    if d.get("state") == "busy": return "Another video is being made right now. Wait for it, then try again."
    st = d.get("steps"); note = FU_plain(d.get("note") or d.get("problem") or "")
    if isinstance(st, list):
        now_ = next((x for x in st if x.get("state") == "working"), None) or next((x for x in st if x.get("state") == "waiting"), None)
        return (FU_plain(now_["title"]) + (f": {FU_plain(now_['note'])}" if now_.get("note") else "") if now_ else "") or note or "Working"
    if isinstance(st, dict) and st:
        k = list(st)[-1]; return (f"Now {RUN_STEPS.get(k, k)}" if d.get("state") == "working" else "") + (f". {note}" if note else "") if d.get("state") == "working" else (note or f"The video is {d.get('state', 'ready')}")
    return note or ("Working" if d.get("state") == "working" else str(d.get("state") or "")) or l
def FU_plain(t): return plain(t)
class Work:
    """one piece of long work: its steps run one after the other in the background; the chat and the Formats page see it live"""
    def __init__(self, app, fmt, kind, title, steps):
        self.app, self.fmt, self.kind, self.title, self.steps = app, fmt, kind, title, steps; self.id = "w" + uuid.uuid4().hex[:8]; self.state = "run"; self.step = 0; self.started = time.time(); self.ended = None
        self.last = ""; self.out = []; self.proc = None; self.worth = 0.0; self.entry = None; self.halt = False; os.makedirs(os.path.join(UI, "work"), exist_ok=True); self.log = os.path.join(UI, "work", self.id + ".log")
    def view(self): return {"id": self.id, "format": self.fmt, "kind": self.kind, "title": self.title, "state": self.state, "step": self.step, "steps": len(self.steps), "now": self.last[:200], "started": self.started, "ended": self.ended, "worth": self.worth}
    def words(self):
        t = round((self.ended or time.time()) - self.started); s = f"{t} s" if t < 90 else f"{round(t / 60)} min"
        if self.state == "run": return f"{self.title}: step {self.step + 1} of {len(self.steps)}, {s} so far, {dwords(self.worth, free="nothing paid")}" + (f". Now: {self.last[:160]}" if self.last else "")
        return f"{self.title} {'is done' if self.state == 'done' else 'was stopped' if self.state == 'stopped' else 'did not get through'} after {s}, {dwords(self.worth, free="nothing paid")}." + (f" It said:\n" + "\n".join(self.out[-25:])[-2500:] if self.out else "")
    def go(self):
        first = spend_lines(); self.helper = Helper()
        try:
            self.last = "getting ready"; self.tell(); env = {**os.environ, "FORMAT_APP": self.helper.start(), "FORMAT_SPEND": SPEND, "PYTHONIOENCODING": "utf-8"}; self.last = ""
            with open(self.log, "a", encoding="utf-8") as log:
                for k, s in enumerate(self.steps):
                    if self.halt: break
                    self.step = k; log.write(f"$ {' '.join(s)}\n"); log.flush(); self.tell()
                    self.proc = subprocess.Popen([sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(TOOLS, s[0]), *s[1:]], cwd=APP, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); record(step=self.proc.pid)
                    for l in self.proc.stdout:
                        log.write(l); l = said(l.rstrip())
                        if l: self.last = l; self.out.append(l[:300]); self.out = self.out[-60:]; self.worth = spent(first); self.tell()
                    if self.proc.wait() != 0 and not self.halt: self.state = "failed"; break
            if self.state == "run": self.state = "stopped" if self.halt else "done"
        except Exception as e: self.state = "failed"; self.out.append(f"{e.__class__.__name__}: {e}"[:300]); print("work:", repr(e), flush=True)
        finally:
            try: self.helper.stop()
            except Exception as e: print("helper stop:", repr(e), flush=True)
            record(step=None)
        self.settle()
        try: self.app.after_work(self)
        except Exception as e: print("after work:", repr(e), flush=True)
        self.ended = time.time(); self.worth = spent(first); self.tell(True)
        diary.note("format", event={"build": "built", "run": "ran", "judge": "judged", "update": "updated", "create": "skill made"}.get(self.kind, self.kind), format=self.fmt, work=self.id, state=self.state, worth=self.worth, seconds=round(self.ended - self.started), steps=[" ".join(s) for s in self.steps], said="\n".join(self.out[-8:]))
        self.app.news.append(f"the skill work ({self.title}) {self.state}: {self.out[-1] if self.out else ''}"[:600])
    def settle(self):
        """the step ended: what it left in create.json must say so (a step that ends without finishing is "stopped" or "failed", never "working" for ever)"""
        if self.kind != "create": return
        p = os.path.join(formats.home(self.fmt), "create.json")
        try: c = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError): return
        if c.get("state") in ("working", "waiting"):
            c["state"] = "stopped" if self.state == "stopped" else "failed"; c["updated"] = now()
            if self.state != "stopped": c["problem"] = (self.out[-1] if self.out else "It ended without saying why.")[:300]
            for s in c.get("steps", []):
                if s.get("state") == "working": s["state"] = "failed" if self.state != "stopped" else "waiting"; s["note"] = s.get("note") or ("It did not finish." if self.state != "stopped" else "Stopped here.")
            try: json.dump(c, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            except OSError: pass
    def tell(self, now=False):
        if not now and time.time() - getattr(self, "told", 0) < 1: return
        self.told = time.time(); self.app.tell({"type": "format_work", "work": self.view()})
        c = getattr(self.app, "chat", None)
        if c and self.entry: self.entry.update(text=self.words().split("\n")[0][:400], state=self.state); c.again(self.entry)
    def stop(self):
        self.halt = True
        if self.proc and self.proc.poll() is None: subprocess.run(["taskkill", "/T", "/F", "/PID", str(self.proc.pid)], capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
