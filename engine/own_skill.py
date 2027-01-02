# AN AGENT'S OWN PART OF ITS SKILL (30 December 2026, the owner's word: a skill comes from the work the agent has done). A skill has two parts:
#   the person's   `instructions` and `rules` in the workflow: what the work is, what they want, their rules. The agent cannot change it.
#   its own        how it does the work. After the end of a video each agent that worked writes it whole, new, within LIMIT letters (the box Update of the drawing: structure.whole adds it, it connects to nothing).
# Kept in the project, <project>\Code\<agent>\skill.json: every version, what changed, what the video cost, and the program that belonged to it, so that he can go back.
#   work.py beside it: what was the same in two videos, handed over as one program. Code runs it before the agent; does all fit, no model is called.
# The agent gets its steps and credits from code (did, below: read from the talk Claude Code keeps), since it cannot see its own waste.
import os, re, sys, json, glob, time, shutil, datetime, copy, concurrent.futures
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import places, safe, hands, structure, programs, flow_skill as FS
OFF = os.environ.get("SKILLS_UPDATE") != "on"                                   # the owner, 2 January 2027: "Remove the self updating function temporarily." Nothing starts after a video or a note, and the page says so; to bring it back: OFF = False. Its check turns it on for itself
LIMIT, FILE, PROGRAM, SIDE = 10_000, "skill.json", "work.py", 3                 # letters of its own part; how many agents write at the same time
SHOWN, SHORT = 42_000, 11_000                                                  # letters of the steps it is shown: of this video, and of the one before
MARK = re.compile(r"^===[ \t]*(person|skill|changed)[ \t]*===[ \t]*$", re.M)

# ---------- what is kept ----------
def file(project, aid): return places.project(project, places.CODE, aid, FILE)
def kept(project, aid): return safe.read_json(file(project, aid), None) or {"now": None, "versions": []}
def version(k, v=None): v = k["now"] if v is None else v; return next((x for x in k["versions"] if x["v"] == v), None)
def text(project, aid):
    x = version(kept(project, aid)); return x["text"] if x else ""
def program(project, aid): return places.project(project, places.CODE, aid, PROGRAM)
def plain(p): return os.path.abspath(p).replace("\\", "/")
def notes(project, aid):
    """notes that lie beside the skill in its workshop: from before there was one, or left behind"""
    d = places.project(project, places.CODE, aid); return [f for f in sorted(glob.glob(os.path.join(glob.escape(d), "*.md"))) if os.path.isfile(f) and os.path.basename(f) != hands.GUIDE]
def old_notes(project, aid): return "\n\n".join(f"{os.path.basename(f)}\n{open(f, encoding='utf-8', errors='replace').read().strip()}" for f in notes(project, aid))
def add(project, aid, old=False, **x):
    """one more version, and it holds from now on. old: the skill as it was before it had two parts, number 0"""
    k = kept(project, aid); v = 0 if old else max([y["v"] for y in k["versions"]], default=0) + 1; f = program(project, aid)
    x = {"v": v, "at": round(time.time()), **x, "program": open(f, encoding="utf-8", errors="replace").read() if os.path.isfile(f) else None}
    k["versions"].append(x); k["now"] = v; os.makedirs(os.path.dirname(file(project, aid)), exist_ok=True); safe.write_json(file(project, aid), k); return v
def back(project, aid, v):
    """he goes back to an earlier version: its text and its program hold again; the later ones stay to be looked at"""
    k = kept(project, aid); x = version(k, int(v))
    if not x: raise ValueError("there is no such version")
    f = program(project, aid)
    if x.get("program"): safe.write_text(f, x["program"])
    elif os.path.isfile(f): os.remove(f)
    if x.get("person") is not None: FS.apply(project, None, [{"op": "agent.set", "id": aid, "set": {"instructions": x["person"], "two_parts": x["v"] > 0}}], "an agent's skill as it was before")
    k["now"] = x["v"]; safe.write_json(file(project, aid), k); return x["v"]
def view(project, aid):
    """for its card: the part that holds, and a line for each version"""
    k = kept(project, aid); x = version(k)
    return {"text": x["text"] if x else "", "now": k["now"], "limit": LIMIT, "program": bool(x and x.get("program")), "versions": [{**{y: z.get(y) for y in ("v", "at", "video", "changed", "steps", "credits")}, "letters": len(z["text"]), "program": bool(z.get("program"))} for z in reversed(k["versions"])]}

# ---------- what it did, counted by code ----------
def talk(run, aid):
    """the file in which Claude Code keeps the talk in which it worked; also of a video that was made in another folder"""
    return record(run, aid, (run.d.get("talks") or {}).get(aid))
def record(run, aid, s):
    import memory
    if not s: return None
    home = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude"); L = [memory.place(os.path.join(run.folder, "Work", aid), s)] + glob.glob(os.path.join(glob.escape(home), "projects", "*", f"{glob.escape(str(s))}.jsonl"))
    return next((f for f in L if f and os.path.isfile(f)), None)
def _cut(s, n): s = " ".join(str(s).split()); return s if len(s) <= n else f"{s[:n * 2 // 3]} ... {s[-n // 3:]}"
def tried(f, since):
    """did it run its program after this second, to its end (0: all done; 1: it hands over to the agent), without breaking"""
    return any(s["name"] in ("Bash", "PowerShell") and PROGRAM in (c := str(s["in"].get("command"))) and "python" in c.lower() and s["t"] + s["s"] >= since - 1 and "Traceback (most recent" not in s["out"] for s in steps(f)[0].values())
def steps(f):
    """what a talk holds -> ({id: step}, what was said and done in its order)"""
    import memory; S, order = {}, []
    when = lambda o: datetime.datetime.fromisoformat(o["timestamp"].replace("Z", "+00:00")).timestamp() if o.get("timestamp") else 0
    for o in memory.lines(f):
        c = (m_ if isinstance(m_ := o.get("message"), dict) else {}).get("content"); c = c if isinstance(c, list) else []
        for x in c:
            if o["type"] == "assistant" and x.get("type") == "text" and x["text"].strip(): order.append(("said", x["text"].strip()))
            elif o["type"] == "assistant" and x.get("type") == "tool_use": S[x["id"]] = {"name": x["name"].replace("mcp__editor__", ""), "in": x.get("input") or {}, "t": when(o), "out": "", "s": 0, "bad": False}; order.append(("step", x["id"]))
            elif x.get("type") == "tool_result" and x.get("tool_use_id") in S:
                s, y = S[x["tool_use_id"]], x.get("content"); s["out"] = y if isinstance(y, str) else " ".join(z.get("text", "") if z.get("type") == "text" else "<picture>" for z in y or []); s["s"] = max(0, when(o) - s["t"]); s["bad"] = bool(x.get("is_error"))
    return S, order
def did(f, room=SHOWN):
    """every step of a talk in order, one line each -> {steps, looked, failed, seconds, lines}. Shortened only as far as the room asks"""
    S, order = steps(f)
    one = max(110, min(900, room // max(1, len(order)))); out, n = [], 0
    for kind, x in order:
        if kind == "said": out.append("   you: " + _cut(x, one)); continue
        n += 1; s = S[x]; a = s["in"]; what = next((str(a[k]) for k in ("command", "file_path", "pattern", "query", "url", "prompt", "words", "text", "path") if a.get(k)), json.dumps(a, ensure_ascii=False)); out.append(f"{n}. {s['name']}" + (f" ({s['s']:.0f} s)" if s["s"] >= 1 else "") + (" FAILED" if s["bad"] else "") + ": " + _cut(what, one * 2 // 3) + (" -> " + _cut(s["out"], one // 3) if s["out"].strip() else ""))
    t = "\n".join(out); L = list(S.values()); return {"steps": len(L), "looked": sum(s["name"] in ("Read", "watch_video", "compare_videos") for s in L), "failed": sum(s["bad"] for s in L), "seconds": round(sum(s["s"] for s in L)), "lines": t if len(t) <= room * 1.3 else t[:int(room * 1.3)] + "\n(the rest is left out)"}
def spent(run, aid): K = [s for k, s in run.S.items() if k.rsplit(".", 1)[0] == aid]; return round(sum(s["credits"] for s in K)), round(sum(s["seconds"] for s in K))
def made(d):
    """when a video was made: when its last agent worked; for one from before that was noted, when it was begun"""
    r = (safe.read_json(os.path.join(d, "flow.json"), {}) or {}).get("run") or {}; b = r.get("began")
    return max([b if isinstance(b, (int, float)) else 0, *(s.get("worked") or 0 for s in (r.get("steps") or {}).values())])
def before(run, aid):
    """the same agent's steps in the video before this one -> (its title, its lines), or None"""
    k = kept(run.d["skill"], aid); x = next((x for x in reversed(k["versions"]) if x.get("lines") and x.get("folder") != os.path.basename(run.folder)), None)
    if x: return x["video"], x["lines"]
    class Old: pass
    L = []
    for d in glob.glob(os.path.join(glob.escape(places.project(run.d["skill"], places.VIDEOS)), "*")):
        if os.path.normcase(d) == os.path.normcase(run.folder): continue
        o = Old(); o.folder, o.d = d, safe.read_json(os.path.join(d, "flow.json"), {}) or {}; f = talk(o, aid)
        if f: L.append((os.path.getmtime(f), str((safe.read_json(os.path.join(d, "project.json"), {}) or {}).get("title") or os.path.basename(d)), f))
    if not L: return None
    _, t, f = max(L); return t, did(f, SHORT)["lines"]

# ---------- the program that does what is always the same ----------
def order(run, a, n, used, name):
    """the json file a program is started with -> its path. name: the folder for it, in the agent's folder of the video"""
    d = os.path.join(hands.folder(run, a["id"]), name); os.makedirs(os.path.join(d, "reads"), exist_ok=True); R = {}; import together
    for x, v in used.items():
        c = run.load_content(x, v) or {"text": "", "files": []}; f = os.path.join(d, "reads", x + ".txt"); safe.write_text(f, c["text"]); R[x] = {"text": plain(f), "files": c.get("files") or []}
    answer = os.path.join(d, "answer.txt"); os.path.isfile(answer) and os.remove(answer)
    q = {"video": run.title(), "project": run.d.get("skill"), "step": n, "size": list(together.size(run)), "folder": plain(d), "work": plain(hands.folder(run, a["id"])), "workshop": plain(hands.workshop(run.d.get("skill") or "", a["id"])), "reads": R, "gives": a["steps"][n]["gives"], "answer": plain(answer),
         "files": [f for i, y in run.Q.items() if y["type"] == "variable" and (run.R.get(i) or {}).get("v") for f in (run.load_content(i, run.R[i]["v"]) or {}).get("files") or []], "tool": [plain(sys.executable.replace("pythonw.exe", "python.exe")), plain(os.path.join(HERE, "hand_tools.py"))]}
    to = os.path.join(d, "job.json"); safe.write_json(to, q); return to
def env(run, a, d):
    """for its calls of the app's tools; what a voice costs is written down in the folder and paid by the step"""
    return {"HANDS": json.dumps({"project": run.d.get("skill"), "video": run.name, "folder": d}, ensure_ascii=False), "HANDS_SPENT": os.path.join(d, hands.SPENT), "PYTHONUTF8": "1", "PATH": os.path.dirname(sys.executable) + os.pathsep + os.environ.get("PATH", "")}
STOPS = 3      # the exit code with which a program says: stop here, do not call the model in my place
def ran(job):
    """code runs the agent's program in its place -> (its answer or None, what it said)"""
    run, a = job.run, job.agent; p = program(run.d.get("skill") or "", a["id"])
    if job.mode or job.missing or getattr(job, "goes_on", None) or not os.path.isfile(p): return None
    if job.again and "ANEW" not in open(p, encoding="utf-8", errors="replace").read(): return None      # asked once more: a program that says how it begins anew (ANEW=1) does it; any other leaves it to the agent
    q = order(run, a, job.n, job.used, "program"); d = os.path.dirname(q); job.tell("Its program works, no model"); hands.paid(d)
    try: r = programs.run([sys.executable.replace("pythonw.exe", "python.exe"), p, q], 3600, "its program", cwd=d, env={**env(run, a, d), **({"ANEW": "1"} if job.again else {})}); code, said = r.returncode, ((r.stdout or "") + ("\n" + r.stderr if r.returncode else "")).strip()[-4000:]
    except (programs.TooLong, OSError) as e: code, said = 1, str(e)
    finally:
        hands.pays(job, d); hands.asked(run, job.agent["id"])
    if code == STOPS:                                              # a program that is the whole agent and broke: the step stops with its words. Waking the model for the whole work would cost a hundred times as much (2 January 2027)
        import flow; raise flow.Broke("Its program could not finish: "+(said.splitlines() or ["no reason given"])[-1][:400]+" Press Go on to let it try again; what it has paid for is kept.", final=True)
    f = safe.read_json(q)["answer"]; return (open(f, encoding="utf-8", errors="replace").read() if code == 0 and os.path.isfile(f) else None), said or ("It said nothing." if code else "It gave no answer.")
def told(project, aid):
    """what it is given at the beginning of its work: its own part, or, as long as there is none, its notes"""
    x = version(kept(project, aid)); last = next((y for y in reversed(kept(project, aid)["versions"]) if y.get("steps")), None)
    if x: return ["THE SECOND PART OF YOUR SKILL: HOW YOU DO THE WORK (you wrote it after the videos before)" + (f". Your last video took you {last['steps']} steps and {last['credits']:,} credits" if last else "") + "\n" + x["text"]]
    t = old_notes(project, aid); return ["WHAT YOU LEARNED IN THE VIDEOS BEFORE (your own notes)\n" + t[:40000]] if t else []

# ---------- after the video: the box Update ----------
def due(run):
    """the agents that worked in this video and whose skill does not know it yet -> [agent id]"""
    if OFF or not getattr(run, "A", None) or structure.UPDATE not in run.A or run.r["state"] != "finished": return []
    L = run.r.get("learnt") or {}; none = lambda aid: not kept(run.d.get("skill") or "", aid)["now"]      # a video from before this was built counts only for an agent that has no part of its own yet
    when = lambda aid: max([s.get("worked") or (1 if s.get("ran") and s["credits"] > 0 and none(aid) else 0) for k, s in run.S.items() if k.rsplit(".", 1)[0] == aid], default=0)
    return [a["id"] for a in run.skill["agents"] if hands.of(a) and not a.get("rests") and when(a["id"]) > (L.get(a["id"]) or 0)]
def work(run, job, L):
    """each of them brings its own skill up to date, a few at the same time -> {agent id: why it did not}"""
    wrong, now = {}, []
    def tell(): job.tell(", ".join(run.A[i]["name"] for i in now) or "Works", (len(L) - len(left)) / len(L))
    left = list(L)
    def one(aid):
        with safe.working_for(job):
            job.check(); now.append(aid); tell()
            try: write(run, job, aid)
            except Exception as e:
                import flow
                if isinstance(e, (flow.Stopped, safe.LimitReached)) or job.halt.is_set(): raise
                if type(e) not in (RuntimeError, flow.Broke): import traceback; traceback.print_exc()
                wrong[aid] = str(e)[:300]
            finally: now.remove(aid); left.remove(aid)
            if not job.halt.is_set(): tell()
    with concurrent.futures.ThreadPoolExecutor(SIDE) as T:
        for f in [T.submit(one, i) for i in L]: f.result()
    return wrong
def sentences(t): return [s for l in str(t).splitlines() for s in re.split(r"(?<=[.!?:;])\s+", l.strip()) if s.strip()]
def _bare(t): return re.sub(r"[\W_]+", " ", t.lower()).strip()
def not_his(new, old): o = f" {_bare(old)} "; return [s for s in sentences(new) if _bare(s) and f" {_bare(s)} " not in o]
def write(run, job, aid):
    """one agent, once: it is shown what it did and what that cost, and gives its own part anew"""
    a = run.A[aid]; P = run.d["skill"]; first = not a.get("two_parts"); k = kept(P, aid); f = talk(run, aid); now = did(f) if f else {"steps": 0, "looked": 0, "failed": 0, "seconds": 0, "lines": "(the talk of this work is not on this PC any more)"}
    credits, seconds = spent(run, aid); was = before(run, aid); n = len(a["steps"]) - 1; key = f"{aid}.0"; used = (run.S.get(key) or {}).get("used") or {}; prog = program(P, aid); q = order(run, a, 0, {x: v for x, v in used.items() if x in run.R}, "program try"); d = os.path.dirname(q); old = version(k)
    F = notes(P, aid)
    if first and not k["versions"]: add(P, aid, old=True, text=old_notes(P, aid) or "(nothing written yet)", video="", changed="As it was before: the skill in one piece, and its notes beside it.", person=a["instructions"]); k = kept(P, aid); old = None      # kept before anything is touched, so that he can go back to it
    reviews = [c["text"] for b in run.skill["agents"] if b.get("finds") and b["id"] != aid for g in structure.gives(b) if g in run.R and (c := run.load_content(g, run.R[g]["v"]))]; mine = [x for x in run.r["notes"] if x["on"] in structure.gives(a)]; hist = [y for y in k["versions"] if y.get("steps")][-6:]
    T = [f"THE PERSON'S PART OF YOUR SKILL{' (the old text, still in one piece)' if first else ''}\n{a['instructions'].strip()}" + ("\n\nTheir rules:\n" + "\n".join(f"- {x['text']}" for x in a["rules"]) if a["rules"] else "")]
    if old: T.append(f"YOUR PART, AS IT IS NOW ({len(old['text']):,} letters)\n{old['text']}")
    if F: T.append("YOUR NOTES IN THE WORKSHOP\n" + old_notes(P, aid)[:60000])
    elif first and version(k, 0): T.append("YOUR NOTES (they stood in the workshop before)\n" + version(k, 0)["text"][:60000])      # a try before this one broke off in the middle
    T.append(f"YOUR WORK ON \"{run.title()}\", COUNTED BY CODE\n{now['steps']} steps ({now['looked']} of them looking, {now['failed']} failed), {credits:,} credits, {seconds // 60} minutes." + ("\nBefore: " + "; ".join(f"{y['video']}: {y['steps']} steps, {y['credits']:,} credits" for y in hist) if hist else "") + "\n" + now["lines"])
    if was: T.append(f"YOUR STEPS IN THE VIDEO BEFORE, \"{was[0]}\" (short)\n{was[1]}")
    last = os.path.join(hands.folder(run, aid), "program", "job.json")
    if os.path.isfile(prog): T.append(f"YOUR PROGRAM\n{plain(prog)} ran " + ("for this video before you were called" if os.path.isfile(last) else "not yet for a video") + (f" and said: {run.S[key]['program']}" if (run.S.get(key) or {}).get("program") else "") + ".")
    if reviews: T.append("WHAT THE WORKFLOW REVIEWER SAW (about all agents; nothing was sent back)\n" + "\n\n".join(reviews)[:8000])
    if mine: T.append("THE PERSON'S NOTES ON YOUR WORK IN THIS VIDEO\n" + "\n".join(f"- {x['text']}" for x in mine))
    form = ("=== person ===\n(the sentences of the old text that stay, word for word)\n" if first else "") + "=== skill ===\n(your part, whole)\n=== changed ===\n(for the person: one to four short plain lines, what is different now and what it will spare)"
    text_ = hands.text_of("update.md").format(name=a["name"], project=P, limit=f"{LIMIT:,}", program=plain(prog), example=plain(q), workshop=plain(hands.workshop(P, aid)), notes=", ".join(os.path.basename(x) for x in F) or "there are none", first=hands.text_of("update first.md") + "\n" if first else "", form=form)
    sub = copy.copy(job); sub.agent = {**a, "effort": "high" if a.get("effort") == "xhigh" else a.get("effort") or "high", "helpers": None}; sub.goes_on = None; sub.learns = True
    began = time.time(); m = run.maker; had = small(P, aid)
    with hands.alone(sub):
        w = m.worker(sub, list(hands.OWN), prompt=text_, who="Flow " + json.dumps([run.name, structure.UPDATE], ensure_ascii=False), piece=aid)
        if m.spec is not None: w.names = [f"{structure.UPDATE}/{aid}"]
        try:
            answer = m.talk(sub, w, "\n\n".join(T) + "\n\nYOUR JOB NOW: bring your skill up to date.")
            for turn in (0, 1, 2):
                M = list(MARK.finditer(answer)); got = {x[1]: answer[x.end():y.start() if y else len(answer)].strip() for x, y in zip(M, [*M[1:], None])}; bad = []
                if not got.get("skill"): bad.append("the marker line === skill === with your part is missing")
                elif len(got["skill"]) > LIMIT: bad.append(f"your part has {len(got['skill']):,} letters; the limit is {LIMIT:,}. Shorten it: what would you miss least?")
                if first and not got.get("person"): bad.append("the marker line === person === is missing")
                elif first and (odd := not_his(got["person"], a["instructions"])): bad.append("these sentences do not stand like that in the old text; take them word for word or leave them out: " + " | ".join(odd[:12]))
                if os.path.isfile(prog) and os.path.getmtime(prog) >= began - 1:
                    ans = safe.read_json(q)["answer"]
                    f2 = record(run, aid, getattr(w, "session", None)); at = os.path.getmtime(prog)
                    if not (os.path.isfile(ans) and os.path.getmtime(ans) >= at) and not (f2 and tried(f2, at)) and m.spec is None: bad.append(f"your program was not tried after your last change to it: run it once with {plain(q)}, or delete it")
                if (F2 := notes(P, aid)) and m.spec is None and turn == 0: bad.append("these notes still stand beside your skill: " + ", ".join(os.path.basename(x) for x in F2) + ". What is worth keeping goes into your part, then delete them")
                if not bad: break
                if turn == 2: raise RuntimeError("its skill was not taken: " + "; ".join(bad))
                answer = m.talk(sub, w, "This is not taken yet:\n- " + "\n- ".join(bad) + "\nThen give the whole answer again, in the same form.")
        except BaseException:                                                   # broken off or not taken: the workshop is as it was. A half program would run in the next video, notes it has put away already would be missing at the next try
            put_back(P, aid, had)
            raise
        finally: w.close()
    if first: FS.apply(P, None, [{"op": "agent.set", "id": aid, "set": {"instructions": got["person"], "two_parts": True}}], f"{a['name']}: its skill has two parts now"); run.out({"type": "flow_skill", "name": P})
    for x in notes(P, aid): aside(P, aid, x)
    add(P, aid, text=got["skill"], video=run.title(), folder=os.path.basename(run.folder), changed=got.get("changed", "")[:2000], steps=now["steps"], credits=credits, seconds=seconds, lines=now["lines"][:SHORT], **({"person": got["person"]} if first else {}))
    shutil.rmtree(d, ignore_errors=True)
    with run.lock: run.r.setdefault("learnt", {})[aid] = began; run.save_soon()
    run.out({"type": "flow_skill", "name": P})
def small(project, aid):
    """the files of its workshop as they are now, not the big ones and not the folders -> {place: bytes}"""
    out = {}
    for f in glob.glob(os.path.join(glob.escape(places.project(project, places.CODE, aid)), "*")):
        if os.path.isfile(f) and f != file(project, aid) and os.path.getsize(f) < 5e6:
            with open(f, "rb") as h: out[f] = h.read()
    return out
def put_back(project, aid, had):
    for f in small(project, aid):
        if f not in had: os.remove(f)
    for f, b in had.items():
        if small_of(f) != b:
            with open(f, "wb") as h: h.write(b)
def small_of(f):
    if not os.path.isfile(f): return None
    with open(f, "rb") as h: return h.read()
def aside(project, aid, f):
    """notes that would stand beside the skill go into the trash of the workspace, not away"""
    d = os.path.join(places.TRASH, f"{time.strftime('%Y-%m-%d %H.%M.%S')} notes of {project}, {aid}"); os.makedirs(d, exist_ok=True); shutil.move(f, os.path.join(d, os.path.basename(f)))
