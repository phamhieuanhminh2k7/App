# A test copy of the REAL app (engine/app.py) for the pages' check of build 2: its own port, its own note, its own skills; every agent is a
# stand-in (FLOW_STAND_IN). No model, nothing paid, no sound, no voice: the project "Count shorts" (the same drawing as the stand-in server's,
# tools/flow_standin.py) has no voice in it. Two videos are run to the end here, by the engine itself, so that what the project has learnt
# (what the steps usually cost, what was not needed, the learner's proposals) is the engine's own and not written by hand.
# usage: python tools/flow_engine_count.py <folder of its own> <port>      (node tools/test_flowpages.mjs --count starts it)
#   It writes <folder>/copy.json when it is ready: {address, key, videos}, or {skip: why}.
import os, sys, json, time, subprocess, urllib.request, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); T, PORT = os.path.abspath(sys.argv[1]), int(sys.argv[2]); sys.argv = sys.argv[:1]
os.makedirs(T, exist_ok=True); note = os.path.join(T, "state", "app.json"); os.makedirs(os.path.dirname(note), exist_ok=True)
os.environ.update(FLOW_STAND_IN=os.path.join(T, "answers.json"), APP_NOTE=note, FLOW_STAND_IN_WAIT=os.environ.get("FLOW_STAND_IN_WAIT") or "0.8", LEARN_WAIT="1")
sys.path[:0] = [os.path.join(APP, "engine"), HERE]
json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8")); os.makedirs(os.path.join(T, "work"), exist_ok=True)      # before the engine is loaded: the project is made in this workspace
def ready(o): json.dump(o, open(os.path.join(T, "copy.tmp"), "w", encoding="utf-8")); os.replace(os.path.join(T, "copy.tmp"), os.path.join(T, "copy.json"))
import flow_skill as FS, flow_learn as FL, flow_standin
N = "Count shorts"; SHOTS = 12
def clean(f):
    """the stand-in's drawing as the engine takes it: without what only the app counts"""
    cut = lambda o: {k: v for k, v in o.items() if k not in ("off", "quiet")}
    return {"resources": [cut(r) for r in f["resources"]], "agents": [{**cut(a), "questions": [cut(q) for q in a["questions"]], "back": [b["to"] for b in f["back"] if b["from"] == a["id"]]} for a in f["agents"]]}
f = clean(flow_standin.count_shorts())
for a in f["agents"]:
    if a["id"] == "tester": a["model"] = "opus"                               # so that the learner has a cheaper model to propose
for r in f["resources"]:
    if r["id"] == "sounds": r["off_after"] = 4                                # two videos are made here, two by the check: the fourth is the one after which it is off
FS.new(N, f)
try: import flow_build; flow_build.build(); AMONG = True
except BaseException as e: print("count copy: no Among Us Short here:", repr(e), flush=True); AMONG = False
SCRIPT = "=== script ===\n# The count\nHow high can it go?\n\n" + "\n\n".join(f"## Shot {k}\nThe line of shot {k}." for k in range(1, SHOTS + 1))
QUESTION = "\n=== question for the owner: opening ===\nWhich opening?\n- The number first\n- The fall first\n- The player first\nMy guess: The number first"
C = lambda credits, text=None: {"cost": round(credits / 1000 - 0.01, 4), **({"text": text} if text is not None else {})}      # every answer of a stand-in takes one cent by itself
PROPOSALS = [
    {"about": "swriter", "kind": "a rule where it fits", "text": "He shortened the opening.", "videos": ["Count 2"], "ops": [{"op": "rule.add", "id": "swriter", "text": "The opening is at most two lines.", "reach": "option", "reason": "people stay longer"}]},
    {"about": "script", "kind": "a stop that removes itself", "text": "The script was approved without a note in two videos.", "videos": ["Count 1", "Count 2"], "ops": [{"op": "resource.set", "id": "script", "set": {"off_after": 5}}]},
    {"about": "tester", "kind": "cheaper model", "text": "The tester found the same on a shorter reading.", "videos": ["Count 1", "Count 2"], "ops": [{"op": "agent.set", "id": "tester", "set": {"model": "sonnet"}}]},
    {"about": "", "kind": "for you to do", "text": "The film tool cannot show a crowd from above: a wider view is needed.", "videos": ["Count 2"], "ops": []}]
json.dump({
    "research.0": C(200, "=== facts ===\n- The tower is counted block by block.\n- It stands on the old map."), "swriter.0": C(800, SCRIPT), "swriter.1": C(800), "tester.0": C(100), "filmer.0": C(100, "Filmed."), "sound.0": C(150), "sound.1": C(150, "=== sound_ask ===\n- a whoosh for the fall"),
    "cutter.0": C(800, "The video is cut."), "looker.0": C(200, json.dumps({"issues": [], "feedback": "Nothing overlaps."})), "ender.0": C(300, json.dumps({"issues": [], "feedback": "A clean count."})),
    "test/tester.0": {"fail": "The step gave nothing to compare."}, "test/swriter.0": C(640, "=== script ===\n# The count\nHow high can it go?\n\n## Shot 1\nThe line of shot 1."),
    "Count 3/research.0": ["=== need more: idea ===\nWhich map is it?", C(200, "=== facts ===\n- The tower is counted block by block.\n- It stands on the old map.")],
    "Count 3/swriter.0": ["=== need more: facts ===\nHow many blocks the tower has.", C(800, SCRIPT + QUESTION)],
    "Count 3/filmer.0": ["=== question for the owner ===\nThe count came out dull.\n- Change the question\n- Go on\n- Leave it", C(100, "Filmed.")],
    "Count 3/cutter.0": ["=== cannot do: shots ===\nShot 4 is too short for its line.\nI offer: a cut on the word \"fall\"", C(800, "The video is cut.")],
    "Count 4/swriter.0": C(2080, SCRIPT), "Count 4/swriter.0:note": "=== script: change ===\n<<<<\nThe line of shot 3.\n====\nThe line of shot 3, shorter.\n>>>>", "Count 4/filmer.0": C(1700, "Filmed."),      # dear enough to stop in the middle, and with room for the one shot his note changes
    FL.ME: {"proposals": PROPOSALS}}, open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8"), ensure_ascii=False)
app = subprocess.Popen([sys.executable, os.path.join(APP, "engine", "app.py"), "--no-open", "--port", str(PORT)], env={**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PYTHONIOENCODING": "utf-8"}, cwd=APP, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
def call(path, body=None):
    k = json.load(open(note, encoding="utf-8")); q = urllib.request.Request(k["address"] + path, None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    with urllib.request.urlopen(q, timeout=60) as a: return json.loads(a.read() or b"null"), k
def until(fn, s=90):
    t0 = time.time()
    while time.time() - t0 < s:
        x = fn()
        if x: return x
        time.sleep(0.2)
    raise TimeoutError("it did not come")
for _ in range(240):
    time.sleep(0.25)
    try: _, k = call("/videos"); break
    except (OSError, ValueError, KeyError): pass
else: ready({"skip": "the test copy did not start"}); app.kill(); sys.exit(1)
videos = []
def whole(title):
    """one video from the idea to the end, as he would click it: the script approved, no sounds given"""
    v = call("/flow/video/new", {"skill": N, "branch": "main", "title": title})[0]["video"]; videos.append(v); run = lambda: call("/flow/video?name=" + urllib.parse.quote(v))[0]["run"]
    call("/flow/video/give", {"video": v, "resource": "idea", "material": {"text": "How many blocks?"}}); call("/flow/video/run", {"video": v})
    until(lambda: run()["resources"]["script"]["state"] == "approval"); call("/flow/video/approve", {"video": v, "resource": "script"})
    until(lambda: run()["resources"]["sounds"]["state"] == "give"); call("/flow/video/give", {"video": v, "resource": "sounds", "material": None})
    until(lambda: run()["state"] == "finished"); return v
try:
    for t in ("Count 1", "Count 2"): whole(t)
    for v in videos: call("/flow/video/word", {"video": v, "text": "fine"})      # something happened in them, so the learner reads them
    until(lambda: len(call("/flow/project?name=" + urllib.parse.quote(N))[0]["project"]["proposals"]) == len(PROPOSALS), 60)
    ready({"address": k["address"], "key": k["key"], "videos": videos, "among": AMONG})
except Exception as e: ready({"skip": f"the videos could not be made: {e!r}", "videos": videos}); app.kill(); sys.exit(1)
app.wait()
