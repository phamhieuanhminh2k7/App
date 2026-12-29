# The conversation with Claude Code beside the preview. It starts the owner's own Claude Code (their sign-in, their skills,
# their files), passes on what they write, and turns what comes back into short lines for the panel.
# Claude Code asks before it does something new: the question becomes a card in the panel, and only the owner answers it.
import os, io, re, sys, json, base64, shutil, threading, subprocess, time, uuid
import diary, memory
from PIL import Image, ImageOps
from claude_info import LEVELS, environment
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)

ABOUT = """You are in the chat panel of the owner's own video app. Left of this chat they see the preview of the video that is open and its timeline; what you change with the tool `edit` is seen there at once, without rendering.
- For anything about making or changing a video, first use the skill `video-editor` (once per conversation): it explains the app, the editing functions and the way from a recording to a finished video.
- Change the video only with the tool `edit` of the server `editor`. Never write a project.json yourself, and never make a video with your own scripts.
- The owner points instead of naming things. Each message begins with a line [app: ...] that the app adds: the video that is open and the moment where the preview stands (the shot, the word being said, the sounds). What they point at sits inside their sentence as a marker ⟨n: short name⟩, and one message may hold several: "make ⟨1: Title card⟩ smaller and cut ⟨2: 0:42⟩". Under their words, the lines "⟨n⟩ ..." say exactly what each one is: its kind, its exact id (use that id in `edit`), the time, and more. A thing they clicked needs no picture: its id is exact. A box they drew comes with two pictures above the message (the piece, then the whole frame with the box in yellow). A moment (▶) is often a note they left while watching: the words after it, up to the next moment or the end of the line, are what they want there; do all such notes, in one go where you can, and answer with one short line for each. "This", "here", "that" mean what they mentioned first, else the moment where the preview stands. Never ask which one they mean if a marker says it. Older messages may still have [mark n: ...] and [note n: ...] instead.
- Files they add to a message come as [file n: ...] with the place where the file lies. Pictures are shown to you as well; read any other file there if you need what is in it. To use one in the video, bring it in from that place.
- Subagents: when the owner asks for them, or a skill says so, use them. The owner sees each one in the panel while it works, under the description you give it, so make that short and clear ("Watch part 3"). Start those that can work at the same time in one message. Then say in one sentence who does what; while they work, do not comment on each one that finishes.
- The owner's plan has a limit, and everything you read or write counts, pictures most (one large picture is about 5,000 tokens). So: read only the part of a file you need, put several moments in one `look`, make contact sheets no wider than 1400 px, put changes that belong together in one `edit`, and do not look again at what did not change.
- A whole video of a kind the owner has a skill for (an Among Us Short) is made by that skill's workflow, on the page Skills (its Run, its chat): skill `workflow`. Here you change the video that is open.
- The panel is narrow and the owner is not a programmer: answer in a few short plain sentences, no tables, no code, no file paths unless they ask. After a change, say what changed and at which second."""
FIRST = ""                                                                   # talks from before a folder could be chosen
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
        look = all(isinstance(c, dict) and c.get("do") in ("show", "find", "how") for c in calls); return ("Looks at the video: " if look else "Changes the video: ") + ", ".join(say) + (f" and {len(calls) - 4} more" if len(calls) > 4 else "")
    if name == "mcp__editor__look": return f"Looks at the picture at {', '.join(str(x) for x in (a.get('at') or [])[:8])} s" if isinstance(a.get("at"), list) else "Looks at the picture"
    if name == "mcp__editor__videos": return f"Starts a new video: {a['new']}" if a.get("new") else f"Opens the video {a['open']}" if a.get("open") else "Lists the videos"
    if name == "mcp__editor__export": return "Makes the video file"
    if name in ("mcp__editor__skill", "mcp__editor__format"): d = str(a.get("do") or "list"); f = str(a.get("skill") or a.get("format") or ""); return {"list": "Lists the skills", "show": f"Reads the skill {f}", "open": "Opens a skill file", "save": f"Writes the file of {f}", "create": f"{'Starts creating' if a.get('go') else 'Plans'} the skill {f}", "use": f"Gives this video the skill {f}", "learn": f"Starts the reader crew to learn {f}", "keep_example": "Keeps this video as an example", "build": f"{'Builds' if a.get('go') else 'Prices'} the workflow of {f}", "run": f"Makes a video with {f}", "judge": f"Judges a video of {f}", "update": f"Teaches {f}: {short(a.get('note', ''), 80)} ({a.get('scope', '')})", "queue": "Reads what waits for you", "answer": f"Answers {a.get('id', '')}", "back": f"Takes {f} back to version {a.get('version')}", "status": "Asks how far the skill work is", "stop": "Stops the skill work"}.get(d, f"Skill: {d}")
    if name == "mcp__editor__crew": return f"Gives the crew's {str(a['agent']).replace('_', ' ')} a job" if a.get("agent") else f"Starts the crew: {str(a['flow']).replace('_', ' ')}" if a.get("flow") else f"Adds the agent {(a['make_agent'] or {}).get('title', '')} to the crew" if a.get("make_agent") else f"Writes the crew's flow {(a['make_flow'] or {}).get('name', '')}" if a.get("make_flow") else "Looks at the crew"
    if name in ("Bash", "PowerShell"): return a.get("description") or f"Runs: {short(a.get('command', ''), 80)}"
    if name == "Read": return f"Reads {f}"
    if name in ("Write", "Edit", "NotebookEdit"): return f"Writes {f}"
    if name in ("Glob", "Grep"): return f"Searches for {short(a.get('pattern', ''), 60)}"
    if name in ("Agent", "Task"): return f"Subagent: {a.get('description', '')}"
    if name.startswith("mcp__editor__"):
        q, w = name[13:], short(str(a.get("words") or a.get("name") or a.get("text") or ""), 40)
        if q == "search_online": return f"Searches online: {a.get('kind', '')}, {w}"
        if q == "download": return "Downloads" + (f": {w}" if w else "")
        if q == "voice": return "Lists the voices" if a.get("list") else f"Has a voice made: {w}"
        if q == "watch_video": return f"Watches {os.path.basename(str(a.get('file') or ''))}" + (f", {a['from']} to {a.get('to', '')} s" if a.get("from") is not None else "")
        if q == "compare_videos": return "Compares its own with the example"
        if q == "skill_ops": return "Builds the workflow" if a.get("ops") else "Reads the workflow"
        if q == "video": return "Works with the videos of the project"
    if name == "Skill": return f"Uses the skill {a.get('skill', '')}"
    if name == "WebSearch": return f"Searches the web: {a.get('query', '')}"
    if name == "WebFetch": return f"Reads a web page: {short(a.get('url', ''), 80)}"
    if name in ("TodoWrite", "TaskCreate", "TaskUpdate", "TaskList", "TaskGet", "ToolSearch"): return ""
    return f"Uses {name.replace('mcp__', '').replace('__', ': ')}"

class Chat:
    MOST, STEPS = 400, 80                                                   # lines kept in the panel, and steps of one subagent
    def __init__(self, folder, work, extra, tell, address, key, info, before=None, settings=None):
        """folder: where this video's conversation is kept. work: the folder Claude works in. extra: more folders it may read. info: the models. before: the conversation that was open, whose model a new one takes over. settings(): what the owner chose for the whole app"""
        self.folder, self.work, self.extra, self.tell, self.address, self.key = folder, work, extra, tell, address, key; self.guard = threading.RLock(); self.proc = None; self.busy = False; self.live = ""; self.asks = {}; self.waiting = {}; self.helpers = {}; self.behind = []; self.last_error = ""; self.info = info; self.shorten = self.refused = self.halting = False; self.settings = settings or (lambda: {}); self.clock = None; self.begun = None; self.counts = {}; self.meter = {}; self.full = 0; self.resume = 0; self.refused = False
        d = self.read(); new = "model" not in d and before; self.model = before.model if new else str(d.get("model") or ""); self.effort = before.effort if new else d.get("effort") if d.get("effort") in LEVELS else ""; self.mode = d["mode"] if d.get("mode") in MODES else "default"; self.take(d["talks"])
        self.moved = bool(before and self.session and os.path.abspath(before.folder) != os.path.abspath(folder))      # the owner opened another video that has a conversation of its own already
    def file(self): return os.path.join(self.folder, "chat.json")
    def read(self):
        """what is kept for this video. talks: one conversation for each folder Claude worked in, because Claude Code itself keeps them by folder"""
        try: d = json.load(open(self.file(), encoding="utf-8"))
        except (OSError, ValueError): d = {}
        if "talks" not in d: d["talks"] = {same(FIRST): {"work": FIRST, **{k: d.get(k) for k in ("session", "fork", "log")}}} if d.get("log") else {}      # from before the folder could be chosen
        return d
    def take(self, talks):
        """goes on with the conversation that belongs to the folder"""
        self.talks = talks = {same(t.get("work") or k): t for k, t in talks.items()}; t = talks.get(same(self.work), {}); self.session, self.fork = t.get("session"), bool(t.get("fork")); self.context = t.get("context"); self.last, self.warm, self.notes_from = t.get("last") or 0, t.get("warm") or "", t.get("notes_from"); self.log = [x for x in t.get("log") or [] if x["kind"] != "ask" or x.get("done")]
        for e in self.log:
            if e.get("helper", {}).get("state") == "run": e["helper"].update(state="stopped", now="")      # the program ended while it worked
        self.wait_until(t.get("resume") or 0, False)
    def move(self, work):
        """another folder to work in: the conversation of this one is kept, and comes back with the folder"""
        self.close(); self.keep(); self.work = work; self.take(self.talks); self.tell({"type": "chat_all", **self.state()})
    def elsewhere(self): return [t["work"] for k, t in self.talks.items() if k != same(self.work) and t.get("log")]
    def keep(self):
        with self.guard: self._keep()                                        # the window, Claude and the clock may all want to write at the same moment
    def _keep(self):
        os.makedirs(self.folder, exist_ok=True)
        with open(self.file() + ".new", "w", encoding="utf-8") as f: self.talks[same(self.work)] = {"work": self.work, "session": self.session, "fork": self.fork, "context": self.context, "last": self.last, "warm": self.warm, "resume": self.resume, "notes_from": self.notes_from, "log": self.log[-self.MOST:]}; json.dump({"model": self.model, "effort": self.effort, "mode": self.mode, "talks": self.talks}, f, ensure_ascii=False)
        for k in range(7):                                                    # Windows: another thread or a virus scanner holds the file for a moment
            try: os.replace(self.file() + ".new", self.file()); return
            except PermissionError:
                if k == 6: raise
                time.sleep(0.05 * (k + 1))
    def go_along(self, folder):
        """Claude opened another video: the conversation goes on there. If the owner comes back to this one, it goes its own way from here"""
        self.fork, f = True, self.fork; self.keep(); pics = os.path.join(self.folder, "marks")
        if os.path.isdir(pics) and os.path.abspath(folder) != os.path.abspath(self.folder): shutil.copytree(pics, os.path.join(folder, "marks"), dirs_exist_ok=True)
        self.fork, self.folder = f, folder; self.talks = self.read()["talks"]; self.keep(); self.moved = True
    def state(self): return {"log": self.log[-self.MOST:], "busy": self.busy, **self.waits(), "live": self.live, "resume": self.resume, **self.choice()}
    def choice(self): return {"model": self.model, "effort": self.effort, "mode": self.mode, "context": self.context, "shorten": self.shorten}
    def say(self, kind, text, **more):
        """a new line in the panel"""
        with self.guard: e = {"id": uuid.uuid4().hex[:10], "kind": kind, "text": text, "at": round(time.time()), **more}; self.log.append(e); self.keep()
        if kind in ("error", "note"): self.diary(kind, text=text)
        self.tell({"type": "chat", "entry": e}); return e
    def diary(self, kind, **more): diary.note(kind, video=os.path.basename(self.folder), session=self.session, **more)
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
        if "[Subagent hand-back]" in report or "SubagentHandback" in report: report = h.get("handed") or next((s["text"] for s in reversed(h["steps"]) if s.get("says")), "")      # the same report, wrapped up for Claude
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
                if c["name"] == "SubagentHandback": h["handed"] = str((c.get("input") or {}).get("message") or "")[:6000]; continue      # its report, on the way to Claude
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
        tools = {"mcpServers": {"editor": {"command": sys.executable.replace("pythonw.exe", "python.exe"), "args": [os.path.join(HERE, "tools.py")], "env": {"EDITOR_APP": self.address, "EDITOR_KEY": self.key, **self.mcp_env()}}}}
        cmd = [exe, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--include-partial-messages", "--permission-prompt-tool", "stdio", "--permission-mode", self.mode,
               "--append-system-prompt", self.about(), "--mcp-config", json.dumps(tools), "--strict-mcp-config", "--allowedTools", self.allowed(), *self.more_flags()]
        for d in self.extra: cmd += ["--add-dir", d]
        if self.model: cmd += ["--model", self.model]
        level = self.info.level(self.model, self.effort)
        if level: cmd += ["--effort", level]
        if self.session and not memory.bring(self.work, self.session):         # the talk came along from another PC, Claude Code's own record of it did not: it starts anew and is told what was said
            L = [f"{'THEY' if x['kind'] == 'you' else 'YOU'}: {short(x.get('text') or '', 1500)}" for x in self.log if x["kind"] in ("you", "claude") and x.get("text")]; self.session, self.fork = None, False; i = cmd.index("--append-system-prompt") + 1; cmd[i] += "\n\nWhat was said in this talk before, oldest first:\n" + "\n".join(L[-24:])
        if self.session: cmd += ["--resume", self.session, *(["--fork-session"] if self.fork else [])]
        env = {**environment(), **self.more_env()}; env["MCP_TOOL_TIMEOUT"] = "7200000"      # bringing in forty voice takes takes minutes
        self.meter = {}; self.diary("claude starts", model=self.model or self.info.d["usual"]["model"], effort=level, mode=self.mode, folder=self.work, goes_on=bool(self.session)); self.waiting.clear(); self.proc = subprocess.Popen(cmd, cwd=self.work, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", bufsize=1, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        threading.Thread(target=self.listen, args=(self.proc,), daemon=True).start(); threading.Thread(target=self.errors, args=(self.proc,), daemon=True).start()
    # what a chat beside a skill changes (SkillChat): its instructions, its tools, its model
    def about(self): return ABOUT
    def mcp_env(self): return {}
    def allowed(self): return "mcp__editor,Skill(video-editor),Skill(workflow)"
    def more_flags(self): return []
    def more_env(self): return {}
    def errors(self, proc):
        for l in proc.stderr:
            if l.strip(): self.last_error = short(l, 400)
    def send(self, o):
        with self.guard: self.proc.stdin.write(json.dumps(o, ensure_ascii=False) + "\n"); self.proc.stdin.flush()
    def alive(self): return self.proc is not None and self.proc.poll() is None
    def control(self, what, then=None, **more):
        """asks the program itself, not the model. then(ok, answer)"""
        i = uuid.uuid4().hex; self.waiting[i] = then; self.send({"type": "control_request", "request_id": i, "request": {"subtype": what, **more}})
    KINDS = {"thing": "a thing in the picture", "area": "a box they drew on the picture", "moment": "a moment", "shot": "a shot", "line": "a voice line", "sound": "a sound or music", "agent": "a subagent of the crew", "recording": "a raw recording", "file": "a file"}
    def jpeg(self, data):
        """a picture of the preview, as the window sent it"""
        data = str(data).split(",", 1)[-1]; b = base64.b64decode(data, validate=True)
        if b[:3] != b"\xff\xd8\xff" or len(b) > 4_000_000: raise ValueError("this is not a picture of the preview")
        return data, b
    def ask(self, text, context, marks=(), files=(), mentions=()):
        """the owner wrote something. mentions: what they pointed at, as chips in the text at [1], [2]...; a box drawn on the picture
        comes with its pictures. marks: the older way, as cards above the text. files: what they added"""
        self.wait_until(0); content, shown, said, pinned, raw = [{"type": "text", "text": context}], [], text, [], text
        for n, f in enumerate(files, 1):
            content.append({"type": "text", "text": f"[file {n}: {f['name']}, a {f['kind']}, {size(f['size'])}. It lies at {f['path']}]"})
            if f["kind"] == "picture": content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(picture(f["path"])).decode()}})
        lines, mine = [], {}
        for n, m in enumerate(list(mentions or [])[:30], 1):
            if not isinstance(m, dict): continue
            kind = m.get("kind") if m.get("kind") in self.KINDS else "thing"; label, i, about = short(m.get("label") or "", 80), short(m.get("id") or "", 200), str(m.get("about") or "")[:3000]
            at = m.get("at") if isinstance(m.get("at"), (int, float)) else None; up = next((k for k, f in enumerate(files, 1) if kind == "file" and f.get("id") == m.get("id")), 0)
            where = f"lies at {files[up - 1]['path']}, shown above as [file {up}]" if up else ""
            lines.append(f"⟨{n}⟩ {self.KINDS[kind]}" + (f" `{i}`" if i and kind not in ("file", "moment", "area") else "") + f": {label}" + (f", at {at:.2f} s" if at is not None and kind != "moment" else "") + (f". {where or about}" if where or about else ""))
            keep = {"n": n, "kind": kind, "id": i, "label": label, **({"at": round(at, 3)} if at is not None else {}), **({"about": about[:300]} if kind in ("agent", "line", "recording", "file", "sound") else {})}
            if kind == "file": keep.update({k: str(m.get(k) or "")[:400] for k in ("file", "thumb")}); keep["up"] = bool(up)
            if kind == "area" and m.get("crop") and m.get("whole"):
                crop, b = self.jpeg(m["crop"]); whole = self.jpeg(m["whole"])[0]
                content += [{"type": "text", "text": f"[pictures of ⟨{n}⟩: first the piece in the box, then the whole frame with the box in yellow]"}, {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": crop}}, {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": whole}}]
                name = uuid.uuid4().hex[:12] + ".jpg"; os.makedirs(os.path.join(self.folder, "marks"), exist_ok=True); keep["file"] = name
                with open(os.path.join(self.folder, "marks", name), "wb") as f: f.write(b)
            mine[n] = label; pinned.append(keep)
        if pinned:
            said = re.sub(r"\[(\d+)\]", lambda x: f"⟨{x[1]}: {mine[int(x[1])]}⟩" if int(x[1]) in mine else x[0], text)
            text = re.sub(r"\[(\d+)\]", lambda x: mine.get(int(x[1]), x[0]), text)      # for the panel's lists and the versions: plain words
        for n, m in enumerate(marks[:20], 1):
            note = str(m.get("note") or "").strip()[:1000]
            if not note and not m.get("crop"): continue
            wants = f" The owner's words about it: \"{note}\"" if note else ""
            if not m.get("crop"):                                            # a note while watching: the moment is enough
                content.append({"type": "text", "text": f"[note {n}: at {str(m['about'])[:4000]}.{wants}]"}); shown.append({"file": "", "title": str(m["title"])[:200], "note": note}); continue
            content.append({"type": "text", "text": f"[mark {n}: {str(m['about'])[:4000]}.{wants} First the marked piece, then the whole frame]"})
            for k in ("crop", "whole"):
                data, b = self.jpeg(m[k]); content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": data}})
                if k == "crop":
                    name = uuid.uuid4().hex[:12] + ".jpg"; os.makedirs(os.path.join(self.folder, "marks"), exist_ok=True); shown.append({"file": name, "title": str(m["title"])[:200], "note": note})
                    with open(os.path.join(self.folder, "marks", name), "wb") as f: f.write(b)
        self.say("you", text, **({"said": raw, "mentions": pinned} if pinned else {}), **({"marks": shown} if shown else {}), **({"files": [{k: f.get(k) for k in ("name", "kind", "size", "path", "thumb")} for f in files]} if files else {}))
        self.diary("owner", text=text, context=context, mentions=lines, marks=[{"about": str(m["about"])[:4000], "note": m.get("note")} for m in marks], files=[f["path"] for f in files])
        last = said + ("\n\n[what ⟨n⟩ points at, exactly:]\n" + "\n".join(lines) if lines else "")      # the owner's words stay the last text of the message
        self.hand_over(content + ([{"type": "text", "text": last}] if last.strip() else []))
    def hand_over(self, content):
        with self.guard: self._hand_over(content)                           # the owner and the clock may come at the same moment
    def _hand_over(self, content):
        if not (self.at_work() and self.begun and not self.begun.get("stopped")): self.begun, self.counts = {"limits": self.info.now(), "at": time.time()}, {}
        self.busy_before = self.busy; self.set_busy(True)
        try:
            notes = self.lighter()
            if not self.alive(): self.start()
            self.send({"type": "user", "message": {"role": "user", "content": notes + content}})
        except (OSError, RuntimeError) as e: self.say("error", f"Claude Code could not be started: {e}"); self.set_busy(False)
    # ---------- saving usage ----------
    def lighter(self):
        """a long conversation that Claude would have to take in again completely starts afresh from short notes. Gives these notes, or nothing"""
        from_ = self.session or self.notes_from                              # notes_from: the notes were made, but Claude never got them
        path = memory.place(self.work, from_) if from_ and (self.shorten or self.notes_from or self.settings().get("small", True)) and not self.behind and not (self.alive() and self.busy_before) else None
        if not path: return []
        moved, self.moved = self.moved, False; used, at, model = memory.state(path); now = (self.info.model(self.model or self.info.d["usual"]["model"]) or {}).get("id", ""); rested = time.time() - at > memory.RESTS
        asked, self.shorten = self.shorten, False
        if not asked and self.session and (used < (memory.MOVED if moved else memory.LONG) or not (rested or moved or (now and model and now != model))): return []
        try: text = memory.notes(path, in_words)
        except Exception as e: print("notes:", repr(e), flush=True); self.session, self.notes_from = from_, None; return []      # then the whole conversation, as before
        if self.alive(): p, self.proc = self.proc, None; p.kill()
        self.diary("light memory", tokens=used, notes=len(text) // 4, why="the owner asked" if asked else "rested" if rested else "moved to another video" if moved else "another model", before=from_); self.notes_from, self.session, self.fork, self.context = from_, None, False, None; self.keep(); self.told()
        self.say("note", f"To save your usage, Claude goes on from short notes of this chat (about {max(1, round(len(text) / 4000))},000 tokens instead of {used // 1000},000)" + ("." if asked else ": it had rested for more than an hour, so everything would have been read again." if rested else ": you moved on to another video, so everything would have been read again." if moved else ": another model would have had to read everything again.")); return [{"type": "text", "text": text}]
    # ---------- the limit of the plan ----------
    def wait_until(self, at, late=True):
        """goes on by itself when the limit has reset. 0: no longer. late: also if that moment has passed (else the panel offers a button)"""
        if self.clock: self.clock.cancel(); self.clock = None
        was, self.resume = self.resume, at
        if at and time.time() - at > 12 * 3600: self.resume = 0              # long ago: the owner will say what they want
        if self.resume and (late or at > time.time()) and self.settings().get("resume", True): self.clock = threading.Timer(max(5, at - time.time()), self.go_on); self.clock.daemon = True; self.clock.start()
        if was != self.resume: self.keep(); self.tell({"type": "resume", "at": self.resume})
    def go_on(self):
        self.clock = None
        if self.busy or not self.resume: self.wait_until(0); return
        self.wait_until(0); self.say("note", "The limit has reset, so Claude goes on where it stopped."); self.hand_over([{"type": "text", "text": "[app: you were stopped in the middle of your work by the limit of the owner's plan. It has reset now. The owner did not write this and may be away.] Go on exactly where you stopped, with what the owner asked for and approved before; nothing more. If something needs their yes, finish the rest and then ask."}])
    def waits_for_limit(self): return bool(self.resume and self.clock)
    def stop(self):
        """stops what Claude is doing; the conversation goes on"""
        self.halting = self.busy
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
        self.control("get_context_usage", full); self.control("get_usage", lambda ok, d: ok and (self.info.usage(d), self.info.keep(), self.cost()))
    def watch(self):
        """says in the middle of a long job how much it has taken, and stops it where the owner wants that"""
        b, now = self.begun, self.info.now()
        if not b or b["limits"] is None or now is None: return
        if now < b["limits"]: b.update(limits=now, crossed=True, said=0)     # the limit was reset meanwhile
        part, most = now - b["limits"], self.settings().get("guard") or 0
        if most and part >= most and not b.get("stopped"): b["stopped"] = True; self.stop_helper(); self.stop(); self.say("note", f"Stopped: this job has taken {part}% of your 5-hour limit, and you chose to stop at {most}%. Write \"go on\" to let Claude continue."); return
        if part >= b.get("said", 0) + 10: b["said"] = part // 10 * 10; self.say("note", f"This job has taken {part}% of your 5-hour limit so far (other chats that run now are counted too).")
    def cost(self):
        """how much of the 5-hour limit the last answer took: written under it"""
        b, self.begun = self.begun, None; now = self.info.now()
        if self.at_work(): self.begun = b; return                            # subagents go on: count it all together
        if not b or b["limits"] is None or now is None or b.get("crossed"): return
        e = next((x for x in reversed(self.log) if x["kind"] == "claude"), None); k = self.counts
        self.diary("cost", before=b["limits"], after=now, seconds=round(time.time() - b["at"]), tokens=k)
        if e and now >= b["limits"] and e["at"] >= b["at"] - 1: e["cost"] = {"from": b["limits"], "to": now, **{n: k.get(n, 0) for n in ("new", "read", "out")}}; self.again(e)
    def write_down(self, o, t, helper):
        """for the diary, and counts what was used"""
        m = o.get("message") if isinstance(o.get("message"), dict) else {}; by = {"subagent": helper} if helper else {}
        if t == "assistant":
            if not helper: self.refused = m.get("model") == "<synthetic>"
            u = m.get("usage") or {}; new, read = u.get("cache_creation_input_tokens") or 0, u.get("cache_read_input_tokens") or 0
            if not helper and m.get("model") != "<synthetic>": self.last, self.warm = time.time(), m.get("model") or ""
            self.diary("claude", id=m.get("id"), model=m.get("model"), says=[c for c in m.get("content") or [] if c.get("type") in ("text", "tool_use")], tokens={"new": new, "read": read, "out": u.get("output_tokens")}, **by)
        elif t == "user" and isinstance(m.get("content"), list): self.diary("result", results=diary.tidy([c for c in m["content"] if c.get("type") == "tool_result"], 6000), **by)
        elif t == "result":
            total = {n: sum(x.get(a, 0) + x.get(b, 0) for x in (o.get("modelUsage") or {}).values()) for n, a, b in (("new", "cacheCreationInputTokens", "inputTokens"), ("read", "cacheReadInputTokens", ""), ("out", "outputTokens", ""))}      # of everybody, since the program started
            for n in total: self.counts[n] = self.counts.get(n, 0) + max(0, total[n] - self.meter.get(n, 0))
            self.meter = total; self.diary("done", models=o.get("modelUsage"), ok=not o.get("is_error"), how=o.get("subtype"), seconds=round((o.get("duration_ms") or 0) / 1000), text=o.get("result") if o.get("is_error") else None)
        elif t == "rate_limit_event": self.diary("limit", **o.get("rate_limit_info", {}))
        elif t == "system" and o.get("subtype") in ("init", "compact_boundary", "task_started", "task_notification"): self.diary(o["subtype"], **{k: o[k] for k in ("model", "compact_metadata", "description", "status", "summary") if k in o})
    def close(self):
        if self.clock: self.clock.cancel(); self.clock = None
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
        self.keep(); self.told(); self.diary("choice", model=self.model, effort=self.effort, mode=self.mode)
        if not self.alive():
            if model is not None and self.context: self.context = {**self.context, "max": 0}; self.keep(); self.told()      # another model can hold more or less: known after the next message
            return
        sorry = lambda what: lambda ok, d: None if ok else self.say("error", f"Claude Code did not take the new {what}: {short(d, 300)}")
        if model is not None: self.control("set_model", lambda ok, d: self.refresh() if ok else sorry("model")(ok, d), model=self.model)
        level = self.info.level(self.model, self.effort)
        if level and (effort or model is not None): self.control("apply_flag_settings", sorry("effort"), settings={"effortLevel": level})
        if mode in MODES: self.control("set_permission_mode", sorry("way of asking"), mode=self.mode)
    # ---------- earlier chats ----------
    def put_away(self):
        """a chat that is left is kept, and can be opened again"""
        first = next((e for e in self.log if e["kind"] == "you"), None)
        if not first: return
        d = os.path.join(self.folder, "chats"); os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, uuid.uuid4().hex[:12] + ".json"), "w", encoding="utf-8") as f: json.dump({"work": self.work, "first": short(first["text"] or "a file", 120), "at": self.log[-1].get("at") or time.time(), "session": self.session, "context": self.context, "last": self.last, "warm": self.warm, "notes_from": self.notes_from, "log": self.log[-self.MOST:]}, f, ensure_ascii=False)
    def everything(self):
        """what was said in all chats about this video"""
        out, d = list(self.log), os.path.join(self.folder, "chats")
        for n in os.listdir(d) if os.path.isdir(d) else []:
            try: out += json.load(open(os.path.join(d, n), encoding="utf-8"))["log"]
            except (OSError, ValueError, KeyError): pass
        return out
    def earlier(self):
        out, d = [], os.path.join(self.folder, "chats")
        for n in os.listdir(d) if os.path.isdir(d) else []:
            try: x = json.load(open(os.path.join(d, n), encoding="utf-8")); out.append({"id": n[:-5], "first": x["first"], "at": x["at"], "lines": len(x["log"])}) if same(x["work"]) == same(self.work) else None
            except (OSError, ValueError, KeyError): pass
        return sorted(out, key=lambda x: -x["at"])
    def bring_back(self, i):
        f = os.path.join(self.folder, "chats", i + ".json")
        if not (i.isalnum() and os.path.exists(f)): raise ValueError("this chat is not there any more")
        x = json.load(open(f, encoding="utf-8")); self.close(); self.put_away(); self.talks[same(self.work)] = {k: x.get(k) for k in ("work", "session", "context", "last", "warm", "notes_from", "log")}; self.take(self.talks); self.keep(); os.remove(f); self.tell({"type": "chat_all", **self.state()})
    def fresh(self): self.diary("new chat"); self.close(); self.put_away(); self.wait_until(0); self.notes_from = None; self.last, self.warm, self.session, self.log, self.fork, self.context = 0, "", None, [], False, None; self.keep(); self.tell({"type": "chat_all", **self.state()})

    # ---------- the stops of a skill's run (its questions for the owner), asked in this chat: the video's, or the workflow's ----------
    def ask_stop(self, run, question, options):
        i = f"stop_{run.id}_{int(time.time())}"
        e = self.say("ask", "", ask=i, questions=[{"question": question, "header": "The run", "options": [{"label": o, "description": ""} for o in options], "multiSelect": False}])
        self.__dict__.setdefault("stops", {})[i] = (run, e)
    def stop_done(self, run):
        for i, (r, e) in list(self.__dict__.setdefault("stops", {}).items()):
            if r is run:
                self.stops.pop(i); e.setdefault("done", run.answer_text or "Answered"); self.again(e)
    # ---------- its questions ----------
    def answer(self, i, yes, always=False, answers=None):
        if i in self.__dict__.setdefault("stops", {}):
            run, e = self.stops[i]; text = next(iter((answers or {}).values()), None) if answers else None
            text = str(text or ("Approved" if yes else "Stop")); e["done"] = text; self.again(e); self.diary("answer", question="the run's stop", answer=text)
            try: run.answer(text)
            except ValueError: pass
            return
        q = self.asks.pop(i, None)
        if not q: return
        if yes:
            r = {"behavior": "allow", "updatedInput": {**q["input"], **({"answers": answers} if answers else {})}}
            if always and q["rules"]: r["updatedPermissions"] = q["rules"]
        else: r = {"behavior": "deny", "message": "The owner said no to this step. Do not try it another way; ask them what they want instead.", "interrupt": False}
        self.send({"type": "control_response", "response": {"subtype": "success", "request_id": i, "response": r}})
        e = q["entry"]; e["done"] = ("; ".join(map(str, answers.values())) if answers else "Allowed, also from now on" if always else "Allowed") if yes else "Not allowed"; self.again(e); self.diary("answer", question=e["text"], answer=e["done"])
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
        self.asks[i] = {"input": a, "rules": rules, "entry": e, "by": by}; self.diary("claude asks", tool=name, input=a)

    # ---------- what it says ----------
    def listen(self, proc):
        tools = {}
        for l in proc.stdout:
            if self.proc is not proc: continue                               # left behind: what it still says is about a conversation that went on elsewhere
            try: self.heard(json.loads(l), tools)
            except ValueError: continue
            except Exception as e: print("chat:", e.__class__.__name__, e, flush=True)
        code = proc.wait()
        if self.proc is proc:
            self.proc = None; self.over()
            if self.busy or code: self.say("error", f"Claude Code stopped. {self.last_error}".strip()); self.set_busy(False)
    def heard(self, o, tools):
        t, helper = o.get("type"), o.get("parent_tool_use_id"); self.write_down(o, t, helper)
        if t == "system" and o.get("subtype") == "init" and (o.get("session_id") != self.session or self.notes_from): self.session, self.fork, self.notes_from = o["session_id"], False, None; self.keep()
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
                if c["type"] == "text" and not helper and c["text"].strip() and not (self.refused and self.full): self.live = ""; self.say("claude", c["text"])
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
        elif t == "rate_limit_event":
            self.info.live(o["rate_limit_info"].get("unifiedWindows")); self.watch()
            if o["rate_limit_info"].get("status") == "rejected": self.full = o["rate_limit_info"].get("resetsAt") or 0
        elif t == "result":
            self.live = ""
            if self.full and not (o.get("is_error") or self.refused): self.full = 0       # it went on all the same
            if self.full:
                at, self.full, when = self.full, 0, lambda x: time.strftime("%H:%M" if x - time.time() < 20 * 3600 else "%H:%M on %d %b", time.localtime(x)); soon = at - time.time() < 6 * 3600 and self.settings().get("resume", True)
                self.say("error", f"Your Claude plan's limit is reached. It resets at {when(at)}." + (f" Claude goes on by itself at {when(at + 75)}; leave the app open." if soon else " Write \"continue\" then, and Claude goes on.")); self.wait_until(at + 75 if soon else 0)
            elif o.get("is_error") and o.get("subtype") != "error_during_execution": self.say("error", short(o.get("result") or o.get("subtype"), 400))
            for e in tools.values(): e.pop("running", None)
            if self.halting: self.halting = False; self.say("note", "Stopped. What Claude had changed before that stays; Undo takes it back.")
            self.set_busy(False); self.tell({"type": "chat_all", **self.state()})
            try: self.refresh()
            except (OSError, AttributeError): pass
