# One run of a skill's workflow (skills/<Name>.skill) through the ONE crew engine (engine/crew.py): one agent per box, in the order of
# the links, each on its own model with its own skill text as its instructions. No subagents, no copies per part, no critics.
# Code does what needs no thinking, as the agents' tools: the code check of the script, the voice service and the word times, laying
# the allocator's slots (cut-outs, stickers), captions, music and sounds by rule, the fit check. The owner's stops are asked in the
# workflow's chat. What is in the video's folder already (an approved script, the voice file, the voice takes) is used, not made again.
# A run can also be ONE box alone (`only`): the agent's step on the folder, with what the earlier steps left there.
import os, re, sys, json, time, glob, shutil, threading
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import crew, skills, diary, places
from crew import Run, Gives, game

STAND_IN = os.environ.get("SKILL_STAND_IN")                                    # free checks only: a JSON file {agent id: answer}; no model is called
RUNS = os.environ.get("SKILL_RUNS") or os.path.join(places.STATE, "skill runs")
DATA = "workflow data.json"                                                   # in <folder>/records: what the steps left, for a box run alone later
BOXES = "boxes.json"                                                          # in <folder>/records: each box's state, credits, seconds and report (the editing page's panel)
KEEP = ("script", "script_file", "example", "head", "side", "slots", "slots_text", "laid", "said", "paused", "log", "cut_list", "fit", "double", "allocator_notes", "unread", "measured", "stickers")
FRAME = ("\n\n---\nYou are the agent '{title}' of the workflow '{skill}', one step of making a video. The text above is your own skill: "
         "it was written with the owner and is your instructions. You get what the earlier steps made; your answer goes to the next step.")
# what each kind of box does: its steps (code, the agent, code), what its agent is given, its tools, how many turns it may take
PHASE_1 = ("PHASE 1: THE SCRIPT, FOR THE OWNER. Write the script of this game, and nothing for the editors yet. Answer with exactly these, in the form of your skill: the title line, "
           "the line \"Title on the card at the top\", the numbered parts (## 1 Hook ... with their feelings and their spoken words), then \"## The hero's deductions\" and \"## What is made up\". "
           "Do NOT write \"## Cuts\", \"## Real events told\", \"## Side footage\" or \"Never shown\" now: the owner reads the script first, and only after he approved it are you asked for those.")
PHASE_2 = ("PHASE 2: FOR THE OTHER AGENTS. The owner approved the script below. Not one spoken word of it may change. Write now only what the editors need, in the form of your skill, and nothing else: "
           "\"## Cuts\", \"## Real events told\", \"## Side footage\" and the line \"Never shown: ...\". Start your answer with the line \"## Cuts\".")
LISTS = re.compile(r"^##\s+(?:cuts|real events|side footage)\b|^never shown\b", re.I | re.M)      # where the editors' lists begin in a script
def spoken_only(text):
    """what the owner reads at the approval: the title and the spoken parts, without the deductions, what is made up, the cuts and the lists"""
    m = re.search(r"^##\s+(?!\d+\s)", text or "", re.M); return (text[:m.start()] if m else text or "").strip()
def without_lists(text):
    m = LISTS.search(text or ""); return (text[:m.start()] if m else text or "").strip()
def has_cuts(text):
    import script_check as SC
    return bool(SC.parse(text or "")["cuts"])
ROLES = {
    "analysis": {"steps": [("analysis", "code")], "tools": []},
    "script_writer": {"steps": [("read", "code"), ("write", "agent"), ("approve", "code"), ("cuts", "agent"), ("check_script", "code"), ("side", "code")], "gives": ["state", "game_full", "rules_full", "skeld", "models"], "tools": [], "turns": 6,
                      "task": PHASE_1, "tasks": {"cuts": PHASE_2}},      # phase 1: the script alone, for the owner; phase 2, only after his yes: the cuts and lists for the other agents
    "voice_writer": {"steps": [("read_voice", "code"), ("voice_write", "agent"), ("voice_ok", "code"), ("voice", "code"), ("setup", "code")], "gives": ["script", "example"], "tools": [], "turns": 4,
                     "task": "Write the voice file of THE APPROVED SCRIPT, in the form of your skill."},
    "allocator": {"steps": [("allocate", "agent"), ("place", "code")], "gives": ["lines", "words", "cuts", "files"], "tools": ["look"], "turns": 12,
                  "task": "Allocate the whole video: one slot after the other from second 0 to the end."},
    "effects": {"steps": [("effects", "agent")], "gives": ["look", "files", "lines", "slots", "sticker_choices"], "tools": ["edit", "look"], "turns": 60,
                "task": "Do the camera, the cut-outs and the effects of the whole video."},
    "animator": {"steps": [("animate", "agent")], "gives": ["files", "lines", "slots"], "tools": ["edit", "look"], "turns": 60,
                 "task": "Build the animations of all the blank slots (todo_...) of the video."},
    "finisher": {"steps": [("captions", "code"), ("finish_rules", "code"), ("finish", "agent")], "gives": ["lines", "audio", "slots"], "tools": ["edit", "look"], "turns": 30,
                 "task": "The captions, the music and the sounds are laid by rule. Check them and finish them as your skill says."},
    "workflow_reviewer": {"steps": [("fit", "code"), ("workflow_review", "agent"), ("send_back", "code")], "gives": ["log"], "tools": ["look"], "turns": 8,
                          "task": "Read the log and the code's check, and name every problem with the agent it belongs to."},
    "final_reviewer": {"steps": [("review", "agent"), ("record", "code")], "gives": ["lines", "measure", "sheet"], "tools": ["look"], "turns": 8, "task": "Rate the whole video."},
}
OTHER = {"steps": [("text", "agent")], "gives": [], "tools": [], "turns": 8, "task": "Do your step."}       # a box the app has no fixed steps for: it reads the folder's script and writes a note
EDITS = ("effects", "animator", "finisher")                                    # the boxes that change the video: problems can be sent back to them
VIDEO_FROM = "allocator"                                                       # from this box on, a run works in the video of the folder

def role(aid): return ROLES.get(aid, OTHER)
def story_title(text):
    m = re.search(r"^Title (?:on the card[^:]*|card[^:]*):\s*\**\s*\"(.+?)\"", text or "", re.M | re.I)
    return m[1].strip() if m else None
def newest(folder, *pats):
    L = [f for p in pats for f in glob.glob(os.path.join(glob.escape(folder), p))]
    return max(L, key=os.path.getmtime) if L else None
def first_sentence(t, most=140):
    """the first sentence of a report, without the marks of markdown"""
    t = next((l for l in (re.sub(r"^[#>*\-\s`|]+|[*`_]+", "", x).strip() for x in str(t or "").splitlines()) if l), "")
    m = re.match(r"(.+?[.!?])(\s|$)", t); t = m[1] if m else t
    return t if len(t) <= most else t[:most - 1].rstrip() + "…"
def free_name(f):
    stem, ext = os.path.splitext(f); n = 2
    while os.path.exists(f): f = f"{stem} ({n}){ext}"; n += 1
    return f

class Stopped(RuntimeError): pass

class SkillRun(Run):
    """one run of a skill (or of one box alone). given: recording, folder"""
    def __init__(self, app, name, branch, given, program, only=None, chat=None):
        d = skills.read(name)
        if not d["trusted"]: raise ValueError(f"the file of '{name}' was changed outside the app: it does not run until it is opened again with the app")
        self.skill, self.branch, self.only, self.chat_of = d["name"], branch or skills.MAIN, only, chat       # chat(): the workflow's chat, where the stops are asked
        self.defs = {a["id"]: a for a in skills.agents(d, self.branch)}; order = skills.order(d)
        self.record_head = f"Skill {d['name']}, branch {self.branch}."
        if only and only not in self.defs: raise ValueError(f"there is no agent '{only}' in this skill")
        steps, prev = [], None
        for aid in ([only] if only else order):
            r = role(aid)
            for sid, how in r["steps"]:
                s = {"id": sid if sid not in [x["id"] for x in steps] else f"{aid}_{sid}", "title": self.defs[aid]["title"] if how == "agent" else f"{self.defs[aid]['title']}: {sid.replace('_', ' ')}", "box": aid, "agent": aid if how == "agent" else None,
                     "code": how == "code", "code_name": sid if how == "code" else None, "needs": [prev] if prev else [], "each": None, "back_to": None, "rounds": 0, "gives": list(r.get("gives") or []) if how == "agent" else [], "task": (r.get("tasks") or {}).get(sid) or r.get("task", ""), "off": False, "about": ""}
                steps.append(s); prev = s["id"]
        g = {k: str(v) for k, v in (given or {}).items() if k in ("recording", "folder", "state", "project") and v}; g["stickers"] = "none"; self.lines = {}
        folder = g.get("folder")
        if not folder: raise ValueError("say which folder the video is made in")
        os.makedirs(folder, exist_ok=True)
        made = os.path.join(folder, "analysis", os.path.splitext(os.path.basename(g.get("recording") or "-"))[0] + " - state.md")      # analysed in this folder before: not analysed again
        if not g.get("state") and os.path.isfile(made): g["state"] = made
        if not g.get("state") and g.get("recording"):                          # the same recording analysed for another video: its notes are used, it is not analysed (and paid) again
            old = [f for top, p in ((APP, "work/*/analysis"), (places.PROJECTS, "*/work/analysis")) for f in glob.glob(os.path.join(glob.escape(top), p, glob.escape(os.path.basename(made))))]
            if old: g["state"] = max(old, key=os.path.getmtime)
        self.waiting = None; self.answered = threading.Event(); self.answer_text = None; self.note = ""
        super().__init__(app, {"id": "skill", "name": self.skill, "steps": steps, "video": True}, g, program, f"{self.skill}" + (f": {self.defs[only]['title']} alone" if only else ""))
        self.show = app.show if only and role(only) is not ROLES["analysis"] and only in self.after_video() else None
        self.dir = os.path.join(RUNS, skills.slug(self.skill)); self.video = app.name() if self.show else None; self.keep()
        self.load()
    def keep(self):
        if getattr(self, "skill", None) and self.dir.startswith(RUNS): super().keep()
    def after_video(self):
        ids = [a for a in skills.order(skills.read(self.skill))]
        return ids[ids.index(VIDEO_FROM) + 1:] if VIDEO_FROM in ids else []
    # ---------- the crew engine, for the agents of a skill ----------
    def job(self, i, s, part):
        j = super().job(i, s, part) if s.get("code") else {**super().job(i, s, part), "model": self.defs[s["agent"]]["model"]}
        j["box"] = s["box"]; return j
    def agent_def(self, aid):
        a = self.defs[aid]; r = role(aid)
        return {"id": aid, "title": a["title"], "model": a["model"], "effort": a.get("effort") or "high", "tools": list(r.get("tools") or []), "turns": r.get("turns", 12),
                "prompt": (a.get("skill") or "(Your skill text is still empty: the owner will build it with you. Do your step as well as you can.)") + FRAME.format(title=a["title"], skill=self.skill)}
    def agent_of(self, j): return self.agent_def(j["agent"]) if j.get("agent") else None
    def stronger(self, job): return None                                       # the model is the owner's choice: never a quiet change
    def fresh(self):
        if self.show: self.show.now()
    def ask(self, job, text, pics=()):
        a = self.agent_def(job["agent"]); w = self.workers.get(job["id"])
        if STAND_IN:
            f = os.path.join(self.dir, self.id + " asked", job["id"] + f" {job['round']}.txt"); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w", encoding="utf-8").write(text)
            t0 = time.time(); job["worth"] = round(job["worth"] + 0.01, 4)              # a stand-in "works" a moment (SKILL_STAND_IN_WAIT seconds) and costs 10 make-believe credits, so a page can be seen at work
            while time.time() - t0 < float(os.environ.get("SKILL_STAND_IN_WAIT") or 0):
                if self.state != "run": raise RuntimeError("stopped")
                time.sleep(0.1)
            d = json.load(open(STAND_IN, encoding="utf-8")); return str(d.get(f"{job['agent']}:{job['step']}") or d.get(job["agent"]) or f"(stand-in {job['agent']})")
        with self.guard:
            if self.state != "run": raise RuntimeError("stopped")
            if not w: w = self.workers[job["id"]] = crew.Worker(f"Crew {self.id}: {job['title']}", a, (self.app.address, self.app.key), self.program(), self.heard(job))
        f = os.path.join(self.dir, self.id + " asked", job["id"] + f" {job['round']}.txt")
        try: os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w", encoding="utf-8").write(text + (f"\n\n[{len(pics)} pictures]" if pics else ""))
        except OSError: pass
        before = w.worth
        try: return w.ask(text, pics)
        finally: job["worth"] = round(job["worth"] + w.worth - before, 4); diary.note("skill job", skill=self.skill, branch=self.branch, run=self.id, job=job["id"], model=a["model"], worth=round(w.worth - before, 4), tokens=w.use); self.tell(True)
    def edit(self, calls, who):
        if self.state != "run" or not self.show or self.app.show is not self.show: raise RuntimeError("stopped")
        ok, a = self.app.edit(calls, who); self.logged(who, calls, ok); return ok, a
    def tell(self, now=False):
        if now or time.time() - self.sent > 0.35: self.sent = time.time(); self.app.tell({"type": "skill", "name": self.skill})
    def boxes(self):
        """per box: state, credits, seconds -> {id: {...}}"""
        out = {}
        for j in self.jobs:
            b = out.setdefault(j["box"], {"states": [], "worth": 0.0, "a": None, "b": None})
            b["states"].append(j["state"]); b["worth"] += j["worth"]
            if j.get("started"): b["a"] = min(b["a"] or j["started"], j["started"])
            if j.get("ended") or j.get("started"): b["b"] = max(b["b"] or 0, j.get("ended") or time.time())
        R = {}
        for i, b in out.items():
            S = b["states"]
            st = "waiting for you" if "ask" in S else "working" if "run" in S else "failed" if "failed" in S else "stopped" if "stopped" in S else "waiting" if "wait" in S else "skipped" if all(x == "skipped" for x in S) else "done"
            R[i] = {"state": st, "credits": round(b["worth"] * 1000), "seconds": round(b["b"] - b["a"]) if b["a"] and b["b"] else None}
        return R
    def box_reports(self):
        """per box: what its jobs reported, joined, at most 1,500 letters -> {id: text}"""
        R = {}
        for j in self.jobs:
            t = str(j.get("report") or "").strip()
            if t: R[j["box"]] = (R[j["box"]] + "\n" + t if j["box"] in R else t)
        return {k: v[:1500] for k, v in R.items()}
    def box_said(self, box):
        """what a box did, in a few words: the first sentence of its last plain report (at most 140 letters)"""
        L = [str(j.get("report") or "").strip() for j in self.jobs if j["box"] == box]
        L = [t for t in L if t and not t.startswith("Nothing to record")] or [t for t in L if t]
        return first_sentence(L[-1]) if L else ""
    def boxes_file(self):
        """the boxes as they stand, kept in the folder: the editing page shows them also after the app was closed"""
        B = self.boxes(); rep = self.box_reports()
        return {"skill": self.skill, "branch": self.branch, "run": self.id, "state": self.state, "at": round(time.time()),
                "boxes": {k: {**v, "report": rep.get(k, "")} for k, v in B.items()}}
    def out(self):
        o = super().out(); o.update(skill=self.skill, branch=self.branch, only=self.only, folder=self.given.get("folder"), recording=self.given.get("recording"), boxes=self.boxes(), waiting=self.waiting, note=self.note,
                                     credits=round(sum(j["worth"] for j in self.jobs) * 1000), seconds=round((self.ended or time.time()) - self.started)); return o
    def view(self):
        o = self.out(); st = {"run": "waiting for you" if self.waiting else "working"}.get(o["state"], o["state"])
        return {"id": o["id"], "branch": o["branch"], "state": st, "folder": o["folder"], "recording": o["recording"], "credits": o["credits"], "seconds": o["seconds"], "waiting": self.waiting, "note": o["note"], "only": o["only"]}
    # ---------- what the steps leave in the folder ----------
    def folder(self): return str(self.given.get("folder") or "")
    def records(self): d = os.path.join(self.folder(), "records"); os.makedirs(d, exist_ok=True); return d
    def save(self):
        try:
            x = {k: self.data[k] for k in KEEP if k in self.data}; x["answers"] = {k: v for k, v in self.answers.items() if k in ("allocate", "review", "workflow_review")}
            if self.show:
                x["project"] = self.show.path; m = os.path.join(RUNS, "projects.json"); os.makedirs(RUNS, exist_ok=True)
                try: M = json.load(open(m, encoding="utf-8"))
                except (OSError, ValueError): M = {}
                M[os.path.normcase(os.path.abspath(self.show.path))] = self.folder(); json.dump(M, open(m, "w", encoding="utf-8"), ensure_ascii=False)
            f = os.path.join(self.records(), DATA); old = json.load(open(f, encoding="utf-8")) if os.path.isfile(f) else {}
            old.update(x); json.dump(old, open(f + ".new", "w", encoding="utf-8"), ensure_ascii=False); os.replace(f + ".new", f)
            if self.given.get("project") and not self.only:                     # a run in a project: its boxes, for the editing page's panel
                b = os.path.join(self.records(), BOXES); json.dump(self.boxes_file(), open(b + ".new", "w", encoding="utf-8"), ensure_ascii=False); os.replace(b + ".new", b)
        except (OSError, ValueError, TypeError) as e: print("skill run: save", repr(e), flush=True)
    def load(self):
        f = os.path.join(self.folder(), "records", DATA)
        try: x = json.load(open(f, encoding="utf-8"))
        except (OSError, ValueError): return
        self.answers.update(x.pop("answers", {}) or {}); self.last_project = x.pop("project", None)
        for k, v in x.items():
            if k in KEEP: self.data[k] = [tuple(r) if isinstance(r, list) and k == "said" else r for r in v] if isinstance(v, list) else v
    def state_file(self):
        rec = str(self.given.get("recording") or "")
        return str(self.given.get("state") or (os.path.splitext(rec)[0] + " - state.md" if rec else ""))
    # ---------- the owner's stops: asked in the workflow's chat ----------
    def wait_owner(self, job, question, options):
        """-> the owner's answer (a label of the options, or his own words). The box waits for him; Stop ends it"""
        self.answered.clear(); self.answer_text = None; self.waiting = {"agent": job["box"], "question": question, "answers": list(options)}
        job.update(state="ask", now="Waits for you"); self.keep(); self.tell(True)
        c = self.chat_of() if self.chat_of else None
        if c: c.ask_stop(self, question, options)
        try:
            while not self.answered.wait(1.0):
                if self.state != "run": raise Stopped("stopped")
        finally:
            self.waiting = None; job.update(state="run", now="")
            if c: c.stop_done(self)
            self.tell(True)
        if self.state != "run": raise Stopped("stopped")
        return str(self.answer_text or "").strip()
    def answer(self, text):
        if not self.waiting: raise ValueError("the run is not waiting for an answer")
        self.answer_text = str(text or "")[:4000]; diary.note("skill stop answered", skill=self.skill, run=self.id, answer=self.answer_text[:300]); self.answered.set()
    def stop(self, job=None):
        super().stop(job); self.answered.set()
    # ---------- the steps that code does ----------
    def code_analysis(self, job):
        """the existing flow `analyze` (cheap agents, checked), untouched; skipped when the recording has its state file"""
        st = self.state_file(); rec = str(self.given.get("recording") or "")
        if os.path.isfile(st): job["model"] = None; return "The recording is analysed already.", []
        if not os.path.isfile(rec): raise RuntimeError(f"the recording is not there: {rec or 'none given'}")
        flow = next((f for f in crew.flows() if f["id"] == "analyze"), None)
        if not flow: raise RuntimeError("the flow analyze is missing")
        work = os.path.join(self.folder(), "analysis"); r = Run(self.app, flow, {"recording": rec, "work": work}, self.program, "Footage analysis"); self.sub = r
        r.go(); job["worth"] = r.out()["worth"]; job["model"] = "the analysis flow"
        if r.state != "done": raise RuntimeError(f"the footage analysis did not get through: {r.report[:300]}")
        made = os.path.join(work, os.path.splitext(os.path.basename(rec))[0] + " - state.md")
        if not os.path.isfile(made): raise RuntimeError("the footage analysis made no state file")
        self.given["state"] = made; return f"The recording is analysed: {os.path.basename(made)}.", []
    def code_read(self, job):
        st = self.state_file()
        if not os.path.isfile(st): raise RuntimeError(f"the notes of the game are not there: {st or 'no recording was named'}")
        self.data["head"], self.data["notes"] = game(st)
        f = newest(self.folder(), "script/1 *.md", "script/1*.md")
        if f: self.data["draft"] = open(f, encoding="utf-8").read(); self.data["script_file"] = f; self.given_script = True
        return f"{len(self.data['notes'])} seconds of the game read" + (f"; the script in the folder is used: {os.path.basename(f)}" if f else ""), []
    def approved(self):
        f = os.path.join(self.folder(), "script", "approved.txt")
        return os.path.isfile(f) and open(f, encoding="utf-8").read().strip() == os.path.basename(self.data.get("script_file") or "-")
    def code_check_script(self, job):
        """after the cuts were written: the code check of cuts, chat lines and colour. What is wrong goes back to the same script writer once; the approved spoken words stay as they are"""
        if getattr(self, "given_script", False) and not getattr(self, "cuts_written", False) and not getattr(self, "rewritten", False): self.data["script"] = self.data["draft"]; return "The script came from the folder: it was not written again.", []
        import script_check as SC
        st, rec = self.state_file(), str(self.given.get("recording") or ""); rec = rec if os.path.isfile(rec) else None
        r = SC.check(self.data.get("draft", ""), st, rec); found = r["issues"]
        if found:
            w = next((j for j in self.jobs if j["step"] == "cuts" and j["id"] in self.workers), None) or next(j for j in self.jobs if j["step"] == "write")
            w.update(state="run", round=w["round"] + 1, now="Corrects what code found"); self.tell(True)
            try:
                head = "" if w["id"] in self.workers else self.message(next(x for x in self.steps if x["id"] == "cuts"), None)[0] + "\n\nTHE APPROVED SCRIPT WITH YOUR LISTS\n" + self.data["draft"] + "\n\n"
                ans = self.ask(w, head + "Code checked your cuts and lists. Correct exactly these in \"## Cuts\", \"## Real events told\", \"## Side footage\" and \"Never shown\"; the spoken parts are approved and stay word for word. Answer with those lists again, starting with the line \"## Cuts\", and nothing else.\n" + "\n".join(f"- {x['problem']} What to do: {x.get('fix', 'your choice')}" for x in found)).strip()
                m = LISTS.search(ans)
                if m: self.data["draft"] = without_lists(self.data["draft"]) + "\n\n" + ans[m.start():].strip()
            finally: w.update(state="done", now="")
            r = SC.check(self.data["draft"], st, rec)
        f = r["facts"]; self.write_full(); self.data["script"] = self.data["draft"]
        return f"{f['spoken_words']} words (about {f['voice_s']} s); {f['cuts']} cuts, {f['cuts_s']:.0f} s of footage; side footage: {len(f['side'])}" + ("; still wrong: " + "; ".join(x["problem"] for x in r["issues"]) if r["issues"] else (". Corrected once." if found else ". Nothing wrong.")), [{"at": x["at"], "text": f"{x['problem']} -> {x['fix']}", "fixed": False} for x in r["issues"]]
    def write_full(self):
        """the approved script with its cuts and lists: its own file, which counts as approved (the spoken words are the ones he approved)"""
        f = getattr(self, "full_file", None) or free_name(os.path.join(self.folder(), "script", "1 - script with cuts.md")); self.full_file = f; os.makedirs(os.path.dirname(f), exist_ok=True)
        with open(f, "w", encoding="utf-8") as h: h.write(self.data["draft"].strip() + "\n")
        self.data["script_file"] = f; open(os.path.join(self.folder(), "script", "approved.txt"), "w", encoding="utf-8").write(os.path.basename(f) + "\n"); return f
    def write_script(self):
        f = free_name(os.path.join(self.folder(), "script", "1 - script to approve.md")); os.makedirs(os.path.dirname(f), exist_ok=True)
        with open(f, "x", encoding="utf-8") as h: h.write(self.data["draft"].strip() + "\n")
        self.data["script_file"] = f; return f
    def code_approve(self, job):
        """the owner's first stop: is the script approved? He reads the script alone (no cuts, no lists). His words go back to the script writer, until he approves"""
        if self.approved(): return "The script was approved before.", []
        if not self.data.get("script_file"): self.write_script()
        while True:
            f = self.data["script_file"]; c = self.chat_of() if self.chat_of else None
            if c and hasattr(c, "say"):                                        # the owner reads the script in the app, in the chat, above the question
                try: c.say("claude", spoken_only(self.data["draft"]))
                except OSError: pass
            a = self.wait_owner(job, "Is this script approved?", ["Approved", "Stop"])
            if a.lower().startswith("approved") or a.lower() in ("yes", "ok", "approve"):
                open(os.path.join(self.folder(), "script", "approved.txt"), "w", encoding="utf-8").write(os.path.basename(f) + "\n"); return f"You approved {os.path.basename(f)}.", []
            if a.lower() in ("stop", "no", ""): raise Stopped("stopped at the script")
            w = next(j for j in self.jobs if j["step"] == "write"); w.update(state="run", round=w["round"] + 1, now="Rewrites with your words", model=self.defs[w["box"]]["model"]); self.tell(True)
            try:
                said = "The owner read your script and said:\n" + a + "\nRewrite the script as he says; leave the rest word for word. Answer as in PHASE 1: the whole script again (title, the card line, the numbered parts, The hero's deductions, What is made up), no cuts and no lists, and nothing else."
                if w["id"] in self.workers: text = said
                else: text = self.message(next(x for x in self.steps if x["id"] == "write"), None)[0] + "\n\nYOUR SCRIPT AS IT IS\n" + without_lists(self.data["draft"]) + "\n\n" + said      # the app was closed since: the writer gets the game again
                self.data["draft"] = without_lists(re.sub(r"^```\w*\n|```\s*$", "", self.ask(w, text).strip())); self.rewritten = True
            finally: w.update(state="done", now="")
            self.write_script()
    def cuts_skipped(self):
        return has_cuts(self.data.get("draft", ""))
    def code_side(self, job):
        """the owner's second stop, only when the script asks for side footage"""
        import script_check as SC
        t = self.data.get("script") or ""; L = SC.side_list(t, self.folder())
        if not L: return "Nothing to record.", []
        while True:
            if os.path.isfile(os.path.join(self.folder(), "side footage", "go without.txt")): return "You said: go without. Those moments become animations.", []
            r = SC.recorded(t, self.folder())
            if r["ok"]: return "All side footage is there.", []
            os.makedirs(os.path.join(self.folder(), "side footage"), exist_ok=True); open(os.path.join(self.folder(), "side footage", "TO RECORD.txt"), "w", encoding="utf-8").write(L + "\n")
            a = self.wait_owner(job, "Please record this side footage and put the clips in " + os.path.join(self.folder(), "side footage") + "\n" + L + ("\n\nStill missing:\n- " + "\n- ".join(r["issues"]) if r.get("clips") else ""), ["Done", "Go without", "Stop"])
            if a.lower().startswith("go without"): open(os.path.join(self.folder(), "side footage", "go without.txt"), "w", encoding="utf-8").write("go without\n")
            elif a.lower() in ("stop", "no", ""): raise Stopped("stopped at the side footage")
    def code_read_voice(self, job):
        if not self.data.get("script"):
            f = self.data.get("script_file") or newest(self.folder(), "script/1 *.md", "script/1*.md")
            if not f: raise RuntimeError(f"there is no approved script in {self.folder()}\\script")
            self.data["script"] = open(f, encoding="utf-8").read(); self.data["script_file"] = f
        old = sorted((x for x in glob.glob(os.path.join(glob.escape(os.path.dirname(self.folder().rstrip("/\\"))), "*", "script", "2*voice*.md")) if not os.path.normcase(os.path.abspath(x)).startswith(os.path.normcase(os.path.abspath(self.folder())))), key=os.path.getmtime)
        old = old or sorted(glob.glob(os.path.join(glob.escape(crew.GAME), "work", "video *", "script", "2*voice*.md")), key=os.path.getmtime)      # the voice files of the owner's approved videos, read where they lie
        if old: self.data["example"] = open(old[-1], encoding="utf-8").read()
        f = newest(self.folder(), "script/2*voice*.md")
        if f: self.data["voice_file"] = f; return f"The voice file in the folder is used: {os.path.basename(f)}", []
        return "Read the approved script" + (f"; the example is {os.path.basename(os.path.dirname(os.path.dirname(old[-1])))}" if old else ""), []
    def code_voice_ok(self, job):
        """the voice file is written into the folder (never over one); the voice service costs money: the owner says yes for each video"""
        if not self.data.get("voice_file"):
            t = self.answers.get("voice_write") or ""
            t = re.sub(r"^```\w*\n|```\s*$", "", t.strip())
            if "## " not in t: raise RuntimeError("the voice writer gave no voice file (blocks starting with ##)")
            f = free_name(os.path.join(self.folder(), "script", "2 - voice.md")); open(f, "x", encoding="utf-8").write(t + "\n"); self.data["voice_file"] = f
        if self.takes_missing() == []: return "The voice takes are there already.", []
        import voice as V
        n = sum(len(b["say"]) for b in V.parse(open(self.data["voice_file"], encoding="utf-8").read()) if not (b.get("pace") == 0 and b.get("how", "").lower().startswith("not recorded")))
        a = self.wait_owner(job, f"Make the voice with Google's voice? {n} characters. It is a paid service.", ["Make the voice", "Stop"])
        if not a.lower().startswith(("make", "yes", "ok")): raise Stopped("stopped before the voice")
        return f"You said yes to the voice ({n} characters).", []
    def takes_missing(self):
        import voice as V
        blocks = V.parse(open(self.data["voice_file"], encoding="utf-8").read())
        return [b["n"] for b in blocks if not (b.get("pace") == 0 and b.get("how", "").lower().startswith("not recorded")) and not glob.glob(os.path.join(glob.escape(self.folder()), "voice", f"line{int(b['n']):02d}.wav"))]
    def code_voice(self, job):
        """the voice service by code; every take copied as voice/lineNN.wav; what is there is never made again"""
        if not self.takes_missing(): return "The voice takes are there already: nothing was made.", []
        import voice as V
        roles = self.defs.get("voice_writer", {}).get("voices") or {"narrator": {"voice": "Orus"}}
        def tell(k, n): job["now"] = f"Makes the voice: {k} of {n} lines"; self.tell(True)
        made = V.make_file(open(self.data["voice_file"], encoding="utf-8").read(), os.path.join(self.dir, self.id + " voice"), roles, skill=skills.slug(self.skill), video=f"{self.skill} {self.id}", tell=tell)
        job["worth"] = round(float(made.get("dollars") or 0), 4); job["model"] = "Google voice"
        if made.get("state") != "done": raise RuntimeError(f"the voice service: {made.get('words') or made.get('state')}")
        into = os.path.join(self.folder(), "voice"); os.makedirs(into, exist_ok=True)
        for b in made["blocks"]:
            shutil.copy2(b["file"], os.path.join(into, f"line{int(b['n']):02d}.wav")); w = os.path.splitext(b["file"])[0] + ".words.json"      # its word times go with it: laying the voice does not time the words again
            if os.path.isfile(w): shutil.copyfile(w, os.path.join(into, f"line{int(b['n']):02d}.words.json"))
        return f"{len(made['blocks'])} takes made, {made.get('chars', 0)} characters", []
    def code_setup(self, job):
        """a new video in the app, the recording, the voice laid and every word timed (kept per folder), the side footage, the music"""
        t = story_title(self.data.get("script", "")) or os.path.basename(self.folder().rstrip("/\\"))
        if self.given.get("project") and os.path.isfile(self.given["project"]): self.app.open(self.given["project"], by_run=True)      # made in a project: the video is that project
        else: self.app.new(t, by_run=True)
        self.show = self.app.show; self.path = self.show.path; self.video = self.app.name()
        if self.show.problem or not self.show.plan:
            for _ in range(100):
                time.sleep(0.2)
                if self.show.plan: break
        out = self.code_setup_short(job); self.data["said"] = [(l["id"], l["a"], l["b"]) for l in self.plan()["say"]]; return out
    def code_send_back(self, job):
        """each agent the workflow reviewer named gets only its own problems, once: the same agent again, not a subagent"""
        d, L = self.issues_of(self.answers.get("workflow_review") or "")
        by, rest = {}, []
        for x in L:
            a = str(x.get("agent") or "").strip()
            (by.setdefault(a, []) if a in EDITS and any(j["box"] == a and j["agent"] for j in self.jobs) else rest).append(x)
        for a, P in by.items():
            j = next(j for j in self.jobs if j["box"] == a and j["agent"]); s = next(x for x in self.steps if x["id"] == j["step"])
            j.update(state="run", round=j["round"] + 1, now="Corrects what the workflow reviewer found", ended=None); j["issues"] = [{"at": x.get("at"), "text": f"{x.get('problem')} -> {x.get('fix', '')}", "fixed": False} for x in P]; self.tell(True)
            try:
                rr = self.ask(j, self.focused_text(P)); j["report"] = (j["report"] + "\nAfter the workflow review: " if j["report"] else "") + (rr or ""); [x.update(fixed=True) for x in j["issues"]]; j["state"] = "done"
            except RuntimeError as e: j["state"] = "done"; j["report"] += f"\nThe correction did not work: {e}"
            j.update(now="", ended=time.time()); w = self.workers.pop(j["id"], None); w and w.close(); self.tell(True); self.fresh()
        return (f"Sent back once to: {', '.join(f'{a} ({len(P)})' for a, P in by.items())}." if by else "Nothing was sent back.") + (f" Not sent (that agent does not change the video): {len(rest)}." if rest else ""), []
    def issues_of(self, answer):
        m = re.search(r"\{.*\}", answer or "", re.S)
        try: d = json.loads(m[0]) if m else {}
        except ValueError: d = {}
        return d, [x for x in d.get("issues", []) if isinstance(x, dict) and x.get("problem")] if isinstance(d, dict) else []
    def focused_text(self, P):
        rows = [x for x in self.data.get("slots", []) if any(x.get("item") == p.get("item") or (isinstance(p.get("at"), (int, float)) and x["a"] - 0.1 <= p["at"] < x["b"]) for p in P)]
        return ("Your work on this video was looked at by the workflow reviewer. Correct exactly these, in one `edit`, then `look` once at only these moments. Leave everything else alone; never change when a slot starts, the voice, or another agent's items.\n"
                + "\n".join(f"- {x.get('item', '')} at {x.get('at')} s: {x.get('problem')} What to do: {x.get('fix', 'your choice')}" for x in P)
                + ("\n\nTHE SLOTS THEY TOUCH\n" + "\n".join(json.dumps({k: s.get(k) for k in ("item", "a", "b", "kind", "what", "note", "words")}, ensure_ascii=False) for s in rows) if rows else "") + "\nAnswer in at most 3 short lines.")
    # ---------- an agent's step ----------
    def work(self, job, s):
        if s["code"]:
            if s["code_name"] == "fit": self.fit_only = True
            r, iss = getattr(self, "code_" + s["code_name"])(job); job["report"], job["issues"] = r, iss; return
        if s["id"] == "write" and getattr(self, "given_script", False): job.update(model=None, report="The script in the folder is used."); job["state"] = "skipped"; return
        if s["id"] == "cuts" and self.cuts_skipped(): job.update(model=None, report="The approved script has its cuts already."); return
        if s["id"] == "voice_write" and self.data.get("voice_file"): job.update(model=None, report="The voice file in the folder is used."); return
        if s["id"] == "animate" and not any(x.get("kind") == "animation" for x in self.data.get("slots", [])) and not any(i["todo"] for i in self.shots()): job.update(model=None, report="There is nothing to animate."); return
        self.fresh(); text, pics = self.message(s, None)
        if s["id"] == "cuts": text += "\n\nTHE SCRIPT THE OWNER APPROVED\n" + self.data["draft"]
        if s["id"] == "workflow_review": text = "WHAT CODE FOUND (the fit check)\n" + str(next((j["report"] for j in self.jobs if j["step"] == "fit"), "")) + "\n\n" + text
        if s["id"] == "finish": text = "WHAT CODE LAID BY RULE\n" + "\n".join(str(j["report"]) for j in self.jobs if j["step"] in ("captions", "finish_rules")) + "\n\n" + text
        if s["agent"] not in ROLES: text = "THE APPROVED SCRIPT\n" + (self.data.get("script") or "(none)") + "\n\n" + text
        answer = self.ask(job, text, pics); job["report"] = answer; self.answers[s["id"]] = answer; self.keeps(s, answer)
        if s["id"] == "write": self.data["draft"] = re.sub(r"^```\w*\n|```\s*$", "", answer.strip()); self.write_script(); job["report"] = spoken_only(self.data["draft"])
        if s["id"] == "cuts":
            m = LISTS.search(answer)
            if not m: raise RuntimeError("the script writer gave no cuts (a part starting with ## Cuts)")
            self.data["draft"] = without_lists(self.data["draft"]) + "\n\n" + answer[m.start():].strip(); self.cuts_written = True; job["report"] = "The cuts and the lists for the editors are written."
        if s["agent"] not in ROLES:
            f = free_name(os.path.join(self.records(), f"{s['agent']}.md")); open(f, "x", encoding="utf-8").write(answer + "\n")
        d, L = self.issues_of(answer) if s["id"] in ("workflow_review", "review") else ({}, [])
        if L: job["issues"] = [{"at": x.get("at"), "text": f"{x.get('agent', '') + ': ' if x.get('agent') else ''}{x['problem']}" + (f" -> {x['fix']}" if x.get("fix") else ""), "fixed": False} for x in L]; job["report"] = d.get("feedback") or f"{len(L)} problems found"
    def message(self, s, part, extra=""):
        g = [x for x in s["gives"] if hasattr(self.gives, x)]; return super().message({**s, "gives": g, "needs": []}, part, extra)
    # ---------- the run itself: one box after the other ----------
    def _go(self):
        if self.only and self.only in self.after_video():                      # a box alone, after the allocator: in the video of the folder
            p = getattr(self, "last_project", None)
            if not p or not os.path.isfile(p): raise RuntimeError("this folder has no video yet: run the workflow up to the allocator first")
            self.app.open(p, by_run=True); self.show = self.app.show; self.path = self.show.path; self.video = self.app.name()
            for _ in range(100):
                if self.show.plan: break
                time.sleep(0.2)
        for j in self.jobs:
            if self.state != "run": break
            s = next(x for x in self.steps if x["id"] == j["step"])
            self.one(j, s); self.save()
            if j["state"] in ("failed", "stopped"): break
        if self.state == "run": self.state = "done" if all(j["state"] in ("done", "skipped") for j in self.jobs) else "failed"; self.finished = True
        self.report = next((j["report"] for j in reversed(self.jobs) if j["state"] == "failed"), "") or self.report
    def progress(self, j):
        """one line per agent in the video's chat (a run made in a project): working, then done with its credits and time"""
        c = self.chat_of() if self.given.get("project") and self.chat_of else None
        if not c or not hasattr(c, "say"): return
        b = self.boxes().get(j["box"]) or {}; t = self.defs[j["box"]]["title"]; st = b.get("state") or "working"; on = st in ("working", "waiting", "waiting for you")
        said = "" if on else self.box_said(j["box"])
        text = t if on else f"{t}: {st}" + (f" · {b['credits']:,} credits" if b.get("credits") else "") + (f" · {b['seconds']} s" if b.get("seconds") else "") + (f" · {said}" if said else "")
        try:
            e = self.lines.get(j["box"])
            if not e: self.lines[j["box"]] = c.say("work", text, state="run" if on else "done")
            else: e.update(text=text, state="run" if on else "done"); c.again(e)
        except Exception as x: print("skill run: progress", repr(x), flush=True)
    def one(self, j, s):
        if self.state != "run": return
        j.update(state="run", started=time.time(), now="Starts"); self.tell(True); self.progress(j)
        for k in (1, 2):
            try: self.work(j, s); j["state"] = "skipped" if j["state"] == "skipped" else "done"; break
            except Stopped: j["state"] = "stopped"; self.state = "stopped"; break
            except Exception as e:
                if self.state != "run": j["state"] = "stopped"; break
                print("skill job", j["id"], repr(e), flush=True); w = self.workers.pop(j["id"], None); w and w.close()
                if s["code"] or k == 2: j.update(state="failed", report=f"It did not work: {e}"); break
        j.update(now="", ended=time.time()); self.keep(); self.tell(True); self.progress(j)
        if s["id"] not in ("write", "cuts"): w = self.workers.pop(j["id"], None); w and w.close()
    def go(self):
        try: super().go()
        finally:
            self.note = {"done": "Done.", "stopped": "Stopped.", "failed": "It did not get through: " + str(self.report)[:300]}.get(self.state, "")
            last = os.path.join(self.dir, "last.json")
            try: json.dump({"id": self.id, "branch": self.branch, "boxes": self.boxes(), "view": self.view()}, open(last, "w", encoding="utf-8"), ensure_ascii=False)
            except OSError: pass
            self.save(); self.tell(True)

def folder_of_project(path):
    """the work folder a skill's run made this video for -> folder or None"""
    try: return json.load(open(os.path.join(RUNS, "projects.json"), encoding="utf-8")).get(os.path.normcase(os.path.abspath(path)))
    except (OSError, ValueError): return None
# ---------- one box's state for the grid, also after the app was closed ----------
def last(name):
    try: return json.load(open(os.path.join(RUNS, skills.slug(name), "last.json"), encoding="utf-8"))
    except (OSError, ValueError): return None

def attach(Gives):
    Gives.ALL = tuple(Gives.ALL) + ("skeld", "sticker_choices")
    def skeld(self, part): return "THE MAP (The Skeld): rooms, halls, vents, walk times\n" + open(os.path.join(crew.HOME, "skeld.md"), encoding="utf-8").read()
    def sticker_choices(self, part):
        """the sticker chooser as a tool: code finds up to 3 pieces of the skill's library per sentence; the effects agent picks one or none"""
        try:
            import stickers, resources as RS
            sk = skills.slug(getattr(self.r, "skill", "") or stickers.SKILL); lib = stickers.load(sk); root = RS.folder_of("skill", sk); say = self.r.plan()["say"]; v = stickers.Video(); rows = []
            for k, l in enumerate(say):
                around = (say[k - 1]["text"] if k else "", say[k + 1]["text"] if k + 1 < len(say) else "")
                r = stickers.choose(l["text"], around, l["a"], v, lib, [], (1080, 1920), skill=sk)
                if r["picks"]: rows.append(f"{l['id']} ({l['a']:.1f}-{l['b']:.1f} s): " + " || ".join(f"{p['id']}: {p['shows']} ({p['feeling']}; {'moving' if p['animated'] else 'still'}; use when: {p.get('use_when', '')}; never when: {p.get('never_when', '')}) file {os.path.join(root, p['file']).replace(chr(92), '/')} box {p['box']}" for p in r["picks"]))
            return "STICKERS THE CODE FOUND (up to 3 per sentence, from the skill's library; choose one or none per sentence; bring_in the file, add it over_frame in its box for about 1.2 s; never the same one twice)\n" + ("\n".join(rows) or "none")
        except Exception as e: return f"STICKERS: the chooser found none ({type(e).__name__})"
    Gives.skeld, Gives.sticker_choices = skeld, sticker_choices
attach(Gives)
