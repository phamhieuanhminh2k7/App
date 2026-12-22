# The skills of format 2 and the runs of their videos inside the app: the routes /flow/... of the contract (REAL BUILD.md, section 4),
# what the runs need of the app (a project that need not be the open one, a model at work, the tools of an agent), and the chat with one agent.
import os, re, sys, json, glob, uuid, shutil, threading, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import check, crew, diary, library, safe, flow, flow_skill as FS, flow_work, flow_tools
from chat import program
from edit import Edit
from preview import Show
from skill_chat import SkillChat
ROOT = os.path.join(APP, "projects")
def same(p): return os.path.normcase(os.path.abspath(p))
def raw_items(p): return {x["id"]: json.dumps({k: v for k, v in x.items() if k != "parts"}, sort_keys=True) for t in (p or {}).get("tracks", []) for i in t["items"] for x in [i] + i.get("parts", [])}

class Flows:
    program = staticmethod(program)
    def __init__(self, app): self.app, self.runs, self.shows, self.guard, self.chats, self.tests = app, {}, {}, threading.RLock(), {}, {}
    address = property(lambda s: s.app.address); key = property(lambda s: s.app.key)
    # ---------- what a run needs of the app ----------
    def worker(self, who, a, heard): return crew.Worker(who, a, (self.app.address, self.app.key), program(), heard)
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
                if not os.path.isfile(f) and not (isinstance(old, dict) and old.get("skill")): raise check.Refused("this video was not made with a skill")
                m = flow_work.Maker(self); r = flow.FlowRun(d, m, self.app.tell, "projects/" + os.path.basename(d), {"skill": old["skill"], "branch": old.get("branch") or FS.MAIN, "old": True} if old else None); r.closed += [m.shut, lambda: self.close_show(r)]; self.runs[same(d)] = r
            return r
    def videos(self):
        """every video that was made with a skill -> [{name, title, state, branch, skill}], the newest first"""
        out = []
        for f in sorted(glob.glob(os.path.join(glob.escape(ROOT), "*", "project.json")), key=os.path.getctime, reverse=True):
            d = os.path.dirname(f); r = self.runs.get(same(d)); k = r.d if r else safe.read_json(os.path.join(d, "flow.json")); old = False
            if not k: k, old = safe.read_json(os.path.join(d, "skill.json")), True
            if not isinstance(k, dict) or not k.get("skill"): continue
            try: t = check.read(f).get("title") or os.path.basename(d)
            except (OSError, ValueError): continue
            state = "finished" if old or k.get("old") else r.status() if r else self.state_of(k); out.append({"name": "projects/" + os.path.basename(d), "title": t, "state": state, "branch": k.get("branch") or FS.MAIN, "skill": k["skill"]})
        return out
    def state_of(self, k):
        """the word of a run nobody has opened since the app started"""
        r = k.get("run") or {}; st = r.get("state") or "new"
        if st != "running": return st
        if any(s.get("state") == "working" for s in (r.get("steps") or {}).values()): return "stopped"
        return "waits" if any(x.get("state") in ("approval", "give") for x in (r.get("resources") or {}).values()) else "failed" if any(s.get("state") == "failed" for s in (r.get("steps") or {}).values()) else "stopped"
    def skills(self):
        V, out = self.videos(), []
        for n in FS.names():
            try: b = FS.branches(FS.read(n)); bad = ""
            except (FS.SkillError, OSError) as e: b, bad = [FS.MAIN], str(e)
            out.append({"name": n, "branches": b, "videos": [{k: v[k] for k in ("name", "title", "state", "branch")} for v in V if v["skill"] == n], **({"problem": bad} if bad else {})})
        return {"skills": out}
    def materials(self, r):
        given = {}
        for i, x in r.R.items():
            for m in x.get("given") or []: given.setdefault(m, i)
        return {"variable": [{"id": m["id"], "name": m["name"], "length": m.get("length"), "given": given.get(m["id"])} for m in r.d["materials"]], "fixed": [{"name": f["name"], "agent": a["name"], "count": FS.count(f)} for a in r.skill["agents"] for f in a["fixed"]]}
    def video(self, name):
        r = self.run(name); r.refresh(); d = r.d; return {"video": {"name": r.name, "title": flow_tools.title_of(r), "skill": d["skill"], "branch": d.get("branch") or FS.MAIN}, "skill": FS.view(d["skill"], d.get("branch")), "run": r.view(), "materials": self.materials(r)}
    def new_video(self, a):
        d = FS.read(str(a.get("skill") or "")); b = a.get("branch") or FS.MAIN; FS.on(d, b); n = sum(v["skill"] == d["name"] for v in self.videos()) + 1
        self.app.new(str(a.get("title") or "").strip() or f"Video {n}"); folder = self.app.show.dir; safe.write_json(os.path.join(folder, "flow.json"), {"skill": d["name"], "branch": b, "materials": []}); diary.note("flow video", video=self.app.name(), skill=d["name"], branch=b)
        self.app.tell({"type": "flow_skill", "name": d["name"]}); return {"ok": True, "video": "projects/" + os.path.basename(folder)}
    def add(self, r, files):
        with r.lock:
            have = {same(m["path"]) for m in r.d["materials"]}
            for f in files:
                if same(f) in have or not os.path.isfile(f): continue
                long = None
                if f.rsplit(".", 1)[-1].lower() in ("mp4", "mov", "mkv", "webm", "avi", "m4v", "mp3", "wav", "m4a", "ogg", "flac", "aac"):
                    try: long = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True, timeout=60).stdout), 1)
                    except (OSError, ValueError, subprocess.SubprocessError): pass
                r.d["materials"].append({"id": "m" + uuid.uuid4().hex[:7], "name": os.path.basename(f), "path": f.replace("\\", "/"), "length": long})
            r.save()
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
            f = os.path.join(APP, v["name"], "flow.json"); r = self.runs.get(same(os.path.dirname(f)))
            if not fit(v): continue
            if r:
                with r.lock: r.d.update(new); r.stamp = None; r.save()
            for g in (f, os.path.join(os.path.dirname(f), "skill.json")):
                if not r or g != f:
                    d = safe.read_json(g)
                    if isinstance(d, dict): safe.write_json(g, {**d, **new})
    def ops(self, name, branch, ops):
        n = FS.apply(name, branch, ops)
        if n != name: self.moved(lambda v: v["skill"] == name, {"skill": n}); self.drop_chats(name)
        for k, c in list(self.chats.items()):
            if k[0] == n and c.alive() and not c.at_work(): c.close()          # the next message starts it with the new instructions
        self.told(n, name if n != name else None); diary.note("flow skill changed", skill=n, branch=branch or FS.MAIN, ops=[o.get("op") for o in ops]); return n
    def pick(self, name, branch, aid, to):
        """files for an agent's own resources or its examples, chosen in the window of Windows: they stay where they are"""
        if to not in ("fixed", "examples"): raise check.Refused("to is fixed or examples")
        a = next((a for a in FS.on(FS.read(name), branch)["agents"] if a["id"] == aid), None)
        if not a: raise check.Refused(f"there is no agent '{aid}' in this skill")
        return {"ok": True, "skill": self.take_files(name, branch, a, to, [f.replace("\\", "/") for f in self.app.pick("files")])}
    def take_files(self, name, branch, a, to, F):
        if F:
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
        src = self.run(video); d = FS.read(name); a = next((a for a in FS.on(d, branch)["agents"] if a["id"] == aid), None)
        if not a: raise check.Refused(f"there is no agent '{aid}' in this skill")
        if not d["trusted"]: raise check.Refused(f"the file of the skill '{name}' was changed outside the app: it does not run")
        if src.d.get("old") or src.d.get("skill") != d["name"] or src.r["state"] != "finished": raise check.Refused("a test needs a finished video of this skill")
        if any(t.d.get("testing") == (name, aid) for t in self.tests.values()): raise check.Refused(f"{a['name']} is being tested already")
        c = self.chat(name, branch, aid); i = "test/" + uuid.uuid4().hex[:8]; to = safe.tmpdir("flow_test_")
        with src.lock:
            state = {**json.loads(json.dumps(src.d)), "skill": d["name"], "branch": branch}; shutil.copytree(os.path.join(src.folder, "flow"), os.path.join(to, "flow"), ignore=shutil.ignore_patterns("analysis", "asked"))
            for f in ("project.json", "measured.json"):
                if os.path.isfile(os.path.join(src.folder, f)): shutil.copyfile(os.path.join(src.folder, f), os.path.join(to, f))
        f = os.path.join(to, "project.json"); p = safe.read_json(f)
        if p:
            for k, v in (p.get("folders") or {}).items():                      # a folder inside the video's own is read where it lies
                if not os.path.isabs(v): x = os.path.join(src.folder, v); p["folders"][k] = os.path.abspath(x if os.path.exists(x) else os.path.join(APP, v)).replace("\\", "/")
            safe.write_json(f, p)
        safe.write_json(os.path.join(to, "flow.json"), state); r = flow.FlowRun(to, flow_work.Maker(self), name=i); r.d["testing"] = (name, aid); self.tests[i] = r
        c.say("note", f"Test on {flow_tools.title_of(src)}"); threading.Thread(target=self.tested, args=(r, aid, c, to), daemon=True).start()
    def tested(self, r, aid, c, to):
        a = r.A[aid]; r.rouse(aid)                                             # also an agent the skill got after that video was finished
        try:
            for n in range(len(a["steps"])):
                k = f"{aid}.{n}"; used = {x: r.R[x]["v"] for x in r.needs(k)}; lack = [r.Q[x]["name"] for x, v in used.items() if not v]
                if lack: raise flow.Broke(f"this video has no {', '.join(lack)}")
                j = flow.Job(r, a, n, "", used, {}, 1); j.again = "edit" in r.maker.tools_of(j); s = r.S[k]; s.update(state="working", job=j.id, t0=None, credits=0); r.jobs[k] = j; out = r.maker(j); r.jobs.pop(k, None); s["state"] = "done"
                for g in j.gives:
                    if out.get(g):
                        r.store(g, out[g]); t = flow_tools.view(r, g, out[g]).strip()
                        if t: c.say("claude", f"**{r.Q[g]['name']}**\n{t[:12000]}")
                c.say("note", f"{'; '.join(j.step['works']) or a['name']}: done, {round(s['credits']):,} credits")
        except Exception as e: c.say("error", f"The test stopped: {e}")
        finally: self.tests.pop(r.name, None); r.rest(); shutil.rmtree(to, ignore_errors=True)
    def drop_chats(self, name, branch=None):
        for k in [k for k in self.chats if k[0] == name and branch in (None, k[1])]: self.chats.pop(k).close()
    def chat(self, name, branch, agent):
        d = FS.read(name); b = branch or FS.MAIN; o = FS.on(d, b); k = (d["name"], b, agent or "")
        if agent and not any(a["id"] == agent for a in o["agents"]): raise check.Refused(f"there is no agent '{agent}' in this skill")
        if k not in self.chats: self.chats[k] = FlowChat(self.app, d["name"], b, agent or None)
        return self.chats[k]
    # ---------- the tools an agent uses ----------
    def tool(self, name, a, who):
        """who: "Flow [video, agent]" (an agent of a run) or "FlowSkill [skill, branch, agent]" (a chat beside the builder)"""
        kind, _, rest = who.partition(" "); L = json.loads(rest)
        if kind == "Flow":
            r = self.tests.get(L[0]) or self.run(L[0]); s = self.show(r)
            if name == "edit":
                calls = a.get("calls"); calls = json.loads(calls) if isinstance(calls, str) else calls; calls = [calls] if isinstance(calls, dict) else calls
                if not isinstance(calls, list) or not calls: raise check.Refused('send calls: a list like [{"do": "show"}]')
                try: ok, t = r.maker.edit(r, L[1], calls)
                except PermissionError as e: raise check.Refused(str(e))
                return t, not ok
            if name == "look":
                if not any(j.agent["id"] == L[1] for j in r.jobs.values()): raise check.Refused("this agent is not at work now")
                if not s or not s.plan: raise check.Refused("there is no video to look at yet")
                return self.app.look(a["at"], a.get("in"), s)
            raise check.Refused(f"there is no tool '{name}' here")
        n, b, agent = L
        if name == "my_skill":
            if not agent: raise check.Refused("this tool belongs to an agent's own chat")
            me = next(x for x in FS.on(FS.read(n), b)["agents"] if x["id"] == agent); what = a.get("do") or "read"; t = me["instructions"]
            if what == "read": return f"Your instructions (branch {b}, {len(t)} letters):\n{t or '(empty)'}", False
            if what == "write": t = str(a.get("text") or "")
            elif what == "rule":
                if not str(a.get("text") or "").strip(): raise check.Refused("a rule needs its words (text)")
                self.ops(n, b, [{"op": "rule.add", "id": agent, "text": a["text"]}]); return "The rule is learnt.", False
            elif what == "replace":
                old = str(a.get("old") or "")
                if not old or t.count(old) != 1: raise check.Refused("old must be a piece of your instructions that is there exactly once (read them first)")
                t = t.replace(old, str(a.get("new") or ""))
            else: raise check.Refused("do is read, rule, write or replace")
            if not t.strip(): raise check.Refused("the instructions cannot be empty")
            self.ops(n, b, [{"op": "agent.set", "id": agent, "set": {"instructions": t}}]); return f"Your instructions are changed on the branch {b} ({len(t)} letters).", False
        if name == "skill_ops":
            if agent: raise check.Refused("only the chat of the whole skill changes the drawing")
            ops = a.get("ops"); ops = json.loads(ops) if isinstance(ops, str) else ops
            if a.get("do") != "change" and not ops: return json.dumps(FS.view(n, b), ensure_ascii=False), False
            if any(isinstance(o, dict) and o.get("op") == "rename" for o in ops): raise check.Refused("the owner names his skills himself")
            self.ops(n, b, ops); return "The skill is changed; the owner sees it.", False
        raise check.Refused(f"there is no tool '{name}' here")
    def chat_tool(self, a):
        """the tool workflow in the open video's chat"""
        r = self.run(self.app.name()); what = a.get("do") or "status"; v = r.view(); wait = [i for i, x in v["resources"].items() if x["state"] == "approval"]
        if what == "run": r.start(); return "The workflow runs. The owner sees every step under the preview."
        if what == "stop": r.stop(); return "The workflow is stopped."
        if what == "answer":
            t = str(a.get("answer") or "").strip(); give = [i for i, x in v["resources"].items() if x["state"] == "give"]
            if re.match(r"go without\b", t, re.I) and give: r.give(give[0], None); return "Passed on."
            if len(wait) != 1: raise check.Refused("nothing waits for an answer" if not wait else "more than one thing waits: the owner clicks the one he means")
            if re.match(r"(approved?|yes|ok)\b\W*$", t, re.I): r.approve(wait[0])
            else: r.note(wait[0], t)
            return "Passed on."
        return "\n".join([f"Skill {r.d['skill']}, branch {r.d.get('branch') or FS.MAIN}: {r.status()}, {v['credits']} credits." + (f" Waits for the owner's approval: {', '.join(r.Q[i]['name'] for i in wait)}." if wait else "")] + [f"- {r.split(k)[0]['name']}, {'; '.join(r.step(k)['works'])}: {s['state']}" + (f", {s['credits']} credits" if s["credits"] else "") + (f": {s['error']}" if s["error"] else "") for k, s in v["steps"].items()])
    # ---------- the routes ----------
    def get(self, what, q):
        try:
            if what == "skills": return self.skills()
            if what == "skill": return {"skill": FS.view(q.get("name", ""), q.get("branch"))}
            if what == "tools": return {"tools": flow_tools.listing()}
            if what == "skill/chat": c = self.chat(q.get("name", ""), q.get("branch"), q.get("agent")); return {"lines": c.lines()}
            if what == "video": return self.video(q.get("name", ""))
            if what == "video/resource":
                r = self.run(q.get("name", "")); i = q.get("id", ""); x = r.R.get(i)
                if not x: raise check.Refused("there is no such resource in this workflow")
                v = int(q.get("v") or x["v"]); c = r.load_content(i, v) if 0 < v <= x["v"] else None; return {"kind": r.Q[i]["kind"], "v": v if c else 0, "text": flow_tools.view(r, i, c) if c else ""}
        except (FS.SkillError, flow.Refused, TimeoutError) as e: raise check.Refused(str(e))
        return None
    def post(self, what, a):
        name, branch, text = str(a.get("name") or ""), a.get("branch") or None, a.get("text")
        try:
            if what == "skill":
                try: n = self.ops(name, branch, a.get("ops")); return {"ok": True, "skill": FS.view(n, branch)}
                except FS.SkillError as e: return {"ok": False, "why": str(e)}
            if what == "skill/new": n = FS.new(name); diary.note("flow skill", event="made", skill=n); self.app.tell({"type": "flow_skill", "name": n}); return {"ok": True, "name": n}
            if what == "branch":
                do, b = a.get("do"), str(a.get("branch") or ""); B = FS.branch(name, do, b, a.get("from"))
                if do in ("up", "delete"): self.moved(lambda v: v["skill"] == name and v["branch"] == b, {"branch": FS.MAIN}); self.drop_chats(name, b)
                self.told(name); return {"ok": True, "branches": B}
            if what == "skill/chat": self.chat(name, branch, a.get("agent")).tell_it(str(text or "")); return {"ok": True}
            if what == "skill/pick": return self.pick(name, branch, str(a.get("id") or ""), a.get("to"))
            if what == "skill/test": self.test(name, branch or FS.MAIN, str(a.get("agent") or ""), a.get("video")); return {"ok": True}
            if what == "video/new": return self.new_video(a)
            if not what.startswith("video/"): return None
            r = self.run(a.get("video") or a.get("name") or ""); do = what[6:]
            if do == "pick": self.add(r, self.app.pick("files")); return {"materials": self.materials(r)}
            if do == "add":                                                  # what was dropped on the page (POST /upload copied it into the video), or files named by their place on this PC (they stay where they are, as with the file window)
                F = [self.app.files.pop(i)["path"] for i in a.get("files") or [] if i in self.app.files] + [os.path.abspath(str(p)) for p in a.get("paths") or [] if os.path.isfile(str(p))]; self.add(r, F); return {"materials": self.materials(r)}
            if do == "give": r.give(str(a.get("resource") or ""), a.get("material"), a.get("add"))
            elif do == "run": r.start()
            elif do == "stop": r.stop()
            elif do == "approve": r.approve(str(a.get("resource") or ""))
            elif do == "note": r.note(str(a.get("on") or ""), text, a.get("at"))
            elif do == "again": r.again(str(a.get("agent") or ""))
            elif do == "go_on": r.go_on(str(a.get("agent") or ""))
            else: return None
            diary.note("flow", video=r.name, do=do, on=a.get("resource") or a.get("on") or a.get("agent"), text=text, at=a.get("at")); return {"ok": True}
        except (FS.SkillError, flow.Refused, TimeoutError) as e: raise check.Refused(str(e))
    # ---------- the app closes, or a video goes ----------
    def at_work(self): return any(r.at_work() for r in list(self.runs.values())) or bool(self.tests) or any(c.at_work() for c in list(self.chats.values()))
    def forget(self, folder):
        with self.guard: r = self.runs.pop(same(folder), None)
        if r: r.stop(); r.rest()
    def end(self):
        for r in list(self.runs.values()):
            try: r.stop() if r.at_work() else r.rest()
            except Exception as e: print("flows: end", repr(e), flush=True)
        for r in list(self.tests.values()): [j.halt.set() for j in r.jobs.values()]; r.rest()
        for c in list(self.chats.values()):
            try: c.close()
            except Exception as e: print("flows: end", repr(e), flush=True)

AGENT = """

---
THE FRAME (from the app, not part of your instructions): you are the agent "{title}" of the skill "{skill}" (branch {branch}), model {model}. The text above is your own instructions when a video runs you.
You read: {reads}. Your work: {works}. You give: {gives}.
The owner is working with you one-to-one to build these instructions. When he corrects you, keep it with the tool `my_skill` so it holds next time: a correction as one short rule (do: rule), a change of how you work in the instructions themselves (read them first; change only what he asked; keep the answer forms the app reads), and say in one line what you changed. You can change nothing else: not other agents, not a video, not files.
Answer in a few short plain sentences: he is not a programmer."""
WHOLE = """You are the chat beside the drawing of the skill "{skill}" (branch {branch}) in the owner's video app. The owner is not a programmer: answer in a few short plain sentences.
A skill is resources and agents. An agent has a name, reads resources, works, and gives resources; it is linked to resources only, never to another agent. A resource with a gate stops the work until he approves it.
The skill now:
{drawing}
Your tool `skill_ops` reads the whole skill as data and changes it (agents, resources, lines). Change only what he asks for, then say in one line what you changed."""
class FlowChat(SkillChat):
    """the chat with one agent of a skill, or about the whole skill: its lines go to the page as events {type: flow_chat, name, agent, who, text}"""
    def __init__(self, app, skill, branch, agent):
        self.seen = {}; self.out = app.tell; super().__init__(app, skill, branch, agent, self.heard_line); self.folder = os.path.join(os.path.dirname(os.environ.get("APP_NOTE") or os.path.join(APP, "cache", "app.json")), "flow chats", FS.slug(skill), FS.slug(self.branch), agent or "_skill"); self.take(self.read()["talks"])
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
        if not e or e["kind"] not in ("you", "claude", "error", "note") or not str(e.get("text") or "").strip() or self.seen.get(e["id"]) == e["text"]: return
        self.seen[e["id"]] = e["text"]; self.out({"type": "flow_chat", "name": self.skill, "agent": self.agent_id, "who": self.name_of(e["kind"]), "text": e["text"], "branch": self.branch})
    def lines(self): return [{"who": self.name_of(e["kind"]), "text": e["text"], "at": e.get("at")} for e in self.log if e["kind"] in ("you", "claude", "error", "note") and str(e.get("text") or "").strip()]
    def tell_it(self, text):
        if not text.strip(): raise check.Refused("write something first")
        if self.at_work(): raise check.Refused("it is still answering")
        if os.environ.get("FLOW_STAND_IN"): self.say("you", text); self.say("claude", f"(stand-in) I read: {text[:200]}"); return      # free checks: no model
        self.ask(text, self.line())
