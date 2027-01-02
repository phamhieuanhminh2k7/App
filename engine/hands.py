# AN AGENT WITH ALL ITS TOOLS (29 December 2026, night, the first simple version). An agent of a workflow that says `hands` is a whole Claude Code: it runs programs, reads and writes files,
# searches and downloads from the internet, looks at pictures, and has the app's own tools (engine/tools.py): voice, search_online, download, watch_video, compare_videos.
#   its folder     <video>\Work\<agent>\          everything it makes for this video; what it gives is copied from there into Made\
#   its workshop   <project>\Code\<agent>\        kept for all videos of the project: programs, a mod, models, and `what I learned.md`, which it reads at the beginning and writes at the end
#   its talk       is kept (run.d["talks"]): broken off, corrected, or asked again, it goes on in the same talk and knows what it did
# What it gives as a file it names with a line `file: <path>` under the marker of the resource. Stop ends it with everything it started (a Windows job object).
# The chat of a project (class ProjectChat, made in chat_class) is the same kind of worker: it learns from what he sends and builds the workflow with skill_ops.
import os, re, sys, json, glob, time, shutil, contextlib, threading, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import places, safe, structure, hangs
KIND = os.path.join(HERE, "kinds", "hands"); LEARNED = "what I learned.md"
RECORD = "helpers.md"; GUIDE = "skill for helpers.md"                                                # in its workshop: what it writes down for helpers on another model
OWN = ["voice", "search_online", "download", "watch_video", "compare_videos", "ask_astra", "studio"]      # the app's tools an agent has beside those of Claude Code
BUILT_IN = "Bash,PowerShell,Read,Write,Edit,NotebookEdit,Glob,Grep,WebSearch,WebFetch,Agent,Task,TaskOutput,TaskStop,Monitor,Skill,ToolSearch,TodoWrite,TaskCreate,TaskUpdate,TaskList,TaskGet"
NEVER = "AskUserQuestion,EnterPlanMode,ExitPlanMode,EnterWorktree,ExitWorktree,CronCreate,CronDelete,ScheduleWakeup,RemoteTrigger,PushNotification"      # they wait for somebody, or outlive the work
LONGEST = 2 * 3600                                                             # seconds one program of an agent may run
def text_of(f):
    with open(os.path.join(KIND, f), encoding="utf-8") as h: return h.read().strip()
def closed():
    """files no agent opens: the app itself, and what holds a key"""
    import voice; F = [voice.key_file(), places.NOTE]; q = lambda p: "//" + os.path.abspath(p).replace("\\", "/").replace(":", "", 1).lstrip("/")
    return [f"Read({q(f)})" for f in F] + [f"{t}({q(places.APP)}/**)" for t in ("Edit", "Write")]
def flags(own=()):
    return ["--tools", "default", "--allowedTools", ",".join([BUILT_IN, *("mcp__editor__" + t for t in own or OWN)]), "--disallowedTools", ",".join([NEVER, *closed()]), "--setting-sources", "", "--disable-slash-commands"]
SPENT = "spent.txt"                                                               # what a voice cost that a program of an agent asked for (engine/hand_tools.py)
def paid(folder):
    """the dollars noted there since the last time -> {who is paid: dollars}; the note is taken away. A line: the dollars, and the model when its program asked one (engine/small.py); without a name it was a voice"""
    f, by = os.path.join(folder, SPENT), {}
    if not os.path.isfile(f): return by
    with open(f, encoding="utf-8") as h: L = [l.split() for l in h if l.strip()]
    for l in L: k = l[1] if len(l) > 1 else "google_voice"; by[k] = by.get(k, 0) + float(l[0])
    os.remove(f); return by
def pays(job, folder):
    """the step pays what its program spent; what each model cost stands on its card"""
    by = paid(folder); [job.spend(d, k) for k, d in by.items()]; job.split({k: d for k, d in by.items() if k != "google_voice"})
ASKED = threading.Lock()
def asked(run, aid):
    """what this agent asked Astra since the last time, and what it answered, comes into the video's talk (engine/astra.py)"""
    import astra
    with ASKED: K = run.d.setdefault("asked", {}); L, K[aid] = astra.news(folder(run, aid), K.get(aid, 0))
    name = next((a["name"] for a in run.skill["agents"] if a["id"] == aid), aid)
    for t in L: run.say("Astra", f"{name} asked me. {t}", to=aid)
    if L: run.changed()
def env(model, helpers=None):
    """beside engine/claude_info.py environment(): long programs, and helpers on its own model, or on the one its workflow names (helpers). No Haiku for now (his word): Claude Code reads web pages with it by itself, so its name leads to Sonnet"""
    return {"BASH_DEFAULT_TIMEOUT_MS": "600000", "BASH_MAX_TIMEOUT_MS": str(LONGEST * 1000), "MCP_TOOL_TIMEOUT": "7200000", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "CLAUDE_CODE_SUBAGENT_MODEL": helpers or model, "ANTHROPIC_DEFAULT_HAIKU_MODEL": "claude-sonnet-5-6", "MAX_MCP_OUTPUT_TOKENS": "60000", "PYTHONUTF8": "1", **hangs.env(), "PATH": os.path.dirname(sys.executable) + os.pathsep + os.environ.get("PATH", "")}
def tied(p):
    """everything this program starts, and what that starts, ends with it, also when the app dies"""
    if os.name != "nt": return
    import ctypes; from ctypes import wintypes as w; k = ctypes.WinDLL("kernel32", use_last_error=True)
    class Basic(ctypes.Structure): _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("flags", w.DWORD), ("c", ctypes.c_size_t), ("d", ctypes.c_size_t), ("e", w.DWORD), ("f", ctypes.c_size_t), ("g", w.DWORD), ("h", w.DWORD)]
    class More(ctypes.Structure): _fields_ = [("basic", Basic), ("io", ctypes.c_uint64 * 6), ("m", ctypes.c_size_t * 4)]
    k.CreateJobObjectW.restype = w.HANDLE; k.CreateJobObjectW.argtypes = [ctypes.c_void_p, w.LPCWSTR]; k.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]; k.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]; k.TerminateJobObject.argtypes = [w.HANDLE, w.UINT]; k.CloseHandle.argtypes = [w.HANDLE]
    h = k.CreateJobObjectW(None, None); o = More(); o.basic.flags = 0x2000      # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    if not h or not k.SetInformationJobObject(h, 9, ctypes.byref(o), ctypes.sizeof(o)) or not k.AssignProcessToJobObject(h, int(p._handle)): return
    left = [h]
    def end():
        if left: x = left.pop(); k.TerminateJobObject(x, 1); k.CloseHandle(x)
    end.job = h; return end

# ---------- an agent of a run ----------
def of(a): return bool(a.get("hands")) and a["kind"] == "one"
def folder(run, aid): d = os.path.join(run.folder, "Work", aid); os.makedirs(d, exist_ok=True); return d
def workshop(project, aid): d = places.project(project, places.CODE, aid); os.makedirs(d, exist_ok=True); return d
ROOMS, ROOM = {}, threading.Lock()
@contextlib.contextmanager
def alone(job):
    """an agent's workshop belongs to one video at a time (its mod, its game, its notes): the same agent of another video of the project waits here until it is free.
    Only an agent whose skill says side_by_side works on several videos at once; while it brings its skill up to date (learns) it is alone all the same"""
    with ROOM: r = ROOMS.setdefault((job.run.d.get("skill") or "", job.agent["id"]), {"in": {}})
    me, shares = object(), bool(job.agent.get("side_by_side")) and not getattr(job, "learns", False)
    while True:
        with ROOM:
            if not r["in"] or shares and all(x[1] for x in r["in"].values()): r["in"][me] = (job.run.title(), shares); break
            who = ", ".join(x[0] for x in r["in"].values())
        job.check(); job.tell(f"Waits for its workshop: it works on {who} now"); time.sleep(.5)
    try: yield
    finally:
        with ROOM: r["in"].pop(me, None)
def _p(x): return os.path.abspath(x).replace("\\", "/")
def frame(job):
    """what every agent is told; who gives a change, or the Assignments, is told in which form code needs it (engine/together.py)"""
    project = job.run.d.get("skill") or ""; K = [job.run.Q[g]["kind"] for g in structure.gives(job.agent) if g in job.run.Q]; more = "change.md" if "change" in K else "assignments.md" if structure.BOX in structure.gives(job.agent) else ""
    if more: import together; w, h = together.size(job.run); more = "\n\n" + text_of(more).format(w=w, h=h, **({"who": ", ".join(a["name"] for a in structure.makers(job.run.skill)) or "none"} if more == "assignments.md" else {}))
    return text_of("agent.md").format(name=job.agent["name"], project=project, folder=_p(folder(job.run, job.agent["id"])), workshop=_p(workshop(project, job.agent["id"])), materials=_p(places.project(project, places.FIXED)), learned=LEARNED, app=_p(places.APP), python=_p(sys.executable.replace("pythonw.exe", "python.exe"))) + (helping(job) if other(job.agent) else "") + (text_of("side by side.md") if job.agent.get("side_by_side") else "") + more
def other(a):
    """the model of its helpers, when it is another one than its own; else None"""
    h = a.get("helpers"); return h if of(a) and h and h != a["model"] else None
def helping(job):
    """what an agent is told whose helpers work on another model: who does what, and where their skill lies"""
    n = {"sonnet": "Sonnet 5.6", "opus": "Opus 5.6"}; f = os.path.join(workshop(job.run.d.get("skill") or "", job.agent["id"]), GUIDE); there = os.path.isfile(f) and os.path.getsize(f) > 0
    return "\n\n" + text_of("helpers.md").format(helpers=n.get(other(job.agent), other(job.agent)), own=n.get(job.agent["model"], job.agent["model"]), now=text_of("helpers has.md" if there else "helpers new.md").format(guide=_p(f)))
def told(job):
    """what it kept from the videos before, and what he gave to learn from -> [text]"""
    import own_skill; d = workshop(job.run.d.get("skill") or "", job.agent["id"]); out = own_skill.told(job.run.d.get("skill") or "", job.agent["id"])
    V = [f"- {q['name']}: {f}" for i, q in job.run.Q.items() if q["type"] == "variable" and (job.run.R.get(i) or {}).get("v") for f in (job.run.load_content(i, job.run.R[i]["v"]) or {}).get("files") or []]
    if V: out.append("THE FILES GIVEN FOR THIS VIDEO\n" + "\n".join(V))
    import project_chat; G = project_chat.files_given(job.run.d.get("skill") or "")
    if G: out.append("WHAT THE PERSON GAVE THE PROJECT TO LEARN FROM (watch it with watch_video, compare your own with compare_videos; never use a piece of it in the video)\n" + "\n".join(f"- {f}" for f in G))
    F = [n + ("/" if os.path.isdir(os.path.join(d, n)) else "") for n in sorted(os.listdir(d)) if n not in (LEARNED, own_skill.FILE)]
    if F: out.append(f"IN YOUR WORKSHOP ({_p(d)})\n" + "\n".join(f"- {n}" for n in F[:80]))
    return out
def unlearned(job, began):
    """it gave its work and did not write down what its helpers on another model could do -> what it is asked, or None. (What it learned itself it writes after the video: engine/own_skill.py)"""
    new = lambda f: os.path.isfile(f) and os.path.getmtime(f) >= began - 1
    lacks = []
    if other(job.agent) and not new(r := os.path.join(folder(job.run, job.agent["id"]), RECORD)): lacks.append(f"write {_p(r)}, a line for each piece of this work: which piece, who made it in the end, how many tries, what was wrong, why a helper could not when it could not, and which pieces you kept for yourself and why")
    if not lacks: return None
    return f"Your work is taken, change nothing in it any more. {'One thing is' if len(lacks) == 1 else 'Two things are'} missing: {'. Then '.join(lacks)}. Then answer with the one word: written"
ROOM_OF_FILE, ROOM_OF_ALL, NOT_TAKEN = 20 << 20, 200 << 20, {"venv", ".venv", "env", "node_modules", "__pycache__", ".git", ".gradle", "cache", ".cache", "build", "run"}
ROOM_FOR_FILES = 15000                                                          # a project's file holds 20,000 at most, with its materials
def packing(project):
    """what of a project's own code and workshops goes into its file: notes, programs, small things; never what a program sets up again by itself. Folder by folder, the small ones first, so that one agent's
    game never pushes out what the others wrote; a folder goes whole or not at all, for half a program is none -> ([file], [folder that stays here])"""
    top, G = places.project(project, places.CODE), {}
    for d, L, F in os.walk(top):
        L[:] = [x for x in L if x.lower() not in NOT_TAKEN and not os.path.isfile(os.path.join(d, x, "pyvenv.cfg"))]
        k = tuple(os.path.relpath(d, top).replace("\\", "/").split("/")[:2])         # an agent's own files, and each folder in its workshop
        for x in F: f = os.path.join(d, x); G.setdefault(k, []).append((os.path.getsize(f), f))
    out, left, all_ = [], [], 0
    for k, L in sorted(G.items(), key=lambda g: sum(n for n, _ in g[1])):
        big = [f for n, f in L if n > ROOM_OF_FILE]
        if len(k) < 2: left += [os.path.relpath(f, top).replace("\\", "/") for f in big]; L = [x for x in L if x[0] <= ROOM_OF_FILE]; big = []      # beside the folders: file by file
        n = sum(x for x, _ in L)
        if big or all_ + n > ROOM_OF_ALL or len(out) + len(L) > ROOM_FOR_FILES: left.append("/".join(k)); continue
        out += [f for _, f in L]; all_ += n
    return out, left
def packed(project): return packing(project)[0]
def talk_of(run, aid):
    """the talk it can go on with -> its id, or None"""
    import memory; s = (run.d.get("talks") or {}).get(aid); return s if s and memory.place(folder(run, aid), s) else None
FILE = re.compile(r"^[ \t]*(?:[-*][ \t]*)?file:[ \t]*(.+?)[ \t]*$", re.M | re.I)
def files_in(job, t):
    """the files a text names -> [path], those that are not there"""
    d = folder(job.run, job.agent["id"]); F = [m.strip("`\"' ") for m in FILE.findall(t)]; F = [f if os.path.isabs(f) else os.path.join(d, f) for f in F]; return [f for f in F if os.path.isfile(f)], [f for f in F if not os.path.isfile(f)]
def bare(run):
    """a video is given and no agent makes a voice: then only the Assignments can lay its picture and its sound"""
    Q = run.Q; made = {g for a in run.skill["agents"] if not a.get("rests") for g in structure.gives(a)}
    return any(q.get("type") == "variable" and q["kind"] == "video" for q in Q.values()) and not any(Q[g]["kind"] == "sound" for g in made if g in Q)
def lacking(job, out):
    """what is wrong with the files it gives, in plain words; "" when all is there"""
    import finder
    for g, t in out.items():
        k = job.run.Q[g]["kind"]
        if k == "change" or g == structure.BOX:                                # pieces with their places: code puts the video together
            import together; L, bad = together.read(t, folder(job.run, job.agent["id"]), together.size(job.run), together.of(job.run, g))
            if bad: return f"{g}: " + "; ".join(bad[:8])
            if lost := [f for f in files_in(job, t)[0] if finder.media_type(f) in (("video",) if g == structure.BOX else ("video", "picture", "sound")) and not any(os.path.normcase(os.path.abspath(p["file"])) == os.path.normcase(os.path.abspath(f)) for p in L)]:      # 30 December: a cut recording named as a file only, and nothing lay under the animations
                return f"{g}: {os.path.basename(lost[0])} stands in a line `file:`, and such a line lays nothing into the video. If it is to be seen or heard in it, give it a line of its own, piece: <file> | from <second> | to <second> (or sound: <file> | from <second>). If it is only for others to look at, name it in a sentence, without `file:`"
            if g == structure.BOX and not L and bare(job.run) and not re.search(r"\bnothing lies under\b", t, re.I):      # 31 December: "the original lies under everything" stood there in words, and the film would have had neither its picture nor its sound
                return f"{g}: no line lays anything under the changes, and this workflow makes no voice: the video would have no sound, and what no agent covers would be black. Words do not lay it. Give the recording, or what is cut out of it, in lines of their own, piece: <file> | from <second> | to <second>, and its sound: <file> | from <second> | db 0. If really no recording is to be seen or heard, say: nothing lies under"
            if k == "change" and not L and not re.search(r"\bnothing\b", t, re.I): return f"{g}: it names no piece. One line for each: piece: <file> | from <second> | to <second>, or sound: <file> | from <second>. If there is nothing to change in this video, say: nothing"
            continue
        F, no = files_in(job, t)
        if no: return f"{g}: this file is not there: {no[0]}"
        if k in ("video", "sound") and not F: return f"{g} is a {'sound' if k == 'sound' else 'video'}: name its file in a line of its own, file: <path>"
        for f in F if k in ("video", "sound") else []:
            kind = finder.media_type(f); s = (finder.probe(f).get("format") or {}).get("duration")
            if kind not in (("video",) if k != "sound" else ("sound", "video")) or not float(s or 0) > 0: return f"{g}: {os.path.basename(f)} is no {'sound' if k == 'sound' else 'video'} that plays"
    return ""
def given(job, g, t):
    """what it gives, kept with the video: its words, and its files copied beside them, so that a later change of its folder changes no version"""
    from flow import content
    keep = []; d = os.path.join(job.run.folder, "Made", g, f"v{job.run.R[g]['v'] + 1} files")
    def kept(f):
        os.makedirs(d, exist_ok=True); to, n = os.path.join(d, os.path.basename(f)), 2; a, e = os.path.splitext(to)
        while os.path.exists(to) and any(os.path.normcase(to) == os.path.normcase(x) for x in keep): to = f"{a} {n}{e}"; n += 1
        shutil.copy2(f, to); keep.append(to); return to
    if job.run.Q[g]["kind"] == "change" or g == structure.BOX: import together; return together.given(job, g, t, folder(job.run, job.agent["id"]), kept)
    F, _ = files_in(job, t); [kept(f) for f in F]
    return content(FILE.sub("", t).strip() or ", ".join(os.path.basename(f) for f in keep), keep, {"hands": True})
def names_file(q): return {"video": "a line `file: <path of the mp4>`, then what is in it", "change": "a line for each piece, `piece: <file> | from <second> | to <second>` or `sound: <file> | from <second>`, then what you did", "sound": "a line `file: <path>`, then what is in it"}.get(q["kind"], "its words; a file that belongs to it in a line `file: <path>`")

# ---------- the drawing, laid out by code: whoever builds a workflow says only what reads what ----------
CARD, PILL, GAP, GATE = 172, 150, 40, 43; code_ = structure.code
def laid(o):
    """places for every agent and resource of a drawing {resources, agents}: from left to right in the order of the work; what nobody reads hangs above its agent -> [op move]"""
    byc = {g for a in o["agents"] if a.get("hidden") for g in structure.gives(a)}; after = [a for a in o["agents"] if a["id"] == structure.UPDATE and code_(a)]; apart = [a for a in o["agents"] if not a.get("hidden") and a["reads"] and all(x in byc for x in a["reads"])]; out = {x for a in apart for x in [*a["reads"], *structure.gives(a)]} | byc      # outside of the workflow: the finished video and who looks at it
    A = {a["id"]: a for a in o["agents"] if not a.get("hidden") and a not in apart and a not in after}; R = {r["id"]: r for r in o["resources"] if r["id"] not in out}; reads = {i: [x for s in a["steps"] for x in (s.get("reads") or a["reads"])] + a.get("waits", []) for i, a in A.items()}; gives = {i: [g for s in a["steps"] for g in s["gives"] if g in R] for i, a in A.items()}; maker = {g: i for i, L in gives.items() for g in L}; read = {x for L in reads.values() for x in L}
    col = {}
    def depth(i, seen=()):
        if i not in col: col[i] = max([1 + depth(maker[x], (*seen, i)) for x in reads[i] if x in maker and maker[x] != i and maker[x] not in seen], default=0)
        return col[i]
    for i in A: depth(i)
    high = lambda i: 66 + 17 * sum(len(s["works"]) + bool(s.get("after")) for s in A[i]["steps"]); P, rows, x0 = {}, {}, PILL + GAP; W = CARD + GAP + PILL + GATE + GAP; given = [r for r in R if r not in maker]
    for c in sorted(set(col.values())):
        I = [i for i in A if col[i] == c]; I.sort(key=lambda i: (sum(rows.get(maker[x], 0) for x in reads[i] if x in maker) / max(1, sum(x in maker for x in reads[i])))); T = []
        for i in I: up = [g for g in gives[i] if g not in read]; on = [g for g in gives[i] if g in read]; T.append((i, up, on, max(high(i), 42 * len(on)) + 42 * len(up) + 34))
        y = -sum(t[3] for t in T) / 2
        for i, up, on, h in T:
            m = y + 42 * len(up) + (h - 42 * len(up)) / 2; rows[i] = m; P[i] = (x0 + c * W, m)
            for n, g in enumerate(up): P[g] = (x0 + c * W + (CARD - PILL) / 2, m - high(i) / 2 - 30 - 42 * n)
            for n, g in enumerate(on): P[g] = (x0 + c * W + CARD + GAP, m + 42 * (n - (len(on) - 1) / 2))
            y += h
    for r in given:
        L = [i for i in A if r in reads[i]]; c = min((col[i] for i in L), default=0); y = sum(P[i][1] for i in L if col[i] == c) / max(1, len([i for i in L if col[i] == c])); x = 0 if not c else x0 + c * W - PILL - GAP + 8
        while any(abs(p[0] - x) < PILL and abs(p[1] - y) < 40 for p in P.values()): y += 42
        P[r] = (x, y)
    x, y = max([p[0] for p in P.values()], default=0) + PILL - CARD, max([p[1] for p in P.values()], default=0) + 190
    for a in apart: P[a["id"]] = (x, y); P.update({r: (x - GAP - PILL, y + 42 * n) for n, r in enumerate(a["reads"])}, **{g: (x + (CARD - PILL) / 2, y + 88 + 42 * n) for n, g in enumerate(structure.gives(a))}); y += 190
    if not apart: P.update({g: (x, y + 42 * n) for n, g in enumerate(sorted(byc))})
    for a in after: P[a["id"]] = (max([p[0] for p in P.values()], default=0) + PILL + GAP, y - 190 if apart else y)      # the box Update: at the end, beside the final review, connected to nothing
    top = 60 - min([y for _, y in P.values()], default=0); return [{"op": "move", "id": i, "x": round(x), "y": round(y + top)} for i, (x, y) in P.items()]
