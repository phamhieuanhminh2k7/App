# The crew: several cheap agents that build a video together. Who needs whose work is fixed in a flow (crew/flows/*.json), what each
# agent is told in crew/agents/*.md. The app itself runs the flow: no model is paid for handing work around. Each agent is a small
# Claude Code of its own that gets only what its job needs, so it stays cheap. What needs no thinking is done by code here.
import os, io, re, sys, glob, json, math, time, uuid, shutil, base64, difflib, threading, subprocess, hashlib
from PIL import Image, ImageDraw, ImageFont
from claude_info import environment
import diary, places, credits as C
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); HOME = os.path.join(APP, "crew"); OWN = os.path.join(places.STATE, "crew_own.json")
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
    """the crew's agents (crew/agents/*.md): today those of the footage analysis. A skill's agents live in its own file (engine/skills.py)"""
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
        d = load(f, None) if isinstance(f, str) else f
        if not d: continue
        d["id"] = os.path.basename(f)[:-5] if isinstance(f, str) else d["id"]
        for s in d["steps"]: s["code_name"], s["code"] = s.get("code"), bool(s.get("code")); [s.setdefault(k, v) for k, v in {"agent": None, "needs": [], "each": None, "back_to": None, "rounds": 0, "gives": [], "about": "", "task": ""}.items()]; s["off"] = s["id"] in off.get(d["id"], [])
        d["order"] = {"analyze": -1, "write_script": 0, "prepare_voice": 1, "build_video": 2, "apply_notes": 3}.get(d["id"], 9); out.append(d); d["likely"] = guess(d); L = [x for x in own().get("costs", {}).get(d["id"], []) if x]; d["range"] = [min(L), max(L)] if L else None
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
ALONE = "\n\nYou work alone and without the owner: never ask, decide. Nobody reads what you write while you work, so write nothing between the steps."
LEAN = "\n\nYou have no tools. Answer with only what the message asks for, no preamble and no closing remarks."
class Worker:
    """a small Claude Code that stays open, so it can be asked again without learning everything anew"""
    def __init__(self, who, a, server, program, heard):
        self.told_who, self.told_model, self.told_effort, self.told_system = who, a["model"], a["effort"], a["prompt"]      # for the record (engine/record.py)
        self.heard, self.worth, self.use, self.last = heard, 0.0, {"new": 0, "read": 0, "out": 0}, ""; self.settled, self.parts, self.part, self.split, self.whole = (0.0, dict(self.use)), {}, None, {}, {}; tools = ["mcp__editor__" + t for t in a["tools"]]
        lean, cache = bool(a.get("lean")), bool(a.get("cache"))              # lean: one question, one text back, no tools (engine/flow_work.py)
        mcp = {"mcpServers": {"editor": {"command": sys.executable.replace("pythonw.exe", "python.exe"), "args": [os.path.join(HERE, "tools.py")], "env": {"EDITOR_APP": server[0], "EDITOR_KEY": server[1], "EDITOR_WHO": who, "EDITOR_TOOLS": ",".join(a["tools"])}}} if tools else {}}
        cmd = [program, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--include-partial-messages", "--model", a["model"], "--effort", a["effort"], *self.told_as(a["prompt"] + ((LEAN if a.get("bare") else "") if lean else ALONE)),
               "--tools", "", "--mcp-config", json.dumps(mcp), "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence", "--max-turns", str(a.get("turns") or 24)]
        if tools and not a.get("hands"): cmd += ["--allowedTools", ",".join(tools)]
        self.hands, self.session, self.end = a.get("hands"), None, None
        if self.hands:                                                          # an agent with all its tools, in its own folder; it may go on in a talk it had (engine/hands.py)
            import hands as H
            mcp["mcpServers"]["editor"]["env"]["HANDS"] = json.dumps({k: self.hands[k] for k in ("project", "video", "folder") if k in self.hands}, ensure_ascii=False); mcp["mcpServers"]["editor"]["env"]["HANDS_SPENT"] = ""; said = self.told_as(a["prompt"]); said[0] = "--append" + said[0][1:]
            cmd = [program, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--include-partial-messages", "--model", a["model"], "--effort", a["effort"], *said, "--mcp-config", json.dumps(mcp), "--strict-mcp-config", *H.flags(a["tools"]), *(["--resume", self.hands["talk"]] if self.hands.get("talk") else [])]
        env = environment(); env.update(MCP_TOOL_TIMEOUT="7200000", ENABLE_TOOL_SEARCH="0", CLAUDE_CODE_DISABLE_AUTO_MEMORY="1")
        if self.hands: env.update(H.env(a["model"], self.hands.get("helpers")), HANDS=mcp["mcpServers"]["editor"]["env"]["HANDS"], HANDS_SPENT=os.path.join(self.hands["folder"], H.SPENT))      # its own program, run by itself, may call the app's tools too; the step pays (hands.paid)
        if a.get("few") and not cache: env["DISABLE_PROMPT_CACHING"] = "1"                  # asked once or twice (engine/flow_work.py): keeping its text to be read again costs double and is hardly read. Measured 25 December: 231 of the final reviewer's 252 credits were that
        if lean:                                                               # no project files, no side traffic, no thinking on Haiku, nothing written down to be read again (writing costs double)
            env.update(CLAUDE_CODE_DISABLE_CLAUDE_MDS="1", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1")
            if not cache: env["DISABLE_PROMPT_CACHING"] = "1"             # a crew of three or more that shares a long system part keeps it (engine/flow_work.py SHARED_PAYS)
            if "haiku" in a["model"] and not a.get("think") or a.get("still"): env["MAX_THINKING_TOKENS"] = "0"      # still: a stronger model that shall not think either
        place = os.path.join(places.STATE, "crew"); os.makedirs(place, exist_ok=True)
        self.p = subprocess.Popen(cmd, cwd=self.hands["folder"] if self.hands else place, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", bufsize=1, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        self.stuck = None
        if self.hands:
            self.end = H.tied(self.p)
            if self.end: import hangs; self.stuck = hangs.Watch(self.end.job, self.p.pid, self.hands["folder"])
        self.asked = 0; threading.Thread(target=self._errors, daemon=True).start(); threading.Thread(target=self._watch, daemon=True).start()
    def told_as(self, text):
        """the system part, as the command takes it: a long one goes by a file (Windows: a command line has an end)"""
        if len(text) < 20000: return ["--system-prompt", text]
        d = os.path.join(places.STATE, "crew"); os.makedirs(d, exist_ok=True); f = os.path.join(d, f"system {hashlib.sha1(text.encode('utf-8')).hexdigest()[:12]}.txt")
        if not os.path.isfile(f):
            import safe; safe.write_text(f, text)
        return ["--system-prompt-file", f]
    def _watch(self):
        """an agent that says nothing for ten minutes is stuck: ended, so its job can be tried again. One that runs programs may be silent as long as the longest of them"""
        most = 600
        if self.hands: import hands as H; most = H.LONGEST + 900
        longest, k = most, 0
        while self.p.poll() is None:
            time.sleep(5); k += 1
            if self.stuck:                                                     # the app ends what hangs (engine/hangs.py)
                import hangs; most = longest if self.stuck.busy() else hangs.SILENT
                try: L = self.stuck.look() if k % 2 == 0 else []
                except Exception as e: L = []; print("hangs:", repr(e), flush=True)
                for n, c in L: diary.note("hang ended", who=self.told_who, program=n, command=c)
            if self.asked and time.time() - self.asked > most: self.last = f"it did not answer for {most // 60} minutes"; self.close()
    def _errors(self):
        for l in self.p.stderr:
            if l.strip(): self.last = l.strip()[:300]
    def ask(self, text, pictures=()):
        """-> what it answered at the end, and one line in the record (engine/record.py). Raises when it could not work"""
        import record
        t0, before, pictures = time.time(), (self.worth, dict(self.use)), list(pictures); got, bad = "", ""
        try: got = self._ask(text, pictures); return got
        except BaseException as e: bad = repr(e)[:300]; raise
        finally: record.call(self, text, pictures, got, bad, t0, before)
    def _ask(self, text, pictures=()):
        c = [{"type": "text", "text": text}] + [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(b).decode()}} for b in pictures]
        try: self.p.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": c}}, ensure_ascii=False) + "\n"); self.p.stdin.flush()
        except OSError: raise RuntimeError(self.last or "it could not be started")
        self.asked = time.time()
        for l in self.p.stdout:
            self.asked = time.time()
            try: o = json.loads(l)
            except ValueError: continue
            if o.get("type") == "system" and o.get("subtype") == "init": self.session = o.get("session_id")
            if self.stuck and o.get("type") != "stream_event": self.stuck.heard(o)
            if o.get("type") == "result":
                self.asked = 0; self.thought = (((o.get("usage") or {}).get("output_tokens_details") or {}).get("thinking_tokens"))      # of what it wrote, how much was thinking
                self.worth = o.get("total_cost_usd") or self.worth; m = list((o.get("modelUsage") or {}).values())
                if m: self.use = {"new": sum(x.get("cacheCreationInputTokens", 0) + x.get("inputTokens", 0) for x in m), "read": sum(x.get("cacheReadInputTokens", 0) for x in m), "out": sum(x.get("outputTokens", 0) for x in m)}
                self.whole = {k: x["costUSD"] for k, x in (o.get("modelUsage") or {}).items() if x.get("costUSD")} or self.split; self.split = dict(self.whole)      # what each model cost: an agent may have helpers on another one
                self.settled, self.parts, self.part = (self.worth, dict(self.use)), {}, None
                if o.get("is_error"): raise RuntimeError(str(o.get("result") or o.get("subtype"))[:300])
                return o.get("result") or ""
            self.count(o)
            if o.get("type") != "stream_event": import record; record.heard(self, o); self.heard(o)
        self.reckon(); raise RuntimeError(self.last or "it stopped")
    def count(self, o):
        """what the answer has used so far, message by message: the sum of Claude Code comes only with its end, and an agent that is stopped never gets there. The end puts the exact sum in its place"""
        e = o.get("event") or {}; m = e.get("message") if e.get("type") == "message_start" else o.get("message") if o.get("type") == "assistant" else None
        if m and m.get("id"): self.part = self.parts.setdefault(m["id"], {"model": m.get("model") or "", "use": {}, "letters": 0, "whole": False})
        p = self.part
        if not p: return
        if e.get("type") == "content_block_delta": p["letters"] += sum(len((e.get("delta") or {}).get(k) or "") for k in ("text", "partial_json", "thinking")); return      # priced with the next message
        for k, v in ((m or e).get("usage") or {}).items():
            if isinstance(v, (int, float)): p["use"][k] = max(p["use"].get(k, 0), v)
        if e.get("type") == "message_delta": p["whole"] = True
        if m and not e and not p["whole"]: p["letters"] = max(p["letters"], len(json.dumps(m.get("content") or "", ensure_ascii=False)))
        self.reckon()
    def reckon(self):
        dollars, use = self.settled[0], dict(self.settled[1]); split = dict(self.whole)
        for p in self.parts.values():
            u = p["use"]; out = u.get("output_tokens", 0) if p["whole"] else max(u.get("output_tokens", 0), p["letters"] // 4)      # while it writes only its letters are known
            one = diary.worth({p["model"]: {"inputTokens": u.get("input_tokens", 0), "cacheCreationInputTokens": u.get("cache_creation_input_tokens", 0), "cacheReadInputTokens": u.get("cache_read_input_tokens", 0), "outputTokens": out}}, one=True); dollars += one; split[p["model"]] = split.get(p["model"], 0) + one
            use["new"] += u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0); use["read"] += u.get("cache_read_input_tokens", 0); use["out"] += out
        self.worth, self.use, self.split = dollars, use, split
    def close(self):
        if self.p.poll() is None: self.p.kill()
        if self.end: self.end()                                                 # and whatever it had started

# ---------- what an agent can be given ----------
def num(x, other):
    """a second a checker named, however it wrote it"""
    if isinstance(x, (int, float)): return float(x)
    m = re.search(r"(\d+):(\d\d)(?::(\d\d))?(\.\d+)?", str(x))                 # 1:05 is 65 s, 0:01:05 too
    if m: return (int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) if m[3] else int(m[1]) * 60 + int(m[2])) + float(m[4] or 0)
    try: return float(re.sub(r"[^\d.]", "", str(x)))
    except ValueError: return other
def clock(t): return int(t.split(":")[0]) * 60 + int(t.split(":")[1])
class Gives:
    """each one makes a piece of the message for a job; part: None = the whole video"""
    ALL = ("look", "files", "lines", "notes", "shots", "sheet", "measure", "script", "state", "draft", "example", "asked", "rules", "map", "part", "frames", "play", "events", "placed", "moments", "players", "changed")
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
        L = [x for x in self.r.data.get("asked", []) if not part or x["part"] == part["n"]]; out = []
        for x in L:
            out.append(f"- {'at ' + format(x['at'], '.1f') + ' s' if x.get('at') is not None else 'in general'}{' (' + x['about'] + ')' if x.get('about') else ''}: {x['text']}")
            c = x.get("cut")
            if c: out.append(f"  THE CUT IT SPEAKS OF (found by code): at {c['at']:.2f} s the shot {c['shot']} starts (before it: {c['before']}). An effect on a cut is short: about 0.3 s from {c['shot']}.start (\"start\":\"{c['shot']}.start\",\"length\":0.3 in {c['shot']}'s effects), or the enter of {c['shot']}; never the whole shot.")
            if x.get("screen"): out.append(f"  ON SCREEN AT {x['at']:.1f} s (found by code, nearest first): " + "; ".join(f"{s['id']} ({s['kind']}{' shot' if s['shot'] else ''} on {s['on'] or s['track']}" + (f', "{s["text"]}"' if s.get("text") else "") + (", caption-like" if s["caption"] else "") + ("" if s["shows"] else ", just before or after") + ")" for s in x["screen"]))
            if x.get("means"): out.append(f"  THIS NOTE MEANS: {x['means']}. Change that item (or, if the note asks so, the one that starts at the cut); a change to any other item is wrong.")
        return "WHAT THE OWNER ASKED FOR" + (" IN YOUR PART" if part else "") + "\n" + "\n".join(out)
    def changed(self, part):
        C = self.r.changed(); bad = self.r.astray(part)
        return "WHAT CHANGED SINCE THE NOTES CAME (found by code: before -> now)\n" + ("\n".join(f"- {i}: " + "; ".join(f"{k} {json.dumps(a, ensure_ascii=False)[:90]} -> {json.dumps(b, ensure_ascii=False)[:90]}" for k, a, b in d) for i, d in sorted(C.items())) or "nothing") + ("\nWHAT CODE FOUND WRONG ALREADY (these are issues; add them to yours)\n" + "\n".join(f"- {x['problem']}" for x in bad) if bad else "")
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
    def rules(self, part): return open(os.path.join(HOME, "game.md"), encoding="utf-8").read()
    def map(self, part): return open(os.path.join(HOME, "skeld.md"), encoding="utf-8").read(), self.r.game.maps()
    def part(self, part): return self.r.game.about(part)
    def frames(self, part): return self.r.game.frames(part)
    def play(self, part): return self.r.game.frames(part, True)
    def events(self, part): return self.r.game.lines("watched", "THE WATCHER'S LINES", part)
    def placed(self, part): return self.r.game.lines("placed", "THE PLACE FOLLOWER'S LINES", part)
    def moments(self, part): return self.r.game.moments()
    def players(self, part): return self.r.game.players()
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
        self.app, self.flow, self.given, self.program = app, flow, given, program; self.show = app.show; self.threads = []; self.id = time.strftime("%Y%m%d_%H%M%S"); self.dir = os.path.join(app.show.dir, "crew") if app.show else os.path.join(places.STATE, "crew", "runs"); self.path = app.show.path if app.show else None; self.game = Game(self); self.video = app.name(); self.title = title or flow["name"]
        self.state, self.started, self.ended, self.report = "run", time.time(), None, ""; self.data, self.parts, self.answers, self.workers = {}, [], {}, {}; self.guard = threading.RLock(); self.room = threading.Semaphore(AT_ONCE); self.heavy = threading.Lock(); self.sent = 0; self.procs = set(); self.busy = True; self.gives = Gives(self); self.before = app.info.now(); self.percent = None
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
    def fresh(self): self.flow.get("video", True) is not False and self.show.now()      # an analysis has no video of its own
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
    def code_prepare(self, job): return self.game.prepare(job)
    def code_game_state(self, job): return self.game.finish(job)
    def code_notes(self, job):
        """each note goes to the part of the video it speaks about; a note without a moment goes to every part it names, else to one builder for the whole.
        Code also says what is on screen at the second of each note, which item "this caption" or "the last cut" means, and keeps the video as it was, so the checker can see what changed"""
        notes = [x for x in self.given.get("notes") or [] if isinstance(x, dict) and str(x.get("text") or "").strip()]
        if not notes: raise RuntimeError("there are no notes to do")
        if not self.shots() or all(i["todo"] for i in self.shots()): raise RuntimeError("this video is not built yet: there is nothing to change")
        say = self.plan()["say"]; total = self.plan()["total"]; groups, cur = [], []
        for l in say:                                                        # parts of about half a minute, cut between lines
            if cur and l["b"] - cur[0]["a"] > 30: groups.append(cur); cur = []
            cur.append(l)
        if cur: groups.append(cur)
        parts = [{"n": n, "title": f"{G[0]['a']:.0f} to {G[-1]['b']:.0f} s", "lines": [l["id"] for l in G], "todo": "none", "a": G[0]["a"] if n > 1 else 0.0, "b": groups[n][0]["a"] if n < len(groups) else total} for n, G in enumerate(groups, 1)]
        if not say:                                                          # a video without a voice: parts of about half a minute, cut where a shot begins
            cuts = [0.0]
            for i in self.shots():
                if i["a"] - cuts[-1] > 30: cuts.append(i["a"])
            parts = [{"n": n, "title": f"{a:.0f} to {b:.0f} s", "lines": [], "todo": "none", "a": a, "b": b} for n, (a, b) in enumerate(zip(cuts, cuts[1:] + [total]), 1)]
        whole = {"n": len(parts) + 1, "title": "the whole video", "lines": [l["id"] for l in say], "todo": "none", "a": 0.0, "b": total, "whole": True}; out = []
        L = items_of(self.show.dr.proj); self.data["before"] = {i["id"]: copied(i["it"]) for i in L}
        for x in notes:
            at = x.get("at"); at = float(at) if isinstance(at, (int, float)) and not isinstance(at, bool) else None; text = str(x["text"]).strip()[:1500]; cut = the_cut(text, L, at)
            if cut and at is None: at = cut["a"]
            p = next((p for p in parts if at is not None and p["a"] - 1e-3 <= at < p["b"]), None) or (parts[-1] if at is not None and parts else whole)
            screen = on_screen(L, at) if at is not None else []; means = meant(text, screen, cut)
            out.append({"at": at, "text": text, "about": str(x.get("about") or "")[:300], "part": p["n"], "screen": screen, "means": means, "cut": cut and {"at": cut["a"], "shot": cut["id"], "before": cut.get("before")}})
        used = {x["part"] for x in out}; self.parts = [p for p in parts + [whole] if p["n"] in used]; self.data["asked"] = out
        return f"{len(out)} note{'s' if len(out) > 1 else ''} for {len(self.parts)} part{'s' if len(self.parts) > 1 else ''} of the video" + "".join(f"; at {x['at']:.1f} s it means {x['means']}" for x in out if x["means"] and x["at"] is not None), []
    def changed(self):
        """what changed since the notes were sorted, item by item -> {id: [(key, before, now)]}; a new item has before None, a removed one now None"""
        was = self.data.get("before") or {}; self.fresh(); now = {i["id"]: copied(i["it"]) for i in items_of(self.show.dr.proj)}; out = {}
        for i in set(was) | set(now):
            a, b = was.get(i), now.get(i)
            if a == b: continue
            if a is None or b is None: out[i] = [("the item", "-" if a is None else "there", "there" if b is not None else "removed")]; continue
            out[i] = [(k, a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k) and k != "parts"]
            if not out[i]: del out[i]
        return out
    def now_items(self): self.fresh(); return items_of(self.show.dr.proj)
    def astray(self, part):
        """what code sees wrong in the changes for the notes of a part: another item changed than the ones on screen at the note's second, a note's item left as it was, an effect "on a cut" that lasts the whole shot -> issues"""
        N = [x for x in self.data.get("asked", []) if not part or x["part"] == part["n"]]; C = self.changed(); out = []
        if not C: return [{"at": x["at"], "shot": x["means"], "problem": f"the note \"{x['text']}\" was not done: nothing in the video changed", "fix": f"Do it on {x['means'] or 'the item it names'}."} for x in N]
        ok = {i for x in N for i in [s["id"] for s in x["screen"]] + [x["means"], (x["cut"] or {}).get("shot"), (x["cut"] or {}).get("before")] if i}
        if all(x["at"] is not None for x in N):
            for i, d in C.items():
                if i not in ok and not any(d0[0] == "the item" for d0 in d): out.append({"at": N[0]["at"], "shot": i, "problem": f"{i} was changed ({'; '.join(k for k, _, _ in d)}), but it is not on screen at the second of any note", "fix": f"Put {i} back as it was ({{\"do\":\"set\",\"items\":\"{i}\",{', '.join(f'{json.dumps(k)}:{json.dumps(a)}' for k, a, _ in d)}}}) and change the item the note means instead."})
        for x in N:
            if x["means"] and x["means"] not in C and not any(s["id"] in C for s in x["screen"]): out.append({"at": x["at"], "shot": x["means"], "problem": f"the note \"{x['text']}\" was meant for {x['means']}, and it is unchanged", "fix": f"Change {x['means']} as the note says."})
            c = x["cut"]; mine = {i for i in [x["means"], (c or {}).get("shot"), (c or {}).get("before")] if i} or {s["id"] for s in x["screen"] if s["shows"]}; V = names()
            if x["at"] is not None and mine:                                  # a note that names an effect: is it really there, on the item the note means
                L = [i for i in self.now_items() if i["id"] in mine]
                for n in asked(x["text"])[0]:
                    if not kept(V[n], x["at"] - 0.5, x["at"] + 0.5, L): out.append({"at": x["at"], "shot": x["means"], "problem": f"the note \"{x['text']}\" asks for {n}, and code finds no {n} on {', '.join(sorted(mine))}", "fix": f"Use exactly this call: {V[n]['call'].replace('<shot>', (c or {}).get('shot') or x['means'] or '<shot>')}" + (", with \"length\":0.3" if c else "") + ". The app has this effect."})
            if c:
                cut_at = c["at"]
                for i in (c["shot"], c.get("before")):
                    d = dict((k, (a, b)) for k, a, b in C.get(i, []))
                    if "effects" not in d: continue
                    new = [e for e in (d["effects"][1] or []) if e not in (d["effects"][0] or [])]
                    if any(("length" not in e and "end" not in e) or e.get("length", 0) > 0.8 for e in new): out.append({"at": cut_at, "shot": i, "problem": f"the effect for \"{x['text']}\" lasts the whole shot {i}, not the moment of the cut at {cut_at:.2f} s", "fix": f"Make it short: \"start\":\"{c['shot']}.start\",\"length\":0.3 on {c['shot']} (keep its other effects)."})
        return out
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
    def rewrite(self, s, found, job):
        """a text goes back to its writer (of the same part) with what the checker found; the answer is the new text"""
        j = next((j for j in self.jobs if j["step"] == s["back_to"] and j["part"] in (None, job["part"])), None)
        if not j: return
        j.update(state="run", round=j["round"] + 1, now="Rewrites", ended=None); j["issues"] = [{"at": None, "text": f"{x['problem']} -> {x.get('fix', '')}", "fixed": False} for x in found]; self.tell(True)
        try: r = self.ask(j, "A checker read it. Correct exactly these and leave the rest word for word. Answer with the whole text again and nothing else.\n" + "\n".join(f"- {x['problem']} What to do: {x.get('fix', 'your choice')}" for x in found)); self.keeps(next(x for x in self.steps if x["id"] == s["back_to"]), r, j["part"]); j["report"] = r; [x.update(fixed=True) for x in j["issues"]]; j["state"] = "done"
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
            if isinstance(x, tuple): text.append(x[0]); pics += x[1]
            elif isinstance(x, list): pics += x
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
            job["report"] = answer; self.answers[job["id"]] = answer; self.keeps(s, answer, job["part"]); m = re.search(r"\{.*\}", answer, re.S)
            try: d = json.loads(m[0]) if m and '"issues"' in answer else None
            except ValueError: d = None
            if isinstance(d, dict) and isinstance(d.get("issues"), list):   # it answered with a list of what is wrong
                L = [x for x in d["issues"] if isinstance(x, dict) and x.get("problem")]; job["issues"] = [{"at": x.get("at"), "text": f"{x['problem']}" + (f" -> {x['fix']}" if x.get("fix") else ""), "fixed": False} for x in L]
                job["report"] = d.get("feedback") or ("Nothing wrong." if not L else f"{len(L)} problem{'s' if len(L) > 1 else ''} found"); self.report = job["report"] + ("\n" + "\n".join(f"- {x.get('at')} s {x.get('shot', '')}: {x['problem']}" for x in L) if L else "")
            return
        for k in range(s["rounds"] + 1):
            d, found = self.issues(job, answer)
            if "changed" in s["gives"] and k == 0: seen = {(x.get("shot"), x["problem"][:40]) for x in found}; found = [x for x in self.astray(part) if (x.get("shot"), x["problem"][:40]) not in seen] + found      # what code sees is never left to the eyes of a cheap checker
            job["report"] = d.get("feedback") or ("Nothing wrong." if not found else f"{len(found)} things to correct"); job["issues"] = [{"at": x.get("at"), "text": f"{x['problem']} -> {x.get('fix', '')}", "fixed": False} for x in found]; self.tell(True)
            if d.get("feedback"): self.report = d["feedback"]
            if not found or k == s["rounds"] or d.get("verdict") == "ready": break
            job["now"] = "Waits for the corrections"; self.tell(True); self.room.release()      # its place is free while the others work
            words = not (agent(next(x for x in self.steps if x["id"] == s["back_to"])["agent"]) or {}).get("writes")      # a text is rewritten, a video repaired
            try: shots = self.rewrite(s, found, job) if words else self.repair(s, found, job)
            finally: self.room.acquire()
            for x in job["issues"]: x["fixed"] = True
            if part and "changed" in s["gives"]:                             # after the correction: what code still sees goes into the report
                rest = self.astray(part)
                if rest: self.report = (self.report + "\n" if self.report else "") + "STILL WRONG (found by code): " + "; ".join(x["problem"] for x in rest)
            if part: break                                                   # a checker of a part does not look twice: the final review sees it all
            job.update(round=job["round"] + 1, now="Looks again"); self.tell(True)
            if words: answer = self.ask(job, "It was rewritten. Same form of answer; only what is still clearly wrong.\n\n" + self.gives.draft(None)); continue
            names = {i["id"] for i in self.shots()}; near = [i["id"] for i in self.shots() if any(abs((i["a"] + i["b"]) / 2 - num(x.get("at"), -9.0)) < 2.2 for x in found)]
            answer = self.ask(job, "These were corrected. Here are the shots around them as they are now. Same form of answer; only what is still clearly wrong.", self.gives.sheet(None, (shots & names) | set(near)))
    def keeps(self, s, answer, part=None):
        """what a step makes is kept under a name, so that the next ones can be given it. A plan is kept line by line: each builder gets only its own; what is made for a part is kept for that part"""
        what = s.get("makes") or {"plan": "plan", "write": "draft"}.get(s["id"])
        if what and part: self.data[f"{what}/{part}"] = answer.strip(); return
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
            self.keep(); self.tell(True); diary.note("crew done", video=self.video, run=self.id, state=self.state, worth=self.out()["worth"], percent=self.percent, seconds=round(self.ended - self.started), report=self.report); self.busy = False
    def _go(self):
        started = set()
        while self.state == "run":
            moved = False
            for s in self.steps:                                             # parts are known after the setup
                if s["each"] and self.parts and not any(j["step"] == s["id"] for j in self.jobs): self.jobs = sorted(self.jobs + [self.job(f"{s['id']}/{p['n']}", s, p) for p in self.parts], key=lambda j: [x["id"] for x in self.steps].index(j["step"])); moved = True
            if sum(j["worth"] for j in self.jobs) > ROOM: raise RuntimeError(f"it has cost more than {C.show(C.credits(ROOM))}, so it was stopped")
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
        for t in list(self.threads): t.join(600 if self.state == "run" else 30)      # a stopped run: its tools were killed, its threads end at once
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
            self.release()
    def release(self):
        """an agent that may get work back is closed as soon as the checkers that could send it work are done: about 300 MB each"""
        with self.guard:
            for i in list(self.workers):
                j = next((x for x in self.jobs if x["id"] == i), None)
                if not j or j["state"] in ("wait", "run"): continue
                C = [c for c in self.jobs if next(x for x in self.steps if x["id"] == c["step"])["back_to"] == j["step"] and (c["part"] in (None, j["part"]) or not j["part"])]
                if all(c["state"] not in ("wait", "run") for c in C): self.workers.pop(i).close()
    def stop(self, job=None):
        if job: self.halted = {*getattr(self, "halted", ()), job}; w = self.workers.pop(job, None); w and w.close(); return
        with self.guard:
            self.state = "stopped"
            for w in list(self.workers.values()): w.close()
            for p in list(self.procs): kill(p)
    def running(self): return self.state == "run" or self.busy or any(t.is_alive() for t in self.threads)      # a stopped run counts until its threads have ended: no second run on the same folder meanwhile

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
        if not have["voice"]: self.lay(blocks, takes, field, rec, state, title, None if g.get("music") == "none" else (g.get("music") or pick("audio/*146*.wav", "audio/*.wav", "audio/*.mp3")), pick)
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

# ---------- an Among Us recording made ready for the agents (flow analyze): all that needs no eyes is code ----------
GAME = r"D:\Claude\Among us (2)"; NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0); MARK = "made by the crew.json"
def kill(p):
    """a tool and all it started (room_labels.py starts ffmpeg and PowerShell)"""
    if p.poll() is None:
        if os.name == "nt": subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True, creationflags=NO_WINDOW)
        else: p.kill()
def hms(s): s = int(s); return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"
def at(l): m = re.match(r"\s*(\d+):(\d\d):(\d\d)", l or ""); return int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) if m else None
def tag(l): m = re.match(r"\s*\d+:\d\d:\d\d\S*\s+([A-Z]+)", l or ""); return m[1] if m else None
def clean(t, n=None):
    """an agent's lines without fences, every time as HH:MM:SS (some write 01:55, 0:01:55, 00:01:55.5, or 01:55:00 in a game shorter than an hour)"""
    late = lambda l: re.sub(r"^(\d\d):(\d\d):\d\d(?:(\s*-\s*)(\d\d):(\d\d):\d\d)?", lambda m: f"00:{m[1]}:{m[2]}" + (f"-00:{m[4]}:{m[5]}" if m[4] else ""), l) if n and (at(l) or 0) >= n + 5 and int(l[:2]) < 60 else l
    T = r"(\d{1,2}):(\d\d)(?::(\d\d))?(?:[.,]\d+)?"; one = lambda h, m, s: f"{int(h):02d}:{m}:{s}" if s else f"00:{int(h):02d}:{m}"
    fix = lambda l: late(re.sub(rf"^{T}(?:(\s*-\s*){T})?(?![\d:])", lambda m: one(*m.group(1, 2, 3)) + (f"-{one(*m.group(5, 6, 7))}" if m[4] else ""), l))
    return "\n".join(fix(l.strip()) for l in str(t or "").replace("\r\n", "\n").split("\n") if l.strip() and not l.strip().startswith("```"))
def known(rec):
    s = os.stat(rec); return {"recording": os.path.normcase(os.path.abspath(rec)), "size": s.st_size, "mtime": int(s.st_mtime)}
def who_made(rec, work):
    """the work folder may be new, empty, or one this flow made for the same recording -> (its marker, or {}), None; or None, why not"""
    work = str(work or "").strip()
    if not re.match(r"^([A-Za-z]:[\\/]|\\\\)", work): return None, "The work folder must be given as a full path, like D:\\Games\\work\\my game."
    if re.search(r"[\[\]%]", work): return None, "The work folder's path must not contain [ ] or %: the tools cannot read such a folder. Give it a name without them."
    w, r = os.path.normcase(os.path.abspath(work)), os.path.normcase(os.path.abspath(rec))
    if r.startswith(w.rstrip("\\/") + os.sep): return None, "The work folder must not be the recording's folder or a folder above it: give the crew a new folder of its own."
    if not os.path.exists(w): return {}, None
    if not os.path.isdir(w): return None, "The work folder is a file, not a folder."
    names = os.listdir(w)
    if any(x.upper().startswith("GAME") or x.upper() == "CLAUDE.MD" or x.lower() == ".claude" for x in names): return None, "This looks like one of the owner's own folders, so the crew will not work in it. Give it a new, empty folder."
    if not names: return {}, None
    if MARK not in names: return None, "The work folder holds files the crew did not make. Give it a new, empty folder (it is made if it is not there)."
    try: m = json.load(open(os.path.join(w, MARK), encoding="utf-8")); assert isinstance(m, dict) and isinstance(m.get("made"), list)
    except Exception: return None, f"The crew's note in the work folder ({MARK}) cannot be read. Give it a new, empty folder."
    if os.path.isfile(rec) and any(m.get(k) != v for k, v in known(rec).items()): return None, f"This work folder holds the analysis of another recording ({os.path.basename(str(m.get('recording')))}). Give this one a new, empty folder."
    return m, None
IN_MEETING = re.compile(r"Who Is The|Voting Results|was (?:not )?An Imp|Imp\w+ remain|No one was ejected|verdict is in|has spoken|\b\d{1,3}/100\b|\bSend\b|SKIP VOTE", re.I)
SURE_MEETING = re.compile(r"Who Is The|Voting Results|was (?:not )?An Imp|Imp\w+ remain|No one was ejected|verdict is in", re.I)
def screen_meetings(tsv, n):
    """the meetings as the screens show them (screens.tsv: one line per second, the text read on the whole frame) -> [{a, b, votes}], or [] when the screens were not read.
    A meeting: seconds whose screen is the meeting's (its title, the open chat, the results, the ejection text), at most 14 s apart, with at least one sure screen.
    It starts at the banner (the unreadable seconds just before) and ends a few seconds after its last screen."""
    try: T = {int(f.split(".")[0]) - 1: t for f, _, t in (l.rstrip("\n").partition("\t") for l in open(tsv, encoding="utf-8-sig")) if f.split(".")[0].isdigit()}
    except OSError: return []
    play = min((s for s, t in T.items() if "TASKS" in t.upper()), default=None)          # the task bar: the game has begun (the lobby's chat is not a meeting)
    if play is None: return []
    hits = sorted(s for s, t in T.items() if s > play and IN_MEETING.search(t)); groups = []
    for s in hits:
        if groups and s - groups[-1][-1] <= 20: groups[-1].append(s)
        else: groups.append([s])
    out = []
    for g in groups:
        if not any(SURE_MEETING.search(T[s]) for s in g): continue            # only a chat box: a ghost reading the chat during play
        blank = [s for s in range(max(play, g[0] - 8), g[0]) if not T.get(s, "").strip()]
        out.append({"a": max(0, min(blank) if blank else g[0] - 5), "b": min(n, g[-1] + 3), "votes": next((s for s in g if re.search(r"Voting Results", T[s], re.I)), None)})
    return out

class Game:
    """the recording's frames, sounds, room names and meetings, all in the work folder the flow was given; the owner's tools are run where they are. In that folder only what the crew made itself is ever deleted or written over: its list is kept in MARK"""
    PRODUCTS = {"frames": ["frames"], "rooms": ["room_strips", "room_strips.tsv", "rooms.tsv"], "timer": ["timer_strips", "timer.tsv"], "screens": ["screens.tsv"], "sounds": ["watch"]}
    def __init__(self, run): self.r = run; g = run.given; self.rec = os.path.abspath(str(g.get("recording") or "")); self.raw = str(g.get("work") or ""); self.work = os.path.abspath(self.raw) if self.raw else ""; self.mark = None
    def call(self, what, cmd, limit, raw=False):
        """a tool the crew can stop: killed at Stop, or when it takes longer than limit seconds"""
        with self.r.guard:
            if self.r.state != "run": raise RuntimeError("stopped")
            p = subprocess.Popen(list(cmd), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=NO_WINDOW, **({} if raw else {"text": True, "encoding": "utf-8", "errors": "replace"})); self.r.procs.add(p)
        try: out, err = p.communicate(timeout=limit)
        except subprocess.TimeoutExpired: kill(p); p.communicate(); raise RuntimeError(f"{what} took more than {round(limit / 60)} minutes, so it was stopped")
        finally: self.r.procs.discard(p)
        if self.r.state != "run": raise RuntimeError("stopped")
        if p.returncode: raise RuntimeError(f"{what} did not work: {(err or out or '')[-400:] if not raw else ''}".strip())
        return out
    def tool(self, what, *cmd): return self.call(what, cmd, getattr(self, "limit", 600))
    def keep_mark(self):
        with open(os.path.join(self.work, MARK + ".new"), "w", encoding="utf-8") as h: json.dump(self.mark, h, ensure_ascii=False, indent=1)
        os.replace(os.path.join(self.work, MARK + ".new"), os.path.join(self.work, MARK))
    def mine(self, rel):
        """a path in the work folder the crew may write: new, or made by the crew before -> the full path"""
        rel = rel.replace("\\", "/"); f = os.path.join(self.work, rel)
        if os.path.exists(f) and rel not in self.mark["made"]: raise RuntimeError(f"\"{rel}\" in the work folder was not made by the crew, so it is left alone and the analysis stops. Move it away, or give the crew a new folder.")
        if rel not in self.mark["made"]: self.mark["made"].append(rel); self.keep_mark()
        return f
    def forget(self, rels):
        """deletes what the crew made, by its own list"""
        for rel in rels:
            if rel not in self.mark["made"]: continue
            f = os.path.join(self.work, rel)
            if os.path.isdir(f): shutil.rmtree(f)
            elif os.path.isfile(f): os.remove(f)
            self.mark["made"].remove(rel)
        self.keep_mark()
    def frame(self, s): return os.path.join(self.work, "frames", f"{int(min(max(s, 0), self.r.data['game']['seconds'] - 1)) + 1:04d}.jpg")
    def grab(self, t, w=480):
        try: raw = self.call("taking a frame", ["ffmpeg", "-v", "error", "-ss", f"{max(0, t):.2f}", "-i", self.rec, "-frames:v", "1", "-vf", f"scale={w}:-2", "-f", "image2pipe", "-vcodec", "mjpeg", "pipe:"], 60, True)
        except RuntimeError:
            if self.r.state != "run": raise
            raw = b""
        return Image.open(io.BytesIO(raw)).convert("RGB") if raw else Image.new("RGB", (w, w * 9 // 16))
    def grid(self, items, cols, w):
        """frames side by side, each with its time in yellow -> JPEG"""
        ims = [(t, (im if isinstance(im, Image.Image) else Image.open(im).convert("RGB"))) for t, im in items if isinstance(im, Image.Image) or os.path.isfile(im)]
        if not ims: return None
        ims = [(t, im.resize((w, round(w * im.height / im.width)))) for t, im in ims]; h = ims[0][1].height; page = Image.new("RGB", (cols * w, -(-len(ims) // cols) * h), (20, 20, 20)); d = ImageDraw.Draw(page); f = ImageFont.truetype("arialbd.ttf", 20 if w < 700 else 26)
        for k, (t, im) in enumerate(ims):
            x, y = k % cols * w, k // cols * h; page.paste(im, (x, y)); label = hms(t) + (".5" if t % 1 else ""); d.rectangle([x, y, x + int(d.textlength(label, font=f)) + 10, y + f.size + 8], fill=(0, 0, 0)); d.text((x + 5, y + 3), label, fill=(255, 230, 0), font=f)
        if page.width > 1568: page = page.resize((1568, round(1568 * page.height / page.width)), Image.LANCZOS)
        b = io.BytesIO(); page.save(b, "JPEG", quality=82); return b.getvalue()
    def prepare(self, job):
        say = lambda t: (job.update(now=t), job["steps"].append({"text": t}), self.r.tell(True))
        rec, work, py, tools = self.rec, self.work, sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(GAME, "tools")
        if not os.path.isfile(rec): raise RuntimeError(f"the recording is not there: {rec}")
        if not work: raise RuntimeError("the flow needs a work folder for the pictures and the notes (work)")
        m, why = who_made(rec, self.raw)
        if why: raise RuntimeError(why)
        os.makedirs(work, exist_ok=True); self.mark = {**known(rec), "finished": False, "ready": [k for k in m.get("ready", []) if k in self.PRODUCTS], "made": [str(x) for x in m.get("made", [])]}; self.keep_mark()
        keep = {x for k in self.mark["ready"] for x in self.PRODUCTS[k]}; self.forget([x for x in list(self.mark["made"]) if x.split("/")[0] not in keep and " - state" not in x])      # a stopped run's half-made pieces and the last notes go; finished pieces are used again
        self.limit = 60; n = int(float(self.tool("measuring the recording", "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", rec).strip())); self.limit = 600 + 3 * n      # an hour of game may take long to read
        def make(k, words, do):
            if k in self.mark["ready"]: return
            say(words); [self.mine(x) for x in self.PRODUCTS[k]]; do(); self.mark["ready"].append(k); self.keep_mark()
        def timer_strips():
            d = self.mine("timer_strips"); os.makedirs(d, exist_ok=True)
            for k, f in enumerate(sorted(glob.glob(os.path.join(work, "frames", "*.jpg")))):
                if k % 50 == 0 and self.r.state != "run": raise RuntimeError("stopped")
                im = Image.open(f); W, H = im.size; im.crop((round(W * .646), round(H * .837), round(W * .9375), round(H * .911))).resize((560, 80)).save(os.path.join(d, os.path.basename(f)[:-4] + ".png"))
            self.tool("reading the meeting timer", "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(tools, "ocr_folder.ps1"), d, timer)
        def screens():
            """every second's whole screen read by the Windows text reader: a meeting is found by its own screens, also in a lobby that shows no countdown and when the game's sounds are not heard"""
            import tempfile
            d = tempfile.mkdtemp(prefix="crew_screens_")
            try:
                for k, f in enumerate(sorted(glob.glob(os.path.join(work, "frames", "*.jpg")))):
                    if k % 50 == 0 and self.r.state != "run": raise RuntimeError("stopped")
                    Image.open(f).convert("L").save(os.path.join(d, os.path.basename(f)[:-4] + ".png"))
                self.tool("reading the screens", "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(tools, "ocr_folder.ps1"), d, os.path.join(work, "screens.tsv"))
            finally: shutil.rmtree(d, ignore_errors=True)
        timer = os.path.join(work, "timer.tsv")
        make("frames", "Takes one frame a second", lambda: (os.makedirs(os.path.join(work, "frames"), exist_ok=True), self.tool("taking the frames", "ffmpeg", "-v", "error", "-y", "-i", rec, "-vf", "fps=1,scale=960:-2", "-q:v", "3", os.path.join(work, "frames", "%04d.jpg"))))
        make("rooms", "Reads the room names", lambda: self.tool("reading the room names", py, "-I", os.path.join(tools, "room_labels.py"), rec, work))
        make("timer", "Reads the meeting timer", timer_strips)          # the meeting's own timer: "Voting Begins In", "Voting Ends In", "Proceeding In"
        make("screens", "Reads the meeting screens", screens)
        make("sounds", "Listens for the game's sounds (about two minutes)", lambda: self.tool("finding the game's sounds", py, "-I", os.path.join(tools, "watch_game.py"), rec, os.path.join(work, "watch"), GAME))
        say("Finds the meetings and cuts the game into parts")
        sounds = [(e["t"], e["event"]) for e in json.load(open(os.path.join(work, "watch", "events.json"), encoding="utf-8"))["events"]]
        rooms = {int(c[0]): c[1] for c in (l.rstrip("\n").split("\t") for l in list(open(os.path.join(work, "rooms.tsv"), encoding="utf-8"))[1:]) if len(c) > 1 and c[1] and c[0].isdigit()}
        if len(rooms) < 10: raise RuntimeError("the game printed almost no Skeld room names: another map, or the label moved. Only The Skeld is learnt")
        clue, M = [], []
        for l in open(timer, encoding="utf-8-sig"):
            f, _, t = l.rstrip("\n").partition("\t"); m = re.search(r"(Begins|Ends|Proceeding)\s*In\W*([0-9IlOo]{1,2})\s*[sS5]", t)
            if m: clue.append((int(f.split(".")[0]) - 1, m[1], int(m[2].translate(str.maketrans("IlOo", "1100")))))
        for c in clue:
            if M and c[0] - M[-1]["last"][0] < 25: M[-1]["last"] = c; M[-1]["all"].append(c)
            else: M.append({"first": c, "last": c, "all": [c]})
        meets = []
        for m in M:
            (t0, k0, _), (t1, k1, v1) = m["first"], m["last"]; a = t0 - {"Begins": 7, "Ends": 25, "Proceeding": 50}[k0]
            s = [x for x, e in sounds if e in ("body reported", "emergency meeting") and a - 8 <= x <= a + 3]; a = int(s[0]) if s else a
            meets.append({"a": max(0, a), "b": min(n, t1 + v1 + {"Begins": 35, "Ends": 5, "Proceeding": 0}[k1] + 9), "votes": next((t for t, k, _ in m["all"] if k == "Proceeding"), None)})
        seen = screen_meetings(os.path.join(work, "screens.tsv"), n)
        if seen:                                                            # the meeting screens themselves are the truth; the timer and the sounds only sharpen them
            for m in seen:
                s = [x for x, e in sounds if e in ("body reported", "emergency meeting") and m["a"] - 6 <= x <= m["a"] + 4]; m["a"] = int(s[0]) if s else m["a"]
                m["votes"] = m["votes"] if m["votes"] is not None else next((t["votes"] for t in meets if t["votes"] is not None and m["a"] <= t["votes"] <= m["b"]), None)
            meets = seen
        else:
            for x, e in sounds:                                             # a meeting whose timer stayed hidden (the chat over it)
                if e in ("body reported", "emergency meeting") and x > 20 and not any(m["a"] - 8 <= x <= m["b"] for m in meets): meets.append({"a": int(x), "b": min(n, int(x) + 70), "votes": None})
        meets.sort(key=lambda m: m["a"])
        for k in range(len(meets) - 1, 0, -1):
            if meets[k]["a"] <= meets[k - 1]["b"]: meets[k - 1]["b"] = max(meets[k - 1]["b"], meets[k]["b"]); del meets[k]
        if meets and meets[-1]["b"] > n - 15: meets[-1]["b"] = n             # the end screen follows the last meeting
        free = [s for s in range(n) if all(s <= m["a"] - 6 or s >= m["b"] + 6 for m in meets)]; cuts = [0]      # cut only while he walks, never inside a meeting
        while n - cuts[-1] > 150:
            a = cuts[-1]; L = [s for s in free if a + 60 <= s <= a + 150] or [s for s in free if s > a + 60 and n - s > 30]
            if not L: break
            cuts.append(min(L, key=lambda s: abs(s - a - 110)))
        cuts.append(n); self.r.parts = [{"n": k + 1, "title": f"{hms(a)[3:]} to {hms(b)[3:]}", "a": a, "b": b, "lines": [], "todo": "none"} for k, (a, b) in enumerate(zip(cuts, cuts[1:]))]
        self.r.data["game"] = {"seconds": n, "meetings": meets, "sounds": sounds, "rooms": rooms}
        json.dump({"seconds": n, "meetings": meets, "sounds": sounds, "parts": self.r.parts}, open(self.mine("crew plan.json"), "w", encoding="utf-8"), indent=1)
        return f"{n} s of game; {len(meets)} meetings ({', '.join(hms(m['a'])[3:] + '-' + hms(m['b'])[3:] for m in meets)}); {len(sounds)} game sounds; room names in {len(rooms)} seconds; {len(self.r.parts)} parts: " + ", ".join(p["title"] for p in self.r.parts), []
    def said(self, what, n): return clean(self.r.data.get(f"{what}/{n}"), self.r.data.get("game", {}).get("seconds"))
    def meets(self, a, b): return [m for m in self.r.data["game"]["meetings"] if m["a"] < b and m["b"] > a]
    def about(self, part):
        g = self.r.data["game"]; a, b = (part["a"], part["b"]) if part else (0, g["seconds"]); P = self.r.parts
        head = f"YOUR PART: {part['n']} of {len(P)}, from {hms(a)} to {hms(b - 1)}." + (" You have the start of the game: write the lobby and the role screen." if part["n"] == 1 else "") + (" You have the end of the game: write the end screen." if part["n"] == len(P) else "") if part else f"THE WHOLE GAME: {hms(0)} to {hms(b - 1)}, cut into {len(P)} parts: " + ", ".join(f"{p['n']}: {hms(p['a'])}-{hms(p['b'] - 1)}" for p in P)
        M = "; ".join(f"{hms(m['a'])} to {hms(m['b'] - 1)}" + (f" (votes shown at {hms(m['votes'])})" if m["votes"] else "") for m in self.meets(a, b)) or "none"
        S = "; ".join(f"{hms(t)} {e}" for t, e in g["sounds"] if a <= t < b) or "none"; out, cur = [], None
        for s in range(a, b):
            v = g["rooms"].get(s) or g["rooms"].get(str(s))
            if cur and v == cur[2] and s == cur[1] + 1: cur[1] = s; continue
            if cur: out.append(cur)
            cur = [s, s, v] if v else None
        if cur: out.append(cur)
        R = "; ".join(f"{hms(x)[3:]}" + (f"-{hms(y)[3:]}" if y > x else "") + f" {v}" for x, y, v in out) or "none"
        return f"{head}\nMEETINGS (found by code from the meeting timer, a few seconds off; from the banner to the end of the ejection screen): {M}\nGAME SOUNDS FOUND: {S}" + (f"\nROOM NAMES THE GAME PRINTED (minute:second: room): {R}" if part else "")
    def frames(self, part, play=False):
        """the pictures of a part: play one frame a second, 9 to a picture (4 and large for those who follow the places); meetings every 2 s (every second at the banner and the votes), 4 to a picture and large"""
        a, b = part["a"], part["b"]; M = self.meets(a, b); out, run = [], []
        def flush():
            if run: k = 4 if run[0][1] or play else 9; out.extend(x for x in (self.grid([(s, self.frame(s)) for s, _ in run[i:i + k]], 2 if k == 4 else 3, 960 if k == 4 else 640) for i in range(0, len(run), k)) if x)
            run.clear()
        for s in range(a, b):
            m = next((m for m in M if m["a"] <= s < m["b"]), None)
            if m and (play or not ((s - m["a"]) < 6 or m["b"] - s <= 14 or (s - m["a"]) % 2 == 0)): continue
            if run and bool(run[0][1]) != bool(m): flush()
            run.append((s, m))
        flush(); return out
    def maps(self):
        out = []
        for f in ("skeld_map_vents.jpg", "skeld_places.jpg"):
            p = os.path.join(GAME, "game", "maps", f)
            if os.path.isfile(p): im = Image.open(p).convert("RGB"); im.thumbnail((1568, 1568)); b = io.BytesIO(); im.save(b, "JPEG", quality=82); out.append(b.getvalue())
        return out
    def lines(self, what, title, part):
        if part: return f"{title}\n" + (self.said(what, part["n"]) or "(none)")
        return f"{title}, PART BY PART\n" + "\n\n".join(f"PART {p['n']} ({hms(p['a'])} to {hms(p['b'] - 1)})\n" + (self.said(what, p["n"]) or "(none)") for p in self.r.parts)
    def roster(self):
        """colour -> name, from the meeting screens the watchers read"""
        out = {}
        for p in self.r.parts:
            for l in self.said("watched", p["n"]).split("\n"):
                if re.match(r"\s*\d+:\d\d:\d\d\s+ROSTER\b", l): out.update({c: n.strip().strip('"') for c, n in re.findall(r"\b([A-Z][a-z]+)\s*=\s*([^,;]+)", l.split(";")[0])})
        return out
    def players(self):
        R = self.roster(); return "THE PLAYERS OF THIS GAME (colour = name, read from the meeting screens; every player's name is printed above them): " + (", ".join(f"{c}={n}" for c, n in R.items()) or "not known yet") + ". Write only these colours."
    def moments(self):
        """close pictures of what the review hangs on, each said in words: each meeting's banner and screen, its votes and ejection, the seconds before each kill, body or death no line explains, the end"""
        g = self.r.data["game"]; L = [l for p in self.r.parts for l in self.said("watched", p["n"]).split("\n")]; out, said, seen, R = [], [], [], self.roster()
        tagged = lambda tags, lo, hi: [at(l) for l in L if at(l) is not None and lo <= at(l) <= hi and re.match(rf"\s*\d+:\d\d:\d\d\s+({tags})\b", l)]
        add = lambda pic, words: pic and (out.append(pic), said.append(f"Picture {len(out)}: {words}"))
        for m in g["meetings"]:
            st = (tagged("MEETING", m["a"] - 4, m["a"] + 8) or [m["a"]])[0]; v = m["votes"] or m["b"] - 14; o = (tagged("OUT", m["a"], m["b"] + 3) or [m["b"] - 5])[-1]
            add(self.grid([(s, self.frame(s)) for s in (st, st + 1, st + 3, st + 6)], 2, 960), f"the meeting of {hms(st)}: its banner and first screen")
            add(self.grid([(s, self.frame(s)) for s in (v, v + 2, o, g["seconds"] - 2 if m["b"] >= g["seconds"] else o + 2)], 2, 960), f"the same meeting: the votes and the ejection" + (", then the end" if m["b"] >= g["seconds"] else ""))
            if any("body" in l.lower() for l in L if at(l) == st and "MEETING" in l): seen.append((st, "the 8 seconds before the body was reported"))
            told = " ".join(l for l in L if (at(l) or 0) < m["b"] and re.match(r"\s*\d+:\d\d:\d\d\s+(KILL|BODY|DEATH|LEFT|OUT)\b", l)).lower(); why = []
            for l in L:
                if m["a"] <= (at(l) or -1) < m["b"] and re.match(r"\s*\d+:\d\d:\d\d\s+ROSTER\b", l) and ";" in l:
                    why += [c for c in re.findall(r"\b([A-Z][a-z]+)\b", l.split(";", 1)[1]) if c in R and c not in why and c.lower() not in told and R[c].lower() not in told and not any(c == w for _, w in seen)]
            if why:                                                         # crossed out, and nothing says how: the seconds before the meeting, the last ones large
                prev = max([x["b"] for x in g["meetings"] if x["b"] <= m["a"]] + [0]); T = list(range(max(prev, m["a"] - 20), m["a"])); seen += [(None, c) for c in why]; who = ", ".join(f"{c} ({R[c]})" for c in why)
                for i in range(0, max(0, len(T) - 8), 9): add(self.grid([(s, self.frame(s)) for s in T[i:min(i + 9, len(T) - 8)]], 3, 640), f"{who}: crossed out at the meeting of {hms(st)}, and no line says how. The seconds before it (look for a body, green acid, a red alarm)")
                for i in range(max(0, len(T) - 8), len(T), 4): add(self.grid([(s, self.frame(s)) for s in T[i:i + 4]], 2, 960), f"{who}: the last seconds before the meeting of {hms(st)}, large")
        first = {}                                                           # a body the place follower saw before any line tells of it (lying in a hall nobody reported at once): the seconds around its first sight
        for l in (l for p in self.r.parts for l in self.said("placed", p["n"]).split("\n")):
            t = at(l)
            if t is None or any(m["a"] - 2 <= t < m["b"] for m in g["meetings"]): continue
            prev = max([x["b"] for x in g["meetings"] if x["b"] <= t] + [0])
            for c in re.findall(r"\b([A-Z][a-z]+) body\b", l):
                if c not in first and not any(c.lower() in k.lower() for k in L if prev <= (at(k) or -1) <= t + 2 and tag(k) in ("KILL", "BODY", "DEATH")): first[c] = t
        seen += [(t + 4, f"{c}'s body, first seen by the place follower at {hms(t)}, and no line tells of it: the seconds around it") for c, t in first.items()]
        done = []
        for t, w in sorted({(t, w) for t, w in seen if t is not None} | {(t, "the 8 seconds before this kill or body") for t in tagged("KILL|BODY|DEATH", 0, g["seconds"]) if not any(m["a"] <= t < m["b"] for m in g["meetings"])}):
            if any(abs(t - x) < 6 for x in done): continue
            done.append(t); add(self.grid([(t - 8 + k / 2, self.grab(t - 8 + k / 2)) for k in range(16)], 4, 480), f"{w} ({hms(t)}), two frames a second")
        return "THE PICTURES YOU GET\n" + "\n".join(said[:24]), out[:24]
    def correct(self, lines):
        """the reviewer's corrections, line by line, into the parts -> how many were made"""
        m = re.search(r"\{.*\}", self.r.data.get("review") or "", re.S)
        try: L = json.loads(m[0]).get("issues", []) if m else []
        except ValueError: L = []
        done = 0
        for x in (x for x in L if isinstance(x, dict)):
            sec = self.r.data.get("game", {}).get("seconds"); old, new = clean(str(x.get("old") or "").strip(), sec), clean(str(x.get("new") or "").strip(), sec)
            if new and at(new) is None: continue
            hit = next(((n, k) for n, ls in lines.items() for k, l in enumerate(ls) if l.strip() == old), None) if old else None
            if old and not hit:                                              # not there word for word: only the one line of that second and that kind, if it is close
                near = [(n, k) for n, ls in lines.items() for k, l in enumerate(ls) if at(l) is not None and at(l) == at(old) and tag(l) == tag(old)]
                hit = near[0] if len(near) == 1 and difflib.SequenceMatcher(None, lines[near[0][0]][near[0][1]].strip(), old).ratio() > 0.6 else None
                if not hit: self.left = getattr(self, "left", 0) + 1; continue      # never add the new line beside a wrong one left standing
            if hit:
                n, k = hit
                if new: lines[n][k] = new
                else: del lines[n][k]
            elif new:
                t = at(new); n = next((p["n"] for p in self.r.parts if p["a"] <= t < p["b"]), self.r.parts[-1]["n"]); lines[n] = sorted(lines[n] + [new], key=lambda l: at(l) if at(l) is not None else -1)
            else: continue
            done += 1
        return done
    def finish(self, job):
        g, work, P = self.r.data.get("game"), self.work, self.r.parts; name = os.path.splitext(os.path.basename(self.rec))[0]
        if not g or not P: raise RuntimeError("the recording was not made ready")
        if not self.mark: raise RuntimeError("the work folder was not checked")
        self.forget([x for x in self.mark["made"] if x.startswith(("parts/", "places/"))])      # the notes an earlier run wrote here, by the crew's own list
        for d in ("parts", "places"): os.makedirs(self.mine(d), exist_ok=True)
        self.left = 0; lines = {p["n"]: [l for l in self.said("watched", p["n"]).split("\n") if l] for p in P}; fixed = self.correct(lines)
        for k in lines:                                                     # a BODY line that names no body ("BODY Salami walks back into Weapons") would kill the player in the state file: it stays as a plain line
            lines[k] = [re.sub(r"^(\s*\d+:\d\d:\d\d)\s+BODY\b", r"\1", l) if re.match(r"\s*\d+:\d\d:\d\d\s+BODY\b", l) and not re.search(r"\bbody\b|\bbodies\b|alarm|acid|corpse|dead", l, re.I) else l for l in lines[k]]
        for p in P:
            open(self.mine(f"parts/part_{p['n']}.md"), "w", encoding="utf-8").write("\n".join(lines[p["n"]]) + "\n")
            here = [l for l in self.said("placed", p["n"]).split("\n") if re.match(r"\s*\d+:\d\d:\d\d", l)] + [f"{hms(m['a'])}-{hms(m['b'] - 1)} | meeting | - | -" for m in g["meetings"] if p["a"] <= m["a"] < p["b"]]
            open(self.mine(f"places/place_{p['n']}.md"), "w", encoding="utf-8").write("\n".join(here) + "\n")
        with open(self.mine("jobs.tsv"), "w", encoding="utf-8") as h:
            for j in self.r.jobs:
                a = agent(j["agent"]) if j["agent"] else None; h.write("\t".join([j["title"], a["title"] if a else "code (the app)", j["model"] or "-", a["effort"] if a else "-", f"${j['worth']:.3f}, {round((j['ended'] or time.time()) - (j['started'] or time.time()))} s"]) + "\n")
        self.mine("STATE.md"); self.limit = 300; said = self.tool("building the state", sys.executable.replace("pythonw.exe", "python.exe"), "-I", os.path.join(GAME, "tools", "game_state.py"), work, name).strip()
        f = os.path.join(work, f"{name} - state.md"); k = 2
        while os.path.exists(f): f = os.path.join(work, f"{name} - state ({k}).md"); k += 1
        shutil.copyfile(os.path.join(work, "STATE.md"), self.mine(os.path.basename(f))); self.mark["finished"] = True; self.keep_mark()
        left = f" {self.left} more were left out: the line to change was not there." if self.left else ""
        self.r.report = f"Saved: {f}\n{said}" + (f"\n\n{self.r.report}" if self.r.report else ""); return f"Saved {os.path.basename(f)} in the work folder ({said}). {fixed} corrections of the reviewer were made.{left} Nothing was moved.", []

# ---------- plans made on the fly: any kind of video (crew-director) ----------
# A plan is written by the main Claude from a script and editing notes: parts, each with a branch (text, footage, mix, title) and a
# terse brief. Code turns it into jobs (expand): what each needs, who does it (the cheapest model that reaches the plateau, from
# crew/capability.json), the fixed instructions (crew/library/*.md and the recipes of crew/effects.md, put together by code), and the
# explainers that widen the brief tier by tier down to the model that does the job. PlanRun runs it.
NOISE = 0.6                                                                 # a difference smaller than this between two models is not trusted (the experiment: under 1 point is noise)
LIB = os.path.join(HOME, "library"); LEVELS = ("L0", "L1", "L2", "L3"); TIERS = ("haiku", "sonnet", "opus", "fable")
PRICE = {"haiku": (1, 5), "sonnet": (3, 15), "opus": (5, 25), "fable": (10, 50)}       # dollars per million tokens in, out (Fable: twice Opus)
def kinds(): return load(os.path.join(HOME, "kinds.json"), {"kinds": {}, "branches": {}})
def capability(): return load(os.path.join(HOME, "capability.json"), {"kinds": {}, "uses": {}})
def plateau(cells):
    """the lowest level where more instructions stop helping (the best later score is less than 0.5 above it) -> level or None"""
    L = [(l, cells[l][0]) for l in LEVELS if l in cells and cells[l][0] is not None]
    for k, (l, s) in enumerate(L):
        if max([x for _, x in L[k + 1:]] or [s]) - s < 0.5: return l
    return L[-1][0] if L else None
def pick(row):
    """the cheapest model whose plateau is within 0.5 of the best plateau -> (model, level, score, cost)"""
    top = []
    for m, cells in row.get("cells", {}).items():
        l = plateau(cells)
        if l: top.append((m, l, cells[l][0], cells[l][1]))
    if not top: return None
    best = max(t[2] for t in top); ok = [t for t in top if t[2] >= best - NOISE]
    return min(ok, key=lambda t: (t[3], TIERS.index(t[0])))
def who(kind, cap=None):
    """-> (model, level, where the numbers come from)"""
    c = cap or capability(); name = kind if kind in c["kinds"] else c.get("uses", {}).get(kind)
    row = c["kinds"].get(name or "", {})
    if row.get("fixed"): return row["fixed"]["model"], row["fixed"].get("level", "L1"), row.get("source", "")
    p = pick(row)
    return (p[0], p[1], f"{name}: {row.get('source', '')}") if p else ("sonnet", "L3", "not measured: Sonnet with full instructions")
def card(name):
    """a card of the library: {title, for, L1.., L3}"""
    try: s = open(os.path.join(LIB, name + ".md"), encoding="utf-8").read().replace("\r\n", "\n")
    except OSError: return {}
    m = re.match(r"\s*---\n(.*?)\n---\n(.*)", s, re.S); out = {}
    if not m: return {"L1": s.strip()}
    for l in m[1].splitlines(): k, _, v = l.partition(":"); out[k.strip()] = v.strip()
    for x in re.finditer(r"^## (L\d)\n(.*?)(?=^## L\d\n|\Z)", m[2], re.M | re.S): out[x[1]] = x[2].strip()
    return out
def recipes():
    """the recipes of crew/effects.md, each under its name: new ones are picked up by themselves -> [(name, text)]"""
    try: s = open(os.path.join(HOME, "effects.md"), encoding="utf-8").read().replace("\r\n", "\n")
    except OSError: return []
    out = []
    for sec in re.finditer(r"^((?:[A-Z]+ )*[A-Z]*RECIPE[^\n]*)\n(.*?)(?=^[A-Z]{3,}[A-Z ]*(?:\([^\n]*\))?\n|\Z)", s, re.M | re.S):
        for x in re.finditer(r"^- ([^:\n]{3,80}):(.*?)(?=^- |\Z)", sec[2], re.M | re.S): out.append((x[1].strip(), x[2].strip()))
    return out
STOP = set("word words into next with from that this their there shot shots what when after before over under then".split())
def chosen(kind, brief):
    """the effect recipes a job gets: those its kind always uses, and those the brief names"""
    brief = " ; ".join(brief.values()) if isinstance(brief, dict) else str(brief or ""); k = kinds()["kinds"].get(kind, {}); rx = k.get("recipes"); b = brief.lower(); out = []; V = names(); named = {V[n].get("recipe") for n in asked(brief)[0]} - {"", None}
    for name, text in recipes():
        keys = [w for w in re.findall(r"[a-z]{4,}", name.lower()) if w not in STOP]
        if (rx and re.search(rx, name, re.I)) or name in named or any(w in b for w in keys): out.append((name, text))
    return out

# ---------- the promise check: what a brief or the owner's script asks for BY NAME, looked up in the project as it is (code, free) ----------
def names():
    """the one table of named effects (crew/library/names.json): how people write each, what code looks for, the one real call -> {name: row}"""
    return load(os.path.join(LIB, "names.json"), {}).get("names", {})
QUOTED = r"\"([^\"\n]{1,120})\"|“([^”\n]{1,120})”|‘([^’\n]{1,120})’|(?<![A-Za-z])'([^'\n]{1,120})'(?![A-Za-z])"
def asked(text):
    """what a brief or a stretch of the script asks for -> (names from the table, quoted words). What it says to avoid does not count"""
    t = str(text or ""); quotes = [next(g for g in m.groups() if g) for m in re.finditer(QUOTED, t)]
    bare = re.sub(QUOTED, " ", t); bare = re.sub(r"\b(avoid|never|no|without|not)\b[^;.\n]*", " ", bare, flags=re.I)
    return [n for n, v in names().items() if re.search(v["say"], bare, re.I)], [q.strip() for q in quotes if q.strip()]
def stretches(script):
    """the owner's script cut where it names its seconds ("4-9 s ...") -> [(a, b, words)]"""
    s = str(script or ""); M = list(re.finditer(r"(\d+(?:\.\d+)?)\s*(?:s|sec)?\s*(?:-|–|to)\s*(\d+(?:\.\d+)?)\s*(?:s\b|sec\b|seconds?\b)", s))
    return [(float(m[1]), float(m[2]), s[m.end():M[k + 1].start() if k + 1 < len(M) else len(s)]) for k, m in enumerate(M) if float(m[1]) < float(m[2])]
def promised(plan, parts):
    """what each part was promised by name: from its brief, the plan's 'between' into it and the owner's script (if the plan carries it) -> [{part, a, b, name | quote, from}]"""
    out, ids = [], {p["id"]: p for p in parts}
    if plan.get("promise") is False: return out                              # the plan says: nothing in its briefs is a promise (exact calls go in "calls")
    def put(p, text, where, quotes=True):
        N, Q = asked(text)
        for n in N:
            if not any(x.get("name") == n and x["part"] == p["n"] for x in out): out.append({"part": p["n"], "a": p["a"], "b": p["b"], "name": n, "from": where})
        for q in Q if quotes else []:
            if not any(x.get("quote", "").lower() == q.lower() and x["part"] == p["n"] for x in out): out.append({"part": p["n"], "a": p["a"], "b": p["b"], "quote": q, "from": where})
    for P, p in zip(plan.get("parts", []), parts):
        if P.get("promise") is False: continue
        br = P.get("brief") or ""; put(p, " ; ".join(br.values()) if isinstance(br, dict) else br, "brief")
    for k, v in (plan.get("between") or {}).items():
        y = ids.get(k.split(">")[-1])
        if y and isinstance(v, str): put(y, v, "between", False)
    for a, b, words in stretches(plan.get("script")):
        p = next((p for p in parts if p["a"] - 0.3 <= a < p["b"] - 0.3), None) or next((p for p in parts if p["a"] < b and p["b"] > a), None)
        if p: put(p, words, "script")
    return out
def items_of(proj):
    """every item of a project with its seconds -> [{id, kind, track, shot, parent, a, b, it}]"""
    out = []
    for i in proj.order:
        try: a, b = proj.span(i)
        except Exception: continue
        out.append({"id": i, "kind": proj.items[i].get("kind"), "track": proj.track[i]["id"], "shot": proj.track[i]["kind"] == "shots" and not proj.parent[i], "parent": proj.parent[i], "a": a, "b": b, "it": proj.items[i]})
    return out
def plain(t): return " ".join(str(t or "").split()).lower()
def copied(x): return json.loads(json.dumps(x, default=str))
HEARD = ("voice", "music", "sound")
def on_screen(L, t):
    """what is on screen at second t, nearest first: what shows at that very second (the latest to begin first), then what ends or begins within 0.4 s -> [{id, kind, track, on, text, caption}]
    caption-like: a text that shows at that second (so never the opening title, unless the second lies inside it)"""
    near = [i for i in L if i["kind"] not in HEARD and i["a"] - 0.4 <= t < i["b"] + 0.4]
    near.sort(key=lambda i: (not (i["a"] - 1e-3 <= t < i["b"]), i["shot"], abs(t - i["a"]) if i["a"] <= t else i["a"] - t))
    return [{"id": i["id"], "kind": i["kind"], "track": i["track"], "on": i["parent"], "shot": i["shot"], "text": i["it"].get("text") if i["kind"] == "text" else None, "shows": i["a"] - 1e-3 <= t < i["b"],
             "caption": i["kind"] == "text" and i["a"] - 1e-3 <= t < i["b"]} for i in near[:12]]
def the_cut(text, L, at=None):
    """ "the last cut", "the first cut", "the cut at 9 s", "the second cut", or "the cut" near the note's second -> the shot that starts there (with the one before it), or None"""
    S = sorted((i for i in L if i["shot"]), key=lambda i: i["a"]); C = [{**i, "before": S[k - 1]["id"]} for k, i in enumerate(S) if k and i["a"] > 0.01]; t = text.lower()
    if not C or not re.search(r"\bcuts?\b|\btransition\b", t): return None
    if re.search(r"\b(last|final)\s+(cut|transition)", t): return C[-1]
    if re.search(r"\bfirst\s+(cut|transition)", t): return C[0]
    m = re.search(r"\b(second|third|fourth|fifth)\s+(cut|transition)", t)
    if m: return C[min(len(C) - 1, ["second", "third", "fourth", "fifth"].index(m[1]) + 1)]
    m = re.search(r"\b(?:cut|transition)\s+(?:at|of)\s+(\d+(?:\.\d+)?)", t)
    if m or at is not None: x = float(m[1]) if m else at; c = min(C, key=lambda i: abs(i["a"] - x)); return c if abs(c["a"] - x) < 1.0 else None
    return None
def meant(text, screen, cut=None):
    """the item a note speaks of: "this caption" or "the text" = the caption-like text on screen, "this sticker" = the picture, "this shot" = the shot, "the cut" = the shot that starts there -> id or None"""
    t = text.lower(); kinds = lambda K: next((s["id"] for s in screen if s["shows"] and s["kind"] in K and not s["shot"]), None)
    if cut and re.search(r"\bcuts?\b|\btransition\b", t): return cut["id"]
    if re.search(r"\bcaption|\bsubtitle|\btext\b|\bwords?\b|\btitle\b|\blabel\b|\bletters\b|\bfont\b", t): return next((s["id"] for s in screen if s["caption"]), None)
    if re.search(r"\bsticker|\bpicture\b|\bimage|\bphoto|\bicon|\bemoji|\blogo", t): return kinds(("image", "cutout", "animation", "character"))
    if re.search(r"\bshot\b|\bclip\b|\bfootage|\bbackground|\bscene|\bcamera", t): return next((s["id"] for s in screen if s["shows"] and s["shot"]), None)
    return None
def kept(row, a, b, L):
    """is one of the ways of a named effect there between a and b -> the item that has it, or None"""
    for w in row["is"]:
        (k, v), = w.items()
        for i in L:
            it, inside = i["it"], i["a"] < b - 0.05 and i["b"] > a + 0.05
            if k == "enter" and i["shot"] and a - 0.05 <= i["a"] < b - 0.05 and (it.get("enter") or {}).get("how") == v: return i["id"]
            if k == "reveal" and i["kind"] == "text" and inside and (it.get("reveal") or {}).get("how") == v: return i["id"]
            if k == "ramp" and inside and it.get("ramp") and (v != "slow" or min(s for _, s in it["ramp"]) < 0.8): return i["id"]
            if k == "turn" and inside and any("turn" in (c.get("set") or {}) for c in it.get("changes", [])): return i["id"]
            if k == "effect" and inside and any(e.get("type") == v for e in it.get("effects", [])): return i["id"]
            if k == "repeat" and inside and any(c.get("every") for c in it.get("changes", [])): return i["id"]      # {"repeat": true}: a change that repeats (every/until)
            if k == "enter_thing" and not i["shot"] and inside and (it.get("enter") or {}).get("how") == v: return i["id"]      # an enter on a sticker, text or cut-out
    return None
def broken(promises, parts, L, jobs):
    """the promise check itself: what is missing, doubled or split, and what is left of a placeholder -> [{part, at, problem, fix, job}]"""
    V, out = names(), []; P = {p["n"]: p for p in parts}
    def builder(n, by):
        for k in by:
            j = next((j for j in jobs if ((j["part"] == n and j["kind"] == k) or (k == "transition" and j["kind"] == k and (j.get("between") or [0, 0])[1] == n)) and not (j.get("calls") and not j.get("model"))), None)
            if j: return j["id"]
        return next((j["id"] for j in reversed(jobs) if j["part"] == n and j["kind"] not in ("check", "review", "explain", "layout") and not (j.get("calls") and not j.get("model"))), None)
    for x in promises:
        n, a, b = x["part"], x["a"], x["b"]; pid = P[n]["id"]; shots = [i for i in L if i["shot"] and a - 0.05 <= i["a"] < b - 0.05]; first = shots[0]["id"] if shots else "<shot>"
        if x.get("name"):
            row = V.get(x["name"])
            if not row or kept(row, a, b, L): continue
            call = row["call"].replace("<shot>", first); look = " or ".join(f"{k} {v}" if v is not True else k for w in row["is"] for k, v in w.items())
            out.append({"part": n, "at": round(a, 2), "problem": f"{pid} ({a:g}-{b:g} s): \"{x['name']}\" was asked for ({x['from']}), but nothing there has {look}.", "fix": f"Use exactly this call (change the ids and numbers): {call}. Never fake it with several items or a camera move: the checker looks for the real property.", "job": builder(n, row["by"])})
            continue
        q = plain(x["quote"]); T = [i for i in L if i["kind"] == "text" and a - 0.3 <= i["a"] < b - 0.05]
        same = [i for i in T if plain(i["it"].get("text")) == q]; bits = [i for i in T if 0 < len(plain(i["it"].get("text"))) < len(q) and plain(i["it"].get("text")) in q]
        by = ["text_over", "text_anim", "title"]
        if len(same) > 1: out.append({"part": n, "at": round(same[1]["a"], 2), "problem": f"{pid}: the words \"{x['quote']}\" are there {len(same)} times ({', '.join(i['id'] for i in same)}).", "fix": f"Keep one ({same[0]['id']}) and remove the others: {{\"do\":\"remove\",\"items\":{json.dumps([i['id'] for i in same[1:]])}}}.", "job": builder(n, by)})
        elif (not same and bits) or (same and len(bits) >= 2): out.append({"part": n, "at": round((bits or same)[0]["a"], 2), "problem": f"{pid}: the words \"{x['quote']}\" are cut into {len(bits) + len(same)} separate texts ({', '.join(i['id'] for i in bits + same)}).", "fix": f"Remove them and add ONE text with the whole words; to make them come in letter by letter or word by word use \"reveal\":{{\"how\":\"letters\",\"length\":1.0}} or {{\"how\":\"words\",\"length\":1.2}}. Never fake it with several texts: the checker looks for the real property.", "job": builder(n, by)})
        elif not same: out.append({"part": n, "at": round(a, 2), "problem": f"{pid} ({a:g}-{b:g} s): the words \"{x['quote']}\" are not on screen exactly as written.", "fix": f"Add them as one text, spelled exactly: \"{x['quote']}\".", "job": builder(n, by)})
    for p in parts:
        left = [i["id"] for i in L if i["id"] == p["todo"] + "_text" or (i["kind"] == "text" and plain(i["it"].get("text")) == plain(p["id"] + ": to be built"))]
        if left: out.append({"part": p["n"], "at": round(p["a"], 2), "problem": f"{p['id']}: the placeholder is still there ({', '.join(left)}).", "fix": f"Remove it in one call: {{\"do\":\"remove\",\"items\":{json.dumps(left)}}} and build the part in its place.", "job": builder(p["n"], ["footage", "text_anim", "title"])})
    return out
def fixed(kind, model, level, brief=""):
    """the fixed instructions of a job, put together by code from what it uses: no model tokens"""
    k = kinds()["kinds"].get(kind, {}); n = LEVELS.index(level) if level in LEVELS else 2; out = [k.get("role", "")]
    for c in k.get("cards", []):
        d = card(c)
        if n >= 1 and d: out.append(f"{d.get('title', c).upper()}\n" + "\n".join(d[l] for l in LEVELS[1:n + 1] if d.get(l)))
    R = chosen(kind, brief) if n >= 2 and k.get("tools") else []
    if R: out.append("EFFECT RECIPES (from the app's effects list)\n" + "\n".join(f"- {a}: {b}" for a, b in R))
    if n == 0 and k.get("tools"): out.append("Use the tool `edit` to change the video and `look` to see it. Times can hang on markers: \"marker(p1_0) + 0.2\".")
    return "\n\n".join(x for x in out if x).strip()

MOST_PARTS, MOST_JOBS, LONGEST = 30, 150, 1800                                # a plan larger than this is refused: one run, one PC
def real(x): return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
def look_over(plan):
    """the plan's own shape, said in plain words before anything is worked out: raises ValueError"""
    if not isinstance(plan, dict): raise ValueError("a plan is an object: {title, parts: [{id, a, b, branch, beats: [[second, \"words\"], ...], brief}]}")
    P = plan.get("parts")
    if not isinstance(P, list) or not P: raise ValueError("a plan needs parts: [{id, a, b, branch, beats: [[second, \"words\"], ...], brief}]")
    if len(P) > MOST_PARTS: raise ValueError(f"a plan has at most {MOST_PARTS} parts; this one has {len(P)}. Make longer parts, or two videos")
    for k in ("title", "notes", "by", "transitions", "script"):
        if k in plan and plan[k] is not None and not isinstance(plan[k], str): raise ValueError(f"{k} must be words, not {type(plan[k]).__name__}")
    for k in ("who", "level", "between"):
        if k in plan and plan[k] is not None and not isinstance(plan[k], dict): raise ValueError(f"{k} must be an object like {{\"p1.text_anim\": \"sonnet\"}}" if k != "between" else "between must be an object like {\"p1>p2\": \"whip right\"}")
    C = plan.get("calls")
    if C is not None and (not isinstance(C, dict) or any(not isinstance(v, list) or any(not isinstance(c, dict) for c in v) for v in C.values())): raise ValueError("calls is an object of exact calls per job, like {\"p1.text_over\": [{\"do\": ...}], \"sound\": [...]}")
    for k in ("check_by", "review_by"):
        if k in plan and plan[k] not in TIERS: raise ValueError(f"{k} is a model ({', '.join(TIERS)})")
    if "promise" in plan and not isinstance(plan["promise"], bool): raise ValueError("promise is true or false")
    for k, v in (plan.get("who") or {}).items():
        if v == "code" and k in (C or {}): continue                          # a job with exact calls and no model: code sends them
        if v not in TIERS: raise ValueError(f"who: '{k}' gets '{v}', which is not a model (there are: {', '.join(TIERS)})")
    for k, v in (plan.get("level") or {}).items():
        if v not in LEVELS: raise ValueError(f"level: '{k}' gets '{v}', which is not a level (there are: {', '.join(LEVELS)})")
    lay = plan.get("layers", [])
    if lay != "auto" and (not isinstance(lay, list) or any(t not in TIERS for t in lay)): raise ValueError(f"layers is \"auto\" or a list of models ({', '.join(TIERS)}), like [\"sonnet\"]")
    m = plan.get("media")
    if m is not None and not isinstance(m, str) and not (isinstance(m, list) and all(isinstance(x, str) for x in m)): raise ValueError("media is a folder, or a list of files")
    if "sound" in plan and not isinstance(plan["sound"], (str, bool, type(None))): raise ValueError("sound is true, or words that say which sounds")
    if "review_rounds" in plan and (not isinstance(plan["review_rounds"], int) or isinstance(plan["review_rounds"], bool) or not 0 <= plan["review_rounds"] <= 3): raise ValueError("review_rounds is a whole number from 0 to 3")
    seen, last = {}, None
    for n, p in enumerate(P, 1):
        if not isinstance(p, dict): raise ValueError(f"part {n} must be an object {{id, a, b, branch, beats, brief}}, not {type(p).__name__}")
        raw = p.get("id") or f"p{n}"
        if not isinstance(raw, (str, int)) or isinstance(raw, bool): raise ValueError(f"part {n}: its id must be a short name like \"p{n}\"")
        pid = re.sub(r"[^a-z0-9_]", "_", str(raw).lower())
        if pid in seen: raise ValueError(f"the parts '{seen[pid]}' and '{raw}' have the same id once written plainly ('{pid}'): give each part its own id")
        seen[pid] = raw; a, b = p.get("a"), p.get("b")
        if not real(a) or not real(b): raise ValueError(f"part {pid}: a and b (its first and last second) must be numbers")
        if not 0 <= a < b <= LONGEST: raise ValueError(f"part {pid}: it must go from a smaller to a larger second, between 0 and {LONGEST} s (it has {a} to {b})")
        if last and a < last[1] - 1e-3: raise ValueError(f"part {pid} ({a} to {b} s) begins before the part {last[0]} ends ({last[1]} s): the parts go one after the other")
        last = (pid, b); beats = p.get("beats")
        if not isinstance(beats, list) or not beats or any(not isinstance(x, (list, tuple)) or len(x) != 2 or not real(x[0]) or not isinstance(x[1], (str, int, float)) for x in beats): raise ValueError(f"part {pid}: beats must be [[second, \"words\"], ...]")
        if any(not a - 1e-3 <= x[0] < b for x in beats): raise ValueError(f"part {pid}: every beat must lie inside {a}-{b} s")
        br = p.get("brief")
        if br is not None and not isinstance(br, str) and not (isinstance(br, dict) and all(isinstance(v, str) for v in br.values())): raise ValueError(f"part {pid}: brief is one line of words (or an object of words per job kind)")
        if "promise" in p and not isinstance(p["promise"], bool): raise ValueError(f"part {pid}: promise is true or false")
        if p.get("title") is not None and not isinstance(p["title"], str): raise ValueError(f"part {pid}: title must be words")
    ids = list(seen); pairs = {f"{x}>{y}" for x, y in zip(ids, ids[1:])}
    for k, v in (plan.get("between") or {}).items():
        if k not in pairs: raise ValueError(f"between: '{k}' is not two neighbouring parts (there are: {', '.join(sorted(pairs)) or 'none'})")
        if not isinstance(v, (str, bool, type(None))): raise ValueError(f"between: '{k}' gets words like \"whip right\", or false")
def expand(plan):
    """a plan as the main Claude writes it -> (parts, jobs). Raises ValueError in plain words"""
    look_over(plan); K = kinds(); B, KK = K["branches"], K["kinds"]; cap = capability()
    by = plan.get("by") or "fable"; by = by if by in TIERS else "fable"; parts, jobs, last = [], [], {}; force = plan.get("who") or {}; lv = plan.get("level") or {}
    def add(j): j.setdefault("needs", []); jobs.append(j); return j
    add({"id": "layout", "kind": "layout", "needs": [], "part": None})
    for n, p in enumerate(plan["parts"], 1):
        pid = re.sub(r"[^a-z0-9_]", "_", str(p.get("id") or f"p{n}").lower())
        if not isinstance(p.get("branch"), str) or p["branch"] not in B or "jobs" not in B[p["branch"]]: raise ValueError(f"part {pid}: branch '{p.get('branch')}' is unknown. There are: {', '.join(k for k, v in B.items() if 'jobs' in v)} (the Among Us Shorts use their own flows)")
        a, b = float(p["a"]), float(p["b"]); beats = [[float(t), str(w)] for t, w in p["beats"]]
        brief = p.get("brief") or ""; done = {}
        parts.append({"n": n, "id": pid, "a": a, "b": b, "branch": p["branch"], "beats": beats, "title": p.get("title") or pid, "todo": f"todo_{pid}", "lines": [], "brief": brief})
        for bj in B[p["branch"]]["jobs"]:
            kd = bj["kind"]; i = f"{pid}.{kd}"; nd = ["layout" if x == "layout" else done[x] for x in bj["needs"]]
            done[kd] = add({"id": i, "kind": kd, "needs": nd, "part": n, "brief": brief.get(kd, "") if isinstance(brief, dict) else brief})["id"]
        last[n] = done
    for x, y in zip(parts, parts[1:]):                                       # a transition where both neighbours have footage, or where the plan asks for one
        key = f"{x['id']}>{y['id']}"; want = (plan.get("between") or {}).get(key)
        if want is False or not (want or ("footage" in last[x["n"]] and "footage" in last[y["n"]])): continue
        nd = [last[x["n"]].get("footage") or list(last[x["n"]].values())[0], last[y["n"]].get("footage") or list(last[y["n"]].values())[0]]
        into = [n for n in asked(y["brief"] if isinstance(y["brief"], str) else " ; ".join(y["brief"].values()))[0] if any("enter" in w for w in names()[n]["is"])]      # the way in that the later part's brief names is this job's to make
        add({"id": f"{key}.transition", "kind": "transition", "needs": nd, "part": None, "between": [x["n"], y["n"]], "brief": want if isinstance(want, str) else "; ".join(([f"enter: {', '.join(into)} (from the brief of {y['id']})"] if into else []) + ([plan["transitions"]] if plan.get("transitions") else []))})
    work = [j for j in jobs if KK.get(j["kind"], {}).get("tools")]
    coded = lambda j: (force.get(j["id"]) or force.get(j["kind"])) == "code" and (j["id"] in (plan.get("calls") or {}) or j["kind"] in (plan.get("calls") or {}))
    if plan.get("check", True):
        for p in parts:
            mine = [j for j in work if j["part"] == p["n"] or p["n"] in j.get("between", ())]; target = [j for j in mine if j["part"] == p["n"] and KK[j["kind"]].get("check") and not coded(j)] or [j for j in mine if j["part"] == p["n"] and not coded(j)]
            if target: add({"id": f"{p['id']}.check", "kind": "check", "needs": [j["id"] for j in mine], "part": p["n"], "target": target[-1]["id"]})
    if plan.get("sound"): add({"id": "sound", "kind": "sound", "needs": [j["id"] for j in work], "part": None, "brief": plan["sound"] if isinstance(plan["sound"], str) else ""}); work.append(jobs[-1])
    if plan.get("review", True): add({"id": "review", "kind": "review", "needs": [j["id"] for j in jobs if j["id"] != "layout"], "part": None})
    for j in list(jobs):                                                     # who, how much fixed instruction, and the explainers above it
        if j["kind"] == "layout": continue
        if j["kind"] in ("check", "review"): j["model"], j["level"], j["why"] = (plan.get("check_by") or "haiku") if j["kind"] == "check" else (plan.get("review_by") or "opus"), "L1", "fixed role" if not plan.get(j["kind"] + "_by") else "the plan's choice"; continue
        if (force.get(j["id"]) or force.get(j["kind"])) == "code" and (j["id"] in (plan.get("calls") or {}) or j["kind"] in (plan.get("calls") or {})): j.update(model=None, level=None, why="code: the plan's exact calls", layers=[]); continue
        m, l, why = who(j["kind"], cap); m = force.get(j["id"]) or force.get(j["kind"]) or m; l = lv.get(j["id"]) or lv.get(j["kind"]) or (l if m == who(j["kind"], cap)[0] else level_of(j["kind"], m, cap))
        j.update(model=m, level=l, why=why)
        lay = plan.get("layers", []); lay = [t for t in TIERS[TIERS.index(m) + 1:TIERS.index(by)]][::-1] if lay == "auto" else [t for t in lay if t in TIERS]
        prev = None
        for k, t in enumerate(lay):                                          # each tier writes for the next one down; the last for the job's own model
            x = add({"id": f"{j['id']}.x{k + 1}", "kind": "explain", "needs": [prev] if prev else [], "part": j["part"], "model": t, "level": "L1", "for": j["id"], "writes_for": lay[k + 1] if k + 1 < len(lay) else m, "why": "layer"}); prev = x["id"]
        if prev: j["needs"].append(prev)
        j["layers"] = lay
    for x in promised(plan, parts): parts[x["part"] - 1].setdefault("promised", []).append(x.get("name") or f"\"{x['quote']}\"")
    for j in jobs:                                                           # the exact calls a job sends first (code), before its model works (or instead of one)
        c = (plan.get("calls") or {}).get(j["id"]) or (plan.get("calls") or {}).get(j["kind"]) if j["kind"] not in ("check", "review", "explain", "layout") else None
        if c: j["calls"] = c
    ids = [j["id"] for j in jobs]; done = set()
    lost = sorted(set(plan.get("calls") or {}) - set(ids) - {j["kind"] for j in jobs})
    if lost: raise ValueError(f"calls: no job is called {', '.join(lost)} (there are: {', '.join(i for i in ids if i != 'layout')}): those exact calls would never be sent")
    if len(jobs) > MOST_JOBS: raise ValueError(f"this plan makes {len(jobs)} jobs; at most {MOST_JOBS} fit in one run. Use fewer parts or layers")
    if len(set(ids)) < len(ids): raise ValueError("two jobs got the same name: " + ", ".join(sorted({i for i in ids if ids.count(i) > 1})) + ". Give the parts other ids")
    while (ready := [j for j in jobs if j["id"] not in done and all(n in done for n in j["needs"])]): done |= {j["id"] for j in ready}
    if len(done) < len(ids): raise ValueError("these jobs wait for each other in a circle: " + ", ".join(i for i in ids if i not in done))
    return parts, jobs
def checked(plan):
    """a plan as it came (an object, or its JSON as words) -> (plan, parts, jobs). Whatever is wrong raises ValueError in plain words, never anything else"""
    try: plan = json.loads(plan) if isinstance(plan, str) else plan
    except ValueError as e: raise ValueError(f"the plan is not valid JSON: {e}")
    try: return (plan, *expand(plan))
    except ValueError: raise
    except Exception as e: raise ValueError(f"the plan could not be read ({e.__class__.__name__}: {e}). Check its form against the skill crew-director")
def level_of(kind, model, cap=None):
    """the plateau level of this model for this kind, when the planner chose the model itself"""
    c = cap or capability(); name = kind if kind in c["kinds"] else c.get("uses", {}).get(kind); return plateau(c["kinds"].get(name or "", {}).get("cells", {}).get(model, {})) or "L3"
def drawn_plan(parts, jobs):
    """a plan as a few lines of text: who waits for whom, who does it"""
    L = [f"{p['id']}: {', '.join(p['promised'])}" for p in parts if p.get("promised")]
    return "\n".join(f"{' + '.join(j['needs']) or 'start'} -> {j['id']}: " + (f"{j['model'].capitalize()} {j.get('level', '')}" if j.get("model") else "code") + (f" (layers: {' > '.join(j['layers'])})" if j.get("layers") else "") + (f" [{j['brief']}]" if j["kind"] == "transition" and j.get("brief") else "") for j in jobs if j["kind"] != "explain") + \
        ("\nNamed in the briefs and the script, looked up by code after the builders (missing ones go back once): " + "; ".join(L) if L else "\nNothing named in the briefs or the script that code can look up: write effects by their names (crew/library/names.json) and texts in quotes.")

class PlanRun(Run):
    """runs a plan made on the fly: parallel where nothing depends, checkers per part, one final reviewer, a stronger model for a failed job"""
    def __init__(self, app, plan, program, only=None):
        """only: the id of one job that builds, done again alone on the video as it is (the others are left as they are)"""
        plan, parts, specs = checked(plan)
        if only is not None:
            s = next((s for s in specs if s["id"] == only), None)
            if not s or not kinds()["kinds"].get(s["kind"], {}).get("tools"): raise ValueError(f"only a job that builds can be done again alone; '{only}' is not one. Ask for the change in words instead")
        super().__init__(app, {"id": "plan", "name": plan.get("title") or "A plan", "steps": []}, plan, program, (plan.get("title") or "A plan") + (f": {only} again" if only else ""))
        self.parts, self.K = parts, kinds()["kinds"]; self.jobs = [self.pjob(s) for s in specs]; self.by = plan.get("by", "fable")
        self.promises, self.vowed, self.unkept = promised(plan, parts), set(), {}      # what the briefs and the script ask for by name; the parts checked; what is still missing
        for j in self.jobs:
            if only is None: continue
            if j["id"] != only: j.update(state="skipped", report="Not part of this run.")
            else: j["brief"] = (j["brief"] if isinstance(j["brief"], str) else "") + "\nDONE AGAIN at the owner's wish: the part is built already (no placeholder). Look at what is there first, then make it better; change only your own seconds."
        self.keep()
    def pjob(self, s):
        k = self.K.get(s["kind"], {}); t = k.get("title", s["kind"]); p = next((p for p in self.parts if p["n"] == s.get("part")), None)
        title = f"{t}: {p['title']}" if p else f"{t}: {s['id'].split('.')[0]}" if s["kind"] == "transition" else t
        if s["kind"] == "explain": title = f"Explains for {s['writes_for'].capitalize()}: {s['for']}"
        return {"id": s["id"], "step": s["kind"], "kind": s["kind"], "title": title, "agent": None if s["kind"] == "layout" else s["kind"], "model": s.get("model"), "level": s.get("level"), "why": s.get("why", ""), "needs": s["needs"], "brief": s.get("brief", ""), "layers": s.get("layers", []),
                "for": s.get("for"), "writes_for": s.get("writes_for"), "target": s.get("target"), "between": s.get("between"), "state": "wait", "round": 1, "now": "", "started": None, "ended": None, "worth": 0.0, "uses": 0, "steps": [], "report": "", "issues": [], "part": s.get("part"), "use": {"new": 0, "read": 0, "out": 0}, "calls": s.get("calls")}
    def out(self):
        o = super().out(); o.update(kind="plan", by=getattr(self, "by", None), parts=[{k: p[k] for k in ("n", "id", "a", "b", "branch", "title", "beats")} for p in self.parts]); return o
    def ready(self, j): return all(next((x["state"] for x in self.jobs if x["id"] == n), "done") in ("done", "failed", "skipped", "stopped") for n in j["needs"])
    def _go(self):
        started = set()
        while self.state == "run":
            if sum(j["worth"] for j in self.jobs) > ROOM: raise RuntimeError(f"it has cost more than {C.show(C.credits(ROOM))}, so it was stopped")
            if any(j["state"] == "failed" and j["kind"] == "layout" for j in self.jobs): raise RuntimeError(next(j["report"] for j in self.jobs if j["kind"] == "layout"))
            moved = False
            for j in self.jobs:
                if j["id"] in started or j["state"] != "wait" or not self.ready(j): continue
                started.add(j["id"]); t = threading.Thread(target=self.one, args=(j, None), daemon=True); self.threads.append(t); t.start(); moved = True
            if all(j["state"] not in ("wait", "run") for j in self.jobs): break
            if not moved and not any(j["state"] == "run" or (j["state"] == "wait" and j["id"] in started) for j in self.jobs):       # nothing works and nothing can start
                for j in self.jobs:
                    if j["state"] == "wait": j.update(state="skipped", report="Could not start: what it needs did not get done.")
                self.report = self.report or "The crew could not go on: a job it needs did not get done."; break
            time.sleep(0.4)
        for t in list(self.threads): t.join(600 if self.state == "run" else 30)
        if self.state == "run" and self.promises and any(j["state"] == "done" for j in self.jobs if self.K.get(j["kind"], {}).get("builds")):
            self.keep_promises([p["n"] for p in self.parts], False)          # parts no checker and no review looked at
            self.fresh(); L = broken(self.promises, self.parts, items_of(self.show.dr.proj), self.jobs); self.unkept = {p["n"]: [x for x in L if x["part"] == p["n"]] for p in self.parts}      # the video as it is in the end
        if self.state == "run": self.state = "done" if any(j["state"] == "done" for j in self.jobs) else "failed"; self.finished = True
        L = [x for n in sorted(self.unkept) for x in self.unkept[n]]
        if L: self.report = (self.report + "\n\n" if self.report else "") + "NOT DONE AS ASKED (the app checked it, and it is still missing after one correction):\n" + "\n".join(f"- {x['problem']}" for x in L)
        elif self.vowed and self.promises: self.report = (self.report + "\n\n" if self.report else "") + f"The app checked all {len(self.promises)} things the script named (effects and exact words): each is there once."
    def keep_promises(self, P, holding=True, j=None):
        """the promise check for these parts, by code after their builders: what is missing goes back to its builder once, what is still missing is kept for the report -> what is left"""
        with self.guard: P = [n for n in P if n not in self.vowed]; self.vowed |= set(P)
        if not P or self.state != "run": return []
        def look(): self.fresh(); return broken([x for x in self.promises if x["part"] in P], [p for p in self.parts if p["n"] in P], items_of(self.show.dr.proj), self.jobs)
        first = look(); by = {}
        for x in first:
            if x["job"]: by.setdefault(x["job"], []).append(x)
        if j is not None and first: j["issues"] += [{"at": x["at"], "text": f"Code: {x['problem']} -> {x['fix']}", "fixed": False} for x in first]; j["now"] = "Sends back what the brief named and is missing"; self.tell(True)
        if by:
            holding and self.room.release()
            try: self.send_back(by)
            finally: holding and self.room.acquire()
        left = look() if by else first; still = {x["problem"] for x in left}
        if j is not None: [x.update(fixed=x["text"][6:].split(" -> ")[0] not in still) for x in j["issues"] if x["text"].startswith("Code: ")]
        with self.guard: self.unkept.update({n: [x for x in left if x["part"] == n] for n in P})
        return left
    def one(self, j, s):
        with self.room:
            if self.state != "run": return
            j.update(state="run", started=time.time(), now="Starts"); self.tell(True)
            for k in (1, 2, 3):
                try: self.pwork(j); j["state"] = "done"; break
                except Exception as e:
                    if self.state != "run" or j["id"] in getattr(self, "halted", ()): j["state"] = "stopped"; break
                    print("crew job", j["id"], repr(e), flush=True); w = self.workers.pop(j["id"], None); w and w.close()
                    if j["kind"] == "layout" or (j.get("calls") and not j.get("model")) or k == 3 or (k == 2 and not self.stronger(j)): j.update(state="failed", report=f"It did not work: {e}"); break
                    if k == 2: j["level"] = level_of(j["kind"], j["model"])
            j.update(now="", ended=time.time()); self.keep(); self.tell(True)
            if j["kind"] in ("explain", "review", "check", "layout"): w = self.workers.pop(j["id"], None); w and w.close()
            self.release()
    def release(self):
        """a builder is closed once the check of its part (or, without one, the final review) is done: about 300 MB each. A correction later opens it again with its part"""
        with self.guard:
            for i in list(self.workers):
                j = next((x for x in self.jobs if x["id"] == i), None)
                if not j or j["state"] in ("wait", "run"): continue
                C = [c for c in self.jobs if c["kind"] == "check" and i in c["needs"]] or [c for c in self.jobs if c["kind"] == "review"]
                if all(c["state"] not in ("wait", "run") for c in C): self.workers.pop(i).close()
    def ask(self, job, text, pics=()):
        k = self.K.get(job["kind"], {}); w = self.workers.get(job["id"])
        with self.guard:
            if job["id"] in getattr(self, "halted", ()) or self.state != "run": raise RuntimeError("stopped")
            if not w:
                if job["kind"] == "explain":
                    m = job["writes_for"]; prompt = card("explain").get("L1", "").replace("{target}", m.capitalize()).replace("{target_needs}", kinds().get("needs_of", {}).get(m, "")).replace("{most}", str({"haiku": 380, "sonnet": 260}.get(m, 160)))
                else: prompt = fixed(job["kind"], job["model"], job["level"], self.brief_of(job))
                job["fixed_chars"] = len(prompt)
                w = self.workers[job["id"]] = Worker(f"Crew {self.id}: {job['title']}", {"model": job["model"], "effort": "low", "tools": k.get("tools", []) if job["kind"] not in ("check", "review") else [], "prompt": prompt}, (self.app.address, self.app.key), self.program(), self.heard(job))
        before, use0 = w.worth, dict(w.use)
        try: return w.ask(text, pics)
        finally: job["worth"] = round(job["worth"] + w.worth - before, 4); job["use"] = dict(w.use); diary.note("crew job", video=self.video, run=self.id, job=job["id"], model=job["model"], worth=round(w.worth - before, 4), tokens=w.use); self.tell(True)
    # ---------- what a job is given ----------
    def part_of(self, j): return next((p for p in self.parts if p["n"] == j.get("part")), None)
    def brief_of(self, j):
        if j["kind"] == "explain": j = next(x for x in self.jobs if x["id"] == j["for"])
        return j.get("brief") or ""
    def wider(self, j):
        """what the explainers above this job wrote, the last (the most detailed) one"""
        L = [x for x in self.jobs if x["kind"] == "explain" and x["for"] == (j["for"] if j["kind"] == "explain" else j["id"]) and x["state"] == "done" and x["report"]]
        if j["kind"] == "explain": L = [x for x in L if x["id"] < j["id"]]
        return L[-1] if L else None
    def resources(self):
        r = self.show.dr.p["resources"]; m = self.show.dr.proj.m; out = {}
        for n, v in r.items(): out.setdefault(v["type"], []).append(f"{n} ({m.get(n, {}).get('width', '?')}x{m.get(n, {}).get('height', '?')}" + (f", {m[n]['length']:.1f} s" if m.get(n, {}).get("length") and v["type"] in ("footage", "sound", "music") else "") + ")")
        return "RESOURCES\n" + "\n".join(f"{t}: {', '.join(L)}" for t, L in out.items())
    def beats(self, p): return "\n".join(f"marker({p['id']}_{k}) at {t:.2f} s: \"{w}\"" for k, (t, w) in enumerate(p["beats"]))
    def context(self, j):
        p = self.part_of(j); plan = self.given; dr = self.show.dr; out = [f"THE VIDEO: \"{plan.get('title', '')}\", {dr.W}x{dr.H}, {self.plan()['total']:.1f} s long."]
        if plan.get("notes"): out.append("EDITING NOTES FOR THE WHOLE VIDEO\n" + str(plan["notes"]))
        if p: out.append(f"YOUR PART \"{p['title']}\" ({p['branch']}): {p['a']:.2f} to {p['b']:.2f} s" + (f". Your placeholder: {p['todo']}" if self.K.get(j["kind"], {}).get("builds") or j["kind"] == "explain" and self.K.get(next(x for x in self.jobs if x['id'] == j['for'])["kind"], {}).get("builds") else "") + "\nTHE BEATS (what is said or shown, from when)\n" + self.beats(p))
        if j.get("between") or (j["kind"] == "explain" and next(x for x in self.jobs if x["id"] == j["for"]).get("between")):
            x, y = [self.parts[n - 1] for n in (j.get("between") or next(x for x in self.jobs if x["id"] == j["for"])["between"])]; L = self.shots(); a = [i for i in L if i["a"] < x["b"] - 1e-3][-1:]; b = [i for i in L if i["a"] >= y["a"] - 1e-3][:1]
            out.append(f"THE CUT: from part {x['id']} to part {y['id']} at {y['a']:.2f} s. The two shots: " + ", ".join(f"{i['id']} ({i['a']:.2f}-{i['b']:.2f} s)" for i in a + b) + f"\nBeats around it:\n{self.beats(x).splitlines()[-1]}\n{self.beats(y).splitlines()[0]}")
        if j["kind"] == "sound": out.append("ALL BEATS\n" + "\n".join(self.beats(p) for p in self.parts))
        out.append(self.resources())
        if p and j["kind"] != "explain": a, b = p["a"], p["b"]; out.append("THE SHOTS THERE NOW\n" + "\n".join(f"{i['a']:.2f}-{i['b']:.2f} {i['id']} ({i['kind']})" for i in self.shots() if i["b"] > a + 1e-3 and i["a"] < b - 1e-3))
        elif j["kind"] == "sound": out.append("THE SHOTS\n" + "\n".join(f"{i['a']:.2f}-{i['b']:.2f} {i['id']} ({i['kind']})" for i in self.shots()))
        return out
    def frames(self, a, b, n):
        """pictures of the video between a and b, side by side, each with its second -> [JPEG]"""
        s = self.show; dr = s.dr; T = [round(a + (b - a) * (k + 0.5) / n, 2) for k in range(n)]; w = 180; h = round(w * dr.H / dr.W); cols = min(8, n)
        sheet = Image.new("RGB", (cols * w, -(-n // cols) * (h + 22)), (20, 20, 20)); d = ImageDraw.Draw(sheet)
        from media import font
        with s.drawing:
            dr.media.fetch(dr.needs(T))
            for k, t in enumerate(T): im = dr.frame(t).convert("RGB").resize((w, h), Image.LANCZOS); x, y = k % cols * w, k // cols * (h + 22); sheet.paste(im, (x, y + 22)); d.text((x + 4, y + 2), f"{t:.1f} s", font=font("Arial Bold", 15), fill=(255, 220, 60))
        f = io.BytesIO(); sheet.save(f, "JPEG", quality=82); return [f.getvalue()]
    def keep_text(self, j, text):
        """each layer's instructions stay readable afterwards: <run>/<job>.md"""
        d = os.path.join(self.dir, self.id); os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, re.sub(r"[^\w.>-]", "_", j["id"]).replace(">", "-") + ".md"), "w", encoding="utf-8") as h: h.write(f"# {j['title']} ({j['model']})\n\n{text}\n")
    # ---------- a job ----------
    def pwork(self, j):
        kind = j["kind"]
        if kind == "layout": j["report"], j["issues"] = self.code_layout(j); return
        self.fresh()
        if j.get("calls") and not j.get("calls_sent"):                       # the plan's exact calls: code sends them, no model is paid to pass them on
            j["now"] = "Sends the exact calls"; ok, a = self.edit(j["calls"], f"Crew: {j['title']} (code)")
            if not ok and not j.get("model"): raise RuntimeError(f"the exact calls were refused: {a[:400]}")
            j["calls_sent"] = True
            if not ok:                                                       # refused: the job's model sends them, mended as the app's answer says
                j["steps"].append({"text": "The exact calls were refused: the model mends and sends them"}); j["brief"] = (j.get("brief") or "") + "\nFIRST send these exact calls in ONE edit, mended only where the app refused them (" + " ".join(a.split())[:300] + "):\n" + json.dumps(j["calls"], ensure_ascii=False)
            else: j["steps"].append({"text": f"Code sent {len(j['calls'])} exact calls"})
            if not j.get("model"): j["report"] = f"Code sent the {len(j['calls'])} exact calls of the plan."; return
            if ok: j["brief"] = (j.get("brief") or "") + "\n(The exact calls of this job were sent already by code: they are in the video. Do only what is left.)"
        if kind == "explain":
            target = next(x for x in self.jobs if x["id"] == j["for"]); prev = self.wider(j)
            text = "\n\n".join(self.context(j) + [f"FIXED INSTRUCTIONS THE {j['writes_for'].upper()} WORKER ALREADY HAS (never repeat them)\n" + fixed(target["kind"], target["model"], target["level"], target.get("brief")),
                                                 f"THE BRIEF FROM THE PLANNER\n{target.get('brief') or '(none: follow the beats)'}"] + ([f"WHAT {prev['model'].upper()} ADDED FOR YOU\n{prev['report']}"] if prev else []) +
                              [f"YOUR JOB: write the instructions for the {j['writes_for'].capitalize()} {'worker' if j['writes_for'] == target['model'] else 'explainer below you'} of the job \"{target['title']}\"."])
            j["report"] = self.ask(j, text).strip(); self.keep_text(j, j["report"]); return
        if kind == "check":
            p = self.part_of(j); target = next(x for x in self.jobs if x["id"] == j["target"]); self.keep_promises([p["n"]], True, j); j["now"] = "Looks at the part"; pics = self.frames(p["a"], p["b"], max(6, min(12, round((p["b"] - p["a"]) / 0.6))))
            text = "\n\n".join([f"THE PART {p['id']} ({p['a']:.2f} to {p['b']:.2f} s)\nTHE BEATS\n" + self.beats(p), f"THE BRIEF\n{target.get('brief') or '(none)'}", "YOUR JOB: check this part."])
            d, found = self.issues(j, self.ask(j, text, pics)); j["issues"] = [x for x in j["issues"] if x["text"].startswith("Code: ")] + [{"at": x.get("at"), "text": f"{x['problem']} -> {x.get('fix', '')}", "fixed": False} for x in found]; j["report"] = "Nothing wrong." if not found else f"{len(found)} things to correct"
            if found and target["state"] == "done":
                j["now"] = "Waits for the corrections"; self.room.release()      # its place is free while the builder corrects
                try: self.send_back({target["id"]: found})
                finally: self.room.acquire()
                [x.update(fixed=True) for x in j["issues"]]
            return
        if kind == "review":
            self.keep_promises([p["n"] for p in self.parts]); total = self.plan()["total"]; pics = self.frames(0, total, max(8, min(32, round(total / 0.9))))
            left = [p["todo"] for p in self.parts if any(i["id"] == p["todo"] + "_text" for i in items_of(self.show.dr.proj))] + [x["problem"] for n in sorted(self.unkept) for x in self.unkept[n]]
            text = "\n\n".join([f"THE VIDEO \"{self.given.get('title', '')}\", {total:.1f} s"] + ([f"EDITING NOTES\n{self.given['notes']}"] if self.given.get("notes") else []) + ["THE PARTS AND THEIR BEATS\n" + "\n".join(f"{p['id']} ({p['branch']}, {p['a']:.1f}-{p['b']:.1f} s)\n{self.beats(p)}" for p in self.parts),
                                 "WHAT THE MACHINE FOUND\n" + ("\n".join(f"- {x}" for x in left) if left else "every effect and text the script names is there")] + ([self.vows()] if self.promises else []) + ["YOUR JOB: review the whole video."])
            for k in range(1 + int(self.given.get("review_rounds", 1))):
                d, found = self.issues(j, self.ask(j, text, pics) if k == 0 else self.ask(j, "These were corrected. Here are the same moments now. Same form of answer; only what is still clearly wrong.", self.frames(0, total, max(8, min(32, round(total / 0.9))))))
                j["issues"] = [{"at": x.get("at"), "text": f"{x['problem']} -> {x.get('fix', '')}", "fixed": False} for x in found]; j["report"] = d.get("feedback") or ("Nothing wrong." if not found else f"{len(found)} things to correct"); self.report = j["report"] + ("\n" + "\n".join(f"- {x.get('at')} s: {x['problem']}" for x in found) if found else "")
                if not found or d.get("verdict") == "ready" or k == int(self.given.get("review_rounds", 1)): break
                by = {}
                for x in found:
                    t = num(x.get("at"), 0.0); p = next((p for p in self.parts if p["a"] - 1e-3 <= t < p["b"]), self.parts[-1]); w = f"{x.get('problem', '')} {x.get('fix', '')}".lower()
                    L = [y for y in self.jobs if (y["part"] == p["n"] or (y.get("between") or [0, 0])[1] == p["n"]) and self.K.get(y["kind"], {}).get("tools") and y["state"] == "done" and y.get("model")]
                    pics = re.search(r"\b(cut|transition|wipe|iris|whip|dissolve|enter|clip|footage|shot|ramp|slow)", w) and not re.search(r"\b(caption|text|title|word|letter|font)", w)      # a question of the pictures goes to who made them, one of the words to who wrote them
                    L = sorted(L, key=lambda y: (y["kind"] in ("transition", "footage")) == bool(pics))
                    if L: by.setdefault(L[-1]["id"], []).append(x)
                if not by: break                                                 # nobody can correct it: no second look
                self.room.release()
                try: self.send_back(by, self.vows)
                finally: self.room.acquire()
                [x.update(fixed=True) for x in j["issues"]]
                self.recheck(j)                                                  # a correction must not undo what the script named
            return
        text = "\n\n".join(self.context(j) + [f"THE BRIEF FROM THE PLANNER\n{j.get('brief') or '(none: follow the beats)'}"] + ([f"DETAILED INSTRUCTIONS (from {w['model'].capitalize()})\n{w['report']}"] if (w := self.wider(j)) else []) + [f"YOUR JOB: {self.K.get(kind, {}).get('title', kind)}" + (f" of the part {self.part_of(j)['id']}." if self.part_of(j) else ".")])
        j["report"] = self.ask(j, text); self.fresh(); p = self.part_of(j)
        if p and self.K.get(kind, {}).get("builds") and any(i["id"] == p["todo"] for i in self.shots()):
            mine = [c["id"] for c in self.show.dr.it[p["todo"]].get("parts", []) if c["id"] != f"{p['todo']}_text"]
            if not mine: raise RuntimeError(f"the placeholder {p['todo']} is still there: the part was not built")
            ok, a = self.edit([{"do": "remove", "items": f"{p['todo']}_text", "then": "stop"}], "Crew: tidy up")      # it built on the placeholder itself: only its words go
            if not ok: raise RuntimeError(f"the placeholder {p['todo']} is still there: {a[:200]}")
    def vows(self, part=None):
        """what the script names, part by part, for those who might undo it"""
        L = [f"{p['id']} ({p['a']:g}-{p['b']:g} s): " + ", ".join(x.get("name") or f"\"{x['quote']}\"" for x in self.promises if x["part"] == p["n"]) for p in self.parts if (part is None or p["n"] == part) and any(x["part"] == p["n"] for x in self.promises)]
        return "WHAT THE SCRIPT NAMES (the owner's choice: keep these words exactly and these effects as they are)\n" + "\n".join(L) if L else ""
    def recheck(self, j):
        """after the review's corrections: the promise check once more; what was undone goes back once, what is still missing is kept for the report"""
        if self.state != "run" or not self.promises: return
        with self.guard: self.vowed -= {p["n"] for p in self.parts}
        L = self.keep_promises([p["n"] for p in self.parts], True, j)
        if L: j["report"] = (j["report"] + " " if j["report"] else "") + f"After the corrections, code still finds {len(L)} thing{'s' if len(L) > 1 else ''} of the script missing."
    def send_back(self, by, keep=None):
        """mistakes go back to the jobs that made them, each in parallel; a closed worker is opened again with its part"""
        T = []
        for jid, L in by.items():
            t = next(x for x in self.jobs if x["id"] == jid)
            def do(t=t, L=L):
                with self.room:
                    t.update(state="run", round=t["round"] + 1, now="Corrects", ended=None); t["issues"] = [{"at": x.get("at"), "text": f"{x['problem']} -> {x.get('fix', '')}", "fixed": False} for x in L]; self.tell(True)
                    head = "" if t["id"] in self.workers else "\n\n".join(self.context(t)) + "\n\n"
                    v = keep(t.get("part") or (t.get("between") or [None, None])[1]) if keep else ""
                    try: r = self.ask(t, head + "Your work was looked at. Correct exactly these, in one `edit`, then look at only these. Leave the rest alone.\n" + "\n".join(f"- at {x.get('at')} s: {x['problem']} What to do: {x.get('fix', 'your choice')}" for x in L) + (f"\n{v}" if v else "")); t["report"] = (t["report"] + "\nAfter the check: " + r).strip(); [x.update(fixed=True) for x in t["issues"]]; t["state"] = "done"
                    except RuntimeError as e: t["state"] = "done"; t["report"] += f"\nThe correction did not work: {e}"
                    t.update(now="", ended=time.time()); self.tell(True)
            T.append(threading.Thread(target=do, daemon=True)); self.threads.append(T[-1]); T[-1].start()
        for x in T: x.join()
        self.fresh()
    # ---------- the layout: code, no model ----------
    def code_layout(self, j):
        g = self.given; p0 = self.show.dr.p; have = {t["id"]: t["items"] for t in p0["tracks"]}; mine = {p["todo"] for p in self.parts}
        other = [(t, i["id"]) for t, L in have.items() for i in L if not (t == "picture" and i["id"] in mine)]
        if other: raise RuntimeError(f"this video has things in it already ({', '.join(f'{i} on {t}' for t, i in other[:4])}{' and more' if len(other) > 4 else ''}): a plan builds into a new, empty video (tool videos, new)")
        marks = p0.get("markers", {}); clash = [f"{p['id']}_{k}" for p in self.parts for k, (t, _) in enumerate(p["beats"]) if f"{p['id']}_{k}" in marks and not (real(at := (marks[f"{p['id']}_{k}"] or {}).get("at")) and abs(at - t) < 1e-3)]
        if clash: raise RuntimeError(f"this video has markers of the same names at other seconds already ({', '.join(clash[:4])}): a plan builds into a new, empty video (tool videos, new)")
        calls = [c for c in [{"do": "style", "name": "headline", "font": "Arial Bold", "size": 104, "color": [255, 255, 255], "shadow": True},
                 {"do": "style", "name": "body", "font": "Arial", "size": 64, "color": [235, 235, 240], "shadow": True},
                 {"do": "style", "name": "label", "font": "Arial Bold", "size": 52, "color": [255, 255, 255], "label_box": {"color": [16, 18, 26], "opacity": 0.9, "corners": 18}},
                 {"do": "style", "name": "caption", "font": "Arial", "size": 44, "color": [220, 220, 228]}] if c["name"] not in p0.get("styles", {})]      # a style the video has keeps its own look
        files = g.get("media") or []; files = sorted(glob.glob(os.path.join(glob.escape(files), "*"))) if isinstance(files, str) else files; there = self.show.dr.p["resources"]; kind = {".mp4": "footage", ".mov": "footage", ".mkv": "footage", ".png": "image", ".jpg": "image", ".jpeg": "image", ".wav": "sound", ".mp3": "sound"}
        for f in files:
            i = re.sub(r"[^a-z0-9_]+", "_", os.path.splitext(os.path.basename(f))[0].lower()).strip("_"); t = kind.get(os.path.splitext(f)[1].lower())
            if t and i and i not in there: calls.append({"do": "bring_in", "id": i if i[0].isalpha() else "m_" + i, "file": f.replace("\\", "/"), "type": "music" if t == "sound" and "music" in i else t})
        for p in self.parts:
            calls += [{"do": "mark", "name": f"{p['id']}_{k}", "at": t} for k, (t, _) in enumerate(p["beats"])]
            if not any(i["id"] == p["todo"] for i in have.get("picture", [])): calls.append({"do": "add", "to": "picture", "kind": "scene", "id": p["todo"], "start": 0 if p["n"] == 1 else p["a"], "background": {"glow": [30, 34, 44], "strength": 0.3}, "parts": [{"id": f"{p['todo']}_text", "kind": "text", "style": "caption", "text": f"{p['id']}: to be built", "place": {"x": 540, "y": 960}}]})
        calls.append({"do": "end", "at": max(p["b"] for p in self.parts)}); ok, a = self.edit(calls, "Crew: Lay it out")
        if not ok: raise RuntimeError(a[:600])
        self.fresh(); return f"{len(self.parts)} parts, {sum(len(p['beats']) for p in self.parts)} beats as markers, {len(files)} media files, {self.plan()['total']:.1f} s", []

TYPICAL = {"check": 0.001, "review": 0.10, "explain": {"haiku": 0.01, "sonnet": 0.025, "opus": 0.08, "fable": 0.16}}       # measured on the two test videos (cache/gentest), dollars a job
def likely(jobs):
    """what a plan should cost, from the capability table and the typical cost of checks, explainers and the review"""
    cap = capability(); t = 0.0
    for j in jobs:
        if j["kind"] in ("check", "review"): t += TYPICAL[j["kind"]]
        elif j["kind"] == "explain": t += TYPICAL["explain"].get(j["model"], 0.1)
        elif j.get("model"):
            name = j["kind"] if j["kind"] in cap["kinds"] else cap.get("uses", {}).get(j["kind"]); c = cap["kinds"].get(name or "", {}).get("cells", {}).get(j["model"], {}).get(j.get("level"))
            t += (c[1] if c else 0.05) * 3                                     # the experiment's jobs were one effect; a part of a video is about three
    return t
def kinds_text():
    """the branches and who does each kind of job, for the main Claude"""
    K = kinds(); cap = capability(); out = ["BRANCHES (a part of the video gets one):"]
    out += [f"- {b}: {v['about']}" + (f"; jobs: {' -> '.join(j['kind'] for j in v['jobs'])}" if v.get("jobs") else f"; flow {v.get('flow')}") for b, v in K["branches"].items()]
    out.append("Between two parts with footage a transition job is added; it needs both neighbours. Per part a Haiku checker; one Opus final review; sound (if asked) needs all pictures.")
    out.append("WHO (cheapest model at its plateau, from crew/capability.json):")
    for k in K["kinds"]:
        if K["kinds"][k].get("tools"): m, l, why = who(k, cap); out.append(f"- {k}: {m} {l} ({why})")
    return "\n".join(out)
# --- the owner's workflow for a Short: slots, place, captions, fit (engine/crew_slots.py) ---
import crew_slots as _slots
_slots.attach(Run, Gives, Setup)
# --- the script checks by code and the stop for the side footage (engine/script_check.py) ---
import script_check as _script_check
_script_check.attach(Run, Gives)
