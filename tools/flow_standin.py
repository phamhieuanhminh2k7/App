# A stand-in for the app's server, to build and check the pages of preview/ with no engine: it serves preview/ as engine/app.py does and answers
# the contract of the workflow (REAL BUILD.md, section 4) with a pretend run. Every step is a timer: no model, nothing paid, no file of the owner,
# no sound. Everything lives in memory and is gone when it stops.
# usage: python tools/flow_standin.py [preview folder] [port] [note file]      the note file gets {"address", "key"}, as the app's own does
#   STANDIN_SPEED: how many times faster than the mock the pretend run goes (default 1)
import os, sys, io, re, json, time, copy, queue, secrets, threading, subprocess
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote
from PIL import Image, ImageDraw
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(APP, "preview"); PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8797
NOTE = sys.argv[3] if len(sys.argv) > 3 else os.environ.get("APP_NOTE") or os.path.join(APP, "cache", "flow_standin.json"); SPEED = float(os.environ.get("STANDIN_SPEED", "1"))
GUARD = threading.RLock(); EARS = []; KEY = secrets.token_urlsafe(16)
class Refused(Exception): pass
def tell(o):
    s = json.dumps(o, ensure_ascii=False)
    with GUARD:
        for q in EARS: q.put(s)

# ---------- the sample skills (the mock's, in the contract's shape) ----------
def res(id, name, kind, x, y, **o): return {"id": id, "name": name, "type": "made", "kind": kind, "gate": False, "about": "", "x": x, "y": y, **o}
def step(works, gives, after=None): return {"works": works, "gives": gives, "after": after}
def fixed(*L): return [{"name": n, "count": c} for n, c in L]
def rules(*L): return [{"text": t, "date": d, "video": v} for t, d, v in L]
def agent(id, name, x, y, **o): return {"id": id, "name": name, "kind": "one", "model": "opus", "reads": [], "waits": [], "fixed": [], "always": [], "steps": [], "crew": None, "tool": None, "breaks": "retry_once", "finds": None, "instructions": "", "examples": [], "checks": [], "rules": [], "x": x, "y": y, **o}
def among_us():
    MT = ["model_script", "voice_time"]
    return {"resources": [
        res("footage", "Footage", "video", 16, 200, type="variable"), res("translation", "Footage translation", "text", 418, 200, about="The game at 1 frame a second, written as text"), res("script", "Script", "text", 820, 200, gate=True),
        res("voice_ins", "Voice instruction", "text", 1050, 105), res("model_script", "Model script", "text", 1050, 170, about="The script as the agents read it"), res("cutouts", "Cut-out footage", "video", 1050, 215), res("side_ask", "Side footage request", "list", 1050, 300),
        res("side", "Side footage", "video", 1240, 300, type="variable", asked_by="side_ask"), res("voice", "Voice", "sound", 1452, 85), res("voice_time", "Voice timeline", "list", 1452, 125), res("side_cut", "Side cut-outs", "video", 1642, 300),
        res("assign", "Assignments", "list", 2052, 190, gate=True, about="The plan: footage, resource and agent of each part"), res("cut", "Change: the cut", "change", 2290, 190), res("fx_log", "Effects: log", "log", 2502, 60), res("fx", "Effects: change", "change", 2502, 100),
        res("an", "Animation: change", "change", 2502, 290), res("an_log", "Animation: log", "log", 2502, 330), res("sd", "Side things: change", "change", 2912, 175), res("sd_log", "Side things: log", "log", 2912, 215), res("review", "Workflow review", "list", 3322, 195), res("final", "Final video", "video", 3724, 195)],
      "agents": [
        agent("analysis", "Footage analysis", 206, 200, kind="crew", model="sonnet", reads=["footage"], crew={"rule": "The game is cut into parts. Each part gets two subagents with different jobs: events, places. Code joins their lines.", "size": "2 jobs per part"}, tool="footage_analysis",
              steps=[step(["events: what happens", "places: where he is, who is there", "join into one translation"], ["translation"])], instructions="Read the pictures at 1 frame a second.\nOne line per second: the time, then what is seen.\nWrite only what is on the screen.\nA name that cannot be read: write \"unreadable\".", examples=["translation of Video 4.txt"], checks=["Every second has a line", "No line without a time"], rules=rules(("Say the colour of every player in the room.", "2026-12-18", "Video 4"))),
        agent("writer", "Script writer", 608, 200, reads=["translation"], fixed=fixed(("Approved scripts", 5), ("Narrator's character", 1)), steps=[step(["write the script"], ["script"]), step(["voice instruction", "model script", "cut out the footage", "ask for side footage"], ["voice_ins", "model_script", "cutouts", "side_ask"], "script")],
              instructions="Read the whole translation before the first line.\nOpen with the question the viewer wants answered.\nParts: hook, bridge, clues, the catch, the ending.\nEvery clue is something seen in the footage, with its time.\nWrite in the narrator's character.\nShort sentences. No word the narrator would not say.", examples=["script of Video 3.txt", "script of Video 4.txt", "script of Video 5.txt"], checks=["Every clue has a time in the footage", "The hook does not name the impostor", "Under 180 seconds when read"],
              rules=rules(("The bridge is one sentence.", "2026-12-15", "Video 3"), ("Say why a clue matters right after it.", "2026-12-18", "Video 4"), ("Keep the secret until the catch.", "2026-12-20", "Video 5"))),
        agent("voice_tool", "Voice maker", 1240, 105, kind="tool", model=None, tool="voice_maker", reads=["voice_ins"], steps=[step(["make the voice", "time every word"], ["voice", "voice_time"])], instructions="Voice: the narrator of this skill.\nOne sound file per line.\nLines that did not change are not made again.", checks=["Every line has a sound file"]),
        agent("side_an", "Side footage analysis", 1430, 300, kind="crew", model="sonnet", reads=["side"], crew={"rule": "One subagent per clip.", "size": "1 per clip"}, steps=[step(["review each clip", "cut out and translate"], ["side_cut"])], instructions="Compare each clip with what the request asked for.\nCut out the usable seconds.\nTranslate them like the game footage.", checks=["Every clip has a verdict"]),
        agent("alloc", "Allocator", 1840, 190, reads=["model_script", "voice_time", "cutouts", "side_cut"], steps=[step(["allocate the parts"], ["assign"]), step(["cut the video"], ["cut"], "assign")], instructions="For each part of the script: which footage, which resource, which agent.\nThe picture shows what the voice says at that second.\nNo second without a picture.", checks=["No gap in the timeline", "Every part has footage"], rules=rules(("Hold a clue on screen for at least 2 seconds.", "2026-12-20", "Video 5"))),
        agent("fxa", "Effects", 2290, 80, reads=["assign"], fixed=fixed(("Effects and memes", 42)), always=MT, steps=[step(["effects and memes"], ["fx_log", "fx"])], instructions="Work only on the parts assigned to you.\nAn effect starts on the word it belongs to.\nWrite every change in the log with its time.", examples=["effects of Video 5.mp4"], checks=["Every effect is in the log"], rules=rules(("Never the same meme twice in one video.", "2026-12-15", "Video 3"))),
        agent("ana", "Animation", 2290, 310, reads=["assign"], fixed=fixed(("Sticker library", 1)), always=MT, steps=[step(["animations"], ["an", "an_log"])], instructions="Work only on the parts assigned to you.\nStickers come from the library.\nWrite every change in the log with its time.", examples=["animation of Video 5.mp4"], checks=["Every animation is in the log"]),
        agent("sda", "Side things", 2700, 195, model="sonnet", reads=["fx", "an", "cut"], waits=["fx", "an"], fixed=fixed(("Music and sounds", 1)), always=MT, steps=[step(["subtitles", "music and sounds", "nothing laid over another"], ["sd", "sd_log"])], instructions="Subtitles follow the voice timeline.\nMusic stays under the voice.\nMove a subtitle that covers an effect.", checks=["Every word has a subtitle", "Nothing covers a subtitle"]),
        agent("wrev", "Workflow reviewer", 3110, 195, reads=["fx_log", "an_log", "sd_log"], finds="send_back", steps=[step(["read every change log", "find what overlaps"], ["review"])], instructions="Compare the three logs second by second.\nName the agent, the time and the problem.", checks=["Every problem names one agent"]),
        agent("frev", "Final reviewer", 3512, 195, reads=["review"], finds="tell_me", steps=[step(["watch the whole video"], ["final"])], instructions="Watch from the first second to the last.\nCompare with the approved script.", checks=["The length matches the voice"])],
      "back": [{"from": "wrev", "to": "fxa"}, {"from": "wrev", "to": "sda"}, {"from": "wrev", "to": "ana"}]}
def mandarin():
    return {"resources": [res("idea", "Story idea", "text", 16, 190, type="variable"), res("story", "Story", "text", 418, 190, gate=True), res("lines", "Voice instruction", "text", 648, 150), res("pics", "Picture list", "list", 648, 230), res("voice", "Voice", "sound", 1050, 150), res("final", "Final video", "video", 1452, 190)],
      "agents": [agent("sw", "Story writer", 206, 190, reads=["idea"], fixed=fixed(("Approved stories", 2)), steps=[step(["write the story"], ["story"]), step(["voice instruction", "list the pictures"], ["lines", "pics"], "story")], instructions="Words a beginner knows.\nThe story is told slowly, then at normal speed."),
        agent("vm", "Voice maker", 838, 150, kind="tool", model=None, tool="voice_maker", reads=["lines"], steps=[step(["make the voice"], ["voice"])], instructions="Two speeds: slow, normal."),
        agent("fm", "Film maker", 1240, 190, reads=["voice", "pics"], fixed=fixed(("Pictures", 1)), steps=[step(["draw the pictures", "put the film together"], ["final"])], instructions="One picture per sentence.")], "back": []}
def shorter():
    f = among_us(); a = next(x for x in f["agents"] if x["id"] == "writer"); a["steps"][0]["works"][0] = "write the script, hook under 5 s"; a["instructions"] = "The hook is one sentence, under 5 seconds.\n" + a["instructions"]; a["rules"].append({"text": "Cut the greeting.", "date": "2026-12-21", "video": "Video 5"}); return f
SKILLS = {"Among Us Short": {"main": among_us(), "shorter hook": shorter()}, "Slow Mandarin story": {"main": mandarin()}, "Stream clip": {"main": {"resources": [], "agents": [], "back": []}}}
CHATS = {}                                                                   # (skill, branch, agent or None) -> [{who, text}]
def of(name, branch="main"):
    if name not in SKILLS: raise Refused("There is no such skill")
    b = branch or "main"
    if b not in SKILLS[name]: raise Refused("There is no such branch")
    return SKILLS[name][b]
def skill(name, branch="main"): return {"name": name, "branch": branch or "main", "format": 2, **of(name, branch)}
def change(name, branch, ops):
    """all of the ops or none of them"""
    f = copy.deepcopy(of(name, branch)); new = name; one = lambda L, i: next((x for x in L if x["id"] == i), None)
    for o in ops:
        k = o.get("op"); A, R = f["agents"], f["resources"]
        if k == "agent.add":
            if one(A + R, o["agent"]["id"]): raise Refused("This id is taken")
            A.append({**agent(o["agent"]["id"], "New agent", 0, 0), **o["agent"]})
        elif k == "resource.add":
            if one(A + R, o["resource"]["id"]): raise Refused("This id is taken")
            R.append({**res(o["resource"]["id"], "New resource", "text", 0, 0), **o["resource"]})
        elif k == "agent.set":
            a = one(A, o["id"]); s = dict(o["set"]); back = s.pop("back", None)
            if not a: raise Refused("There is no such agent")
            if "name" in s and not s["name"].strip(): raise Refused("A name is needed")
            if any(not one(R, r) for r in s.get("reads", [])): raise Refused("An agent links to a resource, not to an agent")
            for st in s.get("steps", []):
                for g in st["gives"]:
                    m = next((x for x in A if x is not a and any(g in t["gives"] for t in x["steps"])), None)
                    if m: raise Refused(f"{one(R, g)['name']} is already made by {m['name']}")
            a.update(s)
            if back is not None: f["back"] = [b for b in f["back"] if b["from"] != a["id"]] + [{"from": a["id"], "to": t} for t in back]
            for x in A: x["waits"] = [w for w in x.get("waits", []) if w in x["reads"]]
        elif k == "resource.set":
            r = one(R, o["id"])
            if not r: raise Refused("There is no such resource")
            r.update(o["set"])
            if not r["gate"]:
                for a in A:
                    for st in a["steps"]:
                        if st["after"] == r["id"]: st["after"] = None
        elif k == "agent.delete": f["agents"] = [a for a in A if a["id"] != o["id"]]; f["back"] = [b for b in f["back"] if o["id"] not in (b["from"], b["to"])]
        elif k == "resource.delete":
            i = o["id"]; f["resources"] = [r for r in R if r["id"] != i]
            for r in f["resources"]:
                if r.get("asked_by") == i: r["asked_by"] = None
            for a in A:
                a["reads"] = [x for x in a["reads"] if x != i]; a["waits"] = [x for x in a.get("waits", []) if x != i]; a["always"] = [x for x in a["always"] if x != i]
                for st in a["steps"]: st["gives"] = [g for g in st["gives"] if g != i]; st["after"] = None if st["after"] == i else st["after"]
        elif k == "move":
            x = one(A + R, o["id"])
            if x: x["x"], x["y"] = o["x"], o["y"]
        elif k == "rule.add": one(A, o["id"])["rules"].append({"text": o["text"], "date": time.strftime("%Y-%m-%d"), "video": o.get("video") or ""})
        elif k == "rule.delete": one(A, o["id"])["rules"].pop(int(o["index"]))
        elif k == "rename":
            to = o["to"].strip()
            if not to or (to != name and to in SKILLS): raise Refused("This name is taken")
            new = to
        else: raise Refused(f"Unknown: {k}")
    SKILLS[name][branch or "main"] = f
    if new != name:
        L = list(SKILLS.items()); SKILLS.clear(); SKILLS.update((new if n == name else n, s) for n, s in L)
        for v in VIDEOS.values():
            if v.skill == name: v.skill = new
    return skill(new, branch)

# ---------- the videos and their pretend runs ----------
DUR = {"analysis": [3.2], "writer": [3.4, 2.8], "voice_tool": [2.6], "side_an": [2.2], "alloc": [3, 2], "fxa": [3], "ana": [3.8], "sda": [2.4], "wrev": [2], "frev": [2.4]}
CR = {"analysis": 1300, "writer": 2700, "voice_tool": 120, "side_an": 300, "alloc": 1500, "fxa": 900, "ana": 1400, "sda": 500, "wrev": 400, "frev": 600}
STAGE = {"voice": 1, "cut": 2, "fx": 3, "an": 4, "sd": 5, "final": 5}
VIDEOS = {}; MATERIALS = [{"id": "rec1", "name": "Recording 1.mp4", "length": 511}, {"id": "clip1", "name": "Clip vent.mp4", "length": 11}, {"id": "clip2", "name": "Clip map.mp4", "length": 13}]
class Video:
    def __init__(self, name, title, skill, branch="main", done=False):
        self.name, self.title, self.skill, self.branch, self.at = name, title, skill, branch, time.time(); self.version = 1; self.n = 0; self.log = []; self.given = {}; self.reset()
        if done:
            for r in self.R.values(): r.update(state="ready", v=1)
            for k, s in self.S.items(): a = k.rsplit(".", 1)[0]; s.update(state="done", credits=round(CR.get(a, 300) / len(self.agent(a)["steps"])), seconds=round(self.dur(k) * 40)); s["left"] = 0
            self.state = "finished"; self.told = True; self.voice_failed = self.sent = True; self.say("Final reviewer", "The video is finished.")
    def reset(self):
        self.state = "new"; self.R = {}; self.S = {}; self.notes = []; self.back = None; self.says = []; self.asked = set(); self.told = False; self.voice_failed = self.sent = False
        if self.skill: self.fill()
    def fill(self):
        """what the skill has and the run does not know yet"""
        f = self.flow()
        for r in f["resources"]: self.R.setdefault(r["id"], {"state": "empty", "v": 0, "notes": []})
        for a in f["agents"]:
            for i, _ in enumerate(a["steps"]): self.S.setdefault(f"{a['id']}.{i}", {"state": "todo", "mode": "", "now": "", "progress": 0, "credits": 0, "seconds": 0, "error": "", "left": 0, "total": 1, "target": None})
    def flow(self): return of(self.skill, self.branch)
    def agent(self, i): return next(a for a in self.flow()["agents"] if a["id"] == i)
    def res(self, i): return next(r for r in self.flow()["resources"] if r["id"] == i)
    def steps(self): return [(a, i, s, self.S[f"{a['id']}.{i}"]) for a in self.flow()["agents"] for i, s in enumerate(a["steps"])]
    def reads(self, a, s): return [s["after"]] if s["after"] else a["reads"]
    def dur(self, k): a, i = k.rsplit(".", 1); L = DUR.get(a, []); return L[int(i)] if int(i) < len(L) else 2
    def maker(self, r): return next(((a, i, s, x) for a, i, s, x in self.steps() if r in s["gives"]), None)
    def out(self):
        if not self.skill: return None
        S = {k: {q: s[q] for q in ("state", "mode", "now", "progress", "credits", "seconds", "error")} for k, s in self.S.items()}
        return {"state": self.state, "credits": sum(s["credits"] for s in S.values()), "resources": copy.deepcopy(self.R), "steps": S, "notes": copy.deepcopy(self.notes), "back": self.back, "says": copy.deepcopy(self.says)}
    def word(self):
        if self.state == "new": return "new"
        if any(s["state"] == "failed" for s in self.S.values()) or any(r["state"] in ("approval", "give") for r in self.R.values()): return "waits"
        return {"running": "working"}.get(self.state, self.state)
    def tell(self): tell({"type": "flow", "video": self.name, "run": self.out()})
    def say(self, who, text, ask=None): self.n += 1; self.says.append({"id": f"s{self.n}", "who": who, "text": text, "ask": ask, "done": False})
    def close(self, kind, key, value):
        for l in self.says:
            if l["ask"] and l["ask"]["kind"] == kind and l["ask"].get(key) == value: l["done"] = True
    def approval(self, r, a, note=False):
        self.close("approve", "resource", r); x = self.R[r]; x["state"] = "approval"; n = self.res(r)["name"]
        self.say(a["name"], f"Done with your note. **{n} v{x['v']}** waits for your approval." if note else f"**{n}** is ready. I stop here until you approve it.", {"kind": "approve", "resource": r})
    def downstream(self, r, seen=None):
        seen = seen if seen is not None else []
        for a, i, s, x in self.steps():
            if r in self.reads(a, s) and not any(x is y[3] for y in seen):
                seen.append((a, i, s, x))
                for g in s["gives"]: self.downstream(g, seen)
        return seen
    def recheck(self, s, x):
        x["state"] = "check"
        for g in s["gives"]:
            if self.R[g]["state"] == "ready": self.R[g]["state"] = "check"
    def approve(self, r):
        x = self.R.get(r)
        if not x or x["state"] != "approval": raise Refused("It does not wait for your approval")
        x["state"] = "ready"; self.close("approve", "resource", r); self.state = "running"
        if x.pop("after", None):
            for n in self.notes: n["open"] = n["open"] and n["on"] != r
            D = [d for d in self.downstream(r) if d[3]["state"] == "done"]
            for a, i, s, y in D: self.recheck(s, y)
            self.say("Video", "Passed on. " + ("They adjust: " + ", ".join(dict.fromkeys(d[0]["name"] for d in D)) + "." if D else "")); self.told = False
    def note(self, r, at, text):
        x = self.R.get(r); m = self.maker(r) if x else None
        if not m or x["state"] not in ("ready", "approval"): raise Refused(f"{self.res(r)['name']} is not made yet")
        a, i, s, y = m; self.n += 1; self.notes.append({"id": f"n{self.n}", "on": r, "at": at, "text": text, "open": True}); x["notes"].append({"text": text, "at": at, "v": x["v"]}); x["state"] = "making"
        self.close("approve", "resource", r); self.say("you", (f"{int(at // 60)}:{int(at % 60):02d} · " if at is not None else "") + text)
        y.update(state="working", mode="note", now=s["works"][0], target=r, left=2.4, total=2.4); self.state = "running"; self.told = False
    def give(self, r, m):
        x = self.R.get(r)
        if not x or self.res(r)["type"] != "variable": raise Refused("This is not yours to give")
        self.given[r] = m; x["state"] = "ready"; x["v"] = 1; self.close("give", "resource", r)
        if self.state != "new": self.state = "running"
    def again(self, i):
        for a, n, s, x in self.steps():
            if a["id"] == i and x["state"] in ("done", "check"):
                self.recheck(s, x)
                for g in s["gives"]:
                    for d in self.downstream(g):
                        if d[3]["state"] == "done": self.recheck(d[2], d[3])
        self.state = "running"; self.told = False
    def go_on(self, i):
        for a, n, s, x in self.steps():
            if a["id"] == i and x["state"] == "failed": x.update(state="todo", error="")
        self.close("go_on", "agent", i); self.state = "running"
    def finish(self, a, i, s, x):
        cr = round(CR.get(a["id"], 300) / len(a["steps"])); mode = x["mode"]; x.update(progress=1, now="", left=0); x["seconds"] += round(x["total"] * 40)
        if mode == "note":
            r = x["target"]; y = self.R[r]; y["v"] += 1; y["after"] = True; x.update(state="done", mode=""); x["credits"] += round(cr * 0.3); self.approval(r, a, True); self.version += 1; return
        if a["id"] == "voice_tool" and not self.voice_failed:
            self.voice_failed = True; why = "The daily limit of the voice service was reached at line 31 of 45. The 31 lines are kept."; x.update(state="failed", error=why, progress=31 / 45)
            for g in s["gives"]: self.R[g]["state"] = "empty"
            self.say(a["name"], f"I stopped. {why}", {"kind": "go_on", "agent": a["id"]}); return
        adj = mode == "adjust"; x["credits"] += round(cr * (0.25 if adj else 1)); x.update(state="done", mode="")
        if self.back == a["id"]: self.back = None
        for g in s["gives"]:
            y = self.R[g]; y["v"] = max(1, y["v"] + (1 if adj or not y["v"] else 0)); y["state"] = "ready"
            if self.res(g)["gate"] and not adj: self.approval(g, a)
        if a["finds"] == "send_back" and not self.sent and any(b["from"] == a["id"] and b["to"] == "sda" for b in self.flow()["back"]):
            self.sent = True; self.back = "sda"; b = self.agent("sda")
            for n, t in enumerate(b["steps"]): self.recheck(t, self.S[f"sda.{n}"])
            self.recheck(s, x); self.say(a["name"], f"Two things are laid over each other at 1:12: a subtitle and a meme. I sent it back to **{b['name']}**.")
        if any(g in STAGE for g in s["gives"]): self.version += 1
    def tick(self, d):
        if not self.skill or self.state != "running": return False
        self.fill(); moved = False
        for a, i, s, x in self.steps():
            if x["state"] == "working":
                x["left"] -= d; x["progress"] = round(max(0, min(1, 1 - x["left"] / x["total"])), 2); W = s["works"]; x["now"] = W[min(len(W) - 1, int(x["progress"] * len(W)))] if W else ""; moved = True
                if x["left"] <= 0: self.finish(a, i, s, x)
        for a, i, s, x in self.steps():
            if x["state"] in ("todo", "check") and self.reads(a, s) and all(self.R[r]["state"] == "ready" for r in self.reads(a, s)) and (i == 0 or self.S[f"{a['id']}.{i - 1}"]["state"] == "done"):
                adj = x["state"] == "check"; t = self.dur(f"{a['id']}.{i}") * (0.45 if adj else 1); x.update(state="working", mode="adjust" if adj else "", left=t, total=t, progress=0, now=(s["works"] or [""])[0]); moved = True
                for g in s["gives"]: self.R[g]["state"] = "making"
        for r in self.flow()["resources"]:
            q = r.get("asked_by")
            if r["type"] == "variable" and q and self.R[q]["state"] == "ready" and self.R[r["id"]]["state"] == "empty":
                self.R[r["id"]]["state"] = "give"; m = self.maker(q); self.say(m[0]["name"] if m else "Video", f"The script needs **{r['name']}**: 2 short clips.", {"kind": "give", "resource": r["id"]}); moved = True
        if not self.told and self.S and all(x["state"] == "done" for x in self.S.values()) and all(r["state"] == "ready" for r in self.R.values()):
            self.told = True; self.state = "finished"; self.say(self.flow()["agents"][-1]["name"], "The video is finished."); moved = True
        return moved
    def stage(self): return 0 if not self.skill else max([0] + [n for r, n in STAGE.items() if r in self.R and self.R[r]["v"] > 0])
def add(v): VIDEOS[v.name] = v; return v
add(Video("projects/video_6", "Video 6", "Among Us Short")); add(Video("projects/video_5", "Video 5", "Among Us Short", "shorter hook", True)); add(Video("projects/video_4", "Video 4", "Among Us Short", done=True)); add(Video("projects/video_3", "Video 3", "Among Us Short", done=True))
add(Video("projects/mandarin_2", "Video 2", "Slow Mandarin story", done=True)); add(Video("projects/mandarin_1", "Video 1", "Slow Mandarin story", done=True)); add(Video("projects/old_test", "A first test", None))
SHOWN = None; SETTINGS = {"out": "D:/Finished videos", "theme": "dark", "accent": "clay", "text": "normal", "tell": False, "phone": False, "small": True, "resume": True, "awake": True, "guard": 30, "credits_per_dollar": 1000, "voice_key": {"path": "", "there": False, "default": True}}
def video(n):
    if n not in VIDEOS: raise Refused("There is no such video")
    return VIDEOS[n]
def timer():
    last = {}; seen = {}
    while True:
        time.sleep(0.1)
        with GUARD:
            for v in list(VIDEOS.values()):
                if v.tick(0.1 * SPEED) and (time.time() - last.get(v.name, 0) > 0.25 or v.word() != seen.get(v.name)): last[v.name] = time.time(); seen[v.name] = v.word(); v.tell()
                elif v.name in seen and v.state != "running" and seen[v.name] != v.word(): seen[v.name] = v.word(); v.tell()
            if SHOWN and SHOWN.version != getattr(SHOWN, "sent_version", 0): tell(state())

# ---------- what a resource holds, and the small fixed project of the preview ----------
PARTS = [(0, "Hook", "One of them walked right past the body."), (9, "Bridge", "Watch the clock on the wall."), (16, "The first clue", "Lime says he was in Electrical."), (52, "The second clue", "The door log says something else."), (96, "The catch", "Nobody can be in two rooms at once."), (150, "The ending", "So I pressed the button.")]; LONG = 168
clock = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
def text_of(v, r, n):
    k = r["kind"]; x = r["id"]
    if x == "translation": return "\n".join(f"{clock(s)} | Cafeteria | {w}" for s, w in enumerate(["the game starts", "Lime walks left", "Rose stands at the table", "Lime leaves by the lower door", "the map is opened", "Electrical is marked", "Blue comes in", "Blue does the wires"]))
    if x in ("script", "model_script"): return "\n".join(f"## {i} {h}\n{('Ask yourself who was missing.' if n > 1 and i == 1 else t)}" for i, (_, h, t) in enumerate(PARTS, 1))
    if x == "voice_time": return "\n".join(f"{clock(a)} {t}" for a, _, t in PARTS)
    if k == "list": return "\n".join(f"- {clock(a)} {h}: footage {clock(a * 2)} to {clock(a * 2 + 8)}" for a, h, _ in PARTS) if x == "assign" else "- the vent in Electrical, 5 s\n- the map with the lower door, 6 s" if x == "side_ask" else "- nothing laid over another" if x == "review" else "- one\n- two"
    if k in ("log", "change"): return "\n".join(f"- {clock(t)} added: {w}{' (moved, ' + str(n) + ')' if n > 1 and i == 1 else ''}" for i, (t, w) in enumerate([(12, "zoom on Lime"), (47, "red arrow"), (88, "clock")]))
    return f"{r['name']}, version {n}"
_pics = {}
def picture(name, c, shape):
    if name not in _pics:
        im = Image.new("RGBA", (300, 300)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, 291, 291), 40, fill=c) if shape == "box" else d.polygon([(10, 110), (180, 110), (180, 40), (290, 150), (180, 260), (180, 190), (10, 190)], fill=c) if shape == "arrow" else d.rounded_rectangle((0, 110, 299, 190), 24, fill=c)
        b = io.BytesIO(); im.save(b, "PNG"); _pics[name] = b.getvalue()
    return _pics[name]
picture("a1.png", (240, 210, 100, 255), "box"); picture("a2.png", (229, 100, 95, 255), "arrow"); picture("a3.png", (255, 255, 255, 235), "bar"); _frames = {}
def frame(n):
    n = n // 30 * 30
    if n not in _frames:
        im = Image.new("RGB", (640, 360)); d = ImageDraw.Draw(im); q = n // 30
        for y in range(0, 360, 4): d.rectangle((0, y, 640, y + 4), fill=(24 + (q * 7) % 40, 44 + y // 12, 66 + (q * 11) % 50))
        x = 60 + (q * 37) % 480; d.ellipse((x, 180, x + 70, 270), fill=(120, 200, 90)); d.rectangle((250, 110, 390, 150), fill=(60, 72, 86)); b = io.BytesIO(); im.save(b, "JPEG", quality=80); _frames[n] = b.getvalue()
    return _frames[n]
def plan(v):
    n = v.stage(); item = lambda id, kind, a, b, **o: {"id": id, "kind": kind, "a": a, "b": b, "changes": [], "effects": [], **o}; ends = [p[0] for p in PARTS[1:]] + [LONG]; T = []
    if n: T.append({"id": "shots", "kind": "shots", "zone": [0, 388, 1080, 1137], "zone_name": "band", "items": [item(f"part_{i}", "clip", a, b, resource="game", src=[a, b], parts=[]) if n >= 2 else item(f"part_{i}", "scene", a, b, background={"color": [30, 32, 38]}, parts=[]) for i, ((a, _, _), b) in enumerate(zip(PARTS, ends), 1)]})
    pic = lambda id, f, a, b, h, x, y: item(id, "image", a, b, pics=[f], height=h, tall=300, ax=150, ay=150, place={"x": x, "y": y}, lasts=1, src=[0, 1])
    over = ([pic(f"meme_{t}", "a1.png", t, t + 4, 260, 830, 560) for t in (12, 47, 88, 131)] if n >= 3 else []) + ([pic(f"arrow_{t}", "a2.png", t, t + 5, 300, 420, 900) for t in (22, 42, 70, 104, 140)] if n >= 4 else [])
    if over: T.append({"id": "over", "kind": "over", "zone": [0, 0, 1080, 1920], "zone_name": "frame", "items": over})
    if n >= 5: T.append({"id": "words", "kind": "over", "zone": [0, 0, 1080, 1920], "zone_name": "frame", "items": [pic(f"line_{i}", "a3.png", a, b, 620, 540, 1380) for i, ((a, _, _), b) in enumerate(zip(PARTS, ends), 1)]})
    total = LONG if n else 5
    return {"sounds": [], "title": v.title, "W": 1080, "H": 1920, "fps": 30, "total": total, "count": total * 30, "outside": {"fill": "blurred_copy", "of": "band", "brightness": 0.8} if n else {"fill": "color", "color": [0, 0, 0]}, "media": {"game": {"mark": "1", "w": 640, "h": 360, "fps": 30, "last": LONG * 30}}, "edges": {}, "tracks": T,
            "say": [{"a": a, "b": min(b, a + 6), "id": f"line{i:02d}", "text": t, "words": [[w, a + k * 0.4] for k, w in enumerate(t.split())]} for i, ((a, _, t), b) in enumerate(zip(PARTS, ends), 1)] if n else [], "pictures": sorted({f for t in T for i in t["items"] for f in i.get("pics", [])})}
def state():
    if SHOWN: SHOWN.sent_version = SHOWN.version
    return {"type": "state", "version": SHOWN.version if SHOWN else 0, "problem": "", "sound": 0, "left": 0, "changed": [], "who": "", "project": SHOWN.name if SHOWN else None, "undo": 0, "redo": 0}
def chat(v): return {"type": "chat_all", "log": v.log if v else [], "busy": False, "others": 0, "behind": 0, "live": "", "resume": 0, "model": "opus", "effort": "medium", "mode": "default", "context": None, "shorten": False}
INFO = {"type": "claude", "models": [{"value": "opus", "id": "claude-opus-5-6", "name": "Opus 5.6", "about": "", "more": False, "levels": ["low", "medium", "high"]}, {"value": "sonnet", "id": "claude-sonnet-5-6", "name": "Sonnet 5.6", "about": "", "more": False, "levels": ["low", "medium", "high"]}], "usual": {"model": "opus", "effort": "medium"}, "limits": [{"kind": "session", "name": "5 hours", "percent": 12, "until": None, "level": ""}], "at": 0, "plan": "max"}

# ---------- the routes ----------
def get(path, q):
    if path == "flow/skills": return {"skills": [{"name": n, "branches": list(b), "videos": [{"name": v.name, "title": v.title, "state": v.word(), "branch": v.branch} for v in VIDEOS.values() if v.skill == n]} for n, b in SKILLS.items()]}
    if path == "flow/skill": return {"skill": skill(q.get("name"), q.get("branch"))}
    if path == "flow/skill/chat": return {"lines": CHATS.get((q.get("name"), q.get("branch") or "main", q.get("agent") or None), [])}
    if path == "flow/video":
        v = video(q.get("name"))
        if not v.skill: raise Refused("This video has no skill")
        v.fill(); s = skill(v.skill, v.branch); return {"video": {"name": v.name, "title": v.title, "skill": v.skill, "branch": v.branch}, "skill": s, "run": v.out(), "materials": mats(v)}
    if path == "flow/video/resource":
        v = video(q.get("name")); r = v.res(q.get("id")); n = int(q.get("v") or v.R[r["id"]]["v"]); g = v.given.get(r["id"]); return {"kind": r["kind"], "v": n, "text": g["text"] if isinstance(g, dict) else text_of(v, r, n)}
    if path == "videos": return [{"name": v.name, "title": v.title, "at": v.at, "length": LONG, "width": 1080, "height": 1920, "size": 1, "example": False} for v in VIDEOS.values()]
    if path == "days": return []
    if path in ("recordings", "chats", "steps"): return []
    if path == "plan" and SHOWN: return plan(SHOWN)
def mats(v): return {"variable": MATERIALS, "fixed": [{"name": x["name"], "agent": a["name"], "count": x["count"]} for a in v.flow()["agents"] for x in a["fixed"]]}
def post(path, a):
    global SHOWN
    if path == "flow/skill":
        try: return {"ok": True, "skill": change(a["name"], a.get("branch"), a["ops"])}
        except Refused as e: return {"ok": False, "why": str(e)}
        finally: tell({"type": "flow_skill", "name": a["name"]})
    if path == "flow/skill/new":
        n = a["name"].strip()
        if not n or n in SKILLS: raise Refused("This name is taken")
        SKILLS[n] = {"main": {"resources": [], "agents": [], "back": []}}; tell({"type": "flow_skill", "name": n}); return {"ok": True, "name": n}
    if path == "flow/branch":
        S = SKILLS[a["name"]]; b = (a.get("branch") or "").strip()
        if a["do"] == "new":
            if not b or b in S: raise Refused("This name is taken")
            S[b] = copy.deepcopy(S[a.get("from") or "main"])
        elif b == "main" or b not in S: raise Refused("There is no such branch")
        else:
            if a["do"] == "up": S["main"] = S[b]
            del S[b]
            for v in VIDEOS.values():
                if v.skill == a["name"] and v.branch == b: v.branch = "main"
        tell({"type": "flow_skill", "name": a["name"]}); return {"ok": True, "branches": list(S)}
    if path == "flow/skill/chat":
        n, b, g = a["name"], a.get("branch") or "main", a.get("agent"); L = CHATS.setdefault((n, b, g), []); x = next((x for x in of(n, b)["agents"] if x["id"] == g), None)
        def line(who, text): L.append({"who": who, "text": text}); tell({"type": "flow_chat", "name": n, "agent": g, "who": who, "text": text})
        line("you", a["text"])
        if x: change(n, b, [{"op": "rule.add", "id": g, "text": a["text"], "video": ""}]); tell({"type": "flow_skill", "name": n})
        threading.Timer(0.5, lambda: line(x["name"] if x else "Workflow", "Stand-in: no model answers here." + (" Your line is in my learnt rules." if x else ""))).start(); return {"ok": True}
    if path == "flow/skill/pick":
        x = next(x for x in of(a["name"], a.get("branch"))["agents"] if x["id"] == a["id"]); x["fixed"].append({"name": "Picked", "count": 2}) if a["to"] == "fixed" else x["examples"].append("picked example.txt"); return {"ok": True, "skill": skill(a["name"], a.get("branch"))}
    if path == "flow/skill/test":
        n, g = a["name"], a["agent"]; w = next(x["name"] for x in of(n, a.get("branch"))["agents"] if x["id"] == g); t = f"Stand-in: a test on {video(a['video']).title}, nothing was run."; CHATS.setdefault((n, a.get("branch") or "main", g), []).append({"who": w, "text": t}); tell({"type": "flow_chat", "name": n, "agent": g, "who": w, "text": t}); return {"ok": True}
    if path == "flow/video/new":
        of(a["skill"], a.get("branch")); n = "projects/" + (re.sub(r"\W+", "_", a["title"].lower()).strip("_") or "video"); k = n; i = 2
        while k in VIDEOS: k = f"{n}_{i}"; i += 1
        add(Video(k, a["title"], a["skill"], a.get("branch") or "main")); tell({"type": "flow_skill", "name": a["skill"]}); return {"ok": True, "video": k}
    if path.startswith("flow/video/"):
        v = video(a["video"]); do = path.rsplit("/", 1)[1]
        if do == "pick": MATERIALS.append({"id": f"rec{len(MATERIALS)}", "name": f"Recording {len(MATERIALS)}.mp4", "length": 402}); return {"materials": mats(v)}
        if do == "add": MATERIALS.extend({"id": i, "name": UPLOADED[i], "length": 30} for i in a["files"]); return {"materials": mats(v)}
        if do == "give": v.give(a["resource"], a.get("material"))
        elif do == "run":
            if v.state == "finished": raise Refused("Everything is done")
            v.state = "running"
        elif do == "stop": v.state = "stopped"
        elif do == "approve": v.approve(a["resource"])
        elif do == "note": v.note(a["on"], a.get("at"), a["text"])
        elif do == "again": v.again(a["agent"])
        elif do == "go_on": v.go_on(a["agent"])
        else: return None
        v.tell(); return {"ok": True}
    if path == "open": SHOWN = video(a["name"]); tell(state()); tell(chat(SHOWN)); return {"ok": True}
    if path == "rename": video(a["name"]).title = a["title"]; return {"ok": True}
    if path == "bin":
        v = video(a["name"]); del VIDEOS[v.name]
        if SHOWN is v: SHOWN = None; tell(state())
        return {"ok": True}
    if path == "settings": SETTINGS.update(a); tell({"type": "settings", "settings": SETTINGS}); return {"ok": True}
    if path == "say":
        for k, t in (("you", a["text"]), ("claude", "Stand-in: no model answers here.")): e = {"id": secrets.token_hex(5), "kind": k, "text": t}; SHOWN.log.append(e); tell({"type": "chat", "entry": e})
        return {"ok": True}
    if path == "fresh": SHOWN.log.clear(); tell(chat(SHOWN)); return {"ok": True}
    if path in ("choose", "usage", "stop", "go_on", "shorten", "logs", "reveal", "edit", "picture", "pick", "pick_out", "attach", "version", "answer", "export", "skill"): return {"ok": True, "files": []}
UPLOADED = {}
_scripts = {}
def script(name):
    f = os.path.join(PAGE, name); s = os.stat(f).st_mtime_ns
    if _scripts.get(name, (0,))[0] != s:
        r = subprocess.run(["node", "--no-warnings", "-e", "const m=require('module'),f=require('fs');process.stdout.write(m.stripTypeScriptTypes(f.readFileSync(process.argv[1],'utf8')))", f], capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if r.returncode: raise RuntimeError(r.stderr.decode("utf-8", "replace"))
        _scripts[name] = (s, r.stdout)
    return _scripts[name][1]
class Answer(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def give(self, body, kind="application/json", code=200, more=()):
        body = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode(); self.send_response(code)
        for k, v in (("Content-Type", kind), ("Content-Length", str(len(body))), ("Cache-Control", "no-store"), *more): self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)
    def mine(self): return self.headers.get("X-Key") == KEY or f"key{PORT}={KEY}" in self.headers.get("Cookie", "")
    def do_GET(self):
        u = urlparse(self.path); p = unquote(u.path).strip("/"); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if not p and q.get("key") == KEY: return self.give(b"", "text/plain", 303, (("Location", "/"), ("Set-Cookie", f"key{PORT}={KEY}; HttpOnly; SameSite=Strict; Path=/")))
        if not self.mine(): return self.give(b"This window has no key.", "text/plain", 403)
        try:
            if not p: return self.give(open(os.path.join(PAGE, "index.html"), "rb").read(), "text/html; charset=utf-8")
            if re.fullmatch(r"[a-z]+\.js", p) and os.path.exists(os.path.join(PAGE, p[:-3] + ".ts")): return self.give(script(p[:-3] + ".ts"), "text/javascript; charset=utf-8")
            if re.fullmatch(r"[a-z]+\.css", p) and os.path.exists(os.path.join(PAGE, p)): return self.give(open(os.path.join(PAGE, p), "rb").read(), "text/css; charset=utf-8")
            if p == "events": return self.events()
            if p.startswith("frame/"): return self.give(frame(int(p.split("/")[-1])), "image/jpeg")
            if p.startswith("picture/") and p[8:] in _pics: return self.give(_pics[p[8:]], "image/png")
            with GUARD: out = get(p, q)
            self.give(out if out is not None else b"", code=200 if out is not None else 404)
        except (BrokenPipeError, ConnectionError): pass
        except Exception as e: self.sorry(e)
    def events(self):
        q = queue.Queue(); self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Connection", "close"); self.end_headers(); self.close_connection = True
        with GUARD:
            for o in (state(), {"type": "settings", "settings": SETTINGS}, chat(SHOWN), {"type": "folder", "work": "D:/Work", "recent": [], "elsewhere": []}, INFO): q.put(json.dumps(o, ensure_ascii=False))
            EARS.append(q)
        try:
            while True:
                try: s = q.get(timeout=10)
                except queue.Empty: s = None
                self.wfile.write((f"data: {s}\n\n" if s else ": still here\n\n").encode()); self.wfile.flush()
        except OSError: pass
        finally:
            with GUARD: EARS.remove(q)
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if not self.mine(): return self.give(b"", "text/plain", 403)
        if urlparse(self.path).path == "/upload":                             # a dropped file: only its name is kept
            i = secrets.token_hex(4); n = unquote(self.headers.get("X-Name", "file")); UPLOADED[i] = n; return self.give({"id": i, "name": n, "kind": "video", "size": len(body), "thumb": "", "path": "D:/Dropped/" + n})
        try:
            with GUARD: out = post(urlparse(self.path).path.strip("/"), json.loads(body or b"{}"))
            self.give(out if out is not None else b"", code=200 if out is not None else 404)
        except (BrokenPipeError, ConnectionError): pass
        except Exception as e: self.sorry(e)
    def sorry(self, e):
        try: self.give((str(e) or e.__class__.__name__).encode(), "text/plain; charset=utf-8", 400 if isinstance(e, Refused) else 500)
        except OSError: pass
class Server(ThreadingHTTPServer):
    daemon_threads = True
    def handle_error(self, request, address):
        if not isinstance(sys.exc_info()[1], OSError): super().handle_error(request, address)
if __name__ == "__main__":
    server = Server(("127.0.0.1", PORT), Answer); threading.Thread(target=timer, daemon=True).start(); os.makedirs(os.path.dirname(os.path.abspath(NOTE)), exist_ok=True)
    json.dump({"address": f"http://127.0.0.1:{PORT}", "key": KEY}, open(NOTE, "w", encoding="utf-8")); print(f"the stand-in is at http://127.0.0.1:{PORT}/?key={KEY}", flush=True); server.serve_forever()
