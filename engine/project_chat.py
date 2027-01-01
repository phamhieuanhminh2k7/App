# THE CHAT OF A PROJECT (29 December 2026, night): a project begins as a blank page, and everything in it is built by talking to this chat. It is a whole Claude Code (Opus) with all its tools and those of
# the app (engine/hand_tools.py), in a folder of its own in the app's memory; what he sends it lies beside it (given\), is no part of the project and is kept. Its texts: kinds/hands/chat.md.
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import places, safe, check, diary, hands, standing, structure, flow_skill as FS
from flow_app import FlowChat
SKILL = "building a workflow.md"                                                # the one skill every project's chat builds with (engine/kinds/hands); he sees it in the app: "How it builds" beside the chat
def building(law=None): return hands.text_of(SKILL).format(structure=law or structure.law())
MODEL, EFFORT = "opus", "high"; TOOLS = ["skill_ops", "video", *hands.OWN]
def home(project): return os.path.join(places.STATE, "flow chats", FS.slug(project), FS.slug(FS.MAIN), "_skill")
def given(project): return os.path.join(home(project), "given")
def files_given(project): d = given(project); return [os.path.join(d, f).replace("\\", "/") for f in sorted(os.listdir(d))] if os.path.isdir(d) else []
def moved(old, new):
    """the project has another name: its talk and what he gave come along"""
    a, b = os.path.join(places.STATE, "flow chats", FS.slug(old)), os.path.join(places.STATE, "flow chats", FS.slug(new))
    if a != b and os.path.isdir(a) and not os.path.exists(b): os.replace(a, b)
def receive(app, project, name, length, read):
    """a file he sends to the chat, several one after the other: copied piece by piece"""
    path = app.place_for(home(project), name, length); to = given(project); os.makedirs(to, exist_ok=True); base, ext = os.path.splitext(os.path.basename(path)); path, n = os.path.join(to, base + ext), 2
    while os.path.exists(path): path = os.path.join(to, f"{base} {n}{ext}"); n += 1
    try:
        with open(path, "wb") as f:
            while length > 0:
                b = read(min(length, 1 << 20))
                if not b: raise OSError("the file did not come through completely")
                f.write(b); length -= len(b)
    except OSError: os.path.exists(path) and os.remove(path); raise
    return app.give(path, True)
class ProjectChat(FlowChat):
    def __init__(self, app, skill, branch, agent): super().__init__(app, skill, branch, None); self.model, self.effort, self.end = MODEL, EFFORT, None; self.work = os.path.join(self.folder, "desk"); os.makedirs(self.work, exist_ok=True); self.take(self.read()["talks"])
    def read(self):
        """there is one talk for a project, wherever its folder lies now (renamed, moved). One from before 29 December 2026, night is still to be read, but not gone on with: that chat worked another way"""
        d = super().read(); L = d["talks"]; me = os.path.join(home(self.skill), "desk"); own = os.path.normcase(os.path.abspath(me))
        if L and not any(os.path.normcase(os.path.abspath(t.get("work") or k)) == own for k, t in L.items()):
            t = max(L.values(), key=lambda t: len(t.get("log") or [])); on = os.path.basename(str(t.get("work") or "").rstrip("\\/")) == "desk"; d["talks"] = {**L, own: {**t, "work": me, **({} if on else {"session": None, "fork": False, "context": None})}}
        return d
    def name_of(self, kind): return {"you": "you", "claude": "Opus", "astra": "Astra"}.get(kind, "app")
    def say(self, kind, text, **more): return super().say(kind, "Stopped." if str(text).startswith("Stopped. What Claude") else text, **more)
    def asked(self):
        """what this chat asked Astra, and what it answered, stands in the talk"""
        import astra; n = sum(1 for e in self.log if e.get("kind") == "astra"); L, _ = astra.news(self.work, n)
        for t in L: self.say("astra", t)
    def mcp_env(self): return {"EDITOR_WHO": self.who(), "EDITOR_TOOLS": ",".join(TOOLS), "HANDS": json.dumps({"project": self.skill, "folder": self.work}, ensure_ascii=False)}
    def allowed(self): return ",".join([hands.BUILT_IN, *("mcp__editor__" + t for t in TOOLS)])
    def more_flags(self): return hands.flags(TOOLS)[4:]                        # what is allowed is said by allowed()
    def more_env(self): return hands.env(self.model)
    def about(self):
        o = self.view(); A = [a for a in o["agents"] if not a.get("hidden")]; F = files_given(self.skill); old = [a["name"] for a in A if a["kind"] != "tool" and not a.get("hands")]
        now = ("The project is empty: no agents yet." if not A else f"Its agents now: {', '.join(a['name'] for a in A)}. Read them with skill_ops before you change something.") + (f" {'These agents' if len(old) == len(A) else ', '.join(old)} work on seats of the app: code lays, films and measures what they write in a fixed form. Change only their skills (agent.set, instructions), never what they read and give." if old and any(a["kind"] == "tool" for a in A) else "") + (" They sent: " + ", ".join(os.path.basename(f) for f in F) + "." if F else "")
        return hands.text_of("chat.md").format(project=self.skill, structure=structure.law(), skill=building("(It stands above, word for word.)"), now=now, folder=hands._p(self.work), given=hands._p(given(self.skill)), app=hands._p(places.APP), python=hands._p(sys.executable.replace("pythonw.exe", "python.exe")))
    def line(self): o = self.view(); on = next((x for x in o["agents"] + o["resources"] if x["id"] == getattr(self, "on", None)), None); return f"[app: the project \"{self.skill}\"" + (f"; the person has \"{on['name']}\" ({on['id']}) open" if on else "") + "]"
    def start(self): super().start(); self.end = hands.tied(self.proc)
    def close(self):
        super().close(); e, self.end = self.end, None; e and e()
    def does(self, t): return " ".join(str(t).split())[:90]
    def question(self, o):
        """nobody is asked in between: what it may do is allowed already, the rest is refused by code"""
        r = o["request"]
        if r.get("subtype") != "can_use_tool" or r.get("tool_name") == "Read" and self.given(r.get("input", {}).get("file_path")): return super().question(o)
        self.diary("refused", tool=r["tool_name"], input=r.get("input")); self.send({"type": "control_response", "response": {"subtype": "success", "request_id": o["request_id"], "response": {"behavior": "deny", "message": "This is not allowed here. Do it another way, or ask the person in your answer.", "interrupt": False}}})
    def tell_it(self, text, files=()):
        if self.at_work(): raise check.Refused("it is still answering")
        d = FS.read(self.skill)
        if not d["trusted"]: raise check.Refused(FS.not_run(d))
        if not text.strip() and not files: raise check.Refused("write something first")
        if os.environ.get("FLOW_STAND_IN"): self.say("you", text, files=[{"name": f["name"]} for f in files]); self.say("claude", f"(stand-in) I read: {text[:200]}" + (f" and {len(files)} files" if files else "")); return      # free checks: no model
        self.ask(text, self.line(), files=files)

# ---------- its tools in the app ----------
def says(flows, name, branch, words):
    """are these really the person's words, out of this talk?"""
    p = lambda t: re.sub(r"[\W_]+", " ", str(t or "").lower()).strip(); w = p(words)
    return len(w) >= 4 and any(l["who"] == "you" and w in p(l["text"]) for l in flows.chat(name, branch, None).lines())
def ops(flows, name, branch, L):
    """what the chat says, made whole: every agent has its tools, no Haiku, and the drawing is laid out by code"""
    out = []; again = [o for o in L if isinstance(o, dict) and o.get("op") == "anew"]
    for o in L:
        if not isinstance(o, dict): raise check.Refused("ops is a list of objects")
        if o.get("op") == "anew": continue
        his = o.pop("his_words", None) if isinstance(o, dict) else None
        if o.get("op") == "rename": raise check.Refused("the person names their projects themselves")
        o = {"reach": "option", **o} if o.get("op") == "rule.add" else dict(o); a = o.get("agent") if o.get("op") == "agent.add" else o.get("set") if o.get("op") == "agent.set" else None
        if isinstance(a, dict):
            if a.get("model") not in (None, "opus", "sonnet"): raise check.Refused("the model is opus or sonnet")
            if "two_parts" in a or a.get("id") == structure.UPDATE: raise check.Refused("the agent's own part, and the box Update, are not yours to change")
            if a.get("finds") == "send_back" or a.get("back"): raise check.Refused("nobody sends work back: every agent runs one time. A reviewer tells the person (finds tell_me)")
            if a.get("model") == "opus" and not says(flows, name, branch, his): raise check.Refused("every agent is sonnet. opus only when the person says so for this agent: give their own words with it, copied exactly (his_words)")
            if o["op"] == "agent.add" and a.get("kind") != "tool": a = {"effort": "high", "model": "sonnet", **a, "kind": "one", "hands": True, "two_parts": True}; o["agent"] = a
            if a.get("kind") == "crew": raise check.Refused("an agent is one model here (kind one)")
        out.append(o)
    if again:
        import flow_maker
        if any(r.at_work() for r in list(flows.runs.values()) if r.d.get("skill") == name): raise check.Refused("a video of this project is at work: wait until it is done")
        flow_maker.anew(name, lambda: out and flows.ops(name, branch, out))
    else: flows.ops(name, branch, out)
    o = FS.on(FS.read(name), branch); said = []
    if o["agents"] and all(a.get("hands") or a["kind"] == "tool" for a in o["agents"]): (m := hands.laid(o)) and flows.ops(name, branch, m)
    maker = {g for a in o["agents"] for s in a["steps"] for g in s["gives"]}; read = {x for a in o["agents"] for x in FS.all_reads(a)}
    said += [f"{r['name']}: nobody makes it, so the person is asked for it with every video" for r in o["resources"] if r["type"] == "variable" and r["id"] in read] + [f"{r['name']}: nobody makes and nobody reads it" for r in o["resources"] if r["id"] not in maker | read] + [f"{a['name']}: has no instructions yet" for a in o["agents"] if a["kind"] != "tool" and not a["instructions"].strip()]
    return "Changed; the person sees it." + ("\n" + "\n".join("- " + x for x in said) if said else "")
def video(flows, project, a):
    import flow_tools
    V = [v for v in flows.videos() if v["skill"] == project]; do = a.get("do")
    if do == "list": return "\n".join(f"- {v['title']} ({v['name']}): {v['state']}" for v in V) or "No videos yet."
    if do == "new":
        keep = a.get("keep") or {}; old = next((v for v in V if str(keep.get("video") or "").lower() in (v["name"].lower(), v["title"].lower())), None)
        if keep and not old: raise check.Refused("there is no such video in this project to keep things from; list shows them")
        if keep: flows.run(old["name"]).keepable(keep.get("things") or [])          # refused before anything is made
        r = flows.run(flows.new_video({"skill": project, "title": a.get("title"), "words": None}, show=False)["video"])
        for i, t in (a.get("words") or {}).items(): r.give(i, {"text": str(t)})
        for i, f in (a.get("files") or {}).items():
            if not os.path.isfile(str(f)): raise check.Refused(f"there is no file {f}")
            r.give(i, flows.add(r, [str(f)])[0])
        if keep: r.keep(flows.run(old["name"]), keep.get("things") or [])
        if a.get("run"): r.start()
        return f"The video \"{flow_tools.title_of(r)}\" ({r.name}) is there" + (" and works." if a.get("run") else ". It has not begun.")
    w = str(a.get("video") or "").lower(); hit = [v for v in V if w in (v["name"].lower(), v["title"].lower())] or (V[-1:] if len(V) == 1 or not w else [])
    if not hit: raise check.Refused("there is no such video in this project; list shows them")
    r = flows.run(hit[0]["name"])
    if do == "run": r.start(); return "It works."
    if do == "stop": r.stop(); return "Stopped. Everything made is kept."
    if do == "note": r.note(str(a.get("thing") or ""), str(a.get("text") or "")); return "Passed on."
    if do == "read":
        i = str(a.get("thing") or ""); c = r.load_content(i, r.R[i]["v"]) if i in r.R and r.R[i]["v"] else None
        if not c: raise check.Refused("nothing of that name was made yet")
        return flow_tools.view(r, i, c)[:60000] + ("\nFiles: " + ", ".join(c["files"]) if c.get("files") else "")
    v = r.view(); return f"{hit[0]['title']}: {standing.WORDS[standing.state(r.r)].lower()}, {v['credits']} credits.\n" + "\n".join(f"- {r.split(k)[0]['name']}: {s['state']}" + (f", {s['now']}" if s.get("now") else "") + (f". {s['error']}" if s.get("error") else "") for k, s in r.S.items()) + "\nMade: " + (", ".join(f"{i} ({x['state']})" for i, x in r.R.items() if x["v"]) or "nothing yet")
