# python "research/workers by role/among us animation/kit/run.py" C:C1 D:D1 ...   (from the app's folder; SET:FOLDER)
import os, sys, json, re, heapq, math, shutil, subprocess, threading, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "tools"); from role_run import call
sys.stdout.reconfigure(encoding="utf-8")
BASE = "research/workers by role/among us animation"; KIT = BASE + "/kit"
read = lambda f: open(f, encoding="utf-8-sig").read()
def write(f, t):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "w", encoding="utf-8", newline="\n") as h: h.write(t)
HARD = bool(os.environ.get("HARD"))
ORDER = read(KIT + ("/ORDER2.md" if HARD else "/ORDER.md"))
F = {n: read(f"{KIT}/F_{n.split('.')[0]}.txt") for n in ("map.json", "events.json", "paths.json", "camera.json", "words.json", "look.js")}
if HARD: F["map.json"], F["events.json"] = read(KIT + "/F_map2.txt"), read(KIT + "/F_events2.txt")
# set G: the workers write meaning, code does the geometry
F_G = dict(F)
F_G["events.json"] = F["events.json"].replace('"x":<spot>,"y":<spot>', "").replace('"t1":<end>,}', '"t1":<end>}').replace("The one doing a task stands within 60 of x,y from t0 to t1.", "Code adds the task spot itself (where green stands).")
F_G["route.json"] = """FILE route.json (JSON, no comments). You never give coordinates of walking: code finds the way through the corridors.
{"crew":[{"id":"red","moves":[{"leave":<second he starts>,"arrive":<second he is there>,"room":"power","dx":0,"dy":0}, ...]}, ... all five: red, blue, green, yellow, purple]}
All start in mess (code places them). dx,dy = how far from the middle of that room he stops (to stand apart or close). He stays there until his next leave.
He walks at most 500 units a second: give enough time between leave and arrive (crossing the ship is about 1500-2500 units).
Do not write moves for the meeting: at meeting.t code seats all living in mess."""
if HARD: F_G["route.json"] += '\nTHE VENT: a move {"leave":<t>,"vent":true} makes red jump at that second from the power vent to the engine vent. Before it, give red a move to the power room with "at":"vent" (then dx,dy are not needed).'
F_G["shots.json"] = """FILE shots.json (JSON, no comments). You never give coordinates: code aims the camera.
{"shots":[{"t":0,"look":"all"},{"t":3.0,"look":["green"],"zoom":1.2}, ...]}
look = "all" (the whole ship) or a list of crew ids (blue after death = his body): code centres on them at second t. The camera glides from one shot to the next (give the same shot twice to hold still). zoom = screen pixels per world unit."""
OWN = lambda role: role[1]
# name, files, reads, job
def R(name, files, reads, job): return (name, files, reads, job)
J_MAP = "You keep where the crew are ALLOWED to go: the rooms and corridors."
J_STORY = "You keep WHAT HAPPENS and at which second: task, kill, report, meeting, votes, ejection."
J_MOVE = "You keep WHERE EVERY CREW MEMBER IS at every second of the whole video. Only walk inside rooms and corridors."
J_CAM = "You keep the CAMERA for the whole video."
J_WORDS = "You keep the WORDS on screen for the whole video."
J_LOOK = "You keep how things LOOK: the drawing code."
SIX = lambda reads: [R("map", ["map.json"], reads.get("map", []), J_MAP), R("look", ["look.js"], [], J_LOOK), R("story", ["events.json"], reads.get("story", []), J_STORY),
    R("movement", ["paths.json"], reads.get("movement", []), J_MOVE), R("camera", ["camera.json"], reads.get("camera", []), J_CAM), R("words", ["words.json"], reads.get("words", []), J_WORDS)]
def pick(roles, stages): d = {r[0]: r for r in roles}; return [[d[n] for n in s] for s in stages]
SETS = {
 "C": [[R("map", ["map.json"], [], J_MAP)], [R("story", ["events.json"], ["map.json"], J_STORY)], [R("movement", ["paths.json"], ["map.json", "events.json"], J_MOVE)],
       [R("show", ["camera.json", "words.json", "look.js"], ["map.json", "events.json", "paths.json"], "You keep what the viewer SEES: camera, words and the drawing code.")]],
 "D": pick(SIX({"story": ["map.json"], "movement": ["map.json", "events.json"], "camera": ["map.json", "events.json", "paths.json"], "words": ["events.json", "paths.json", "camera.json"]}), [["map", "look"], ["story"], ["movement"], ["camera"], ["words"]]),
 "E": pick(SIX({}), [["map", "look", "story", "movement", "camera", "words"]]),
 "F": [[R("space", ["map.json"], [], "You are the GEOMETRY keeper: every rectangle of the world."), R("look", ["look.js"], [], "You are the APPEARANCE keeper: the drawing code.")],
       [R("time", ["events.json", "words.json"], ["map.json"], "You are the TIME keeper: every second of the video - what happens when, and which words are on screen when.")],
       [R("motion", ["paths.json", "camera.json"], ["map.json", "events.json", "words.json"], "You are the MOTION keeper: everything that moves - the five crew and the camera.")]],
 "G": [[R("map", ["map.json"], [], J_MAP), R("look", ["look.js"], [], J_LOOK)], [R("story", ["events.json"], ["map.json"], J_STORY)],
       [R("route", ["route.json"], ["map.json", "events.json"], "You keep WHO GOES WHERE and when, by room name, for the whole video.")],
       [R("camera", ["shots.json"], ["events.json", "route.json"], J_CAM)], [R("words", ["words.json"], ["events.json", "shots.json"], J_WORDS)]],
}
# H: C with a Haiku manager. N: C with no look of the manager at the end unless code still finds a fault. HG/NG the same on G.
for new, old in (("H", "C"), ("N", "C"), ("HG", "G"), ("NG", "G")): SETS[new] = SETS[old]
for new, old in (("CL", "C"), ("GL", "G")): SETS[new] = SETS[old]
LOW = {"CL", "GL"}
MANAGER = {"H": "haiku", "HG": "haiku"}; FINAL_IF_FAULT = {"N", "NG"}
GSET = {"G", "HG", "NG", "GL"}

SEM = threading.Semaphore(6)
def ask(run, role, model, prompt, system, effort=None):
    with SEM: r = call(run, role, model, prompt, None, system=system, timeout=600, effort=effort)
    write(f"{run}/io/{int(time.time()*1000)}-{role.replace(':','_')}.txt", "### PROMPT\n" + prompt + "\n### ANSWER\n" + r["text"] + ("\n" + r["error"] if not r["ok"] else ""))
    return r["text"]
def unfence(t):
    m = re.search(r"```[a-zA-Z]*\n(.*?)```", t, re.S)
    return (m.group(1) if m else t).strip() + "\n"
def parse(text, files):
    parts = re.split(r"(?m)^[#* ]*=== *FILE +([\w.]+).*$", text)
    got = {parts[i]: unfence(parts[i + 1]) for i in range(1, len(parts) - 1, 2) if parts[i] in files}
    if not got and len(files) == 1 and text.strip(): got[files[0]] = unfence(text)
    return got
def answer_form(files): return "Answer with each of your files complete, each after a line `=== FILE <name>`: " + ", ".join(files) + ". No other text."

# ---- the code that does the geometry of set G
def loadj(run, n):
    try: return json.loads(read(f"{run}/{n}"))
    except Exception: return None
def compile_g(run):
    for n in ("paths.json", "camera.json"):
        if os.path.exists(f"{run}/{n}"): os.remove(f"{run}/{n}")
    try: os.path.exists(f"{run}/events.g.json") and os.remove(f"{run}/events.g.json")
    except OSError: pass
    m, e, rt, sh = (loadj(run, n) for n in ("map.json", "events.g.src.json", "route.json", "shots.json"))
    if e is not None: write(f"{run}/events.json", json.dumps(e))
    try:
        rooms = {r["id"]: r for r in m["rooms"]}; rects = m["rooms"] + m["corridors"]
        ins = lambda x, y: any(r["x"] <= x <= r["x"] + r["w"] and r["y"] <= y <= r["y"] + r["h"] for r in rects)
        def free(x, y): return ins(x, y) and all(ins(x + 40 * math.cos(a * math.pi / 4), y + 40 * math.sin(a * math.pi / 4)) for a in range(8))
        def line(a, b):
            n = int(math.dist(a, b) / 8) + 1
            return all(free(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1))
        G = 15; nodes = {(i, j) for i in range(0, 2000 // G + 1) for j in range(0, 2600 // G + 1) if free(i * G, j * G)}
        def near(p): return min(nodes, key=lambda n: math.dist((n[0] * G, n[1] * G), p))
        def way(a, b):
            s, g = near(a), near(b); q = [(0, 0, s, None)]; came = {}; cost = {s: 0}
            while q:
                _, c, n, par = heapq.heappop(q)
                if n in came: continue
                came[n] = par
                if n == g: break
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        k = (n[0] + dx, n[1] + dy)
                        if k in nodes and c + math.hypot(dx, dy) < cost.get(k, 1e9):
                            cost[k] = c + math.hypot(dx, dy); heapq.heappush(q, (cost[k] + math.dist(k, g), cost[k], k, n))
            if g not in came: return [a, b]   # no way: a straight line, the check will say "through wall"
            p = []; n = g
            while n: p.append((n[0] * G, n[1] * G)); n = came[n]
            p = [a] + p[::-1][1:-1] + [b]; out = [p[0]]; i = 0
            while i < len(p) - 1:
                j = len(p) - 1
                while j > i + 1 and not line(p[i], p[j]): j -= 1
                out.append(p[j]); i = j
            return out
        def spot(mv):
            if mv.get("at") == "vent": v = next(v for v in m["vents"] if v["room"] == mv["room"]); return (v["x"], v["y"])
            r = rooms[mv["room"]]; cl = lambda v, lo, hi: max(lo, min(hi, v))
            return (cl(r["x"] + r["w"] / 2 + mv.get("dx", 0), r["x"] + 45, r["x"] + r["w"] - 45), cl(r["y"] + r["h"] / 2 + mv.get("dy", 0), r["y"] + 45, r["y"] + r["h"] - 45))
        ids = ["red", "blue", "green", "yellow", "purple"]; mess = rooms["mess"]; mc = (mess["x"] + mess["w"] / 2, mess["y"] + mess["h"] / 2)
        ring = lambda i, n, rad: (mc[0] + rad * math.cos(2 * math.pi * i / n), mc[1] + rad * math.sin(2 * math.pi * i / n))
        rad = max(80, min(130, min(mess["w"], mess["h"]) / 2 - 45))
        kt, mt, victim = e["kill"]["t"], e["meeting"]["t"], e["kill"]["victim"]
        crew = []
        for i, cid in enumerate(ids):
            here = ring(i, 5, rad); keys = [{"t": 0, "x": here[0], "y": here[1]}]; now = 0
            moves = next((c["moves"] for c in rt["crew"] if c["id"] == cid), [])
            for mv in sorted(moves, key=lambda v: v["leave"]):
                if mv["leave"] >= (kt if cid == victim else mt): break
                if mv.get("vent"):
                    v = next(v for v in m["vents"] if v["room"] == "engine"); tj = max(now, mv["leave"]); keys.append({"t": tj, "x": here[0], "y": here[1]}); here = (v["x"], v["y"]); keys.append({"t": tj, "x": here[0], "y": here[1], "jump": True}); now = tj; continue
                t0 = max(now, mv["leave"]); t1 = max(t0 + 0.1, mv["arrive"]); to = spot(mv); p = way(here, to)
                L = sum(math.dist(p[k], p[k + 1]) for k in range(len(p) - 1)) or 1
                keys.append({"t": t0, "x": here[0], "y": here[1]}); d = 0
                for k in range(1, len(p)):
                    d += math.dist(p[k - 1], p[k]); keys.append({"t": round(t0 + (t1 - t0) * d / L, 3), "x": p[k][0], "y": p[k][1]})
                here = to; now = t1
            crew.append({"id": cid, "keys": keys})
        live = [c for c in crew if c["id"] != victim]
        for i, c in enumerate(live): s = ring(i, 4, rad); c["keys"].append({"t": mt, "x": s[0], "y": s[1], "jump": True})
        write(f"{run}/paths.json", json.dumps({"crew": crew}))
    except Exception as x: write(f"{run}/compile.txt", "paths: " + repr(x)); return
    def pos(cid, t):
        k = next(c for c in crew if c["id"] == cid)["keys"]
        if cid == victim and t > kt: t = kt
        if t <= k[0]["t"]: return (k[0]["x"], k[0]["y"])
        for a, b in zip(k, k[1:]):
            if t < b["t"]:
                if b.get("jump"): return (a["x"], a["y"])
                f = (t - a["t"]) / ((b["t"] - a["t"]) or 1); return (a["x"] + (b["x"] - a["x"]) * f, a["y"] + (b["y"] - a["y"]) * f)
        return (k[-1]["x"], k[-1]["y"])
    try:
        for k in e["tasks"]:
            p = pos(k["who"], (k["t0"] + k["t1"]) / 2); k["x"], k["y"] = round(p[0]), round(p[1])
        write(f"{run}/events.json", json.dumps(e))
        keys = []
        x0 = min(r["x"] for r in m["rooms"]); x1 = max(r["x"] + r["w"] for r in m["rooms"]); y0 = min(r["y"] for r in m["rooms"]); y1 = max(r["y"] + r["h"] for r in m["rooms"])
        for s in sorted(sh["shots"], key=lambda v: v["t"]):
            if s["look"] == "all": keys.append({"t": s["t"], "x": (x0 + x1) / 2, "y": (y0 + y1) / 2, "zoom": math.floor(min(1080 / (x1 - x0 + 4), 1920 / (y1 - y0 + 4)) * 1000) / 1000})
            else:
                ps = [pos(c, s["t"]) for c in s["look"]]
                keys.append({"t": s["t"], "x": sum(p[0] for p in ps) / len(ps), "y": sum(p[1] for p in ps) / len(ps), "zoom": s.get("zoom", 1.0)})
        write(f"{run}/camera.json", json.dumps({"keys": keys}))
    except Exception as x: write(f"{run}/compile.txt", "camera: " + repr(x))

def check(run, side="left", g=False):
    if g: compile_g(run)
    p = subprocess.run(["node", KIT + ("/check2.js" if HARD else "/check.js"), run, side], capture_output=True, text=True, encoding="utf-8", timeout=90)
    try: r = json.loads(p.stdout)
    except ValueError: r = {"faults": [{"file": "look.js", "type": "code", "msg": "the check itself stopped on these files (a drawing function probably loops): " + p.stderr[-200:]}], "summary": ""}
    if g:  # a fault of a file the code makes belongs to the file it is made from
        back = {"paths.json": "route.json", "camera.json": "shots.json"}
        for f in r["faults"]:
            src = back.get(f["file"])
            if src and (f["type"] == "file"):
                f["msg"] = f["file"] + " could not be made from your file (wrong fields, unknown room or crew id, or a file it needs is broken)"
            if src: f["file"] = src
        for n in ("route.json", "shots.json"):
            if loadj(run, n) is None: r["faults"].append({"file": n, "type": "file", "msg": n + " is missing or not valid JSON"})
    return r

def put(run, files, g):
    for n, t in files.items(): write(f"{run}/{'events.g.src.json' if g and n == 'events.json' else n}", t)
def get(run, n, g):
    f = f"{run}/{'events.g.src.json' if g and n == 'events.json' else n}"
    return read(f) if os.path.exists(f) else "(missing)"
def shown(run, names, g): return "\n".join(f"--- {n} ---\n{get(run, n, g)}" for n in names)
def flist(faults): return "\n".join(f"- [{f['file']}] {f['msg']}" for f in faults[:14])

def side_by_side(jobs):
    """the first alone (it writes the shared sheet into the cache), then the rest at once"""
    if not jobs: return []
    out = [jobs[0]()]
    if jobs[1:]:
        with ThreadPoolExecutor(6) as p: out += list(p.map(lambda j: j(), jobs[1:]))
    return out

def page(run):
    d = {n: loadj(run, n + ".json") for n in ("map", "events", "paths", "camera", "words")}
    look = get(run, "look.js", False)
    write(run + "/page.html", "<!doctype html><meta charset=utf-8><canvas id=c width=1080 height=1920 style=height:95vh></canvas>\n<script>var module={exports:{}};\n" + look + "\nvar LOOK=module.exports; module=undefined;</script>\n<script>" + read(KIT + "/player.js") +
          "</script>\n<script>const D=" + json.dumps(d) + ",x=document.getElementById('c').getContext('2d');let s=performance.now();(function f(n){Player.frame(x,D,LOOK,((n-s)/1000)%20);requestAnimationFrame(f)})(s)</script>\n")

def roles_run(setname, run):
    stages = SETS[setname]; g = setname in GSET; fm = F_G if g else F; model = MANAGER.get(setname, "sonnet")
    roles = [r for s in stages for r in s]; allfiles = [f for r in roles for f in r[1]]
    base = ORDER + "\n# The file formats (every run uses these)\n" + "\n".join(fm[n] for n in allfiles)
    if g: base += "\nIn this team the walking ways, the task spot and the camera coordinates are worked out by code.\n"
    alone = all(not r[2] for r in roles)
    sheet = ask(run, "manager:sheet", model,
        "You are the manager. The team:\n" + "\n".join(f"- {r[0]}: writes {', '.join(r[1])}; sees {', '.join(r[2]) or 'no other file'}. {r[3]}" for r in roles) +
        "\nWrite ONLY the short shared sheet every worker reads: the facts two workers must agree on (seconds of each moment, who is where, names)" +
        (". No worker sees another's file, so the sheet must fix every number two of them share, including all rectangles of rooms and corridors and the spots." if alone else ". Do not do a worker's job (no file contents).") + " At most 35 lines.", base)
    write(run + "/sheet.md", sheet)
    system = "You are one worker in a team. You have no tools. You keep your own file(s) about one thing for the whole video. Check your numbers against the rules before answering. Answer only in the asked form.\n\n" + base + "\n# Shared sheet from the manager\n" + sheet
    def head(r): return f"YOUR ROLE: {r[0]}. {r[3]}\nYou write: {', '.join(r[1])}.\n" + (f"\nThe files of others you build on:\n{shown(run, r[2], g)}\n" if r[2] else "")
    def make(r, tag, extra=""):
        def job():
            text = ask(run, tag + r[0], "haiku", head(r) + extra + "\n" + answer_form(r[1]), system, "low" if setname in LOW else None)
            put(run, parse(text, r[1]), g)
        return job
    for s in stages: side_by_side([make(r, "") for r in s])
    res = {"faults_draft": check(run, "left", g)["faults"]}
    for f in allfiles:
        p = f"{run}/{'events.g.src.json' if g and f == 'events.json' else f}"
        if os.path.exists(p): write(f"{run}/draft/{f}", read(p))
    def code_rounds(side, tag, extra="", rounds=2):
        called = []
        for n in range(rounds):
            any_ = False
            for s in stages:
                faults = check(run, side, g)["faults"]
                jobs = []
                for r in s:
                    mine = [f for f in faults if f["file"] in r[1]]
                    if mine:
                        called.append(r[0]); any_ = True
                        jobs.append(make(r, tag, extra + f"\nYour present file(s):\n{shown(run, r[1], g)}\n\nA CODE CHECK FOUND these faults in your file(s). Repair every one and keep the rest as it is:\n{flist(mine)}\n"))
                side_by_side(jobs)
            if not any_: break
        return called
    res["repairs_making"] = code_rounds("left", "repair:")
    r = check(run, "left", g); res["faults_after_code"] = r["faults"]
    if not (setname in FINAL_IF_FAULT and not r["faults"]):
        v = ask(run, "manager:read", model, f"You are the manager. You see only this summary of the joined result, no picture.\n{r['summary']}\nFaults code still finds:\n{flist(r['faults']) or '(none)'}\n\nAnswer with one line: `OK`, or `ROLE <name>: <the one change it must make>` (roles: {', '.join(x[0] for x in roles)}).", base)
        res["verdict"] = v.strip()[:600]
        m = re.search(r"ROLE\s+\**(\w+)\**\s*:\s*(.+)", v)
        who = next((x for x in roles if m and x[0] == m.group(1)), None)
        if who:
            make(who, "manager-asked:", f"\nYour present file(s):\n{shown(run, who[1], g)}\n\nThe manager asks for this change, keep the rest: {m.group(2)}\n")()
            res["repairs_making"] += code_rounds("left", "repair:", rounds=1)
    res["faults_made"] = check(run, "left", g)["faults"]
    for f in allfiles:
        p = f"{run}/{'events.g.src.json' if g and f == 'events.json' else f}"
        if os.path.exists(p): write(f"{run}/made/{f}", read(p))
    page(run)
    # ---- the fix
    owner = next(x for x in roles if "map.json" in x[1]); old = get(run, "map.json", g)
    note = f"A NOTE FROM THE USER (it overrides the order): {NOTE}"
    make(owner, "fix:", f"\nYour present file(s):\n{shown(run, owner[1], g)}\n\n{note}\nChange only what the note touches.\n")()
    first = check(run, "right", g)["faults"]; res["faults_fix_first"] = first
    res["code_says_look_again"] = sorted({x[0] for x in roles for f in first if f["file"] in x[1]})
    extra = f"\n{note}\nBecause of it map.json changed. OLD map.json:\n{old}\nNEW map.json:\n{get(run, 'map.json', g)}\n"
    res["fix_looked_again"] = [owner[0]] + code_rounds("right", "fix:", extra)
    res["faults_fixed"] = check(run, "right", g)["faults"]
    return res

NOTE = "The POWER room (where the kill happens) must now lie in the RIGHT half of the map, not the left. Everything else of the story stays."
def alone_run(setname, run):
    model = "sonnet" if setname == "A" else "haiku"; files = list(F)
    system = "You make all the files yourself. Check your numbers against the rules before answering. Answer only in the asked form.\n\n" + ORDER + "\n# The file formats\n" + "\n".join(F.values())
    put(run, parse(ask(run, "alone", model, "Make the whole video. " + answer_form(files), system), files), False)
    res = {"faults_draft": check(run)["faults"], "repairs_making": []}
    if setname == "L":   # one Haiku holding everything, but the code check speaks back twice
        for n in range(2):
            faults = check(run)["faults"]
            if not faults: break
            put(run, parse(ask(run, "repair:alone", "haiku", f"Your present files:\n{shown(run, files, False)}\n\nA CODE CHECK FOUND these faults. Repair every one, keep the rest:\n{flist(faults)}\n\nAnswer only with the files you change, each complete after a line `=== FILE <name>`.", system), files), False)
            res["repairs_making"].append("alone")
    res["faults_made"] = check(run)["faults"]
    for f in files:
        if os.path.exists(f"{run}/{f}"): write(f"{run}/made/{f}", read(f"{run}/{f}"))
    page(run)
    put(run, parse(ask(run, "fix:alone", model, f"Your present files:\n{shown(run, files, False)}\n\nA NOTE FROM THE USER (it overrides the order): {NOTE}\nAnswer only with the files you change, each complete after a line `=== FILE <name>`.", system), files), False)
    res["faults_fix_first"] = res["faults_fixed"] = check(run, "right")["faults"]
    if setname == "L":
        faults = res["faults_fixed"]
        if faults:
            put(run, parse(ask(run, "fix:alone", "haiku", f"Your present files:\n{shown(run, files, False)}\n\nNOTE (overrides the order): {NOTE}\nCODE CHECK FOUND:\n{flist(faults)}\nAnswer only with the files you change, after `=== FILE <name>` lines.", system), files), False)
            res["faults_fixed"] = check(run, "right")["faults"]
    res["fix_looked_again"] = ["alone"]
    return res

def numbers(run, res):
    rows = [json.loads(l) for l in read(run + "/ledger.jsonl").splitlines() if l.strip()]
    mk = [r for r in rows if not r["role"].startswith("fix:")]; fx = [r for r in rows if r["role"].startswith("fix:")]
    for name, rr in (("make", mk), ("fix", fx)):
        d = sum(r["dollars"] for r in rr)
        res[name] = {"calls": len(rr), "dollars": round(d, 5), "seconds": round(max(r["start"] + r["seconds"] for r in rr) - min(r["start"] for r in rr), 1) if rr else 0,
                     "manager_share": round(sum(r["dollars"] for r in rr if r["role"].startswith("manager")) / d, 2) if d else 0, "max_input": max([r["in"] + r["cache_written"] + r["cache_read"] for r in rr] or [0])}
    return res

def one(spec):
    setname, folder = spec.split(":"); run = f"{BASE}/runs/{folder}"
    if os.path.exists(run): shutil.rmtree(run)
    os.makedirs(run)
    try:
        res = numbers(run, alone_run(setname, run) if setname in ("A", "B", "L") else roles_run(setname, run))
    except Exception as x:
        import traceback; write(run + "/crash.txt", traceback.format_exc()); print(folder, "CRASH", repr(x), flush=True); return
    res["set"] = setname; write(run + "/result.json", json.dumps(res, indent=1, ensure_ascii=False))
    print(f"{folder}: draft {len(res['faults_draft'])} made {len(res['faults_made'])} fixed {len(res['faults_fixed'])} | make ${res['make']['dollars']} {res['make']['seconds']}s {res['make']['calls']} calls mgr {res['make']['manager_share']} | fix ${res['fix']['dollars']} {res['fix']['seconds']}s {res.get('fix_looked_again')}", flush=True)

if __name__ == "__main__":
    with ThreadPoolExecutor(len(sys.argv) - 1) as p: list(p.map(one, sys.argv[1:]))
