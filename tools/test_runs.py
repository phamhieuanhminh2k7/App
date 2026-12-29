# Free checks of what a run must hold to when it is broken off (Stop, a break, the app dying) and of what only one may do at a time. No model, nothing paid, no
# sound: the agents are played here, the video files are real ones of its own.
#   python tools/test_runs.py [lock | beside | stop | edits | credits | crew | named | app ...]      about a minute; everything lies in a folder of its own, also the lock for heavy work
import os, re, sys, json, time, types, shutil, tempfile, threading, subprocess, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); T = tempfile.mkdtemp(prefix="test_runs_"); ENG = os.path.join(APP, "engine")
os.environ.update(WORKSPACE=os.path.join(T, "workspace"), FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=os.path.join(T, "state", "app.json"), HEAVY_LOCK=os.path.join(T, "heavy.lock"), PYTHONIOENCODING="utf-8", PHONE_BIND="127.0.0.1", CLAUDE_CODE_DISABLE_AUTO_MEMORY="1"); os.environ.pop("FLOW_STAND_IN_WAIT", None)
open(os.environ["FLOW_STAND_IN"], "w").write("{}"); sys.path[:0] = [ENG, HERE]
import places, safe, programs, flow_skill as FS, flow, flow_work, flow_tools, flow_app, crew, diary
from edit import Edit
ok = bad = 0; STARTED = []; NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, ascii(more)[:900], flush=True)
def wait(cond, s=15):
    t0 = time.time()
    while not cond() and time.time() - t0 < s: time.sleep(0.02)
    return bool(cond())
def python(code, *a, **k):
    p = subprocess.Popen([sys.executable, "-c", code, *map(str, a)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", creationflags=NOWIN, **k); STARTED.append(p); return p
FAST = "import sys, time, os; sys.path.insert(0, r'" + ENG + "'); import safe; safe.heavy.POLL, safe.heavy.BEAT = .05, .2\n"; safe.heavy.POLL, safe.heavy.BEAT = .05, .2

# ---------- the workflows and the people of these checks ----------
Q_ = lambda i, kind="text", **k: {"id": i, "name": i.capitalize(), "kind": kind, **k}; P_ = lambda i, reads, *gives, **k: {"id": i, "name": i.capitalize(), "reads": reads, "steps": [{"works": [i], "gives": g} for g in gives], "breaks": "stop", **k}; n_ = [0]
IDEA = {"id": "idea", "name": "Idea", "type": "variable", "kind": "text"}
class Agent:
    """an agent as the run sees it (crew.Worker), played by a function(run, text, worker) -> its answer"""
    def __init__(self, job, play, piece): self.job, self.play, self.piece, self.worth, self.use, self.dead = job, play, piece, 0.0, {}, threading.Event()
    def ask(self, text, pics=()): return self.play(self, text)
    def edit(self, *calls): return self.job.run.maker.edit(self.job.run, self.job.agent["id"], list(calls), self.piece)
    def close(self): self.dead.set()
    def until_stopped(self): self.dead.wait(20); raise RuntimeError("it stopped")
app_ = types.SimpleNamespace(show=None, change=threading.RLock(), address="", key="", tell=lambda o: None, settings=None)
def video(res, agents, play=None, spec=None, folder=None):
    """a real video (its project.json) with a workflow; the agents are played, or stand-ins, and real tools where spec says so"""
    n_[0] += 1; json.dump(spec or {}, open(os.environ["FLOW_STAND_IN"], "w")); s = FS.new(f"Run {n_[0]}", {"resources": [IDEA, *res], "agents": agents}); d = os.path.join(T, "state", "projects", f"v{n_[0]}"); os.makedirs(d)
    worked, said = Edit(os.path.join(d, "project.json")).run([{"do": "new", "title": f"v{n_[0]}"}, {"do": "style", "name": "plain", "font": "Arial Bold", "size": 60, "color": [255, 255, 255]}], "you"); assert worked, said
    json.dump({"skill": s, "branch": "main", "materials": []}, open(os.path.join(d, "flow.json"), "w")); r = opened(d, play); r.give("idea", {"text": "cats"}); r.start(); return r
def opened(d, play=None):
    m = flow_work.Maker(flow_app.Flows(app_)); r = flow.FlowRun(d, m)
    if play: m.worker = lambda job, tools, turns=None, prompt=None, who=None, piece="", model=None, cache=False: Agent(job, play, piece)
    return r
def things(r): return [i["id"] for t_ in json.load(open(os.path.join(r.folder, "project.json"), encoding="utf-8"))["tracks"] for i in t_["items"]]
TEXT = lambda i, words, a: {"do": "add", "to": "over_frame", "kind": "text", **({"id": i} if i else {}), "style": "plain", "text": words, "start": a, "end": a + 0.4, "place": {"x": 540, "y": 300 + 90 * int(a * 10 % 10)}}
state = lambda r: safe.read_json(os.path.join(r.folder, "flow.json")); done = lambda r, s=15: wait(lambda: r.r["state"] == "finished", s); said = lambda r: " / ".join(x["text"] for x in r.r["says"])

def lock():
    """one heavy job at a time: held while its owner lives, a line in the order of asking"""
    H = safe.HEAVY; hold = FAST + "with safe.heavy(sys.argv[1]): print('in', flush=True); time.sleep(float(sys.argv[2]))"
    a = python(hold, "the first film", 60); a.stdout.readline(); os.utime(H, (time.time() - 9000,) * 2); L = []
    def ask(n):
        with safe.heavy(f"job {n}"): L.append(n); time.sleep(0.05)
    TH = []
    for n in range(1, 6): TH.append(threading.Thread(target=ask, args=(n,), daemon=True)); TH[-1].start(); wait(lambda: len(safe.heavy.now()["waits"]) == n)
    time.sleep(1); t("a job that works for hours keeps the lock: nobody takes it from a living owner", not L and safe.heavy.now()["works"]["pid"] == a.pid)
    t("one plain line says who works and who waits, in their order", re.fullmatch(r"At work: the first film, since \d\d:\d\d \(process \d+\)\. Waiting, in this order: 1\. job 1, .*; 2\. job 2, .*5\. job 5, .*\.", safe.heavy.told()), safe.heavy.told())
    t("  ... also from outside the app: python engine/safe.py", "At work: the first film" in subprocess.run([sys.executable, os.path.join(ENG, "safe.py")], capture_output=True, text=True).stdout)
    a.kill(); a.wait(); t0 = time.time(); wait(lambda: L, 10); took = time.time() - t0; [x.join(10) for x in TH]
    t("its program dies: the next has the lock at once", took < 2, took); t("the others come in the order in which they asked", L == [1, 2, 3, 4, 5], L); t("  ... and then nobody holds it and nobody waits", safe.heavy.now() == {"works": None, "waits": []} and not os.path.exists(H))
    b = python(FAST + "import threading; h = safe.heavy('dies in the line'); open(safe.HEAVY, 'w').write('somebody %s' % os.getppid()); h.turn(); print('waits', flush=True); time.sleep(60)"); b.stdout.readline(); n = len(safe.heavy.now()["waits"]); b.kill(); b.wait(); os.remove(H); ask(6); t("who died while waiting does not stand in the way", n == 1 and L[-1] == 6, (n, L))
    open(H, "w").write(f"an older tool {os.getpid()}"); os.utime(H, (time.time() - 5000,) * 2); x = safe.heavy("x"); os.utime(H); free = x.turn()[0]; t("a lock in the old form (words and a process number) holds while that process lives", not free)
    x.gone(H, x.read(H)); open(H, "w").write(f"an older tool {b.pid}"); t("  ... and not a moment longer", x.turn()[0]); os.remove(H)
    open(H, "w").write(f"from before the PC was started anew | since {time.time() - 90000:.0f} | abcd1234 {os.getpid()}"); os.utime(H, (time.time() - 80000,) * 2); x = safe.heavy("x"); t("a number that Windows has given to a new program since does not hold it", x.turn()[0]); os.remove(H)
    was, safe.heavy.SILENT = safe.heavy.SILENT, 8; open(H, "w").write(f"hangs | since {time.time():.0f} | abcd1234 {os.getpid()}"); x = safe.heavy("x"); k = 0
    while not x.turn()[0] and k < 50: k += 1
    t("an owner that lives but gives no sign of life any more loses it, only after many looks", 7 <= k <= 10, k); os.remove(H); safe.heavy.SILENT = was
    with safe.heavy("outer"):
        with safe.heavy("inner"): pass
        still = safe.heavy.now()["works"]
    t("a job that asks for it again inside itself does not wait for itself", still and still["what"] == "outer" and not os.path.exists(H))
    f = os.path.join(T, "inside"); P = [python(FAST + "import random\nfor k in range(12):\n with safe.heavy('n'):\n  os.close(os.open(sys.argv[1], os.O_CREAT | os.O_EXCL)); time.sleep(random.random() / 100); os.remove(sys.argv[1])\nprint('fine')", f) for _ in range(5)]; O = [p.communicate(timeout=90)[0] for p in P]; t("five programs, sixty turns: never two at once", all(o.strip() == "fine" for o in O), O)

PIDS = os.path.join(T, "pids.txt"); LONG = "import subprocess, sys, os, time; c = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(300)']); open(sys.argv[1], 'a').write(f'{os.getpid()} {c.pid} '); time.sleep(300)"
def beside():
    """heavy jobs side by side, as many as the memory allows (engine/safe.py heavy, engine/pc.py)"""
    import pc; H = safe.HEAVY; real = pc.memory, pc.graphics; G = lambda x: round(x * 1024); full = lambda ram, gpu: (setattr(pc, "memory", lambda: ram and (G(ram), G(32))), setattr(pc, "graphics", lambda: gpu and (G(gpu), G(16)))); heard = {}
    class Work:
        """a job in a thread of its own; end() lets it go"""
        def __init__(self, name, sort=None, folder=None): self.name, self.go, self.on = name, threading.Event(), threading.Event(); self.job = types.SimpleNamespace(run=types.SimpleNamespace(folder=folder), check=lambda: None, waits=lambda l: heard.setdefault(name, []).append(l)) if folder else None; self.sort = sort; self.th = threading.Thread(target=self.do, daemon=True); self.th.start()
        def do(self):
            with safe.heavy(self.name, self.job, lambda l: heard.setdefault(self.name, []).append(l), self.sort): self.on.set(); self.go.wait(60)
        def works(self, s=2): return self.on.wait(s)
        def end(self): self.go.set(); self.th.join(5)
    def round_(*L):
        """these ask in this order -> which of them work beside each other; then all are let go"""
        W = []
        for x in L: W.append(Work(*x)); wait(lambda: W[-1].on.is_set() or len(safe.heavy.now()["waits"]) == sum(not w.on.is_set() for w in W), 5); time.sleep(0.15)
        on = [w.name for w in W if w.on.is_set()]; told.append(safe.heavy.told()); [w.end() for w in W if w.on.is_set()]; [(w.works(10), w.end()) for w in W]; return on
    told = []
    try:
        full(8, 1); on = round_(("film 1", "render"), ("film 2", "render"), ("pictures", "stills")); t("three jobs, and the memory has room: they work side by side", on == ["film 1", "film 2", "pictures"], on); t("  ... and the plain line names them all", re.fullmatch(r"At work: film 1, since .*; film 2, since .*; pictures, since .* \(process \d+\)\. Nobody waits\.", told[-1]), told[-1])
        on = round_(*[(f"film {k}", "render") for k in range(1, 6)]); t("never more than three, however much is free", on == ["film 1", "film 2", "film 3"], on)
        os.environ["HEAVY_MOST"] = "1"; on = round_(("film 1", "render"), ("film 2", "render")); del os.environ["HEAVY_MOST"]; t("the environment can say one at a time", on == ["film 1"], on)
        full(20, 1); on = round_(("film 1", "render"), ("film 2", "render")); t("20 of 32 GB used: the second would go over 80%, with what the first may still take counted; it waits and says why", on == ["film 1"] and any(l and "film 1 is at work since" in l and "the memory is not free enough: 20.0 of 32 GB used, 2.9 still to come, it needs 2.9" in l for l in heard["film 2"]), (on, heard["film 2"]))
        full(8, 11); on = round_(("film 1", "render"), ("film 2", "render")); t("the graphics memory is watched in the same way", on == ["film 1"] and any(l and "the graphics memory is not free enough: 11.0 of 16 GB" in l for l in heard["film 2"]), (on, heard["film 2"]))
        full(22, 1); a = Work("film 1", "render"); a.works(); heard.clear(); b = Work("film 2", "render"); early = b.works(0.6); full(8, 1); late = b.works(3); a.end(); b.end(); t("  ... memory comes free while the first works on: the second starts", not early and late, (early, late))
        full(8, 1); on = round_(("film 1", "render"), ("no sort said",), ("film 2", "render")); t("work that does not say its sort has the PC for itself, and nobody overtakes it", on == ["film 1"], on); on = round_(("no sort said",), ("film 1", "render")); t("  ... also when it came first", on == ["no sort said"], on)
        on = round_(("film", "render", "v1"), ("its pictures", "stills", "v1")); t("two jobs of the same video never at once", on == ["film"], on); on = round_(("film", "render", "v1"), ("another film", "render", "v2")); t("  ... of two videos they do", len(on) == 2, on)
        full(None, 1); on = round_(("film 1", "render"), ("film 2", "render")); t("the memory cannot be measured: one at a time, as before", on == ["film 1"], on)
        full(8, None); on = round_(("film 1", "render"), ("film 2", "render"), ("film 3", "render")); t("only the graphics memory cannot be: such jobs are counted, two at once", on == ["film 1", "film 2"], on); on = round_(("film 1", "render"), ("film 2", "render"), ("words", "speech")); t("  ... and one that does not use it goes beside them", on == ["film 1", "film 2", "words"], on)
        full(31, 1); was, safe.heavy.PATIENCE = safe.heavy.PATIENCE, 1.0; a = Work("film 1", "render"); early = a.works(0.5); late = a.works(3); a.end(); safe.heavy.PATIENCE = was; t("other programs fill the memory and nobody works: it waits a while, then starts all the same", not early and late, (early, late))
        full(8, 1); a = Work("film 1", "render"); a.works(); b = python(FAST + "import pc; pc.memory = lambda: (8000, 32000); pc.graphics = lambda: (1000, 16000)\nwith safe.heavy('dies beside', sort='render'): print('in', flush=True); time.sleep(60)"); b.stdout.readline(); two = len(safe.heavy.now().get("beside", [])); b.kill(); b.wait(); x = safe.heavy.now(); t("one of two dies: its place is free, the other keeps its own", two == 1 and x["works"]["what"] == "film 1" and "beside" not in x, (two, x)); a.end()
        [x for x in [Work("one more", "cut")] if x.works() and x.end()]; t("  ... and nothing is left behind", safe.heavy.now() == {"works": None, "waits": []} and not [f for f in safe.heavy.slots() if os.path.exists(f)])
    finally: pc.memory, pc.graphics = real
    m, g = pc.memory(), pc.graphics(); t("this PC's memory is really measured", m and 0 < m[0] < m[1], m); print("     graphics memory here:", g)
    B = lambda: safe.heavy.book(); BIG = "x = bytearray(700 << 20); x[::4096] = b'1' * len(x[::4096]); import time; time.sleep(3.5)"
    if os.path.exists(H + ".sizes.json"): os.remove(H + ".sizes.json")
    before = safe.heavy.size("cut")
    with safe.heavy("really 700 MB", sort="cut"): programs.run([programs.PY, "-c", "import subprocess, sys; subprocess.run([sys.executable, '-c', " + repr(BIG) + "])"], 60); now = list((B().get("now") or {}).values())
    s = (B().get("seen") or {}).get("cut") or [[0, 0]]; t("what a job's programs hold, with those they started, is measured while it works and kept for its sort", now and 650 < s[-1][0] < 1200 and not B().get("now"), (now, B()))
    safe.write_json(H + ".sizes.json", {"seen": {"cut": [[2600, 10]]}}); one = safe.heavy.size("cut"); safe.write_json(H + ".sizes.json", {"seen": {"cut": [[600, 10], [800, 20], [700, 0]]}}); three = safe.heavy.size("cut")
    t("the size of a sort is corrected: at once upward, downward only after three jobs", before == (1500, 300) and one == (3250, 300) and three == (1000, 75), (before, one, three)); os.remove(H + ".sizes.json")

@flow_tools.tool("t_long", "a check: a program that starts another one, both sleep for five minutes, under the lock for heavy work")
def t_long(job, maker):
    job.tell("Draws")
    with safe.heavy("a long film"): programs.run([programs.PY, "-c", LONG, PIDS], 600)
    return flow_tools.made(job, {}, "never")
@flow_tools.tool("t_deep", "a check: the same started deep inside by code that knows nothing of steps")
def t_deep(job, maker): subprocess.run([sys.executable, "-c", LONG, PIDS], capture_output=True); return flow_tools.made(job, {}, "never")
@flow_tools.tool("t_slow", "a check: a program that takes too long")
def t_slow(job, maker): programs.run([programs.PY, "-c", LONG, PIDS], 1, "the drawing"); return flow_tools.made(job, {}, "never")
def stop():
    """Stop ends the programs a step started, with all that they started"""
    pids = lambda: [int(x) for x in open(PIDS).read().split()] if os.path.isfile(PIDS) else []; tool = lambda i: ([Q_("film")], [P_("drawer", ["idea"], ["film"], kind="tool", tool=i)], None, {"real": [i]})
    for i, name in (("t_long", "a tool's program and the one it started are ended by Stop"), ("t_deep", "  ... also when library code inside the tool started them")):
        os.path.isfile(PIDS) and os.remove(PIDS); r = video(*tool(i)); there = wait(lambda: len(pids()) == 2 and all(map(safe.alive, pids()))); works = safe.heavy.now()["works"]; t0 = time.time(); r.stop(); quick = time.time() - t0; gone = wait(lambda: not any(map(safe.alive, pids())), 8); t(name, there and gone and quick < 3, (pids(), quick, said(r)))
        if i == "t_long": t("  ... the lock for heavy work is free at once, and the step stands where it stood", works and works["what"] == "a long film" and wait(lambda: not safe.heavy.now()["works"], 5) and r.S["drawer.0"]["state"] == "todo" and r.status() == "stopped")
    os.remove(PIDS); r = video(*tool("t_slow")); t("a program that takes too long is ended, and it is said in plain words", wait(lambda: r.S["drawer.0"]["state"] == "failed") and "the drawing did not finish in 1 seconds" in r.S["drawer.0"]["error"] and wait(lambda: not any(map(safe.alive, pids())), 8), r.S["drawer.0"])
    with safe.heavy("somebody else's film"):
        r = video(*tool("t_long")); told = wait(lambda: "Waits for its turn: somebody else's film is at work since" in r.S["drawer.0"]["now"]); line = safe.heavy.now()["waits"]; r.stop(); left = wait(lambda: not safe.heavy.now()["waits"], 3); t("a step that waits for its turn says for whom, and Stop takes it out of the line", told and len(line) == 1 and left, (line, r.S["drawer.0"]))
    raw = [f"{f}: {l.strip()[:80]}" for f in sorted(os.listdir(ENG)) if f.startswith("flow_tools") and f.endswith(".py") for l in open(os.path.join(ENG, f), encoding="utf-8") if re.search(r"subprocess\.(run|Popen|call|check_)|os\.system", l)]; t("every kind's tools start their programs in the one way that Stop knows", not raw, raw)

CHANGE = ([Q_("fx", "change"), Q_("log", "log")], [P_("effects", ["idea"], ["fx", "log"])]); FOUR = [TEXT(i, f"Word {i}", k / 10) for k, i in enumerate(("one", "two", "three", "four"))]
def edits():
    """an agent that is broken off after half of its edits knows on the next start what is in the video, and nothing is in it twice"""
    seen = []
    def careful(w, text):
        """does what is not told as done; is broken off after two"""
        seen.append(text)
        if "THE OWNER'S NOTE" in text: return "Bigger."
        block = text.split("YOU WERE BROKEN OFF", 1)[1].split("Lay none of it again")[0] if "YOU WERE BROKEN OFF" in text else ""
        for k, c in enumerate([c for c in FOUR if f" added {c['id']} " not in block]):
            if k == 2 and len(seen) == 1: mid.set(); w.until_stopped()
            worked, a = w.edit(c); assert worked, a
        return "All four are there."
    mid = threading.Event(); r = video(*CHANGE, careful); mid.wait(10); r.stop(); wait(lambda: not r.ending); half = things(r); t("stopped in the middle: what it did is in the video and in the video's file", half == ["one", "two"] and list(state(r)["run"]["steps"]["effects.0"]["half"][""]["items"]) == half, half)
    r.start(); t("  ... it goes on, told exactly what is in already, and the video holds each edit once", done(r) and things(r) == ["one", "two", "three", "four"] and "one" in seen[1] and "nothing was taken back" in seen[1] and "added three" not in seen[1], (things(r), said(r), seen[-1][-900:])); t("  ... the log names all four, and the half is forgotten", all(f"added {i}" in r.load_content("log", 1)["text"] for i in ("one", "two", "three", "four")) and "half" not in r.S["effects.0"], r.load_content("log", 1))
    seen.clear(); r.note("fx", "bigger"); wait(lambda: r.R["fx"]["state"] == "approval"); t("  ... and is not told again in its next work", seen and "BROKEN OFF" not in seen[-1])
    deaf_n = [0]
    def deaf(w, text):
        """does everything anew whatever it is told, and gives its things no names"""
        deaf_n[0] += 1
        for k, c in enumerate(FOUR):
            if k == 2 and deaf_n[0] == 1: mid.set(); w.until_stopped()
            worked, a = w.edit({x: y for x, y in c.items() if x != "id"}); assert worked, a; answers.append(a)
        return "Done."
    mid, answers = threading.Event(), []; r = video(*CHANGE, deaf); mid.wait(10); r.stop(); wait(lambda: not r.ending); r.start(); t("an agent that lays everything anew all the same: code does not let the same thing in twice", done(r) and len(things(r)) == 4 and sum("In the video already" in a for a in answers) == 2, (things(r), answers, said(r)))
    n = [0]
    def breaks(w, text):
        n[0] += 1; told.append("BROKEN OFF" in text)
        if n[0] == 1: w.edit(FOUR[0], FOUR[1]); raise RuntimeError("the line was cut")
        [w.edit(c) for c in FOUR if f" added {c['id']} " not in text]; return "Done."
    told = []; r = video(CHANGE[0], [{**CHANGE[1][0], "breaks": "retry_once"}], breaks); t("a break in the middle and the second try by itself: the same", done(r) and told == [False, True] and things(r) == ["one", "two", "three", "four"], (told, things(r), said(r)))
    mid = threading.Event(); seen.clear(); r = video(*CHANGE, careful); mid.wait(10); d2 = r.folder + " after"; shutil.copytree(r.folder, d2); r.stop()      # the folder as it lies on the disk in the middle of the work: the app is gone without a word
    r2 = opened(d2, careful); st = r2.status(); r2.start(); t("the app dies in the middle: on the next start of it the same", st == "stopped" and done(r2) and things(r2) == ["one", "two", "three", "four"], (st, things(r2), said(r2)))
    mid = threading.Event(); seen.clear(); r = video(*CHANGE, careful); mid.wait(10); r.stop(); wait(lambda: not r.ending); Edit(os.path.join(r.folder, "project.json")).run([{"do": "remove", "items": "one"}], "you"); r.start(); t("what he took out himself meanwhile is not told as being there", done(r) and "added one" not in seen[1] and "added two" in seen[1] and sorted(things(r)) == ["four", "one", "three", "two"], (things(r), seen[-1][-700:]))

FAKE = '''import sys, json, time
say = lambda **o: print(json.dumps(o), flush=True); n = 0
for l in sys.stdin:
    n += 1; i = f"m{n}"
    say(type="stream_event", event={"type": "message_start", "message": {"id": i, "model": "claude-opus-5-6", "usage": {"input_tokens": 1000, "cache_creation_input_tokens": 10000, "cache_read_input_tokens": 50000, "output_tokens": 1}}})
    say(type="assistant", message={"id": i, "model": "claude-opus-5-6", "content": [{"type": "text", "text": "a"}], "usage": {"input_tokens": 1000, "cache_creation_input_tokens": 10000, "cache_read_input_tokens": 50000, "output_tokens": 1}})
    say(type="stream_event", event={"type": "message_delta", "usage": {"output_tokens": 5000}})
    say(type="stream_event", event={"type": "message_start", "message": {"id": i + "b", "model": "claude-opus-5-6", "usage": {"input_tokens": 0, "cache_read_input_tokens": 100000, "output_tokens": 1}}})
    for _ in range(10): say(type="stream_event", event={"type": "content_block_delta", "delta": {"type": "text_delta", "text": "x" * 400}})
    say(type="assistant", message={"id": i + "b", "model": "claude-opus-5-6", "content": [{"type": "tool_use", "name": "x", "input": {}}], "usage": {"output_tokens": 1}})
    if "GO ON" not in l: time.sleep(60)
    say(type="result", result="=== story ===\\nfine", total_cost_usd=0.5 * n, modelUsage={"claude-opus-5-6": {"inputTokens": 7, "outputTokens": 9}})
'''
def played(word=""):
    """crew.Worker as it is, only the program behind it is a small one that speaks like Claude Code"""
    real = subprocess.Popen
    def worker(self, who, a, heard):
        crew.subprocess.Popen = lambda cmd, **k: real([sys.executable, "-c", FAKE], **k)
        try: w = crew.Worker(who, a, ("", ""), "claude", heard)
        finally: crew.subprocess.Popen = real
        STARTED.append(w.p); ask = w.ask; w.ask = lambda text, pics=(): ask(text + word, pics); return w
    return worker
def credits():
    """what an agent used until it was stopped is counted"""
    price = 1000 * (4 * .001 + 8 * .01 + .2 * .05 + 20 * .005); second = 1000 * (.2 * .1 + 20 * .001); was, spec = flow_app.Flows.worker, flow_work.stand_in; flow_work.stand_in = lambda: None; one = lambda: video([Q_("story")], [P_("writer", ["idea"], ["story"])]); got = lambda r: r.S["writer.0"]["credits"]
    try:
        flow_app.Flows.worker = played(); r = one(); wait(lambda: got(r) >= price); time.sleep(0.3); live = got(r); r.stop(); wait(lambda: not r.ending); t("an agent stopped in the middle of its answer: every message until then is counted, with the prices of the diary", abs(got(r) - price - second) < 3 and live > price, (got(r), live, price + second))
        t("  ... it is in the video's sum and, some seconds later, in its file", r.view()["credits"] == round(got(r)) and wait(lambda: abs(state(r)["run"]["steps"]["writer.0"]["credits"] - got(r)) < .01, 5), state(r)["run"]["steps"]["writer.0"]); D = [json.loads(l) for f in os.listdir(places.LOGS) for l in open(os.path.join(places.LOGS, f), encoding="utf-8")]; w = [x["worth"] for x in D if x["what"] == "flow job"]; t("  ... and in the diary, so the page Usage says the same", w and abs(w[-1] * 1000 - got(r)) < 1, w)
        r = one(); wait(lambda: got(r) >= price); ended = wait(lambda: state(r)["run"]["steps"]["writer.0"]["credits"] >= price, 6); d2 = r.folder + " after"; shutil.copytree(r.folder, d2); n = got(opened(d2)); r.stop(); t("the app dies in the middle of an answer: what was paid until some seconds before is known afterwards", ended and n >= price, n)
        flow_app.Flows.worker = played(" GO ON"); r = one(); t("an answer that ends: the exact sum of Claude Code takes the place of the counted one", done(r) and abs(got(r) - 500) < .1, got(r))
        r = video([Q_("story", gate=True), Q_("more")], [{"id": "writer", "name": "Writer", "reads": ["idea"], "breaks": "stop", "steps": [{"works": ["a"], "gives": ["story"]}, {"works": ["b"], "gives": ["more"], "after": "story"}]}]); wait(lambda: r.R["story"]["state"] == "approval"); r.approve("story"); wait(lambda: r.S["writer.1"]["credits"] > 0); t("a conversation that goes on in the next step: each step pays its own", abs(got(r) - 500) < .1 and wait(lambda: r.S["writer.1"]["credits"] >= 499, 5), (got(r), r.S["writer.1"])); r.stop()
    finally: flow_app.Flows.worker, flow_work.stand_in = was, spec

def pieces():
    """a crew that is broken off: only the pieces that were not done are done and paid again"""
    SCENES = "\n\n".join(f"## Scene {k}\nwords {k}" for k in range(1, 7)); asked, hang, reached = [], [True], threading.Event()
    def play(w, text):
        if w.job.agent["id"] == "w": return "=== plan ===\n" + SCENES
        k = int(re.search(r"## Scene (\d)", text)[1]); asked.append(k); w.worth += 0.01
        if k > 4 and hang[0]: wait(lambda: len(w.job.run.d["half"]["team.0"]["keys"]) == 4); reached.set(); w.until_stopped()
        return f"=== got ===\nscene {k}, {len(asked)}"
    make = lambda: video([Q_("plan"), Q_("got")], [P_("w", ["idea"], ["plan"]), P_("team", ["plan"], ["got"], kind="crew", model="sonnet", crew={"rule": "one subagent per scene"})], play)
    r = make(); reached.wait(10); d2 = r.folder + " after"; shutil.copytree(r.folder, d2); kept = len(state(r)["crews"]["team.0"]); r.stop(); wait(lambda: not r.ending); t("four of six pieces are done and lie in the file at once, before the crew is through", kept == 4 and sorted(asked) == [1, 2, 3, 4, 5, 6], (kept, asked))
    hang[0] = False; asked.clear(); r2 = opened(d2, play); r2.start(); t("the app died then: afterwards only the two missing ones are done", done(r2) and sorted(asked) == [5, 6] and all(f"scene {k}," in r2.load_content("got", 1)["text"] for k in range(1, 7)), (asked, said(r2)))
    asked.clear(); r.start(); t("stopped by him: the same", done(r) and sorted(asked) == [5, 6] and round(r.S["team.0"]["credits"]) == 80, (asked, r.S["team.0"]))
    asked.clear(); hang[0] = True; reached.clear(); r.again("team"); reached.wait(10); r.stop(); wait(lambda: not r.ending); n = sorted(asked); asked.clear(); hang[0] = False; r.start(); t("also in a round that does all of them anew: what is new already is not done a third time", n == [1, 2, 3, 4, 5, 6] and done(r) and sorted(asked) == [5, 6], (n, asked))
    asked.clear(); r.again("team"); t("  ... and the next time he asks for all of it, all of it is done", wait(lambda: len(asked) == 6) and done(r), asked)
    asked.clear(); hang[0] = True; reached.clear(); r.again("team"); reached.wait(10); r.stop(); wait(lambda: not r.ending); hang[0] = False; asked.clear(); r.note("got", "all of them shorter"); held = wait(lambda: r.r["hold"] and not r.at_work()) and r.r["state"] == "running"; r.go_on(); wait(lambda: r.R["got"]["state"] == "approval"); t("a note that waits at the ceiling is not passed over: the video is not finished", held, (r.r["state"], r.r["hold"])); t("a new word of his in between reaches every piece", sorted(set(asked)) == [1, 2, 3, 4, 5, 6], (asked, r.R["got"], r.S["team.0"], r.r["state"], said(r)[-900:]))
    def lays(w, text):
        if w.job.agent["id"] == "w": return "=== plan ===\n" + SCENES
        k = int(re.search(r"## Scene (\d)", text)[1]); first = "BROKEN OFF" not in text; asked.append((k, first)); first and w.edit(TEXT(f"a{k}", "a", k / 10))
        if k == 6 and hang[0]: wait(lambda: len(w.job.run.d["half"]["team.0"]["keys"]) == 5); reached.set(); w.until_stopped()
        w.edit(TEXT(f"b{k}", "b", k / 10)); return "Laid."
    asked.clear(); hang[0] = True; reached.clear(); r = video([Q_("plan"), Q_("got", "change")], [P_("w", ["idea"], ["plan"]), P_("team", ["plan"], ["got"], kind="crew", model="sonnet", crew={"rule": "one subagent per scene"})], lays); reached.wait(10); r.stop(); wait(lambda: not r.ending); hang[0] = False; asked.clear(); r.start()
    t("a crew that works on the video: only the broken piece goes on, and it alone is told what is in already", done(r) and asked == [(6, False)] and sorted(things(r)) == sorted([f"{x}{k}" for x in "ab" for k in range(1, 7)]), (asked, things(r), said(r)))

def named():
    """a remark for a crew says in a field which pieces it is for: those work again, whatever its words are"""
    SHOTS = "\n\n".join(f"## Shot {k} | {k}-{k + 1} s\nwords {k}" for k in range(1, 25)); BOTH = "both are too dark, the rest is fine"; asked, texts, judged, forms = [], [], [0], []; none = object()
    def faults(*L): return json.dumps({"issues": [{"agent": "team", "problem": p, "fix": "lighter", **({} if v is none else {"pieces": v})} for p, v in L], "feedback": "seen"})
    def go(*says, crew_judge=False, plan=SHOTS):
        """one video: the judge says these one after the other, then that all is well"""
        for L in (asked, texts, forms): L.clear()
        judged[0] = 0; says = list(says)
        def play(w, text):
            i = w.job.agent["id"]; w.worth += 0.01
            if i == "w": return "=== plan ===\n" + plan
            if i == "team": k = int(re.search(r"## Shot (\d+)", text)[1]); texts.append((k, text)); asked.append(k); return f"=== got ===\nshot {k}, {len(asked)}"
            judged[0] += 1; forms.append(text); return says.pop(0) if says and (not crew_judge or "PART 7 OF" in text or "could not be read" in text) else faults()
        J = dict(kind="crew", model="sonnet", crew={"rule": "one subagent per part"}) if crew_judge else {}
        r = video([Q_("plan"), Q_("got"), Q_("review", "list")], [P_("w", ["idea"], ["plan"]), P_("team", ["plan"], ["got"], kind="crew", model="sonnet", crew={"rule": "one subagent per shot"}), P_("judge", ["got"], ["review"], finds="send_back", back=["team"], **J)], play); done(r, 30); return r
    paid = lambda r: round(r.S["team.0"]["credits"]); again = lambda: sorted(asked[24:]); fine = lambda r: r.r["state"] == "finished"
    r = go(faults((BOTH, ["Shot 3", "Shot 7"]))); t("a judge faults pieces 3 and 7 of 24 with the words \"both ... the rest\": those two work again, and two are paid", fine(r) and again() == [3, 7] and paid(r) == 26 * 10 and judged[0] == 2, (again(), paid(r), judged, said(r)))
    t("  ... the judge was told the names of the pieces, and he reads which ones went back", "Shot 1, Shot 2, Shot 3" in forms[0] and '"pieces"' in forms[0] and "sent it back to Team: Shot 3, Shot 7." in said(r), (forms[0][-900:], said(r)))
    r = go(faults(("too dark", ["Shot 3"]), ("a beret is missing", 7))); x = dict(texts[24:]); t("two remarks: each piece hears only its own; a bare number is a name too", again() == [3, 7] and "too dark" in x[3] and "beret" not in x[3] and "beret" in x[7] and "too dark" not in x[7], again())
    r = go(faults(("too dark", "all"))); t("\"all\" in the field: all 24", fine(r) and again() == list(range(1, 25)) and paid(r) == 48 * 10 and judged[0] == 2, (again(), paid(r)))
    r = go(faults((BOTH, ["Shot 3", "Shot 99"])), faults((BOTH, ["Shot 3", "Shot 7"]))); t("a piece that is not there: refused once with the real names, then taken", fine(r) and again() == [3, 7] and judged[0] == 3 and "Shot 99" in forms[1] and "Its pieces are: Shot 1, Shot 2" in forms[1], (again(), judged, forms[1][:500]))
    r = go(*[faults((BOTH, ["Shot 3", "Shot 99"]))] * 2); t("  ... named again: it goes to the piece that is there, he is told, and nobody asks a third time", fine(r) and again() == [3] and judged[0] == 3 and "it named Shot 99, which is not there" in said(r), (again(), judged, said(r)))
    r = go(*[faults(("all of them: " + BOTH, none))] * 2); t("an answer without the field, twice: nobody works again, nothing is paid for it, he is told, the video goes on", fine(r) and again() == [] and paid(r) == 24 * 10 and judged[0] == 2 and "did not say which pieces of the work of Team" in said(r) and BOTH in said(r), (again(), judged, said(r)))
    r = go(faults((BOTH, none)), faults((BOTH, ["Shot 7"]))); t("  ... the field is there when it is asked for it: that piece", again() == [7] and judged[0] == 2 + 1, (again(), judged))
    r = go(faults((BOTH, ["part 7"])), crew_judge=True); t("a judge that is a crew itself: the same", fine(r) and again() == [7] and paid(r) == 25 * 10, (again(), paid(r), said(r)))
    r = go(faults((BOTH, none)), faults((BOTH, ["Shot 7"])), crew_judge=True); t("  ... also when it has to be asked for the field", again() == [7], (again(), said(r)))
    r = go(faults(("x", [2])), faults(("x", ["Shot 2"])), plan=SHOTS.replace("## Shot 1 |", "## Shot 0 |").replace("## Shot 2 |", "## Shot 1 |").replace("## Shot 3 |", "## Shot 2 |")); t("a number that could be two pieces (Shot 2 is the third) is asked about, not guessed", fine(r) and again() == [2] and judged[0] == 3, (again(), judged))
    r = go(); r.note("got", BOTH, pieces=["Shot 3", "Shot 7"]); wait(lambda: r.R["got"]["state"] == "approval"); t("a note of the owner with the pieces known: only those", again() == [3, 7], again()); r.approve("got"); done(r)
    try: r.note("got", "darker", pieces=["Shot 99"]); no = ""
    except flow.Refused as e: no = str(e)
    t("  ... a piece that is not there is refused with the real names, and nothing starts", "Shot 1, Shot 2" in no and fine(r) and len(r.r["notes"]) == 1, no)
    n = len(asked); r.note("got", BOTH); wait(lambda: r.R["got"]["state"] == "approval" and len(asked) >= n + 24); t("  ... without the pieces his words are read as before: he is never passed over", len(asked) == n + 24, len(asked) - n)

def app():
    """one app for one folder of videos"""
    import socket
    with socket.socket() as s: s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    st = os.path.join(T, "one app"); note = os.path.join(st, "app.json"); os.makedirs(st); env = {**os.environ, "APP_NOTE": note}; go = lambda p, slow="": python(slow + "import sys, runpy; sys.argv = ['app.py', '--no-open', '--port', sys.argv[1]]; sys.path.insert(0, r'" + ENG + "'); runpy.run_path(r'" + os.path.join(ENG, "app.py") + "', run_name='__main__')", p, env=env, cwd=APP); info = lambda: safe.read_json(os.path.join(st, "app.lock")) or {}
    def answers():
        d = safe.read_json(note) or {}
        try:
            with urllib.request.urlopen(urllib.request.Request(d["address"] + "/here", headers={"X-Key": d["key"]}), timeout=2) as r: return json.load(r)
        except (OSError, KeyError, ValueError): return None
    SLOW = "import sys, time; sys.path.insert(0, r'" + ENG + "'); import edit, phone_app; I = phone_app.Phone.__init__\ndef late(self, *a, **k): time.sleep(4); I(self, *a, **k)\nphone_app.Phone.__init__ = late\n"
    A = [go(port, SLOW), go(port, SLOW)]; wait(lambda: any(p.poll() is not None for p in A), 25); out = [p for p in A if p.poll() is not None]; words = out[0].stdout.read() if out else ""; one = next(p for p in A if p not in out) if len(out) == 1 else None
    t("two starts in the same moment, and a slow one: one server, the other says plainly that it runs", one and "The app runs already for this folder of videos: process" in words and "not started a second time" in words and info().get("pid") == one.pid, (words, info()))
    t("  ... the first answers, at once", wait(lambda: (answers() or {}).get("pid") == one.pid, 30) and info().get("port") == port, (answers(), info())); b = go(port + 1); w = b.communicate(timeout=30)[0]; t("a second start later: the same, with its address", b.returncode == 1 and f"http://127.0.0.1:{port}" in w and (answers() or {}).get("pid") == one.pid, w)
    code = "import sys; sys.path.insert(0, r'" + ENG + "'); import app; app.window = lambda u: print('WINDOW', u.split('?')[0], flush=True)\n"; c = python(code + "print('lock', app.alone())", env=env, cwd=APP); w = c.communicate(timeout=60)[0]; t("a start with a window opens the window of the first", f"WINDOW http://127.0.0.1:{port}/" in w and "lock None" in w, w); c2 = python(code + "app.front = lambda: True; print('lock', app.alone())", env=env, cwd=APP); w2 = c2.communicate(timeout=60)[0]; t("a second double click opens no second window: the one there is comes to the front", "lock None" in w2 and "WINDOW" not in w2, w2)
    c = python(code + "app.running = lambda: None; print('lock', app.alone(patience=1))", env=env, cwd=APP); w = c.communicate(timeout=60)[0]; t("  ... and while the first is too busy to answer it says so and starts no second one", "The app is open already, but it does not answer" in w and "lock None" in w and "WINDOW" not in w, w)
    one.kill(); one.wait(); d = go(port); t("the first one died, its lock is still there: the next start works", os.path.isfile(os.path.join(st, "app.lock")) and wait(lambda: (answers() or {}).get("pid") == d.pid, 40) and info().get("pid") == d.pid, (info(), d.poll())); d.kill(); d.wait()

ALL = {"lock": lock, "beside": beside, "stop": stop, "edits": edits, "credits": credits, "crew": pieces, "named": named, "app": app}
try:
    for k, f in ALL.items():
        if len(sys.argv) < 2 or k in sys.argv[1:]:
            try: f()
            except Exception: import traceback; t(f"{k}: the check itself went through", False, traceback.format_exc()[-900:])
finally:
    for p in STARTED:
        if p.poll() is None: subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True) if os.name == "nt" else p.kill()
    time.sleep(0.5); shutil.rmtree(T, ignore_errors=True)
print(f"{ok} passed, {bad} failed"); sys.exit(1 if bad else 0)
