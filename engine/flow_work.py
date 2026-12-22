# What an agent of a skill of format 2 really does in a run (engine/flow.py): what it is told, in which form it answers, and the two kinds
# that are models: one good model (one small Claude Code, engine/crew.py Worker), and a crew (the same small job given out by a rule: one
# subagent per given file, or per part). The third kind, a tool, is code: engine/flow_tools.py, where also the code around an agent lives
# (what it is given, what runs before it, what looks at its answer).
# An agent that gives a "change" works on the video itself with the tools edit and look; its log is written by code from what it did.
# FLOW_STAND_IN (a JSON file, free checks only): no model is called, the answers come from the file or are made up from the names.
import os, re, sys, io, json, glob, time, difflib, threading, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import safe, diary, flow_skill as FS
from flow import Broke, Stopped, content, clock, own_words
ROOM = threading.Semaphore(4)                                                 # models at the same time on this PC (each takes about 300 MB)
BY_CODE = ("change", "log", "video", "sound")                                 # kinds an agent never writes as text
MARK = re.compile(r"^\s*=== ?([a-z][a-z0-9_]*)( ?: ?change)? ?===\s*$", re.M)
FRAME = ("\n\n---\nYou are the agent \"{name}\" of the workflow \"{skill}\", one step of making a video. The text above is your own skill: it was written with the owner and is your instructions. "
         "You get what the agents before you made; what you answer goes to the agents after you. Where the text above names a phase or an answer form, the job in the message says which one is wanted now.")

# ---------- what it is told ----------
def system(a, skill):
    t = a["instructions"].strip() or "(Your skill text is still empty: the owner will write it with you. Do your work as well as you can.)"
    if a["rules"]: t += "\n\n## What the owner taught you (these come first)\n" + "\n".join(f"- {r['text']}" for r in a["rules"])
    if a["checks"]: t += "\n\n## Check yourself before you answer\n" + "\n".join(f"- {c}" for c in a["checks"])
    return t + FRAME.format(name=a["name"], skill=skill)
def small(f): return f.lower().endswith((".md", ".txt", ".json", ".csv", ".srt")) and os.path.getsize(f) < 60_000
def own_things(a, skip=()):
    """its fixed resources and its examples: texts are given whole, other files by name and place"""
    out = []
    for what, L in (("YOUR OWN RESOURCE", a["fixed"]), ("AN EXAMPLE THE OWNER LIKES", a["examples"])):
        for x in L:
            if "fixed:" + x["name"] in skip: continue
            t = [x["text"]] if x.get("text") else []; F = FS.files_of({"files": [x["file"]]} if x.get("file") else x)
            t += [open(f, encoding="utf-8", errors="replace").read().strip() for f in F if small(f)]; far = [f for f in F if not small(f)]
            if far: t.append("Files: " + ", ".join(far[:80]))
            if t: out.append(f"{what}: {x['name']}\n" + "\n\n-----\n\n".join(t))
    return out
def told(q, c):
    if c.get("none"): return f"{q['name'].upper()}\n(none: the owner said to go without it, or nothing was asked for)"
    t = c["text"].strip(); F = c.get("files") or []
    return f"{q['name'].upper()}" + (f" ({q['about']})" if q.get("about") else "") + "\n" + (t or "(no words)") + (("\nFiles: " + ", ".join(F)) if F and q["kind"] in ("video", "sound") else "")
def diff(old, new):
    """what changed between two versions, line by line; '' when nearly all of it is new"""
    a, b = old.splitlines(), new.splitlines(); out = [l for l in difflib.unified_diff(a, b, lineterm="", n=0) if not l.startswith(("---", "+++", "@@"))]; t = "\n".join(("was: " if l[0] == "-" else "now: ") + l[1:] for l in out)
    return t if len(t) < 0.8 * (len(old) + len(new)) else ""
def texts_of(job): return [g for g in job.gives if job.run.Q[g]["kind"] not in BY_CODE]
def judging(job): return bool(job.agent["finds"]) and (job.passes or job.mode != "note")      # it looks for faults now; on a note about its own work it is an agent like any other
def work_of(job): return [g for g in texts_of(job) if not job.agent["finds"] or (own_words(job.run.Q[g]) and not job.passes)]      # what it writes itself; a review is put together from the faults it found
FOUND = "what_i_found"
def form(job, back=()):
    """the form of the answer"""
    Q, T = job.run.Q, work_of(job); name = lambda g: f"=== {g} ===   ({Q[g]['name']}{': ' + Q[g]['about'] if Q[g].get('about') else ''})"
    if judging(job):
        A = job.run.A; many = [i for i in back if len(A[i]["steps"]) > 1]; things = lambda i: "; its things: " + ", ".join(g for s in A[i]["steps"] for g in s["gives"]) if i in many else ""
        who = "; the agent is one of: " + ", ".join(f"{i} ({A[i]['name']}{things(i)})" for i in back) if back else ""
        js = "{\"issues\": [{" + ("\"agent\": \"<id>\", " if back else "") + ("\"thing\": \"<which of its things is wrong, or null>\", " if many else "") + "\"item\": \"<the thing in the video, if you know it>\", \"at\": <second of the video or null>, \"problem\": \"one sentence\", \"fix\": \"exactly what to change\"}], \"feedback\": \"a few plain sentences for the owner\"}" + who + ". No problem: an empty list."
        if not T: return "Answer with JSON only: " + js
        L = "\n".join(name(g) for g in T); again = all(job.earlier(g) for g in T)
        return (f"Answer in two parts. First your own work, {'only what has to change of it' if again else 'each thing whole'}, under its marker line:\n{L}\n" + ("What you do not name stays as it is.\n" if again else "")
                + f"Then what you found, as JSON in this form and nothing after it:\n=== {FOUND} ===\n{js}" + ("\nIf you send work back and cannot do your own work before it is corrected, leave your own work out: you are asked again when it has come back." if back and not again else ""))
    if not T: return "When you are done, answer in at most 5 short lines: what you did, and what you are unsure about."
    if not job.mode: return f"Answer with exactly {'these, each whole and each under its own marker line' if len(T) > 1 else 'this, whole, under its marker line'}, and nothing else:\n" + "\n".join(name(g) for g in T)
    return ("Keep your work: give only what has to change, and nothing else. For each one that changes, either the whole of it under its marker line:\n" + "\n".join(name(g) for g in T)
            + f"\nor, when only a few places change, only those places:\n=== {T[0]}: change ===\n<<<<\nthe words as they are now, copied exactly, enough of them to be there only once\n====\nthe words as they shall be\n>>>>\n(as many blocks as there are places)\nWhat you do not name stays word for word as it is. If nothing has to change, answer: === nothing ===")
def whom(job): return job.run.may_get_back(job.agent) if job.agent["finds"] == "send_back" and judging(job) or job.passes else ()
def message(job, seen, tools):
    """-> (text, pictures). seen: {resource id: version} this very agent knows already from its open conversation; None = a new one"""
    import flow_tools as T
    run, a, Q = job.run, job.agent, job.run.Q; text, pics = [], []; skip = {g["instead"] for g in a["gets"] if g.get("instead")} | set(x for g in a["gets"] for x in g.get("instead_of") or []); fresh = seen is None; seen = seen or {}
    if fresh: text += own_things(a, skip)
    mine = [g for s in a["steps"][:job.n] for g in s["gives"]]
    for x in job.used:
        c = job.read(x); new = seen.get(x) != job.used[x]
        if x in skip or not (new or x == job.step["after"]): continue
        text.append(("YOU MADE THIS IN AN EARLIER STEP\n" if x in mine else "") + told(Q[x], c) if x != job.step["after"] else "THE OWNER APPROVED THIS. NOT ONE WORD OF IT MAY CHANGE\n" + told(Q[x], c))
    for g in a["gets"]:                                                        # what code puts together for it; "live": the video as it is now, told anew each time
        if g.get("step") not in (None, job.n) or not (fresh or g.get("live") or any(x in job.used and seen.get(x) != job.used[x] for x in [g.get("instead"), *(g.get("instead_of") or [])])): continue
        v = T.get(g["give"], job)
        if isinstance(v, tuple): text.append(v[0]); pics += v[1]
        elif isinstance(v, list): pics += v
        elif v: text.append(v)
    before = T.before(job)
    if before: text.append("WHAT CODE DID AND FOUND BEFORE YOU\n" + before)
    if job.mode or job.again:
        for g in job.gives:
            c = job.earlier(g)
            if c and c["text"].strip() and (Q[g]["kind"] != "change" or "log" not in [Q[x]["kind"] for x in job.gives]): text.append(f"YOUR EARLIER WORK: {Q[g]['name']} (as it is now)\n" + T.earlier(job, g, c))
    if job.mode:
        for x in job.used:
            o = job.was(x)
            if o: d = diff(o["text"], job.read(x)["text"]); text.append(f"WHAT CHANGED IN {Q[x]['name'].upper()}\n" + (d or "Nearly all of it is new: read it as it is now."))
    if job.missing: text.append("NEW: you are asked for this too now: " + ", ".join(Q[g]["name"] for g in job.missing if g in Q))
    if job.problems: text.append("A REVIEWER SENT YOUR WORK BACK. CORRECT EXACTLY THESE\n" + "\n".join("- " + (f"at {p['at']} s: " if p.get("at") is not None else "") + (f"{p['item']}: " if p.get("item") else "") + str(p["problem"]) + (f" What to do: {p['fix']}" if p.get("fix") else "") + (" (It may be about another step of your work, which is asked too: then change nothing here.)" if p.get("shared") else "") for p in job.problems))
    if job.left: text.append(unmended(job))
    if job.notes: text.append("THE OWNER'S NOTE\n" + "\n".join(f"- on {Q[x['on']]['name']}" + (f", at {clock(x['at'])} ({x['at']} s of the video)" if x.get("at") is not None else "") + f": {x['text']}" for x in job.notes))
    todo = f"YOUR JOB NOW: {'; '.join(job.step['works']) or 'your step'}."
    if job.passes: todo = "YOUR JOB NOW: the owner wrote a note on what you looked at. You change nothing yourself. Say whose work each note is about: one issue for each, with that agent, the second, the owner's wish in \"problem\" and exactly what to change in \"fix\"."
    elif job.mode == "note": todo += " Your work is done already. Change only what the owner's note touches."
    elif job.mode == "adjust": todo += " Your work is done already. Keep it, and change only what follows from " + ("what was sent back" if job.problems else "what changed above") + "."
    elif job.again: todo += " The owner wants this done once more from the start; your earlier work is above" + (" and its things are still in the video: take out what you replace." if "edit" in tools else ".")
    if "edit" in tools: todo += " You work on the video itself, with the tool edit. Touch only what is yours: the voice, the timing and other agents' things stay as they are."
    if job.step["after"] and not job.mode: todo += f" The owner has approved {Q[job.step['after']]['name']}: now comes only what follows it."
    return "\n\n".join(text + [todo + "\n" + form(job, whom(job))]), pics

def unmended(job): return "YOU SENT THIS BACK AND IT CAME BACK UNCHANGED. Name again what must still be corrected, and let go what you accept\n" + "\n".join(f"- {x['who']}: {x['problem']}" + (f" It said: {x['said']}" if x.get("said") else "") for x in job.left)

# ---------- what it answers ----------
class BadAnswer(ValueError): pass
def bare(t): return re.sub(r"^\s*```\w*\s*\n|\n\s*```\s*$", "", t.strip()).strip()
def patched(old, block):
    P = re.findall(r"^<<<<[^\n]*\n(.*?)\n====[^\n]*\n(.*?)\n?>>>>", block, re.M | re.S)
    if not P: raise BadAnswer("a change needs its blocks: <<<<, the words as they are, ====, the new words, >>>>")
    for a, b in P:
        n = old.count(a)
        if n != 1: raise BadAnswer(f"these words are there {n} times, not once: \"{a[:120]}\"")
        old = old.replace(a, b)
    return old
def parse(job, answer):
    """-> {resource id: text} of what it gave"""
    T, out = work_of(job), {}; M = list(MARK.finditer(answer))
    if not T: return out
    if any(m[1] == "nothing" for m in M) or (job.mode and re.match(r"\W*nothing\b.{0,40}$", bare(answer), re.I | re.S)): return out
    if not M:
        if len(T) == 1 and not job.mode and bare(answer) and "<<<<" not in answer: return {T[0]: bare(answer)}
        raise BadAnswer("no marker line was found (=== <name> ===)")
    out = blocks(job, answer, T, M); lack = lacks(job, out)
    if lack: raise BadAnswer("missing: " + ", ".join(lack))
    return {g: t for g, t in out.items() if t.strip()}
def lacks(job, out): return [g for g in work_of(job) if not out.get(g, "").strip() and not (job.earlier(g) or {}).get("text")]
def blocks(job, answer, T, M):
    out = {}
    for m, n in zip(M, M[1:] + [None]):
        t = answer[m.end():n.start() if n else len(answer)]
        if m[1] not in T: continue
        if m[2]:
            c = {"text": out[m[1]]} if m[1] in out else job.earlier(m[1])
            if not c: raise BadAnswer(f"{m[1]} is not there yet, so it is needed whole")
            out[m[1]] = patched(c["text"], t)
        else: out[m[1]] = bare(t)
    return out
def read(job, answer):
    """-> ({resource id: text}, the faults it found, its words for the owner)"""
    if not judging(job): return parse(job, answer), [], ""
    T, W = texts_of(job), work_of(job); mine = {}
    if W:                                                                      # its own work, then the faults
        at = next((m for m in MARK.finditer(answer) if m[1] == FOUND), None) or re.search(r'(?:```\w*\s*)?\{\s*"(?:issues|feedback)"', answer); words, answer = (answer[:at.start()], answer[at.start():]) if at else (answer, ""); M = list(MARK.finditer(words))
        mine = blocks(job, words, W, M) if M else {W[0]: bare(words)} if len(W) == 1 and bare(words) and not job.earlier(W[0]) else {}; mine = {g: t for g, t in mine.items() if t.strip()}
    issues, said = issues_of(answer) if not W or "{" in answer or not mine else ([], ""); lack = lacks(job, mine)
    if lack and not job.run.sends(job.agent, issues): raise BadAnswer(f"missing: {', '.join(lack)}. Nothing goes back to anybody now, so your own work is needed whole")
    return {**{g: readable(issues, said) for g in T if g not in W and not own_words(job.run.Q[g])}, **mine}, issues, said
def issues_of(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    try: d = json.loads(m[0]) if m else None
    except ValueError: d = None
    if not isinstance(d, dict) or not isinstance(d.get("issues"), list): raise BadAnswer("the answer is not the JSON that was asked for")
    return [x for x in d["issues"] if isinstance(x, dict) and x.get("problem")], str(d.get("feedback") or "")

# ---------- free checks: an agent without a model ----------
class StandIn:
    """answers from the file of FLOW_STAND_IN: {"<agent>.<n>[:note|:adjust|:again]" or "<agent>": answer or [answers one after the other]}; an answer is a text, or
    {"text", "edit": [calls], "fail": why}. What the file does not name is made up from the names of the things it gives"""
    used = {}
    def __init__(self, job, spec): self.job, self.spec, self.worth, self.use = job, spec, 0.0, {}
    def ask(self, text, pics=()):
        job = self.job; t0 = time.time(); self.worth += 0.01; stop = float(os.environ.get("FLOW_STAND_IN_WAIT") or 0)
        while time.time() - t0 < stop: job.check(); job.tell("Works", (time.time() - t0) / stop); time.sleep(0.05)
        a = self.of(job, self.spec)
        if isinstance(a, dict):
            if a.get("fail"): raise RuntimeError(a["fail"])
            if a.get("edit"):
                ok, s = job.run.maker.edit(job.run, job.agent["id"], a["edit"])
                if not ok: raise RuntimeError(f"stand-in edit: {s[:300]}")
            a = a.get("text")
        if a is not None: return a if isinstance(a, str) else json.dumps(a)
        T = [g for g in work_of(job) if job.mode != "note" or g in job.targets]; mine = "\n".join(f"=== {g} ===\n(stand-in) {job.run.Q[g]['name']}, {job.mode or 'first'} {uuid_()}" for g in T)
        if judging(job): return (mine + f"\n=== {FOUND} ===\n" if mine else "") + json.dumps({"issues": [], "feedback": "stand-in: nothing found"})
        return mine or "stand-in: done"
    @classmethod
    def of(cls, job, spec):
        for k in (f"{job.key}:again" if job.again else "", f"{job.key}:{job.mode}", job.key if job.mode in ("", "adjust") else "", job.agent["id"] if not job.mode else ""):
            if k and k in spec:
                a = spec[k]
                if isinstance(a, list): n = cls.used[(id(job.run), k)] = cls.used.get((id(job.run), k), -1) + 1; a = a[min(n, len(a) - 1)]
                return a
    def close(self): pass
def uuid_(): import uuid; return uuid.uuid4().hex[:6]
def stand_in():
    f = os.environ.get("FLOW_STAND_IN")
    return json.load(open(f, encoding="utf-8")) if f else None

# ---------- the makers ----------
class Maker:
    """does the steps of one video's run. host: the app (worker(who, agent, heard), show(run), edit(run, calls, who), look)"""
    def __init__(self, host): self.host, self.open, self.guard, self.spec, self.bench = host, {}, threading.RLock(), stand_in(), None      # open: an agent's conversation that goes on {agent id: {"w", "seen"}}
    def __call__(self, job):
        import flow_tools as T
        a = job.agent; tool = job.step.get("tool") or (a["tool"] if a["kind"] != "one" else None)
        if tool or a["kind"] == "tool":
            if self.spec is not None and tool not in self.spec.get("real", []): return self.fake(job)
            if not tool: raise Broke("no tool is chosen for this box; there are: " + ", ".join(T.TOOLS), True)
            if tool not in T.TOOLS: raise Broke(f"the app has no tool '{tool}'; there are: " + ", ".join(T.TOOLS), True)
            t = T.TOOLS[tool]; T.unknown(job, True)
            if (job.notes or job.problems) and not t.get("notes"):
                if a["kind"] == "crew" and a["model"] and texts_of(job): return self.one(job)          # a crew's text that code put together: its model changes what the words touch
                if job.notes: return {"unread": "this is made by code, which cannot read a note. Write it on " + " or ".join(job.run.Q[x]["name"] for x in job.used)}
            return t["fn"](job, self)
        T.unknown(job)
        if any(job.run.Q[g]["kind"] == "sound" for g in job.gives if g in job.run.Q): raise Broke("a sound is never made by a model: let the Voice maker give it, or a resource of the skill", True)
        return self.crew(job) if a["kind"] == "crew" else self.one(job)
    def hears(self, a, n, Q, faults=False):
        """can words change what this step gives? faults: a reviewer's words, which no tool reads"""
        import flow_tools as T
        s = a["steps"][n]; tool = s.get("tool") or (a["tool"] if a["kind"] != "one" else None)
        if not tool and a["kind"] != "tool" or a["kind"] == "crew" and a["model"] and any(Q[g]["kind"] not in BY_CODE for g in s["gives"] if g in Q): return True
        return not faults and bool((T.TOOLS.get(tool) or {}).get("notes"))
    def fake(self, job):
        """a tool in a free check"""
        a = StandIn(job, self.spec); t = a.ask(""); job.spend(a.worth); d = {}
        for m, n in zip(M := list(MARK.finditer(t)), M[1:] + [None]): d[m[1]] = bare(t[m.end():n.start() if n else len(t)])
        return {g: content(d.get(g) or f"(stand-in) {job.run.Q[g]['name']} {uuid_()}") for g in job.gives if job.mode != "note" or g in job.targets}
    # ---------- the video ----------
    def tools_of(self, job):
        """what it may use: the video itself when it gives a change (or makes the video), the eyes when it looks at one"""
        a, Q = job.agent, job.run.Q; K = [Q[g]["kind"] for g in job.gives]
        if "change" in K or ("video" in K and not a["finds"]): return ["edit", "look"]
        if a["tools"] is not None: return [t for t in a["tools"] if t == "look"]
        return ["look"] if "video" in K or any(Q[x]["kind"] in ("video", "change") and self.has_picture(job.run) for x in a["reads"]) else []
    def has_picture(self, run): s = self.host.show(run); return bool(s and s.plan)
    def edit(self, run, aid, calls):
        """an agent changes the video (its tool edit): only while it works and only when its step gives a change. What it did goes into its log"""
        with run.lock:
            j = next((j for j in run.jobs.values() if j.agent["id"] == aid and not j.halt.is_set()), None)
            if not j: raise PermissionError("this agent is not at work now")
            if "edit" not in self.tools_of(j): raise PermissionError("this agent does not change the video")
            name = j.agent["name"]
        ok, s, items = self.host.edit(run, calls, name)
        if ok and items: self.keep(run, aid, items)
        if self.bench: self.bench.logged(f"Crew: {name}", calls, ok)
        return ok, s
    def keep(self, run, aid, items):
        """items: {id: added | changed | removed, ...} of one edit -> what this agent has done to the video, over all its rounds"""
        with run.lock:
            t = run.d.setdefault("touched", {}).setdefault(aid, {}); new = run.d.setdefault("edits", {}); new[aid] = new.get(aid, 0) + 1
            for i, did in items.items():
                if did == "removed" and t.get(i) == "added": t.pop(i)
                elif did == "removed" or i not in t or t[i] == "removed": t[i] = did
    def log(self, run, aid):
        """the log of an agent's changes, by code: every thing it added, changed or took out, with its seconds"""
        t = (run.d.get("touched") or {}).get(aid) or {}; s = self.host.show(run); rows = []
        if s and s.plan:
            pr = s.dr.proj
            for i, did in t.items():
                if did == "removed": rows.append((1e9, f"- took out {i}")); continue
                if i not in pr.items: continue
                a, b = pr.span(i); it = pr.items[i]; on = pr.parent.get(i) or pr.track.get(i) or ""
                on = on["id"] if isinstance(on, dict) else on; what = it.get("text") or it.get("resource") or it.get("style") or ""; rows.append((a, f"- {a:.2f}-{b:.2f} s: {did} {i} ({it['kind']}{', ' + str(what)[:60] if what else ''}{', on ' + str(on) if on else ''})"))
            many = {}                                                          # a hundred captions are one line
            for i, did in t.items():
                if did != "removed" and i in pr.items: many.setdefault((did, pr.items[i]["kind"], re.match(r"[a-z]+_?", i)[0] if re.match(r"[a-z]+_?", i) else i), []).append(i)
            for (did, kind, first), I in many.items():
                if len(I) > 15: gone = tuple(f"- {pr.span(i)[0]:.2f}-{pr.span(i)[1]:.2f} s: {did} {i} (" for i in I); rows = [r for r in rows if not r[1].startswith(gone)] + [(min(pr.span(i)[0] for i in I), f"- {min(pr.span(i)[0] for i in I):.2f}-{max(pr.span(i)[1] for i in I):.2f} s: {did} {len(I)} things of the kind {kind}, {I[0]} to {I[-1]}")]
        else: rows = [(0, f"- {did} {i}") for i, did in t.items()]
        return "\n".join(l for _, l in sorted(rows)) or "- nothing changed"
    def by_code(self, job, said=""):
        """the change, the log and the video an agent gives: what the project is now"""
        run, out = job.run, {}; aid = job.agent["id"]; show = self.host.show(run); at = None
        for g in job.gives:
            k = run.Q[g]["kind"]
            if k in ("change", "video", "log"):
                t = self.log(run, aid) if k != "video" or not job.agent["finds"] else ""
                if show and at is None:
                    from changes import History
                    h = History(show.dir); at = h.steps[h.at]["p"] if h.at >= 0 else ""
                n = (run.d.get("edits") or {}).get(aid, 0); out[g] = content(t + (f"\n{job.agent['name']}: {said.strip()}" if said.strip() and k != "video" else "") if k == "log" else t or said, [], {"edits": n, "project": at} if k == "video" else {"edits": n})
                old = job.earlier(g)
                if job.mode and old and k != "video" and (old.get("data") or {}).get("edits") == n: out.pop(g)      # it changed nothing this time
        return out
    # ---------- one model ----------
    def worker(self, job, tools, turns=None, prompt=None, who=None):
        """-> a conversation with a model; the run can end it at once"""
        a = job.agent; job.check()
        if self.spec is not None: return StandIn(job, self.spec)
        def heard(o):
            if o.get("type") != "assistant" or job.halt.is_set(): return
            from chat import in_words
            for c in o["message"].get("content", []):
                if c.get("type") == "tool_use":
                    try: job.tell(in_words(c["name"], c.get("input") or {}) or "Works")
                    except Stopped: return
        d = {"id": a["id"], "title": a["name"], "model": a["model"] or "sonnet", "effort": a.get("effort") or "high", "tools": tools, "turns": turns or (60 if "edit" in tools else 12), "prompt": prompt or system(a, job.run.d.get("skill"))}
        return self.host.worker(who or f"Flow {json.dumps([job.run.name, a['id']], ensure_ascii=False)}", d, heard)
    def talk(self, job, w, text, pics=()):
        """one question -> the answer; paid at once, kept beside the run"""
        kill = w.close; job.procs.append(kill); d = os.path.join(job.run.folder, "flow", "asked"); os.makedirs(d, exist_ok=True)
        with self.guard:
            k = len(glob.glob(os.path.join(glob.escape(d), job.key + " *.txt"))) + 1
            try:
                with open(os.path.join(d, f"{job.key} {k:03d}{' ' + job.mode if job.mode else ''}.txt"), "w", encoding="utf-8") as h: h.write(text + (f"\n\n[{len(pics)} pictures]" if pics else ""))
            except OSError: pass
        before = w.worth
        try:
            while not ROOM.acquire(timeout=0.5): job.check()
            try: job.check(); return w.ask(text, pics)
            finally: ROOM.release()
        except RuntimeError as e:
            job.check(); lim = safe.limit_in(str(e)) if safe.LIMIT.search(str(e)) else None
            if lim: raise lim
            raise
        finally:
            job.spend(w.worth - before); job.procs.remove(kill)
            if self.spec is None: diary.note("flow job", video=job.run.name, skill=job.run.d.get("skill"), branch=job.run.d.get("branch"), step=job.key, mode=job.mode, model=job.agent["model"], worth=round(w.worth - before, 4), tokens=w.use)
    def shut(self, aid=None):
        with self.guard:
            for i in [aid] if aid else list(self.open):
                x = self.open.pop(i, None)
                if x: x["w"].close()
    def one(self, job):
        import flow_tools as T
        run, a = job.run, job.agent; why = T.nothing(job)
        if why: return {**{g: content(why) for g in job.gives if not job.earlier(g)}, "said": why, **({"issues": []} if judging(job) else {})}
        tools = self.tools_of(job)
        with self.guard: s = self.open.get(a["id"])
        if s and (not self.alive(s["w"]) or s["tools"] != tools or s["prompt"] != system(a, run.d.get("skill"))): self.shut(a["id"]); s = None
        text, pics = message(job, s["seen"] if s else None, tools); long = len(system(a, run.d.get("skill")))
        if not s:
            prompt = None
            if long > 24000: prompt = "Your instructions are the first part of the first message." + FRAME.format(name=a["name"], skill=run.d.get("skill")); text = "YOUR INSTRUCTIONS\n" + system(a, run.d.get("skill")) + "\n\n" + text      # Windows: a command line has an end
            s = {"w": self.worker(job, tools, prompt=prompt), "seen": {}, "tools": tools, "prompt": system(a, run.d.get("skill"))}
            with self.guard: self.open[a["id"]] = s
        if isinstance(s["w"], StandIn): s["w"].job = job
        try:
            answer = self.talk(job, s["w"], text, pics); s["seen"].update(job.used); out, issues, said = self.understood(job, s["w"], answer)
        except BaseException: self.shut(a["id"]); raise
        rest = a["steps"][job.n + 1:]                                          # it stays open only while it will be asked again after the owner's yes
        if not rest or not rest[0]["after"]: self.shut(a["id"])
        res = {g: content(t, none=self.asks_nothing(run, g, t)) for g, t in out.items()}; res.update({g: content(readable(issues, said), data={"waiting": True}) for g in (lacks(job, out) if judging(job) else [])}); res.update(self.by_code(job, readable(issues, said) if judging(job) else "" if texts_of(job) else answer))
        res["said"] = said or ("" if texts_of(job) else answer)
        if judging(job): res["issues"] = issues
        return res
    def alive(self, w): return isinstance(w, StandIn) or not hasattr(w, "p") or w.p.poll() is None
    def asks_nothing(self, run, g, t):
        from flow import is_none
        return any(q.get("asked_by") == g for q in run.Q.values()) and is_none(t)
    def understood(self, job, w, answer):
        """the answer in its parts; one that does not have the form, or that code finds wrong, goes back once"""
        import flow_tools as T
        for k in (0, 1, 2):
            try: out, issues, said = read(job, answer); bad = None
            except BadAnswer as e: bad = str(e)
            if bad:
                if k == 2: raise Broke(f"its answer did not have the form that was asked for ({bad})")
                answer = self.talk(job, w, f"Your answer could not be read: {bad}. Give it again.\n" + form(job, whom(job))); continue
            wrong = T.check(job, out) if out and k == 0 else []
            if not wrong: break
            job.tell("Corrects what code found"); was = job.mode, job.earlier; full = dict(out); job.mode = job.mode or "adjust"; job.earlier = lambda g, o=was[1]: content(full[g]) if g in full else o(g)      # it changes what it has just written
            try:
                answer = self.talk(job, w, "Code looked at your answer. Correct exactly these:\n" + "\n".join(f"- {x}" for x in wrong[:20]) + "\n\n" + form(job, whom(job)))
                try: new, i2, s2 = read(job, answer); out = {**full, **new}; issues, said = (i2, s2) if i2 or s2 else (issues, said)
                except BadAnswer as e: print("flow: the correction could not be read", e, flush=True); out = full
            finally: job.mode, job.earlier = was
            break
        return T.finishing(job, out), issues, said
    # ---------- a crew: the same small job given out ----------
    def units(self, job):
        """who gets what, by the crew's rule: one subagent per given file, per part, line or row of a text, or per whatever the rule names, when the headings of a text name it too
        -> [(name, text, files)]. job.shared: what everybody gets; job.why: what of the rule could not be followed, in plain words"""
        a, Q = job.agent, job.run.Q; crew = a["crew"] or {}; rule = f"{crew.get('rule', '')} {crew.get('size', '')}".lower(); C = [(x, job.read(x)) for x in job.used]; F = [(x, f) for x, c in C if x in a["reads"] for f in c.get("files") or []]; holds = {x for x, _ in F}; why = []
        W = [(x, c) for x, c in C if x not in holds and (c["text"].strip() or c.get("files"))]; cuts = [(x, c["text"].strip()) for x, c in W if x in a["reads"] and not c.get("none") and c["text"].strip()]; n, word = unit_of(rule); stem = word[:-1] if word.endswith("s") and len(word) > 3 else word
        def everybody(skip=(), files=False): return "\n\n".join(told(Q[x], c) for x, c in (C if files else W) if x not in skip and (c["text"].strip() or c.get("files")))
        job.shared, job.why = "", ""
        if F and not (stem in BY_SHAPE and cuts):                              # one subagent per given file
            if stem not in A_FILE and not any(stem and re.search(rf"(?<![a-z]){stem}", f"{Q[x]['name']} {x}", re.I) for x in holds): why.append(self.cannot(crew, stem, "so each file got one subagent"))
            job.shared = everybody(); job.why = " ".join(why); return [(f"{x}_{k} = {os.path.basename(f)}", f"{Q[x]['name']} {k} of {len(F)}: {os.path.basename(f)}", [f]) for k, (x, f) in enumerate(F, 1)]
        at, before, L = None, "", []
        if stem in BY_SHAPE:
            shape = in_lines if stem == "line" else in_rows if stem in BY_ROW else in_parts; tried = [(x, *shape(t)) for x, t in cuts]
            best = next((y for y in tried if len(y[2]) > 1 and stem != "line" and re.search(r"^##+ ", dict(cuts)[y[0]], re.M)), None) or next((y for y in tried if len(y[2]) > 1), None) or (tried[0] if tried else None)
            if best: at, before, L = best
            others = [y[0] for y in tried if y[0] != at and len(y[2]) > 1]
            if others: why.append(f"I read more than one text, so I gave out {Q[at]['name']} piece by piece; everybody got {', '.join(Q[x]['name'] for x in others)} whole.")
        elif stem:
            for x, t in cuts:
                before, L = by_name(t, stem)
                if L: at = x; break
            if not L:                                                          # no heading names it, but a whole list may be a list of them
                for x, t in cuts:
                    if re.search(rf"(?<![a-z]){stem}", f"{Q[x]['name']} {x}", re.I) and len(in_rows(t)[1]) > 1: at = x; before, L = in_rows(t); break
        if not L:
            whole = cuts[0][1] if len(W) == 1 and cuts else everybody(files=bool(F)); big = len(whole) > 60000; L = in_parts(whole)[1] if big else [whole]
            why.append(self.cannot(crew, stem, f"so it was cut by its length into {len(L)}" if big else "so one subagent did all of it"))
        else:
            job.shared = "\n\n".join(t for t in (everybody((at,), bool(F)), f"{Q[at]['name'].upper()}, WHAT STANDS BEFORE ITS PARTS\n{before}" if before else "") if t)
            if n > 1: L = ["\n\n".join(L[i:i + n]) for i in range(0, len(L), n)]
            m = re.search(rf"\b{re.escape(word)}\s+((?:with|that|which|whose|only|named)\b[^;.|]*)", rule) or re.search(r"\b(only rows[^;.|]*)", rule)
            if m: why.append(f"I cannot tell from {Q[at]['name']} which {many(stem)} the rule means by \"{m[1].strip()}\", so every one got a subagent; each was told the rule.")
        if len(L) > MOST:
            k = len(L)
            while len(L) > MOST: L = ["\n\n".join(L[i:i + 2]) for i in range(0, len(L), 2)]
            why.append(f"There are {k} pieces, more than the {MOST} subagents one step may have, so neighbours shared one.")
        job.why = " ".join(why); return [(f"part {k}", (f"PART {k} OF {len(L)}\n" if len(L) > 1 else "") + t, []) for k, t in enumerate(L, 1)]
    def cannot(self, crew, stem, then):
        r = str(crew.get("rule") or "").strip()
        if not r: return f"No rule says how my work is divided, {then}."
        return f"My rule says \"{r[:200]}\", but " + (f"I cannot find the {many(stem)} in what I read, {then}. They are found when each has a heading that names it, like \"## {stem.capitalize()} 1\"." if stem else f"I cannot read from it how to divide the work, {then}. It can say: one subagent per part.")
    def crew(self, job):
        import flow_tools as T
        a, run = job.agent, job.run
        if job.passes: return self.one(job)                                    # his note on a review: whose work is it about? One question, not one for each subagent
        U = self.units(job); J = (a["crew"] or {}).get("jobs") or [{"name": "", "text": ""}]; kept = run.d.setdefault("crews", {}).setdefault(job.key, {}); done, out, wrong = [0], {}, []; G = texts_of(job); edits = "edit" in self.tools_of(job); tools = ["edit", "look"] if edits else [t for t in a["tools"] or [] if t == "look"]
        todo = [(u, j) for u in U for j in J]; gone = [f for u in U for f in u[2] if not os.path.isfile(f)]; room = threading.Semaphore(8)
        if gone: raise Broke(f"the file is not there any more: {gone[0]}", True)
        code = T.before(job); more = [v if isinstance(v, tuple) else ("", v) if isinstance(v, list) else (v, []) for v in (T.get(g["give"], job) for g in a["gets"] if g.get("step") in (None, job.n))]; shared = "\n\n".join(t for t in (job.shared, *(m[0] for m in more), f"WHAT CODE DID AND FOUND BEFORE YOU\n{code}" if code else "") if t); eyes = [p for m in more for p in m[1]]
        same = "|" + safe_hash(job.shared) if job.shared else ""                # what everybody gets changed: every piece looks again
        marks = {id(u): (f"{u[2][0]}|{os.path.getmtime(u[2][0])}" if u[2] else safe_hash(re.sub(r"\APART \d+ OF \d+\n", "", u[1]))) + same for u in U}; key = lambda u, j: f"{j['name']}|{marks[id(u)]}"
        about = self.about(U, [n["text"] for n in job.notes] + [" ".join(str(p.get(x) or "") for x in ("item", "problem", "fix")) for p in job.problems]); every = job.again or job.missing
        full = lambda had: had is not None and all(g in had for g in G) and bool(G or had.get("_done"))
        def do(u, j):
            k = key(u, j); had = kept.get(k)
            if full(had) and not every and not (job.left and had.get("_issues")) and (not (job.notes or job.problems) or about is not None and id(u) not in about): out[k] = had; done[0] += 1; return      # this one did not change, and no word is about it: not done, not paid again
            w = None
            try:
                with room:
                    w = self.worker(job, tools, turns=None if edits else 8); x = StepOf(job, had); pics = list(eyes) + (T.pictures(u[2], job) if u[2] and self.spec is None else []); mine = {g: t for g, t in (had or {}).items() if not g.startswith("_")}
                    body = "\n\n".join(own_things(a) + ([shared] if shared else []) + [u[1]] + ([T.seen_words(u[2])] if u[2] and self.spec is None else [])
                        + ([f"YOUR EARLIER WORK\n" + "\n".join(f"=== {g} ===\n{t}" for g, t in mine.items())] if mine else []) + ([f"THE OWNER'S NOTE (it may not touch your part: then nothing changes)\n" + "\n".join("- " + n["text"] for n in job.notes)] if job.notes else [])
                        + (["A REVIEWER SENT YOUR WORK BACK (it may not be about your part: then nothing changes)\n" + "\n".join("- " + (f"at {p['at']} s: " if p.get("at") is not None else "") + str(p["problem"]) + " " + str(p.get("fix") or "") for p in job.problems)] if job.problems else []) + ([unmended(job)] if job.left else [])
                        + [f"YOU ARE ONE OF A CREW. {(a['crew'] or {}).get('rule', '')}\nYOUR JOB NOW: " + (f"{j['name']}: {j['text']}".strip(": ") or "; ".join(job.step["works"])) + "." + (" You work on the video itself, with the tool edit, at the same time as the others of your crew. Touch only what belongs to your own part." if edits else "") + "\n" + form(x, whom(job))])
                    ans = self.talk(job, w, body, pics)
                    try: got, found, said = read(x, ans)
                    except BadAnswer as e: got, found, said = read(x, self.talk(job, w, f"Your answer could not be read: {e}. Give it again.\n" + form(x, whom(job))))
                out[k] = {**(had or {}), **got, "_done": 1, "_issues": found, "_said": said}
                with run.lock: kept[k] = out[k]; done[0] += 1
                job.tell(f"{done[0]} of {len(todo)} done", done[0] / len(todo))
            except Exception as e: wrong.append(e)
            finally: w and w.close()
        TH = [threading.Thread(target=do, args=x, daemon=True) for x in todo]; [t.start() for t in TH]
        for t in TH: t.join()
        job.check()
        if wrong: raise next((e for e in wrong if isinstance(e, (Stopped, safe.LimitReached))), None) or RuntimeError(f"{len(wrong)} of {len(todo)} subagents did not get through: {wrong[0]}")
        with run.lock: run.d["crews"][job.key] = {key(u, j): out[key(u, j)] for u, j in todo}
        res = {}; O = [out[key(u, j)] for u, j in todo]; issues = [x for o in O for x in o.get("_issues") or []]; said = " ".join(o["_said"].strip() for o in O if o.get("_said")); tell = job.why
        for g in G:                                                            # code puts the pieces together, in the order of the units
            P = [(u, j, out[key(u, j)].get(g, "").strip()) for u, j in todo]; t = P[0][2] if len(P) == 1 else "\n\n".join(f"## {u[0]}{': ' + j['name'] if j['name'] and len(J) > 1 else ''}\n{t}" for u, j, t in P if t)
            late = judging(job) and own_words(run.Q[g]) and any(not t for _, _, t in P); res[g] = content(readable(issues, said) if late else t, data={"waiting": True} if late else None, none=not late and self.asks_nothing(run, g, t))
        bad = T.check(job, {g: c["text"] for g, c in res.items()}) if G else []
        if bad: tell = (tell + "\n" if tell else "") + "Code looked at what my crew made together and found this, which is still in it:\n" + "\n".join(f"- {x}" for x in bad[:12])
        return {**res, **self.by_code(job, readable(issues, said) if judging(job) else ""), "said": said[:400] if judging(job) else "", **({"issues": issues} if judging(job) else {}), **({"tell": tell} if tell else {})}
    def about(self, U, words):
        """which subagents words are for: those whose file, heading or number they name; None: everybody (they name none of them, or speak of all)"""
        out = set()
        for t in words:
            hit = set()
            if re.search(r"\b(all|every|each|others?|whole|both|rest)\b", t, re.I): return None
            for k, u in enumerate(U, 1):
                h = "" if u[2] else re.sub(r"^#+\s*", "", next((l for l in u[1].splitlines() if l.startswith("#")), "")).strip(); m = re.match(r"[^\W\d]+(?: [^\W\d]+)? \d+", h); f = os.path.basename(u[2][0]) if u[2] else ""
                for name in {h, m[0] if m else "", f, os.path.splitext(f)[0], f"part {k}"}:
                    for x in re.finditer(rf"(?<!\w){re.escape(name)}(?!\w)", t, re.I) if len(name) > 2 else ():
                        if re.match(r"\s*(,|and|or|to|-|&|\u2013)\s*\d", t[x.end():], re.I): return None      # "scene 3 and 4": more than is named in full
                        hit.add(id(u))
            if not hit: return None
            out |= hit
        return out if words else None
MOST = 200                                                                    # subagents of one step
BY_ROW, BY_SHAPE, A_FILE = ("row", "item", "entry", "piece", "point"), ("row", "item", "entry", "piece", "point", "line", "part", "paragraph", "section"), ("file", "clip", "video", "recording", "picture", "photo", "image", "sound", "take")
def many(stem): return stem[:-1] + "ies" if stem.endswith("y") and stem[-2:-1] not in "aeiou" else stem + "s"
def unit_of(rule):
    """a crew's rule -> (how many at a time, the word for what one subagent gets, or "")"""
    m = re.search(r"\bper (?:(\d+) )?(?:given |single |new |whole )?([a-z]+)", rule) or re.search(r"\b(?:for )?(?:each|every) (?:(\d+) )?(?:given |single |new |whole )?([a-z]+)", rule) or re.search(r"\ba()? (part|paragraph|section)\b|\binto() (parts)\b", rule)
    g = [x for x in m.groups() if x] if m else []; return (int(g[0]) if len(g) > 1 else 1, g[-1]) if g else (1, "")
def in_parts(t):
    """-> (what stands before the first part, the parts): by headings, else by empty lines"""
    L = [p for p in re.split(r"\n(?=##+ )", t) if p.strip()]
    if len(L) > 1: return ("", L) if re.match(r"##+ ", L[0]) else (L[0], L[1:])
    return "", [p for p in re.split(r"\n\s*\n", t) if p.strip()]
def in_lines(t): return "", [l for l in t.splitlines() if l.strip()]
def in_rows(t):
    """a list: by headings, else by its points (with what is written under each), else line by line"""
    if len(re.findall(r"^##+ ", t, re.M)) > 1: return in_parts(t)
    L = re.split(r"\n(?=(?:[-*]|\d+[.)]) )", "\n" + t); L = [L[0].strip()] + [x for x in L[1:] if x.strip()]
    return (L[0], L[1:]) if len(L) > 2 else in_lines(t)
def by_name(t, stem):
    """by the headings that name it ("## Scene 1"); every other text under a heading as high, or before them, belongs to everybody"""
    H = [(m.start(), len(m[1]), bool(re.search(rf"(?<![a-z]){re.escape(stem)}(s|es)?(?![a-z])", m[2], re.I))) for m in re.finditer(r"^(#+) +(.*)$", t, re.M)]; own = [h[1] for h in H if h[2]]
    if not own: return "", []
    top = min(own); cut = [(p, yes and lev == top) for p, lev, yes in H if lev <= top]; ends = [p for p, _ in cut[1:]] + [len(t)]; first = t[:cut[0][0]].strip()
    return "\n\n".join(x for x in [first] + [t[p:e].strip() for (p, yes), e in zip(cut, ends) if not yes] if x), [t[p:e].strip() for (p, yes), e in zip(cut, ends) if yes]
def safe_hash(t): import hashlib; return hashlib.sha1(t.encode("utf-8")).hexdigest()[:12]
class StepOf:
    """a job as one subagent sees it: its earlier work is only its own piece"""
    passes = False
    def __init__(self, job, had): self.run, self.agent, self.gives, self.mode, self.step, self.had = job.run, job.agent, job.gives, job.mode if had else "", job.step, had or {}
    def earlier(self, g): return content(self.had[g]) if g in self.had else None
def readable(issues, said):
    """a review for the owner's eyes"""
    return "\n".join([said.strip()] * bool(said.strip()) + [f"- " + (f"{x['at']} s, " if x.get("at") not in (None, "") else "") + (f"{x['agent']}: " if x.get("agent") else "") + str(x["problem"]) + (f" -> {x['fix']}" if x.get("fix") else "") for x in issues]) or "Nothing found."
