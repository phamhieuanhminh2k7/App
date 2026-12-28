# A stand-in for the app's server, to build and check the pages of preview/ with no engine: it serves preview/ as engine/app.py does and answers
# the contract of the workflow (REAL BUILD.md, section 4) with a pretend run. Every step is a timer: no model, nothing paid, no file of the owner,
# no sound. Everything lives in memory and is gone when it stops.
# Build 2 (cache/short-log/BUILD 2.md, part B) is played too: steps with own reads, requests, questions, parking, expected credits and the ceiling,
# what switches itself off, the learner with its proposals, notes by reach. The project where all of it happens, "Count shorts", is put in by
# POST /standin/more (only the check asks for it), so the other projects stay as they were.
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
def res(id, name, kind, x, y, **o): return {"id": id, "name": name, "type": "made", "kind": kind, "gate": False, "about": "", "off_after": None, "off": None, "quiet": 0, "x": x, "y": y, **o}
def step(works, gives, after=None, reads=()): return {"works": works, "gives": gives, "after": after, "reads": list(reads)}
def fixed(*L): return [{"name": n, "count": c} for n, c in L]
def rules(*L): return [{"text": t, "date": d, "video": v, "reach": "always", "when": "", "reason": ""} for t, d, v in L]
def agent(id, name, x, y, **o): return {"id": id, "name": name, "kind": "one", "model": "opus", "reads": [], "waits": [], "fixed": [], "always": [], "steps": [], "crew": None, "tool": None, "breaks": "retry_once", "finds": None, "instructions": "", "examples": [], "checks": [], "rules": [], "questions": [], "off_after": None, "off": None, "quiet": 0, "work": None, "x": x, "y": y, **o}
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
# who works inside the Film maker's step (engine/flow_skill.py, inside), and what they did in its videos (engine/flow_app.py, inside)
TEAM = [{"id": "plan", "title": "Manager", "role": "manager", "model": "sonnet", "works": "Give every picture its order."}, {"id": "places", "title": "Places", "role": "worker", "model": "haiku", "works": "Draw the place of one picture."}, {"id": "figures", "title": "Figures", "role": "worker", "model": "haiku", "works": "Say for every picture who stands where, how large, which way each one looks and what they hold in their hands, from the first second to the last one of it."},
    {"id": "motion", "title": "Donaudampfschifffahrtsgesellschaftskapitaensmuetzenbewegung", "role": "worker", "model": "haiku", "works": "Say what moves."}, {"id": "look", "title": "Look", "role": "reviewer", "model": "sonnet", "works": "Name what is wrong and whose it is."}]
def did_(calls, credits, seconds, *models, back=0): return {"calls": calls, "credits": credits, "seconds": seconds, "back": back, "models": list(models)}
def team_did(seat): return {"plan": did_(1, 21.4, 30, "sonnet"), "places": did_(12, 6.2, 80, "haiku", back=2), "figures": did_(3, 0.4, 15, "haiku", "sonnet"), "look": did_(1, 18, 22, "sonnet"), **({"seat": did_(1, 0.6, 4, "haiku")} if seat else {})}
def mandarin():
    return {"resources": [res("idea", "Story idea", "text", 16, 190, type="variable"), res("story", "Story", "text", 418, 190, gate=True), res("lines", "Voice instruction", "text", 648, 150), res("pics", "Picture list", "list", 648, 230), res("voice", "Voice", "sound", 1050, 150), res("final", "Final video", "video", 1452, 190)],
      "agents": [agent("sw", "Story writer", 206, 190, reads=["idea"], fixed=fixed(("Approved stories", 2)), steps=[step(["write the story"], ["story"]), step(["voice instruction", "list the pictures"], ["lines", "pics"], "story")], instructions="Words a beginner knows.\nThe story is told slowly, then at normal speed."),
        agent("vm", "Voice maker", 838, 150, kind="tool", model=None, tool="voice_maker", reads=["lines"], steps=[step(["make the voice"], ["voice"])], instructions="Two speeds: slow, normal."),
        agent("fm", "Film maker", 1240, 190, reads=["voice", "pics"], fixed=fixed(("Pictures", 1)), steps=[{**step(["draw the pictures", "put the film together"], ["final"]), "inside": copy.deepcopy(TEAM)}], instructions="One picture per sentence.")], "back": []}
def shorter():
    f = among_us(); a = next(x for x in f["agents"] if x["id"] == "writer"); a["steps"][0]["works"][0] = "write the script, hook under 5 s"; a["instructions"] = "The hook is one sentence, under 5 seconds.\n" + a["instructions"]; a["rules"].append(rules(("Cut the greeting.", "2026-12-21", "Video 5"))[0]); return f
SKILLS = {"Among Us Short": {"main": among_us(), "shorter hook": shorter()}, "Slow Mandarin story": {"main": mandarin()}, "Stream clip": {"main": {"resources": [], "agents": [], "back": []}}}
def count_shorts():
    """one kind of video where every connection of build 2 is used: a writer that reads the test of its own script, a sound agent that works at two moments"""
    return {"resources": [
        res("idea", "Idea", "text", 16, 200, type="variable"), res("facts", "Facts", "text", 418, 200), res("script", "Script", "text", 820, 200, gate=True), res("test", "Script test", "list", 1310, 60), res("fixed_script", "Tested script", "text", 820, 60),
        res("music", "Title music", "text", 820, 400), res("shots", "Shots", "video", 1310, 200), res("sound_ask", "Sound request", "list", 1730, 330), res("sounds", "Your sounds", "sound", 1930, 330, type="variable", asked_by="sound_ask", off_after=5, quiet=3), res("cut", "The cut", "change", 1730, 200), res("review", "Review", "list", 2350, 200), res("final", "Final video", "video", 2750, 200)],
      "agents": [
        agent("research", "Researcher", 206, 200, model="sonnet", reads=["idea"], steps=[step(["find the facts"], ["facts"])]),
        agent("swriter", "Script writer", 608, 200, reads=["facts"], steps=[step(["write the script"], ["script"]), step(["mend what the test found"], ["fixed_script"], None, ["script", "test"])], questions=[{"name": "opening", "about": "which opening he wants", "off_after": 5, "off": None, "quiet": 1}],
              rules=[{"text": "Say the number in the first line.", "date": "2026-12-14", "video": "Count 1", "reach": "always", "when": "", "reason": "people stay longer"}, {"text": "Show who is in the lobby.", "date": "2026-12-20", "video": "Count 2", "reach": "when", "when": "the players are followed one by one", "reason": "I track positions"}, {"text": "A plot twist word.", "date": "2026-12-21", "video": "Count 2", "reach": "option", "when": "", "reason": "people stay longer"}]),
        agent("tester", "Script tester", 1100, 60, model="sonnet", reads=["script"], steps=[step(["read it as a viewer"], ["test"])]),
        agent("filmer", "Film maker", 1100, 200, kind="crew", model="sonnet", reads=["script"], crew={"rule": "One subagent per shot.", "size": "1 per shot"}, steps=[step(["film every shot"], ["shots"])]),
        agent("sound", "Sound", 1500, 400, reads=[], steps=[step(["choose the title music"], ["music"], None, ["script"]), step(["say which sounds are missing"], ["sound_ask"], None, ["cut", "music"])]),
        agent("cutter", "Cutter", 1500, 200, reads=["shots", "fixed_script"], steps=[step(["cut the video"], ["cut"])]),
        agent("looker", "Reviewer", 2140, 200, reads=["cut", "sounds"], finds="send_back", off_after=3, quiet=2, steps=[step(["look for what overlaps"], ["review"])]),
        agent("ender", "Final reviewer", 2540, 200, reads=["cut", "sounds"], finds="tell_me", steps=[step(["watch the whole video"], ["final"])])],
      "back": [{"from": "looker", "to": "cutter"}]}
def cartoon():
    """agents of one work, one for each style of it: the Director gives each part of the video to the one that fits"""
    sc = lambda id, name, y, g, **o: agent(id, name, 610, y, model="sonnet", work="Scene", reads=["plan"], steps=[{**step(["draw the scenes given to it"], [g]), "inside": copy.deepcopy(TEAM)}], **o)
    return {"resources": [res("idea", "Idea", "text", 16, 260, type="variable"), res("plan", "Plan", "list", 418, 260), res("s1", "Paper scenes", "video", 850, 40), res("s2", "Ink scenes", "video", 850, 180), res("s3", "Clay scenes", "video", 850, 320), res("s4", "Chalk scenes", "video", 850, 460), res("words", "Words on screen", "list", 850, 600), res("final", "Final video", "video", 1330, 260)],
      "agents": [agent("director", "Director", 206, 260, reads=["idea"], steps=[step(["give every part to who fits"], ["plan"])]), sc("paper", "Paper", 40, "s1"), sc("ink", "Ink", 180, "s2"), sc("clay", "Clay", 320, "s3"), sc("chalk", "Chalk", 460, "s4"),
        agent("worder", "Words", 610, 600, model="sonnet", work="Words", reads=["plan"], steps=[step(["put the words"], ["words"])]), agent("joiner", "Editor", 1100, 260, model="sonnet", reads=["s1", "s2", "s3", "s4", "words"], steps=[step(["put it together"], ["final"])])], "back": [{"from": "joiner", "to": "paper"}, {"from": "joiner", "to": "ink"}]}
def stack():
    n = "Cartoon"
    if n in SKILLS: return
    SKILLS[n] = {"main": cartoon()}; v = add(Video("projects/cartoon_1", "Cartoon 1", n, done=True)); add(Video("projects/cartoon_2", "Cartoon 2", n, done=True))
    v.assigned = {"paper": {"part": "moments 2, 5-7", "workers": ["places", "motion"]}, "ink": {"part": "", "workers": []}, "clay": {"part": "moment 9", "workers": ["figures"]}, "chalk": {"part": "", "workers": []}}
    for i in ("ink", "chalk"): v.S[f"{i}.0"].update(credits=0, seconds=0)
    tell({"type": "flow_skill", "name": n})
CHATS = {}                                                                   # (skill, branch, agent or None) -> [{who, text}]
def of(name, branch="main"):
    if name not in SKILLS: raise Refused("There is no such skill")
    b = branch or "main"
    if b not in SKILLS[name]: raise Refused("There is no such branch")
    return SKILLS[name][b]
NUMBERS = {}; PROJECTS = {}                                                   # per project: the four numbers; proposals, history, the learner
def numbers(name): return NUMBERS.setdefault(name, {"asks": 2, "warn": 2, "stop": 5, "video": None})
def skill(name, branch="main"): return {"name": name, "branch": branch or "main", "format": 2, "numbers": dict(numbers(name)), **of(name, branch)}
def project(name):
    of(name); return PROJECTS.setdefault(name, {"name": name, "proposals": [], "history": [], "learner": {"state": "rests", "credits": 0}})
def outside(P): return {**P, "proposals": [{k: v for k, v in x.items() if k not in ("ops", "undo")} for x in P["proposals"]]}      # what the pages see of it
def did(name, text): project(name)["history"].insert(0, {"at": time.strftime("%Y-%m-%dT%H:%M"), "did": text})
def reads_of(a, s): return s["reads"] or a["reads"]
def circle(f):
    """the check for circles, step by step: the names in a circle, or nothing"""
    K = [(a, i) for a in f["agents"] for i in range(len(a["steps"]))]; made = {g: (a["id"], i) for a, i in K for g in a["steps"][i]["gives"]}
    need = {(a["id"], i): [made[r] for r in [*reads_of(a, a["steps"][i]), a["steps"][i]["after"]] if r in made] + ([(a["id"], i - 1)] if i else []) for a, i in K}; seen = {}
    def walk(k):
        if seen.get(k) == 1: return True
        if k in seen: return False
        seen[k] = 1; bad = any(walk(n) for n in need[k]); seen[k] = 2; return bad
    return next((next(a["name"] for a, _ in K if a["id"] == k[0]) for k in need if walk(k)), None)
RULE = lambda o: {"text": o["text"], "date": time.strftime("%Y-%m-%d"), "video": o.get("video") or "", "reach": o.get("reach") or "always", "when": o.get("when") or "", "reason": o.get("reason") or ""}
def counted(old, new):
    """off and quiet are the app's: what a page sends for them is not taken; a new number starts the count anew"""
    n = new.get("off_after", old.get("off_after")); same = n == old.get("off_after"); return {"off_after": n, "off": old.get("off") if same else None, "quiet": old.get("quiet", 0) if same else 0}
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
            if "off_after" in s and s["off_after"] and any(g in reads_of(x, t) for g in [g for t in a["steps"] for g in t["gives"]] for x in A for t in x["steps"] if x is not a): raise Refused(f"{a['name']} writes something others need, so it cannot switch itself off")
            for st in s.get("steps", []): st.setdefault("reads", [])
            if any(not one(R, r) for st in s.get("steps", []) for r in st["reads"]): raise Refused("A step reads a resource, not an agent")
            if "questions" in s: s["questions"] = [{"name": q["name"], "about": q.get("about", ""), **counted(next((x for x in a["questions"] if x["name"] == q["name"]), {}), q)} for q in s["questions"]]
            a.update({**s, **counted(a, s)})
            w = circle(f) if "steps" in s or "reads" in s else None
            if w: raise Refused(f"{w} would wait for its own work")
            if back is not None: f["back"] = [b for b in f["back"] if b["from"] != a["id"]] + [{"from": a["id"], "to": t} for t in back]
            for x in A: x["waits"] = [w for w in x.get("waits", []) if w in x["reads"]]
        elif k == "resource.set":
            r = one(R, o["id"])
            if not r: raise Refused("There is no such resource")
            r.update({**o["set"], **counted(r, o["set"])})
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
                for st in a["steps"]: st["reads"] = [x for x in st["reads"] if x != i]; st["gives"] = [g for g in st["gives"] if g != i]; st["after"] = None if st["after"] == i else st["after"]
        elif k == "move":
            x = one(A + R, o["id"])
            if x: x["x"], x["y"] = o["x"], o["y"]
        elif k == "rule.add": 
            if o.get("reach") == "when" and not o.get("when"): raise Refused("Only when: its condition is missing")
            one(A, o["id"])["rules"].append(RULE(o))
        elif k == "rule.set":
            x = one(A, o["id"])["rules"][int(o["index"])]; x.update(o["set"])
            if x["reach"] == "when" and not x["when"]: raise Refused("Only when: its condition is missing")
        elif k == "numbers": NUMBERS[name] = {**numbers(name), **o["set"]}
        elif k == "rule.delete": one(A, o["id"])["rules"].pop(int(o["index"]))
        elif k == "rename":
            to = o["to"].strip()
            if not to or (to != name and to in SKILLS): raise Refused("This name is taken")
            new = to
        else: raise Refused(f"Unknown: {k}")
    SKILLS[name][branch or "main"] = f
    if new != name:
        L = list(SKILLS.items()); SKILLS.clear(); SKILLS.update((new if n == name else n, s) for n, s in L)
        for D in (NUMBERS, PROJECTS):
            if name in D: D[new] = D.pop(name)
        if new in PROJECTS: PROJECTS[new]["name"] = new
        for v in VIDEOS.values():
            if v.skill == name: v.skill = new
    return skill(new, branch)

# ---------- the videos and their pretend runs ----------
DUR = {"analysis": [3.2], "writer": [3.4, 2.8], "voice_tool": [2.6], "side_an": [2.2], "alloc": [3, 2], "fxa": [3], "ana": [3.8], "sda": [2.4], "wrev": [2], "frev": [2.4]}
CR = {"analysis": 1300, "writer": 2700, "voice_tool": 120, "side_an": 300, "alloc": 1500, "fxa": 900, "ana": 1400, "sda": 500, "wrev": 400, "frev": 600}
DUR.update({"research": [2], "swriter": [2.4, 1.6], "tester": [1.6], "filmer": [3], "sound": [1.4, 1.4], "cutter": [2.4], "looker": [1.6], "ender": [1.6]}); CR.update({"research": 200, "swriter": 1600, "tester": 100, "filmer": 1200, "sound": 300, "cutter": 800, "looker": 200, "ender": 300})
# what happens in "Count shorts" beside the work, once per video, at the start of a step: a request ("ask"), or a question without a guess ("stop");
# at its end: a question with a guess ("guess"). "dear": the step costs so many times what it usually does. Each by the title of the video
HAPPENS = {("Count 3", "swriter.0"): [("ask", {"on": "facts", "kind": "more", "text": "How many blocks the tower has.", "answer": "Added: 1,204 blocks."}), ("guess", {"name": "opening", "text": "Which opening?", "choices": ["The number first", "The fall first", "The player first"], "guess": "The number first"})],
    ("Count 3", "filmer.0"): [("stop", {"name": "", "text": "The count came out dull.", "choices": ["Change the question", "Go on", "Leave it"]})],
    ("Count 3", "cutter.0"): [("ask", {"on": "shots", "kind": "change", "text": "Shot 4 is too short for its line.", "offer": "a cut on the word \"fall\"", "answer": "Shot 4 is 3 seconds now."})],
    ("Count 3", "research.0"): [("ask", {"on": "idea", "kind": "more", "text": "Which map is it?", "you": True})],
    ("Count 4", "filmer.0"): [("dear", 7)], ("Count 4", "swriter.0"): [("dear", 2.6)]}
STAGE = {"voice": 1, "cut": 2, "fx": 3, "an": 4, "sd": 5, "final": 5}
VIDEOS = {}; MATERIALS = [{"id": "rec1", "name": "Recording 1.mp4", "length": 511}, {"id": "clip1", "name": "Clip vent.mp4", "length": 11}, {"id": "clip2", "name": "Clip map.mp4", "length": 13}]
class Video:
    def __init__(self, name, title, skill, branch="main", done=False):
        self.name, self.title, self.skill, self.branch, self.at = name, title, skill, branch, time.time(); self.version = 1; self.n = 0; self.log = []; self.assigned = {}; self.given = {}; self.reset()
        if done:
            for r in self.R.values(): r.update(state="ready", v=1)
            for k, s in self.S.items(): a = k.rsplit(".", 1)[0]; s.update(state="done", credits=round(CR.get(a, 300) / len(self.agent(a)["steps"])), seconds=round(self.dur(k) * 40)); s["left"] = 0
            self.state = "finished"; self.told = self.counted = True; self.voice_failed = self.sent = True; self.say("Final reviewer", "The video is finished.")
    def reset(self):
        self.state = "new"; self.R = {}; self.S = {}; self.notes = []; self.back = None; self.says = []; self.asked = set(); self.told = False; self.voice_failed = self.sent = False
        self.parked = None; self.words = ""; self.off = []; self.hold = None; self.asks = []; self.questions = []; self.happened = set(); self.raised = {}; self.warned = set(); self.counted = False; self.sum_limit = None
        if self.skill: self.fill()
    def fill(self):
        """what the skill has and the run does not know yet"""
        f = self.flow()
        for r in f["resources"]: self.R.setdefault(r["id"], {"state": "empty", "v": 0, "notes": []})
        for a in f["agents"]:
            for i, _ in enumerate(a["steps"]): self.S.setdefault(f"{a['id']}.{i}", {"state": "todo", "mode": "", "now": "", "progress": 0, "credits": 0, "seconds": 0, "error": "", "waits": None, "over": "", "left": 0, "total": 1, "target": None})
    def flow(self): return of(self.skill, self.branch)
    def agent(self, i): return next(a for a in self.flow()["agents"] if a["id"] == i)
    def res(self, i): return next(r for r in self.flow()["resources"] if r["id"] == i)
    def steps(self): return [(a, i, s, self.S[f"{a['id']}.{i}"]) for a in self.flow()["agents"] for i, s in enumerate(a["steps"])]
    def reads(self, a, s): return ([s["after"]] if s["after"] else []) + (s["reads"] if s["reads"] or s["after"] else a["reads"])
    def expected(self, k):
        """the middle value of the last five finished videos of the project"""
        L = [v.S[k] for v in VIDEOS.values() if v is not self and v.skill == self.skill and v.state == "finished" and k in v.S and v.S[k]["credits"]][-5:]
        return {"credits": sorted(x["credits"] for x in L)[len(L) // 2], "seconds": sorted(x["seconds"] for x in L)[len(L) // 2]} if L else None
    def ready(self, r): x = self.R[r]; return x["state"] == "ready" or (x["state"] == "give" and x["v"] > 0) or (r in self.off and self.res(r).get("asked_by") and self.R[self.res(r)["asked_by"]]["state"] == "ready")
    def dur(self, k): a, i = k.rsplit(".", 1); L = DUR.get(a, []); return L[int(i)] if int(i) < len(L) else 2
    def maker(self, r): return next(((a, i, s, x) for a, i, s, x in self.steps() if r in s["gives"]), None)
    def out(self):
        if not self.skill: return None
        S = {k: {**{q: s[q] for q in ("state", "mode", "now", "progress", "credits", "seconds", "error", "waits", "over")}, "expected": self.expected(k)} for k, s in self.S.items()}; E = [s["expected"] for s in S.values()]; known = [e for e in E if e]
        return {"now": self.now(), "inside": {f"{a['id']}.{i}": {w: d for w, d in team_did(self.title == "Video 2").items() if w in ("plan", "look", "seat") or w in (self.assigned.get(a["id"]) or {"workers": [w]})["workers"]} for a, i, s, x in self.steps() if s.get("inside") and x["state"] == "done" and not (self.assigned.get(a["id"]) or {"part": 1})["part"] == ""}, "assigned": copy.deepcopy(self.assigned), "parked": self.parked, "word": self.words, "off": list(self.off), "expected": {"credits": sum(e["credits"] for e in known) if known else None, "seconds": round(sum(e["seconds"] for e in known) * 0.7) if known else None, "unknown": len(E) - len(known)},
                "hold": copy.deepcopy(self.hold), "requests": [{q: x[q] for q in ("id", "step", "on", "to", "kind", "text", "offer", "state", "answer", "v", "at")} for x in self.asks], "questions": copy.deepcopy(self.questions), "state": self.state, "credits": sum(s["credits"] for s in S.values()), "resources": copy.deepcopy(self.R), "steps": S, "notes": copy.deepcopy(self.notes), "back": self.back, "says": copy.deepcopy(self.says)}
    def now(self):
        """how it stands, in the shape of engine/standing.py"""
        A = lambda k: k.rsplit(".", 1)[0]; W = [("credits", A(self.hold["step"]) if self.hold["step"] else "hold")] if self.hold else []; end = self.state == "finished"
        W += [("question", A(q["step"])) for q in self.questions if q["state"] == "open" or q["state"] == "guess" and not end] + [("approve", i) for i, r in self.R.items() if r["state"] == "approval"]
        W += [("give", i) for i, r in self.R.items() if r["state"] == "give" or self.state == "new" and r["state"] == "empty" and self.res(i)["type"] == "variable" and not self.res(i).get("asked_by")] + [("permission", k) for k in dict.fromkeys(A(k) for k, s in self.S.items() if s["state"] == "failed")]
        work = any(s["state"] == "working" for s in self.S.values()); return {"state": self.word(), "at_work": work, "can_stop": self.state == "running", "waits": [{"id": f"{k} {on}", "kind": k, "on": on} for k, on in W]}
    def word(self):
        if self.state in ("new", "parked"): return self.state
        if self.state != "running": return self.state
        if self.hold or any(s["state"] == "waits" and s["waits"]["for"] == "question" for s in self.S.values()) or any(r["state"] in ("approval", "give") for r in self.R.values()): return "waits"
        S = [s["state"] for s in self.S.values()]; return "failed" if "failed" in S and "working" not in S else "working"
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
    # ---------- build 2: requests, questions, parking, the ceiling, what switches itself off ----------
    def wakes(self): self.state = "running"; self.parked = None; self.told = False
    def key(self, a, i): return f"{a['id']}.{i}"
    def ask(self, k, o):
        self.n += 1; i = f"q{self.n}"; a = self.agent(k.rsplit(".", 1)[0]); m = self.maker(o["on"]); to = "you" if o.get("you") else self.key(m[0], m[1])
        self.asks.append({"id": i, "step": k, "on": o["on"], "to": to, "kind": o["kind"], "text": o["text"], "offer": o.get("offer", ""), "state": "open", "answer": "", "v": None, "at": time.strftime("%Y-%m-%dT%H:%M"), "will": o.get("answer", "")}); self.S[k].update(state="waits", waits={"for": "request", "id": i}); n = self.res(o["on"])["name"]
        if to == "you": self.R[o["on"]]["state"] = "give"; self.say(a["name"], f"I need one more thing for **{n}**: {o['text']}", {"kind": "give", "resource": o["on"], "request": i})
        else:
            m[3].update(state="working", mode="request", now=m[2]["works"][0], target=i, left=1.8, total=1.8)
            if o["kind"] == "change": self.R[o["on"]]["state"] = "making"
    def answered(self, q, answer, state="done"):
        q.update(state=state, answer=answer, v=self.R[q["on"]]["v"] if state == "done" else None); x = self.S[q["step"]]
        if x["state"] == "waits": x.update(state="working", waits=None)
    def question(self, k, o, wait):
        self.n += 1; i = f"q{self.n}"; a = self.agent(k.rsplit(".", 1)[0]); self.questions.append({"id": i, "step": k, "name": o["name"], "text": o["text"], "choices": o["choices"], "guess": o.get("guess"), "state": "open" if wait else "guess", "answer": "", "at": time.strftime("%Y-%m-%dT%H:%M")}); key = f"{a['id']}?{o['name']}"
        if wait: self.S[k].update(state="waits", waits={"for": "question", "id": i})
        self.say(a["name"], o["text"], {"kind": "question", "question": i})
        for q in a["questions"]:
            if q["name"] == o["name"] and q["off"]: q["off"] = None; q["quiet"] = 0; did(self.skill, f"The question \"{q['name']}\" of {a['name']} is back: it asked in {self.title}."); self.off = [x for x in self.off if x != key]; tell({"type": "flow_skill", "name": self.skill})
    def answer(self, i, choice, text):
        r = next((x for x in self.asks if x["id"] == i), None)
        if r:
            if r["state"] != "open": raise Refused("This is answered already")
            self.R[r["on"]]["state"] = "ready"; self.close("give", "request", i); self.say("you", text); self.answered(r, text); self.wakes(); return
        q = next((x for x in self.questions if x["id"] == i), None)
        if not q or q["state"] not in ("open", "guess"): raise Refused("This is answered already")
        t = text or q["choices"][choice]
        if t.lower().startswith("not now"): self.park(t); return
        was = q["state"]; q.update(state="answered", answer=t); self.close("question", "question", i); self.wakes(); x = self.S[q["step"]]; self.say("you", t)
        if was == "open": x.update(state="working", waits=None)
        elif t != q["guess"] and x["state"] == "done":      # the answer goes to the agent the way a note does; no approval after it
            a = self.agent(q["step"].rsplit(".", 1)[0]); s = a["steps"][int(q["step"].rsplit(".", 1)[1])]; x.update(state="working", mode="note", now=s["works"][0], target=None, left=1.6, total=1.6)
            for g in s["gives"]: self.R[g]["state"] = "making"
    def park(self, why): self.state = "parked"; self.parked = {"why": why, "at": time.strftime("%Y-%m-%dT%H:%M")}
    def names(self, k): a, i = k.rsplit(".", 1); return self.agent(a)["steps"][int(i)]["works"][0]
    def ceiling(self, why, k, credits, limit):
        self.hold = {"why": why, "step": k, "credits": credits, "limit": limit, "done": [self.names(q) for q, x in self.S.items() if x["state"] == "done"] if why == "video" else ["shots 1 to 5"], "missing": [self.names(q) for q, x in self.S.items() if x["state"] in ("todo", "check")] if why == "video" else ["shots 6 to 9"]}
        if k: self.S[k].update(state="waits", waits={"for": "hold", "id": ""}, over="stop")
        self.say(self.agent(k.rsplit(".", 1)[0])["name"] if k else "Video", "This is at the ceiling." if k else "The video is at its ceiling.", {"kind": "ceiling"})
    def past(self, on):
        h = self.hold
        if not h: raise Refused("Nothing is at the ceiling")
        self.hold = None; self.wakes()
        for l in self.says:
            if l["ask"] and l["ask"]["kind"] == "ceiling": l["done"] = True
        if h["step"]:
            x = self.S[h["step"]]; x.update(state="working", waits=None); self.raised[h["step"]] = 1e9
            if not on: x["left"] = 0
        elif on: self.sum_limit = h["limit"] * 2
        else:
            for x in self.S.values():
                if x["state"] in ("todo", "check"): x["state"] = "left"
            for g, y in self.R.items():
                if y["state"] == "approval": y["state"] = "ready"; self.close("approve", "resource", g)
            self.end()
    def cost(self, k, credits):
        """above twice the expected: one line and a mark"""
        x = self.S[k]; e = self.expected(k); N = numbers(self.skill)
        if e and x["credits"] > N["warn"] * e["credits"] and k not in self.warned: self.warned.add(k); x["over"] = x["over"] or "warn"; self.say("Video", f"{self.agent(k.rsplit('.', 1)[0])['name']} took {x['credits']:,} credits, {x['credits'] / e['credits']:.1f} times the expected.")
    def happens(self, k, what):
        """the next thing that happens at this step of this video, once"""
        for j, (w, o) in enumerate(HAPPENS.get((self.title, k), [])):
            if w in what and (k, j) not in self.happened: self.happened.add((k, j)); return w, o
        return None
    def begins(self):
        """what is switched off is fixed when the video starts"""
        self.off = [r["id"] for r in self.flow()["resources"] if r["off"]] + [a["id"] for a in self.flow()["agents"] if a["off"]] + [f"{a['id']}?{q['name']}" for a in self.flow()["agents"] for q in a["questions"] if q["off"]]
    def end(self):
        self.told = True; self.state = "finished"; self.say(self.flow()["agents"][-1]["name"], "The video is finished.")
        if self.counted: return
        self.counted = True; noted = {n["on"] for n in self.notes}
        def one(x, needed, name):
            if not x["off_after"]: return
            if needed:
                if x["off"]: did(self.skill, f"{name} is back: it was needed in {self.title}.")
                x["quiet"] = 0; x["off"] = None; return
            x["quiet"] += 1
            if not x["off"] and x["quiet"] >= x["off_after"]: x["off"] = {"since": self.title, "at": time.strftime("%Y-%m-%d")}; did(self.skill, f"{name} switched off: not needed in {x['quiet']} {'video' if x['quiet'] == 1 else 'videos'} in a row.")
        for r in self.flow()["resources"]: one(r, r["id"] in noted if r["gate"] else self.given.get(r["id"]) is not None, f"The stop at {r['name']}" if r["gate"] else f"The request for {r['name']}")
        for a in self.flow()["agents"]:
            if a["finds"]: one(a, self.sent and a["finds"] == "send_back", a["name"])
            for q in a["questions"]: one(q, any(x["name"] == q["name"] for x in self.questions), f"The question \"{q['name']}\" of {a['name']}")
        tell({"type": "flow_skill", "name": self.skill})
    def approve(self, r):
        x = self.R.get(r)
        if not x or x["state"] != "approval": raise Refused("It does not wait for your approval")
        x["state"] = "ready"; self.close("approve", "resource", r); self.wakes()
        if x.pop("after", None):
            for n in self.notes: n["open"] = n["open"] and n["on"] != r
            D = [d for d in self.downstream(r) if d[3]["state"] == "done"]
            for a, i, s, y in D: self.recheck(s, y)
            self.say("Video", "Passed on. " + ("They adjust: " + ", ".join(dict.fromkeys(d[0]["name"] for d in D)) + "." if D else "")); self.told = False
    def note(self, r, at, text, reach="video", when="", reason=""):
        x = self.R.get(r); m = self.maker(r) if x else None
        if not m or x["state"] not in ("ready", "approval"): raise Refused(f"{self.res(r)['name']} is not made yet")
        a, i, s, y = m; self.n += 1; self.notes.append({"id": f"n{self.n}", "on": r, "at": at, "text": text, "open": True, "reach": reach, "when": when})
        if reach != "video": a["rules"].append(RULE({"text": text, "video": self.title, "reach": {"when": "when", "fits": "option", "always": "always"}[reach], "when": (when or f"in videos like {self.title}") if reach == "when" else "", "reason": reason})); tell({"type": "flow_skill", "name": self.skill})
        x["notes"].append({"text": text, "at": at, "v": x["v"]}); x["state"] = "making"
        self.close("approve", "resource", r); self.say("you", (f"{int(at // 60)}:{int(at % 60):02d} · " if at is not None else "") + text)
        y.update(state="working", mode="note", now=s["works"][0], target=r, left=4, total=4); self.wakes()
    def give(self, r, m):
        x = self.R.get(r)
        if not x or self.res(r)["type"] != "variable": raise Refused("This is not yours to give")
        q = next((q for q in self.asks if q["on"] == r and q["to"] == "you" and q["state"] == "open"), None)
        if m is not None or not q: self.given[r] = m; x["v"] = x["v"] + 1 if q else 1
        x["state"] = "ready"; self.close("give", "resource", r)
        if q: self.answered(q, "" if m is None else "given", "no" if m is None else "done")
        if self.state != "new": self.wakes()
    def again(self, i):
        for a, n, s, x in self.steps():
            if a["id"] == i and x["state"] in ("done", "check", "left"):
                self.recheck(s, x)
                for g in s["gives"]:
                    for d in self.downstream(g):
                        if d[3]["state"] == "done": self.recheck(d[2], d[3])
        self.wakes()
    def go_on(self, i):
        for a, n, s, x in self.steps():
            if a["id"] == i and x["state"] == "failed": x.update(state="todo", error="")
        self.close("go_on", "agent", i); self.wakes()
    def finish(self, a, i, s, x):
        k = self.key(a, i)
        if x["mode"] == "request":
            q = next(q for q in self.asks if q["id"] == x["target"]); y = self.R[q["on"]]; y["v"] += 1; y["state"] = "ready"; x.update(state="done", mode="", progress=1, now="", left=0); x["credits"] += round(CR.get(a["id"], 300) * 0.1); self.answered(q, q["will"]); return
        if x["mode"] == "note" and x["target"] is None:
            x.update(state="done", mode="", progress=1, now="", left=0); x["credits"] += round(CR.get(a["id"], 300) * 0.1)
            for g in s["gives"]: self.R[g].update(state="ready", v=self.R[g]["v"] + 1)
            for g in s["gives"]:
                for d in self.downstream(g):
                    if d[3]["state"] == "done": self.recheck(d[2], d[3])
            return
        h = self.happens(k, ("guess",)) if not x["mode"] else None
        if h: self.question(k, h[1], False)
        cr = round(CR.get(a["id"], 300) / len(a["steps"])); mode = x["mode"]; x.update(progress=1, now="", left=0); x["seconds"] += round(x["total"] * 40)
        if mode == "note":
            r = x["target"]; y = self.R[r]; y["v"] += 1; y["after"] = True; x.update(state="done", mode=""); x["credits"] += round(cr * 0.3); self.approval(r, a, True); self.version += 1; return
        if a["id"] == "voice_tool" and not self.voice_failed:
            self.voice_failed = True; why = "The daily limit of the voice service was reached at line 31 of 45. The 31 lines are kept."; x.update(state="failed", error=why, progress=31 / 45)
            for g in s["gives"]: self.R[g]["state"] = "empty"
            self.say(a["name"], f"I stopped. {why}", {"kind": "go_on", "agent": a["id"]}); return
        adj = mode == "adjust"; dear = next((o for w, o in HAPPENS.get((self.title, k), []) if w == "dear"), 1); x["credits"] = round(cr * dear) if dear > 1 else x["credits"] + round(cr * (0.25 if adj else 1)); x.update(state="done", mode=""); self.cost(k, x["credits"])
        if self.back == a["id"]: self.back = None
        for g in s["gives"]:
            y = self.R[g]; y["v"] = max(1, y["v"] + (1 if adj or not y["v"] else 0)); y["state"] = "ready"
            if self.res(g)["gate"] and not adj and g not in self.off: self.approval(g, a)
        if a["finds"] == "send_back" and not self.sent and any(b["from"] == a["id"] and b["to"] == "sda" for b in self.flow()["back"]):
            self.sent = True; self.back = "sda"; b = self.agent("sda")
            for n, t in enumerate(b["steps"]): self.recheck(t, self.S[f"sda.{n}"])
            self.recheck(s, x); self.say(a["name"], f"Two things are laid over each other at 1:12: a subtitle and a meme. I sent it back to **{b['name']}**.")
        if any(g in STAGE for g in s["gives"]): self.version += 1
    def tick(self, d):
        if not self.skill or self.state not in ("running", "parked"): return False
        self.fill(); moved = False
        for a, i, s, x in self.steps():
            if x["state"] == "working":
                k = self.key(a, i); h = self.happens(k, ("ask", "stop")) if not x["mode"] and x["left"] < x["total"] * 0.6 else None
                if h: self.ask(k, h[1]) if h[0] == "ask" else self.question(k, h[1], True); moved = True; continue
                dear = next((o for w, o in HAPPENS.get((self.title, k), []) if w == "dear"), 0); e = self.expected(k)
                if a["kind"] == "crew" and dear and e and k not in self.raised:      # a crew is counted between its helpers
                    x["credits"] = round(e["credits"] * dear * x["progress"])
                    if x["credits"] > numbers(self.skill)["stop"] * e["credits"]: self.cost(k, 0); self.ceiling("step", k, x["credits"], numbers(self.skill)["stop"] * e["credits"]); moved = True; continue
                x["left"] -= d; x["progress"] = round(max(0, min(1, 1 - x["left"] / x["total"])), 2); W = s["works"]; x["now"] = W[min(len(W) - 1, int(x["progress"] * len(W)))] if W else ""; moved = True
                if x["left"] <= 0: self.finish(a, i, s, x)
        if self.state == "parked": return moved
        limit = self.sum_limit or numbers(self.skill)["video"]; spent = sum(x["credits"] for x in self.S.values())
        if self.hold: return moved
        if limit and spent >= limit and any(x["state"] in ("todo", "check") for x in self.S.values()) and not any(x["state"] == "working" for x in self.S.values()): self.ceiling("video", None, spent, limit); return True
        if limit and spent >= limit: return moved
        for a, i, s, x in self.steps():
            if a["id"] in self.off and x["state"] == "todo" and all(self.ready(r) for r in self.reads(a, s)):      # passed over, free
                x.update(state="done", progress=1); moved = True
                for g in s["gives"]: self.R[g].update(state="ready", v=1)
                continue
            if x["state"] in ("todo", "check") and self.reads(a, s) and all(self.ready(r) for r in self.reads(a, s)) and (i == 0 or self.S[f"{a['id']}.{i - 1}"]["state"] == "done"):
                adj = x["state"] == "check"; t = self.dur(f"{a['id']}.{i}") * (0.45 if adj else 1); x.update(state="working", mode="adjust" if adj else "", left=t, total=t, progress=0, now=(s["works"] or [""])[0]); moved = True
                for g in s["gives"]: self.R[g]["state"] = "making"
        for r in self.flow()["resources"]:
            q = r.get("asked_by")
            if r["type"] == "variable" and q and self.R[q]["state"] == "ready" and self.R[r["id"]]["state"] == "empty":
                if r["id"] in self.off: self.R[r["id"]].update(state="ready", v=1); moved = True; continue
                self.R[r["id"]]["state"] = "give"; m = self.maker(q); self.say(m[0]["name"] if m else "Video", f"The script needs **{r['name']}**: 2 short clips.", {"kind": "give", "resource": r["id"]}); moved = True
        if not self.told and self.S and all(x["state"] == "done" for x in self.S.values()) and all(r["state"] == "ready" for r in self.R.values()): self.end(); moved = True
        return moved
    def stage(self): return 0 if not self.skill else max([0] + [n for r, n in STAGE.items() if r in self.R and self.R[r]["v"] > 0])
def add(v): VIDEOS[v.name] = v; return v
def propose(name, about, kind, text, videos, change=(), ops=None, trial=False, branch="main"):
    P = project(name); i = f"p{len(P['proposals']) + 1}"; P["proposals"].insert(0, {"id": i, "at": time.strftime("%Y-%m-%dT%H:%M"), "branch": branch, "about": about, "kind": kind, "text": text, "videos": [{"name": v, "title": VIDEOS[v].title} for v in videos], "change": [{"what": w, "was": a, "now": b} for w, a, b in change], "can": {"yes": bool(ops), "try": trial}, "state": "new", "trial": None, "ops": ops, "undo": None}); return i
def proposal(name, i, do):
    P = project(name); x = next((x for x in P["proposals"] if x["id"] == i), None)
    if not x: raise Refused("There is no such proposal")
    if do == "yes":
        if not x["can"]["yes"]: raise Refused("The app cannot write this one")
        x["undo"] = (copy.deepcopy(of(name, x["branch"])), dict(numbers(name))); change(name, x["branch"], x["ops"]); x["state"] = "yes"; did(name, f"Yes to: {x['text']}")
    elif do == "no": x["state"] = "no"
    elif do == "back": SKILLS[name][x["branch"]], NUMBERS[name] = x["undo"]; x["state"] = "back"; did(name, f"Taken back: {x['text']}")
    elif do == "try":
        T = x["trial"] = {"state": "working", "video": "Count 2", "agent": x["about"], "credits": {"before": 0, "after": 0}, "error": "", "before": [], "after": []}
        def done():
            with GUARD:
                if x["about"] == "tester": T.update(state="failed", error="The step gave nothing to compare.")
                else: T.update(state="done", credits={"before": 800, "after": 640}, before=[{"id": "script", "name": "Script", "text": "How high can it go?\nToday we count blocks.\nNobody has counted them before.\nIt is 1,204."}], after=[{"id": "script", "name": "Script", "text": "How high can it go?\nIt is 1,204."}])
                tell({"type": "flow_skill", "name": name})
        threading.Timer(1.2, done).start()
    tell({"type": "flow_skill", "name": name}); return P
def more():
    """the project of build 2: two finished videos, and what its learner made of them"""
    n = "Count shorts"
    if n in SKILLS: return
    SKILLS[n] = {"main": count_shorts()}; add(Video("projects/count_2", "Count 2", n, done=True)); add(Video("projects/count_1", "Count 1", n, done=True)); A, B = "projects/count_1", "projects/count_2"; project(n)["learner"]["credits"] = 140
    propose(n, "", "for you to do", "The film tool cannot show a crowd from above: a wider view is needed.", [B])
    propose(n, "tester", "cheaper model", "The tester found the same on a shorter reading.", [A, B], [("Instructions", "", "Read the first ten lines only.")], [{"op": "agent.set", "id": "tester", "set": {"instructions": "Read the first ten lines only."}}], True)
    propose(n, "script", "a stop that removes itself", "The script was approved without a note in two videos.", [A, B], [("Stop goes after", "never", "5 videos")], [{"op": "resource.set", "id": "script", "set": {"off_after": 5}}])
    propose(n, "swriter", "a rule where it fits", "He shortened the opening.", [B], [("Rule, where it fits", "", "The opening is at most two lines. (because people stay longer)")], [{"op": "rule.add", "id": "swriter", "text": "The opening is at most two lines.", "video": "Count 2", "reach": "option", "reason": "people stay longer"}], True); did(n, "The first two videos were read.")
    tell({"type": "flow_skill", "name": n})
add(Video("projects/video_6", "Video 6", "Among Us Short")); add(Video("projects/video_5", "Video 5", "Among Us Short", "shorter hook", True)); add(Video("projects/video_4", "Video 4", "Among Us Short", done=True)); add(Video("projects/video_3", "Video 3", "Among Us Short", done=True))
add(Video("projects/mandarin_2", "Video 2", "Slow Mandarin story", done=True)); add(Video("projects/mandarin_1", "Video 1", "Slow Mandarin story", done=True)); add(Video("projects/old_test", "A first test", None))
SHOWN = None; SETTINGS = {"theme": "dark", "accent": "clay", "text": "normal", "tell": False, "phone": False, "small": True, "resume": True, "awake": True, "guard": 30, "credits_per_dollar": 1000, "voice_key": {"path": "", "there": False, "default": True}, "lead_model": "sonnet", "phone_door": {"on": False, "lead": "Lead"}}
LEAD = []
def lead(): return {"name": SETTINGS["phone_door"]["lead"], "state": "idle", "now": "1 thing waits for you", "busy": False, "lines": [{**x, **({} if n == len(LEAD) - 1 else {"choices": []})} for n, x in enumerate(LEAD)]}
def video(n):
    if n not in VIDEOS: raise Refused("There is no such video")
    return VIDEOS[n]
def timer():
    last = {}; seen = {}; late = set()                                       # late: moved, and the pages were not told yet
    while True:
        time.sleep(0.1)
        with GUARD:
            for v in list(VIDEOS.values()):
                if v.tick(0.1 * SPEED): late.add(v.name)
                if v.name in late and (time.time() - last.get(v.name, 0) > 0.25 or v.word() != seen.get(v.name)): last[v.name] = time.time(); seen[v.name] = v.word(); late.discard(v.name); v.tell()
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
    if path == "flow/skills": return {"skills": [{"name": n, "branches": list(b), "videos": [{"name": v.name, "title": v.title, "state": v.word(), "branch": v.branch, "waits": len(v.now()["waits"])} for v in VIDEOS.values() if v.skill == n], "proposals": sum(x["state"] == "new" for x in project(n)["proposals"])} for n, b in list(SKILLS.items())]}
    if path == "flow/skill": return {"skill": skill(q.get("name"), q.get("branch"))}
    if path == "flow/apart": return {"apart": None}
    if path == "flow/skill/chat": return {"lines": CHATS.get((q.get("name"), q.get("branch") or "main", q.get("agent") or None), [])}
    if path == "flow/project": return {"project": outside(project(q.get("name")))}
    if path == "flow/video":
        v = video(q.get("name"))
        if not v.skill: raise Refused("This video has no skill")
        v.fill(); s = skill(v.skill, v.branch); return {"video": {"name": v.name, "title": v.title, "skill": v.skill, "branch": v.branch}, "skill": s, "run": v.out(), "materials": mats(v)}
    if path == "flow/video/resource":
        v = video(q.get("name")); r = v.res(q.get("id")); n = int(q.get("v") or v.R[r["id"]]["v"]); g = v.given.get(r["id"]); return {"kind": r["kind"], "v": n, "text": g["text"] if isinstance(g, dict) else text_of(v, r, n)}
    if path == "videos": return [{"name": v.name, "title": v.title, "at": v.at, "length": LONG, "width": 1080, "height": 1920, "size": 1, "example": False} for v in VIDEOS.values()]
    if path == "days": return []
    if path == "lead": return lead()
    if path == "desk/notifications": return {"waits": sum(v.word() == "waits" for v in VIDEOS.values()), "items": []}      # only the count of the bar; the real route is engine/desk.py
    if path in ("recordings", "chats", "steps"): return []
    if path == "plan" and SHOWN: return plan(SHOWN)
def mats(v): return {"variable": MATERIALS, "fixed": [{"name": x["name"], "agent": a["name"], "count": x["count"]} for a in v.flow()["agents"] for x in a["fixed"]]}
def post(path, a):
    global SHOWN
    if path == "flow/skill":
        try: return {"ok": True, "skill": change(a["name"], a.get("branch"), a["ops"])}
        except Refused as e: return {"ok": False, "why": str(e)}
        finally: tell({"type": "flow_skill", "name": a["name"]})
    if path == "standin/more": more(); return {"ok": True}
    if path == "standin/stack": stack(); return {"ok": True}
    if path == "flow/proposal": return {"ok": True, "project": outside(proposal(a["name"], a["id"], a["do"]))}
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
        if g == "_learner":                                                  # it may answer with a proposal; from one video never more than "where it fits"
            def learnt():
                with GUARD: project(n)["learner"].update(state="rests", credits=project(n)["learner"]["credits"] + 60); propose(n, "swriter", "a rule narrowed", "The plot twist word was in every video.", [v.name for v in VIDEOS.values() if v.skill == n][:2], [("A plot twist word.", "where it fits", "only when the count changes at the end")], [{"op": "rule.set", "id": "swriter", "index": 2, "set": {"reach": "when", "when": "the count changes at the end"}}])
                line("Learner", "Stand-in: no model answers here. One proposal."); tell({"type": "flow_skill", "name": n})
            project(n)["learner"]["state"] = "works"; tell({"type": "flow_skill", "name": n}); threading.Timer(0.8, learnt).start(); return {"ok": True}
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
            if v.state == "new": v.begins()
            v.wakes()
        elif do == "stop": v.state = "stopped"
        elif do == "approve": v.approve(a["resource"])
        elif do == "note": v.note(a["on"], a.get("at"), a["text"], a.get("reach") or "video", a.get("when") or "", a.get("reason") or "")
        elif do == "again": v.again(a["agent"])
        elif do == "go_on": v.go_on(a["agent"]) if a.get("agent") else v.past(True)
        elif do == "leave": v.past(False)
        elif do == "park": v.park(a.get("text") or "")
        elif do == "word": v.words = a["text"]
        elif do == "answer": v.answer(a["id"], a.get("choice"), a.get("text") or "")
        else: return None
        v.tell(); return {"ok": True}
    if path == "open": SHOWN = video(a["name"]); tell(state()); tell(chat(SHOWN)); return {"ok": True}
    if path == "rename": video(a["name"]).title = a["title"]; return {"ok": True}
    if path == "bin":
        v = video(a["name"]); del VIDEOS[v.name]
        if SHOWN is v: SHOWN = None; tell(state())
        return {"ok": True}
    if path == "phone" and a.get("do") == "lead": SETTINGS["phone_door"] = {**SETTINGS["phone_door"], "lead": a.get("name") or "Lead"}; tell({"type": "settings", "settings": SETTINGS}); tell({"type": "lead", **lead()}); return {"ok": True, "phone": SETTINGS["phone_door"]}
    if path == "lead":                                                       # the assistant: what it says here is written down, no model answers
        if a["do"] == "pick": return {"files": ["D:/Work/round 5.mp4"]}
        if a["do"] == "say":
            v = next(iter(VIDEOS)); at = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime()); LEAD.append({"who": "you", "text": a["text"], "at": at, **({"file": a["files"][0].split("/")[-1]} if a.get("files") else {})})
            LEAD.append({"who": "lead", "text": "Which video do you mean?", "choices": ["The first one", "The second one"], "at": at} if "shorter" in a["text"] else {"who": "lead", "text": "Told the Script writer: \"make the hook shorter\"", "video": v.split("/")[-1], "at": at}); tell({"type": "lead", **lead()})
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
            if re.fullmatch(r"[a-z_]+\.js", p) and os.path.exists(os.path.join(PAGE, p[:-3] + ".ts")): return self.give(script(p[:-3] + ".ts"), "text/javascript; charset=utf-8")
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
