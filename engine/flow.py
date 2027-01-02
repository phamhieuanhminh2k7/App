# The run of ONE video through a skill of format 2 (engine/flow_skill.py): any workflow the builder can draw. This file is only the rules of
# a run; what an agent or a tool really does is engine/flow_work.py and engine/flow_tools.py (a "maker": it gets a Job, it gives back contents).
#   a step starts when all it reads is ready; several run at once; a note goes to the step that made the thing and its new version waits for the
#   owner, always; on his yes everything finished after it adjusts, without asking; a reviewer sends work back by itself (never what he
#   approved after his own note: that stands, and the reviewer tells him); a step that breaks is
#   tried once more, then it stops with a plain reason and "go on" starts it again. Nothing asks before it spends credits.
#   an agent may stop to ask: for one more thing, or for another way, of the maker of what it reads (a request), or the owner (a question; with a
#   guess it goes on and is told later). Only the asker waits. What a step usually costs is known from the videos before (engine/flow_learn.py): above
#   it he is warned, at the ceiling the work pauses at the next place where it can.
#   a step that is stopped or breaks leaves its half-done edits in the video (they are paid, others may have built on them) and is told exactly which
#   when it starts again (S[k]["half"], engine/flow_work.py). What was spent and each finished piece of a crew is kept at once, not only at the end.
# Kept in the video's own folder: flow.json (the state) and Made/<resource>/v<n>.json (every version of every resource).
import contextlib, copy, os, re, sys, json, shutil, time, uuid, threading
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import places, safe, structure, credits as C, flow_skill as FS
ROUNDS = 2                                                                    # how often ONE reviewer may send ONE thing back by itself. Counted anew when the owner writes a note on that thing (what he then approves is not sent back at all), or when the run has finished
SAYS = 300
class Stopped(RuntimeError): pass
class Broke(RuntimeError):
    """a step that cannot go on, in plain words. final: trying again at once would not help (a daily limit)"""
    def __init__(self, why, final=False): super().__init__(why); self.final = final
class Refused(ValueError): pass
class Paused(RuntimeError): """the ceiling is reached: the work stops at this place and keeps what it has"""
# AN AGENT THAT WORKS ONLY WHEN THE LEADER NAMES IT (its skill says named_in: the resource that holds the leader's plan, one it reads).
# The plan, as the engine reads it without a model, is a table: one line for each moment and agent.
#     | moment | agent | lines |
#     | 3      | reader | the key word is "leaks" |
# The outer bars may be left out; a line of ---- and the heading line are passed over; further bars belong to the lines. moment: any short name
# ("3" and "Moment 3" are one). agent: its name or its id. Several rows of one moment and agent are one. A row with no lines (or "none") names nobody.
# Not named: it is not called, its things say "not needed" (so who reads them does not wait), it shows as "not used". Named: engine/flow_work.py
# calls it once for each moment, side by side, with only that moment's lines.
def plan_rows(text):
    """-> [(moment, agent, lines)], or None when there is no such table in the text at all"""
    out, found = [], False
    for l in str(text or "").splitlines():
        l = l.strip()
        if l.count("|") < 2: continue
        C = [c.strip() for c in l.removeprefix("|").removesuffix("|").split("|", 2)] + [""]
        if len(C) < 3 or all(not c.strip("-: ") for c in C): continue
        found = True
        if C[0].lower() == "moment" or C[2].strip(" .-|").lower() in ("", "none"): continue
        out.append((re.sub(r"(?i)^moment[ :]*", "", C[0]), C[1], C[2].strip()))
    return out if found or is_none(text) else None                              # "none" is a plan that names nobody
def plain_agent(t): return re.sub(r"[^a-z0-9]", "", str(t).lower())
def moments_for(rows, a):
    """-> {moment: [lines]} of the rows that name this agent, in the order of the plan"""
    out, me = {}, {plain_agent(a["id"]), plain_agent(a["name"])}
    for m, who, line in rows or []:
        if plain_agent(who) in me: out.setdefault(m, []).append(line)
    return out
REACH = {"video": "", "when": "when", "fits": "option", "always": "always"}    # how far his note reaches -> the reach of the rule it becomes
UPDATES = structure.UPDATE + ".0"                                             # the step of the box Update
QUESTIONS = 2                                                                 # what one step may ask him, counted like the requests
def pure(old, new):
    """is the new version only more of the same? Every line that was there is still there, word for word and in its order"""
    if not old or old.get("none") or new.get("none"): return False
    L = iter([l.strip() for l in new["text"].splitlines()]); return all(any(x == y for y in L) for x in (l.strip() for l in old["text"].splitlines()) if x) and set(old.get("files") or []) <= set(new.get("files") or [])
def clock(t): t = float(t); return f"{int(t // 60)}:{int(t % 60):02d}"

def content(text="", files=(), data=None, none=False, unused=False):
    """what one version of a resource holds. unused: nothing, because the leader's plan did not name who makes it"""
    return {"text": str(text or ""), "files": [str(f).replace("\\", "/") for f in files], **({"data": data} if data is not None else {}), **({"none": True} if none or unused else {}), **({"unused": True} if unused else {})}
def is_none(text):
    """a list that asks for nothing: it says "none" or "nothing" and no line asks for a thing. Headings, a setting like "- colour: Rose", and plain words after a bare "none" ask for nothing"""
    L = [(l.strip(), re.sub(r"^[\s>*•-]+", "", l).strip()) for l in str(text or "").splitlines()]; L = [(raw, l) for raw, l in L if l and not raw.startswith("#")]
    if not L: return True
    no = [k for k, (_, l) in enumerate(L) if re.match(r"(none|nothing)\b", l, re.I)]; bare = [k for k in no if re.fullmatch(r"(none|nothing)\W*", L[k][1], re.I)]
    asks = lambda k: k not in no and not re.fullmatch(r"[\w ]{1,20}: *[^\s\"]+( [^\s\"]+)?", L[k][1]) and not (bare and k > bare[0] and not re.match(r"[>*•-]|\d+[.)]", L[k][0]) and '"' not in L[k][1])
    return bool(no) and not any(asks(k) for k in range(len(L)))
def more(a, b):
    """what was asked of a step while it worked is added to what it was working on: nothing of it is lost"""
    out = dict(a or {})
    for k, v in (b or {}).items(): out[k] = (out.get(k) or []) + [x for x in v if x not in (out.get(k) or [])] if isinstance(v, list) else v
    return out

PICTURES, CLIPS, SOUNDS = ("png", "jpg", "jpeg", "webp", "gif", "bmp"), ("mp4", "mkv", "mov", "webm", "avi", "m4v"), ("mp3", "wav", "m4a", "ogg", "flac", "aac", "opus")
def fits(kind, f):
    """can this file be what the resource is? A video may also be shown by pictures; a sound may lie in a video"""
    e = f.rsplit(".", 1)[-1].lower(); return kind not in ("video", "sound") or e in CLIPS or e in (PICTURES if kind == "video" else SOUNDS)

def own_words(q):
    """of the things a reviewer gives: is this its own work (a checked script, the chosen takes), or only the place of its remarks (a review)?"""
    return q["kind"] in ("text", "list") and not re.search(r"(?<![a-z])(review|remark|verdict|judg|fault|finding|critique)", f"{q['name']} {q['id']}", re.I)
class Job:
    """one step at work: everything a maker needs, and how it tells how far it is"""
    def __init__(self, run, a, n, mode, used, pend, attempt):
        self.run, self.agent, self.n, self.mode, self.used, self.attempt = run, a, n, mode, used, attempt; self.id = uuid.uuid4().hex[:8]; self.key = f"{a['id']}.{n}"; self.step = a["steps"][n]; self.halt = threading.Event(); self.procs = []; self.flying, self.landing = set(), set()      # flying: its paid pieces at work now. landing: those that were when he said Go on
        self.notes, self.problems, self.again, self.missing, self.before = pend.get("notes") or [], pend.get("problems") or [], bool(pend.get("again")), pend.get("missing") or [], pend.get("before") or {}; self.left = pend.get("left") or []; self.t0 = time.time()
        self.requests, self.answers, self.decided, self.follow, self.draft = pend.get("requests") or [], pend.get("answers") or [], pend.get("decided") or [], pend.get("follow") or [], pend.get("draft") or ""; self.sent = bool(pend.get("sent") or pend.get("problems")); self.leave, self.resume = bool(pend.get("leave")), bool(pend.get("resume") or pend.get("answers"))
        self.reads = FS.reads_of(a, n); own = {g for m in a["steps"][:n] for g in m["gives"]}; self.may_ask = [x for x in used if x not in own and used[x]]      # what it may turn to the maker of
        self.passes = bool(a["finds"]) and mode == "note" and not any(x["on"] in run.Q and own_words(run.Q[x["on"]]) for x in self.notes)      # a note on a reviewer's remarks is about somebody else's work; on what it writes itself it is for the reviewer
        shut = self.passes or self.leave or run.d.get("testing"); self.asks_left, self.questions_left = (0, 0) if shut else run.asks_left(self.key)
        self.gives = run.gives(self.key); self.targets = [x for x in dict.fromkeys(x["on"] for x in self.notes) if x in self.gives]
    def earlier(self, rid):
        """what this step gave before -> content or None (also when a reviewer had only sent work back and its own is still to come)"""
        r = self.run.R.get(rid); c = self.run.load_content(rid, r["v"]) if r and r["v"] else None; return None if c and (c.get("data") or {}).get("waiting") else c
    def read(self, rid): return self.run.load_content(rid, self.used.get(rid) or 0) or content(none=True)
    def was(self, rid):
        """what it read the time before, when that changed since -> content or None"""
        v = self.before.get(rid); return self.run.load_content(rid, v) if v and v != self.used.get(rid) else None
    def tell(self, now=None, progress=None):
        self.check(); s = self.run.S.get(self.key)
        if not s or s.get("job") != self.id: raise Stopped("stopped")
        if now is not None: s["now"] = str(now)[:200]
        if progress is not None: s["progress"] = round(max(0.0, min(1.0, float(progress))), 3)
        self.run.tell()
    def split(self, by):
        """what each model cost in this step, when more than one worked in it: an agent and its helpers -> kept as credits"""
        with self.run.lock:
            s = self.run.S.get(self.key)
            if s is not None: M = s.setdefault("models", {}); [M.__setitem__(m, round(M.get(m, 0) + C.credits(d, m), 2)) for m, d in by.items() if d]
    def spend(self, dollars, by=None):
        """at once, so what a step cost is right also when it breaks"""
        with self.run.lock:
            s = self.run.S.get(self.key)
            if s is not None and dollars: s["credits"] = round(s["credits"] + C.credits(dollars, by or self.agent["model"] or "default"), 2); self.run.dear(self.key); self.run.save_soon()
        self.run.tell()
    def check(self):
        if self.halt.is_set(): raise Stopped("stopped")
    def waits(self, line):
        """it stands in the line for heavy work (safe.heavy): whom it waits for; None = its turn has come"""
        s = self.run.S.get(self.key) or {}
        if line and not hasattr(self, "was_at"): self.was_at = s.get("now") or ""
        self.tell(line if line else self.__dict__.pop("was_at", ""))
    def landed(self, piece):
        with self.run.lock: self.flying.discard(piece); self.landing.discard(piece)
    def room(self, dollars=0, by=None, piece=None):
        """piece: its name, when several are at work side by side; landed(piece) when it is done.
        Asked before the next paid piece (another helper of a crew, an order of a tool): at the ceiling the work stops here. dollars: what the piece will cost, when that is known"""
        self.check(); run = self.run
        with run.lock:
            if dollars: run.dear(self.key, C.credits(dollars, by or "default"))
            h = run.r["hold"]
            if h and (h["why"] == "video" or h["step"] == self.key): raise Paused("the ceiling is reached")
            if piece is not None: self.flying.add(piece)

class FlowRun:
    def __init__(self, folder, maker, tell=lambda o: None, name=None, start=None):
        """folder: the video's own. maker(job) -> {resource id: content, "issues": [...], "said": text}. tell(event)"""
        self.folder, self.maker, self.out = os.path.abspath(folder), maker, tell; self.name = name or "projects/" + os.path.basename(self.folder); self.lock = threading.RLock(); self.jobs = {}; self.helpers = {}; self.sent = 0.0; self.later = None; self.closed = []; self.kept, self.keeping, self.ending = 0.0, None, set()      # ending: jobs that were stopped and whose thread has not ended yet. closed: what to call when the run rests
        # usual: what the steps usually cost (None: to be read again); finished: what to call when the video is finished
        d = start or safe.read_json(self.file(), {}) or {}; self.d = d; at = places.project_of(self.folder); d.update({"skill": at} if at else {})      # it belongs to the project it lies in
        if maker is not None: maker.project = lambda: self.d.get("skill") or ""
        self.numbers, self.usual, self.finished = dict(FS.NUMBERS), None, []; self.d.setdefault("materials", []); r = d.setdefault("run", {}); self.r = r
        if "requests" not in r and (r.get("ended") or r.get("state") == "finished"): r["before"] = True      # finished before the app could learn: it is counted, and learnt from only when he asks
        for k, v in (("state", "new"), ("resources", {}), ("steps", {}), ("notes", []), ("backs", []), ("says", []), ("sent", {}), ("mending", {}), ("asleep", []), ("parked", None), ("word", ""), ("off", []), ("hold", None), ("requests", []), ("questions", []), ("used", {}), ("looked", {}), ("went_back", [])): r.setdefault(k, v)
        r.pop("rounds", None); r["ended"] = bool(r.get("ended") or r["state"] == "finished")      # ended: it was finished once, so what the skill gets later sleeps in it
        self.R, self.S = r["resources"], r["steps"]; self.skill = None; self.stamp = None; self.wrong = ""
        for x in r["notes"]:                                                   # a video from before this was kept: a note that is done and closed had his yes
            if x.get("done") and not x.get("open") and "yes" not in x:
                x["yes"] = True
                if x["on"] in self.R: self.R[x["on"]]["stands"] = True
        if any(s["state"] == "working" for s in self.S.values()):              # the app was closed in the middle of paid work: it does not start again by itself
            for k, s in self.S.items():
                if s["state"] == "working": s["t0"] = None; self.put_back(k)
            if r["state"] == "running":
                r["state"] = "stopped"; at = os.path.getmtime(self.file()) if os.path.isfile(self.file()) else time.time(); r["halted"] = {"at": round(at, 2), "why": "The app on the PC was closed in the middle of the work."}
        self.refresh()
    # ---------- the file, and the skill as it is now ----------
    def file(self): return os.path.join(self.folder, "flow.json")
    def save(self):
        with self.lock:
            if getattr(self, "let_go", False): return                          # another one holds this video now (its files may lie elsewhere meanwhile): a late timer of this one writes nothing
            if os.path.isdir(self.folder) and not self.d.get("old"): safe.write_json(self.file(), self.d); self.kept = time.time()
    def save_soon(self, now=False):
        """in the middle of a step: what was spent or made is in the file within three seconds (now: at once), so a crash loses nothing that was paid. A disk that is full does not end the work"""
        with self.lock:
            left = 0 if now else 3 - (time.time() - self.kept)
            if left > 0:
                if not self.keeping: self.keeping = threading.Timer(left, self.save_soon, (True,)); self.keeping.daemon = True; self.keeping.start()
                return
            c, self.keeping = self.keeping, None; c and c.cancel()
            try: self.save()
            except OSError as e: print("flow: save", repr(e), flush=True)
    def content_file(self, rid, v): return os.path.join(self.folder, "Made", rid, f"v{v}.json")
    def load_content(self, rid, v): return safe.read_json(self.content_file(rid, v)) if v else None
    def store(self, rid, c):
        r = self.R[rid]; r["v"] += 1; r["at"] = round(time.time(), 2); safe.write_json(self.content_file(rid, r["v"]), c); return r["v"]
    def refresh(self):
        """the skill may be changed while a video runs: new boxes come in empty, what is gone is forgotten, the state of the rest stays"""
        with self.lock:
            try:
                f = FS.path(self.d.get("skill") or ""); st = (f, os.stat(f).st_mtime_ns, self.d.get("branch"))
                if st == self.stamp: return
                d = FS.read(self.d["skill"]); o = FS.on(d, self.d.get("branch")); self.numbers, self.usual = FS.numbers(d), None; self.wrong = "" if d["trusted"] else FS.not_run(d); self.stamp = st
            except (OSError, FS.SkillError) as e:
                self.wrong = str(e); self.skill = self.skill or {"resources": [], "agents": []}; return
            self.skill = o; self.A = {a["id"]: a for a in o["agents"]}; self.Q = {r["id"]: r for r in o["resources"]}; self.maker_of = {g: (a["id"], n) for a in o["agents"] for n, s in enumerate(a["steps"]) for g in s["gives"]}
            Z = self.r["asleep"]; new_a = []                                   # in a video that was finished, what the skill got since sleeps: "run again from here" on it, or giving it, wakes it
            for i in self.Q:
                if i not in self.R:
                    self.R[i] = {"state": "empty", "v": 0, "notes": []}
                    if self.r["ended"]: Z.append(i)
            for i in [i for i in self.R if i not in self.Q]: del self.R[i]
            keys = [f"{a['id']}.{n}" for a in o["agents"] for n in range(len(a["steps"]))]
            for k in keys:                                                     # a helper is never begun by the run and never waited for: whoever needs it calls it (called)
                if self.quiet(k) and (self.S.get(k) or {}).get("state") not in ("working", "done", *(["failed"] if k == UPDATES else [])): s = self.S.setdefault(k, {"mode": "", "progress": 0, "credits": 0, "seconds": 0}); [s.pop(x, None) for x in ("pend", "prev", "waits", "held")]; s.update(state="done", now="", error="", job=None, t0=None, **({} if s.get("ran") else {"unused": True}))
            for k in keys:
                if k not in self.S:
                    self.S[k] = {"state": "todo", "mode": "", "now": "", "progress": 0, "credits": 0, "seconds": 0, "error": ""}
                    if self.r["ended"]: Z.append(k); new_a.append(self.split(k)[0]["name"])
            for k in [k for k in self.S if k not in keys]: self.halt_job(k); del self.S[k]
            Z[:] = [i for i in dict.fromkeys(Z) if i in self.Q or i in keys]; self.N = {k: [x for x in FS.needs(o, *self.split(k)) if x not in Z or k in Z] for k in keys}
            for k in keys:                                                     # a line drawn after the step was done: it is asked for what is missing
                s, new = self.S[k], [g for g in self.gives(k) if not self.R[g]["v"]] if not self.quiet(k) else []
                if s["state"] == "done" and new: s["state"] = "check"; s.setdefault("pend", {})["missing"] = new
            for x in self.r["questions"]:
                if x["step"] not in keys and x["state"] in ("open", "guess"): x["state"] = "dropped"; self.answered("question", x["id"])
            for x in self.r["requests"]:                                       # who asked, or who was asked, is gone
                if x["state"] == "open" and (x["step"] not in keys or x["on"] not in self.Q or (x["to"] not in keys if x["to"] != "you" else not self.loose(x["on"]))): self.close(x, "no", "it is not in the workflow any more")
            if new_a: self.say("Video", f"The skill has grown since this video was finished: {', '.join(dict.fromkeys(new_a))}. This video stays as it is. To have it here too, run that agent again from here."); self.save()
    def quiet(self, key): a = self.split(key)[0]; return bool(a.get("helps") or a.get("rests") or a["id"] == structure.UPDATE and a["kind"] == "tool")      # the box Update works when the video is finished (up_to_date). the run never begins it: a helper is called by others; a seat that rests waits for a model that is not there yet
    def step(self, key): i, n = key.rsplit(".", 1); return self.A[i]["steps"][int(n)]
    def split(self, key): i, n = key.rsplit(".", 1); return self.A[i], int(n)
    def needs(self, key): return self.N[key]
    def gives(self, key): return [g for g in self.step(key)["gives"] if g not in self.r["asleep"] and g in self.R]
    def rouse(self, agent):
        """an agent that sleeps in a finished video joins in, with what it needs"""
        Z, todo, seen = self.r["asleep"], [agent], set()
        while todo:
            i = todo.pop()
            if i in seen: continue
            seen.add(i); a = self.A[i]
            for n, s in enumerate(a["steps"]):
                for x in [f"{i}.{n}", *s["gives"], *FS.needs(self.skill, a, n)]:
                    if x in Z:
                        Z.remove(x)
                        if x in self.maker_of: todo.append(self.maker_of[x][0])
        self.stamp = None; self.refresh()
        for k in self.downstream([g for i in seen for s in self.A[i]["steps"] for g in s["gives"]]): self.S[k]["state"] == "done" and self.recheck(k)
    def hears(self, key, faults=False):
        """can words change what this step gives? A model reads them; code does not, unless it is written to (its "notes", for the owner's notes only)"""
        f = getattr(self.maker, "hears", None); return f(*self.split(key), self.Q, faults) if f else True
    def order(self): return [f"{a['id']}.{n}" for a in sorted(self.skill["agents"], key=lambda a: (a["x"], a["y"])) for n in range(len(a["steps"]))]
    def title(self): return str((safe.read_json(os.path.join(self.folder, "project.json"), {}) or {}).get("title") or os.path.basename(self.folder))
    def stops(self, g): return self.Q[g]["gate"] and g not in self.r["off"]      # a stop that has switched itself off is none in this video
    def moved(self, x, v):
        """is it another version than v for who read v? What was only added to it does not count"""
        r = self.R[x]; plus = r.get("plus") or (); return v is None or r["v"] != v and any(n not in plus for n in range(v + 1, r["v"] + 1))
    def loose(self, rid): return rid not in self.maker_of                      # nobody makes it: the owner gives it
    # ---------- telling ----------
    def view(self):
        with self.lock:
            E, whole = self.usually(); pick = lambda x, *K: {k: x[k] for k in K}
            return json.loads(json.dumps({"state": "finished" if self.d.get("old") else self.r["state"], "credits": round(sum(s["credits"] for s in self.S.values())), "parked": self.r["parked"], "word": self.r["word"], "off": self.r["off"], "expected": whole, "hold": self.held(),
                    "requests": [pick(x, "id", "step", "on", "to", "kind", "text", "offer", "state", "answer", "v", "at") for x in self.r["requests"]], "questions": [pick(x, "id", "step", "name", "text", "choices", "guess", "state", "answer", "at") for x in self.r["questions"]], "resources": {i: {"state": r["state"], "v": r["v"], "at": r.get("at") or 0, "notes": r["notes"]} for i, r in self.R.items()},
                    "steps": {k: {**{x: s[x] for x in ("state", "mode", "now", "progress", "error")}, **{x: s[x] for x in ("said", "refused", "plan", "unused", "models", "program") if s.get(x)}, **({"due": self.not_yet(), "off": self.off()} if k == UPDATES else {}), "credits": round(s["credits"]), "seconds": round(s["seconds"] + (time.time() - s["t0"] if s["state"] == "working" and s.get("t0") else 0)), "waits": s.get("waits"), "over": s.get("over") or "", "expected": E.get(k)} for k, s in self.S.items()},
                    "notes": [{"reach": "video", "when": "", **{k: v for k, v in x.items() if k not in ("reason", "from", "yes")}} for x in self.r["notes"]], "back": (self.r["backs"] or [None])[0], "says": [{k: x.get(k) for k in ("id", "who", "text", "ask", "done", "at")} for x in self.r["says"]], **({"wrong": self.wrong} if self.wrong else {})}))
    def tell(self, now=False):
        """at most about three times a second; the last state always goes out"""
        with self.lock:
            left = 0.35 - (time.time() - self.sent)
            if not now and left > 0:
                if not self.later: self.later = threading.Timer(left, self.tell, (True,)); self.later.daemon = True; self.later.start()
                return
            self.sent = time.time(); self.later = None; v = self.view()
        self.out({"type": "flow", "video": self.name, "run": v})
    def say(self, who, text, ask=None, **more):
        """more, for the phone (engine/phone_app.py): to = the agent a line belongs to, note = the owner's note it is, news = credits | finished | stuck | told"""
        x = {"id": uuid.uuid4().hex[:8], "who": who, "text": str(text)[:6000], "ask": ask, "done": ask is None, "at": round(time.time(), 2), **more}; self.r["says"].append(x); del self.r["says"][:-SAYS]; return x
    def answered(self, kind, what):
        for x in self.r["says"]:
            if x["ask"] and not x["done"] and x["ask"]["kind"] == kind and what in (x["ask"].get("resource"), x["ask"].get("agent"), x["ask"].get("question")): x["done"] = True
    def changed(self): self.save(); self.tell()
    def status(self):
        """the video's word in the list: new | working | waits | stopped | failed | finished | parked"""
        st = self.r["state"]
        if st != "running": return st
        if any(r["state"] in ("approval", "give") for r in self.R.values()) or self.r["hold"] or any(x["state"] == "open" for x in self.r["questions"]): return "waits"
        if any(s["state"] == "working" for s in self.S.values()): return "working"
        return "failed" if any(s["state"] == "failed" for k, s in self.S.items() if k != UPDATES) else "working"
    def at_work(self): return any(s["state"] == "working" for s in self.S.values())
    # ---------- the graph ----------
    def downstream(self, rids):
        """every step that comes, over any road, after these resources -> [key] in the order of the drawing"""
        seen, todo = set(), list(rids)
        while todo:
            g = todo.pop()
            for q in self.Q.values():
                if q.get("asked_by") == g and self.loose(q["id"]) and self.R[q["id"]]["state"] == "ready" and self.R[q["id"]].get("asked_v") != self.R[g]["v"]: todo.append(q["id"])
            for k in self.S:
                if k not in seen and g in self.needs(k): seen.add(k); todo += self.step(k)["gives"]
        return [k for k in self.order() if k in seen]
    def recheck(self, k, **pend):
        """a finished step looks again: it keeps its work"""
        if self.quiet(k): return
        s = self.S[k]
        if s["state"] == "done": s["state"] = "check"
        if s["state"] == "check":
            for g in self.gives(k):
                r = self.R[g]
                if r["state"] == "ready": r["state"] = "check"
                elif r["state"] == "approval": r.update(state="check", wait=True); self.answered("approve", g)      # not asked while it may still change: it is asked again when it is there
        s["pend"] = more(s.get("pend"), pend)
    # ---------- the owner's hands ----------
    def open(self):
        self.refresh()
        if self.d.get("old"): raise Refused("this video was made before the new workflow: it can be looked at and changed in its chat; for the workflow start a new video")
        if self.wrong: raise Refused(self.wrong)
    def wake(self):
        """anything he does goes on with the run"""
        if self.r["state"] == "new": import flow_learn; self.r["began"] = round(time.time(), 2); self.r["off"] = flow_learn.off_now(self)      # what is switched off is fixed for this video when it starts
        self.r["state"] = "running"; self.r["parked"] = None; self.r.pop("halted", None); self.pump()
    def start(self):
        with self.lock:
            self.open()
            if not self.S: raise Refused("this skill has no agents yet")
            if (L := structure.wrong(self.skill)): raise Refused(structure.told(L))      # whoever built it: a workflow that breaks his structure makes no video
            if self.r["state"] != "finished": self.wake()
    def stop(self, why="You stopped it."):
        """why: kept with the time, for the phone (engine/phone_app.py)"""
        with self.lock:
            if self.r["state"] != "running" and not (self.r["state"] in ("parked", "finished") and self.at_work()): return
            if self.r["state"] == "running": self.r["state"] = "stopped"; self.r["halted"] = {"at": round(time.time(), 2), "why": why}
            for k in list(self.S): self.halt_job(k); self.put_back(k)
            self.changed()
        self.rest()
    def halt_job(self, k):
        j = self.jobs.pop(k, None)
        if j:
            self.ending.add(j); j.halt.set()
            for kill in list(j.procs):
                try: kill()
                except Exception as e: print("flow: stop", repr(e), flush=True)
    def put_back(self, k):
        """a step that did not end stands where it stood before it started"""
        s = self.S[k]
        if s["state"] != "working": return
        if s.get("helps"): return self.helped(k)
        s.update(state=s.pop("prev", "todo"), now="", progress=0, job=None, tries=0, pend=more(s.pop("held", {}), s.get("pend")), seconds=round(s["seconds"] + (time.time() - s["t0"] if s.get("t0") else 0), 1), t0=None); self.gives_back(k)
    # ---------- a helper: an agent that another one calls in the middle of its own work ----------
    @contextlib.contextmanager
    def called(self, aid, job):
        """the agent of this job sends a helper for something -> the helper's own job: what it does and what it costs stand at the helper, Stop ends both. It serves one at a time"""
        k = f"{aid}.0"; line = self.helpers.setdefault(aid, threading.Lock())
        while not line.acquire(timeout=.5): job.check()
        sub = copy.copy(job); sub.id = uuid.uuid4().hex[:8]
        try:
            with self.lock:
                job.check()
                if k not in self.S: raise Broke("the helper it called is not in the workflow any more", True)
                sub.agent, sub.n, sub.key, sub.step, sub.gives = self.A[aid], 0, k, self.step(k), []; s = self.S[k]; s.pop("unused", None); s.update(state="working", helps=job.key, now="", progress=0, error="", t0=time.time(), job=sub.id, ran=True); self.changed()
            yield sub
        finally:
            with self.lock:
                if (self.S.get(k) or {}).get("job") == sub.id: self.helped(k); self.changed()
            line.release()
    def helped(self, k): s = self.S[k]; s.pop("helps", None); s.update(state="done", now="", progress=0, job=None, seconds=round(s["seconds"] + (time.time() - s["t0"] if s.get("t0") else 0), 1), t0=None)
    def look_again(self, agent):
        """something this agent had asked a helper for is different now (another file, or none): it lays it anew and keeps the rest of its work"""
        with self.lock:
            self.open(); k = f"{agent}.0"
            if k not in self.S: raise Refused("there is no such agent in this workflow")
            if k in self.r["asleep"]: self.rouse(agent)
            self.recheck(k, missing=self.gives(k)); [self.recheck(d) for d in self.downstream(self.gives(k)) if d != k and self.S[d]["state"] == "done"]; self.go_on(agent) if self.S[k]["state"] == "failed" else self.wake()
    def gives_back(self, k):
        for r in self.R.values():
            if r.get("by") == k:
                if r["state"] == "making": r["state"] = r.get("was") or "empty"
                r.pop("was", None); r.pop("by", None)
    def rest(self):
        for f in self.closed:
            try: f()
            except Exception as e: print("flow: rest", repr(e), flush=True)
    def give(self, rid, materials, add=None):
        """a material of the video's list for a variable resource; None = go without"""
        with self.lock:
            self.open(); r, q = self.R.get(rid), self.Q.get(rid)
            if not r: raise Refused("there is no such resource in this workflow")
            if not self.loose(rid): raise Refused(f"{q['name']} is made by {self.A[self.maker_of[rid][0]]['name']}: it is not given")
            words = str(materials.get("text") or "").strip() if isinstance(materials, dict) else None; asked = next((x for x in self.r["requests"] if x["id"] == r.get("request") and x["state"] == "open"), None); was = self.load_content(rid, r["v"]) if r["v"] else None
            if add is None and asked: add = asked["kind"] == "more"           # one more thing goes beside what he gave; another one takes its place
            if words is not None:
                if not words or q["kind"] not in ("text", "list"): raise Refused(f"{q['name']} needs {'words' if not words else 'a file'}")
                have = self.load_content(rid, r["v"]) if r["v"] and (q.get("asked_by") or add) and add is not False else None      # what was asked for in the middle comes piece by piece: words are added to what he gave before, like files
                if have and not have.get("none"): r["words"] = (r["words"] + "\n\n" if r.get("words") else "") + words; c = content(have["text"].rstrip() + "\n\n" + words, have["files"], have.get("data"))
                else: r["given"], r["words"] = None, words; c = content(words)
            elif materials is None and asked: r["state"] = "ready"; self.answered("give", rid); self.close(asked, "no", "he has nothing more: what was given before stays"); return self.wake()
            elif materials is None and q.get("asked_by") and r["state"] == "give" and r["v"] and not (self.load_content(rid, r["v"]) or {"none": 1}).get("none"):      # the request grew and he has nothing more: what he gave before stays
                r["state"] = "ready"; r["asked_v"] = self.R[q["asked_by"]]["v"]; self.answered("give", rid); self.say("Video", f"{q['name']} stays as you gave it before."); return self.wake()
            elif materials is None: c = content("(gone without: the owner has none)", none=True); r["given"] = r["words"] = None
            else:
                ids = [materials] if not isinstance(materials, list) else materials; M = {m["id"]: m for m in self.d["materials"]}
                if not ids or any(i not in M for i in ids): raise Refused("this is not in the video's materials")
                wrong = [M[i]["name"] for i in ids if not fits(q["kind"], M[i]["path"])]
                if wrong: raise Refused(f"{q['name']} needs {'a video or a picture' if q['kind'] == 'video' else 'a sound'}: {', '.join(wrong)} is not one")
                join = q.get("asked_by") if add is None else add                    # what was asked for in the middle comes clip by clip; the first recording is one
                if not asked and not q.get("asked_by") and q["kind"] not in ("text", "list") and r["v"] and r.get("given") != ids and any(self.S[k]["state"] in ("done", "check", "working") for k in self.downstream([rid])): raise Refused(f"{q['name']} is used already: start a new video for another one")
                old = [i for i in r.get("given") or [] if i in M] if join else []; ids = list(dict.fromkeys(old + ids)); r["words"] = r.get("words") if join else None
                if r["v"] and r.get("given") == ids and asked: raise Refused(f"{', '.join(M[i]['name'] for i in ids)} is there already: give another one")
                if r["v"] and r.get("given") == ids and r["state"] == "ready": return self.wake() if self.r["state"] != "new" else None
                r["given"] = ids; c = content((r["words"] + "\n\n" if r["words"] else "") + self.given_text(q, [M[i] for i in ids]), [M[i]["path"] for i in ids], {"materials": ids})
            self.store(rid, c); r["state"] = "ready"; r["asked_v"] = self.R[q["asked_by"]]["v"] if q.get("asked_by") else 0; self.answered("give", rid); more_only = bool(asked and asked["kind"] == "more" and pure(was, c))
            if more_only: r.setdefault("plus", []).append(r["v"])
            if asked: self.close(asked, "done", "given", r["v"])
            if rid in self.r["asleep"]:                                       # new in the skill since the video was finished: giving it is asking for it
                self.r["asleep"].remove(rid); self.stamp = None; self.refresh()
                for a in [a["id"] for a in self.skill["agents"] if rid in a["reads"] and f"{a['id']}.0" in self.r["asleep"]]: self.rouse(a)
            for k in [] if more_only else self.downstream([rid]): self.S[k]["state"] == "done" and self.recheck(k)
            if self.r["state"] == "new": self.changed()                       # the first thing given does not start the run: Run does
            else: self.wake()
    def keepable(self, things):
        """what of this video another one of the project may take over as it is -> [steps], [ids]. What belongs together comes together (the voice and its seconds), and what a thing was made from must come too, or its maker would have to work again"""
        self.refresh(); things = [str(x) for x in things]
        for g in things:
            if g not in self.Q: raise Refused(f"there is no {g} in this workflow")
            if g not in self.maker_of: raise Refused(f"{self.Q[g]['name']} is given by the person, not made: give it with words or files")
        K = list(dict.fromkeys(f"{self.maker_of[g][0]}.{self.maker_of[g][1]}" for g in things)); take = [g for k in K for g in self.gives(k)]
        if not take: raise Refused("say what is to be kept, by its id")
        for g in take:
            if not self.R[g]["v"]: raise Refused(f"{self.Q[g]['name']} was not made in that video")
        for k in K:
            for x in self.needs(k):
                if x in self.maker_of and x not in take: raise Refused(f"{', '.join(self.Q[g]['name'] for g in self.gives(k))} was made from {self.Q[x]['name']}: keep that too")
        return K, take
    def keep(self, other, things):
        """a video made again: what another video of this project made (its script, its voice) is taken over, and whoever made it there does not work here. Before the start only"""
        with self.lock:
            if self.r["state"] != "new": raise Refused("this video has begun already: what is kept from another one is said when it is made")
            if other is self or other.d.get("skill") != self.d.get("skill"): raise Refused("only from another video of the same project")
            self.refresh(); K, take = other.keepable(things)
            for g in take:
                v = other.R[g]["v"]; was, now = (os.path.join(r.folder, "Made", g, f"v{n} files") for r, n in ((other, v), (self, 1)))
                if os.path.isdir(was): shutil.copytree(was, now, dirs_exist_ok=True)
                forms = lambda d: [json.dumps(x, ensure_ascii=False)[1:-1] for x in (d, d.replace("\\", "/"))]; t = json.dumps(other.load_content(g, v), ensure_ascii=False)
                for o, n in zip(forms(was), forms(now)): t = t.replace(o, n)
                self.store(g, json.loads(t)); self.R[g]["state"] = "ready"
            for k in K: self.S[k].update(state="done", progress=1, kept=other.name, used={x: self.R[x]["v"] for x in self.needs(k)})
            self.say("Video", f"Kept from {other.title()}: {', '.join(self.Q[g]['name'] for g in take)}."); self.changed(); return take
    def given_text(self, q, M):
        out = []
        for m in M:
            out.append(f"{m['name']}" + (f" ({clock(m['length'])})" if m.get("length") else "")); f = m["path"]
            if q["kind"] in ("text", "list") and f.lower().endswith((".txt", ".md", ".csv", ".json", ".srt")) and os.path.isfile(f) and os.path.getsize(f) < 2 << 20: out.append(open(f, encoding="utf-8", errors="replace").read())
        return "\n".join(out)
    def approve(self, rid):
        with self.lock:
            self.open(); r = self.R.get(rid)
            if not r or r["state"] != "approval": raise Refused("this does not wait for your approval")
            r["state"] = "ready"; r.pop("wait", None); self.answered("approve", rid); group = [rid, *(g for g in r.pop("with", []) if g in self.R)]
            for g in group[1:]:
                if self.R[g]["state"] == "check" and self.S["{}.{}".format(*self.maker_of[g])]["state"] == "done": self.R[g]["state"] = "ready"
            if r.pop("after_note", None):
                for x in self.r["notes"]:
                    if x["on"] == rid and x["open"] and x.get("done"):
                        x["open"] = False; x["yes"] = True
                        for g in group: self.R[g]["stands"] = True             # his note, and his yes on what came of it: a reviewer may still send it back (it had not read this version when he said yes), but what changes then waits for his yes again
                D = [k for k in self.downstream(group) if self.S[k]["state"] in ("done", "check")]
                for k in D: self.recheck(k)
                if D: self.say("Video", "Passed on. These keep their work and only adjust to the change: " + ", ".join(dict.fromkeys(self.split(k)[0]["name"] for k in D)) + ".")
                else: self.say("Video", "Passed on.")
            self.wake()
    def note(self, on, text, at=None, reach=None, when=None, reason=None, pieces=None):
        """his words about a thing go to the step that made it. They are for this video, unless he says that they reach further.
        pieces: which pieces of a crew's work they are for (names, or "all"), when that is known; without it, the pieces his words name, else all"""
        with self.lock:
            self.open(); text = str(text or "").strip()[:4000]
            if not text: raise Refused("write the note first")
            reach = reach or "video"; when, reason = (" ".join(str(x or "").split())[:500] for x in (when, reason))
            if reach not in REACH: raise Refused(f"a note reaches one of: {', '.join(REACH)}")
            if on in self.A: on = next((g for s in self.A[on]["steps"] for g in s["gives"] if self.R[g]["v"]), on)
            if on in self.A and REACH[reach]: self.teach(on, text, reach, when, reason); return None      # it has made nothing in this video yet, and his words are for the videos to come
            if on not in self.R: raise Refused("click what your note is about: a resource, an agent or a moment on the timeline")
            if self.loose(on): raise Refused(f"{self.Q[on]['name']} is yours: give another one instead of a note")
            if not self.R[on]["v"]: raise Refused(f"{self.Q[on]['name']} is not made yet, so there is nothing to change")
            if self.S["{}.{}".format(*self.maker_of[on])].get("unused"): raise Refused(f"{self.A[self.maker_of[on][0]]['name']} is not used in this video, so a note to it changes nothing. Write it on the plan that names who works")
            about, on = on, self.source(on); r, (i, n) = self.R[on], self.maker_of[on]; k = f"{i}.{n}"
            if pieces and len(P := self.pieces(k)) > 1:
                from flow_work import address, list_of
                pieces, bad = address([P], pieces)
                if bad or not pieces: raise Refused(f"{', '.join(bad) or 'that'} is no piece of {self.Q[on]['name']}. Its pieces are: {list_of([P])}")
            else: pieces = None
            if k in self.r["asleep"]: self.rouse(i)
            at = round(float(at), 2) if isinstance(at, (int, float)) and not isinstance(at, bool) else None
            x = {"id": uuid.uuid4().hex[:8], "on": on, "at": at, "text": text, "open": True, "reach": reach, "when": when, **({"reason": reason} if reason else {}), **({"pieces": pieces} if pieces else {})}; self.r["notes"].append(x); r["notes"].append({"text": text, "at": at, "v": r["v"]}); self.count_anew(lambda who, steps: k in steps, [k])
            self.say("you", (f"{clock(at)} · " if at is not None else "") + text, note=x["id"], to=i); self.answered("approve", on)
            if about != on: self.say("Video", f"{self.Q[about]['name']} is made by code, which cannot read a note. It is made from {self.Q[on]['name']}, so your note went there, to {self.A[i]['name']}.", to=self.maker_of[about][0])
            self.S[k].setdefault("pend", {}).setdefault("notes", []).append({k2: x[k2] for k2 in ("id", "on", "at", "text", "pieces") if k2 in x})
            import flow_grow; flow_grow.noted(self, k, text)                       # work of the small workers that he is not pleased with goes back to Sonnet
            if not self.A[i]["finds"] or own_words(self.Q[on]): self.keep_rule(i, x)      # a note on a reviewer's remarks is about somebody else: there it is written
            self.wake(); return x["id"]
    def teach(self, aid, text, reach, when=None, reason=None):
        """words for more than this video, to an agent that has made nothing in it yet: a rule, without a note"""
        with self.lock:
            self.open(); a, text = self.A.get(aid), str(text or "").strip()[:4000]
            if not a: raise Refused("there is no such agent in this workflow")
            if not text: raise Refused("write the note first")
            if not REACH.get(reach): raise Refused(f"{a['name']} has made nothing in this video yet, so there is nothing to change")
            if a["kind"] == "tool": raise Refused(f"{a['name']} is code: it learns nothing. Write to the agent whose work it uses")
            x = {"id": uuid.uuid4().hex[:8], "text": text, "reach": reach, "when": when, "reason": " ".join(str(reason or "").split())[:500]}
            self.say("you", text, to=aid, reach=reach, reason=x["reason"]); self.keep_rule(aid, x); self.changed()
    def keep_rule(self, aid, x):
        """his note was said for more than this video: it is a rule of the agent from the next video on (in this one it has the note)"""
        if not REACH[x.get("reach") or "video"]: return
        try:
            if self.A[aid]["kind"] == "tool": aid = self.maker_of[self.source(x["on"], True)][0]      # code learns nothing: who writes what it works from does
            t = self.title(); FS.apply(self.d["skill"], self.d.get("branch"), [{"op": "rule.add", "id": aid, "text": x["text"], "reach": REACH[x["reach"]], "when": (x.get("when") or f"in videos like {t}") if x["reach"] == "when" else "", "reason": x.get("reason") or "", "video": t, "note": x["id"]}], f"{self.A[aid]['name']}: a rule from your note in {t}")
        except (FS.SkillError, Refused, OSError, TimeoutError) as e: self.say("Video", f"Your note holds for this video; it could not be kept for the next ones: {e}"); return
        self.refresh(); self.out({"type": "flow_skill", "name": self.d["skill"]})
    def source(self, on, faults=False):
        """faults: other agents' words, which no tool reads. Where a note on this thing is read: the thing itself, or, when code made it, the thing that code worked from"""
        name = lambda L: ", ".join(self.Q[x]["name"] for x in L[:6]); key = lambda g: "{}.{}".format(*self.maker_of[g])
        if self.hears(key(on), faults): return on
        found, yours, seen, todo = [], [], set(), [on]
        while todo:
            k = key(todo.pop(0)); after = self.step(k)["after"]
            for x in [after] if after else self.needs(k):                      # a step after an approval works from what was approved
                if x in seen: continue
                seen.add(x)
                if self.loose(x): yours.append(x)
                elif not self.hears(key(x), faults): todo.append(x)
                elif self.R[x]["v"] and self.Q[x]["kind"] != "log": found.append(x)
        if len(found) == 1: return found[0]
        if found: raise Refused(f"{self.Q[on]['name']} is made by code, which cannot read a note. Write it on the thing it is about: {name(found)}")
        raise Refused(f"{self.Q[on]['name']} is made by code, which cannot read a note" + (f". It is made from what you gave ({name(yours)}): give another one instead" if yours else ""))
    def count_anew(self, which, keys=()):
        for x in self.r["requests"] + self.r["questions"]:
            if x["step"] in keys: x["old"] = True
        for x in list(self.r["sent"]):
            who, to = x.split(">", 1)
            if which(who, to.split(",")): del self.r["sent"][x]
    # ---------- the box Update: after the end of the video each agent brings its own skill up to date (engine/own_skill.py) ----------
    def not_yet(self):
        """the names of the agents whose skill does not know this video yet"""
        import own_skill; return [self.A[i]["name"] for i in own_skill.due(self)]
    def off(self): import own_skill; return own_skill.OFF
    def up_to_date(self):
        """begins it, when somebody worked since the last time. The video is finished meanwhile and can be looked at; a note of his starts nothing twice: who works again learns again afterwards"""
        import own_skill
        with self.lock:
            L = own_skill.due(self); s = self.S.get(UPDATES)
            if not L or not s or s["state"] == "working" or self.wrong or self.d.get("testing") or self.d.get("old"): return
            s.pop("unused", None); job = Job(self, self.A[structure.UPDATE], 0, "", {}, {}, 1); s.update(prev="done", state="working", mode="", now="", progress=0, error="", t0=time.time(), job=job.id, ran=True, waits=None); self.jobs[UPDATES] = job; self.changed()
        def go():
            why, limit = {}, None
            try:
                with safe.working_for(job): why = own_skill.work(self, job, L)
            except Stopped: return self.dropped(UPDATES, job)
            except safe.LimitReached as e: limit = e
            except Exception as e:
                if job.halt.is_set(): return self.dropped(UPDATES, job)
                import traceback; traceback.print_exc(); why = {"": str(e)[:300]}
            finally: self.ending.discard(job)
            with self.lock:
                if not self.mine(UPDATES, job): return
                self.jobs.pop(UPDATES, None); t = "; ".join(f"{self.A[i]['name']}: {w}" if i in self.A else w for i, w in why.items()) or (f"the usage limit of your plan is reached" if limit else ""); s = self.S[UPDATES]
                s.update(state="failed" if t else "done", error=t[:600], now="", progress=0 if t else 1, job=None, seconds=round(s["seconds"] + time.time() - s["t0"], 1), t0=None); s.pop("prev", None); self.r["state"] == "running" and self.pump(); self.changed()
            if limit: T = threading.Timer(max(60, (limit.at or time.time() + 1700) - time.time() + 90), lambda: getattr(self, "let_go", False) or self.up_to_date()); T.daemon = True; T.start()
            elif not why: self.up_to_date()                                    # somebody worked on a note of his meanwhile
        threading.Thread(target=go, daemon=True).start()
    def again(self, agent):
        """this agent's work once more from its first step; what comes after it adjusts"""
        if agent == structure.UPDATE: return self.up_to_date()
        with self.lock:
            self.open(); a = self.A.get(agent)
            if not a: raise Refused("there is no such agent in this workflow")
            if a.get("helps"): raise Refused(f"{a['name']} works when another agent calls it")
            if a.get("rests"): raise Refused(f"{a['name']} is not used yet: it waits for {a.get('wants') or 'its model'}")
            keys = [f"{agent}.{n}" for n in range(len(a["steps"]))]
            if any(self.S[k]["state"] == "working" for k in keys): raise Refused(f"{a['name']} is at work")
            if any(self.S[k]["state"] == "failed" for k in keys): return self.go_on(agent)
            for k in keys: self.drop(k); [self.R[g].pop("stands", None) for g in self.gives(k)]      # he wants it anew: what he approved of the old work stands no more
            first = keys[0]
            if any(x in self.r["asleep"] for k in keys for x in (k, *self.step(k)["gives"])): self.rouse(agent)
            todo = [k for k in keys if self.S[k]["state"] == "left"]
            while todo:                                                        # what was left out comes back, with everything it needs that was left out too
                k = todo.pop()
                if self.S[k]["state"] != "left": continue
                self.S[k]["state"] = "todo" if not self.S[k].get("ran") else "check"; todo += ["{}.{}".format(*self.maker_of[x]) for x in self.needs(k) if x in self.maker_of and not self.R[x]["v"]]
            if self.S[first]["state"] in ("done", "check"):
                self.S[first]["state"] = "todo"; self.S[first].setdefault("pend", {})["again"] = True
                for g in self.gives(first):
                    if self.R[g]["state"] in ("ready", "approval"): self.R[g]["state"] = "check"; self.answered("approve", g)
                    self.R[g].pop("after_note", None); self.R[g].pop("wait", None)
                for k in self.downstream([g for k in keys for g in self.step(k)["gives"]]):
                    if k != first: self.recheck(k)
                for k in keys[1:]: self.recheck(k)
            self.count_anew(lambda who, steps: who == agent or any(k in keys for k in steps), keys); self.wake()
    def go_on(self, agent=None):
        """an agent that broke starts again; without an agent: on past the ceiling"""
        if agent == structure.UPDATE: return self.up_to_date()
        with self.lock:
            self.open()
            if not agent:
                h = self.r["hold"]
                if not h: raise Refused("nothing waits at the ceiling")
                self.on_the_way(); self.raise_limit(h); self.off_hold(); return self.wake()
            L = [k for k in self.S if k.rsplit(".", 1)[0] == agent and self.S[k]["state"] == "failed"]
            for k in L: self.S[k].update(state=self.S[k].pop("prev", "todo"), error="", now=""); self.S[k].pop("tries", None)
            self.answered("go_on", agent); self.wake()
    # ---------- what it costs ----------
    def usually(self):
        """what the steps of this project usually take, and the whole video"""
        if self.usual is None:
            import flow_learn
            try: self.usual = flow_learn.expected(self)
            except Exception as e: print("flow: expected", repr(e), flush=True); self.usual = {}, {"credits": None, "seconds": None, "unknown": len(self.S)}
        return self.usual
    def dear(self, k, coming=0):
        """after each payment, and before one whose price is known: is it far above what is usual?"""
        s = self.S[k]; e = 0 if self.split(k)[0].get("hands") or k == UPDATES else (self.usually()[0].get(k) or {}).get("credits") or 0; N = self.numbers; c = s["credits"] + coming; name = self.split(k)[0]["name"]; whole = sum(x["credits"] for x in self.S.values()) + coming; top = self.r.get("limit") or N["video"]
        if e and s["credits"] > N["warn"] * e and not s.get("over"): s["over"] = "warn"; self.say(name, f"I have taken {round(s['credits']):,} credits; usually it is about {round(e):,}. The work goes on.", news="credits", to=self.split(k)[0]["id"])
        if self.r["hold"]: return
        late = lambda J: not coming and any(j.landing for j in J)              # paid before he said Go on, and only now counted: he was told of it ("what is at work is finished, and still costs"), so it does not stop the work a second time
        if e and not s.get("free") and s.get("limit") and c >= s["limit"] and late([j for j in [self.jobs.get(k)] if j]): self.raise_limit({"why": "step", "step": k, "limit": s["limit"]})
        if self.r.get("limit") and whole >= self.r["limit"] and late(self.jobs.values()): self.raise_limit({"why": "video", "step": None, "limit": self.r["limit"]}); top = self.r["limit"]
        if e and not s.get("free") and c >= (s.get("limit") or N["stop"] * e): s["over"] = "stop"; self.r["hold"] = {"why": "step", "step": k, "limit": s.get("limit") or N["stop"] * e}; t = f"{name} has taken {round(s['credits']):,} credits; usually it is about {round(e):,}"
        elif top and c and whole >= top: self.r["hold"] = {"why": "video", "step": None, "limit": top}; t = f"This video has taken {round(whole - coming):,} credits; your sum for a video is {round(N['video'] or top):,}"
        else: return
        self.say("Video", t + (f", and the next piece costs {round(coming, 1):,}" if coming else "") + ". Nothing new starts. What is at work at this moment is finished, and still costs.", {"kind": "ceiling"})
    def held(self):
        """the ceiling as it stands at this moment: also what was still paid after it was reached"""
        h = self.r["hold"]
        if not h: return None
        words = lambda k: f"{self.split(k)[0]['name']}: {'; '.join(self.step(k)['works']) or 'its work'}"; K = [k for k in self.order() if k not in self.r["asleep"]]
        return {**h, "limit": round(h["limit"]), "credits": round(self.S[h["step"]]["credits"] if h["step"] in self.S else sum(s["credits"] for s in self.S.values())), "done": [words(k) for k in K if self.S[k]["state"] == "done"], "missing": [words(k) + (f" ({self.S[k]['now']})" if self.S[k]["now"] else "") for k in K if self.S[k]["state"] not in ("done", "left")]}
    def on_the_way(self):
        for j in self.jobs.values(): j.landing = set(j.flying)
    def raise_limit(self, h):
        """the same amount again, until it is above what is spent"""
        if h["why"] == "step" and h["step"] in self.S: s = self.S[h["step"]]; base, spent = self.numbers["stop"] * ((self.usually()[0].get(h["step"]) or {}).get("credits") or h["limit"]), s["credits"]
        else: s, base, spent = self.r, self.numbers["video"] or h["limit"], sum(x["credits"] for x in self.S.values())
        top = h["limit"] + base
        while top <= spent: top += base
        s["limit"] = top
    def off_hold(self, **pend):
        self.r["hold"] = None; self.answered("ceiling", None); L = [k for k, s in self.S.items() if s["state"] == "waits" and s["waits"]["for"] == "hold"]
        for k in L: s = self.S[k]; s.update(state=s.pop("prev", "todo"), waits=None); s["pend"] = {**(s.get("pend") or {}), **pend}
        return L
    def leave(self):
        """he does not want the rest. A step stopped in the middle gives what it has; the others go on when it was the step that was dear. When it was the video's sum, or nothing is in the middle, everything not begun is left out"""
        with self.lock:
            self.open(); h = self.r["hold"]
            if not h: raise Refused("nothing waits at the ceiling")
            self.on_the_way(); self.raise_limit(h); mid = self.off_hold(leave=True)
            if h["step"] in self.S and h["step"] in mid: self.S[h["step"]]["free"] = True
            if h["why"] == "video" or not mid:
                for k, s in self.S.items():
                    if s["state"] in ("done", "working", "left") or k in mid: continue
                    self.drop(k, "left out"); s.update(state="left", now="", waits=None, error=""); s.pop("pend", None); self.answered("go_on", self.split(k)[0]["id"])
                    for g in self.gives(k):
                        if self.R[g]["v"]: self.R[g]["state"] = "ready"; self.R[g].pop("wait", None); self.answered("approve", g)
                        else: self.R[g]["state"] = "empty"
                for i, r in self.R.items():
                    if r["state"] == "approval": r["state"] = "ready"; self.answered("approve", i); r.pop("after_note", None)
                    elif r["state"] == "give": r["state"] = "ready" if r["v"] else "empty"; self.answered("give", i)
            self.wake()
    def paused(self, k, job):
        """a crew or a tool stopped between two pieces: what it has is kept"""
        with self.lock:
            if not self.mine(k, job): return
            now = self.S[k]["now"]; self.to_wait(k); self.S[k].update(waits={"for": "hold", "id": ""}, now=now); self.S[k]["pend"]["resume"] = True
            if not self.r["hold"]: self.off_hold(); self.pump()                # he answered in the same moment
            self.changed(); self.at_rest()
    # ---------- not now ----------
    def park(self, why=""):
        """everything made is kept, what is at work is finished, nothing new starts: until he takes it up again"""
        with self.lock:
            self.open()
            if self.r["state"] not in ("running", "stopped", "parked"): raise Refused("this video has not started yet" if self.r["state"] == "new" else "this video is finished")
            self.r.update(state="parked", parked={"why": " ".join(str(why or "").split())[:1000], "at": round(time.time(), 2)}); self.changed(); self.at_rest()
    def at_rest(self):
        if self.r["state"] == "parked" and not self.at_work(): threading.Thread(target=self.rest, daemon=True).start()
    def say_word(self, text):
        """his one word on the video"""
        with self.lock:
            self.r["word"] = " ".join(str(text or "").split())[:500]
            if self.r["ended"] and self.r["state"] == "finished": self.record()
            self.changed()
    def record(self):
        if self.d.get("testing") or self.d.get("old"): return
        import flow_learn
        try: flow_learn.record(self); [f() for f in self.finished]
        except (FS.SkillError, OSError, TimeoutError) as e: print("flow: record", repr(e), flush=True)
    # ---------- an agent asks ----------
    def asks_left(self, k):
        """-> (requests, questions) this step may still make"""
        n = lambda L: sum(x["step"] == k and not x.get("old") for x in L); return max(0, self.numbers["asks"] - n(self.r["requests"])), max(0, QUESTIONS - n(self.r["questions"]))
    def to_wait(self, k):
        """a step at work stops in the middle and keeps its place"""
        s = self.S[k]; self.jobs.pop(k, None); self.gives_back(k)
        s.update(state="waits", now="", progress=0, job=None, tries=0, seconds=round(s["seconds"] + (time.time() - s["t0"] if s.get("t0") else 0), 1), t0=None, pend=more(s.pop("held", {}), s.get("pend")))
        for x in s["pend"].get("notes") or []:
            if x["on"] in self.R and self.R[x["on"]]["state"] == "ready": self.R[x["on"]]["state"] = "check"      # nobody starts on what his note is about to change
    def asking(self, k, job, asks, draft):
        self.to_wait(k); s = self.S[k]; s["waits"] = {"for": "asking", "id": ""}
        if draft: s["pend"]["draft"] = draft
        for x in asks: self.question(k, x) if x["what"] == "question" else self.request(k, x)
        s["waits"] = None; self.goes_on(k)
    def waits_for(self, k): return next(({"for": what, "id": x["id"]} for what, L in (("request", self.r["requests"]), ("question", self.r["questions"])) for x in L if x["step"] == k and x["state"] == "open"), None)
    def goes_on(self, k, answer=None):
        """an answer has come: when it was the last one, the asker goes on with it"""
        s = self.S.get(k)
        if not s: return
        if answer: s["pend"] = more(s.get("pend"), {"answers": [answer]})
        if s["state"] != "waits" or (s.get("waits") or {}).get("for") in ("hold", "asking"): return
        s["waits"] = self.waits_for(k)
        if not s["waits"]: s["state"] = s.pop("prev", "todo")
    def request(self, k, x):
        """to the maker of something it reads; only the asker waits"""
        on, kind, who = x["on"], x["what"], self.split(k)[0]["name"]; left = self.asks_left(k)[0]; q = {"id": uuid.uuid4().hex[:8], "step": k, "on": on, "to": "", "kind": kind, "text": str(x["text"])[:3000], "offer": str(x.get("offer") or "")[:3000], "state": "open", "answer": "", "v": None, "at": round(time.time(), 2)}; self.r["requests"].append(q); name = self.Q[on]["name"]
        t = (f"I need one more thing of {name}: " if kind == "more" else f"I cannot do this as {name} gives it: ") + q["text"] + (f"\nI offer: {q['offer']}" if q["offer"] else "")
        if not left: return self.close(q, "no", "no more requests are left")
        if self.loose(on): r = self.R[on]; q["to"] = "you"; r["state"] = "give"; r["request"] = q["id"]; self.answered("give", on); self.say(who, t, {"kind": "give", "resource": on, "request": q["id"]}); return
        self.say(who, t)
        try: src = self.source(on, True)
        except Refused: return self.close(q, "no", f"{name} is made by code, which cannot read a request")
        to = "{}.{}".format(*self.maker_of[src]); q.update(to=to, src=src)
        if to in self.r["asleep"] or not self.R[src]["v"] or self.S[to]["state"] == "left" or self.S[to].get("unused"): return self.close(q, "no", "nobody is there to make it")
        self.S[to]["pend"] = more(self.S[to].get("pend"), {"requests": [q["id"]]})
        for g in self.way(src, on) if kind == "change" else ():
            if self.R[g]["state"] == "ready": self.R[g]["state"] = "check"
    def way(self, src, on, steps=False):
        """from what is written to what code made of it -> the things (or the steps) between, both ends too"""
        up, todo = set(), [on]
        while todo:
            x = todo.pop()
            if x == src or x not in self.maker_of: continue
            d = "{}.{}".format(*self.maker_of[x])
            if d not in up and not self.hears(d, True): up.add(d); todo += self.needs(d)
        L = [d for d in self.downstream([src]) if d in up]; return L if steps else [src, *(g for d in L for g in self.gives(d))]
    def close(self, q, state, answer="", v=None):
        """a request has its answer"""
        if q["state"] != "open": return
        q.update(state=state, answer=str(answer or "")[:3000], v=v); r = self.R.get(q["on"])
        if r and r.get("request") == q["id"]:
            del r["request"]
            if r["state"] == "give": r["state"] = "ready"
        self.goes_on(q["step"], {"what": q["kind"], "on": q["on"], "text": q["text"], "answer": q["answer"], "ok": state == "done"})
    def fulfil(self, k, job, new, grew, reply, said):
        """a maker has worked for who asked: what was only added wakes nobody; who read what is different now adjusts"""
        for d in self.downstream([g for g in new if g not in grew and self.R[g]["state"] != "approval"]): self.S[d]["state"] == "done" and self.recheck(d)
        for q in [x for x in self.r["requests"] if x["id"] in job.requests and x["state"] == "open"]:
            did = q["src"] in new; t = reply or said or ("" if did else "It stays as it is.")
            if did:
                for d in self.way(q["src"], q["on"], True): self.recheck(d, follow=[q["kind"]])
            self.say(job.agent["name"], (f"{self.Q[q['src']]['name']} v{self.R[q['src']]['v']}, for {self.split(q['step'])[0]['name']}. " if did else f"Not done for {self.split(q['step'])[0]['name']}: ") + t); self.close(q, "done" if did else "no", t, self.R[q["src"]]["v"] if did else None)
            for g in () if did else self.way(q["src"], q["on"]):
                if self.R[g]["state"] == "check" and self.S["{}.{}".format(*self.maker_of[g])]["state"] == "done": self.R[g]["state"] = "ready"
    def question(self, k, x):
        guess = x.get("guess") or None; old = next((y for y in self.r["questions"] if y["step"] == k and y["text"] == str(x["text"])[:3000] and y["state"] in ("answered", "guess", "open") and not y.get("old")), None)
        if old:                                                               # asked already in this video: it is not put before him twice, and what he answered stands
            if old["state"] == "answered" and not guess: self.goes_on(k, {"what": "question", "on": "", "text": old["text"], "answer": old["answer"], "ok": True})
            return
        q = {"id": uuid.uuid4().hex[:8], "step": k, "name": x.get("name") or "", "text": str(x["text"])[:3000], "choices": [str(c)[:500] for c in x["choices"]], "guess": guess, "state": "guess" if guess else "open", "answer": "", "at": round(time.time(), 2)}
        self.r["questions"].append(q); self.say(self.split(k)[0]["name"], q["text"] + (f"\nI go on with my guess: {guess}" if guess else ""), {"kind": "question", "question": q["id"]})
    def answer(self, i, choice=None, text=None):
        """his answer to a question, or in words to a request"""
        with self.lock:
            self.open(); text = str(text or "").strip()[:3000]; same = lambda a, b: " ".join(str(a).lower().split()).strip(" .") == " ".join(str(b).lower().split()).strip(" ."); q = next((x for x in self.r["requests"] if x["id"] == i), None)
            if q:
                if q["state"] != "open" or q["to"] != "you": raise Refused("this is not asked any more")
                if not text: raise Refused("write your answer first")
                self.say("you", text, to=self.split(q["step"])[0]["id"]); self.answered("give", q["on"]); self.close(q, "no", text); return self.wake()
            q = next((x for x in self.r["questions"] if x["id"] == i), None)
            if not q or q["state"] not in ("open", "guess"): raise Refused("this is not asked any more" if q else "there is no such question")
            if isinstance(choice, int) and not isinstance(choice, bool):
                if not 0 <= choice < len(q["choices"]): raise Refused("there is no such choice")
                a = q["choices"][choice]
            elif text: a = next((c for c in q["choices"] if same(c, text)), text)
            else: raise Refused("choose, or write your answer")
            to = self.split(q["step"])[0]["id"]
            if re.match(r"not now\b", a, re.I): self.say("you", a, to=to); return self.park(q["text"] if same(a, "not now") else a)
            was = q["state"]; q.update(state="answered", answer=a); self.answered("question", i); self.say("you", a, to=to)
            if was == "open": self.goes_on(q["step"], {"what": "question", "on": "", "text": q["text"], "answer": a, "ok": True})
            elif not same(a, q["guess"]):                                      # his answer is the decision: what follows from it is changed, and nothing waits for a second yes
                self.recheck(q["step"], decided=[{"question": q["text"], "guess": q["guess"], "answer": a}])
                for d in self.downstream(self.gives(q["step"])): self.S[d]["state"] == "done" and self.recheck(d)
            elif self.r["state"] == "finished": return self.changed()
            self.wake()
    def drop(self, k, why="the work was started anew"):
        """the agent is started anew: what it had asked is not asked any more"""
        s = self.S[k]
        for x in self.r["questions"]:
            if x["step"] == k and x["state"] in ("open", "guess"): x["state"] = "dropped"; self.answered("question", x["id"])
        for x in self.r["requests"]:
            if x["step"] == k and x["state"] == "open": self.answered("give", x["on"]); self.close(x, "no", why)
        if s["state"] == "waits" and s["waits"] and s["waits"]["for"] == "question": s.update(state=s.pop("prev", "todo"), waits=None)
        if s.get("pend"): [s["pend"].pop(x, None) for x in ("answers", "draft")]
    # ---------- the run itself ----------
    def can(self, k):
        s = self.S[k]; a, n = self.split(k); notes = (s.get("pend") or {}).get("notes")
        if self.quiet(k) or self.r["hold"] or k in self.r["asleep"] or s["state"] in ("done", "left") and not notes and not (s.get("pend") or {}).get("requests") or s["state"] not in ("todo", "check", "done", "left"): return False
        others = [self.S[f"{a['id']}.{m}"]["state"] for m in range(len(a["steps"])) if m != n]
        if "working" in others or (n and any(self.S[f"{a['id']}.{m}"]["state"] != "done" for m in range(n))): return False      # an agent does one thing at a time, in its order
        if notes and any(self.R[x["on"]]["state"] == "making" for x in notes if x["on"] in self.R): return False
        L = self.coming(k); had = s.get("used") or {}
        if L and s["state"] != "todo" and not notes and not (s.get("pend") or {}).get("requests") and not any(self.moved(x, had.get(x)) for x in self.needs(k) if x not in L): return False      # its work is done and only what comes later is being made: it waits for that
        return all(self.settled(x) for x in self.needs(k) if x not in L)
    def coming(self, k):
        """what this agent reads but need not wait for (its `later` in the skill), as long as it is not there or is being made: it begins from the rest (the plan) and fits its work to this when it comes"""
        return [x for x in self.needs(k) if x in (self.split(k)[0].get("later") or ()) and not self.settled(x)]
    def has_come(self):
        """what an agent had begun without is there now: it looks at its work again"""
        for k, s in self.S.items():
            L = self.split(k)[0].get("later")
            if L and s["state"] == "done" and s.get("ran") and not s.get("unused") and any(x in L and x not in (s.get("used") or {}) and self.settled(x) for x in self.needs(k)): self.recheck(k)
    def settled(self, x):
        """it is there and nobody is about to change it. What the owner gives on a request counts only while that request stands: it may be written anew at this moment"""
        r, by = self.R[x], self.Q[x].get("asked_by"); b = self.R.get(by) if by and by not in self.r["asleep"] and self.loose(x) else None
        return (r["state"] == "ready" or r["state"] == "give" and bool(r.get("request"))) and (not b or b["state"] == "ready" and r.get("asked_v") == b["v"])
    def pump(self):
        """starts everything that can start"""
        with self.lock:
            if self.r["state"] != "running": return
            self.refresh(); again = not self.wrong; self.has_come()
            while again:
                again = False; self.ask()
                for k in self.order():
                    if self.can(k): again = self.begin(k) or again
            self.settle(); self.changed()
    def ask(self):
        """what the owner has to give: from the start when nobody asks for it, else once the thing that asks is ready"""
        for i, q in self.Q.items():
            r = self.R[i]
            if not self.loose(i) or i in self.r["asleep"] or not (any(i in self.needs(k) for k in self.S)): continue
            by = q.get("asked_by")
            if by:
                b = self.R[by]
                if b["state"] != "ready" or (r["state"] in ("ready", "give") and r.get("asked_v") == b["v"]): continue
                c = self.load_content(by, b["v"]) or content(none=True); had = r["state"] == "ready"; r["asked_v"] = b["v"]
                if c.get("none") or is_none(c["text"]):
                    if had: continue
                    self.store(i, content("(nothing was asked for)", none=True)); r["state"] = "ready"; continue
                who = self.A[self.maker_of[by][0]]["name"] if by in self.maker_of else "Video"; r["state"] = "give"; r["asked"] = True; self.answered("give", i)
                self.say(who, (f"The request for {q['name']} changed. {'What you gave before stays: give only what is new' if not (self.load_content(i, r['v']) or {}).get('none') else 'You gave nothing before'}.\n" if had else f"{q['name']} is needed. The rest goes on meanwhile.\n") + c["text"].strip()[:3000], {"kind": "give", "resource": i})
            elif r["state"] == "empty": r["state"] = "give"; self.say("Video", f"{q['name']} is needed.", {"kind": "give", "resource": i})
    def begin(self, k):
        """-> True when it was done at once (nothing it reads has changed, or there is nothing to work on)"""
        s = self.S[k]; a, n = self.split(k); gives = self.gives(k); pend = s.pop("pend", None) or {}; L = self.coming(k); used = {x: self.R[x]["v"] for x in self.needs(k) if x not in L}; made = any(self.R[g]["v"] for g in gives) or s.get("ran")
        if pend.get("again") and pend.get("notes"): s["pend"] = {"notes": pend.pop("notes")}      # both were asked: first the whole work anew, then his note on it
        asked = [x for x in self.r["requests"] if x["id"] in (pend.get("requests") or []) and x["state"] == "open"]; pend["requests"] = [x["id"] for x in asked]; had = s.get("used") or {}
        notes = [x for x in pend.get("notes") or [] if x["on"] in gives]; mode = "note" if notes else "request" if asked and made else "adjust" if s["state"] in ("check", "done", "left") and made else ""
        passed = a["id"] in self.r["off"] and a["finds"] and not notes and not pend.get("again") and not asked      # a reviewer that has switched itself off
        if passed and mode == "": self.pass_over(k, a, n, used); return True
        if not asked and self.not_named(a, n, used): self.leave_unused(k, a, used, notes); return True
        s.pop("unused", None)
        if mode == "adjust" and (passed or not any(pend.get(x) for x in ("problems", "missing", "left", "answers", "decided", "follow", "leave", "resume")) and set(had) == set(used) and not any(self.moved(x, had[x]) for x in used)):
            s.update(state="done", mode="")
            for g in gives:
                r = self.R[g]
                if r["state"] == "check" and r.pop("wait", None): r["state"] = "approval"; self.say(a["name"], f"{self.Q[g]['name']} stayed as it is. I stop here until you approve it.", {"kind": "approve", "resource": g})
                elif r["state"] == "check": r["state"] = "ready"
            self.back_done(a["id"]); return True
        reads = [x for x in FS.reads_of(a, n) if x in used]
        if not mode and reads and all((self.load_content(x, used[x]) or {}).get("none") for x in reads):      # everything it reads was gone without: nothing to work on, nothing to pay
            if (lack := self.nothing_left()):
                s["pend"] = more(pend, s.get("pend")); self.say("Video", f"There is nothing to make this video from: everything in it is made from {' and '.join(self.Q[i]['name'] for i in lack)}, and you went without. Give {'it' if len(lack) == 1 else 'one of them'} and the work starts.")
                for i in lack: self.R[i]["state"] = "give"; self.answered("give", i); self.say("Video", f"{self.Q[i]['name']} is needed.", {"kind": "give", "resource": i})
                return False
            for g in gives: self.store(g, content("(none)", none=True)); self.R[g]["state"] = "ready"
            s.update(state="done", used=used, ran=True, mode=""); return True
        prev = "todo" if s["state"] == "todo" else "check"; s.update(prev=prev, state="working", mode=mode, now="", progress=0, error="", t0=time.time(), tries=s.get("tries", 0) + 1, held=dict(pend))
        s["waits"] = None; job = Job(self, a, n, mode, used, {**pend, "notes": notes, "before": had}, s["tries"]); s["job"] = job.id; self.jobs[k] = job; other = {x["src"] for x in asked if x["kind"] == "change"}
        for g in gives:
            r = self.R[g]
            if g in other if mode == "request" else mode != "note" or g in job.targets:      # one more thing: who can work with what is there goes on with it
                if r["state"] == "approval": r["wait"] = True
                r.update(was=r["state"] if r["state"] != "making" else r.get("was"), state="making", by=k)
        threading.Thread(target=self.work, args=(k, job), daemon=True).start(); return False
    def not_named(self, a, n, used):
        """does the leader's plan leave this step out? Also: does it only read what such a step left empty (a reviewer of an agent nobody named)?"""
        p = a.get("named_in")
        if p in used:
            c = self.load_content(p, used[p]) or content(none=True); rows = [] if c.get("none") else plan_rows(c["text"])
            if rows is not None and not moments_for(rows, a): return True      # no table at all: it starts, and says so (flow_work.py)
        C = [self.load_content(x, used[x]) or {} for x in FS.reads_of(a, n) if x in used]
        return bool(C) and all(c.get("none") for c in C) and any(c.get("unused") for c in C)
    def leave_unused(self, k, a, used, notes):
        """not called, so it costs nothing: its things say "not needed", and who reads them goes on"""
        s = self.S[k]
        for g in self.gives(k):
            r = self.R[g]; c = content(f"(not needed: the plan did not name {a['name']} in this video)", unused=True)
            if not r["v"] or self.load_content(g, r["v"]) != c: self.store(g, c)
            r["state"] = "ready"; r.pop("wait", None); r.pop("after_note", None); self.answered("approve", g)
        if notes:
            for x in self.r["notes"]:
                if x["id"] in [y["id"] for y in notes]: x["open"] = False
            self.say("Video", f"{a['name']} is not used in this video, so your note to it changes nothing.")
        s.update(state="done", mode="", used=used, ran=True, unused=True, now="", progress=0, error=""); s.pop("said", None); self.back_done(a["id"])
    def pass_over(self, k, a, n, used):
        """a reviewer that found nothing for so long does not look at this video: free, and who reads it is told"""
        job = Job(self, a, n, "", used, {}, 1); f = getattr(self.maker, "by_code", None); made = f(job) if f else {}; s = self.S[k]
        for g in job.gives: self.store(g, made.get(g) or content("(Not looked at in this video: in the last videos nothing was found.)")); self.R[g]["state"] = "ready"
        s.update(state="done", used=used, ran=True, mode="")
    def nothing_left(self):
        """would the whole video come out empty, because he went without what everything is made from? -> the things he went without"""
        none = {i for i, r in self.R.items() if r["v"] and (self.load_content(i, r["v"]) or {}).get("none")}
        if any(r["v"] and i not in none for i, r in self.R.items()): return []
        went = [i for i in self.Q if i in none and self.loose(i) and not self.Q[i].get("asked_by")]; grew = True
        while grew:
            grew = False
            for k in self.S:
                L = [x for x in FS.reads_of(*self.split(k)) if x in self.needs(k)]
                if L and all(x in none for x in L) and not set(self.gives(k)) <= none: none |= set(self.gives(k)); grew = True
            for i, q in self.Q.items():
                if i not in none and q.get("asked_by") in none and self.loose(i): none.add(i); grew = True
        return went if all(g in none for k in self.S if k not in self.r["asleep"] for g in self.gives(k)) else []
    def work(self, k, job):
        """the thread of a step: whatever it starts or waits for, also deep inside, belongs to the step, so Stop ends it"""
        try:
            with safe.working_for(job): self.at_it(k, job)
        finally: self.ending.discard(job)
    def at_it(self, k, job):
        while True:
            why = None
            try: out = self.maker(job) or {}
            except Stopped: return self.dropped(k, job)
            except Paused: return self.paused(k, job)
            except Broke as e: why, final = str(e), e.final
            except safe.LimitReached as e: self.limit_over(job, e); why, final = f"the usage limit of your {getattr(e, 'plan', 'Claude')} plan is reached" + (f"; it is free again at {e.until()}" if e.until() else ""), True
            except Exception as e:
                if job.halt.is_set(): return self.dropped(k, job)
                if type(e) is not RuntimeError: import traceback; traceback.print_exc()
                why, final = str(e) or type(e).__name__, False
            if job.halt.is_set(): return self.dropped(k, job)
            if why is None and not self.stop_asks(out) and (lack := [self.Q[g]["name"] for g in job.gives if g in self.R and out.get(g) is None and not self.R[g]["v"]]): why, final = f"it did not give {', '.join(lack)}", False
            if why is None:
                try: return self.finish(k, job, out)
                except Exception as e: import traceback; traceback.print_exc(); why, final = f"what it made could not be kept ({e})", True
            if final or job.attempt > 1 or job.agent["breaks"] != "retry_once": return self.fail(k, job, why)
            job.attempt += 1; print("flow: once more", k, why, flush=True)
            try: job.tell("Tries once more", 0)
            except Stopped: return self.dropped(k, job)
    def limit_over(self, job, e):
        """the limit of the plan is reached: the agent goes on by itself when it is free again (Settings: resume), so a video can be made while nobody is there"""
        if getattr(e, "plan", "Claude") != "Claude" or not (safe.read_json(os.path.join(places.STATE, "settings.json"), {}) or {}).get("resume", True): return
        def on(i=job.agent["id"]):
            with self.lock:
                if getattr(self, "let_go", False) or self.r["state"] != "running" or not any(k.rsplit(".", 1)[0] == i and s["state"] == "failed" for k, s in self.S.items()): return
                try: self.go_on(i)
                except Refused as x: print("flow: after the limit", x, flush=True)
        t = threading.Timer(max(60, (e.at or time.time() + 1700) - time.time() + 90), on); t.daemon = True; t.start()
    def dropped(self, k, job):
        with self.lock:
            if self.jobs.get(k) is job: del self.jobs[k]
    def stop_asks(self, out): return [x for x in out.get("asks") or [] if x["what"] != "question" or not x.get("guess")]      # what it cannot go on without
    def mine(self, k, job): s = self.S.get(k); return s is not None and s.get("job") == job.id and s["state"] == "working" and not job.halt.is_set()
    def fail(self, k, job, why):
        with self.lock:
            if not self.mine(k, job): return
            del self.jobs[k]; s = self.S[k]; why = " ".join(str(why).split())[:600]; s.update(state="failed", error=why, now="", job=None, seconds=round(s["seconds"] + time.time() - s["t0"], 1), t0=None, pend=more(s.pop("held", {}), s.get("pend")))
            self.gives_back(k); self.say(job.agent["name"], f"I stopped: {why}.".replace("..", "."), {"kind": "go_on", "agent": job.agent["id"]}); self.pump(); self.changed(); self.at_rest()
    def finish(self, k, job, out):
        with self.lock:
            if not self.mine(k, job) or k not in self.S: return
            if self.stop_asks(out): self.asking(k, job, out["asks"], out.get("draft")); self.pump(); self.changed(); return self.at_rest()
            s = self.S[k]; new, grew = [], []; job.gives = [g for g in job.gives if g in self.R]; said = " ".join(str(out.get("said") or "").split())[:400]
            for g in job.gives:
                if g not in self.R: continue
                c, r = out.get(g), self.R[g]; old = self.load_content(g, r["v"]) if r["v"] else None
                if c is not None and (old is None or any(old.get(x) != c.get(x) for x in ("text", "files", "data", "none"))):
                    self.store(g, c); new.append(g)
                    if (job.mode == "request" or job.follow and "change" not in job.follow) and pure(old, c): r.setdefault("plus", []).append(r["v"]); grew.append(g)
            del self.jobs[k]; s.update(state="done", now="", progress=1, job=None, used=job.used, ran=True, seconds=round(s["seconds"] + time.time() - s["t0"], 1), t0=None, tries=0); s.pop("held", None); s.pop("prev", None); s.pop("half", None); asks = []
            if said: s["said"] = said                                          # its closing words, kept with the step
            if out.get("program"): s["program"] = out["program"]               # what its own program did or could not do (engine/own_skill.py)
            if not out.get("by_program"): s["worked"] = round(time.time(), 2)  # a model worked: there is something to learn from
            for t, yes in (out.get("used") or {}).items(): u = self.r["used"].setdefault(job.agent["id"], {}); u[t] = bool(u.get(t) or yes)
            if out.get("issues") is not None and job.agent["finds"] and not job.passes: self.r["looked"][job.agent["id"]] = bool(self.r["looked"].get(job.agent["id"]) or any(isinstance(x, dict) and str(x.get("problem") or "").strip() for x in out["issues"]))
            sent = bool(out.get("issues") is not None and job.agent["finds"] and not job.passes and self.found(k, job, out["issues"], said))      # first what it found: nothing is asked of the owner while work goes back
            if job.passes: self.pass_on(k, job, out.get("issues") or [], said)
            elif job.mode == "note" and out.get("unread"):                     # code cannot read a note: there is nothing new, so nothing to approve
                for x in self.r["notes"]:
                    if x["id"] in [y["id"] for y in job.notes]: x["open"] = False
                for g in job.targets:
                    if self.R[g].pop("wait", None): self.R[g]["state"] = "approval"; asks.append((g, f"{self.Q[g]['name']} waits for your approval."))
                    else: self.R[g]["state"] = "ready"
                self.say(job.agent["name"], f"Nothing was changed: {out['unread']}")
            elif job.mode == "note":
                rest = [g for g in new if g not in job.targets]
                for x in self.r["notes"]:
                    if x["id"] in [y["id"] for y in job.notes]: x["done"] = True
                for g in job.targets:
                    r = self.R[g]; r.update(state="approval", after_note=True); r["with"] = list(dict.fromkeys((r.get("with") or []) + rest))
                    asks.append((g, f"Done with your note. I kept the rest of my work and changed only what the note touches. {self.Q[g]['name']} v{r['v']} waits for your approval before anything goes on." if g in new else f"I read your note and left {self.Q[g]['name']} as it is" + (f": {said}" if said else ".") + " It waits for your approval."))
                for g in rest:
                    if self.R[g]["state"] == "ready": self.R[g]["state"] = "check"
            again = [g for g in job.gives if g in new and self.R[g].get("stands")] if job.mode == "adjust" and job.sent else []; first = next((g for g in again if any(x["on"] == g and x.get("yes") for x in self.r["notes"])), again[0] if again else None)
            for g in job.gives:
                r = self.R[g]; r.pop("was", None); r.pop("by", None)
                if job.mode == "note" and not job.passes: continue
                if job.mode == "request" and r["state"] == "approval": continue
                if job.mode == "request" and g in new and g not in grew and self.stops(g) and not r.get("wait"): r.update(state="approval", after_note=True); asks.append((g, f"{self.Q[g]['name']} v{r['v']}: you had approved it, and another agent asked for something else in it. It waits for your approval.")); continue
                if g in again and g != first: r.pop("wait", None); r["state"] = "check"; continue      # one yes for all that changed with it
                if g == first: r.pop("wait", None); r["with"] = [x for x in again if x != g]; r.update(state="approval", after_note=True); asks.append((g, f"{self.Q[g]['name']} v{r['v']}: you had approved it after your note, and it changed because a reviewer sent work back. It waits for your approval.")); continue
                if sent: r["state"] = "ready"; r["wait"] = bool(r.get("wait") or (self.stops(g) and job.mode == "")); continue      # the question comes when the work is back
                if r.pop("wait", None) or (self.stops(g) and job.mode == ""): r["state"] = "approval"; asks.append((g, f"{self.Q[g]['name']}{' v' + str(r['v']) if r['v'] > 1 else ''} is ready. I stop here until you approve it."))
                else: r["state"] = "ready"
            for g, t in asks: self.answered("approve", g); self.say(job.agent["name"], t, {"kind": "approve", "resource": g})
            if job.mode == "note":                                             # what an earlier note had changed beside its own thing was let through while this note was being done: nobody else would give it free again
                kept = {y for x in job.gives if self.R[x]["state"] == "approval" for y in self.R[x].get("with") or []}
                for g in job.gives:
                    if self.R[g]["state"] == "check" and g not in kept: self.R[g]["state"] = "ready"
            s["mode"] = ""
            if out.get("tell") and not any(x["text"] == out["tell"] for x in self.r["says"]): self.say(job.agent["name"], out["tell"], news="told")
            for g in new:
                named = [b for b in self.skill["agents"] if b.get("named_in") == g]
                if named:
                    every = {plain_agent(y) for b in self.skill["agents"] for y in (b["id"], b["name"])}; odd = list(dict.fromkeys(w for _, w, _ in plan_rows(out[g].get("text")) or [] if plain_agent(w) not in every))
                    if odd: self.say("Video", f"{self.Q[g]['name']} names {', '.join(odd[:8])}, which is no agent of this project, so nobody does those lines.")
            if job.requests: self.fulfil(k, job, new, grew, " ".join(str(out.get("reply") or "").split())[:1500], said)
            for d in self.downstream([g for g in new if g not in grew]) if job.follow or job.decided else (): self.S[d]["state"] == "done" and self.recheck(d)
            for x in out.get("asks") or []: self.question(k, x)
            if job.problems: self.mended(k, job, new, said)
            if sent or s["state"] == "done" and (any((s.get("pend") or {}).get(x) for x in ("problems", "missing", "left", "decided", "follow")) or any(self.moved(x, v) or self.R[x]["state"] != "ready" and not self.R[x].get("request") for x, v in job.used.items() if x in self.R)): self.recheck(k)      # what it read was changed while it worked, or is being changed; or something was sent back to it meanwhile
            self.back_done(job.agent["id"])
            self.pump(); self.changed(); self.at_rest()
    # ---------- a reviewer ----------
    def back_done(self, aid):
        if aid in self.r["backs"] and all(self.S[f"{aid}.{n}"]["state"] == "done" for n in range(len(self.A[aid]["steps"]))): self.r["backs"].remove(aid)
    def may_get_back(self, a):
        """the agents a reviewer may send work back to: the lines drawn, else everybody whose work it reads, over any road"""
        if a["back"]: return [x for x in a["back"] if x in self.A]
        mine = {g for s in a["steps"] for g in s["gives"]}; return [b["id"] for b in self.skill["agents"] if b["id"] != a["id"] and FS.made_from(self.skill, b) & mine]
    def pieces(self, k):
        """the pieces of a crew's step, by name; [] for any other"""
        f = getattr(self.maker, "pieces", None); return f(self, k) if f else []
    def who(self, name, among):
        """an agent by its id or name, however the reviewer wrote it"""
        n = re.sub(r"[^a-z0-9]", "", str(name or "").lower()); L = [(re.sub(r"[^a-z0-9]", "", x), i) for i in among for x in (i, self.A[i]["name"])]
        return next((i for x, i in L if x == n), None) or next((i for x, i in L if n and len(n) > 3 and (x.startswith(n) or n.startswith(x))), None)
    def steps_for(self, i, p):
        """which steps of an agent a fault goes to: the one that gives the thing the reviewer names, else every step that can read it, in their order"""
        K = [f"{i}.{n}" for n in range(len(self.A[i]["steps"]))]; K = [k for k in K if k not in self.r["asleep"] and not self.S[k].get("unused") and any(self.R[g]["v"] for g in self.gives(k))]; H = [k for k in K if self.hears(k, True)]; g = self.thing(K, p); k = g and "{}.{}".format(*self.maker_of[g])
        if k and k not in H: a = self.step(k)["after"]; k = "{}.{}".format(*self.maker_of[a]) if a in self.maker_of else None      # code made it from what was approved before
        return [k] if k in H else H
    def thing(self, K, p):
        """the thing a reviewer names, among what these steps give -> its id or None"""
        plain = lambda x: re.sub(r"[^a-z0-9]", "", str(x or "").lower()); return next((g for k in K for g in self.gives(k) if plain(p.get("thing")) and plain(p["thing"]) in (plain(g), plain(self.Q[g]["name"]))), None)
    def routes(self, a, issues):
        """where each fault can go -> ({(agent, steps): faults}, faults sent back twice already, faults nobody can be sent, faults of what code made, faults for a crew that do not say for which of its pieces)"""
        may = self.may_get_back(a) if a["finds"] == "send_back" else []; send, over, rest, code, lost = {}, [], [], [], []
        for x in issues:
            i = self.who(x.get("agent"), may)
            if not i or not any(self.R[g]["v"] and not self.S[f"{i}.{n}"].get("unused") for n, s in enumerate(self.A[i]["steps"]) for g in s["gives"] if g in self.R): rest.append(x); continue
            to = self.steps_for(i, x)
            if not to: code.append((i, x)); continue
            if self.r["sent"].get(f"{a['id']}>{','.join(to)}", 0) >= ROUNDS: over.append((i, x))
            elif not x.get("pieces") and any(len(self.pieces(k)) > 1 for k in to): lost.append((i, x))      # never guessed from its words
            else: send.setdefault((i, tuple(to)), []).append(x)
        return send, over, rest, code, lost
    def sends(self, a, issues):
        with self.lock: return bool(self.routes(a, issues)[0])
    def found(self, k, job, issues, said):
        """-> was something sent back?"""
        a = job.agent; L = [x for x in issues if isinstance(x, dict) and str(x.get("problem") or "").strip()]; one = lambda x: (f"{x['at']} s: " if x.get("at") not in (None, "") else "") + str(x["problem"]).strip(); names = lambda P: ", ".join(dict.fromkeys(self.A[i]["name"] for i, _ in P)); lines = lambda P: "\n".join(f"- {one(x)}" for x in P[:12])
        if not L: return False
        if a["finds"] == "tell_me": self.say(a["name"], (said + "\n" if said else "") + "\n".join(f"- {one(x)}" + (f" Proposal: {x['fix']}" if x.get("fix") else "") for x in L[:12]), news="told"); return False
        send, over, rest, code, lost = self.routes(a, L); astray = lambda x: f" (it named {', '.join(x['astray'])}, which is not there)" if x.get("astray") else ""; to_whom = lambda i, P: self.A[i]["name"] + (": " + ("every piece" if any(x["pieces"] == "all" for x in P) else ", ".join(dict.fromkeys(y for x in P for y in x["pieces"]))) if all(x.get("pieces") for x in P) else "")
        for (i, to), P in send.items():
            x = f"{a['id']}>{','.join(to)}"; self.r["sent"][x] = self.r["sent"].get(x, 0) + 1; T = [{**{y: p.get(y) for y in ("at", "item", "problem", "fix", "pieces") if p.get(y) not in (None, "")}, "id": uuid.uuid4().hex[:8], **({"shared": True} if len(to) > 1 else {})} for p in P]
            for p in T: self.r["mending"][p["id"]] = {"from": k, "steps": list(to), "new": False, "said": "", "problem": p["problem"]}
            for s in to: self.recheck(s, problems=T)
            self.r["went_back"] = (self.r["went_back"] + [{"by": a["id"], "to": i, "problems": [str(p["problem"])[:300] for p in T[:6]]}])[-40:]
            if i not in self.r["backs"]: self.r["backs"].append(i)
            for d in self.downstream([g for s in to for g in self.gives(s)]):
                if self.S[d]["state"] == "done": self.recheck(d)
                if self.S[d]["state"] in ("check", "working"): self.S[d].setdefault("pend", {})["sent"] = True      # what changes there now changes because of a reviewer
            self.say(a["name"], "\n".join(one(x) + astray(x) for x in P[:6]) + f"\nI sent it back to {to_whom(i, P)}. Nothing for you to do.")
        if over: self.say(a["name"], f"Still there after two corrections, so I do not send it back again:\n{lines([x for _, x in over])}\nIt stays like this unless you write a note on the work of {names(over)}.")
        if code: self.say(a["name"], f"Seen, not sent back, because the work of {names(code)} is made by code, which cannot read a fault:\n{lines([x for _, x in code])}")
        if rest: self.say(a["name"], "Seen, not sent back:\n" + lines(rest))
        if lost: self.say(a["name"], f"Seen, not sent back, because I did not say which pieces of the work of {names(lost)} it is about, so nobody did anything again:\n" + "\n".join(f"- {one(x)}{astray(x)}" for _, x in lost[:12]) + f"\nIt stays like this unless you write a note on the work of {names(lost)}.")
        return bool(send)
    def mended(self, k, job, new, said):
        """work that was sent back is done: was anything changed? What came back as it was goes before the reviewer once more, who then insists or lets it be"""
        left = {}
        for p in job.problems:
            m = self.r["mending"].get(p.get("id"))
            if not m: continue
            m["steps"] = [x for x in m["steps"] if x != k and x in self.S]; m["new"] = m["new"] or bool(new); m["said"] = said or m["said"]
            if m["steps"]: continue
            del self.r["mending"][p["id"]]
            if not m["new"]: left.setdefault(m["from"], []).append({"who": job.agent["name"], "problem": m["problem"], "said": m["said"]})
        for f, L in left.items():
            t = "I was sent this back and left my work as it is" + (f" ({L[0]['said']})" if L[0]["said"] else "") + ":\n" + "\n".join(f"- {x['problem']}" for x in L[:12])
            if f in self.S: self.recheck(f, left=L); t += f"\n{self.split(f)[0]['name']} looks at it once more."
            self.say(job.agent["name"], t)
        was = [self.Q[g]["name"] for g in new if self.Q[g]["gate"] and not self.R[g].get("wait") and self.R[g]["state"] != "approval"]
        if was: self.say(job.agent["name"], f"{', '.join(was)}, which you had approved, was changed because a reviewer sent it back. It does not wait for you again: write a note on it if you want it otherwise.")
    def pass_on(self, k, job, issues, said):
        """the owner's note on what a reviewer gave: it says whose work the note is about, and the note goes there, as his"""
        a, sent = job.agent, []
        for x in self.r["notes"]:
            if x["id"] in [y["id"] for y in job.notes]: x["open"] = False
        first = next((x for x in self.r["notes"] if x["id"] in [y["id"] for y in job.notes]), {}); far = {y: first[y] for y in ("reach", "when", "reason") if first.get(y)}
        for p in issues:
            i = self.who(p.get("agent"), self.may_get_back(a)) if isinstance(p, dict) else None
            K = [f"{i}.{n}" for n in reversed(range(len(self.A[i]["steps"])))] if i else []; K = [q for q in K if self.hears(q)]; K = [q for q in K if [q] == self.steps_for(i, p)] or K      # the step it names, else the last one that reads notes
            on = next((g for q in K for g in self.gives(q) if self.R[g]["v"] and self.Q[g]["kind"] != "log"), None)
            if not on: continue
            at = p.get("at") if isinstance(p.get("at"), (int, float)) else None; text = f"{str(p.get('problem') or '').strip()} {str(p.get('fix') or '').strip()}".strip()
            x = {"id": uuid.uuid4().hex[:8], "on": on, "at": at, "text": text, "open": True, **far, **({"pieces": p["pieces"]} if p.get("pieces") else {})}; self.r["notes"].append(x); self.keep_rule(i, x); self.R[on]["notes"].append({"text": text, "at": at, "v": self.R[on]["v"]})
            self.S["{}.{}".format(*self.maker_of[on])].setdefault("pend", {}).setdefault("notes", []).append({y: x[y] for y in ("id", "on", "at", "text", "pieces") if y in x}); self.count_anew(lambda who, steps, k2="{}.{}".format(*self.maker_of[on]): k2 in steps, ["{}.{}".format(*self.maker_of[on])]); sent.append(self.A[i]["name"])
        self.say(a["name"], (said + "\n" if said else "") + (f"Your note went to {', '.join(dict.fromkeys(sent))}." if sent else "I found nobody whose work this note is about. Click the thing it is about and write it there."))
    def settle(self):
        """is it finished?"""
        Z = self.r["asleep"]; S = {k: s for k, s in self.S.items() if k not in Z and k != UPDATES}; R = {i: r for i, r in self.R.items() if i not in Z}
        left = [k for k in self.order() if k in S and S[k]["state"] == "left"]
        if self.r["hold"] and any((s.get("pend") or {}).get("notes") for s in S.values()): return      # his note waits at the ceiling: that is not the end
        if S and all(s["state"] in ("done", "left") for s in S.values()) and all(r["state"] == "ready" or r["state"] == "empty" and (self.loose(i) or (m_ := "{}.{}".format(*self.maker_of[i])) in left or self.quiet(m_)) for i, r in R.items()):
            self.r["hold"] = None; self.answered("ceiling", None); self.record(); self.r["state"] = "finished"; self.r["ended"] = True; self.r["backs"] = []; self.r["sent"].clear(); self.r["mending"].clear(); last = [k for k in self.order() if not self.quiet(k)][-1]; self.say("Video", "The video ends here, as you chose. Left out: " + ", ".join(dict.fromkeys(self.split(k)[0]["name"] for k in left)) + ".", news="finished") if left else self.say(self.split(last)[0]["name"], "The video is finished. To change something, click what it is about (a resource, an agent or a moment on the timeline) and write your note.", news="finished")
            threading.Thread(target=self.rest, daemon=True).start()
            if self.not_yet(): threading.Timer(.5, self.up_to_date).start()    # by itself, for now (his word)
        elif S and not self.wrong and not self.r["hold"] and not any(s["state"] in ("working", "failed") or s["state"] == "waits" and s["waits"]["for"] != "request" for s in S.values()) and not any(r["state"] in ("approval", "give") for r in R.values()):      # nobody works, nobody is asked, and it is not finished: that is never left without a word
            T = [f"- {self.split(k)[0]['name']} waits for {', '.join(L)}" for k in self.order() if k in S and S[k]["state"] != "done" and (L := [self.Q[x]["name"] for x in self.needs(k) if not self.settled(x)])]
            self.r["state"] = "stopped"; self.say("Video", "The work cannot go on: what is left waits for each other.\n" + "\n".join(T[:12]) + "\nChange the drawing of the skill, then press Run.", news="stuck")
