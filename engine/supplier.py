# The second supplier of models: an agent that names a GPT model is worked by the Codex program (codex exec), signed in with the owner's own ChatGPT plan.
# Which models there are, what they see and what they cost: engine/gpt_models.json (data, no code). Claude's three stay where they are (engine/flow_skill.py).
# Worker here is asked exactly like crew.Worker: ask(text, pictures) -> the answer; worth, use: what it took; close(). Everything else (what an agent is told,
# how its answer is read, the ledger, the pieces of a crew) is the same code for both suppliers: engine/flow_work.py.
# codex exec answers ONE question and ends. An agent that is asked again gets the whole talk so far once more, so nothing of a talk stays in Codex's own folders
# and the tokens of each call are its own. It starts through programs.run: Stop ends it with everything it started.
# This file never opens Codex's own files (the sign-in lies there); it only asks "codex login status". CODEX_PROGRAM (a JSON list, free checks only): a stand-in.
import os, re, sys, json, time, uuid, shutil, hashlib, datetime, threading
import places, safe
HERE = os.path.dirname(os.path.abspath(__file__)); LIST = os.path.join(HERE, "gpt_models.json"); LONGEST = 1800      # seconds one call may take
NAME = re.compile(r"gpt-[A-Za-z0-9][A-Za-z0-9._-]{0,60}")
OFF = ("shell_tool", "unified_exec", "multi_agent", "apps", "view_image", "image_generation")      # an agent of the app has the app's tools and no others

# ---------- the models ----------
def models():
    """{name: {name, title, sees, price}} as the list says now"""
    L = (safe.read_json(os.environ.get("GPT_MODELS") or LIST) or {}).get("models"); return {m["name"]: m for m in L if isinstance(m, dict) and NAME.fullmatch(str(m.get("name")))} if isinstance(L, list) else {}
def is_gpt(name):
    """by its form, not by the list: a project that names a model taken out of the list can still be opened; the agent then says so when it shall work"""
    return bool(NAME.fullmatch(str(name or "")))
def worth(m, use):
    """dollars these tokens would cost without a plan, or None: the list has no price"""
    p = m.get("price"); return (p["new"] * use["new"] + p["read"] * use["read"] + p["out"] * use["out"]) / 1e6 if p else None

# ---------- the program ----------
def program():
    """-> the command, or []. Not the small starter file of npm: it spoils quotes on Windows"""
    if os.environ.get("CODEX_PROGRAM"): return json.loads(os.environ["CODEX_PROGRAM"])
    found = shutil.which("codex") or ""
    if not found.lower().endswith((".cmd", ".bat", ".ps1")): return [found] if found else []
    js, node = os.path.join(os.path.dirname(found), "node_modules", "@openai", "codex", "bin", "codex.js"), shutil.which("node"); return [node, js] if node and os.path.isfile(js) else []
OWN_KEYS = {"CODEX_API_KEY": None, "OPENAI_API_KEY": None}                    # a key in the surroundings would be billed by use instead of the plan: Codex is not given it
signed, guard = {}, threading.Lock()
def ready():
    """-> the command of a Codex that is there and signed in with a ChatGPT plan; else Broke in plain words"""
    import programs
    from flow import Broke
    cmd = program(); k = tuple(cmd)
    if not cmd or not os.path.isfile(cmd[0]): raise Broke("Codex is not installed on this PC", True)
    with guard:
        if time.time() - signed.get(k, 0) < 600: return cmd
        try: r = programs.run([*cmd, "login", "status"], 60, "Codex", env=OWN_KEYS)
        except OSError: raise Broke("Codex is not installed on this PC", True) from None
        said = r.stdout + r.stderr                                             # never shown or kept: with a key it holds a piece of it
        if r.returncode: raise Broke("Codex is not signed in on this PC: run \"codex login\" and choose your ChatGPT plan", True)
        if not re.search(r"using ChatGPT", said, re.I): raise Broke("Codex is not signed in with a ChatGPT plan on this PC, so each call could be billed: run \"codex login\" and choose your ChatGPT plan", True)
        signed[k] = time.time()
    return cmd

# ---------- the limit of the plan ----------
class Limit(safe.LimitReached):
    plan = "ChatGPT"
    def until(self): return time.strftime("%H:%M" if self.at - time.time() < 72000 else "%H:%M on %d %B", time.localtime(self.at)) if self.at else None
FULL = re.compile(r"usage.?limit|hit your .{0,20}limit|quota exceeded", re.I)
def limit_in(t):
    """"You've hit your usage limit. ... try again at 3:05 PM | at Dec 28th, 2026 3:05 PM | in 1 day 3 hours 32 minutes" -> Limit or None"""
    if not FULL.search(t): return None
    at = None; m = re.search(r"try again in ((?:\d+ \w+[ ,]*(?:and )?)+)", t, re.I)
    if m: at = time.time() + sum(int(n) * {"d": 86400, "h": 3600, "m": 60, "s": 1}.get(u[0].lower(), 0) for n, u in re.findall(r"(\d+) (\w+)", m[1]))
    m = re.search(r"try again at (?:([A-Za-z]{3})[a-z]* (\d+)(?:st|nd|rd|th)?,? (\d{4}),? )?(\d{1,2}):(\d\d)\s*(AM|PM)?", t, re.I)
    if m:
        h = int(m[4]) % 12 + 12 * (m[6].upper() == "PM") if m[6] else int(m[4])
        try:
            now = datetime.datetime.now(); day = datetime.datetime.strptime(f"{m[1]} {m[2]} {m[3]}", "%b %d %Y") if m[1] else now; d = day.replace(hour=h, minute=int(m[5]), second=0, microsecond=0)
            at = (d + datetime.timedelta(days=1) if not m[1] and d < now - datetime.timedelta(minutes=1) else d).timestamp()
        except ValueError: pass
    return Limit(at, t[:300])

# ---------- one agent at work ----------
toml = lambda v: "{" + ", ".join(f"{k} = {toml(x)}" for k, x in v.items()) + "}" if isinstance(v, dict) else "[" + ", ".join(map(toml, v)) + "]" if isinstance(v, (list, tuple)) else json.dumps(v, ensure_ascii=False).replace("\x7f", "\\u007f")
def events(out):
    """what codex exec --json wrote -> (the answer, the tokens or None, why it failed)"""
    said, last, use, why = "", "", None, ""
    for l in out.splitlines():
        try: o = json.loads(l)
        except ValueError: continue
        if not isinstance(o, dict): continue
        k, it = o.get("type"), o.get("item") or {}
        if k == "item.completed" and it.get("type") == "agent_message":
            last = it.get("text") or ""
            if it.get("phase") != "commentary": said = last
        elif k == "turn.completed":
            u = o.get("usage") or {}; read = u.get("cached_input_tokens") or 0; use = use or {"new": 0, "read": 0, "out": 0}; why = ""      # what it reads again stands inside input_tokens, what it thinks inside output_tokens
            use["new"] += max(0, (u.get("input_tokens") or 0) - read); use["read"] += read; use["out"] += u.get("output_tokens") or 0
        elif k == "turn.failed": why = str((o.get("error") or {}).get("message") or "it failed")
        elif k == "error": why = str(o.get("message") or "it failed")
    return said or last, use, why
class Worker:
    def __init__(self, who, a, server, heard=None):
        import crew
        from flow import Broke
        self.m = models().get(a["model"]); self.a, self.worth, self.use, self.talk, self.pics, self.over = a, 0.0, {"new": 0, "read": 0, "out": 0}, [], [], False
        if not self.m: raise Broke(f"the model {a['model']} is not in the list of GPT models (engine/gpt_models.json)", True)
        if "look" in a["tools"]: self.eyes()
        self.cmd = ready(); self.place = os.path.join(places.STATE, "crew"); text = a["prompt"] + ("" if a.get("lean") else crew.ALONE)
        self.system = os.path.join(self.place, f"system {hashlib.sha1(text.encode('utf-8')).hexdigest()[:12]}.txt")
        if not os.path.isfile(self.system): safe.write_text(self.system, text)
        set_ = {"model_instructions_file": self.system, "model_reasoning_effort": a.get("effort") or "medium", "approval_policy": "never", "web_search": "disabled", "project_doc_max_bytes": 0, "history.persistence": "none", "skills.include_instructions": False, **{f"features.{x}": False for x in OFF}}
        if a["tools"]:
            env = {"EDITOR_APP": server[0], "EDITOR_KEY": server[1], "EDITOR_WHO": who, "EDITOR_TOOLS": ",".join(a["tools"]), "PYTHONIOENCODING": "utf-8", **{k: os.environ[k] for k in ("APP_NOTE",) if os.environ.get(k)}}
            set_.update({f"mcp_servers.editor.{k}": v for k, v in {"command": sys.executable.replace("pythonw.exe", "python.exe"), "args": [os.path.join(HERE, "tools.py")], "env": env, "enabled_tools": list(a["tools"]), "tool_timeout_sec": 7200, "default_tools_approval_mode": "approve", "required": True}.items()})
        self.set = [x for k, v in set_.items() for x in ("-c", f"{k}={toml(v)}")]
    def eyes(self):
        from flow import Broke
        if not self.m.get("sees"): raise Broke(f"{self.m.get('title') or self.m['name']} cannot see pictures, and this agent needs eyes: give it another model", True)
    @property
    def on_plan(self): return not self.m.get("price")
    def ask(self, text, pictures=()):
        """-> what it answered at the end. Raises when it could not work"""
        import programs
        if self.over: raise RuntimeError("it stopped")
        if pictures: self.eyes()
        pics = [*self.pics, *pictures]; box = os.path.join("pics", uuid.uuid4().hex[:8]); F = [os.path.join(box, f"{n}.jpg") for n in range(1, len(pics) + 1)]; whole = text
        if self.talk: whole = "\n\n".join(["THE TALK SO FAR (you had it already; go on with it)", *(f"YOU WERE ASKED\n{q}\n\nYOU ANSWERED\n{a}" for q, a in self.talk), *([f"The first {len(self.pics)} pictures belong to the talk so far."] if self.pics else []), f"YOU ARE ASKED NOW\n{text}"])
        cmd = [*self.cmd, "exec", "--json", "--ephemeral", "--skip-git-repo-check", "--ignore-user-config", "--ignore-rules", "--color", "never", "--sandbox", "read-only", "--model", self.m["name"], *self.set, "-", *(x for f in F for x in ("--image", f))]      # pictures last: the program takes every word after --image for one more picture
        def paid(use):
            for k in use: self.use[k] += use[k]
            self.worth += worth(self.m, use) or 0
        try:
            os.makedirs(os.path.join(self.place, box) if F else self.place, exist_ok=True)
            for f, b in zip(F, pics):
                with open(os.path.join(self.place, f), "wb") as h: h.write(b)
            try: r = programs.run(cmd, LONGEST, "Codex", cwd=self.place, env=OWN_KEYS, given=whole)
            except OSError as e: raise RuntimeError(f"Codex could not be started ({type(e).__name__})") from None
            except RuntimeError: paid({"new": len(whole) // 4, "read": 0, "out": 0}); raise      # stopped or too long: Codex tells its tokens only at the end, so what it was given is counted by its letters
        finally:
            if F: shutil.rmtree(os.path.join(self.place, box), ignore_errors=True)
        said, use, why = events(r.stdout)
        if use: paid(use)
        if why or r.returncode or not said:
            why = why or next((l.strip() for l in reversed(r.stderr.splitlines()) if l.strip()), "") or "Codex ended without an answer"; lim = limit_in(why)
            if lim: raise lim
            if re.search(r"\b401\b|not logged in|sign in again|log ?in again|refresh token", why, re.I):
                from flow import Broke
                signed.pop(tuple(self.cmd), None); raise Broke("Codex is not signed in on this PC: run \"codex login\" and choose your ChatGPT plan", True)
            raise RuntimeError(f"Codex: {why}"[:300])
        self.talk.append((text, said)); self.pics = pics; return said
    def close(self): self.over = True                                          # the program itself belongs to the step (programs.run), which ends it
def noted(job, w):
    """a model without a price: no credits, but its tokens stand with the step"""
    if getattr(w, "on_plan", False) is not True: return
    new = {k: v - getattr(w, "told", {}).get(k, 0) for k, v in w.use.items()}; w.told = dict(w.use)
    with job.run.lock:
        s = job.run.S.get(job.key)
        if s is not None and any(new.values()): p = s.setdefault("plan", {"new": 0, "read": 0, "out": 0}); p.update({k: p[k] + v for k, v in new.items()}); job.run.save_soon()
