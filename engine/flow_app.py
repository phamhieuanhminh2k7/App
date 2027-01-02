# The skills of format 2 and the runs of their videos inside the app: the routes /flow/... of the contract (REAL BUILD.md, section 4),
# what the runs need of the app (a project that need not be the open one, a model at work, the tools of an agent), and the chat with one agent.
import os, re, sys, json, glob, time, uuid, shutil, threading, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import check, crew, diary, finds, library, safe, supplier, flow, flow_skill as FS, flow_work, flow_tools, flow_learn as FL, flow_grow, flow_maker, standing
import own_skill
from chat import program
from edit import Edit
from preview import Show
from skill_chat import SkillChat
import places, workspace, footage, take_apart, project_files
SHOWN = {"mp4": "video", "mov": "video", "webm": "video", "wav": "sound", "jpg": "image", "jpeg": "image", "png": "image"}      # what the preview of a video shows of a resource, by the end of the file's name
def same(p): return os.path.normcase(os.path.abspath(p))
def raw_items(p): return {x["id"]: json.dumps({k: v for k, v in x.items() if k != "parts"}, sort_keys=True) for t in (p or {}).get("tracks", []) for i in t["items"] for x in [i] + i.get("parts", [])}

class Flows:
    program = staticmethod(program)
    def __init__(self, app): self.app, self.runs, self.shows, self.guard, self.chats, self.tests = app, {}, {}, threading.RLock(), {}, {}; self.learners, self.trials = {}, set(); self.grower = flow_grow.Grower(self); self.did = {}; self.saved, self.saving = {}, threading.Lock(); self.aparts = take_apart.Aparts(self)
    address = property(lambda s: s.app.address); key = property(lambda s: s.app.key)
    # ---------- what a run needs of the app ----------
    def worker(self, who, a, heard):
        if os.environ.get("BY_HAND") == "1": import by_hand; return by_hand.Worker(who, a, (self.app.address, self.app.key), None, heard)      # engine/by_hand.py: only when the app was started so
        return supplier.Worker(who, a, (self.app.address, self.app.key), heard) if supplier.is_gpt(a["model"]) else crew.Worker(who, a, (self.app.address, self.app.key), program(), heard)
    def show(self, run):
        """the run's own project, read as it is now: the open one, or one of its own beside it"""
        path = os.path.join(run.folder, "project.json"); s = self.app.show
        if s and same(s.path) == same(path):
            if not s.plan and not s.problem: s.now()
            return s
        if not os.path.isfile(path): return None
        with self.guard:
            s = self.shows.get(same(path))
            if not s: s = self.shows[same(path)] = Show(path); threading.Thread(target=s.watch, daemon=True).start()
        s.now(); return s
    def adopt(self, path):
        """the app opens a video whose run works already: the same one goes on"""
        with self.guard: return self.shows.pop(same(path), None)
    def let_go(self, show):
        """the app opens another video: a run that works goes on with this one -> True: keep it"""
        r = next((r for r in self.runs.values() if same(r.folder) == same(show.dir)), None)
        if not r or not r.at_work(): return False
        show.tell = lambda: None
        with self.guard: self.shows[same(show.path)] = show
        return True
    def close_show(self, run):
        with self.guard: s = self.shows.pop(same(os.path.join(run.folder, "project.json")), None)
        if s: s.over = True
    def edit(self, run, calls, who):
        """a change of the run's project -> (worked, the answer, {item: added | changed | removed})"""
        s = self.show(run)
        if not s: raise RuntimeError("the video is not there any more")
        with self.app.change:
            e = Edit(s.path); a = raw_items(e.p); ok, said = e.run(calls, who)
            if not (ok and e.did): return ok, said, {}
            b = raw_items(e.p); s.changed, s.who = list(dict.fromkeys(e.changed)), who; s.now()
        return ok, said, {**{i: "added" if i not in a else "changed" for i in b if a.get(i) != b[i]}, **{i: "removed" for i in a if i not in b}}
    # ---------- a finished video a workflow is made from (engine/take_apart.py) ----------
    def tell(self, o): self.app.tell(o)
    def for_chat(self, project, name, length, read): import project_chat; return project_chat.receive(self.app, FS.read(project)["name"], name, length, read)      # what he sends to the chat of a project
    def clear_found(self, do):
        """Settings: what was found in finished videos is cleared. The workflows made from them stay"""
        if do != "clear": raise check.Refused("do is clear")
        if any(getattr(c, "making", False) for c in self.chats.values()): raise check.Refused("A workflow is being made from a video. Wait until it is done, or press Stop.")
        P = list(self.aparts.open); n = self.aparts.clear(); diary.note("flow", event="found cleared", videos=n)
        for p in P: self.told(p)
        return {"ok": True, "kept": self.aparts.kept()}
    # ---------- what lies in a project (engine/project_files.py) ----------
    def look_for(self, project):
        """recordings he renamed or moved in Windows are known again, and what names them follows as soon as nothing of the project is at work"""
        if not any(c.get("was") for c in footage.cards(project)): return
        open_ = self.app.show; mine = open_ and places.project_of(open_.dir) == project; back = places.name(open_.path) if mine else None
        with self.app.change:
            try: self.emptied(project)
            except check.Refused: return                                       # the next look does it
            if mine: self.app.shut()
            try: footage.settle_paths(project)
            except PermissionError: pass                                        # another program holds one of the files: the card keeps what is to be done, the next look does it
            if back and os.path.isfile(places.at(back)): self.app.open(places.at(back))
        self.listed(); self.told(project)
    def files(self, a):
        """what he does on the page Files"""
        n = FS.read(str(a.get("name") or ""))["name"]; do, i = a.get("do"), str(a.get("id") or "")
        if do == "add":                                                        # recordings or materials: chosen in the window of Windows, or dropped on the page (POST /upload)
            L = [self.app.files.pop(x)["path"] for x in a.get("files") or [] if x in self.app.files] if a.get("files") else self.app.pick("recordings" if a.get("to") == "recordings" else "materials"); clips = [f for f in L if a.get("to") == "recordings" and f.lower().endswith(footage.CLIPS)]
            if a.get("to") == "recordings":
                if len(clips) < len(L): raise check.Refused("Only films can be recordings.")
                for f in clips: footage.take(n, f)
            else: project_files.add_materials(n, L)
        elif do == "point":                                                    # where a missing recording lies now
            L = self.app.pick("recording", os.path.dirname(footage.path(next((c for c in footage.known(n) if c["name"] == i), {"project": n}))))
            if not L: return project_files.view(self, n)
            try: footage.point(n, i, L[0])
            except (ValueError, OSError) as e: raise check.Refused(str(e))
            self.look_for(n)
        elif do == "clear":                                                    # recordings, to have the room back
            for x in a.get("ids") or []: self.app.desk.put_file(n, "recording", str(x))
        elif do == "throw": self.app.desk.put_file(n, str(a.get("what")), i)
        elif do == "finder": project_files.let_finder(n, a.get("yes"))          # may the Finder download for this project without asking
        elif do == "room": self.room(n, a.get("mb"), a.get("default"))     # how much its materials may take; default: the same for the projects nothing was said for
        elif do == "bring_back":
            if self.chats.get((n, FS.MAIN, "")) and self.chats[(n, FS.MAIN, "")].at_work(): raise check.Refused("The workflow is being made at this moment. Wait until it is done, or press Stop.")
            flow_maker.bring_back(n, i); self.told(n)
        else: raise check.Refused("this cannot be done with files")
        diary.note("files", project=n, do=do, what=a.get("what") or a.get("to"), id=i or a.get("ids")); project_files._room.pop(n, None); self.listed(); return project_files.view(self, n)
    def room(self, n, mb, default=None):
        try: project_files.set_limit(n, mb)
        except ValueError as e: raise check.Refused(str(e))
        if default is not None: self.app.settings.change({"materials_mb": (project_files.limit(n)["mb"] or 0) if default else 0}); self.app.tell({"type": "settings", "settings": self.app.choices()})
    def drop_in(self, project, to, name, length, read):
        """a file dropped on the page Files: copied piece by piece into the project itself, then it is a recording or a material of it"""
        n = FS.read(project)["name"]; name = os.path.basename(str(name).replace("\\", "/")).strip(" .")
        if not name or safe.device(name) or re.search(r'[<>:"/\\|?*\x00-\x1f]', name): raise check.Refused("This name cannot be used for a file.")
        if to == "recordings" and not name.lower().endswith(footage.CLIPS): raise check.Refused("Only films can be recordings.")
        if to != "recordings" and not project_files.kind(name): raise check.Refused(f"Not taken: {name}. Pictures, clips, sounds, fonts and texts can be used.")
        if to != "recordings": project_files.fits(n, length)
        if length > (safe.free_bytes(places.SPACE) or 0) - 2e9: raise check.Refused("There is not enough free space on the disk for this file.")
        d = places.project(n, "Footage", "arriving " + uuid.uuid4().hex[:6]); os.makedirs(d); f = os.path.join(d, name)
        try:
            with open(f, "wb") as h:
                while length > 0:
                    b = read(min(length, 1 << 20))
                    if not b: raise OSError("the file did not come through completely")
                    h.write(b); length -= len(b)
            if to == "recordings": footage.take(n, f, True)
            else: q, had = footage.beside(places.project(n, places.FIXED), f); had or footage.lay(f, q, True)
        finally: shutil.rmtree(d, ignore_errors=True)
        diary.note("files", project=n, do="add", what=to, id=name); project_files._room.pop(n, None); self.listed(); return project_files.view(self, n)
    def gone(self, r):
        """the recordings of a video that are not where they were, and that something of it still has to read -> [their names]"""
        want = {x for a in r.skill["agents"] for k in range(len(a["steps"])) if (s := r.S.get(f"{a['id']}.{k}")) and s["state"] != "done" for x in r.needs(f"{a['id']}.{k}")}; given = {m for x in want for m in (r.R.get(x) or {}).get("given") or []}
        return [m["name"] for m in r.d["materials"] if m["id"] in given and m["path"].lower().endswith(footage.CLIPS) and not os.path.isfile(m["path"])]
    # ---------- the videos ----------
    def folder(self, name):
        try: return library.folder(APP, name if "/" in str(name) else f"projects/{name}")
        except ValueError: raise check.Refused("This video is not there any more.")
    def run(self, name):
        d = self.folder(name)
        with self.guard:
            r = self.runs.get(same(d))
            if not r:
                f = os.path.join(d, "flow.json"); old = None if os.path.isfile(f) else safe.read_json(os.path.join(d, "skill.json"))
                if not os.path.isfile(f) and not (isinstance(old, dict) and old.get("skill")): raise check.Refused("this video was not made in a project")
                m = flow_work.Maker(self); r = flow.FlowRun(d, m, lambda o: self.moves(d, o), "projects/" + os.path.basename(d), {"skill": old["skill"], "branch": old.get("branch") or FS.MAIN, "old": True} if old else None); r.closed += [m.shut, lambda: self.close_show(r)]; r.finished += [self.listed, lambda: self.learner(r.d["skill"]).soon(), lambda: self.grower.soon(r), lambda: flow_tools.finished(r)]; self.runs[same(d)] = r
            return r
    def moves(self, d, o):
        """every event of a run goes out with how the video stands (engine/standing.py), so no page has to work it out"""
        if o.get("type") != "flow": return self.app.tell(o)
        r = self.runs.get(same(d))
        if not r: return                                                      # it is only being opened: whoever opens it reads it then
        o["run"]["now"] = self.now(r, o["run"]); o["run"].update(inside=self.inside(r), assigned=self.assigned(r)); self.app.tell(o)
    def now(self, r, view=None):
        ph = self.app.phone
        with r.lock: return standing.of(r, [] if r.d.get("old") or not hasattr(r, "Q") else ph.inbox(r, view or r.view(), os.path.basename(r.folder), [dict(x) for x in r.r["says"]], words=False))
    def inside(self, r):
        """what each one inside an agent's step did (engine/flow_block.py writes a line for every call) -> {step: {who: {calls, credits, seconds, back, models}}}. Read again only when the file is another"""
        f = os.path.join(r.folder, "Made", "ledger.jsonl")
        try: k = os.stat(f); mark = (k.st_size, k.st_mtime_ns)
        except OSError: return {}
        if (old := self.did.get(same(f))) and old[0] == mark: return old[1]
        out = {}
        try:
            with open(f, encoding="utf-8", errors="replace") as h: L = h.read().splitlines()
        except OSError: return old[1] if old else {}
        for l in L:
            try: x = json.loads(l); c, s = float(x.get("credits") or 0), float(x.get("seconds") or 0)
            except (ValueError, TypeError, AttributeError): continue           # a line that is half written
            if x.get("for") == "learning" or not x.get("step") or not x.get("worker"): continue      # learning is not the video's
            w = out.setdefault(str(x["step"]).split("~")[0], {}).setdefault(str(x["worker"]).split("/")[0], {"calls": 0, "credits": 0, "seconds": 0, "back": 0, "models": []}); w["calls"] += 1; w["credits"] = round(w["credits"] + c, 2); w["seconds"] = round(w["seconds"] + s, 1); w["back"] += x.get("why") == "sent back"
            if x.get("model") and x["model"] not in w["models"]: w["models"].append(x["model"])
        self.did[same(f)] = (mark, out); return out
    def assigned(self, r):
        """whom the top agent chose for this video, and whom each of them chose inside (flow/assigned.json) -> {agent: {part, workers}}; part "" and nobody inside: not assigned. Read again only when the file is another"""
        f = os.path.join(r.folder, "Made", "assigned.json"); old = self.did.get(same(f))
        try:
            k = os.stat(f); mark = (k.st_size, k.st_mtime_ns)
            if old and old[0] == mark: return old[1]
            with open(f, encoding="utf-8-sig") as h: d = json.load(h)
            out = {str(i): {"part": str(x.get("part") or "")[:300], "workers": [str(w) for w in x.get("workers") or []]} for i, x in d.items()}
        except FileNotFoundError: return {}
        except (OSError, ValueError, TypeError, AttributeError): return old[1] if old else {}      # it is being written at this moment
        self.did[same(f)] = (mark, out); return out
    def videos(self):
        """every video that was made with a skill -> [{name, title, state, branch, skill}], the newest first"""
        out = []
        for f in sorted((f for d in places.videos() if os.path.isfile(f := os.path.join(d, "project.json"))), key=os.path.getctime, reverse=True):
            d = os.path.dirname(f); r = self.runs.get(same(d)); k = r.d if r else safe.read_json(os.path.join(d, "flow.json")); old = False
            if not k: k, old = safe.read_json(os.path.join(d, "skill.json")), True
            if not isinstance(k, dict) or not k.get("skill"): continue
            try: t = check.read(f).get("title") or os.path.basename(d)
            except (OSError, ValueError): continue
            out.append({"name": "projects/" + os.path.basename(d), "title": t, "state": standing.state(r.r if r else k.get("run"), bool(r), bool(old or k.get("old"))), "branch": k.get("branch") or FS.MAIN, "skill": places.project_of(d) or k["skill"]})      # the folder it lies in says whose it is
        return out
    def skills(self):
        n_ = {f"projects/{x['id']}": len(standing.waiting(x["items"])) for x in self.app.lead.look()}; V, out = [{**v, "waits": n_.get(v["name"], 0)} for v in self.videos()], []
        for n in FS.names():
            out_ = False
            try: d = FS.read(n); b = FS.branches(d); bad = ""; out_ = not d["trusted"] and bool(d.get("outside"))
            except (FS.SkillError, OSError) as e: b, bad = [FS.MAIN], str(e)
            out.append({"name": n, "branches": b, "videos": [{k: v[k] for k in ("name", "title", "state", "branch", "waits")} for v in V if v["skill"] == n], "proposals": self.new_ones(n), **({"problem": bad} if bad else {}), **({"outside": True} if out_ else {})})
        return {"skills": out}
    def new_ones(self, name):
        """how many proposals of the learner wait for him"""
        try: return sum(p["state"] == "new" for p in (FS.read(name).get("learn") or {}).get("proposals") or [])
        except (FS.SkillError, OSError): return 0
    def materials(self, r):
        given = {}
        for i, x in r.R.items():
            for m in x.get("given") or []: given.setdefault(m, i)
        return {"variable": [{"id": m["id"], "name": os.path.basename(m["path"]) or m["name"], "length": m.get("length"), "given": given.get(m["id"]), **({"gone": True} if not os.path.isfile(m["path"]) else {})} for m in r.d["materials"]], "fixed": [{"name": f["name"], "agent": a["name"], "count": FS.count(f)} for a in r.skill["agents"] for f in a["fixed"] if f["name"] != "kit"], "needs": finds.shown(r)}
    def video(self, name):
        r = self.run(name); r.refresh(); d = r.d; return {"video": {"name": r.name, "title": flow_tools.title_of(r), "skill": d["skill"], "branch": d.get("branch") or FS.MAIN}, "skill": FS.view(d["skill"], d.get("branch")), "run": {**r.view(), "now": self.now(r), "inside": self.inside(r), "assigned": self.assigned(r)}, "materials": self.materials(r)}
    def new_video(self, a, show=True):
        d = FS.read(str(a.get("skill") or "")); b = a.get("branch") or FS.MAIN; FS.on(d, b); n = sum(v["skill"] == d["name"] for v in self.videos()) + 1
        folder = os.path.dirname(self.app.new(str(a.get("title") or "").strip() or f"Video {n}", shape=d.get("shape") or FS.SHAPES[0], show=show, project=d["name"])); safe.write_json(os.path.join(folder, "flow.json"), {"skill": d["name"], "branch": b, "materials": []}); diary.note("flow video", video="projects/" + os.path.basename(folder), skill=d["name"], branch=b)
        self.app.tell({"type": "flow_skill", "name": d["name"]}); return {"ok": True, "video": "projects/" + os.path.basename(folder)}
    def add(self, r, files, sent=None):
        """files for a video: a recording goes to the footage of its project, once for all its videos; anything else into the video's Given (engine/footage.py). sent: the phone's own mark -> the ids of the materials"""
        L, out = [], []
        for f in files:
            if os.path.isfile(f):
                try: L.append(footage.receive(f, r.folder))
                except OSError as e: raise check.Refused(e.strerror if e.errno == 28 else f"{os.path.basename(f)} could not be brought into the project: another program is using it. Try again.")
        with r.lock:
            for f, new in L:
                m = next((m for m in r.d["materials"] if same(m["path"]) == same(f)), None)
                if m:
                    out.append(m["id"])
                    if sent: m["sent"] = sent
                    continue
                long = None
                if f.rsplit(".", 1)[-1].lower() in ("mp4", "mov", "mkv", "webm", "avi", "m4v", "mp3", "wav", "m4a", "ogg", "flac", "aac"):
                    try: long = round(float(subprocess.run(["ffprobe", "-v", "error", *safe.SAFE_IN, "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True, timeout=60).stdout), 1)
                    except (OSError, ValueError, subprocess.SubprocessError): pass
                r.d["materials"].append({"id": "m" + uuid.uuid4().hex[:7], "name": os.path.basename(f), "path": f.replace("\\", "/"), "length": long, **({"sent": sent} if sent else {})}); out.append(r.d["materials"][-1]["id"])
            r.save()
        self.listed(); return out
    def listed(self):
        """the list to find things by is written anew, behind everything else"""
        t, self.lister = getattr(self, "lister", None), threading.Timer(2, lambda: os.path.isdir(places.SPACE) and workspace.write_list()); self.lister.daemon = True; t and t.cancel(); self.lister.start()
    # ---------- the skill ----------
    def told(self, name, was=None):
        """a skill was changed: its pages and its videos hear it"""
        self.app.tell({"type": "flow_skill", "name": name, **({"was": was} if was else {})})
        for r in list(self.runs.values()):
            if r.d.get("skill") == name:
                with r.lock: r.refresh(); r.pump() if r.r["state"] == "running" else None; r.tell(True)
    def moved(self, fit, new):
        """the videos of a renamed skill, or of a branch that is gone, follow"""
        for v in self.videos():
            f = os.path.join(places.at(v["name"]), "flow.json"); r = self.runs.get(same(os.path.dirname(f)))
            if not fit(v): continue
            if r:
                with r.lock: r.d.update(new); r.stamp = None; r.save()
            for g in (f, os.path.join(os.path.dirname(f), "skill.json")):
                if not r or g != f:
                    d = safe.read_json(g)
                    if isinstance(d, dict): safe.write_json(g, {**d, **new})
    def once(self, i, do):
        """a page that got no answer sends the same change again, with the same id: it is done one time, and the answer is the one it had"""
        if not isinstance(i, str) or not 8 <= len(i) <= 64: return do()
        with self.saving:
            if i not in self.saved:
                try: self.saved[i] = (do(), None)
                except FS.SkillError as e: self.saved[i] = (None, str(e))
                while len(self.saved) > 500: self.saved.pop(next(iter(self.saved)))
            n, why = self.saved[i]
        if why is not None: raise FS.SkillError(why)
        return n
    def ops(self, name, branch, ops, did=None):
        """the one door for changes of a skill, from the page and from the chat beside it. A new agent without a model gets the one of the settings"""
        S = getattr(self.app, "settings", None); usual = S.d["agent_model"] if S else "opus"
        ops = [{**o, "agent": {"model": usual, **o["agent"]}} if isinstance(o, dict) and o.get("op") == "agent.add" and isinstance(o.get("agent"), dict) and o["agent"].get("kind") != "tool" else o for o in ops] if isinstance(ops, list) else ops
        if isinstance(ops, list) and any(isinstance(o, dict) and o.get("op") == "rename" and o.get("to") != name for o in ops): return self.renamed(name, branch, ops, did)
        n = FS.apply(name, branch, ops, did); return self.changed(name, n, branch, ops)
    def renamed(self, name, branch, ops, did):
        """a project is a folder: with its name everything in it comes to lie elsewhere, so nothing of it is held open meanwhile"""
        open_ = self.app.show; mine = open_ and places.project_of(open_.dir) == name; back = places.name(open_.path) if mine else None
        with self.app.change:
            self.emptied(name)
            if mine: self.app.shut()
            try: n = FS.apply(name, branch, ops, did)
            except OSError as e: print("rename:", repr(e), flush=True); raise check.Refused("Another program is using one of the project's files, so it keeps its name. Close what shows it and try again.")
        import project_chat; project_chat.moved(name, n); self.moved(lambda v: v["skill"] == n, {"skill": n})
        if back and os.path.isfile(places.at(back)): self.app.open(places.at(back))
        self.listed(); return self.changed(name, n, branch, ops)
    def emptied(self, project=None):
        """nothing of a project (or of the whole workspace) is held any more. Refused while something of it is at work"""
        with self.guard:
            R = {k: r for k, r in self.runs.items() if project in (None, r.d.get("skill"))}; C = {k: c for k, c in self.chats.items() if project in (None, k[0])}; l = {k: x for k, x in self.learners.items() if project in (None, k)}
            if any(r.at_work() for r in R.values()) or any(c.at_work() for c in C.values()) or any(x.works for x in l.values()) or any(project in (None, r.d.get("skill")) for r in self.tests.values()): raise check.Refused(f"{'Something' if project is None else project} is at work. Wait until it is done, or press Stop, then try again.")
            self.aparts.let_go(project)
            for k, r in R.items(): r.rest(); r.save(); r.let_go = True; r.stamp = None; self.runs.pop(k, None)
            for k, c in C.items(): self.chats.pop(k, None); c.close()
            for k, x in l.items(): self.learners.pop(k, None); x.close()
            for k, s in list(self.shows.items()):
                if project in (None, places.project_of(s.dir)): self.shows.pop(k); s.over = True
            self.did = {}
    def changed(self, name, n, branch, ops):
        for k, c in list(self.chats.items()):
            if k[0] == n and c.alive() and not c.at_work(): c.close()          # the next message starts it with the new instructions
        self.told(n, name if n != name else None); diary.note("flow skill changed", skill=n, branch=branch or FS.MAIN, ops=[o.get("op") for o in ops]); return n
    def pick(self, name, branch, aid, to):
        """files for an agent's own resources or its examples, chosen in the window of Windows: they come into the project's Materials, so the project stays whole"""
        if to not in ("fixed", "examples"): raise check.Refused("to is fixed or examples")
        a = next((a for a in FS.on(FS.read(name), branch)["agents"] if a["id"] == aid), None)
        if not a: raise check.Refused(f"there is no agent '{aid}' in this project")
        return {"ok": True, "skill": self.take_files(name, branch, a, to, [f.replace("\\", "/") for f in self.app.pick("files")])}
    def take_files(self, name, branch, a, to, F):
        if F:
            project_files.fits(name, sum(os.path.getsize(f) for f in F if not safe.inside(f, places.project(name)) and not footage.beside(places.project(name, places.FIXED), f)[1]))
            for k, f in enumerate(F):
                if not safe.inside(f, places.project(name)): q, had = footage.beside(places.project(name, places.FIXED), f); had or footage.lay(f, q, link=False); F[k] = q.replace("\\", "/")
            have = {x["name"] for x in a[to]}
            def free(n):
                k, base = 2, n
                while n in have: n = f"{base} ({k})"; k += 1
                have.add(n); return n
            new = [{"name": free(os.path.basename(f)), "file": f} for f in F] if to == "examples" else [{"name": free(os.path.basename(F[0]) if len(F) == 1 else os.path.basename(os.path.dirname(F[0])) or "Files"), "files": F}]
            self.ops(name, branch, [{"op": "agent.set", "id": a["id"], "set": {to: a[to] + new}}])
        return FS.view(name, branch)
    def test(self, name, branch, aid, video):
        """one agent alone on what a finished video holds: on a copy, thrown away afterwards, so that video stays as it is. What it made comes as lines of its chat"""
        r, a, to, src = self.copy_of(name, branch, aid, video); c = self.chat(name, branch, aid)
        def heard(k, r, out, s, j):
            for g in j.gives:
                if out.get(g) and (t := flow_tools.view(r, g, out[g]).strip()): c.say("claude", f"**{r.Q[g]['name']}**\n{t[:12000]}")
            c.say("note", f"{'; '.join(j.step['works']) or a['name']}: done, {round(s['credits']):,} credits")
        c.say("note", f"Test on {flow_tools.title_of(src)}"); threading.Thread(target=self.tested, args=(r, aid, to, heard, lambda e: e and c.say("error", f"The test stopped: {e}")), daemon=True).start()
    def copy_of(self, name, branch, aid, video):
        src = self.run(video); d = FS.read(name); a = next((a for a in FS.on(d, branch)["agents"] if a["id"] == aid), None)
        if not a: raise check.Refused(f"there is no agent '{aid}' in this project")
        if not d["trusted"]: raise check.Refused(FS.not_run(d))
        if src.d.get("old") or src.d.get("skill") != d["name"] or src.r["state"] != "finished": raise check.Refused("a test needs a finished video of this project")
        if any(t.d.get("testing") == [name, aid] for t in self.tests.values()): raise check.Refused(f"{a['name']} is being tested already")
        i = "test/" + uuid.uuid4().hex[:8]; to = safe.tmpdir("flow_test_")
        with src.lock:
            state = {**json.loads(json.dumps(src.d)), "skill": d["name"], "branch": branch, "testing": [name, aid]}; shutil.copytree(os.path.join(src.folder, "Made"), os.path.join(to, "Made"), ignore=shutil.ignore_patterns("analysis", "asked"))
            for f in ("project.json", "measured.json"):
                if os.path.isfile(os.path.join(src.folder, f)): shutil.copyfile(os.path.join(src.folder, f), os.path.join(to, f))
        state["run"].update(requests=[], hold=None, notes=[]); f = os.path.join(to, "project.json"); p = safe.read_json(f)      # its rules count here, also those from this video's own notes
        if p:
            for k, v in (p.get("folders") or {}).items():                      # a folder inside the video's own is read where it lies
                if not os.path.isabs(v): x = os.path.join(src.folder, v); p["folders"][k] = os.path.abspath(x if os.path.exists(x) else places.at(v)).replace("\\", "/")
            safe.write_json(f, p)
        safe.write_json(os.path.join(to, "flow.json"), state); r = flow.FlowRun(to, flow_work.Maker(self), name=i); self.tests[i] = r; return r, a, to, src
    def tested(self, r, aid, to, heard, over):
        a, bad = r.A[aid], None; r.rouse(aid)                                  # also an agent the skill got after that video was finished
        try:
            for n in range(len(a["steps"])):
                k = f"{aid}.{n}"; used = {x: r.R[x]["v"] for x in r.needs(k)}; lack = [r.Q[x]["name"] for x, v in used.items() if not v]
                if lack: raise flow.Broke(f"this video has no {', '.join(lack)}")
                j = flow.Job(r, a, n, "", used, {}, 1); j.again = "edit" in r.maker.tools_of(j); s = r.S[k]; s.update(state="working", job=j.id, t0=None, credits=0); r.jobs[k] = j; 
                with safe.working_for(j): out = r.maker(j)
                r.jobs.pop(k, None); s["state"] = "done"
                for g in j.gives:
                    if out.get(g): r.store(g, out[g])
                heard(k, r, out, s, j)
        except Exception as e: bad = e
        finally: self.tests.pop(r.name, None); r.rest(); shutil.rmtree(to, ignore_errors=True); over(bad)
    # ---------- the learner of a project, and its proposals ----------
    def learner(self, name):
        with self.guard: return self.learners.setdefault(name, Learner(self, name))
    def project(self, name): n = FS.read(name)["name"]; l = self.learners.get(n); return {"project": FL.project(n, bool(l and l.works), self.trials)}
    def heard_of(self, name): self.app.tell({"type": "flow_skill", "name": name})
    def proposal(self, name, i, do):
        """his answer to a proposal"""
        d = FS.read(name); name = d["name"]; p = FL.proposal(d, i); b = p["branch"] if p["branch"] in d["branches"] else FS.MAIN; trial = f"try {i}"
        if i in self.trials: raise check.Refused("it is being tried at this moment")
        if do == "yes":
            if p["state"] == "yes": raise check.Refused("you have said yes to this already")
            if not p["ops"]: raise check.Refused("the app cannot do this by itself")
            ops = [{**o, "date": FS.now()[:10]} if o["op"] == "rule.add" else o for o in p["ops"]]
            try: back = FL.rows(d, b, ops)[1]
            except StopIteration: raise check.Refused("what it is about was changed since")
            self.ops(name, b, ops, f"Learner: {p['text']}"); FL.set_proposal(name, i, state="yes", back=back)
        elif do == "back":
            if p["state"] != "yes": raise check.Refused("there is nothing to take back")
            self.ops(name, b, FL.taken_back(d, b, p["back"]), f"Taken back: {p['text']}"); FL.set_proposal(name, i, state="back")
        elif do == "no":
            if p["state"] == "yes": raise check.Refused("you have said yes to this: take it back instead")
            FL.set_proposal(name, i, state="no")
        elif do == "try": self.try_it(name, b, p, trial); self.heard_of(name); return {"ok": True, **self.project(name)}
        else: raise check.Refused("do is yes, no, try or back")
        self.end_trial(name, trial); self.heard_of(name); return {"ok": True, **self.project(name)}
    def end_trial(self, name, trial):
        if trial in FS.read(name)["branches"]: FS.branch(name, "delete", trial); self.drop_chats(name, trial)
    def try_it(self, name, b, p, trial):
        """the change on a branch of its own, and the agent it is about does its own step again on a copy of a finished video: he sees before and after"""
        d = FS.read(name); aid = FL.one_agent(d, b, p["ops"]) if p["ops"] and p["state"] != "yes" else None
        if not aid: raise check.Refused("this cannot be tried on one agent")
        V = [v for v in self.videos() if v["skill"] == name and v["state"] == "finished" and safe.read_json(os.path.join(places.at(v["name"]), "flow.json"))]; mine = {x["name"] for x in p["videos"]}; v = next((v for v in V if v["name"] in mine), V[0] if V else None)
        if not v: raise check.Refused("there is no finished video to try it on")
        self.end_trial(name, trial); FS.branch(name, "new", trial, b)
        try: FS.apply(name, trial, p["ops"]); r, a, to, src = self.copy_of(name, trial, aid, v["name"])
        except Exception: self.end_trial(name, trial); raise
        G = [g for s in a["steps"] for g in s["gives"]]; show = lambda run, g, c: {"id": g, "name": run.Q[g]["name"], "text": flow_tools.view(run, g, c).strip()[:20000]}
        t = {"state": "working", "video": v["title"], "agent": aid, "credits": {"before": round(sum(s["credits"] for k, s in src.S.items() if k.rsplit(".", 1)[0] == aid)), "after": 0}, "error": "", "before": [show(src, g, c) for g in G if g in src.R and (c := src.load_content(g, src.R[g]["v"]))], "after": []}
        self.trials.add(p["id"]); FL.set_proposal(name, p["id"], trial=t)
        def heard(k, r, out, s, j): t["credits"]["after"] += round(s["credits"]); t["after"] += [show(r, g, out[g]) for g in j.gives if out.get(g)]
        def over(bad):
            t.update(state="failed" if bad else "done", error=str(bad or ""))
            def fn(d): FL.proposal(d, p["id"])["trial"] = t; l = FL.of(d); l["credits"] = round((l.get("credits") or 0) + t["credits"]["after"], 1)
            try: FS.change(name, fn)
            finally: self.trials.discard(p["id"]); self.heard_of(name)
        threading.Thread(target=self.tested, args=(r, aid, to, heard, over), daemon=True).start()
    def drop_chats(self, name, branch=None):
        for k in [k for k in self.chats if k[0] == name and branch in (None, k[1])]: self.chats.pop(k).close()
    def chat(self, name, branch, agent):
        d = FS.read(name); b = branch or FS.MAIN; o = FS.on(d, b); k = (d["name"], b, agent or "")
        if agent and agent != FL.ME and not any(a["id"] == agent for a in o["agents"]): raise check.Refused(f"there is no agent '{agent}' in this project")
        if k not in self.chats: self.chats[k] = (LearnerChat if agent == FL.ME else FlowChat if agent else __import__("project_chat").ProjectChat)(self.app, d["name"], b, agent or None)
        return self.chats[k]
    # ---------- the tools an agent uses ----------
    def tool(self, name, a, who):
        """who: "Flow [video, agent]" (an agent of a run; [video, agent, piece] one of a crew) or "FlowSkill [skill, branch, agent]" (a chat beside the builder)"""
        kind, _, rest = who.partition(" "); L = json.loads(rest)
        if kind == "Flow":
            r = self.tests.get(L[0]) or self.run(L[0]); s = self.show(r)
            if name == "spent": j = next((j for j in r.jobs.values() if j.agent["id"] == L[1]), None); j and j.spend(max(0.0, min(50.0, float(a.get("dollars") or 0))), "google_voice"); return "", False
            if name == "asked": import hands; hands.asked(r, L[1]); return "", False
            if name == "edit":
                calls = a.get("calls"); calls = json.loads(calls) if isinstance(calls, str) else calls; calls = [calls] if isinstance(calls, dict) else calls
                if not isinstance(calls, list) or not calls: raise check.Refused('send calls: a list like [{"do": "show"}]')
                try: ok, t = r.maker.edit(r, L[1], calls, *L[2:3])
                except PermissionError as e: raise check.Refused(str(e))
                return t, not ok
            if name == "look":
                if not any(j.agent["id"] == L[1] for j in r.jobs.values()): raise check.Refused("this agent is not at work now")
                if not s or not s.plan: raise check.Refused("there is no video to look at yet")
                return self.app.look(a["at"], a.get("in"), s)
            raise check.Refused(f"there is no tool '{name}' here")
        n, b, agent = L
        if name in flow_maker.TOOLS.split(",") and name != "skill_ops":
            if agent: raise check.Refused("only the chat of the project makes its workflow")
            return self.chat(n, b, None).tool(name, a)
        if name == "propose":
            if agent != FL.ME: raise check.Refused("only the learner proposes")
            L = a.get("proposals"); L = json.loads(L) if isinstance(L, str) else L; made = FL.take_in(n, L, FL.before(places.project(n, places.VIDEOS, "_"), n)); self.heard_of(n)
            return (f"{len(made)} of {len(L or [])} are before the owner now" + "".join(f"\n- {p['text']}" + ("" if p["ops"] else " (as words: the app cannot write this one itself)") + "".join(f"\n  {r['what']}: {r['was'] or '-'} -> {r['now'] or '-'}" for r in p["change"]) for p in made)) if made else "Nothing new: he has answered these before, or they change nothing.", False
        if name == "my_skill":
            if not agent or agent == FL.ME: raise check.Refused("this tool belongs to an agent's own chat")
            me = next(x for x in FS.on(FS.read(n), b)["agents"] if x["id"] == agent); what = a.get("do") or "read"; t = me["instructions"]
            if what == "read": return f"Your instructions (branch {b}, {len(t)} letters):\n{t or '(empty)'}", False
            if what == "write": t = str(a.get("text") or "")
            elif what == "rule":
                if not str(a.get("text") or "").strip(): raise check.Refused("a rule needs its words (text)")
                R = {k: a.get(k) for k in ("reach", "when", "reason") if a.get(k)}; self.ops(n, b, [{"op": "rule.add", "id": agent, "text": a["text"], "reach": "option", **R}]); return f"The rule is learnt ({dict(always='for every video', when='only when ' + str(R.get('when')), option='as something you may do where it fits')[R.get('reach', 'option')]}).", False
            elif what == "replace":
                old = str(a.get("old") or "")
                if not old or t.count(old) != 1: raise check.Refused("old must be a piece of your instructions that is there exactly once (read them first)")
                t = t.replace(old, str(a.get("new") or ""))
            else: raise check.Refused("do is read, rule, write or replace")
            if not t.strip(): raise check.Refused("the instructions cannot be empty")
            self.ops(n, b, [{"op": "agent.set", "id": agent, "set": {"instructions": t}}]); return f"Your instructions are changed on the branch {b} ({len(t)} letters).", False
        if name == "skill_ops":
            if agent: raise check.Refused("only the chat of the whole project changes the drawing")
            ops = a.get("ops"); ops = json.loads(ops) if isinstance(ops, str) else ops
            if a.get("do") != "change" and not ops: return json.dumps(FS.view(n, b), ensure_ascii=False), False
            import project_chat; return project_chat.ops(self, n, b, ops), False
        if name == "asked" and not agent: self.chat(n, b, None).asked(); return "", False
        if name == "video" and not agent: import project_chat; return project_chat.video(self, n, a), False
        raise check.Refused(f"there is no tool '{name}' here")
    def chat_tool(self, a):
        """the tool workflow in the open video's chat"""
        r = self.run(self.app.name()); what = a.get("do") or "status"; v = r.view(); wait = [i for i, x in v["resources"].items() if x["state"] == "approval"]
        if what == "run": r.start(); return "The workflow runs. The owner sees every step under the preview."
        if what == "stop": r.stop(); return "The workflow is stopped."
        Q = [q for q in v["questions"] if q["state"] == "open"]
        if what == "answer" and re.match(r"not now\b", str(a.get("answer") or "").strip(), re.I): r.park(re.sub(r"^not now\W*", "", str(a["answer"]).strip(), flags=re.I)); return "The video rests. Everything made is kept."
        if what == "answer" and v["hold"]:
            t = str(a.get("answer") or "").strip().lower(); r.leave() if t.startswith("leave") else r.go_on() if re.match(r"(go on|yes|ok)\b", t) else (_ for _ in ()).throw(check.Refused("the ceiling is reached: the answer is \"Go on\" or \"Leave the rest\"")); return "Passed on."
        if what == "answer" and len(Q) == 1 and not wait: r.answer(Q[0]["id"], text=str(a.get("answer") or "")); return "Passed on."
        if what == "answer":
            t = str(a.get("answer") or "").strip(); give = [i for i, x in v["resources"].items() if x["state"] == "give"]
            if re.match(r"go without\b", t, re.I) and give: r.give(give[0], None); return "Passed on."
            if len(wait) != 1: raise check.Refused("nothing waits for an answer" if not wait else "more than one thing waits: the owner clicks the one he means")
            if re.match(r"(approved?|yes|ok)\b\W*$", t, re.I): r.approve(wait[0])
            else: r.note(wait[0], t)
            return "Passed on."
        return "\n".join([f"Skill {r.d['skill']}, branch {r.d.get('branch') or FS.MAIN}: {standing.WORDS[standing.state(r.r)].lower()}, {v['credits']} credits." + (f" Waits for the owner's approval: {', '.join(r.Q[i]['name'] for i in wait)}." if wait else "") + (f" It rests: {v['parked']['why']}." if v["parked"] else "") + (" The ceiling of credits is reached: go on, or leave the rest?" if v["hold"] else "")] + [f"- Question of {r.split(q['step'])[0]['name']}{' (it went on with its guess: ' + q['guess'] + ')' if q['state'] == 'guess' else ''}: {q['text']} [{' | '.join(q['choices'])}]" for q in v["questions"] if q["state"] in ("open", "guess") and q["step"] in r.S] + [f"- {r.split(k)[0]['name']}, {'; '.join(r.step(k)['works'])}: {s['state']}" + (f", {s['credits']} credits" if s["credits"] else "") + (f": {s['error']}" if s["error"] else "") for k, s in v["steps"].items()])
    # ---------- the routes ----------
    def get(self, what, q):
        try:
            if what == "skills": return self.skills()
            if what == "skill": s = FS.view(q.get("name", ""), q.get("branch")); [a.update(code=(flow_tools.found("TOOLS", a["tool"], s["name"]) or {}).get("about", "")) for a in s["agents"] if a["kind"] == "tool"]; [a.update(own=own_skill.view(s["name"], a["id"])) for a in s["agents"] if a.get("hands") and not a.get("rests")]; s["update_off"] = own_skill.OFF; return {"skill": s}
            if what == "building": import project_chat; return {"text": project_chat.building()}
            if what == "skill/own": x = own_skill.version(own_skill.kept(FS.read(q.get("name", ""))["name"], q.get("agent", "")), int(q.get("v") or 0)); return {"text": x["text"] if x else ""}
            if what == "project": return self.project(q.get("name", ""))
            if what == "grow": return {**flow_grow.view(q.get("name", "")), "works": self.grower.works, "wrong": self.grower.wrong}
            if what == "grow/store": return {"text": flow_grow.readable(q.get("name", ""))}
            if what == "aparts": return {"kept": self.aparts.kept()}
            if what == "files": n = FS.read(q.get("name", ""))["name"]; self.look_for(n); return project_files.view(self, n)
            if what == "room": return {"room": {n: project_files.room(n)["total"] for n in FS.names()}}
            if what == "tools": return {"tools": flow_tools.listing(q.get("name") or "")}
            if what == "skill/chat": c = self.chat(q.get("name", ""), q.get("branch"), q.get("agent")); return {"lines": c.lines(), "busy": c.standing()}
            if what == "video": return self.video(q.get("name", ""))
            if what == "video/needs": return {"needs": finds.shown(self.run(q.get("name", "")))}
            if what == "video/resource":
                r = self.run(q.get("name", "")); i = q.get("id", ""); x = r.R.get(i)
                if not x: raise check.Refused("there is no such resource in this workflow")
                v = int(q.get("v") or x["v"]); c = r.load_content(i, v) if 0 < v <= x["v"] else None; return {"kind": r.Q[i]["kind"], "v": v if c else 0, "files": [k for f in (c or {}).get("files") or [] if (k := SHOWN.get(f.rsplit(".", 1)[-1].lower()))], "text": flow_tools.view(r, i, c) + ("\n\n" + more if v == x["v"] and (more := flow_work.closing(r, i)) else "") if c else ""}
        except (FS.SkillError, flow.Refused, TimeoutError) as e: raise check.Refused(str(e))
        return None
    def made_file(self, name, i, v, n):
        """the file behind a film or picture that the page shows of a resource: the n-th of those it was told (video/resource, files)"""
        r = self.run(name); c = r.load_content(i, v) if i in r.R and 0 < v <= r.R[i]["v"] else None; L = [f for f in (c or {}).get("files") or [] if f.rsplit(".", 1)[-1].lower() in SHOWN]
        return self.app.may(L[n]) if 0 <= n < len(L) and os.path.isfile(L[n]) else None
    def build(self, name, a):
        """a project from a watched reference (engine/build_from_reference.py), in two steps like the talk with him: do "read" -> what the app sees in it and its questions; do "make" with his answers -> the project"""
        import build_from_reference as B
        folder = str(a.get("reference") or ""); kept = os.path.join(folder, "form.json"); guard = threading.Lock()
        if a.get("do") == "watch":                                             # the video itself, by its place on this PC -> the tables; its stills lie in the app's cache only
            import watch_reference as W; video = os.path.abspath(str(a.get("video") or "")); folder = folder or os.path.join(places.STATE, "watch", "file " + re.sub(r"\W+", "-", os.path.splitext(os.path.basename(video))[0])[:40])
            if not os.path.isfile(video): raise check.Refused("there is no video at that place")
            os.makedirs(folder, exist_ok=True); d = W.watch(video, folder, at_once=2); led = [json.loads(l) for l in open(os.path.join(folder, "ledger.jsonl"), encoding="utf-8")]; diary.note("flow build", role="watchers", model="haiku", worth=round(sum(x["dollars"] for x in led), 6), tokens={}); return {"ok": True, "reference": folder.replace("\\", "/"), "stretches": len(d["rows"]), "clock": d["clock"]}
        if not os.path.isfile(os.path.join(folder, "tables.json")): raise check.Refused("this reference was not watched yet")
        def ask(model, prompt, role):
            t0 = time.time(); w = self.worker(f"Builder {role}", {"id": "builder", "title": "Builder", "model": model, "effort": "low" if model == "haiku" else "medium", "tools": [], "turns": 1, "prompt": "You read tables that watchers made of a finished video, for an app that builds workflows. Answer exactly in the form asked for.", "lean": True}, lambda o: None)
            try: return w.ask(prompt)
            finally:
                w.close(); diary.note("flow build", role=role, model=model, worth=round(w.worth, 6), tokens=w.use)
                with guard, open(os.path.join(folder, "ledger.jsonl"), "a", encoding="utf-8") as h: h.write(json.dumps({"role": role, "model": model, "dollars": round(w.worth, 6), "seconds": round(time.time() - t0, 1), **w.use}) + "\n")
        if a.get("do") == "read": f = B.read_form(B.tables(folder), ask); safe.write_json(kept, f); return {"ok": True, "form": f, "say_back": B.say_back(f), "questions": B.questions(f)}
        r = B.build(name, folder, ask, a.get("answers"), form=safe.read_json(kept)); self.app.tell({"type": "flow_skill", "name": r["name"]}); return {"ok": True, **r}
    def post(self, what, a):
        name, branch, text = str(a.get("name") or ""), a.get("branch") or None, a.get("text")
        try:
            if what == "skill":
                try: n = self.once(a.get("id"), lambda: self.ops(name, branch, a.get("ops"))); return {"ok": True, "skill": FS.view(n, branch)}
                except FS.SkillError as e: return {"ok": False, "why": str(e)}
            if what == "skill/new": n = FS.new(name); diary.note("flow skill", event="made", skill=n); self.app.tell({"type": "flow_skill", "name": n}); return {"ok": True, "name": n}
            if what == "branch":
                do, b = a.get("do"), str(a.get("branch") or ""); B = FS.branch(name, do, b, a.get("from"))
                if do in ("up", "delete"): self.moved(lambda v: v["skill"] == name and v["branch"] == b, {"branch": FS.MAIN}); self.drop_chats(name, b)
                self.told(name); return {"ok": True, "branches": B}
            if what == "grow":
                if a.get("do") == "now": r = self.run(str(a.get("video") or "")); self.grower.soon(r); return {"ok": True}      # a video that was finished before it was switched on
                v = flow_grow.switch(name, a); self.told(v["name"]); return {"ok": True, **v}
            if what == "tools/fresh":                                          # the code of the studio's tools as it is on the disk now, without closing the app: other videos may be at work in it. What runs at this moment ends with the old code
                import importlib, flow_tools_studio; importlib.reload(flow_tools_studio); return {"ok": True}
            if what == "aparts": return self.clear_found(a.get("do"))
            if what == "files": return self.files(a)
            if what == "skill/build": return self.build(name, a)
            if what == "proposal": return self.proposal(name, str(a.get("id") or ""), a.get("do"))
            if what == "skill/chat": c = self.chat(name, branch, a.get("agent")); c.on = a.get("on"); F = [self.app.files[i] for i in a.get("files") or [] if i in self.app.files]; c.tell_it(str(text or ""), F) if not a.get("agent") else c.tell_it(str(text or "")); [self.app.files.pop(f["id"], None) for f in F]; return {"ok": True}
            if what == "skill/chat_stop": c = self.chat(name, branch, None); c.stop(); return {"ok": True}
            if what == "skill/own":                                            # back to an earlier version of what an agent wrote for itself
                n = FS.read(name)["name"]; i = str(a.get("agent") or "")
                if i not in [x["id"] for x in FS.read(n)["agents"]]: raise check.Refused("there is no such agent in this workflow")
                try: own_skill.back(n, i, a.get("v"))
                except (ValueError, TypeError) as e: raise check.Refused(str(e))
                self.told(n); return {"ok": True}
            if what == "skill/update":                                         # the agents bring their skills up to date from the last video in which they worked
                n = FS.read(name)["name"]
                if own_skill.OFF: raise check.Refused("The agents do not change their skills for now")
                for v in sorted((v for v in self.videos() if v["skill"] == n and v["state"] == "finished"), key=lambda v: -own_skill.made(places.at(v["name"]))):      # the newest is the one that was made last, whatever was written to since
                    r = self.run(v["name"])
                    if r.at_work(): raise check.Refused("they are at it")
                    if r.not_yet(): r.up_to_date(); return {"ok": True, "video": r.name}
                raise check.Refused("every agent's skill knows its last video already")
            if what == "skill/pick": return self.pick(name, branch, str(a.get("id") or ""), a.get("to"))
            if what == "skill/test": self.test(name, branch or FS.MAIN, str(a.get("agent") or ""), a.get("video")); return {"ok": True}
            if what == "video/new": return self.new_video(a, show=a.get("open") is not False)      # open: false = it is made and run, and what is open on the PC stays open (as from the phone); then no folder has to be chosen first
            if not what.startswith("video/"): return None
            r = self.run(a.get("video") or a.get("name") or ""); do = what[6:]
            if do == "need":                                                 # what the video needs and the project does not have: his own file, another one, or none
                w = a.get("what"); F = ([self.app.files.pop(i)["path"] for i in a.get("files") or [] if i in self.app.files] or self.app.pick("materials")) if w == "own" else []
                try: did = finds.change(r, str(a.get("id") or ""), w, F)
                except ValueError as e: raise check.Refused(str(e))
                if did: project_files._room.pop(r.d["skill"], None); self.app.tell({"type": "files", "name": r.d["skill"]}); r.look_again(did)
                return {"materials": self.materials(r)}
            if do == "pick": self.add(r, self.app.pick("files")); return {"materials": self.materials(r)}
            if do == "add":                                                  # what was dropped on the page (POST /upload copied it into the video), or files named by their place on this PC (they stay where they are, as with the file window)
                F = [self.app.files.pop(i)["path"] for i in a.get("files") or [] if i in self.app.files] + [os.path.abspath(q) for q in [self.app.may(p) for p in a.get("paths") or []] if os.path.isfile(q)]; self.add(r, F); return {"materials": self.materials(r)}
            if do == "give": r.give(str(a.get("resource") or ""), a.get("material"), a.get("add"))
            elif do == "run":
                self.look_for(r.d["skill"]); r = self.run(r.name)
                if (g := self.gone(r)): raise check.Refused(f"{g[0]} is not where it was. Open the project's Files and show where it lies.")
                r.start()
            elif do == "stop": r.stop()
            elif do == "approve": r.approve(str(a.get("resource") or ""))
            elif do == "note": r.note(str(a.get("on") or ""), text, a.get("at"), a.get("reach"), a.get("when"), a.get("reason"), a.get("pieces"))
            elif do == "answer": r.answer(str(a.get("id") or ""), a.get("choice"), text)
            elif do == "leave": r.leave()
            elif do == "park": r.park(text)
            elif do == "word": r.say_word(text)
            elif do == "again": r.again(str(a.get("agent") or ""))
            elif do == "go_on": r.go_on(str(a.get("agent") or "") or None)
            else: return None
            diary.note("flow", video=r.name, do=do, on=a.get("resource") or a.get("on") or a.get("agent") or a.get("id"), text=text, moment=a.get("at"), reach=a.get("reach"), choice=a.get("choice")); return {"ok": True}
        except (FS.SkillError, flow.Refused, TimeoutError) as e: raise check.Refused(str(e))
    # ---------- the app closes, or a video goes ----------
    def at_work(self): return any(r.at_work() for r in list(self.runs.values())) or bool(self.tests) or bool(self.grower.works) or any(l.works for l in list(self.learners.values())) or any(c.at_work() for c in list(self.chats.values()))
    def forget(self, folder):
        with self.guard: r = self.runs.pop(same(folder), None)
        if r: r.stop(); r.rest()
    def end(self):
        self.grower.close()
        for l in list(self.learners.values()): l.close()
        for r in list(self.runs.values()):
            try: r.stop("The app on the PC was closed in the middle of the work.") if r.at_work() else r.rest()
            except Exception as e: print("flows: end", repr(e), flush=True)
        for r in list(self.tests.values()): [r.halt_job(k) for k in list(r.jobs)]; r.rest()
        L = [*self.runs.values(), *self.tests.values()]; t0 = time.time()
        while any(r.ending for r in L) and time.time() - t0 < 5: time.sleep(0.05)      # what a stopped agent had spent is still being written down
        [r.save_soon(True) for r in self.runs.values() if r.keeping]
        for c in list(self.chats.values()):
            try: c.close()
            except Exception as e: print("flows: end", repr(e), flush=True)

class Learner:
    """the learner of one project, at work by itself: some minutes after the last finished video, never while a video of the project is being made. Opening the app never starts it"""
    def __init__(self, flows, name): self.flows, self.name, self.works, self.clock, self.w, self.more = flows, name, False, None, None, False
    def soon(self, wait=None):
        c, self.clock, self.more = self.clock, None, self.works; c and c.cancel()
        if self.works: return                                                  # it works at this moment: what is new comes after
        self.clock = threading.Timer(float(os.environ.get("LEARN_WAIT") or 300) if wait is None else wait, self.go); self.clock.daemon = True; self.clock.start()
    def close(self):
        c, self.clock = self.clock, None; c and c.cancel(); w = self.w; w and w.close()
    def busy(self): return any(r.d.get("skill") == self.name and r.at_work() for r in list(self.flows.runs.values()))
    def ask(self, text):
        spec = flow_work.stand_in()
        if spec is not None: return json.dumps(spec.get(FL.ME) or {"proposals": []}), 0.01      # free checks: no model
        self.w = self.flows.worker(f"Learner {self.name}", {"id": FL.ME, "title": "Learner", "model": "opus", "effort": "high", "tools": [], "turns": 4, "prompt": FL.PROMPT}, lambda o: None)
        try:
            with flow_work.ROOM: return self.w.ask(text), self.w.worth
        finally: w, self.w = self.w, None; w.close()
    def go(self):
        self.clock = None
        if self.works: return
        if self.busy(): return self.soon(max(1.0, float(os.environ.get("LEARN_WAIT") or 300) / 5))
        try:
            if not FL.unread(FS.read(self.name)): return
            self.works = True; self.flows.heard_of(self.name); made = FL.learn(self.name, self.ask); diary.note("flow learner", skill=self.name, proposals=[p["text"] for p in made])
        except Exception as e: print("flows: learner", repr(e), flush=True)
        finally:
            if self.works:
                self.works = False; self.flows.heard_of(self.name)
                if self.more: self.soon()

AGENT = """

---
THE FRAME (from the app, not part of your instructions): you are the agent "{title}" of the skill "{skill}" (branch {branch}), model {model}. The text above is your own instructions when a video runs you.
You read: {reads}. Your work: {works}. You give: {gives}.
The owner is working with you one-to-one to build these instructions. When he corrects you, keep it with the tool `my_skill` so it holds next time: a correction as one short rule (do: rule), with how far it reaches: "always" only when he said it is for every video; "when" with the case, when it is for one kind of video; else "option", something you may do where it fits, with the reason he gave. He has seen agents force one remark into every video: never make more of his words than he said. A change of how you work in the instructions themselves (read them first; change only what he asked; keep the answer forms the app reads), and say in one line what you changed. You can change nothing else: not other agents, not a video, not files.
Answer in a few short plain sentences: he is not a programmer."""
WHOLE = """You are the chat beside the drawing of the skill "{skill}" (branch {branch}) in the owner's video app. The owner is not a programmer: answer in a few short plain sentences.
A skill is resources and agents. An agent has a name, reads resources, works, and gives resources; it is linked to resources only, never to another agent. A resource with a gate stops the work until he approves it.
The skill now:
{drawing}
Your tool `skill_ops` reads the whole skill as data and changes it (agents, resources, lines). Change only what he asks for, then say in one line what you changed."""
LEARNER = """

---
THE FRAME (from the app): you talk with the owner about his project "{skill}". Below is what the record holds; videos marked as earlier were finished before the app kept records. When something should change, put it before him with the tool `propose` (it only shows him the proposal; he says yes or no on the page), and say in one line what you proposed. Answer in a few short plain sentences: he is not a programmer.
{ops}

{reading}"""
class FlowChat(SkillChat):
    """the chat with one agent of a skill, or about the whole skill: its lines go to the page as events {type: flow_chat, name, agent, who, text}"""
    def __init__(self, app, skill, branch, agent):
        self.seen = {}; self.now_does = ""; self.out = app.tell; super().__init__(app, skill, branch, agent, self.heard_line); self.folder = os.path.join(places.STATE, "flow chats", FS.slug(skill), FS.slug(self.branch), agent or "_skill"); self.take(self.read()["talks"])
    def does(self, t): return ""
    def view(self): return FS.on(FS.read(self.skill), self.branch)
    def me(self): a = next((a for a in self.view()["agents"] if a["id"] == self.agent_id), None) or {}; return {"title": a.get("name", ""), "model": a.get("model") or "sonnet", "effort": a.get("effort") or "high", "skill": a.get("instructions", ""), "a": a}
    def about(self):
        o = self.view(); N = {r["id"]: r["name"] for r in o["resources"]}; names = lambda L: ", ".join(N.get(x, x) for x in L) or "nothing"
        if not self.agent_id: return WHOLE.format(skill=self.skill, branch=self.branch, drawing="\n".join(f"- {a['name']} ({a['id']}; {a['kind']}{', ' + a['model'] if a['model'] else ''}): reads {names(a['reads'])}; gives {names([g for s in a['steps'] for g in s['gives']])}" for a in o["agents"]) or "(empty)")
        m = self.me(); a = m["a"]; return (m["skill"] or "(Your instructions are still empty: build them with the owner.)") + AGENT.format(title=m["title"], skill=self.skill, branch=self.branch, model=m["model"], reads=names(a["reads"]), works="; ".join(w for s in a["steps"] for w in s["works"]) or "not said yet", gives=names([g for s in a["steps"] for g in s["gives"]]))
    def who(self): return "FlowSkill " + json.dumps([self.skill, self.branch, self.agent_id or ""], ensure_ascii=False)
    def mcp_env(self): return {"EDITOR_WHO": self.who(), "EDITOR_TOOLS": "my_skill" if self.agent_id else "skill_ops"}
    def line(self): return f"[app: skill \"{self.skill}\", branch {self.branch}; " + (f"your one-to-one chat (agent {self.agent_id})]" if self.agent_id else "the chat of the whole skill]")
    def name_of(self, kind): return {"you": "you", "claude": self.me()["title"] if self.agent_id else "Workflow"}.get(kind, "app")
    def heard_line(self, o):
        e = o.get("entry") if o.get("type") == "chat" else None
        if not self.agent_id and (o.get("type") == "busy" or e and e["kind"] == "tool"):
            self.now_does = self.does(e["text"]) if e else ""; self.out({"type": "flow_busy", "name": self.skill, **self.standing()})
        if not e or e["kind"] not in ("you", "claude", "error", "note") or not (str(e.get("text") or "").strip() or e.get("files")) or self.seen.get(e["id"]) == e["text"]: return
        self.seen[e["id"]] = e["text"]; self.out({"type": "flow_chat", "name": self.skill, "agent": self.agent_id, "who": self.name_of(e["kind"]), "text": e["text"], "files": [f["name"] for f in e.get("files") or []], "branch": self.branch})
    def standing(self): return {"busy": self.at_work(), "now": self.now_does, "can_stop": self.at_work()}
    def lines(self): return [{"who": self.name_of(e["kind"]), "text": e["text"], "files": [f["name"] for f in e.get("files") or []], "at": e.get("at")} for e in self.log if e["kind"] in ("you", "claude", "astra", "error", "note") and (str(e.get("text") or "").strip() or e.get("files"))]
    def tell_it(self, text):
        if not text.strip(): raise check.Refused("write something first")
        if self.at_work(): raise check.Refused("it is still answering")
        d = FS.read(self.skill)
        if not d["trusted"]: raise check.Refused(FS.not_run(d))                # its instructions would be given to an agent that can read files here
        if os.environ.get("FLOW_STAND_IN"): self.say("you", text); self.say("claude", f"(stand-in) I read: {text[:200]}"); return      # free checks: no model
        self.ask(text, self.line())
class LearnerChat(FlowChat):
    """the chat with the learner of the project: it sees every finished video, also those from before the app kept records"""
    def me(self): return {"title": "Learner", "model": "opus", "effort": "high", "skill": FL.PROMPT, "a": {}}
    def about(self): old = FL.before(places.project(self.skill, places.VIDEOS, "_"), self.skill); return FL.PROMPT + LEARNER.format(skill=self.skill, ops=FL.OPS, reading=FL.reading(self.skill, (), [{**v, "title": FL.title(v) + " (earlier)"} for v in old]))[:20000]
    def mcp_env(self): return {"EDITOR_WHO": self.who(), "EDITOR_TOOLS": "propose"}
    def line(self): return f"[app: skill \"{self.skill}\"; the learner's chat]"
