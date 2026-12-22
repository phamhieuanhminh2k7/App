# A test copy of the REAL app (engine/app.py) for the pages' check: its own port, its own note, its own skills; every agent is a stand-in
# (FLOW_STAND_IN), the voice service is its own stand-in (it only says "daily limit"). No model, nothing paid, no sound made: the voice lines are
# real takes made earlier, copied from the cache of voices; the cut, the captions, the music by rule and the fit check are the app's real code.
# usage: python tools/flow_engine_copy.py <folder of its own> <port>      (node tools/test_flowpages.mjs --engine starts it)
#   It writes <folder>/copy.json when it is ready: {address, key, recording, state, take: [[from, to], ...], videos}, or {skip: why}.
#   take: the last voice line, not in the cache yet: the voice maker stops at the daily limit until the check copies it in.
import os, sys, json, time, shutil, subprocess, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); T, PORT = os.path.abspath(sys.argv[1]), int(sys.argv[2]); sys.argv = sys.argv[:1]
os.makedirs(T, exist_ok=True); note = os.path.join(T, "state", "app.json"); os.makedirs(os.path.dirname(note), exist_ok=True)
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=note, FLOW_STAND_IN_WAIT=os.environ.get("FLOW_STAND_IN_WAIT") or "0.8")
sys.path[:0] = [os.path.join(APP, "engine"), HERE]
def ready(o): json.dump(o, open(os.path.join(T, "copy.tmp"), "w", encoding="utf-8")); os.replace(os.path.join(T, "copy.tmp"), os.path.join(T, "copy.json"))
import project_standin as PS
why = PS.ready()
if why: ready({"skip": why}); sys.exit(0)
os.environ.setdefault("HEAVY_LOCK", os.path.join(PS.main_app(), "cache", "heavy.lock"))      # the PC has one lock for heavy jobs, whichever copy works
json.dump({}, open(os.environ["FLOW_STAND_IN"], "w"))
import flow_skill as FS, flow_build, flow_standin, voice as V
box = PS.box(os.path.join(T, "work", "material")); json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8")); WHO = "A calm narrator, for the test."; S = flow_build.build()
FS.apply(S, None, [{"op": "agent.set", "id": "script_writer", "set": {"fixed": [{"name": "Narrator's character", "text": WHO}], "examples": [], "gets": []}}])
FS.apply(S, None, [{"op": "rule.add", "id": "script_writer", "text": t, "video": v} for t, v in (("The bridge is one sentence.", "Video 3"), ("Say why a clue matters right after it.", "Video 4"), ("Keep the secret until the catch.", "Video 5"))])
clean = lambda f: {"resources": f["resources"], "agents": [{**a, "fixed": [], "tool": None, "model": a["model"] or "sonnet"} if a["kind"] != "tool" else {**{k: v for k, v in a.items() if k != "model"}, "fixed": []} for a in f["agents"]]}
FS.new("Slow Mandarin story", clean(flow_standin.mandarin())); FS.new("Stream clip")
HOW = ["Bright.", "Low.", "Sure."]; os.makedirs(V.CACHE, exist_ok=True); held = []
for n, ((h, s), how, f) in enumerate(zip(PS.LINES, HOW, PS.takes())):
    to = os.path.join(V.CACHE, V._hash(V.StandIn(), s, "Orus", WHO + " " + how)); last = n == len(PS.LINES) - 1; at = os.path.join(T, "later") if last else to
    shutil.copyfile(f, at + ".wav"); json.dump({"text": s, "made": "earlier"}, open(at + ".json", "w"))
    if last: held = [[at + x, to + x] for x in (".wav", ".json")]
VF = "# T: the voice file\n\n" + "\n\n".join(f"## {n:02d} {h.lower()}\nSay: {s}\nHow: {how}\nPace: 0\nLoud: 0\nGap: 0.2" for n, ((h, s), how) in enumerate(zip(PS.LINES, HOW), 1))
SCR = "# I knew it\nTitle on the card at the top: \"I knew it\"\n" + "\n".join(f"## {n} {h} (sure)\n{s}" for n, (h, s) in enumerate(PS.LINES, 1)) + "\n## The hero's deductions\n- secret\n## What is made up\n- nothing"
J = lambda L: "\n".join(json.dumps(x) for x in L); SLOTS = [{"t": 0, "kind": "footage", "from": 2, "to": 5, "id": "start", "note": "the start"}, {"t": 2.5, "kind": "footage", "from": 6, "to": 9, "id": "lime", "note": "lime"}, {"t": 5, "kind": "animation", "id": "alibi", "note": "Lime alone"}]
MEME = {"do": "add", "to": "over_frame", "kind": "text", "id": "meme", "style": "heading", "text": "Oh", "start": "line_01.start + 0.2", "end": "line_01.start + 1", "place": {"x": 540, "y": 300}, "size": 60}
SCENE = {"do": "add", "to": "picture", "kind": "scene", "id": "alibi", "style": "made_up", "made_up": True, "start": "line_03.start", "background": {"glow": [30, 34, 44], "strength": 0.3}, "parts": [{"id": "alibi_text", "kind": "text", "style": "heading", "text": "Lime", "size": 80, "place": {"x": 540, "y": 560}}]}
json.dump({"hooks": True, "real": ["among_us_analysis", "voice_maker", "cut_video"], "script_writer.0": "=== script ===\n" + SCR, "script_writer.0:note": "=== script: change ===\n<<<<\n" + PS.LINES[1][1] + "\n====\n" + PS.LINES[1][1] + " Every time.\n>>>>",
    "script_writer.1": "=== voice_ins ===\n" + VF + "\n=== model_script ===\n" + SCR + "\n=== cutouts ===\n## Cuts\n- 2-12 (c1): the start\n## Real events told\n- 3 (part 1, c1): the game starts\nNever shown: nothing\n=== side_ask ===\n## Side footage\n- colour: Rose\n- type: \"not lime\" (part 3)\n- the map with the lower door",
    "allocator.0": "=== assign ===\n" + J(SLOTS), "allocator.0:adjust": "=== nothing ===", "effects.0": {"edit": [{"do": "set", "items": "start", "view": [[0, 960, 540, 1.25], [1, 900, 540, 1.45]]}, MEME], "text": "The camera moves."}, "effects.0:again": {"edit": [{**MEME, "id": "meme_again", "start": "line_02.start + 0.2", "end": "line_02.start + 1"}], "text": "One more."}, "effects.0:adjust": "Nothing had to change.",
    "animation.0": {"edit": [{"do": "remove", "items": "todo_alibi", "then": "stop"}, SCENE], "text": "Built."}, "animation.0:note": {"edit": [{"do": "set", "items": "alibi_text", "size": 110}], "text": "Bigger."}, "animation.0:adjust": "Nothing had to change.", "side_things.0": "nothing to change",
    "workflow_reviewer.0": [json.dumps({"issues": [{"agent": "Side things", "at": 1, "problem": "a caption lies over the word Oh", "fix": "move it"}], "feedback": "one thing"}), json.dumps({"issues": [], "feedback": "all fits"})]}, open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8"), ensure_ascii=False)
app = subprocess.Popen([sys.executable, os.path.join(APP, "engine", "app.py"), "--no-open", "--port", str(PORT)], env={**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PYTHONIOENCODING": "utf-8"}, cwd=APP, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
def call(path, body=None):
    k = json.load(open(note, encoding="utf-8")); q = urllib.request.Request(k["address"] + path, None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    with urllib.request.urlopen(q, timeout=60) as a: return json.loads(a.read() or b"null"), k
for _ in range(240):
    time.sleep(0.25)
    try: _, k = call("/videos"); break
    except (OSError, ValueError, KeyError): pass
else: ready({"skip": "the test copy did not start"}); app.kill(); sys.exit(1)
videos = []
try:
    call("/new", {"title": "A first test"}); videos += [x["name"] for x in call("/videos")[0] if x["title"] == "A first test"]
    for title in ("Video 5", "Video 6"): videos.append(call("/flow/video/new", {"skill": S, "branch": "main", "title": title})[0]["video"])
    ready({"address": k["address"], "key": k["key"], "recording": box["recording"], "state": box["state"], "take": held, "videos": videos})
except Exception as e: ready({"skip": f"the videos could not be made: {e}", "videos": videos}); app.kill(); sys.exit(1)
app.wait()
