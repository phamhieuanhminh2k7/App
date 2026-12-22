# The run of ONE video through a skill of format 2 (engine/flow_skill.py): any workflow the builder can draw. This file is only the rules of
# a run; what an agent or a tool really does is engine/flow_work.py and engine/flow_tools.py (a "maker": it gets a Job, it gives back contents).
#   a step starts when all it reads is ready; several run at once; a note goes to the step that made the thing and its new version waits for the
#   owner, always; on his yes everything finished after it adjusts, without asking; a reviewer sends work back by itself; a step that breaks is
#   tried once more, then it stops with a plain reason and "go on" starts it again. Nothing asks before it spends credits.
# Kept in the video's own folder: flow.json (the state) and flow/<resource>/v<n>.json (every version of every resource).
import os, re, sys, json, time, uuid, threading
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import safe, credits as C, flow_skill as FS
ROUNDS = 2                                                                    # how often a reviewer may send work back by itself, until the owner did something again
SAYS = 300
class Stopped(RuntimeError): pass
class Broke(RuntimeError):
    """a step that cannot go on, in plain words. final: trying again at once would not help (a daily limit)"""
    def __init__(self, why, final=False): super().__init__(why); self.final = final
class Refused(ValueError): pass
def clock(t): t = float(t); return f"{int(t // 60)}:{int(t % 60):02d}"

def content(text="", files=(), data=None, none=False):
    """what one version of a resource holds"""
    return {"text": str(text or ""), "files": [str(f).replace("\\", "/") for f in files], **({"data": data} if data is not None else {}), **({"none": True} if none else {})}
def is_none(text):
    """a list that asks for nothing: "- none" and no quoted line"""
    L = [re.sub(r"^[\s>*#-]+", "", l).strip() for l in str(text or "").splitlines()]; L = [l for l in L if l]
    return not L or (any(re.match(r"(none|nothing)\b", l, re.I) for l in L) and not any('"' in l for l in L))

class Job:
    """one step at work: everything a maker needs, and how it tells how far it is"""
    def __init__(self, run, a, n, mode, used, pend, attempt):
        self.run, self.agent, self.n, self.mode, self.used, self.attempt = run, a, n, mode, used, attempt; self.id = uuid.uuid4().hex[:8]; self.key = f"{a['id']}.{n}"; self.step = a["steps"][n]; self.halt = threading.Event(); self.procs = []
        self.notes, self.problems, self.again, self.missing, self.before = pend.get("notes") or [], pend.get("problems") or [], bool(pend.get("again")), pend.get("missing") or [], pend.get("before") or {}; self.t0 = time.time()
        self.gives = list(self.step["gives"]); self.targets = [x for x in dict.fromkeys(x["on"] for x in self.notes) if x in self.gives]
    def earlier(self, rid):
        """what this step gave before -> content or None"""
        r = self.run.R.get(rid); return self.run.load_content(rid, r["v"]) if r and r["v"] else None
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
    def spend(self, dollars, by=None):
        """at once, so what a step cost is right also when it breaks"""
        with self.run.lock:
            s = self.run.S.get(self.key)
            if s is not None and dollars: s["credits"] = round(s["credits"] + C.credits(dollars, by or self.agent["model"] or "default"), 2)
        self.run.tell()
    def check(self):
        if self.halt.is_set(): raise Stopped("stopped")

class FlowRun:
    def __init__(self, folder, maker, tell=lambda o: None, name=None, start=None):
        """folder: the video's own. maker(job) -> {resource id: content, "issues": [...], "said": text}. tell(event)"""
        self.folder, self.maker, self.out = os.path.abspath(folder), maker, tell; self.name = name or "projects/" + os.path.basename(self.folder); self.lock = threading.RLock(); self.jobs = {}; self.sent = 0.0; self.later = None; self.closed = []      # closed: what to call when the run rests
        d = start or safe.read_json(self.file(), {}) or {}; self.d = d; self.d.setdefault("materials", []); r = d.setdefault("run", {}); self.r = r
        for k, v in (("state", "new"), ("resources", {}), ("steps", {}), ("notes", []), ("backs", []), ("says", [])): r.setdefault(k, v)
        self.R, self.S = r["resources"], r["steps"]; self.skill = None; self.stamp = None; self.wrong = ""
        if any(s["state"] == "working" for s in self.S.values()):              # the app was closed in the middle of paid work: it does not start again by itself
            for k, s in self.S.items():
                if s["state"] == "working": s["t0"] = None; self.put_back(k)
            if r["state"] == "running": r["state"] = "stopped"
        self.refresh()
    # ---------- the file, and the skill as it is now ----------
    def file(self): return os.path.join(self.folder, "flow.json")
    def save(self):
        with self.lock:
            if os.path.isdir(self.folder) and not self.d.get("old"): safe.write_json(self.file(), self.d)
    def content_file(self, rid, v): return os.path.join(self.folder, "flow", rid, f"v{v}.json")
    def load_content(self, rid, v): return safe.read_json(self.content_file(rid, v)) if v else None
    def store(self, rid, c):
        r = self.R[rid]; r["v"] += 1; safe.write_json(self.content_file(rid, r["v"]), c); return r["v"]
    def refresh(self):
        """the skill may be changed while a video runs: new boxes come in empty, what is gone is forgotten, the state of the rest stays"""
        with self.lock:
            try:
                f = FS.path(self.d.get("skill") or ""); st = (f, os.stat(f).st_mtime_ns, self.d.get("branch"))
                if st == self.stamp: return
                d = FS.read(self.d["skill"]); o = FS.on(d, self.d.get("branch")); self.wrong = "" if d["trusted"] else f"the file of the skill '{d['name']}' was changed outside the app: it does not run"; self.stamp = st
            except (OSError, FS.SkillError) as e:
                self.wrong = str(e); self.skill = self.skill or {"resources": [], "agents": []}; return
            self.skill = o; self.A = {a["id"]: a for a in o["agents"]}; self.Q = {r["id"]: r for r in o["resources"]}; self.maker_of = {g: (a["id"], n) for a in o["agents"] for n, s in enumerate(a["steps"]) for g in s["gives"]}
            for i in self.Q: self.R.setdefault(i, {"state": "empty", "v": 0, "notes": []})
            for i in [i for i in self.R if i not in self.Q]: del self.R[i]
            keys = [f"{a['id']}.{n}" for a in o["agents"] for n in range(len(a["steps"]))]
            for k in keys: self.S.setdefault(k, {"state": "todo", "mode": "", "now": "", "progress": 0, "credits": 0, "seconds": 0, "error": ""})
            for k in [k for k in self.S if k not in keys]: self.halt_job(k); del self.S[k]
            self.N = {k: FS.needs(o, *self.split(k)) for k in keys}
            for k in keys:                                                     # a line drawn after the step was done: it is asked for what is missing
                s, new = self.S[k], [g for g in self.step(k)["gives"] if not self.R[g]["v"]]
                if s["state"] == "done" and new: s["state"] = "check"; s.setdefault("pend", {})["missing"] = new
    def step(self, key): i, n = key.rsplit(".", 1); return self.A[i]["steps"][int(n)]
    def split(self, key): i, n = key.rsplit(".", 1); return self.A[i], int(n)
    def needs(self, key): return self.N[key]
    def order(self): return [f"{a['id']}.{n}" for a in sorted(self.skill["agents"], key=lambda a: (a["x"], a["y"])) for n in range(len(a["steps"]))]
    def loose(self, rid): return rid not in self.maker_of                      # nobody makes it: the owner gives it
    # ---------- telling ----------
    def view(self):
        with self.lock:
            return json.loads(json.dumps({"state": "finished" if self.d.get("old") else self.r["state"], "credits": round(sum(s["credits"] for s in self.S.values())), "resources": {i: {"state": r["state"], "v": r["v"], "notes": r["notes"]} for i, r in self.R.items()},
                    "steps": {k: {**{x: s[x] for x in ("state", "mode", "now", "progress", "error")}, "credits": round(s["credits"]), "seconds": round(s["seconds"] + (time.time() - s["t0"] if s["state"] == "working" and s.get("t0") else 0))} for k, s in self.S.items()},
                    "notes": self.r["notes"], "back": (self.r["backs"] or [None])[0], "says": [{k: x.get(k) for k in ("id", "who", "text", "ask", "done", "at")} for x in self.r["says"]], **({"wrong": self.wrong} if self.wrong else {})}))
    def tell(self, now=False):
        """at most about three times a second; the last state always goes out"""
        with self.lock:
            left = 0.35 - (time.time() - self.sent)
            if not now and left > 0:
                if not self.later: self.later = threading.Timer(left, self.tell, (True,)); self.later.daemon = True; self.later.start()
                return
            self.sent = time.time(); self.later = None; v = self.view()
        self.out({"type": "flow", "video": self.name, "run": v})
    def say(self, who, text, ask=None):
        x = {"id": uuid.uuid4().hex[:8], "who": who, "text": str(text)[:6000], "ask": ask, "done": ask is None, "at": round(time.time(), 2)}; self.r["says"].append(x); del self.r["says"][:-SAYS]; return x
    def answered(self, kind, what):
        for x in self.r["says"]:
            if x["ask"] and not x["done"] and x["ask"]["kind"] == kind and what in (x["ask"].get("resource"), x["ask"].get("agent")): x["done"] = True
    def changed(self): self.save(); self.tell()
    def status(self):
        """the video's word in the list: new | working | waits | stopped | failed | finished"""
        st = self.r["state"]
        if st != "running": return st
        if any(r["state"] in ("approval", "give") for r in self.R.values()): return "waits"
        if any(s["state"] == "working" for s in self.S.values()): return "working"
        return "failed" if any(s["state"] == "failed" for s in self.S.values()) else "working"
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
        s = self.S[k]
        if s["state"] == "done": s["state"] = "check"
        if s["state"] == "check":
            for g in self.step(k)["gives"]:
                if self.R[g]["state"] == "ready": self.R[g]["state"] = "check"
        p = s.setdefault("pend", {})
        for x, v in pend.items(): p[x] = (p.get(x) or []) + v if isinstance(v, list) else v
    # ---------- the owner's hands ----------
    def open(self):
        self.refresh()
        if self.d.get("old"): raise Refused("this video was made before the new workflow: it can be looked at and changed in its chat; for the workflow start a new video")
        if self.wrong: raise Refused(self.wrong)
    def wake(self):
        """anything he does goes on with the run"""
        self.r["state"] = "running"; self.pump()
    def start(self):
        with self.lock:
            self.open()
            if not self.S: raise Refused("this skill has no agents yet")
            if self.r["state"] != "finished": self.wake()
    def stop(self):
        with self.lock:
            if self.r["state"] != "running": return
            self.r["state"] = "stopped"
            for k in list(self.S): self.halt_job(k); self.put_back(k)
            self.changed()
        self.rest()
    def halt_job(self, k):
        j = self.jobs.pop(k, None)
        if j:
            j.halt.set()
            for kill in list(j.procs):
                try: kill()
                except Exception as e: print("flow: stop", repr(e), flush=True)
    def put_back(self, k):
        """a step that did not end stands where it stood before it started"""
        s = self.S[k]
        if s["state"] != "working": return
        s.update(state=s.pop("prev", "todo"), now="", progress=0, job=None, tries=0, pend=s.pop("held", {}), seconds=round(s["seconds"] + (time.time() - s["t0"] if s.get("t0") else 0), 1), t0=None); self.gives_back(k)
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
            words = str(materials.get("text") or "").strip() if isinstance(materials, dict) else None
            if words is not None:
                if not words or q["kind"] not in ("text", "list"): raise Refused(f"{q['name']} needs {'words' if not words else 'a file'}")
                c = content(words); r["given"] = None
            elif materials is None: c = content("(gone without: the owner has none)", none=True); r["given"] = None
            else:
                ids = [materials] if not isinstance(materials, list) else materials; M = {m["id"]: m for m in self.d["materials"]}
                if not ids or any(i not in M for i in ids): raise Refused("this is not in the video's materials")
                more = q.get("asked_by") if add is None else add                    # what was asked for in the middle comes clip by clip; the first recording is one
                if not q.get("asked_by") and r["v"] and r.get("given") != ids and any(self.S[k]["state"] in ("done", "check", "working") for k in self.downstream([rid])): raise Refused(f"{q['name']} is used already: start a new video for another one")
                old = (r.get("given") or []) if more and r["state"] == "ready" else []; ids = list(dict.fromkeys(old + ids))
                if r["v"] and r.get("given") == ids and r["state"] == "ready": return self.wake() if self.r["state"] != "new" else None
                r["given"] = ids; c = content(self.given_text(q, [M[i] for i in ids]), [M[i]["path"] for i in ids], {"materials": ids})
            self.store(rid, c); r["state"] = "ready"; r["asked_v"] = self.R[q["asked_by"]]["v"] if q.get("asked_by") else 0; self.answered("give", rid); self.r["rounds"] = 0
            for k in self.downstream([rid]): self.S[k]["state"] == "done" and self.recheck(k)
            if self.r["state"] == "new": self.changed()                       # the first thing given does not start the run: Run does
            else: self.wake()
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
            r["state"] = "ready"; r.pop("wait", None); self.answered("approve", rid); group = [rid, *(g for g in r.pop("with", []) if g in self.R)]; self.r["rounds"] = 0
            for g in group[1:]:
                if self.R[g]["state"] == "check" and self.S["{}.{}".format(*self.maker_of[g])]["state"] == "done": self.R[g]["state"] = "ready"
            if r.pop("after_note", None):
                for x in self.r["notes"]:
                    if x["on"] == rid and x["open"] and x.get("done"): x["open"] = False
                D = [k for k in self.downstream(group) if self.S[k]["state"] in ("done", "check")]
                for k in D: self.recheck(k)
                if D: self.say("Video", "Passed on. These keep their work and only adjust to the change: " + ", ".join(dict.fromkeys(self.split(k)[0]["name"] for k in D)) + ".")
                else: self.say("Video", "Passed on.")
            self.wake()
    def note(self, on, text, at=None):
        """his words about a thing go to the step that made it"""
        with self.lock:
            self.open(); text = str(text or "").strip()[:4000]
            if not text: raise Refused("write the note first")
            if on in self.A: on = next((g for s in self.A[on]["steps"] for g in s["gives"] if self.R[g]["v"]), on)
            if on not in self.R: raise Refused("click what your note is about: a resource, an agent or a moment on the timeline")
            if self.loose(on): raise Refused(f"{self.Q[on]['name']} is yours: give another one instead of a note")
            r, (i, n) = self.R[on], self.maker_of[on]; k = f"{i}.{n}"
            if not r["v"]: raise Refused(f"{self.Q[on]['name']} is not made yet, so there is nothing to change")
            at = round(float(at), 2) if isinstance(at, (int, float)) and not isinstance(at, bool) else None
            x = {"id": uuid.uuid4().hex[:8], "on": on, "at": at, "text": text, "open": True}; self.r["notes"].append(x); r["notes"].append({"text": text, "at": at, "v": r["v"]}); self.r["rounds"] = 0
            self.say("you", (f"{clock(at)} · " if at is not None else "") + text); self.answered("approve", on)
            self.S[k].setdefault("pend", {}).setdefault("notes", []).append({k2: x[k2] for k2 in ("id", "on", "at", "text")}); self.wake(); return x["id"]
    def again(self, agent):
        """this agent's work once more from its first step; what comes after it adjusts"""
        with self.lock:
            self.open(); a = self.A.get(agent)
            if not a: raise Refused("there is no such agent in this workflow")
            keys = [f"{agent}.{n}" for n in range(len(a["steps"]))]
            if any(self.S[k]["state"] == "working" for k in keys): raise Refused(f"{a['name']} is at work")
            if any(self.S[k]["state"] == "failed" for k in keys): return self.go_on(agent)
            first = keys[0]
            if self.S[first]["state"] in ("done", "check"):
                self.S[first]["state"] = "todo"; self.S[first].setdefault("pend", {})["again"] = True
                for g in self.step(first)["gives"]:
                    if self.R[g]["state"] in ("ready", "approval"): self.R[g]["state"] = "check"; self.answered("approve", g)
                    self.R[g].pop("after_note", None); self.R[g].pop("wait", None)
                for k in self.downstream([g for k in keys for g in self.step(k)["gives"]]):
                    if k != first: self.recheck(k)
                for k in keys[1:]: self.recheck(k)
            self.r["rounds"] = 0; self.wake()
    def go_on(self, agent):
        with self.lock:
            self.open(); L = [k for k in self.S if k.rsplit(".", 1)[0] == agent and self.S[k]["state"] == "failed"]
            for k in L: self.S[k].update(state=self.S[k].pop("prev", "todo"), error="", now=""); self.S[k].pop("tries", None)
            self.answered("go_on", agent); self.wake()
    # ---------- the run itself ----------
    def can(self, k):
        s = self.S[k]; a, n = self.split(k); notes = (s.get("pend") or {}).get("notes")
        if s["state"] == "done" and not notes or s["state"] not in ("todo", "check", "done"): return False
        others = [self.S[f"{a['id']}.{m}"]["state"] for m in range(len(a["steps"])) if m != n]
        if "working" in others or (n and any(self.S[f"{a['id']}.{m}"]["state"] != "done" for m in range(n))): return False      # an agent does one thing at a time, in its order
        if notes and any(self.R[x["on"]]["state"] == "making" for x in notes if x["on"] in self.R): return False
        return all(self.R[x]["state"] == "ready" for x in self.needs(k))
    def pump(self):
        """starts everything that can start"""
        with self.lock:
            if self.r["state"] != "running": return
            self.refresh(); again = not self.wrong
            while again:
                again = False; self.ask()
                for k in self.order():
                    if self.can(k): again = self.begin(k) or again
            self.settle(); self.changed()
    def ask(self):
        """what the owner has to give: from the start when nobody asks for it, else once the thing that asks is ready"""
        for i, q in self.Q.items():
            r = self.R[i]
            if not self.loose(i) or not (any(i in self.needs(k) for k in self.S)): continue
            by = q.get("asked_by")
            if by:
                b = self.R[by]
                if b["state"] != "ready" or (r["state"] in ("ready", "give") and r.get("asked_v") == b["v"]): continue
                c = self.load_content(by, b["v"]) or content(none=True); had = r["state"] == "ready"; r["asked_v"] = b["v"]
                if c.get("none") or is_none(c["text"]):
                    if had: continue
                    self.store(i, content("(nothing was asked for)", none=True)); r["state"] = "ready"; continue
                who = self.A[self.maker_of[by][0]]["name"] if by in self.maker_of else "Video"; r["state"] = "give"; self.answered("give", i)
                self.say(who, (f"The request for {q['name']} changed.\n" if had else f"{q['name']} is needed. The rest goes on meanwhile.\n") + c["text"].strip()[:3000], {"kind": "give", "resource": i})
            elif r["state"] == "empty": r["state"] = "give"; self.say("Video", f"{q['name']} is needed.", {"kind": "give", "resource": i})
    def begin(self, k):
        """-> True when it was done at once (nothing it reads has changed, or there is nothing to work on)"""
        s = self.S[k]; a, n = self.split(k); pend = s.pop("pend", None) or {}; used = {x: self.R[x]["v"] for x in self.needs(k)}; made = any(self.R[g]["v"] for g in self.step(k)["gives"]) or s.get("ran")
        notes = [x for x in pend.get("notes") or [] if x["on"] in self.step(k)["gives"]]; mode = "note" if notes else "adjust" if s["state"] in ("check", "done") and made else ""
        if mode == "adjust" and not pend.get("problems") and s.get("used") == used and not pend.get("missing"):
            s.update(state="done", mode="")
            for g in self.step(k)["gives"]:
                if self.R[g]["state"] == "check": self.R[g]["state"] = "ready"
            self.back_done(a["id"]); return True
        reads = [x for x in a["reads"]]
        if not mode and reads and all((self.load_content(x, used[x]) or {}).get("none") for x in reads):      # everything it reads was gone without: nothing to work on, nothing to pay
            for g in self.step(k)["gives"]: self.store(g, content("(none)", none=True)); self.R[g]["state"] = "ready"
            s.update(state="done", used=used, ran=True, mode=""); return True
        prev = "todo" if s["state"] == "todo" else "check"; s.update(prev=prev, state="working", mode=mode, now="", progress=0, error="", t0=time.time(), tries=s.get("tries", 0) + 1, held=dict(pend))
        job = Job(self, a, n, mode, used, {**pend, "notes": notes, "before": s.get("used") or {}}, s["tries"]); s["job"] = job.id; self.jobs[k] = job
        for g in self.step(k)["gives"]:
            r = self.R[g]
            if mode != "note" or g in job.targets:
                if r["state"] == "approval": r["wait"] = True
                r.update(was=r["state"] if r["state"] != "making" else r.get("was"), state="making", by=k)
        threading.Thread(target=self.work, args=(k, job), daemon=True).start(); return False
    def work(self, k, job):
        while True:
            why = None
            try: out = self.maker(job) or {}
            except Stopped: return self.dropped(k, job)
            except Broke as e: why, final = str(e), e.final
            except safe.LimitReached as e: why, final = "the usage limit of your Claude plan is reached" + (f"; it is free again at {e.until()}" if e.until() else ""), True
            except Exception as e:
                if job.halt.is_set(): return self.dropped(k, job)
                if type(e) is not RuntimeError: import traceback; traceback.print_exc()
                why, final = str(e) or type(e).__name__, False
            if job.halt.is_set(): return self.dropped(k, job)
            if why is None and (lack := [self.Q[g]["name"] for g in job.gives if g in self.R and out.get(g) is None and not self.R[g]["v"]]): why, final = f"it did not give {', '.join(lack)}", False
            if why is None:
                try: return self.finish(k, job, out)
                except Exception as e: import traceback; traceback.print_exc(); why, final = f"what it made could not be kept ({e})", True
            if final or job.attempt > 1 or job.agent["breaks"] != "retry_once": return self.fail(k, job, why)
            job.attempt += 1; print("flow: once more", k, why, flush=True)
            try: job.tell("Tries once more", 0)
            except Stopped: return self.dropped(k, job)
    def dropped(self, k, job):
        with self.lock:
            if self.jobs.get(k) is job: del self.jobs[k]
    def mine(self, k, job): s = self.S.get(k); return s is not None and s.get("job") == job.id and s["state"] == "working" and not job.halt.is_set()
    def fail(self, k, job, why):
        with self.lock:
            if not self.mine(k, job): return
            del self.jobs[k]; s = self.S[k]; why = " ".join(str(why).split())[:600]; s.update(state="failed", error=why, now="", job=None, seconds=round(s["seconds"] + time.time() - s["t0"], 1), t0=None, pend=s.pop("held", {}))
            self.gives_back(k); self.say(job.agent["name"], f"I stopped: {why}.".replace("..", "."), {"kind": "go_on", "agent": job.agent["id"]}); self.pump(); self.changed()
    def finish(self, k, job, out):
        with self.lock:
            if not self.mine(k, job) or k not in self.S: return
            s = self.S[k]; new = []; said = " ".join(str(out.get("said") or "").split())[:400]
            for g in job.gives:
                if g not in self.R: continue
                c, r = out.get(g), self.R[g]; old = self.load_content(g, r["v"]) if r["v"] else None
                if c is not None and (old is None or any(old.get(x) != c.get(x) for x in ("text", "files", "data", "none"))): self.store(g, c); new.append(g)
            del self.jobs[k]; s.update(state="done", now="", progress=1, job=None, used=job.used, ran=True, seconds=round(s["seconds"] + time.time() - s["t0"], 1), t0=None, tries=0); s.pop("held", None); s.pop("prev", None); asks = []
            if job.mode == "note" and job.agent["finds"]: self.pass_on(k, job, out.get("issues") or [], said)
            elif job.mode == "note":
                rest = [g for g in new if g not in job.targets]
                for x in self.r["notes"]:
                    if x["id"] in [y["id"] for y in job.notes]: x["done"] = True
                for g in job.targets:
                    r = self.R[g]; r.update(state="approval", after_note=True); r["with"] = list(dict.fromkeys((r.get("with") or []) + rest))
                    asks.append((g, f"Done with your note. I kept the rest of my work and changed only what the note touches. {self.Q[g]['name']} v{r['v']} waits for your approval before anything goes on." if g in new else f"I read your note and left {self.Q[g]['name']} as it is" + (f": {said}" if said else ".") + " It waits for your approval."))
                for g in rest:
                    if self.R[g]["state"] == "ready": self.R[g]["state"] = "check"
            for g in job.gives:
                r = self.R[g]; r.pop("was", None); r.pop("by", None)
                if job.mode == "note" and not job.agent["finds"]: continue
                if r.pop("wait", None) or (self.Q[g]["gate"] and job.mode == ""): r["state"] = "approval"; asks.append((g, f"{self.Q[g]['name']}{' v' + str(r['v']) if r['v'] > 1 else ''} is ready. I stop here until you approve it."))
                else: r["state"] = "ready"
            for g, t in asks: self.answered("approve", g); self.say(job.agent["name"], t, {"kind": "approve", "resource": g})
            s["mode"] = ""; self.back_done(job.agent["id"])
            if out.get("issues") is not None and job.agent["finds"] and job.mode != "note": self.found(k, job, out["issues"], said)
            if s["state"] == "done" and any(self.R[x]["v"] != v for x, v in job.used.items() if x in self.R): self.recheck(k)      # what it read was changed while it worked
            self.pump(); self.changed()
    # ---------- a reviewer ----------
    def back_done(self, aid):
        if aid in self.r["backs"] and all(self.S[f"{aid}.{n}"]["state"] == "done" for n in range(len(self.A[aid]["steps"]))): self.r["backs"].remove(aid)
    def may_get_back(self, a):
        """the agents a reviewer may send work back to: the lines drawn, else everybody whose work it reads, over any road"""
        if a["back"]: return [x for x in a["back"] if x in self.A]
        mine = {g for s in a["steps"] for g in s["gives"]}; return [b["id"] for b in self.skill["agents"] if b["id"] != a["id"] and FS.made_from(self.skill, b) & mine]
    def who(self, name, among):
        """an agent by its id or name, however the reviewer wrote it"""
        n = re.sub(r"[^a-z0-9]", "", str(name or "").lower()); L = [(re.sub(r"[^a-z0-9]", "", x), i) for i in among for x in (i, self.A[i]["name"])]
        return next((i for x, i in L if x == n), None) or next((i for x, i in L if n and len(n) > 3 and (x.startswith(n) or n.startswith(x))), None)
    def found(self, k, job, issues, said):
        a = job.agent; L = [x for x in issues if isinstance(x, dict) and str(x.get("problem") or "").strip()]; one = lambda x: (f"{x['at']} s: " if x.get("at") not in (None, "") else "") + str(x["problem"]).strip()
        if not L: return
        if a["finds"] == "tell_me": self.say(a["name"], (said + "\n" if said else "") + "\n".join(f"- {one(x)}" + (f" Proposal: {x['fix']}" if x.get("fix") else "") for x in L[:12])); return
        by, rest = {}, []
        for x in L:
            i = self.who(x.get("agent"), self.may_get_back(a)); last = f"{i}.{len(self.A[i]['steps']) - 1}" if i else None
            (by.setdefault(i, []) if i and self.S[last]["state"] in ("done", "check") else rest).append(x)
        if by and self.r.get("rounds", 0) >= ROUNDS: self.say(a["name"], "Still there after two corrections, so I do not send it back again:\n" + "\n".join(f"- {one(x)}" for P in by.values() for x in P[:12])); return
        for i, P in by.items():
            last = f"{i}.{len(self.A[i]['steps']) - 1}"; self.recheck(last, problems=[{x: p.get(x) for x in ("at", "item", "problem", "fix") if p.get(x) not in (None, "")} for p in P])
            if i not in self.r["backs"]: self.r["backs"].append(i)
            for d in self.downstream(self.step(last)["gives"]):
                if self.S[d]["state"] == "done": self.recheck(d)
            self.say(a["name"], "\n".join(one(x) for x in P[:6]) + f"\nI sent it back to {self.A[i]['name']}. Nothing for you to do.")
        if by: self.r["rounds"] = self.r.get("rounds", 0) + 1; self.recheck(k)
        if rest: self.say(a["name"], "Seen, not sent back:\n" + "\n".join(f"- {one(x)}" for x in rest[:12]))
    def pass_on(self, k, job, issues, said):
        """the owner's note on what a reviewer gave: it says whose work the note is about, and the note goes there, as his"""
        a, sent = job.agent, []
        for x in self.r["notes"]:
            if x["id"] in [y["id"] for y in job.notes]: x["open"] = False
        for p in issues:
            i = self.who(p.get("agent"), self.may_get_back(a)) if isinstance(p, dict) else None
            on = next((g for s in reversed(self.A[i]["steps"]) for g in s["gives"] if self.R[g]["v"] and self.Q[g]["kind"] != "log"), None) if i else None
            if not on: continue
            at = p.get("at") if isinstance(p.get("at"), (int, float)) else None; text = f"{str(p.get('problem') or '').strip()} {str(p.get('fix') or '').strip()}".strip()
            x = {"id": uuid.uuid4().hex[:8], "on": on, "at": at, "text": text, "open": True}; self.r["notes"].append(x); self.R[on]["notes"].append({"text": text, "at": at, "v": self.R[on]["v"]})
            self.S["{}.{}".format(*self.maker_of[on])].setdefault("pend", {}).setdefault("notes", []).append({y: x[y] for y in ("id", "on", "at", "text")}); sent.append(self.A[i]["name"])
        self.say(a["name"], (said + "\n" if said else "") + (f"Your note went to {', '.join(dict.fromkeys(sent))}." if sent else "I found nobody whose work this note is about. Click the thing it is about and write it there."))
    def settle(self):
        """is it finished?"""
        if self.S and all(s["state"] == "done" for s in self.S.values()) and all(r["state"] == "ready" or (self.loose(i) and r["state"] == "empty") for i, r in self.R.items()):
            self.r["state"] = "finished"; self.r["backs"] = []; last = self.order()[-1]; self.say(self.split(last)[0]["name"], "The video is finished. To change something, click what it is about (a resource, an agent or a moment on the timeline) and write your note.")
            threading.Thread(target=self.rest, daemon=True).start()
