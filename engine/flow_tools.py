# The code of a skill of format 2: TOOLS (a box, or one step, that is code), and what code does around an agent: GET (what it is given),
# BEFORE (what runs first), CHECKS (what looks at its answer), VIEWS (how the owner reads a resource). An agent or a step names them by
# id in the skill file ("tool", "gets", "before", "check"; "view" of a resource). What worked for the Among Us Shorts is not written anew: the Bench is a crew
# run (engine/crew.py, crew_slots.py) without agents and flow, so its code steps (the voice laid, the slots placed, captions, music by
# rule, the fit check) work on this video as they are.
# A project's own code (Projects/<Name>/Code/*.py) adds tools, checks and preparations of its own the same way (own, below).
# The inputs of the Among Us code are found by their ids: script, cutouts, side_ask, assign, voice_time.
import os, re, sys, io, json, glob, time, math, shutil, hashlib, threading
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import safe, programs, places, crew, workflow, credits as C, flow_skill as FS                   # workflow: it adds the skill's own gives (skeld, sticker_choices) to the crew's
from flow import Broke, Stopped, Paused, content, clock
KEEP = ("head", "notes_of", "side", "slots", "laid", "said", "paused", "log", "fit", "double", "allocator_notes", "measured", "unread", "placed", "lay")
SHORT_PAGE = {"width": 1080, "height": 1920, "fps": 30, "zones": {"band": [0, 388, 1080, 1137]}, "picture_zone": "band", "outside": {"fill": "blurred_copy", "of": "band", "brightness": 0.8}}
CLIPS = (".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v")

# ---------- the bench: the crew's code steps on this video ----------
class Desk:
    """what a crew run expects of the app, for one video that need not be the open one"""
    def __init__(self, maker, run, show=True): self.maker, self.run, self.with_show = maker, run, show; h = maker.host; self.address, self.key = getattr(h, "address", ""), getattr(h, "key", "")
    @property
    def show(self): return self.maker.host.show(self.run) if self.with_show else None
    @property
    def info(self): return self
    def now(self): return None
    def name(self): return self.run.name
    def tell(self, o): pass
class Bench(crew.Run):
    show = property(lambda s: s.app.show, lambda s, v: None)                   # always the video as it is open now
    def __init__(self, maker, run):
        self.maker, self.flow_run, self.job_now, self.owner, self.placing, self.fit_only, self.skill = maker, run, None, None, None, True, run.d.get("skill"); self.home = os.path.join(run.folder, "Made", "bench"); os.makedirs(self.home, exist_ok=True)
        super().__init__(Desk(maker, run), {"id": "flow", "name": run.d.get("skill") or "flow", "steps": []}, {"stickers": "none", "music": "none", "folder": self.home}, maker.host.program if hasattr(maker.host, "program") else None, run.d.get("skill") or "flow")
        self.dir, self.id = self.home, "bench"; self.data.update({k: v for k, v in (safe.read_json(os.path.join(self.home, "bench.json"), {}) or {}).items() if k in KEEP}); self.data["said"] = [tuple(x) for x in self.data.get("said") or []]; self.turn = threading.RLock()
    def keep(self): pass
    def save(self):
        self.data["log"] = (self.data.get("log") or [])[-400:]; safe.write_json(os.path.join(self.home, "bench.json"), {k: self.data[k] for k in KEEP if k in self.data}, None)
    def tell(self, now=False):
        if self.job_now: self.job_now[0].tell(self.job_now[1].get("now"))
    def card(self, job, title):
        """a job as the crew's code writes on it"""
        j = {"id": title, "step": title, "title": title, "agent": None, "model": None, "state": "run", "round": 1, "now": title, "started": time.time(), "ended": None, "worth": 0.0, "uses": 0, "steps": [], "report": "", "issues": [], "part": None, "box": job.agent["id"]}
        self.job_now = (job, j); return j
    def edit(self, calls, who):
        """a change by code. What it lays counts as the work of the agent it is done for (owner)"""
        j = self.job_now and self.job_now[0]
        if j: j.check()
        before = dict(self.data.get("placed") or {})
        if self.placing is not None and who == "Crew: Place": calls = self.replaced(calls)
        if not calls: return True, "nothing to change"
        send = lambda c: self.maker.host.edit(self.flow_run, c, re.sub(r"^Crew: ", "", who)); ok, a, items = send(calls)
        if not ok and self.placing is not None and who == "Crew: Place":       # what stays could not be kept in its place: every slot is laid anew
            print("flow: all slots are laid anew:", a[:300], flush=True); there = [i for i in map(self.item_of, before) if i]; calls = ([{"do": "remove", "items": there, "then": "with"}] if there else []) + list(self.data["placed"].values()); self.placing.update(stay=0, fresh=len(self.data["placed"])); ok, a, items = send(calls)
            if not ok: raise Broke(f"the cuts could not be laid: {a[:300]}")
        if ok and self.owner and items: self.maker.keep(self.flow_run, self.owner, items)
        self.logged(who, calls, ok)
        if ok and who == "Crew: Place" and self.placing is None: self.data.setdefault("placed", {}).update({c["id"]: c for c in calls if c.get("do") == "add"})
        return ok, a
    # placing again: what the allocator left as it was stays, with everything the other agents did to it
    def item_of(self, i):
        """the shot that stands for a slot now: an animation that was built has lost its todo_"""
        have = {x["id"] for x in super().shots()}; return i if i in have else i[5:] if i.startswith("todo_") and i[5:] in have else None
    def replaced(self, calls):
        old, new = self.data["placed"], {c["id"]: c for c in calls if c.get("do") == "add"}; out = [c for c in calls if c.get("do") not in ("add", "remove")]; gone, add, back = [], [], {}
        body = lambda c: {k: v for k, v in c.items() if k != "start"}; self.placing.update(stay=0, fresh=0, away=0)
        for i in old:
            if i not in new and self.item_of(i): gone.append(self.item_of(i)); self.placing["away"] += 1
        for i, c in new.items():
            here = self.item_of(i)
            if here and i in old and body(old[i]) == body(c):
                self.placing["stay"] += 1
                if old[i].get("start") != c.get("start"): out.append({"do": "move", "item": here, "to": c["start"]})
            else:
                self.placing["fresh"] += 1; add.append(c)
                if here: gone.append(here)
        first = [{"do": "remove", "items": gone, "then": "with"}] if gone else []; self.data["placed"] = {i: c for i, c in new.items()}
        blank = [x["id"] for x in super().shots() if x["todo"] and x["id"] not in old and x["id"] not in new]; first += [{"do": "remove", "items": blank, "then": "stop"}] if blank else []; return first + add + out
    def now_items(self):
        L = super().now_items(); mine = {self.item_of(i) for i in self.data.get("placed") or {}} if self.placing is not None else set(); return [x for x in L if x["id"] not in mine]
    def shots(self):
        L = super().shots()
        if self.placing is not None:
            names = {self.item_of(i): i for i in self.data.get("placed") or {}}
            for x in L: x["id"] = names.get(x["id"], x["id"])
        return L
    # what the crew's gives read
    def ready_for(self, job):
        """the texts of the story as they are now, put where the crew's code looks for them"""
        run = self.flow_run; self.fresh_show(); s = story(run); self.data["script"] = s; self.data.pop("cut_list", None); g = run.d.get("game") or {}
        if g.get("recording"): self.given["recording"] = g["recording"]
        st = state_file(run, self.home)
        if st and self.data.get("notes_of") != [st, os.stat(st).st_mtime_ns] or st and "notes" not in self.data: self.given["state"] = st; self.data["head"], self.data["notes"] = crew.game(st); self.data["notes_of"] = [st, os.stat(st).st_mtime_ns]
        self.data.setdefault("notes", []); return self
    def fresh_show(self):
        s = self.show
        if s: s.now()
def bench(job, maker=None):
    m = maker or job.run.maker
    with m.guard:
        if not m.bench: m.bench = Bench(m, job.run)
    return m.bench.ready_for(job)
def latest(run, rid):
    r = run.R.get(rid); c = run.load_content(rid, r["v"]) if r and r["v"] else None; return c["text"] if c and not c.get("none") else ""
def story(run):
    """the script with its cuts and lists, as the crew's code reads it"""
    return "\n\n".join(t for t in (latest(run, "script"), latest(run, "cutouts"), latest(run, "side_ask")) if t.strip())
def state_file(run, home):
    """the notes of the game as a file, always of the version that counts now (a note of the owner may have changed the text)"""
    g = run.d.get("game") or {}; t = latest(run, g.get("resource") or "translation")
    if not g or not t: return None
    f = os.path.join(home, os.path.splitext(os.path.basename(g.get("recording") or "game"))[0] + " - state.md")
    if not os.path.isfile(f) or open(f, encoding="utf-8").read() != t: safe.write_text(f, t)
    return f

# ---------- the tools ----------
TOOLS = {}
INTO = threading.local()                                                       # while the code that belongs to one project is read (own_code.py)
def _put(kind, i, x):
    """into the app's own table, or into the table of the project whose code is being read"""
    T = getattr(INTO, "tables", None); (globals() if T is None else T)[kind][i] = x; return x
def own(project): import own_code; return own_code.of(project)                 # engine/own_code.py
def found(kind, i, run=None):
    """a tool, check or preparation by its name: the project's own first, then the app's -> it, or None"""
    p = run if isinstance(run, str) else run.d.get("skill") if run is not None else ""; return own(p)[kind].get(i) or globals()[kind].get(i) if isinstance(i, str) else None
def tool(i, about, notes=False, faults=False, analysis=False):
    """notes: it reads the owner's notes; faults: also what a reviewer sends back (an agent of its own behind a tool step); analysis: it looks at a footage, so it is done once for each footage and kept there (engine/footage.py)"""
    def f(fn): _put("TOOLS", i, {"fn": fn, "about": about, "notes": notes, "faults": faults, "analysis": analysis}); return fn
    return f
RUNS_CODE = False                                                             # a file of tools that runs what an agent wrote (code, a page, a command) says True here. One that has exec or eval in it counts as such without saying so
def runs_code(i):
    """does this tool, check or code of the app run what an agent wrote on this PC? Asked before a project from a file is trusted (engine/desk.py)"""
    for T in (TOOLS, CHECKS, BEFORE):
        f = T.get(i) if isinstance(i, str) else None; f = f["fn"] if isinstance(f, dict) else f; m = sys.modules.get(getattr(f, "__module__", None) or "")
        if not m: continue
        with open(m.__file__, encoding="utf-8", errors="replace") as h: t = h.read()
        if getattr(m, "RUNS_CODE", False) or re.search(r"(?<![\w.\"'(])(exec|eval|__import__)\(|\brunpy\b|\bimportlib\b", t): return True
    return False
def listing(project=None): return [{"id": k, "about": v["about"]} for k, v in {**TOOLS, **own(project)["TOOLS"]}.items()]
def made(job, by_kind, text="", files=()):
    """a tool's results by the kind of what the step gives -> {resource id: content}"""
    Q = job.run.Q; return {g: by_kind.get(Q[g]["kind"]) or by_kind.get("*") or content(text, files) for g in job.gives}
class AnalysisRun(crew.Run):
    """the checked analysis flow, told to the step it belongs to"""
    def code_prepare(self, job):
        with safe.heavy("the footage analysis: frames, sounds, room names", self.of, sort="speech"): return super().code_prepare(job)
    def keep(self): pass
    def tell(self, now=False):
        if not hasattr(self, "of"): return
        w = round(sum(x["worth"] for x in self.jobs), 4); self.of.spend(w - self.paid, "sonnet"); self.paid = w; busy = [x for x in self.jobs if x["state"] == "run"]; done = sum(x["state"] in ("done", "skipped") for x in self.jobs)
        try: self.of.room()
        except Paused: self.full = True                                        # who is at work finishes; nobody new begins
        except Stopped: pass
        try: self.of.tell(", ".join(x["title"] for x in busy[:3]) + (f" and {len(busy) - 3} more" if len(busy) > 3 else "") or "Works", done / max(1, len(self.jobs)))
        except Stopped: pass
    # at the ceiling it stops between two helpers. What the helpers have written is kept, so nobody is asked and paid twice
    full, kept = False, {}
    def ready(self, job): return not self.full and super().ready(job)
    def one(self, j, s):
        k = self.kept.get(j["id"])
        if not k: return super().one(j, s)
        self.data.update(k["data"]); self.answers[j["id"]] = k["answer"]; self.report = k["report"] or self.report; j.update(state="done", report=k["answer"], started=time.time(), ended=time.time()); self.tell(True)
    def ask(self, job, text, pics=()):
        k = self.kept.get(job["id"])                                          # its conversation ended when the work stopped: it is shown what it had written
        if k and job["id"] not in self.workers: text = f"WHAT YOU WROTE EARLIER\n{next(iter(k['data'].values()), k['answer'])}\n\n{text}"
        return super().ask(job, text, pics)
    def so_far(self):
        """{job: what it wrote}: of the helpers that are done, for the next time"""
        out = {}
        for j in self.jobs:
            s = next((x for x in self.steps if x["id"] == j["step"]), None)
            if j["state"] != "done" or not s or s["code"]: continue
            what = s.get("makes") or {"plan": "plan", "write": "draft"}.get(s["id"]); d = [k for k in (f"{what}/{j['part']}", what) if what and isinstance(self.data.get(k), str)][:1]; out[j["id"]] = {"answer": self.answers.get(j["id"]) or j["report"], "report": self.report if s["back_to"] else "", "data": {k: self.data[k] for k in d}}
        return out

@tool("among_us_analysis", "an Among Us recording -> the game second by second (per part an events watcher and a place follower, checked, joined by code)")
def analysis(job, maker):
    run = job.run; rec = next((f for x in job.reads for f in job.read(x).get("files") or []), "")
    if not os.path.isfile(rec): raise Broke(f"the recording is not there: {rec or 'none was given'}", True)
    name = os.path.splitext(os.path.basename(rec))[0] + " - state.md"; import footage; F = footage.of(rec); work = footage.home(*F, "among us") if F else os.path.join(run.folder, "Made", "analysis"); st = None      # it lies with the recording: any video of the project finds it there
    if not job.again:                                                         # analysed before, for this video or another one: not paid twice
        L = [f for f in (os.path.join(os.path.dirname(rec), name), os.path.join(work, name)) if os.path.isfile(f)] or (glob.glob(os.path.join(glob.escape(work), "* - state.md")) if F else []) or [f for d in places.videos(footage.of_run(run)) for f in glob.glob(os.path.join(glob.escape(d), "Made", "analysis", glob.escape(name)))]
        st = max(L, key=os.path.getmtime) if L else None
    if not st:
        f = next((f for f in crew.flows() if f["id"] == "analyze"), None)
        if not f: raise Broke("the analysis flow is missing (crew/flows/analyze.json)", True)
        r = AnalysisRun(Desk(maker, run, False), f, {"recording": rec, "work": work}, maker.host.program, "Footage analysis"); r.paid = 0.0; r.of = job; job.procs.append(r.stop); half = os.path.join(work, "half done.json"); r.kept = safe.read_json(half, {}) or {} if job.resume or job.leave else {}
        if job.leave: return {**made(job, {}, "\n\n".join(f"## {k}\n{x['answer']}" for k, x in r.kept.items()) + "\n\n(Left out: the rest of the analysis)"), "said": ""}
        r.go(); job.check()
        if r.full and r.state != "failed" and any(j["state"] == "skipped" for j in r.jobs) and not glob.glob(os.path.join(glob.escape(work), glob.escape(name[:-3]) + "*.md")): safe.write_json(half, r.so_far()); raise Paused("the ceiling is reached")
        r.tell(True)
        if r.state != "done": raise RuntimeError(f"the footage analysis did not get through: {r.report[:300]}")
        L = glob.glob(os.path.join(glob.escape(work), glob.escape(name[:-3]) + "*.md"))
        if not L: raise RuntimeError("the footage analysis made no notes")
        st = max(L, key=os.path.getmtime)
    rid = next((g for g in job.gives if run.Q[g]["kind"] in ("text", "list")), None)
    with run.lock: run.d["game"] = {"recording": rec.replace("\\", "/"), "resource": rid}
    return {**made(job, {}, open(st, encoding="utf-8").read(), []), "said": ""}

# ---------- the voice ----------
SET = {"voice": "Orus", "pitch": None, "pace": None, "pauses": None, "speed": None}
def settings(text):
    """a tool's instructions are its settings: lines like "Voice: Orus", "Pitch: 1.06", "Pace: 1.04", "Pauses: 0.09" """
    out = {}
    for m in re.finditer(r"^\s*(\w+)\s*:\s*(.+?)\s*$", text or "", re.M): out[m[1].lower()] = m[2]
    return out
def number(x, other):
    try: return float(x)
    except (TypeError, ValueError): return other
CHARACTER = re.compile(r"^Character:\s*(.+)$", re.M)
def fixed_character(run):
    """the narrator's character as the skill holds it: the fixed resource of that name"""
    for a in run.skill["agents"]:
        for f in a["fixed"]:
            if "character" in f["name"].lower():
                t = f.get("text") or "".join(open(x, encoding="utf-8").read() for x in FS.files_of(f)[:1])
                if t.strip(): return " ".join(t.split())
    return ""
def character(run, text):
    """the line that goes with EVERY request to the voice: the voice instruction's own, else the skill's"""
    head = re.split(r"^##\s+\d+", text, maxsplit=1, flags=re.M)[0]; m = CHARACTER.search(head); return " ".join(m[1].split()) if m else fixed_character(run)
def reaction(b):
    """a line that is not recorded: the owner's own pick, copied from his folder of voice reactions (read only)"""
    d = os.path.join(crew.GAME, "resources", "voice reactions"); F = sorted(glob.glob(os.path.join(glob.escape(d), "*.wav"))); w = re.findall(r"[a-z]+", b["say"].lower() + " " + b["part"].lower())
    return next((f for f in F if os.path.basename(f)[:-4].lower() in b["how"].lower()), None) or next((f for f in F if w and os.path.basename(f).lower().split("_")[0] == w[0]), None)
def not_recorded(b): return b.get("pace") == 0 and "not recorded" in b.get("how", "").lower()
LAST_CALL = [0.0]
def say_line(job, b, voice, style, slug):
    """one take of the service, kept for ever by its words and its acting (engine/voice.py): the same line is never paid twice"""
    import voice as V
    for k in range(5):
        job.check(); real = not os.environ.get("VOICE_STANDIN"); cached = os.path.isfile(os.path.join(V.CACHE, V._hash(V.service(), " ".join(b["say"].split()), voice, style) + ".wav"))
        while real and not cached and not job.leave and time.time() - LAST_CALL[0] < 6.5: job.check(); time.sleep(0.2)      # the service allows ten a minute
        if not cached:
            if job.leave: return None                                          # he left the rest at the ceiling: only what is there already
            job.room(V.service().price(len(" ".join(b["say"].split()))), "google_voice"); LAST_CALL[0] = time.time()
        try: r = V.make(b["say"], voice, style, 1.0, "google", slug, job.run.name, words=False); job.spend(r["dollars"], "google_voice"); return r
        except V.VoiceStopped as e:
            if e.state != "busy" or k == 4: raise
            t = time.time()
            while time.time() - t < 30: job.check(); job.tell("The voice service is busy: waits a moment"); time.sleep(0.5)
def key_of(*x): return hashlib.sha1(json.dumps(x).encode("utf-8")).hexdigest()[:14]
def voice_note(job, maker, text, lines):
    """the owner's words about the voice, turned into the lines' own settings by a small model: code cannot read a note -> the voice file with only those lines changed"""
    import flow_work as W
    a = {**job.agent, "model": job.agent["model"] or "sonnet", "effort": "medium", "finds": None}; was, job.agent = job.agent, a
    try:
        w = maker.worker(job, [], 4, "You change a voice file: the instructions for a voice service, one block per line of the narrator. You get the file, the second each line is heard, and the owner's note. Change only the lines the note is about: How (the acting, one or two short sentences), Pace (words a minute), Loud (dB), Gap (seconds of silence after it). Change the words of Say only when the note asks for other words. Never change another block, a number of a block or a heading.")
        try:
            q = ("THE VOICE FILE\n" + text + "\n\nWHEN EACH LINE IS HEARD\n" + (lines or "(not laid yet)") + "\n\nTHE OWNER'S NOTE\n" + "\n".join(f"- " + (f"at {n['at']} s of the video: " if n.get("at") is not None else "") + n["text"] for n in job.notes)
                 + "\n\nAnswer only with the places that change, one block of this form for each, and nothing else:\n<<<<\nthe lines as they are now, copied exactly, enough of them to be there only once\n====\nthe lines as they shall be\n>>>>")
            for k in (0, 1):
                ans = maker.talk(job, w, q)
                try: return W.patched(text, ans)
                except W.BadAnswer as e: q = f"Your answer could not be used: {e}. Give all the blocks again."
            raise Broke("the note could not be turned into a change of the voice file")
        finally: w.close()
    finally: job.agent = was
@tool("voice_maker", "a voice instruction -> the voice, line by line, brought to its pace, every word timed, laid into the video", notes=True)
def voice_maker(job, maker):
    import voice as V, voice_pace as P
    run = job.run; src = next((x for x in job.reads if run.Q[x]["kind"] in ("text", "list")), None); text = job.read(src)["text"] if src else ""; mem = run.d.setdefault("voice", {}); over = mem.setdefault("over", {})
    blocks = V.parse(text); norm = lambda t: " ".join(t.lower().split())
    if not blocks: raise Broke("the voice instruction has no lines (a line starts with ## 01 <part>)")
    def mine(B): return [{**b, **over.get(norm(b["say"]), {})} for b in B]      # what his notes changed stays, also when the instruction is written anew
    if job.notes:
        whole = as_file(text, mine(blocks)); new = V.parse(voice_note(job, maker, whole, job.earlier(next((g for g in job.gives if run.Q[g]["kind"] == "list"), job.gives[0])) and latest(run, next((g for g in job.gives if run.Q[g]["kind"] == "list"), job.gives[0]))))
        for a, b in zip(blocks, new):
            d = {k: b[k] for k in ("say", "how", "pace", "loud", "gap", "keep") if k in b and b[k] != a.get(k)}
            if d: over[norm(a["say"])] = d
    blocks = mine(blocks); S = settings(job.agent["instructions"]); voice = S.get("voice", "Orus").split()[0].strip(".,") ; voice = voice if voice in V.Google.VOICES or os.environ.get("VOICE_STANDIN") else "Orus"; pitch, pace_k, keep = number(S.get("pitch"), P.PITCH), number(S.get("pace"), P.PACE_K), number(S.get("pauses"), P.KEEP)
    who = character(run, text); takes = os.path.join(run.folder, "Made", "takes"); os.makedirs(takes, exist_ok=True); slug = FS.slug(run.d.get("skill") or ""); lines, left = [], []
    for k, b in enumerate(blocks, 1):
        job.tell(f"Line {k} of {len(blocks)}", (k - 1) / (len(blocks) + 1))
        if not_recorded(b):
            f = reaction(b)
            if not f: left.append(f"line {b['n']} (\"{b['say']}\") is not recorded and no such reaction is in your folder: it is left out"); continue
            i = "own_" + key_of(f, os.path.getsize(f), b["loud"], pitch); dest = os.path.join(takes, i + ".wav")
            if not os.path.isfile(dest): P.bring(f, dest, len(b["say"].split()), 0, b["loud"], keep, pitch, pace_k)      # as he did it: its own speed, the common pitch and level
        else:
            style = " ".join(x for x in (str(b.get("base") or "").strip() or who, b["how"].strip()) if x)      # the character line goes with every request
            try: r = say_line(job, b, b["voice"] if b.get("voice") in V.Google.VOICES else voice, style, slug)
            except V.VoiceStopped as e:
                why = {"daily_limit": "the voice service's daily limit was reached", "over": "the skill's allowance for the voice is used up"}.get(e.state) or e.plain()["words"]
                raise Broke(f"{why} at line {k} of {len(blocks)}. The {k - 1} line{'s' if k != 2 else ''} before it are kept", e.state not in ("no_network", "refused", "busy"))
            if not r: left.append(f"line {b['n']} (\"{b['say'][:60]}\") is not made: you left the rest"); continue
            n = len(V.spoken_words(b["say"]).split()); i = key_of(os.path.basename(r["file"]), b["pace"], b["loud"], b.get("keep") or keep, pitch, pace_k); dest = os.path.join(takes, i + ".wav")
            if not os.path.isfile(dest): m = P.bring(r["file"], dest, n, b["pace"], b["loud"], b.get("keep") or keep, pitch, pace_k); safe.write_json(dest[:-4] + ".pace.json", m)
        lines.append({"n": b["n"], "part": b["part"], "say": " ".join(V.spoken_words(b["say"]).split()), "gap": b.get("gap", 0.1), "file": dest.replace("\\", "/"), "key": i, "how": b["how"]})
    if not lines: raise Broke("there is no line to say", True)
    import measure
    for k, l in enumerate(lines, 1):                                           # every word is timed on the line AFTER the pace step
        wf = l["file"][:-4] + ".words.json"
        if os.path.isfile(wf) and [w["w"] for w in safe.read_json(wf, []) or []] == l["say"].split(): continue
        job.tell(f"Times the words: {k} of {len(lines)}", len(blocks) / (len(blocks) + 1))
        with safe.heavy("voice word times", sort="speech"): job.check(); W = measure.word_times(l["file"], l["say"], measure.sound_facts(l["file"], True)["length"])
        safe.write_json(wf, W)
    job.tell("Lays the voice into the video"); b = bench(job, maker); lay_voice(job, b, lines); T = timeline(b)
    changed = [l["n"] for l in lines if l["key"] not in (mem.get("keys") or [])]; mem["keys"] = [l["key"] for l in lines]; b.save()
    return {**made(job, {"sound": content("\n".join([f"{l['n']:02d} {l['part']}: {l['say']}" for l in lines] + [f"(Left out: {x})" for x in left if job.leave]), [l["file"] for l in lines]), "*": content(T)}), "said": "; ".join(left) or f"made or changed: lines {', '.join(map(str, changed))}" if changed or left else "no line changed"}
def as_file(text, blocks):
    """the voice file with the blocks as they count now"""
    head = re.split(r"^##\s+\d+", text, maxsplit=1, flags=re.M)[0].strip(); num = lambda x: f"{x:g}"
    return head + "\n\n" + "\n\n".join(f"## {b['n']:02d} {b['part']}\n" + (f"Voice: {b['voice']}\n" if b.get("voice", "narrator") != "narrator" else "") + f"Say: {b['say']}\nHow: {b['how']}\nPace: {num(b['pace'])}\nLoud: {num(b['loud'])}\nGap: {num(b['gap'])}" + (f"\nKeep: {num(b['keep'])}" if b.get("keep") else "") + (f"\nBase: {b['base']}" if b.get("base") else "") for b in blocks)
def timeline(b):
    p = b.plan(); return "\n".join(f"{l['id']} {l['a']:.2f}-{l['b']:.2f} s: " + " ".join(f"{w}@{t:.2f}" for w, t in l["words"]) for l in p["say"]) + f"\nThe video is {p['total']:.1f} s long."
def lay_voice(job, b, lines):
    """the lines in the video. The first time all of it; later only the lines that changed, so everything that hangs on the voice stays"""
    b.owner = None; old = b.data.get("lay"); have = {i["id"] for t in b.show.dr.p["tracks"] if t["kind"] == "voice" for i in t["items"]}
    try:
        if old and have and [x["n"] for x in old["lines"]] == [x["n"] for x in lines]:
            if relay(b, old, lines): return
        if have or any(t["items"] for t in b.show.dr.p["tracks"]): clear(b)
        n = (old or {}).get("k", 0) + 1; d = os.path.join(b.home, f"lay {n}"); shutil.rmtree(d, ignore_errors=True); [os.makedirs(os.path.join(d, x)) for x in ("voice", "script")]
        for l in lines: l["at"] = os.path.join(d, "voice", f"line{l['n']:02d}.wav"); copy_take(l, l["at"])
        safe.write_text(os.path.join(d, "script", "1 - script.md"), b.data["script"] or "# " + title_of(job.run)); safe.write_text(os.path.join(d, "script", "2 - voice.md"), "".join(f"## {l['n']:02d} {l['part']}\nSay: {l['say']}\nHow: {l['how']}\nPace: 0\nGap: {l['gap']}\n\n" for l in lines))
        card = b.card(job, "Lay it out")
        if b.given.get("recording") and b.given.get("state"):
            b.given.update(folder=d, title=workflow.story_title(b.data["script"]) or title_of(job.run), music="none"); b.given.pop("resume", None); s = b.data["script"]; crew.Setup(b, card).go(); b.data["script"] = s
        else: plain_lay(b, lines)
        b.fresh_show(); b.data["lay"] = {"k": n, "lines": [{k: l[k] for k in ("n", "key", "gap", "say")} for l in lines]}; b.data["said"] = [(l["id"], round(l["a"], 2), round(l["b"], 2)) for l in b.plan()["say"]]
    finally: b.job_now = None; b.given["folder"] = b.home
def title_of(run):
    try: return safe.read_json(os.path.join(run.folder, "project.json"))["title"]
    except (TypeError, KeyError): return "New video"
def copy_take(l, to):
    shutil.copyfile(l["file"], to); w = l["file"][:-4] + ".words.json"
    if os.path.isfile(w): shutil.copyfile(w, to[:-4] + ".words.json")
def must(b, calls, who="Crew: Lay it out"):
    ok, a = b.edit(calls, who)
    if not ok: raise RuntimeError(a[:500])
def plain_lay(b, lines):
    """a voice without a recording: only the lines, one after another"""
    calls = [{"do": "bring_in", "id": f"take_{l['n']:02d}", "file": l["at"].replace("\\", "/"), "type": "voice", "text": l["say"]} for l in lines]; last = gap = None
    for l in lines: i = f"line_{l['n']:02d}"; calls.append({"do": "add", "to": "voice", "kind": "voice", "id": i, "resource": f"take_{l['n']:02d}", "start": f"{last}.end + {gap}" if last else 0}); last, gap = i, l["gap"] or 0.1
    must(b, calls + [{"do": "end", "at": f"{last}.end + 1"}])
def clear(b):
    """the video from nothing again: only when the lines themselves are others than before"""
    p = b.show.dr.p; c = p["canvas"]; must(b, [{"do": "new", "title": p["title"], "width": c["width"], "height": c["height"], "fps": c["fps"], "zones": c.get("zones") or {}, "outside": c.get("outside"), "picture_zone": p["tracks"][0].get("zone", "frame"), "over": True}])
    for k in ("slots", "laid", "said", "paused", "placed", "side", "fit", "double"): b.data.pop(k, None)
    with b.flow_run.lock: b.flow_run.d["touched"] = {}; [s.pop("half", None) for s in b.flow_run.S.values()]
    b.fresh_show()
def relay(b, old, lines):
    """only the lines that changed get their new take, in the place of the old one -> False when something hangs on words that are gone"""
    tr = next(t for t in b.show.dr.p["tracks"] if t["kind"] == "voice"); R = set(b.show.dr.p["resources"]); O = {x["n"]: x for x in old["lines"]}; calls = []; ids = [i["id"] for i in tr["items"]]; of = lambda n: [i for i in ids if re.match(rf"line_{n:02d}(?!\d)", i)]
    for l, after in zip(lines, lines[1:] + [None]):
        mine, was = of(l["n"]), O[l["n"]]
        if not mine: return False
        if was["key"] != l["key"]:
            k = 2
            while f"take_{l['n']:02d}_v{k}" in R: k += 1
            i = f"take_{l['n']:02d}_v{k}"; R.add(i); to = os.path.join(b.home, f"lay {old['k']}", "voice", f"line{l['n']:02d}_v{k}.wav"); copy_take(l, to); calls.append({"do": "bring_in", "id": i, "file": to.replace("\\", "/"), "type": "voice", "text": l["say"]})
            if len(mine) > 1: calls.append({"do": "remove", "items": mine[1:], "then": "close"})      # the halves a pause had cut
            calls.append({"do": "replace", "items": mine[0], "with": i}); mine = mine[:1]
        if after and was["gap"] != l["gap"] and of(after["n"]): calls.append({"do": "move", "item": of(after["n"])[0], "to": f"{mine[-1]}.end + {l['gap']}"})
    if calls:
        ok, a = b.edit(calls, "Crew: Lay it out")
        if not ok: print("flow: the voice is laid anew:", a[:300], flush=True); return False
        b.fresh_show()
    old["lines"] = [{k: l[k] for k in ("n", "key", "gap", "say")} for l in lines]; b.data["said"] = [(l["id"], round(l["a"], 2), round(l["b"], 2)) for l in b.plan()["say"]]; b.data["laid"] = {i: (x["a"], x["b"]) for i in b.data.get("laid") or {} for x in crew.Run.shots(b) if x["id"] == b.item_of(i)}; return True

# ---------- the cut ----------
def rewrite(run, rid, text):
    """the same version in other words (the seconds moved): nobody has to adjust to it"""
    r = run.R.get(rid)
    if r and r["v"]: c = run.load_content(rid, r["v"]); c["text"] = text; safe.write_json(run.content_file(rid, r["v"]), c)
def slots_now(b):
    """the allocator's slots with the seconds they have in the video now, as it writes them itself (its pauses are in the voice already)"""
    now = {x["id"]: x for x in crew.Run.shots(b)}; out = []
    for s in b.data.get("slots") or []:
        i = b.item_of(s["item"]); d = {"t": round(now[i]["a"], 2) if i else s["a"], "kind": s["kind"], **{k: s[k] for k in ("what", "res", "hold", "from", "to", "words", "who", "colour", "counts") if s.get(k) is not None}, "id": s.get("slot"), "note": s.get("note", "")}
        if s.get("found") and s["found"].get("hold") is not None and s.get("hold0") is not None: d["hold"] = s["hold0"]
        out.append(json.dumps(d, ensure_ascii=False))
    return "\n".join(out)
def bring_side(job, b):
    """the clips the owner gave, brought into the video as side_1, side_2, ..."""
    run = job.run; F = [f for i, q in run.Q.items() if q.get("asked_by") and q["kind"] == "video" and run.loose(i) and run.R[i]["v"] for f in (run.load_content(i, run.R[i]["v"]) or {}).get("files") or [] if f.lower().endswith(CLIPS)]; side = []
    for k, f in enumerate(F, 1):
        i = f"side_{k}"
        if i in b.show.dr.p["resources"] and not any(x[0] == i and x[1] == os.path.basename(f) for x in b.data.get("side") or []): i = f"side_{k}_{key_of(f)[:4]}"
        if i not in b.show.dr.p["resources"]: must(b, [{"do": "bring_in", "id": i, "file": f, "type": "footage", "private": True}])
        b.fresh_show(); side.append((i, os.path.basename(f), (b.show.dr.proj.m.get(i) or {}).get("length") or 0, ""))
    b.data["side"] = side; return side
@tool("cut_video", "the approved assignments -> the video cut: every slot laid on its word, chat lines and cards cut out, pauses put into the voice")
def cut_video(job, maker):
    import crew_slots as CS
    run = job.run; b = bench(job, maker); src = job.step["after"] or next((x for x in job.used if run.Q[x]["kind"] == "list"), None); text = job.read(src)["text"] if src else ""
    if not b.show or not b.plan(): raise Broke("there is no video to cut yet: the voice is laid first")
    b.owner = None; b.answers["allocate"] = text; card = b.card(job, "Place"); again = bool(b.data.get("placed")); P = CS.read_pauses(text); n0 = len(b.data.get("log") or [])
    with b.turn, safe.heavy("placing the cuts", sort="cut"):
        try:
            bring_side(job, b)
            if again:
                b.placing = {}
                if P: b.data["paused"] = None
            said, issues = b.code_place(card)
        finally: did, b.placing, b.job_now = b.placing, None, None
    first = {(s.get("id") or "", s.get("words") or ""): s.get("hold") for s in CS.read_slots(text)[0]}      # the second the allocator named, not the one code found from it: else it would wander
    for s in b.data["slots"]:
        if s.get("found"): s["hold0"] = first.get((s.get("id") or "", s.get("words") or ""), s.get("hold"))
    if src: rewrite(run, src, slots_now(b))
    vt = next((i for i, q in run.Q.items() if i == "voice_time"), None); b.fresh_show(); vt and rewrite(run, vt, timeline(b)); b.save()
    if did and not did.get("fresh") and not did.get("away") and len(b.data.get("log") or []) == n0: return {"said": "nothing had to be cut anew"}
    out = said + (f" Kept as they were: {did['stay']}." if did else "") + "\n" + readable_slots(text_of_slots(b)); return {**made(job, {}, out), "said": said}
def text_of_slots(b): return slots_now(b)
def readable_slots(text):
    """the plan as the owner reads it: when, what is shown, from where, who works on it"""
    import crew_slots as CS
    S, bad = CS.read_slots(text); out = []; who = {"footage": "Effects", "rewind": "code", "chat": "code", "screen": "code", "animation": "Animation"}
    for s, n in zip(S, S[1:] + [None]):
        src = f"{s['from']:g}-{s['to']:g} s" if s.get("from") is not None and s.get("to") is not None else f"{s['hold']:g} s" if s.get("hold") is not None else ""
        out.append(f"{s['t']:.1f}{'-' + format(n['t'], '.1f') if n else ''} s | {s['kind']}{' (' + str(s['what']) + ')' if s.get('what') else ''}{' | ' + str(s.get('res') or 'recording') + ' ' + src if src else ''} | {who.get(s['kind'], '')} | {s.get('note', '')}" + (f" | \"{s['words']}\"" if s.get("words") else ""))
    P = CS.read_pauses(text); out += [f"A pause of {n:g} s in the voice at {t:g} s" for t, n in P]; return "\n".join(out) or text

# ---------- what runs before an agent ----------
BEFORE = {}
def before_hook(i):
    def f(fn): return _put("BEFORE", i, fn)
    return f
def unknown(job, code=False):
    """a check, code or a hand that the skill names and the app does not have: the step stops before anything is asked or paid. code: the step itself is a tool"""
    m = job.run.maker
    if m.spec is not None and not m.spec.get("hooks"): return
    c = job.step.get("check") or []; c = [c] if isinstance(c, str) else c; b = job.step.get("before") or []; hands = job.agent["tools"] or []
    L = [f"the check '{x}'" for x in c if not found("CHECKS", x, job.run)] + [f"the code '{x}'" for x in b if not found("BEFORE", x, job.run)] + ([] if code else [f"the hand '{x}' (an agent's hands are edit and look)" for x in hands if x not in ("edit", "look")])
    if L: raise Broke(f"the app does not have {', '.join(L)}. Nothing was asked and nothing paid: build it first, or take it out of this agent", True)
    if code and (b or c): raise Broke(f"{', '.join([*b, *c])} cannot run here: this step is code itself, and only an agent's work is checked or prepared by other code", True)
    if not code and "edit" in hands and not any(job.run.Q[g]["kind"] in ("change", "video") for s in job.agent["steps"] for g in s["gives"] if g in job.run.Q): raise Broke("it has the hand 'edit', but nothing it gives is a change of the video, so it could not use it: let it give one, or take the hand away", True)
def before(job):
    m = job.run.maker
    if m.spec is not None and not m.spec.get("hooks"): return ""
    out = []
    for h in job.step.get("before") or []:
        fn = found("BEFORE", h, job.run)
        if not fn: raise Broke(f"the app has no code '{h}'", True)
        out.append(fn(job) or "")
    return "\n".join(x for x in out if x)
SEEN = {}                                                                      # what an agent gets with its pictures, by name: fn(job) -> (words, [pictures])
THEN = {}                                                                      # "then" of a step: fn(job, {resource id: content}, maker) -> the same with what only code can do (a cut, pictures, a film)
def then(job, out, maker):
    fn = found("THEN", job.step.get("then"), job.run) if job.step.get("then") else None
    if job.step.get("then") and not fn: raise Broke(f"the app has no code '{job.step['then']}'", True)
    if not fn or not isinstance(out, dict) or out.get("asks") and not any(g in out for g in job.gives) or maker.spec is not None and job.step["then"] not in maker.spec.get("real", []): return out
    return fn(job, out, maker) or out
def owned(job, fn, title, heavy=None):
    b = bench(job); b.owner = job.agent["id"]; card = b.card(job, title)
    try:
        with b.turn:
            if heavy:
                with safe.heavy(heavy): return fn(b, card)
            return fn(b, card)
    finally: b.owner = b.job_now = None; b.save()
@before_hook("captions")
def captions(job): return owned(job, lambda b, c: b.code_captions(c)[0], "Captions")
@before_hook("music_by_rule")
def music(job):
    def do(b, c):
        old = [i["id"] for i in b.now_items() if i["id"] == "music_main" or i["id"].startswith(("al_", "ws_", "cut_")) and i["kind"] == "sound"]
        if old: must(b, [{"do": "remove", "items": old, "then": "stop"}], "Crew: Music and sounds"); b.fresh_show()
        return b.code_finish_rules(c)[0]
    return owned(job, do, "Music and sounds")
@before_hook("fit_check")
def fit(job): return "THE FIT CHECK: " + owned(job, lambda b, c: b.code_fit(c)[0], "Fit check", "the fit check")
@before_hook("side_clips")
def side_clips(job):
    b = bench(job); b.card(job, "Side footage")
    try: L = bring_side(job, b) if b.show and b.plan() else []
    finally: b.job_now = None; b.save()
    if job.mode and b.data.get("placed"): rewrite(job.run, job.gives[0], slots_now(b))      # its earlier work, with the seconds of now
    return "The side footage in the video: " + ", ".join(f"{i} = {n}" for i, n, *_ in L) if L else ""
def nothing(job):
    """is there nothing to do for this agent? -> why, or ''"""
    m = job.run.maker
    if m.spec is not None and not m.spec.get("hooks") or job.notes or job.problems or job.requests or job.answers or job.decided: return ""
    if job.step.get("check") == "st_objects" or "object_pics" in job.used and "object_pics" in (job.agent.get("sees") or []): import flow_tools_studio; return flow_tools_studio.no_new_things(job)
    if "animation_slots" in (job.step.get("before") or []):
        b = bench(job)
        if b.data.get("slots") is not None and not any(s["kind"] == "animation" for s in b.data["slots"]) and not any(x["todo"] for x in crew.Run.shots(b)): return "There is nothing to animate."
    return ""
BEFORE["animation_slots"] = lambda job: ""

# ---------- what an agent is given ----------
def get(name, job):
    """one of the crew's gives (engine/crew.py Gives), of this video as it is now -> text, pictures or both; '' when there is nothing yet"""
    if name in SEEN: return SEEN[name](job) if job.run.maker.spec is None else ""
    if name == "workspace_list": import workspace, footage; return workspace.told(footage.of_run(job.run))
    m = job.run.maker
    if m.spec is not None and not m.spec.get("hooks"): return ""
    b = bench(job)
    if not hasattr(b.gives, name): raise Broke(f"the app cannot give '{name}'", True)
    if name in ("lines", "words", "files", "slots", "audio", "sheet", "measure", "sticker_choices") and not (b.show and b.plan()): return ""
    if name == "sheet":
        with b.turn, safe.heavy("pictures of the shots", sort="stills"): return b.gives.sheet(None)
    return getattr(b.gives, name)(None)
def earlier(job, g, c):
    q = job.run.Q[g]; return job.run.maker.log(job.run, job.agent["id"]) if q["kind"] == "log" else c["text"]

# ---------- what code finds in an answer ----------
CHECKS = {}
TRIM, MERGE = {}, {}                                                          # beside a check of the same name, for an agent whose work is in pieces and who is asked for a few of them again. TRIM: fn(job) -> {resource id: only what these pieces need}, or None (then it gets everything, as before). MERGE: fn(job, out) -> out, its few pieces put back among the others
def around(job, table, *a):
    m = job.run.maker; c = job.step.get("check")
    if m.spec is not None and not m.spec.get("hooks"): return None
    for h in [c] if isinstance(c, str) else c or []:
        if h in table: return table[h](job, *a)
def finished(run):
    """a video is finished: its film lies in Finished, and what its shots built goes onto the project's shelf"""
    try: hand_over(run)
    except Exception as e: print("flow: the finished video", repr(e), flush=True)
    if any("ms_anim" in str(s.get("check") or "") for a in run.skill["agents"] for s in a["steps"]):
        import shot_shelf
        try: shot_shelf.harvest(run)
        except Exception as e: print("flow: shelf", repr(e), flush=True)
def hand_over(run):
    """the film a workflow made as a file (in this video's own folder: a footage it only passes on is none), under the video's title in Finished. The one nobody in the workflow works on any further; a film that is another one than last time gets a number, nothing is written over.
    (A video with a timeline gets its file at Export: the same folder.)"""
    import footage, flow; read = {x for a in run.skill["agents"] for s in a["steps"] for x in [*(a.get("reads") or []), *(s.get("reads") or [])]}; L = []
    for i, q in run.Q.items():
        r = run.R.get(i) or {}
        if run.loose(i) or not r.get("v"): continue
        for f in (run.load_content(i, r["v"]) or {}).get("files") or []:
            if f.rsplit(".", 1)[-1].lower() in flow.CLIPS and os.path.isfile(f) and safe.inside(f, run.folder): L.append((q["kind"] != "change" and not q.get("holds"), i not in read, q["kind"] == "video", os.path.getmtime(f), f))      # a change, or the cut in the Assignments, is the video on its way (engine/seats.py), never the finished one
    if not L: return ""
    f = max(L)[-1]; d = os.path.join(run.folder, places.FINISHED); stem = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", title_of(run)).strip(" .")[:100] or os.path.basename(run.folder); ext = os.path.splitext(f)[1].lower(); to, n = os.path.join(d, stem + ext), 2; had = [os.path.join(d, x) for x in os.listdir(d)] if os.path.isdir(d) else []
    if any(os.path.isfile(x) and os.path.getsize(x) == os.path.getsize(f) and footage.print_of(x) == footage.print_of(f) for x in had): return ""
    while os.path.exists(to): to = os.path.join(d, f"{stem} {n}{ext}"); n += 1
    footage.lay(f, to, link=False); return to
def shelf_told(job):
    """to who films the shots: the things earlier videos of the project built already (engine/shot_shelf.py)"""
    if job.step.get("check") != "ms_anim" or job.run.maker.spec is not None: return []
    import shot_shelf; t = shot_shelf.told(job.run.d.get("skill") or ""); return ["THINGS THAT ARE BUILT ALREADY. Call them like your own helpers, without writing them again (at = the middle of their underside, s first, f = the picture's number; give every one its own name where it takes one). Use one whenever the plan needs that thing: so it looks the same in every video\n" + t] if t else []
def trimmed(job): return around(job, TRIM) if job.mode in ("adjust", "note", "request") else None
def merged(job, out): return (around(job, MERGE, out) or out) if out else out
FINISH = {}                                                                   # beside a check of the same name: code's last hand on an answer (the numbers of a change log, engine/flow_tools_short.py): fn(job, out) -> out
def check_hook(i):
    def f(fn): return _put("CHECKS", i, fn)
    return f
def check(job, out):
    """-> what is wrong with it, in plain words"""
    m = job.run.maker
    if m.spec is not None and not m.spec.get("hooks"): return []
    c = job.step.get("check"); L = [c] if isinstance(c, str) else c or []; res = []
    for h in L:
        try: fn = found("CHECKS", h, job.run); res += fn(job, out) if fn else []
        except Exception as e: print("flow: check", h, repr(e), flush=True)
    return res
def one_of(job, out, g): return out.get(g) if g in out else latest(job.run, g)
@check_hook("script_lists")
def script_lists(job, out):
    """the cuts, the real events and the side footage against the notes of the game (engine/script_check.py)"""
    import script_check as SC
    if not {"cutouts", "side_ask"} & set(out): return []
    run = job.run; t = "\n\n".join(x for x in (latest(run, "script"), one_of(job, out, "cutouts"), one_of(job, out, "side_ask")) if x); st = state_file(run, os.path.join(run.folder, "Made", "bench")); rec = (run.d.get("game") or {}).get("recording")
    if not st: return []
    return [f"{x['at']}: {x['problem']} What to do: {x.get('fix', 'your choice')}" for x in SC.check(t, st, rec if rec and os.path.isfile(rec) else None)["issues"] if not str(x["at"]).startswith(("part", "script"))]
@check_hook("voice_words")
def voice_words(job, out):
    """every spoken word of the approved script is in the voice file, once, in order, and nothing else"""
    import voice as V, script_check as SC
    if "voice_ins" not in out: return []
    P = SC.parse(latest(job.run, "script"))["parts"]; words = re.sub(r"[*_`]+", "", " ".join(p["text"] for p in P)); bad = V.check_words(words, V.parse(out["voice_ins"])) if words else []; return ["voice_ins, against the approved script: " + x for x in bad[:12]]
@check_hook("slots")
def slots(job, out):
    import crew_slots as CS
    if "assign" not in out: return []
    S, bad = CS.read_slots(out["assign"]); return (["fewer than 3 usable slots were found"] if len(S) < 3 else []) + bad[:12]
def finishing(job, out):
    """the last hand of code on an answer: a voice file always carries the narrator's character line, word for word as the skill holds it"""
    run = job.run; c = job.step.get("check"); m = run.maker
    if out and (m.spec is None or m.spec.get("hooks")):
        for h in [c] if isinstance(c, str) else c or []:
            if h in FINISH: out = FINISH[h](job, out)
    for g in list(out):
        if not any(a["tool"] == "voice_maker" and g in FS.all_reads(a) for a in run.skill["agents"]): continue
        who = fixed_character(run); t = out[g]; head = re.split(r"^##\s+\d+", t, maxsplit=1, flags=re.M)[0]
        if not who or not re.search(r"^##\s+\d+", t, re.M): continue
        if CHARACTER.search(head): out[g] = t if job.mode else CHARACTER.sub(lambda m: "Character: " + who, t, count=1)
        else: out[g] = re.sub(r"^(?=##\s+\d+)", lambda m: "Character: " + who + "\n\n", t, count=1, flags=re.M)
    return out

# ---------- how the owner reads a resource ----------
VIEWS = {"spoken": workflow.spoken_only, "slots": readable_slots}
def view(run, rid, c):
    q = run.Q.get(rid) or {}; f = VIEWS.get(q.get("view"))
    try: return f(c["text"]) if f and c["text"] else c["text"]
    except Exception as e: print("flow: view", repr(e), flush=True); return c["text"]

# ---------- the eyes of a crew: a clip as pictures ----------
def pictures(files, job, most=10):
    """one frame a second (fewer for a long clip), nine to a picture, each with its second in yellow -> [JPEG]"""
    from PIL import Image, ImageDraw, ImageFont
    out = []
    for f in files:
        if not f.lower().endswith(CLIPS):
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")): b = io.BytesIO(); im = Image.open(f).convert("RGB"); im.thumbnail((1400, 1400)); im.save(b, "JPEG", quality=85); out.append(b.getvalue())
            continue
        long = float(programs.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], 60, "reading a clip", job).stdout or 0); step = max(1.0, long / (most * 9)); d = safe.tmpdir("clip_")
        try:
            with safe.heavy("frames of a clip", job, sort="cut"): programs.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", f, "-vf", f"fps=1/{step:.4f},scale=640:-2", "-q:v", "4", os.path.join(d, "%04d.jpg")], 900, "reading a clip", job).check_returncode()
            F = sorted(glob.glob(os.path.join(d, "*.jpg")))
            for k in range(0, len(F), 9):
                job.check(); ims = [Image.open(x).convert("RGB") for x in F[k:k + 9]]; w, h = ims[0].size; page = Image.new("RGB", (3 * w, math.ceil(len(ims) / 3) * h)); dr = ImageDraw.Draw(page); font = ImageFont.truetype("arialbd.ttf", 26)
                for n, im in enumerate(ims): x, y = n % 3 * w, n // 3 * h; page.paste(im, (x, y)); dr.text((x + 6, y + 4), f"{(k + n) * step:.1f} s", font=font, fill=(255, 230, 0), stroke_width=3, stroke_fill=(0, 0, 0))
                b = io.BytesIO(); page.thumbnail((1568, 1568)); page.save(b, "JPEG", quality=82); out.append(b.getvalue())
        finally: shutil.rmtree(d, ignore_errors=True)
    return out
def seen_words(files):
    """the words on screen in the clips, read by code: free"""
    import find, script_check; out = []
    for f in files:
        if not f.lower().endswith(CLIPS): continue
        try:
            with safe.heavy("reading a clip", sort="stills"): T = find.texts(f, 0, min(600.0, script_check.length(f) or 60.0), 1.0)
            out.append(f"WORDS ON SCREEN IN {os.path.basename(f)} (read by code)\n" + ("\n".join(f"{x.get('first', x.get('at'))}-{x.get('last', '')} s: {str(x.get('text') or x.get('words'))[:120]}" for x in T[:60]) or "none"))
        except Exception as e: print("flow: words of a clip", repr(e), flush=True)
    return "\n\n".join(out)
import flow_tools_talk                                                        # the tools of a cut from one long talk: they add themselves to TOOLS and CHECKS
import flow_tools_mc                                                          # the tools of a video filmed in Minecraft (research/minecraft film/app run)
import flow_tools_short                                                       # a Minecraft short split by role: change logs between the agents, voice, effects, subtitles, the cut, the reviewer's moments (research/inside the app/user)
import flow_tools_studio                                                      # a talking video without the person: clay things and words on light pages, his place left free (research/inside the app/style)
import flow_tools_map                                                         # the tools of a story told on a map (research/kinds by skill/map story/app run)
import flow_tools_words                                                       # the tools of a "words on screen" short (research/kinds by skill/words on screen/app run)
import flow_tools_data                                                        # the tools of a data story: charts drawn by code, a narrator (research/kinds by skill/data story/app run)
import flow_tools_explainer                                                   # the tools of a 2D explainer animation: pictures drawn by code, a narrator (research/kinds by skill/animation 2d/app run)
import flow_tools_part                                                        # two parts for any finished film: the words that take a few places, and the sound (request, then the owner's own files) (research/kinds by skill/words as a part/app run)
import flow_tools_tutorial                                                    # the tools of a screen tutorial: a real page filmed by code (research/kinds by skill/screen tutorial/app run)
import flow_tools_raw                                                         # the tools of "raw footage in, a finished short out": seeing, cutting, moves, things laid in, looks, the check (research/raw to short/kit)
import flow_tools_day                                                          # a day in pieces: one edit in the person's own look, the lower part that grows, the short beside the original (research/raw to short/day in pieces)
import flow_tools_pack                                                         # the pack: cuts and subtitles only, and the reading of the script every workflow of this line may use (research/raw to short/pack)
import flow_tools_fault                                                       # finding a fault: silences measured, the magnifier, numbered attempts, the persons' own letters (research/raw to short/fault)
import flow_tools_steps                                                       # steps to a result: where the hands finish a step, the plan of its cut (research/raw to short/steps)
import flow_tools_watch                                                       # just watch, and do as my body does: footage in which hardly anybody speaks (research/raw to short/watch)
import flow_tools_explains                                                    # one person explains: what the picture lacks is drawn, where the person's own videos put it (research/raw to short/explains)
import flow_tools_resources                                                   # the app's own resource database: an agent asks in plain words, gets cards; what it chooses is laid into the video with its rights (resources/README.md)
import flow_tools_workspace                                                   # the list to find things by, for agents: footage and materials by their names (engine/workspace.py)
import flow_tools_night                                                       # words on screen with Haiku workers, run inside the app (research/night of roles/in the app)
import flow_tools_layered                                                     # the general tools of a film made of layers: every workflow made from a finished video stands on them (engine/layered.py)
import flow_tools_seats                                                       # the tools of a workflow split by kind of work: Allocator, effects, animation, subtitles, stickers (engine/seats.py)
import flow_tools_together                                                     # the changes of all agents put together into one video by code (engine/together.py), so that no agent needs another one's video
