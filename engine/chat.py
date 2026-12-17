# The conversation with Claude Code beside the preview. It starts the owner's own Claude Code (their sign-in, their skills,
# their files), passes on what they write, and turns what comes back into short lines for the panel.
# Claude Code asks before it does something new: the question becomes a card in the panel, and only the owner answers it.
import os, io, sys, json, base64, shutil, threading, subprocess, time, uuid
from PIL import Image, ImageOps
from claude_info import LEVELS, environment
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)

ABOUT = """You are in the chat panel of the owner's own video app. Left of this chat they see the preview of the video that is open and its timeline; what you change with the tool `edit` is seen there at once, without rendering.
- For anything about making or changing a video, first use the skill `video-editor` (once per conversation): it explains the app, the editing functions and the way from a recording to a finished video.
- Change the video only with the tool `edit` of the server `editor`. Never write a project.json yourself, and never make a video with your own scripts.
- The owner points instead of naming things. Each message begins with a line [app: ...] that the app adds: the video that is open and the moment where the preview stands (the shot, the word being said, the sounds). If they marked something in the picture, each mark follows: the marked piece, the whole frame with the mark in yellow, the moment, and the exact names of the things inside. "This", "here", "that" mean the marks first, else the moment. Never ask which one they mean if the marks say it.
- Files they add to a message come as [file n: ...] with the place where the file lies. Pictures are shown to you as well; read any other file there if you need what is in it. To use one in the video, bring it in from that place.
- Subagents: when the owner asks for them, or a skill says so, use them. The owner sees each one in the panel while it works, under the description you give it, so make that short and clear ("Watch part 3"). Start those that can work at the same time in one message. Then say in one sentence who does what; while they work, do not comment on each one that finishes.
- The panel is narrow and the owner is not a programmer: answer in a few short plain sentences, no tables, no code, no file paths unless they ask. After a change, say what changed and at which second."""
FIRST = "D:/Claude/Among us (2)"                                            # where Claude works until the owner chooses another folder: their games, their rules and their skills
MODES = ("default", "acceptEdits", "auto")
PARTS = {"system_prompt": "Claude's own instructions", "system_tools": "Its tools", "mcp_tools": "The app's tools", "memory_files": "Your rules and notes", "skills": "Skills", "custom_agents": "Helpers", "agents": "Helpers", "messages": "This conversation", "autocompact_buffer": "Kept free to shorten it"}
def picture(path, most=1568):
    """a picture the way Claude takes it: not too large, as JPEG"""
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im); im.thumbnail((most, most), Image.LANCZOS); im = im.convert("RGBA"); out = Image.new("RGB", im.size, (255, 255, 255)); out.paste(im, mask=im.getchannel("A")); f = io.BytesIO(); out.save(f, "JPEG", quality=88); return f.getvalue()
def size(n): return f"{n / 1e9:.1f} GB" if n >= 1e9 else f"{n / 1e6:.1f} MB" if n >= 1e6 else f"{max(1, round(n / 1e3))} KB"

def program():
    """the real program, not the small starter file around it (that one spoils quotes on Windows)"""
    found = shutil.which("claude") or ""; exe = os.path.join(os.path.dirname(found), "node_modules", "@anthropic-ai", "claude-code", "bin", "claude.exe")
    return exe if os.path.exists(exe) else found

def same(folder): return os.path.normcase(os.path.abspath(folder))         # one folder, however it was written
def short(x, n=160): x = " ".join(str(x).split()); return x if len(x) <= n else x[:n - 3] + "..."
def in_words(name, a):
    """what a tool does, for somebody who does not program"""
    f = os.path.basename(str(a.get("file_path") or a.get("path") or ""))
    if name == "mcp__editor__edit":
        calls = a.get("calls") if isinstance(a.get("calls"), list) else []; say = []
        for c in calls[:4]:
            if isinstance(c, dict): w = c.get("item") or c.get("items") or c.get("id") or c.get("what") or c.get("words") or c.get("name") or c.get("resource") or c.get("title") or ""; say.append(f"{str(c.get('do', '')).replace('_', ' ')} {', '.join(map(str, w[:3])) if isinstance(w, list) else w}".strip())
        look = all(isinstance(c, dict) and c.get("do") in ("show", "find") for c in calls); return ("Looks at the video: " if look else "Changes the video: ") + ", ".join(say) + (f" and {len(calls) - 4} more" if len(calls) > 4 else "")
    if name == "mcp__editor__look": return f"Looks at the picture at {', '.join(str(x) for x in (a.get('at') or [])[:8])} s" if isinstance(a.get("at"), list) else "Looks at the picture"
    if name == "mcp__editor__videos": return f"Starts a new video: {a['new']}" if a.get("new") else f"Opens the video {a['open']}" if a.get("open") else "Lists the videos"
    if name == "mcp__editor__export": return "Makes the video file"
    if name in ("Bash", "PowerShell"): return a.get("description") or f"Runs: {short(a.get('command', ''), 80)}"
    if name == "Read": return f"Reads {f}"
    if name in ("Write", "Edit", "NotebookEdit"): return f"Writes {f}"
    if name in ("Glob", "Grep"): return f"Searches for {short(a.get('pattern', ''), 60)}"
    if name in ("Agent", "Task"): return f"Subagent: {a.get('description', '')}"
    if name == "Skill": return f"Uses the skill {a.get('skill', '')}"
    if name == "WebSearch": return f"Searches the web: {a.get('query', '')}"
    if name == "WebFetch": return f"Reads a web page: {short(a.get('url', ''), 80)}"
    if name in ("TodoWrite", "TaskCreate", "TaskUpdate", "TaskList", "TaskGet", "ToolSearch"): return ""
    return f"Uses {name.replace('mcp__', '').replace('__', ': ')}"

class Chat:
    MOST, STEPS = 400, 80                                                   # lines kept in the panel, and steps of one subagent
    def __init__(self, folder, work, extra, tell, address, key, info, before=None):
        """folder: where this video's conversation is kept. work: the folder Claude works in. extra: more folders it may read. info: the models. before: the conversation that was open, whose model a new one takes over"""
        self.folder, self.work, self.extra, self.tell, self.address, self.key = folder, work, extra, tell, address, key; self.guard = threading.RLock(); self.proc = None; self.busy = False; self.live = ""; self.asks = {}; self.waiting = {}; self.helpers = {}; self.behind = []; self.last_error = ""; self.info = info
        d = self.read(); new = "model" not in d and before; self.model = before.model if new else str(d.get("model") or ""); self.effort = before.effort if new else d.get("effort") if d.get("effort") in LEVELS else ""; self.mode = d["mode"] if d.get("mode") in MODES else "default"; self.take(d["talks"])
    def file(self): return os.path.join(self.folder, "chat.json")
    def read(self):
        """what is kept for this video. talks: one conversation for each folder Claude worked in, because Claude Code itself keeps them by folder"""
        try: d = json.load(open(self.file(), encoding="utf-8"))
        except (OSError, ValueError): d = {}
        if "talks" not in d: d["talks"] = {same(FIRST): {"work": FIRST, **{k: d.get(k) for k in ("session", "fork", "log")}}} if d.get("log") else {}      # from before the folder could be chosen
        return d
    def take(self, talks):
        """goes on with the conversation that belongs to the folder"""
        self.talks = talks; t = talks.get(same(self.work), {}); self.session, self.fork = t.get("session"), bool(t.get("fork")); self.context = t.get("context"); self.log = [x for x in t.get("log") or [] if x["kind"] != "ask" or x.get("done")]
        for e in self.log:
            if e.get("helper", {}).get("state") == "run": e["helper"].update(state="stopped", now="")      # the program ended while it worked
    def move(self, work):
        """another folder to work in: the conversation of this one is kept, and comes back with the folder"""
        self.close(); self.keep(); self.work = work; self.take(self.talks); self.tell({"type": "chat_all", **self.state()})
    def elsewhere(self): return [t["work"] for k, t in self.talks.items() if k != same(self.work) and t.get("log")]
    def keep(self):
        os.makedirs(self.folder, exist_ok=True)
        with open(self.file() + ".new", "w", encoding="utf-8") as f: self.talks[same(self.work)] = {"work": self.work, "session": self.session, "fork": self.fork, "context": self.context, "log": self.log[-self.MOST:]}; json.dump({"model": self.model, "effort": self.effort, "mode": self.mode, "talks": self.talks}, f, ensure_ascii=False)
        os.replace(self.file() + ".new", self.file())
    def go_along(self, folder):
        """Claude opened another video: the conversation goes on there. If the owner comes back to this one, it goes its own way from here"""
        self.fork, f = True, self.fork; self.keep(); pics = os.path.join(self.folder, "marks")
        if os.path.isdir(pics) and os.path.abspath(folder) != os.path.abspath(self.folder): shutil.copytree(pics, os.path.join(folder, "marks"), dirs_exist_ok=True)
        self.fork, self.folder = f, folder; self.talks = self.read()["talks"]; self.keep()
    def state(self): return {"log": self.log[-self.MOST:], "busy": self.busy, **self.waits(), "live": self.live, **self.choice()}
    def choice(self): return {"model": self.model, "effort": self.effort, "mode": self.mode, "context": self.context}
    def say(self, kind, text, **more):
        """a new line in the panel"""
        with self.guard: e = {"id": uuid.uuid4().hex[:10], "kind": kind, "text": text, **more}; self.log.append(e); self.keep()
        self.tell({"type": "chat", "entry": e}); return e
    def again(self, e): self.keep(); self.tell({"type": "chat", "entry": e})
    def set_busy(self, b):
        if b != self.busy: self.busy = b; self.tell({"type": "busy", "busy": b})

    # ---------- subagents ----------
    def at_work(self): return self.busy or bool(self.behind)                 # subagents and long steps go on while Claude itself waits for them
    def helper(self, tool, name, kind="", model="", told="", started=None):
        """a subagent gets its own line, which follows what it does"""
        return self.say("tool", f"Subagent: {name}", helper={"name": name, "kind": "" if kind == "general-purpose" else kind, "model": model, "state": "run", "now": "Starts...", "started": started or time.time(), "ended": None, "tokens": 0, "uses": 0, "told": told[:6000], "steps": [], "report": "", "tool": tool})
    def moved(self, e, keep=False): (self.again if keep else lambda x: self.tell({"type": "chat", "entry": x}))(e)
    def helper_ends(self, e, state, report=""):
        h = e["helper"]
        if h.pop("halt", False) or report.startswith("[Request interrupted"): state, report = "stopped", ""
        if "[Subagent hand-back]" in report: report = next((s["text"] for s in reversed(h["steps"]) if s.get("says")), "")      # the same report, wrapped up for Claude
        h.update(state=state, now="", ended=time.time()); h["report"] = (report or h["report"])[:6000]; self.moved(e, True)
    def task(self, o, tools):
        """news about a subagent: it started, goes on, ended"""
        what, t, use = o["subtype"], o.get("task_id"), o.get("usage") or {}
        if what == "background_tasks_changed":
            self.behind = [x for x in o.get("tasks") or []]; self.tell({"type": "behind", **self.waits()}); return
        e = self.helpers.get(t)
        if what == "task_started":
            if o.get("task_type") != "local_agent": return
            e = e or tools.get(o.get("tool_use_id"))
            if not e or "helper" not in e: e = tools[o.get("tool_use_id")] = self.helper(o.get("tool_use_id"), o.get("description") or "Subagent", o.get("subagent_type") or "", "", o.get("prompt") or "")
            self.helpers[t] = e; e["helper"].update(task=t, state="run", ended=None); self.moved(e, True); return
        if not e: return
        h = e["helper"]; h["tokens"] = use.get("total_tokens") or h["tokens"]; h["uses"] = use.get("tool_uses") or h["uses"]
        if what == "task_progress": h["now"] = h["steps"][-1]["text"] if h["steps"] else o.get("description", ""); self.moved(e)
        elif what == "task_notification": s = o.get("status"); self.helper_ends(e, "done" if s == "completed" else "failed" if s == "failed" else "stopped", o.get("summary", "") if s != "stopped" else "")
    def helper_did(self, e, o):
        """one message of a subagent: what it does, what it says, what did not work"""
        h = e["helper"]; content = o["message"].get("content"); id = o["message"].get("model")
        if o["type"] == "assistant" and id: h["model"] = next((m["name"] for m in self.info.d["models"] if m["id"] == id), id)
        for c in content if isinstance(content, list) else []:
            if c.get("type") == "tool_use":
                w = in_words(c["name"], c.get("input") or {})
                if w: h["steps"].append({"id": c["id"], "text": short(w, 200)}); h["now"] = h["steps"][-1]["text"]
            elif c.get("type") == "text" and o["type"] == "assistant" and c["text"].strip(): h["steps"].append({"text": c["text"].strip()[:2000], "says": True}); h["now"] = short(c["text"], 120)
            elif c.get("type") == "tool_result" and c.get("is_error"):
                for s in h["steps"]:
                    if s.get("id") == c.get("tool_use_id"): s["bad"] = True
        if len(h["steps"]) > self.STEPS: h["more"] = h.get("more", 0) + len(h["steps"]) - self.STEPS; del h["steps"][:-self.STEPS]
        self.moved(e)
    def waits(self): return {"others": sum(x.get("task_type") != "local_agent" for x in self.behind), "behind": len(self.behind)}
    def stop_helper(self, i=None):
        """stops one subagent, or all"""
        for t, e in list(self.helpers.items()):
            if e["helper"]["state"] == "run" and i in (None, e["id"]) and self.alive():
                e["helper"]["halt"] = True
                for k in [k for k, q in self.asks.items() if q["by"] is e]: self.answer(k, False)
                self.control("stop_task", lambda ok, d: None if ok else self.say("error", f"It could not be stopped: {short(d, 200)}"), task_id=t)

    # ---------- the program ----------
    def start(self):
        exe = program()
        if not exe: raise RuntimeError("Claude Code is not installed on this PC, or cannot be found.")
        if not os.path.isdir(self.work): raise RuntimeError(f"the folder {self.work} is not there now. Choose another one above.")
        tools = {"mcpServers": {"editor": {"command": sys.executable.replace("pythonw.exe", "python.exe"), "args": [os.path.join(HERE, "tools.py")], "env": {"EDITOR_APP": self.address, "EDITOR_KEY": self.key}}}}
        cmd = [exe, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--include-partial-messages", "--permission-prompt-tool", "stdio", "--permission-mode", self.mode,
               "--append-system-prompt", ABOUT, "--mcp-config", json.dumps(tools), "--strict-mcp-config", "--allowedTools", "mcp__editor,Skill(video-editor)"]
        for d in self.extra: cmd += ["--add-dir", d]
        if self.model: cmd += ["--model", self.model]
        level = self.info.level(self.model, self.effort)
        if level: cmd += ["--effort", level]
        if self.session: cmd += ["--resume", self.session, *(["--fork-session"] if self.fork else [])]
        env = environment(); env["MCP_TOOL_TIMEOUT"] = "7200000"      # bringing in forty voice takes takes minutes
        self.waiting.clear(); self.proc = subprocess.Popen(cmd, cwd=self.work, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", bufsize=1, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        threading.Thread(target=self.listen, args=(self.proc,), daemon=True).start(); threading.Thread(target=self.errors, args=(self.proc,), daemon=True).start()
    def errors(self, proc):
        for l in proc.stderr:
            if l.strip(): self.last_error = short(l, 400)
    def send(self, o):
        with self.guard: self.proc.stdin.write(json.dumps(o, ensure_ascii=False) + "\n"); self.proc.stdin.flush()
    def alive(self): return self.proc is not None and self.proc.poll() is None
    def control(self, what, then=None, **more):
        """asks the program itself, not the model. then(ok, answer)"""
        i = uuid.uuid4().hex; self.waiting[i] = then; self.send({"type": "control_request", "request_id": i, "request": {"subtype": what, **more}})
    def ask(self, text, context, marks=(), files=()):
        """the owner wrote something. marks: what they pointed at in the picture. files: what they added"""
        content, shown = [{"type": "text", "text": context}], []
        for n, f in enumerate(files, 1):
            content.append({"type": "text", "text": f"[file {n}: {f['name']}, a {f['kind']}, {size(f['size'])}. It lies at {f['path']}]"})
            if f["kind"] == "picture": content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(picture(f["path"])).decode()}})
        for n, m in enumerate(marks[:6], 1):
            content.append({"type": "text", "text": f"[mark {n}: {str(m['about'])[:4000]}. First the marked piece, then the whole frame]"})
            for k in ("crop", "whole"):
                data = m[k].split(",", 1)[1]; b = base64.b64decode(data, validate=True)
                if b[:3] != b"\xff\xd8\xff" or len(b) > 4_000_000: raise ValueError("this is not a picture of the preview")
                content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": data}})
                if k == "crop":
                    name = uuid.uuid4().hex[:12] + ".jpg"; os.makedirs(os.path.join(self.folder, "marks"), exist_ok=True); shown.append({"file": name, "title": str(m["title"])[:200]})
                    with open(os.path.join(self.folder, "marks", name), "wb") as f: f.write(b)
        self.say("you", text, **({"marks": shown} if shown else {}), **({"files": [{k: f.get(k) for k in ("name", "kind", "size", "path", "thumb")} for f in files]} if files else {})); self.set_busy(True)
        try:
            if not self.alive(): self.start()
            self.send({"type": "user", "message": {"role": "user", "content": content + ([{"type": "text", "text": text}] if text else [])}})
        except (OSError, RuntimeError) as e: self.say("error", f"Claude Code could not be started: {e}"); self.set_busy(False)
    def stop(self):
        """stops what Claude is doing; the conversation goes on"""
        for i in [i for i, q in self.asks.items() if not q["by"]]: self.answer(i, False)      # subagents go on: they are stopped one by one, or all, in their own list
        if self.alive(): self.send({"type": "control_request", "request_id": uuid.uuid4().hex, "request": {"subtype": "interrupt"}})
    def given(self, path): return bool(path) and any(same(path) == same(f["path"]) for e in self.log for f in e.get("files") or [])
    def told(self): self.tell({"type": "choice", **self.choice()})
    def refresh(self):
        """how full the conversation is, and how much of the plan is used"""
        def full(ok, d):
            if not ok: return
            self.context = {"used": d.get("totalTokens", 0), "max": d.get("rawMaxTokens") or d.get("maxTokens") or 0, "parts": [{"name": PARTS.get(c.get("id"), c.get("name", "")), "tokens": c.get("tokens", 0), "free": c.get("kind") == "buffer"} for c in d.get("categories") or [] if c.get("kind") in ("used", "buffer") and c.get("tokens")]}
            self.keep(); self.told()
        self.control("get_context_usage", full); self.control("get_usage", lambda ok, d: ok and (self.info.usage(d), self.info.keep()))
    def close(self):
        if self.alive() and self.at_work():                                  # what it started must not go on without it
            try: self.stop_helper(); self.stop(); time.sleep(0.5)
            except OSError: pass
        p, self.proc = self.proc, None
        if p and p.poll() is None:
            try: p.stdin.close(); p.wait(3)
            except (OSError, subprocess.TimeoutExpired): p.kill()
        self.over(); self.set_busy(False)
    def over(self):
        """the program is gone, and with it everything that was going on"""
        self.asks.clear(); self.live = ""; self.behind = []
        for e in self.helpers.values():
            if e["helper"]["state"] == "run": self.helper_ends(e, "stopped")
        self.helpers.clear(); self.tell({"type": "behind", **self.waits()})
    def choose(self, model=None, effort=None, mode=None):
        """another model, effort or way of asking. Holds at once, also for what Claude is doing right now"""
        if model is not None and self.info.model(model): self.model = model
        if effort in LEVELS: self.effort = effort
        if mode in MODES: self.mode = mode
        self.keep(); self.told()
        if not self.alive():
            if model is not None and self.context: self.context = {**self.context, "max": 0}; self.keep(); self.told()      # another model can hold more or less: known after the next message
            return
        sorry = lambda what: lambda ok, d: None if ok else self.say("error", f"Claude Code did not take the new {what}: {short(d, 300)}")
        if model is not None: self.control("set_model", lambda ok, d: self.refresh() if ok else sorry("model")(ok, d), model=self.model)
        level = self.info.level(self.model, self.effort)
        if level and (effort or model is not None): self.control("apply_flag_settings", sorry("effort"), settings={"effortLevel": level})
        if mode in MODES: self.control("set_permission_mode", sorry("way of asking"), mode=self.mode)
    def fresh(self): self.close(); self.session, self.log, self.fork, self.context = None, [], False, None; self.keep(); self.tell({"type": "chat_all", **self.state()})

    # ---------- its questions ----------
    def answer(self, i, yes, always=False, answers=None):
        q = self.asks.pop(i, None)
        if not q: return
        if yes:
            r = {"behavior": "allow", "updatedInput": {**q["input"], **({"answers": answers} if answers else {})}}
            if always and q["rules"]: r["updatedPermissions"] = q["rules"]
        else: r = {"behavior": "deny", "message": "The owner said no to this step. Do not try it another way; ask them what they want instead.", "interrupt": False}
        self.send({"type": "control_response", "response": {"subtype": "success", "request_id": i, "response": r}})
        e = q["entry"]; e["done"] = ("; ".join(answers.values()) if answers else "Allowed, also from now on" if always else "Allowed") if yes else "Not allowed"; self.again(e)
        if yes and always and q["rules"]:
            if any(s["type"] == "setMode" for s in q["rules"]): self.mode = "acceptEdits"; self.keep(); self.told()
            for k in [k for k, x in self.asks.items() if x["rules"] == q["rules"]]: self.answer(k, True)      # the same question from other subagents is answered with it
    def question(self, o):
        r, i = o["request"], o["request_id"]
        if r.get("subtype") != "can_use_tool": self.send({"type": "control_response", "response": {"subtype": "error", "request_id": i, "error": "not supported here"}}); return
        name, a = r["tool_name"], r.get("input", {})
        if name == "Read" and self.given(a.get("file_path")): self.send({"type": "control_response", "response": {"subtype": "success", "request_id": i, "response": {"behavior": "allow", "updatedInput": a}}}); return      # the owner gave this very file
        rules = [{**s, "destination": "session"} for s in r.get("permission_suggestions") or [] if s.get("type") in ("addRules", "addDirectories") or (s.get("type") == "setMode" and s.get("mode") == "acceptEdits")]      # "always" holds for this conversation; nothing is written to the settings
        by = self.helpers.get(r.get("agent_id"))
        if by: by["helper"]["now"] = "Waits for your answer"; self.moved(by)
        if name == "AskUserQuestion": e = self.say("ask", "", ask=i, questions=a.get("questions", []))
        else: e = self.say("ask", in_words(name, a) or name, ask=i, detail=str(a.get("command") or a.get("url") or a.get("file_path") or short(json.dumps(a, ensure_ascii=False), 600))[:1500], always=bool(rules), **({"by": by["helper"]["name"]} if by else {}))
        self.asks[i] = {"input": a, "rules": rules, "entry": e, "by": by}

    # ---------- what it says ----------
    def listen(self, proc):
        tools = {}
        for l in proc.stdout:
            try: self.heard(json.loads(l), tools)
            except ValueError: continue
            except Exception as e: print("chat:", e.__class__.__name__, e, flush=True)
        code = proc.wait()
        if self.proc is proc:
            self.proc = None; self.over()
            if self.busy or code: self.say("error", f"Claude Code stopped. {self.last_error}".strip()); self.set_busy(False)
    def heard(self, o, tools):
        t, helper = o.get("type"), o.get("parent_tool_use_id")
        if t == "system" and o.get("subtype") == "init" and o.get("session_id") != self.session: self.session, self.fork = o["session_id"], False; self.keep()
        elif t == "stream_event" and not helper:
            e = o["event"]; d = e.get("delta", {})
            if e.get("type") == "message_start": self.set_busy(True)
            if d.get("type") == "text_delta": self.live += d["text"]; self.tell({"type": "live", "text": self.live})
        elif t == "system" and o.get("subtype") == "compact_boundary": self.say("note", "The conversation was nearly full, so Claude shortened it. It goes on with a summary.")
        elif t == "control_response":
            r = o.get("response") or {}; then = self.waiting.pop(r.get("request_id"), None)
            if then: then(r.get("subtype") == "success", r.get("response") or {} if r.get("subtype") == "success" else r.get("error", ""))
        elif t == "system" and (str(o.get("subtype")).startswith("task_") or o.get("subtype") == "background_tasks_changed"): self.task(o, tools)
        elif helper and t in ("assistant", "user") and "helper" in tools.get(helper, {}): self.helper_did(tools[helper], o)
        elif t == "assistant":
            u = o["message"].get("usage") or {}; n = sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens"))
            if n and not helper and self.context and self.context["max"] and n > self.context["used"]: self.context = {**self.context, "used": n}; self.told()      # grows while it works; the exact parts come at the end
            for c in o["message"].get("content", []):
                if c["type"] == "text" and not helper and c["text"].strip(): self.live = ""; self.say("claude", c["text"])
                elif c["type"] == "tool_use":
                    words = in_words(c["name"], c.get("input", {}))
                    if helper: continue
                    if c["name"] in ("Agent", "Task"): a = c.get("input") or {}; tools[c["id"]] = self.helper(c["id"], a.get("description") or "Subagent", a.get("subagent_type") or "", (self.info.model(a.get("model")) or {}).get("name", ""), a.get("prompt") or "")
                    elif words and c["name"] != "AskUserQuestion": tools[c["id"]] = self.say("tool", words, running=True)
        elif t == "user" and not helper and isinstance(o["message"].get("content"), list):
            for c in o["message"]["content"]:
                e = tools.get(c.get("tool_use_id")) if c.get("type") == "tool_result" else None
                if not e: continue
                text = c["content"] if isinstance(c.get("content"), str) else " ".join(x.get("text", "") for x in c.get("content") or [] if x.get("type") == "text"); e.pop("running", None)
                if "helper" in e:                                            # one that works in the background answers at once; its end is told later
                    if c.get("is_error"): self.helper_ends(e, "failed", text)
                    elif e["helper"]["state"] == "run" and not text.startswith("Async agent launched"): self.helper_ends(e, "done", text)
                    continue
                if text.startswith("The owner said no"): e["failed"] = "not done"
                elif c.get("is_error") or text.startswith("Refused"): e["failed"] = short(text, 300)
                elif "Changes the video" in e["text"]: e["result"] = short(text.split("\n")[0], 300)
                self.again(e)
        elif t == "control_request": self.question(o)
        elif t == "control_cancel_request":
            q = self.asks.pop(o.get("request_id"), None)
            if q: q["entry"]["done"] = "No longer needed"; self.again(q["entry"])
        elif t == "rate_limit_event" and o["rate_limit_info"].get("status") == "rejected": self.say("error", "Your Claude plan's limit is reached. It opens again at " + time.strftime("%H:%M on %d %b", time.localtime(o["rate_limit_info"].get("resetsAt", 0))) + ".")
        elif t == "result":
            self.live = ""
            if o.get("is_error") and o.get("subtype") != "error_during_execution": self.say("error", short(o.get("result") or o.get("subtype"), 400))
            for e in tools.values(): e.pop("running", None)
            self.set_busy(False); self.tell({"type": "chat_all", **self.state()})
            try: self.refresh()
            except (OSError, AttributeError): pass
