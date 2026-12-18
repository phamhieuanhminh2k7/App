# The crew: several cheap agents that build a video together. Who needs whose work is fixed in a flow (crew/flows/*.json), what each
# agent is told in crew/agents/*.md. The app itself runs the flow: no model is paid for handing work around. Each agent is a small
# Claude Code of its own that gets only what its job needs, so it stays cheap. What needs no thinking is done by code here.
import os, io, re, sys, glob, json, time, uuid, base64, threading, subprocess
from PIL import Image, ImageDraw
from claude_info import environment
import diary
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); HOME = os.path.join(APP, "crew"); OWN = os.path.join(APP, "cache", "crew_own.json")
AT_ONCE, ROOM = 4, 8.0                                                      # agents at the same time (each takes about 300 MB), and the most one run may be worth in dollars
KEYS = ("title", "about", "model", "effort", "tools", "prompt")
MODELS = ("haiku", "sonnet", "opus", "fable")

# ---------- the agents and flows as they are written down ----------
def load(f, empty):
    try: return json.load(open(f, encoding="utf-8"))
    except (OSError, ValueError): return empty
def own(): return load(OWN, {})
SAVING = threading.RLock()                                                  # the page and a run that ends may both want to write
def keep_own(d):
    with SAVING:
        os.makedirs(os.path.dirname(OWN), exist_ok=True); new = f"{OWN}.{uuid.uuid4().hex[:8]}.new"
        with open(new, "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False, indent=1)
        os.replace(new, OWN)
def agents():
    out, mine = [], own().get("agents", {})
    for f in sorted(glob.glob(os.path.join(HOME, "agents", "*.md"))):
        s = open(f, encoding="utf-8-sig").read().replace("\r\n", "\n"); m = re.match(r"\s*---\n(.*?)\n---\n(.*)", s, re.S)
        if not m: continue
        a = {"id": os.path.basename(f)[:-3], "title": "", "about": "", "model": "sonnet", "effort": "low", "tools": "", "made_by": ""}
        for l in m[1].splitlines(): k, _, v = l.partition(":"); a[k.strip()] = v.strip()
        a["id"] = os.path.basename(f)[:-3]; a["prompt"] = m[2].strip(); a.update({k: v for k, v in mine.get(a["id"], {}).items() if k in KEYS}); a["changed"] = a["id"] in mine; t = [x.strip() for x in a["tools"].split(",") if x.strip()]
        out.append({**a, "tools": t, "looks": "look" in t, "writes": "edit" in t, "own": a["made_by"] == "you", "last": own().get("last", {}).get(a["id"])})
    return out
def agent(i): return next((a for a in agents() if a["id"] == i), None)
def flows():
    out, off = [], own().get("off", {})
    for f in sorted(glob.glob(os.path.join(HOME, "flows", "*.json"))):
        d = load(f, None)
        if not d: continue
        d["id"] = os.path.basename(f)[:-5]
        for s in d["steps"]: s["code_name"], s["code"] = s.get("code"), bool(s.get("code")); [s.setdefault(k, v) for k, v in {"agent": None, "needs": [], "each": None, "back_to": None, "rounds": 0, "gives": [], "about": "", "task": ""}.items()]; s["off"] = s["id"] in off.get(d["id"], [])
        d["order"] = {"write_script": 0, "prepare_voice": 1, "build_video": 2, "apply_notes": 3}.get(d["id"], 9); out.append(d); d["likely"] = guess(d); L = [x for x in own().get("costs", {}).get(d["id"], []) if x]; d["range"] = [min(L), max(L)] if L else None
    return sorted(out, key=lambda d: d["order"])
def guess(flow):
    """what a run of this flow is likely to cost, from what its agents cost last time -> dollars, or None before the first run"""
    last = own().get("last", {}); L = [last.get(s["agent"], {}).get("worth") for s in flow["steps"] if s["agent"] and not s["off"]]
    return round(sum(x for x in L if x), 2) if any(L) else None
def wrong(flow, people):
    """what does not fit in a flow: said in plain words, before anything starts"""
    ids = [s["id"] for s in flow["steps"]]; out = []
    for s in flow["steps"]:
        out += [f"'{s['id']}' needs '{n}', which is not there" for n in s["needs"] if n not in ids]
        if not s["code"] and s["agent"] not in people: out.append(f"'{s['id']}' has the agent '{s['agent']}', which is not there")
        a = None if s["code"] else agent(s["agent"])
        if a and (a["model"] not in MODELS or a["effort"] not in ("low", "medium", "high") or not a["prompt"]): out.append(f"the agent '{a['id']}' has a model or effort the app does not know ({a['model']}, {a['effort']}), or no instructions")
        if s["back_to"] and s["back_to"] not in ids: out.append(f"'{s['id']}' sends back to '{s['back_to']}', which is not there")
        out += [f"'{s['id']}' wants '{g}', which nobody can give (there are: {', '.join(Gives.ALL)})" for g in s["gives"] if g not in Gives.ALL]
    done = set()
    while (ready := [s for s in flow["steps"] if s["id"] not in done and all(n in done or n not in ids for n in s["needs"])]): done |= {s["id"] for s in ready}
    if len(done) < len(ids): out.append(f"these wait for each other in a circle: {', '.join(i for i in ids if i not in done)}")
    return out
def write_agent(a):
    """a new agent, or a changed one, written by the app itself so that it lands in the right place and is checked first -> its id"""
    i = re.sub(r"[^a-z0-9_]+", "_", str(a.get("id") or a.get("title") or "").lower()).strip("_")[:40]; tools = [t for t in ([x.strip() for x in a["tools"].split(",")] if isinstance(a.get("tools"), str) else a.get("tools") or []) if t]
    if not i or not str(a.get("prompt") or "").strip() or not a.get("title"): raise ValueError("an agent needs: id, title, about, model, effort, tools (edit, look or none), prompt (what it is told)")
    if a.get("model", "haiku") not in MODELS or a.get("effort", "low") not in ("low", "medium", "high") or any(t not in ("edit", "look") for t in tools): raise ValueError("model is haiku, sonnet, opus or fable; effort is low, medium or high; tools are edit and look")
    f = os.path.join(HOME, "agents", i + ".md"); old = agent(i)
    one = lambda x: " ".join(str(x or "").replace("---", "-").split())[:300]     # one line each: nothing in them may pass for another field
    if old and not old["own"]: raise ValueError(f"'{i}' is one of the app's own agents. Change it on the Crew page, or give yours another id.")
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "w", encoding="utf-8", newline="\n") as h: h.write(f"---\ntitle: {one(a['title'])}\nabout: {one(a.get('about'))}\nmodel: {a.get('model', 'haiku')}\neffort: {a.get('effort', 'low')}\ntools: {', '.join(tools)}\nmade_by: you\n---\n{str(a['prompt']).strip()}\n")
    return i
def write_flow(d):
    """a new flow, or a changed one: only written when everything in it fits -> its id"""
    i = re.sub(r"[^a-z0-9_]+", "_", str(d.get("id") or d.get("name") or "").lower()).strip("_")[:40]; steps = d.get("steps")
    if not i or not isinstance(steps, list) or not steps: raise ValueError("a flow needs: id, name, about, steps (each: id, title, about, agent or code, needs, and if wanted each, gives, back_to, rounds, task)")
    was = load(os.path.join(HOME, "flows", i + ".json"), None)
    if was and was.get("made_by") != "you": raise ValueError(f"'{i}' is one of the app's own flows. Give yours another id (a copy can have the same steps).")
    new = {"name": d.get("name") or i, "about": d.get("about") or "", "needs_from_you": d.get("needs_from_you") or "", "made_by": "you", "steps": steps}; test = json.loads(json.dumps(new)); test["id"] = i
    for s in test["steps"]: s["code_name"], s["code"] = s.get("code"), bool(s.get("code")); [s.setdefault(k, v) for k, v in {"agent": None, "needs": [], "each": None, "back_to": None, "rounds": 0, "gives": [], "about": "", "task": "", "title": s.get("id", "")}.items()]; s["off"] = False
    bad = wrong(test, [x["id"] for x in agents()]) + [f"'{s.get('id')}' has the code '{s['code_name']}', which the app does not have (there are: {', '.join(n[5:] for n in dir(Run) if n.startswith('code_'))})" for s in test["steps"] if s["code"] and not hasattr(Run, "code_" + str(s["code_name"]))]
    if bad: raise ValueError("this flow does not fit yet: " + "; ".join(bad))
    os.makedirs(os.path.join(HOME, "flows"), exist_ok=True)
    with open(os.path.join(HOME, "flows", i + ".json"), "w", encoding="utf-8", newline="\n") as h: json.dump(new, h, ensure_ascii=False, indent=1)
    return i
def drawn(flow):
    """a flow as a few lines of text: who waits for whom"""
    out = []
    for s in flow["steps"]:
        a = agent(s["agent"]) if s["agent"] else None; out.append(f"{' + '.join(s['needs']) or 'start'} -> {s['id']}: {a['title'] + ' (' + a['model'].capitalize() + ')' if a else 'code'}" + (", one for each part" if s["each"] else "") + (f", sends back to {s['back_to']} at most {s['rounds']}x" if s["back_to"] else "") + (" [left out]" if s["off"] else ""))
    return "\n".join(out)
def change(a):
    """a setting the owner changed on the page"""
    with SAVING: _change(a)
def _change(a):
    d, i = own(), a.get("agent")
    if a["do"] == "set":
        new = {k: str(a[k])[:20000] for k in ("title", "about", "model", "effort", "prompt") if isinstance(a.get(k), str) and a[k].strip()}
        if new.get("model", "haiku") not in MODELS or new.get("effort", "low") not in ("low", "medium", "high"): raise ValueError("there is no such model or effort")
        d.setdefault("agents", {}).setdefault(i, {}).update(new)
    elif a["do"] == "reset": d.get("agents", {}).pop(i, None)
    elif a["do"] == "step": L = set(d.setdefault("off", {}).get(a["flow"], [])); (L.add if a.get("off") else L.discard)(a["step"]); d["off"][a["flow"]] = sorted(L)
    keep_own(d)

# ---------- one agent at work ----------
class Worker:
    """a small Claude Code that stays open, so it can be asked again without learning everything anew"""
    def __init__(self, who, a, server, program, heard):
        self.heard, self.worth, self.use, self.last = heard, 0.0, {"new": 0, "read": 0, "out": 0}, ""; tools = ["mcp__editor__" + t for t in a["tools"]]
        mcp = {"mcpServers": {"editor": {"command": sys.executable.replace("pythonw.exe", "python.exe"), "args": [os.path.join(HERE, "tools.py")], "env": {"EDITOR_APP": server[0], "EDITOR_KEY": server[1], "EDITOR_WHO": who, "EDITOR_TOOLS": ",".join(a["tools"])}}} if tools else {}}
        cmd = [program, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--model", a["model"], "--effort", a["effort"], "--system-prompt", a["prompt"] + "\n\nYou work alone and without the owner: never ask, decide. Nobody reads what you write while you work, so write nothing between the steps.",
               "--tools", "", "--mcp-config", json.dumps(mcp), "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence", "--max-turns", "24"]
        if tools: cmd += ["--allowedTools", ",".join(tools)]
        env = environment(); env.update(MCP_TOOL_TIMEOUT="7200000", ENABLE_TOOL_SEARCH="0"); place = os.path.join(APP, "cache", "crew"); os.makedirs(place, exist_ok=True)
        self.p = subprocess.Popen(cmd, cwd=place, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", bufsize=1, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        self.asked = 0; threading.Thread(target=self._errors, daemon=True).start(); threading.Thread(target=self._watch, daemon=True).start()
    def _watch(self):
        """an agent that says nothing for ten minutes is stuck: ended, so its job can be tried again"""
        while self.p.poll() is None:
            time.sleep(5)
            if self.asked and time.time() - self.asked > 600: self.last = "it did not answer for ten minutes"; self.p.kill()
    def _errors(self):
        for l in self.p.stderr:
            if l.strip(): self.last = l.strip()[:300]
    def ask(self, text, pictures=()):
        """-> what it answered at the end. Raises when it could not work"""
        c = [{"type": "text", "text": text}] + [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(b).decode()}} for b in pictures]
        try: self.p.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": c}}, ensure_ascii=False) + "\n"); self.p.stdin.flush()
        except OSError: raise RuntimeError(self.last or "it could not be started")
        self.asked = time.time()
        for l in self.p.stdout:
            self.asked = time.time()
            try: o = json.loads(l)
            except ValueError: continue
            if o.get("type") == "result":
                self.asked = 0
                self.worth = o.get("total_cost_usd") or self.worth; m = list((o.get("modelUsage") or {}).values())
                self.use = {"new": sum(x.get("cacheCreationInputTokens", 0) + x.get("inputTokens", 0) for x in m), "read": sum(x.get("cacheReadInputTokens", 0) for x in m), "out": sum(x.get("outputTokens", 0) for x in m)}
                if o.get("is_error"): raise RuntimeError(str(o.get("result") or o.get("subtype"))[:300])
                return o.get("result") or ""
            self.heard(o)
        raise RuntimeError(self.last or "it stopped")
    def close(self):
        if self.p.poll() is None: self.p.kill()

# ---------- what an agent can be given ----------
def num(x, other):
    """a second a checker named, however it wrote it"""
    try: return float(re.sub(r"[^\d.]", "", str(x))) if not isinstance(x, (int, float)) else float(x)
    except ValueError: return other
def clock(t): return int(t.split(":")[0]) * 60 + int(t.split(":")[1])
class Gives:
    """each one makes a piece of the message for a job; part: None = the whole video"""
    ALL = ("look", "files", "lines", "notes", "shots", "sheet", "measure", "script", "state", "draft", "example", "asked")
    def __init__(self, run): self.r = run
    def span(self, part):
        if part and "a" in part: return part["a"], part["b"]
        L = [l for l in self.r.plan()["say"] if not part or l["id"] in part["lines"]]; return (L[0]["a"] if part and part["n"] > 1 else 0.0, next((l["a"] for l in self.r.plan()["say"] if l["a"] >= L[-1]["b"] - 1e-3), self.r.plan()["total"]) if part else self.r.plan()["total"])
    def look(self, part): return open(os.path.join(HOME, "look.md"), encoding="utf-8").read()
    def files(self, part):
        p = self.r.show.dr.p["resources"]; pics = [k for k, v in p.items() if v.get("type") in ("image", "animation")]; r = p.get("recording", {}).get("regions", {})
        return f"RESOURCES\nPictures: {', '.join(pics)}\nRegions of the recording: {', '.join(k if k.startswith('card_') else f'{k} {v}' for k, v in r.items())}"
    def lines(self, part):
        out = []
        for l in self.r.plan()["say"]:
            if part and l["id"] not in part["lines"]: continue
            plan = self.r.planned(l["id"]); out.append(f"{l['id']} ({l['a']:.1f}-{l['b']:.1f} s, {l['b'] - l['a']:.1f} s long): \"{l['text']}\"" + (f"\n   plan: {plan}" if plan else ""))
        head = "THE LINES" + (f" OF YOUR PART \"{part['title']}\" (part {part['n']} of {len(self.r.parts)}). Your placeholder: {part['todo']}" if part else " OF THE WHOLE VIDEO"); never = self.r.data.get("never")
        return head + "\n" + "\n".join(out) + (f"\nNever shown: {never}" if never else "")
    def notes(self, part):
        """the notes of the game, only around the seconds the plan speaks of; without a plan all of them, shortened"""
        rows = self.r.data.get("notes", []); want = set()
        if part and self.r.data.get("plan"):
            for i in part["lines"]:
                for n in re.findall(r"\d{1,4}(?:\.\d+)?(?:\s*-\s*\d{1,4}(?:\.\d+)?)?", self.r.planned(i)):
                    a, *b = [float(x) for x in re.split(r"\s*-\s*", n)]; b = b[0] if b else a
                    if b - a < 60: want |= set(range(int(a) - 1, int(b) + 2))
            rows = [x for x in rows if x[0] in want]
        return "THE GAME, SECOND BY SECOND (second | place | what the owner does | who is near | what happens)\n" + "\n".join(f"{t} | {place} | {me[:90]} | {near} | {what[:260 if part else 170]}" for t, place, me, near, what in rows)
    def state(self, part): return "THE GAME IN SHORT\n" + self.r.data.get("head", "")[:9000]
    def asked(self, part):
        L = [x for x in self.r.data.get("asked", []) if not part or x["part"] == part["n"]]; return "WHAT THE OWNER ASKED FOR" + (" IN YOUR PART" if part else "") + "\n" + "\n".join(f"- {'at ' + format(x['at'], '.1f') + ' s' if x.get('at') is not None else 'in general'}{' (' + x['about'] + ')' if x.get('about') else ''}: {x['text']}" for x in L)
    def draft(self, part): return "THE SCRIPT AS IT IS NOW\n" + self.r.data.get("draft", "(nothing written yet)")
    def example(self, part): return "A SCRIPT THE OWNER APPROVED BEFORE (for its form and voice, not its story)\n" + self.r.data.get("example", "(none)")[:14000]
    def script(self, part): return "THE APPROVED SCRIPT\n" + self.r.data.get("script", "")
    def shots(self, part):
        a, b = self.span(part); out = []
        for i in self.r.shots():
            if a - 1e-3 <= i["a"] < b - 1e-3:
                said = " ".join(w[0] for l in self.r.plan()["say"] for w in l["words"] if i["a"] - 0.05 <= w[1] < i["b"]); out.append(f"{i['a']:.2f}-{i['b']:.2f} {i['id']} ({i['what']}): {said[:110]}")
        return "THE SHOTS (seconds, name, kind: the words at that time)\n" + "\n".join(out)
    def measure(self, part): return "WHAT THE MACHINE MEASURED\n" + ("\n".join(f"- {x['at']:.1f} s {x['shot']}: {x['problem']}" for x in self.r.data.get("measured", [])) or "nothing wrong")
    def sheet(self, part, only=None):
        """one picture of every shot, side by side -> [JPEG]"""
        if part and part.get("whole"): return []                              # a note about the whole video: the list of shots is enough, eighty pictures are not worth it
        a, b = self.span(part); L = [i for i in self.r.shots() if a - 1e-3 <= i["a"] < b - 1e-3 and (only is None or i["id"] in only)]; return self.r.sheets(L, 28 if not part else 15)

def game(state):
    """the notes of a game: what comes before the seconds, and the seconds as rows"""
    s = open(state, encoding="utf-8").read().replace("\r\n", "\n"); rows = []
    for l in s.split("\n"):
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) >= 8 and re.fullmatch(r"\d+:\d\d", c[0]): rows.append((clock(c[0]), c[2], c[3], c[4], c[7]))
    return s.split("## Second by second")[0], rows

# ---------- a run ----------
class Run:
    def __init__(self, app, flow, given, program, title=""):
        self.app, self.flow, self.given, self.program = app, flow, given, program; self.show = app.show; self.threads = []; self.id = time.strftime("%Y%m%d_%H%M%S"); self.dir = os.path.join(app.show.dir, "crew"); self.path = app.show.path; self.video = app.name(); self.title = title or flow["name"]
        self.state, self.started, self.ended, self.report = "run", time.time(), None, ""; self.data, self.parts, self.answers, self.workers = {}, [], {}, {}; self.guard = threading.RLock(); self.room = threading.Semaphore(AT_ONCE); self.heavy = threading.Lock(); self.sent = 0; self.gives = Gives(self); self.before = app.info.now(); self.percent = None
        self.steps = [s for s in flow["steps"]]; self.jobs = [self.job(s["id"], s, None) for s in self.steps if not s["each"]]; self.keep()
    def job(self, i, s, part):
        a = agent(s["agent"]) if s["agent"] else None
        return {"id": i, "step": s["id"], "title": s["title"] + (f": {part['title']}" if part else ""), "agent": s["agent"], "model": a["model"] if a else None, "state": "wait", "round": 1, "now": "", "started": None, "ended": None, "worth": 0.0, "uses": 0, "steps": [], "report": "", "issues": [], "part": part["n"] if part else None}
    def out(self): return {"id": self.id, "flow": self.flow["id"], "video": self.video, "title": self.title, "state": self.state, "started": self.started, "ended": self.ended, "worth": round(sum(j["worth"] for j in self.jobs), 3), "percent": self.percent, "jobs": self.jobs, "report": self.report}
    def keep(self):
        with self.guard:
            os.makedirs(self.dir, exist_ok=True); f = os.path.join(self.dir, self.id + ".json")
            with open(f + ".new", "w", encoding="utf-8") as h: json.dump(self.out(), h, ensure_ascii=False)
            os.replace(f + ".new", f)
    def tell(self, now=False):
        if now or time.time() - self.sent > 0.35: self.sent = time.time(); self.app.tell({"type": "crew", "run": self.out()})
    # ---------- the video as it is ----------
    def edit(self, calls, who):
        """a change by code: only while the run is on, and only in its own video"""
        if self.state != "run" or self.app.show is not self.show: raise RuntimeError("stopped")
        return self.app.edit(calls, who)
    def plan(self): return self.show.plan
    def planned(self, i): p = self.data.get("plan") or {}; return p.get(i) or p.get(i.rstrip("abcdef"), "")
    def fresh(self): self.show.now()
    def shots(self):
        tr = next(t for t in self.plan()["tracks"] if t["kind"] == "shots"); out = []
        for i in tr["items"]: out.append({"id": i["id"], "a": i["a"], "b": i["b"], "kind": i["kind"], "what": "game" if i["kind"] == "clip" else "scene: " + ", ".join(dict.fromkeys(p["kind"] for p in i.get("parts", []))), "src": i.get("src"), "todo": i["id"].startswith("todo_")})
        return out
    def sheets(self, L, many):
        s, out = self.show, []
        for k in range(0, len(L), many):
            M = L[k:k + many]; w = 240 if len(M) > 12 else 270; cols = min(7 if w == 240 else 6, len(M)); dr = s.dr; T = [i["a"] + (i["b"] - i["a"]) * 0.6 for i in M]; h = round(w * dr.H / dr.W * 0.62); sheet = Image.new("RGB", (cols * w, -(-len(M) // cols) * (h + 34)), (20, 20, 20)); d = ImageDraw.Draw(sheet)
            from media import font
            with s.drawing:
                dr.media.fetch(dr.needs(T))
                for n, (i, t) in enumerate(zip(M, T)):
                    im = dr.frame(t); im = im.crop((0, round(dr.H * 0.1), dr.W, round(dr.H * 0.82))).resize((w, round(w * dr.H * 0.72 / dr.W)), Image.LANCZOS).crop((0, 0, w, h)); x, y = n % cols * w, n // cols * (h + 34); sheet.paste(im, (x, y + 34)); d.text((x + 4, y + 1), f"{t:.1f}", font=font("Arial Bold", 15), fill=(255, 220, 60)); d.text((x + 4, y + 17), i["id"][:30], font=font("Arial", 13), fill=(255, 255, 255))
            f = io.BytesIO(); sheet.save(f, "JPEG", quality=84); out.append(f.getvalue())
        return out
    # ---------- the steps that code does ----------
    def code_setup(self, job): return Setup(self, job).go()
    def code_notes(self, job):
        """each note goes to the part of the video it speaks about; a note without a moment goes to every part it names, else to one builder for the whole"""
        notes = [x for x in self.given.get("notes") or [] if isinstance(x, dict) and str(x.get("text") or "").strip()]
        if not notes: raise RuntimeError("there are no notes to do")
        if not self.shots() or all(i["todo"] for i in self.shots()): raise RuntimeError("this video is not built yet: there is nothing to change")
        say = self.plan()["say"]; groups, cur = [], []
        for l in say:                                                        # parts of about half a minute, cut between lines
            if cur and l["b"] - cur[0]["a"] > 30: groups.append(cur); cur = []
            cur.append(l)
        if cur: groups.append(cur)
        parts = [{"n": n, "title": f"{G[0]['a']:.0f} to {G[-1]['b']:.0f} s", "lines": [l["id"] for l in G], "todo": "none", "a": G[0]["a"] if n > 1 else 0.0, "b": groups[n]["a"] if False else (groups[n][0]["a"] if n < len(groups) else self.plan()["total"])} for n, G in enumerate(groups, 1)]
        whole = {"n": len(parts) + 1, "title": "the whole video", "lines": [l["id"] for l in say], "todo": "none", "a": 0.0, "b": self.plan()["total"], "whole": True}; out = []
        for x in notes:
            at = x.get("at"); at = float(at) if isinstance(at, (int, float)) else None; p = next((p for p in parts if at is not None and p["a"] - 1e-3 <= at < p["b"]), None) or (parts[-1] if at is not None and parts else whole)
            out.append({"at": at, "text": str(x["text"]).strip()[:1500], "about": str(x.get("about") or "")[:300], "part": p["n"]})
        used = {x["part"] for x in out}; self.parts = [p for p in parts + [whole] if p["n"] in used]; self.data["asked"] = out
        return f"{len(out)} note{'s' if len(out) > 1 else ''} for {len(self.parts)} part{'s' if len(self.parts) > 1 else ''} of the video", []
    def code_read_game(self, job):
        """the notes of a game, without a video: for work on the script"""
        g = self.given; rec = str(g.get("recording") or ""); state = str(g.get("state") or (os.path.splitext(rec)[0] + " - state.md" if rec else ""))
        if not os.path.isfile(state): raise RuntimeError(f"the notes of the game are not there: {state or 'no recording was named'}")
        self.data["head"], self.data["notes"] = game(state); folder = str(g.get("folder") or ""); old = g.get("example") or next(iter(sorted((f for f in glob.glob(os.path.join(glob.escape(os.path.dirname(folder.rstrip("/\\"))), "video *", "script", "1 *.md")) if os.path.normcase(os.path.abspath(f)).find(os.path.normcase(os.path.abspath(folder))) < 0), key=os.path.getmtime, reverse=True)), None) if folder else None
        if old and os.path.isfile(old): self.data["example"] = open(old, encoding="utf-8").read()
        return f"{len(self.data['notes'])} seconds of the game read" + (f"; the model is {os.path.basename(os.path.dirname(os.path.dirname(old)))}" if old else "; no earlier script found as a model"), []
    def code_read_script(self, job):
        """the approved script of a video, and as a model the same kind of file from the video before: for work that follows the script"""
        folder = str(self.given.get("folder") or ""); s = next((x for x in self.steps if x["id"] == job["step"]), {}); want = s.get("model_file") or "2*voice*.md"
        f = self.given.get("script") or next(iter(sorted(glob.glob(os.path.join(glob.escape(folder), "script", "1 *.md")), key=os.path.getmtime, reverse=True)), None)
        if not f or not os.path.isfile(f): raise RuntimeError(f"there is no approved script in {folder}/script")
        self.data["script"] = open(f, encoding="utf-8").read(); here = os.path.normcase(os.path.abspath(folder))
        old = self.given.get("example") or next(iter(sorted((x for x in glob.glob(os.path.join(glob.escape(os.path.dirname(folder.rstrip("/\\"))), "video *", "script", want)) if not os.path.normcase(os.path.abspath(x)).startswith(here)), key=os.path.getmtime, reverse=True)), None)
        if old and os.path.isfile(old): self.data["example"] = open(old, encoding="utf-8").read()
        rec = str(self.given.get("recording") or ""); state = str(self.given.get("state") or (os.path.splitext(rec)[0] + " - state.md" if rec else ""))
        if os.path.isfile(state): self.data["head"], self.data["notes"] = game(state)
        return f"Read {os.path.basename(f)}" + (f"; the model is {os.path.basename(old)} of {os.path.basename(os.path.dirname(os.path.dirname(old)))}" if old else "; no earlier file found as a model"), []
    def code_save(self, job):
        """what was written goes into a file of the video's folder (the step names it with "file"); never over a file that is there"""
        s = next(x for x in self.steps if x["id"] == job["step"]); d = self.data.get(s.get("what") or "draft", "").strip(); folder = str(self.given.get("folder") or ""); name = str(s.get("file") or "")
        if not d: raise RuntimeError("nothing was written")
        if not folder or not name or ".." in name or os.path.isabs(name): raise RuntimeError("the flow does not say where to save it (folder, and file in the step)")
        f = os.path.abspath(os.path.join(folder, name))
        if os.path.commonpath([os.path.abspath(folder), f]) != os.path.abspath(folder): raise RuntimeError("the file must lie inside the video's folder")
        os.makedirs(os.path.dirname(f), exist_ok=True); stem, ext = os.path.splitext(f); n = 2
        while os.path.exists(f): f = f"{stem} ({n}){ext}"; n += 1
        with open(f, "x", encoding="utf-8") as h: h.write(d + "\n")
        self.report = (self.report + "\n\n" if self.report else "") + f"Saved: {f}" + (f"\n\n{s['tell']}" if s.get("tell") else ""); return f"Saved as {os.path.basename(f)}. Nothing else was started.", []
    def code_show_script(self, job):
        """the script goes to the owner and nothing else happens: they approve every script themselves"""
        d = self.data.get("draft", "").strip(); folder = str(self.given.get("folder") or "")
        if not d: raise RuntimeError("no script was written")
        where = ""
        if folder:
            os.makedirs(os.path.join(folder, "script"), exist_ok=True); f = os.path.join(folder, "script", "1 - script to approve.md"); n = 2
            while os.path.exists(f): f = os.path.join(folder, "script", f"1 - script to approve ({n}).md"); n += 1
            with open(f, "x", encoding="utf-8") as h: h.write(d + "\n")
            where = f
        self.report = (self.report + "\n\n" if self.report else "") + "THE SCRIPT, for you to approve or correct:\n\n" + d; return f"Saved for your approval{': ' + where if where else ''}. Nothing else was started.", []
    def rewrite(self, s, found):
        """a text goes back to its writer with what the checker found; the answer is the new text"""
        j = next((j for j in self.jobs if j["step"] == s["back_to"]), None)
        if not j: return
        j.update(state="run", round=j["round"] + 1, now="Rewrites", ended=None); j["issues"] = [{"at": None, "text": f"{x['problem']} -> {x.get('fix', '')}", "fixed": False} for x in found]; self.tell(True)
        try: r = self.ask(j, "A checker read it. Correct exactly these and leave the rest word for word. Answer with the whole text again and nothing else.\n" + "\n".join(f"- {x['problem']} What to do: {x.get('fix', 'your choice')}" for x in found)); self.keeps(next(x for x in self.steps if x["id"] == s["back_to"]), r); j["report"] = r; [x.update(fixed=True) for x in j["issues"]]; j["state"] = "done"
        except RuntimeError as e: j["state"] = "failed"; j["report"] = str(e)
        j.update(now="", ended=time.time()); self.tell(True)
    def speeds(self):
        """footage that would crawl or race is set right around its own middle: arithmetic, not taste"""
        calls, r = [], self.show.dr.p["resources"]
        for i in self.shots():
            if i["kind"] != "clip" or not i["src"] or self.rewinds(i["id"]): continue
            a, b = i["src"]; long = i["b"] - i["a"]; v = (b - a) / max(0.01, long)
            if abs(b - a) < 0.06 or 0.5 <= v <= 1.5: continue
            half = long * (0.55 if v < 0.5 else 1.45) / 2; mid = (a + b) / 2; calls.append({"do": "trim", "item": i["id"], "from": round(max(0, mid - half), 2), "to": round(mid + half, 2)})
        done = 0
        for c in calls: done += self.edit([c], "Crew: Measure")[0]       # one by one: a refused one must not hold up the others
        return done
    def code_measure(self, job):
        self.fresh(); again = self.rescue(); mended = self.speeds(); self.fresh(); out = []; L = self.shots(); s = self.show; add = lambda i, p: out.append({"shot": i["id"], "at": round((i["a"] + i["b"]) / 2, 1), "problem": p}); last = None
        for i in L:
            long = i["b"] - i["a"]
            if i["todo"]: add(i, "nothing was built here")
            if long > 4.3: add(i, f"{long:.1f} s without a new picture")
            if long < 0.3: add(i, f"only {long:.2f} s long")
            if i["src"] and i["kind"] == "clip" and abs(i["src"][1] - i["src"][0]) > 0.05 and not self.rewinds(i["id"]):
                v = abs(i["src"][1] - i["src"][0]) / max(0.01, long)
                if v > 1.7 or v < 0.4: add(i, f"the footage runs at {v:.1f} of its real speed")
        with s.drawing:
            T = [i["a"] + (i["b"] - i["a"]) * 0.6 for i in L]; s.dr.media.fetch(s.dr.needs(T))
            for i, t in zip(L, T):
                im = s.dr.frame(t).resize((54, 96)).convert("L").crop((0, 20, 54, 76)); v = list(im.getdata())
                if sum(v) / len(v) < 6: add(i, "almost black")
                if last and sum(abs(a - b) for a, b in zip(v, last)) / len(v) < 2.5: add(i, "looks the same as the shot before")
                last = v
        self.data["measured"] = out; n = len(L); t = self.plan()["total"]; return f"{n} shots in {t:.0f} s (one every {t / max(1, n):.1f} s). " + (f"{again} part(s) had to be built again by a stronger model. " if again else "") + (f"The speed of {mended} was set right. " if mended else "") + (f"{len(out)} things to look at: " + "; ".join(f"{x['at']} s {x['problem']}" for x in out[:8]) if out else "Nothing wrong."), [{"at": x["at"], "text": x["problem"], "fixed": False} for x in out]
    def rewinds(self, i): return any(e.get("type") == "rewind" for e in self.show.dr.it.get(i, {}).get("effects", []))
    # ---------- an agent's step ----------
    def message(self, s, part, extra=""):
        """only what this job needs, each piece once"""
        text, pics = [], []
        for g in s["gives"]:
            x = getattr(self.gives, g)(part)
            if isinstance(x, list): pics += x
            else: text.append(x)
        for n in s["needs"]:                                                 # what the ones before it said
            o = next(x for x in self.steps if x["id"] == n)
            if not o["code"] and n not in ("plan",) and s.get("hears", False):      # a part hears only the one who worked on that part
                L = [f"- {j['title']}: {j['report'][:700]}" for j in self.jobs if j["step"] == n and j["report"] and (not part or j["part"] in (None, part["n"])) and (part or not j["issues"])]; text += [f"WHAT {o['title'].upper()} SAID\n" + "\n".join(L)] if L else []
        idea = self.given.get("idea") if s["id"] in ("write", "plan") else None
        return "\n\n".join(text + ([extra] if extra else []) + ([f"WHAT THE OWNER WANTS THIS TIME: {idea}"] if idea else []) + ["YOUR JOB: " + (s["task"] or "Do your job.")]), pics
    def heard(self, job):
        def f(o):
            if o.get("type") != "assistant": return
            from chat import in_words, short
            for c in o["message"].get("content", []):
                if c.get("type") == "tool_use": w = in_words(c["name"], c.get("input") or {}); job["steps"].append({"text": short(w, 200)}); job["now"] = w[:160]; job["uses"] += 1
                elif c.get("type") == "text" and c["text"].strip(): job["steps"].append({"text": c["text"].strip()[:600], "says": True})
            del job["steps"][:-60]; self.tell()
        return f
    def stronger(self, job):
        """the next better model for a job a cheaper one could not do -> its name, or None at the top"""
        now = job["model"] or "sonnet"; up = {"haiku": "sonnet", "sonnet": "opus"}.get(now)
        if up: w = self.workers.pop(job["id"], None); w and w.close(); job["model"] = up; job["steps"].append({"text": f"{now.capitalize()} could not do it: {up.capitalize()} takes over", "says": True})
        return up
    def holes(self):
        """parts where nothing was built, or one picture stands for very long -> {part number: what is wrong}"""
        out = {}
        for p in self.parts:
            a, b = self.gives.span(p); L = [i for i in self.shots() if a - 1e-3 <= i["a"] < b - 1e-3]; bad = [f"{i['id']} lasts {i['b'] - i['a']:.0f} s ({i['a']:.0f} to {i['b']:.0f} s)" for i in L if i["b"] - i["a"] > 9] + ["nothing was built" for i in L if i["todo"]]
            if bad or len(L) < (b - a) / 6: out[p["n"]] = "; ".join(bad) or f"only {len(L)} pictures for {b - a:.0f} seconds"
        return out
    def rescue(self, step="shots"):
        """a part that is still not built gets a stronger builder, once"""
        T = []
        for n, why in self.holes().items():
            j = next((j for j in self.jobs if j["step"] == step and j["part"] == n), None); s = next((x for x in self.steps if x["id"] == step), None); p = next(p for p in self.parts if p["n"] == n)
            if not j or not s or s["off"] or j.get("rescued") or not self.stronger(j): continue
            def do(j=j, s=s, p=p, why=why):
                with self.room:
                    j.update(state="run", round=j["round"] + 1, now="Builds the part again", ended=None, rescued=True, started=j["started"] or time.time()); self.tell(True); text, pics = self.message(s, p, f"A cheaper builder tried this part and failed: {why}. Look at what is there with one `edit` [{{\"do\":\"show\",\"when\":[{self.gives.span(p)[0]:.1f},{self.gives.span(p)[1]:.1f}]}}], remove what is wrong (your placeholder {p['todo']} too, if it is still there) and build the part properly, all in one `edit`.")
                    try: j["report"] = self.ask(j, text, pics); j["state"] = "done"
                    except RuntimeError as e: j["state"] = "failed"; j["report"] = str(e)
                    j.update(now="", ended=time.time()); self.tell(True)
            T.append(threading.Thread(target=do, daemon=True)); T[-1].start()
        for t in T: t.join()
        self.fresh(); return len(T)
    def ask(self, job, text, pics=()):
        a = {**agent(job["agent"]), "model": job["model"] or agent(job["agent"])["model"]}; w = self.workers.get(job["id"])
        with self.guard:                                                     # never a new process for a run that was stopped
            if job["id"] in getattr(self, "halted", ()) or self.state != "run": raise RuntimeError("stopped")
            if not w: w = self.workers[job["id"]] = Worker(f"Crew {self.id}: {job['title']}", a, (self.app.address, self.app.key), self.program(), self.heard(job))
        before = w.worth
        try: return w.ask(text, pics)
        finally: job["worth"] = round(job["worth"] + w.worth - before, 4); diary.note("crew job", video=self.video, run=self.id, job=job["id"], model=a["model"], worth=round(w.worth - before, 4), tokens=w.use); self.tell(True)
    def issues(self, job, answer):
        """the list of a checker. A wrong form is asked for once more"""
        for k in (1, 2):
            m = re.search(r"\{.*\}", answer, re.S)
            try: d = json.loads(m[0]); return d, [x for x in d.get("issues", []) if isinstance(x, dict) and x.get("problem")]
            except (TypeError, ValueError): answer = self.ask(job, "Answer again with the JSON only, nothing before or after it.") if k == 1 else ""
        return {}, []
    def repair(self, s, found, job):
        """sends mistakes back to the agents that made the parts; they still know their work"""
        by = {}
        for x in found:
            t = num(x.get("at"), 0.0); hit = next((i for i in self.shots() if i["id"] == x.get("shot")), None); t = hit["a"] if hit else t; p = next((p for p in self.parts if self.gives.span(p)[0] - 1e-3 <= t < self.gives.span(p)[1]), self.parts[-1] if self.parts else None); by.setdefault(p["n"] if p else 0, []).append(x)
        if job["part"]: by = {job["part"]: found}                             # a checker of one part sends back to the builder of that part, wherever the second lies
        T = []
        for n, L in by.items():
            j = next((j for j in self.jobs if j["step"] == s["back_to"] and (j["part"] == n or not n)), None)
            if not j or next(x for x in self.steps if x["id"] == s["back_to"])["off"]: continue
            def do(j=j, L=L):
                with self.room:
                    j.update(state="run", round=j["round"] + 1, now="Corrects", ended=None, started=j["started"] or time.time()); j["issues"] = [{"at": x.get("at"), "text": f"{x['problem']} -> {x.get('fix', '')}", "fixed": False} for x in L]; self.tell(True)
                    try:
                        r = self.ask(j, "Your part was looked at. Correct exactly these, in one `edit`, and look at only these afterwards. Leave the rest alone.\n" + "\n".join(f"- {x.get('shot')} at {x.get('at')} s: {x['problem']} What to do: {x.get('fix', 'your choice')}" for x in L)); j["report"] = (j["report"] + "\nAfter the check: " if j["report"] and r else j["report"]) + (r or ""); [x.update(fixed=True) for x in j["issues"]]; j["state"] = "done"
                    except RuntimeError as e: j["state"] = "failed"; j["report"] = str(e)
                    j.update(now="", ended=time.time()); self.tell(True)
            T.append(threading.Thread(target=do, daemon=True)); self.threads.append(T[-1]); T[-1].start()
        for t in T: t.join()
        self.fresh(); return {x.get("shot") for x in found}
    def work(self, job, s):
        part = next((p for p in self.parts if p["n"] == job["part"]), None)
        if s["code"]:
            r, iss = getattr(self, "code_" + s["code_name"])(job); job["report"], job["issues"] = r, iss; return
        self.fresh(); text, pics = self.message(s, part); answer = self.ask(job, text, pics)
        if not s["back_to"]:
            job["report"] = answer; self.answers[job["id"]] = answer; self.keeps(s, answer); m = re.search(r"\{.*\}", answer, re.S)
            try: d = json.loads(m[0]) if m and '"issues"' in answer else None
            except ValueError: d = None
            if isinstance(d, dict) and isinstance(d.get("issues"), list):   # it answered with a list of what is wrong
                L = [x for x in d["issues"] if isinstance(x, dict) and x.get("problem")]; job["issues"] = [{"at": x.get("at"), "text": f"{x['problem']}" + (f" -> {x['fix']}" if x.get("fix") else ""), "fixed": False} for x in L]
                job["report"] = d.get("feedback") or ("Nothing wrong." if not L else f"{len(L)} problem{'s' if len(L) > 1 else ''} found"); self.report = job["report"] + ("\n" + "\n".join(f"- {x.get('at')} s {x.get('shot', '')}: {x['problem']}" for x in L) if L else "")
            return
        for k in range(s["rounds"] + 1):
            d, found = self.issues(job, answer); job["report"] = d.get("feedback") or ("Nothing wrong." if not found else f"{len(found)} things to correct"); job["issues"] = [{"at": x.get("at"), "text": f"{x['problem']} -> {x.get('fix', '')}", "fixed": False} for x in found]; self.tell(True)
            if d.get("feedback"): self.report = d["feedback"]
            if not found or k == s["rounds"] or d.get("verdict") == "ready": break
            job["now"] = "Waits for the corrections"; self.tell(True); self.room.release()      # its place is free while the others work
            words = not (agent(next(x for x in self.steps if x["id"] == s["back_to"])["agent"]) or {}).get("writes")      # a text is rewritten, a video repaired
            try: shots = self.rewrite(s, found) if words else self.repair(s, found, job)
            finally: self.room.acquire()
            for x in job["issues"]: x["fixed"] = True
            if part: break                                                   # a checker of a part does not look twice: the final review sees it all
            job.update(round=job["round"] + 1, now="Looks again"); self.tell(True)
            if words: answer = self.ask(job, "It was rewritten. Same form of answer; only what is still clearly wrong.\n\n" + self.gives.draft(None)); continue
            names = {i["id"] for i in self.shots()}; near = [i["id"] for i in self.shots() if any(abs((i["a"] + i["b"]) / 2 - num(x.get("at"), -9.0)) < 2.2 for x in found)]
            answer = self.ask(job, "These were corrected. Here are the shots around them as they are now. Same form of answer; only what is still clearly wrong.", self.gives.sheet(None, (shots & names) | set(near)))
    def keeps(self, s, answer):
        """what a step makes is kept under a name, so that the next ones can be given it. A plan is kept line by line: each builder gets only its own"""
        what = s.get("makes") or {"plan": "plan", "write": "draft"}.get(s["id"])
        if what == "plan": self.data["plan"] = {m[1]: m[2].strip() for m in re.finditer(r"^[\s*`-]*(line_\w+)[`*]*\s*:\s*(.+)$", answer, re.M)}
        elif what: self.data[what] = answer.strip()
    # ---------- who can start ----------
    def ready(self, job):
        s = next(x for x in self.steps if x["id"] == job["step"])
        for n in s["needs"]:
            L = [j for j in self.jobs if j["step"] == n and (not job["part"] or j["part"] in (None, job["part"]))]      # a part waits only for its own part
            if not L and any(x["id"] == n for x in self.steps): return False
            if any(j["state"] in ("wait", "run") for j in L): return False
        return True
    def go(self):
        try: self._go()
        except Exception as e: print("crew:", repr(e), flush=True); self.state = "failed"; self.report = self.report or f"The crew stopped: {e}"
        finally:
            with self.guard:
                if self.state == "run" and not getattr(self, "finished", False): self.state = "failed"
                for w in list(self.workers.values()): w.close()
            for t in list(self.threads): t.join(20)                          # they notice the closed processes and end
            with self.guard:
                for w in list(self.workers.values()): w.close()
            for j in self.jobs:
                if j["state"] in ("wait", "run"): j.update(state="stopped" if self.state == "stopped" else "skipped", now="")
            self.ended = time.time(); now = self.app.info.now()
            if self.before is not None and now is not None and now >= self.before: self.percent = now - self.before
            done = {}
            for j in self.jobs:
                if j["agent"] and j["ended"]: x = done.setdefault(j["agent"], {"worth": 0.0, "seconds": 0}); x["worth"] = round(x["worth"] + j["worth"], 3); x["seconds"] = round(max(x["seconds"], j["ended"] - j["started"]))
            if self.state == "done" and self.flow["id"] != "task":            # one small job must not pass for the cost of a whole run
                with SAVING: d = own(); d.setdefault("last", {}).update(done); c = d.setdefault("costs", {}).setdefault(self.flow["id"], []); c.append(self.out()["worth"]); del c[:-12]; keep_own(d)
            self.keep(); self.tell(True); diary.note("crew done", video=self.video, run=self.id, state=self.state, worth=self.out()["worth"], percent=self.percent, seconds=round(self.ended - self.started), report=self.report)
    def _go(self):
        started = set()
        while self.state == "run":
            moved = False
            for s in self.steps:                                             # parts are known after the setup
                if s["each"] and self.parts and not any(j["step"] == s["id"] for j in self.jobs): self.jobs = sorted(self.jobs + [self.job(f"{s['id']}/{p['n']}", s, p) for p in self.parts], key=lambda j: [x["id"] for x in self.steps].index(j["step"])); moved = True
            if sum(j["worth"] for j in self.jobs) > ROOM: raise RuntimeError(f"it has cost more than ${ROOM:.0f} worth of tokens, so it was stopped")
            for j in self.jobs:
                if j["id"] in started or j["state"] != "wait" or not self.ready(j): continue
                s = next(x for x in self.steps if x["id"] == j["step"])
                if self.given.get("resume") and j["part"] and (agent(s["agent"]) or {}).get("writes") and not any(i["id"] == f"todo_{j['part']}" for i in self.shots()) and not s["back_to"]: j.update(state="skipped", report="This part was built already."); started.add(j["id"]); self.tell(True); moved = True; continue
                if s["off"] or (s.get("skip_if") and self.data.get(s["skip_if"])): j.update(state="skipped", report="Left out." if s["off"] else "There was a plan already."); started.add(j["id"]); self.tell(True); moved = True; continue
                started.add(j["id"]); t = threading.Thread(target=self.one, args=(j, s), daemon=True); self.threads.append(t); t.start(); moved = True
            if self.parts and any(s["each"] and not any(j["step"] == s["id"] for j in self.jobs) for s in self.steps): continue      # the parts have just become known: their jobs come first
            if all(j["state"] not in ("wait", "run") for j in self.jobs) and (self.parts or not any(s["each"] for s in self.steps) or any(j["state"] == "failed" for j in self.jobs)): break
            if not moved and not any(j["state"] == "run" or (j["state"] == "wait" and j["id"] in started) for j in self.jobs):       # nothing works and nothing can start: what it waits for was left out or never came
                for j in self.jobs:
                    if j["state"] == "wait": j.update(state="skipped", report="Could not start: what it needs was left out or did not get done.")
                self.report = self.report or "The crew could not go on: a step it needs was left out."; break
            if any(j["state"] == "failed" and next(x for x in self.steps if x["id"] == j["step"])["code"] for j in self.jobs): raise RuntimeError(next(j["report"] for j in self.jobs if j["state"] == "failed"))
            time.sleep(0.4)
        for t in list(self.threads): t.join()
        if self.state == "run": self.state = "done" if any(j["state"] == "done" for j in self.jobs) else "failed"; self.finished = True
    def one(self, j, s):
        with self.room:
            if self.state != "run": return
            j.update(state="run", started=time.time(), now="Starts"); self.tell(True)
            for k in (1, 2, 3):
                try: self.work(j, s); j["state"] = "done"; break
                except Exception as e:
                    if self.state != "run" or j["id"] in getattr(self, "halted", ()): j["state"] = "stopped"; break
                    print("crew job", j["id"], repr(e), flush=True); w = self.workers.pop(j["id"], None); w and w.close()
                    if s["code"] or (k == 2 and not self.stronger(j)) or k == 3: j.update(state="failed", report=f"It did not work: {e}"); break
            j.update(now="", ended=time.time()); self.keep(); self.tell(True)
            if not any(x["back_to"] == s["id"] for x in self.steps): w = self.workers.pop(j["id"], None); w and w.close()      # only those that may get work back stay open
    def stop(self, job=None):
        if job: self.halted = {*getattr(self, "halted", ()), job}; w = self.workers.pop(job, None); w and w.close(); return
        with self.guard:
            self.state = "stopped"
            for w in list(self.workers.values()): w.close()
    def running(self): return self.state == "run"

class Task(Run):
    """one agent of the crew with one job the owner gave it"""
    def __init__(self, app, who, task, program):
        a = agent(who)
        if not a: raise ValueError(f"there is no agent '{who}' in the crew. There are: {', '.join(x['id'] for x in agents())}")
        s = {"id": "task", "title": a["title"], "agent": who, "needs": [], "each": None, "back_to": None, "rounds": 0, "gives": ["look", "files", "shots", "lines"] if a["writes"] else ["shots", "lines"] if a["looks"] else ["lines", "shots", "sheet"], "task": task + "\n(The whole video is built already: there is no placeholder. Change only what this job asks for.)", "code": False, "code_name": None, "off": False, "about": ""}
        super().__init__(app, {"id": "task", "name": a["title"], "steps": [s]}, {"agent": who, "task": task}, program, a["title"]); self.jobs[0]["task"] = task[:2000]
        m = re.search(r"(\d+:\d\d|\d+(?:\.\d+)?)\s*(?:s\b|sec\b|seconds?\b)?\s*(?:to|-|–|until)\s*(\d+:\d\d|\d+(?:\.\d+)?)\s*(s\b|sec\b|seconds?\b)?", task); sec = lambda x: clock(x) if ":" in x else float(x)
        if m and (m[3] or ":" in m[1] + m[2]) and sec(m[1]) < sec(m[2]) <= self.plan()["total"] + 5:      # only real times: "60 to 90 seconds", "1:00 to 1:30"      # "check 60 to 90 seconds": only that stretch is given to it
            x, y = sec(m[1]), sec(m[2]); L = [l["id"] for l in self.plan()["say"] if l["b"] > x and l["a"] < y]
            if L: self.parts = [{"n": 1, "title": f"{x:.0f} to {y:.0f} s", "lines": L, "todo": "none", "a": x, "b": y}]; self.jobs[0]["part"] = 1

# ---------- laying out a new video from the files ----------
class Setup:
    """everything between "the voice is done" and "now the pictures": no thinking needed, so no model"""
    def __init__(self, run, job): self.r, self.job = run, job
    def say(self, t): self.job["now"] = t; self.job["steps"].append({"text": t}); self.r.tell(True)
    def edit(self, calls):
        ok, a = self.r.edit(calls, "Crew: Lay it out")
        if not ok: raise RuntimeError(a[:600])
        return a
    def go(self):
        r, g = self.r, self.r.given; folder = str(g.get("folder") or ""); pick = lambda *pats: next((f for p in pats for f in sorted(glob.glob(os.path.join(glob.escape(folder), p)))), None)
        read = lambda f: open(f, encoding="utf-8").read().replace("\r\n", "\n") if f else ""
        voice = read(pick("script/2*voice*.md", "*voice*.md")); plan = "" if g.get("plan") == "new" else read(g.get("plan") or pick("script/3*edit*.md", "*editor*.md")); r.data["script"] = read(pick("script/1 *.md", "script/1*.md"))
        state = str(g.get("state") or ""); rec = str(g.get("recording") or "")
        if rec and not state: state = os.path.splitext(rec)[0] + " - state.md"
        blocks = [(int(m[1]), m[2].strip(), m[3]) for m in re.finditer(r"^## (\d+)\s*(.*?)\n(.*?)(?=^## |\Z)", voice, re.M | re.S)]; field = lambda b, k: (re.search(rf"^{k}:\s*(.+)$", b, re.M) or [0, ""])[1].strip(); takes = {}
        for n, _, _ in blocks:
            f = pick(f"voice/line{n:02d}.wav", f"voice/line_{n:02d}.wav", f"voice/take_{n:02d}.wav")
            if f: takes[n] = f.replace("\\", "/")
        if not blocks or len(takes) < len(blocks): raise RuntimeError(f"the voice is not complete: {len(takes)} of {len(blocks)} takes found in {folder}/voice" if blocks else f"no voice file (2 - voice.md) found in {folder}/script")
        if not os.path.exists(rec) or not os.path.exists(state): raise RuntimeError(f"the recording or its notes are not there: {rec}, {state}")
        # the notes of the game and the plan, cut into rows
        r.data["head"], r.data["notes"] = game(state)
        if plan: r.data["plan"] = {f"line_{int(m[1]):02d}": m[2].strip() for m in re.finditer(r"^\|\s*(\d+)[^|]*\|\s*(.+?)\s*\|\s*$", plan, re.M)}; m = re.search(r"^Never shown:\s*(.+)$", plan, re.M); r.data["never"] = m[1] if m else ""
        title = g.get("title") or (re.search(r"^Title card.*?\"(.+?)\"", plan, re.M) or [0, r.plan()["title"]])[1]
        have = {t["id"]: t["items"] for t in r.app.show.dr.p["tracks"]}
        built = any(not i["id"].startswith("todo_") for i in have["picture"]); left = any(i["id"].startswith("todo_") for i in have["picture"])
        if built and left: g["resume"] = True                                # a build that was stopped: it goes on with the parts that are still missing
        elif built and not g.get("resume"): raise RuntimeError("this video is built already. For changes use the flow apply_notes, or start a new video for a new build")
        names = [(f"line_{n:02d}", h or "part") for n, h, _ in blocks]
        if not have["voice"]: self.lay(blocks, takes, field, rec, state, title, g.get("music") or pick("audio/*146*.wav", "audio/*.wav", "audio/*.mp3"), pick)
        return self.divide(names, plan)
    def empty(self, n, words, start): return {"do": "add", "to": "picture", "kind": "scene", "id": f"todo_{n}", "style": "made_up", "made_up": True, "start": start, "background": {"glow": [30, 34, 44], "strength": 0.3}, "parts": [{"id": f"todo_{n}_text", "kind": "text", "style": "heading", "text": words, "size": 52, "place": {"x": 540, "y": 560}}]}
    def take(self, n, file, words, pick):
        """one voice take. If the machine does not hear it well in one piece, the pieces it was cut into are used -> ids"""
        i = f"take_{n:02d}"
        try: self.edit([{"do": "bring_in", "id": i, "file": file, "type": "voice", "text": words}]); return [i]
        except RuntimeError as e:
            whole = re.findall(r"[^.!?]+[.!?]+", words); bits = [f for f in (pick(f"voice/line{n:02d}{c}.wav") for c in "abcdef") if f]
            if 1 < len(bits) < len(whole):                                  # fewer pieces than sentences: the split that fits their lengths best
                import wave, itertools
                long = [w.getnframes() / w.getframerate() for w in map(wave.open, bits)]; size = lambda L: len("".join(L)); best = None
                for cuts in itertools.combinations(range(1, len(whole)), len(bits) - 1):
                    G = [whole[a:b] for a, b in zip((0, *cuts), (*cuts, len(whole)))]; off = sum(abs(size(g) / size(whole) - t / sum(long)) for g, t in zip(G, long)); best = min(best or (9, G), (off, G))
                whole = ["".join(g) for g in best[1]]
            if len(bits) != len(whole) or not bits: raise RuntimeError(f"the take of line {n} was not understood: {e}")
            self.edit([{"do": "bring_in", "id": i + c, "file": f.replace("\\", "/"), "type": "voice", "text": w.strip()} for c, f, w in zip("abcdef", bits, whole)]); return [i + c for c in "abcdef"[:len(bits)]]
    def lay(self, blocks, takes, field, rec, state, title, music, pick):
        self.say("Brings in the looks and the recording")
        rows = {f"chat_{n}": [358, 10 + 148 * (n - 1), 1346, 140 + 148 * (n - 1)] for n in range(1, 6)} | {f"my_chat_{n}": [476, 10 + 148 * (n - 1), 1462, 140 + 148 * (n - 1)] for n in range(2, 6)} | {"role_screen": [380, 100, 1540, 900], "my_role": [400, 130, 1530, 1010], "banner": [0, 100, 1914, 1078], "dead_screen": [160, 60, 1760, 1010], "grid": [170, 60, 1760, 900]} | {f"card_{r}{c}": [192 + 524 * (c - 1), 203 + 137 * (r - 1), 692 + 524 * (c - 1), 323 + 137 * (r - 1)] for r in range(1, 6) for c in range(1, 4)}
        self.edit([{"do": "set", "items": "video", "title": title}, {"do": "take_over", "from": "example/i_solved_it"}, {"do": "bring_in", "id": "recording", "file": rec.replace("\\", "/"), "type": "footage", "private": True, "analysis": state.replace("\\", "/"), "regions": rows}])
        ids = {}
        for k in range(0, len(blocks), 8):
            self.say(f"Measures the voice: {min(k + 8, len(blocks))} of {len(blocks)} lines"); part = [(n, takes[n], field(b, "Say") or (re.search(r"\"(.+?)\"", h) or [0, h])[1]) for n, h, b in blocks[k:k + 8]]
            try: self.edit([{"do": "bring_in", "id": f"take_{n:02d}", "file": f, "type": "voice", "text": w} for n, f, w in part]); ids.update({n: [f"take_{n:02d}"] for n, _, _ in part})
            except RuntimeError: ids.update({n: self.take(n, f, w, pick) for n, f, w in part})
        self.say("Lays out the voice, the music and the title"); calls, last, gap = [], None, 0.1
        for n, h, b in blocks:
            style = "said_louder" if re.search(r"shout|dang|reaction", h, re.I) else "telling"
            for k, t in enumerate(ids[n]): i = f"line_{n:02d}{t[7:]}"; calls.append({"do": "add", "to": "voice", "kind": "voice", "id": i, "style": style, "resource": t, "start": f"{last}.end + {gap if not k else 0.12}" if last else 0}); last = i
            try: gap = float(field(b, "Gap") or 0.1)
            except ValueError: gap = 0.1
        if music: self.edit([{"do": "bring_in", "id": "crew_music", "file": music.replace("\\", "/"), "type": "music"}]); calls.append({"do": "add", "to": "music", "kind": "music", "id": "music_1", "start": 0, "resource": "crew_music", "source": {"from": 0}, "loudness": "voice - 14.3", "fade_in": 0.5, "fade_out": 1.2})
        hook = [f"line_{n:02d}" for n, h, _ in blocks if h.lower().startswith("hook")] or ["line_01"]; calls.append({"do": "add", "to": "over_frame", "kind": "text", "id": "title", "style": "title_card", "text": title, "start": 0, "end": f"{hook[-1]}.end", "place": {"x": 540, "y": 288}}); calls.append({"do": "end", "at": f"{last}.end + 1.8"})
        calls.append(self.empty(1, "The crew builds this part", 0)); self.edit(calls)
    def divide(self, names, plan):
        """the parts of the story: about half a minute each, cut where the voice file begins a new one"""
        r = self.r; r.fresh(); say = {l["id"]: l for l in r.plan()["say"]}; names = [(i, next((h for m, h in names if i.startswith(m)), "part")) for i in say]; groups, cur = [], []
        for k, (i, h) in enumerate(names):
            long = say[i]["b"] - say[cur[0][0]]["a"] if cur else 0
            if cur and ((h != cur[-1][1] and long > 15) or long > 30): groups.append(cur); cur = []
            cur.append((i, h))
        if cur: groups[-1].extend(cur) if groups and say[cur[-1][0]]["b"] - say[cur[0][0]]["a"] < 9 else groups.append(cur)
        r.parts = [{"n": n, "title": " and ".join(list(dict.fromkeys(h for _, h in G))[:2]), "lines": [i for i, _ in G], "todo": f"todo_{n}"} for n, G in enumerate(groups, 1)]
        there = {i["id"] for i in r.shots()}
        bare = [p for p in r.parts[1:] if p["todo"] not in there and not any(r.gives.span(p)[0] - 1e-3 <= i["a"] < r.gives.span(p)[1] - 1e-3 for i in r.shots() if not i["todo"])]      # parts with nothing in them yet, also after a stop
        if bare: self.edit([self.empty(p["n"], "The crew builds this part", f"{p['lines'][0]}.start") for p in bare])
        r.fresh(); return f"{len(say)} lines, {r.plan()['total']:.0f} s, {len(r.parts)} parts: " + ", ".join(p["title"] for p in r.parts) + ("" if plan else ". No plan yet: the director makes one"), []
