# ONE REAL RUN of a small workflow with a subagent design inside one agent's block, in a TEST COPY of the app: a script -> the block (Haiku chooses, code writes every number) -> a silent film.
# From the app's folder:  python "research/foundation/engine/run/run_in_app.py" real
# Two videos at once (so the two films meet at the heavy lock), then one note on the first. Paid; no voice, no sound.
import os, sys, json, time, shutil, subprocess, urllib.request, urllib.parse, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")); os.chdir(APP); sys.stdout.reconfigure(encoding="utf-8")
if sys.argv[1:] != ["real"]: raise SystemExit("this is paid: say real")
T = os.path.join(os.environ["TEMP"], "foundation engine run"); shutil.rmtree(T, ignore_errors=True); note = os.path.join(T, "state", "app.json"); PORT = 8895; os.makedirs(os.path.dirname(note)); os.environ.pop("FLOW_STAND_IN", None)
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), APP_NOTE=note, LEARN_WAIT="999999")
for k in ("SKILLS_HOME", "PROJECTS_HOME", "LOGS_HOME"): os.makedirs(os.environ[k], exist_ok=True)
sys.path[:0] = [os.path.join(APP, "engine")]; import flow_skill as FS, safe
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
SCRIPTS = {"Cold coffee": "Your coffee goes cold for one reason. Not the cup. Not the room. The steam. Every wisp carries heat away. Put a lid on it, and it stays hot twice as long. The lid does not keep heat in. It keeps the steam in.",
           "Paper folds": "Fold a sheet of paper in half. Now it is twice as thick. Fold it seven times and you are done, your hands cannot do more. But if you could fold it forty two times, the stack would reach the moon. Doubling is quiet. Then it is not."}
one_of = {"place": ["top", "middle", "bottom"], "size": ["normal", "big", "huge"], "colour": ["white", "yellow", "coral", "mint", "sky"], "enter": ["rise", "grow", "slide", "fade"]}
BLOCK = {"name": "choose, then code", "steps": [
    {"id": "words", "works": "Cut the script into screens of a silent film in which the words themselves are the picture. One screen holds one thought, 2 to 9 words, in the order of the script. Every word of the script stands on exactly one screen, letter for letter. For each screen name the ONE word that carries the thought: the thing or the turn, never a small word like not, it, the.",
     "form": "{\"screens\": [{\"id\": \"s1\", \"line\": \"the words of this screen, copied\", \"key\": \"one word of that line\"}]}   ids s1, s2, s3 ... in order", "rules": ["5 to 16 screens", "a line has 4 to 60 letters"],
     "example": {"screens": [{"id": "s1", "line": "Bees do not see red.", "key": "red"}, {"id": "s2", "line": "To them a poppy is black,", "key": "black"}, {"id": "s3", "line": "with a glow we cannot see.", "key": "glow"}]},
     "checks": [{"check": "table", "table": "screens", "min": 5, "max": 16, "need": ["line", "key"]}, {"check": "said", "table": "screens", "column": "line", "of": "script"}, {"check": "rows_whole", "of": "script"}, {"check": "letters", "table": "screens", "column": "line", "min": 4, "max": 60}]},
    {"id": "when", "code": "rows_times", "reads": ["words"]},
    {"id": "looks", "reads": ["words"], "works": "You are the designer of a silent film in which the words are the picture. Choose for every screen how it stands and comes. The look must carry the meaning: the turn of the story is the only huge one or two, a list of small things keeps one place and one way of coming, a contrast changes the colour. Choose one ground for the whole film.",
     "form": "{\"ground\": \"night | wine | forest | ink\", \"looks\": [{\"id\": \"s1\", \"place\": \"top | middle | bottom\", \"size\": \"normal | big | huge\", \"colour\": \"white | yellow | coral | mint | sky\", \"enter\": \"rise | grow | slide | fade\"}]}   one row for every screen; colour is that of its key word",
     "rules": ["at most two screens are huge", "at most three colours in the whole film"],
     "example": {"ground": "forest", "looks": [{"id": "s1", "place": "middle", "size": "big", "colour": "coral", "enter": "rise"}, {"id": "s2", "place": "middle", "size": "huge", "colour": "coral", "enter": "grow"}, {"id": "s3", "place": "bottom", "size": "normal", "colour": "mint", "enter": "fade"}]},
     "checks": [{"check": "covers", "table": "looks", "column": "id", "of": "words", "their": "screens"}, *[{"check": "one_of", "table": "looks", "column": k, "values": v} for k, v in one_of.items()], {"check": "rows_restraint", "table": "looks"}]},
    {"id": "film", "code": "rows_build"}], "checks": [{"check": "times", "table": "times", "apart": True, "least": 1.0}], "gives": {"score": "film"}, "whole": "sonnet"}
SKILL = {"resources": [{"id": "script", "name": "Script", "type": "variable", "kind": "text", "x": 0, "y": 100}, {"id": "score", "name": "Score", "kind": "text", "x": 400, "y": 100}, {"id": "film", "name": "Film", "kind": "video", "x": 800, "y": 100}],
         "agents": [{"id": "designer", "name": "Designer", "model": "sonnet", "reads": ["script"], "steps": [{"works": ["choose words and looks"], "gives": ["score"], "block": BLOCK}], "x": 200, "y": 100},
                    {"id": "filmer", "name": "Film maker", "kind": "tool", "tool": "rows_film", "model": None, "reads": ["score"], "steps": [{"works": ["draw the film"], "gives": ["film"]}], "x": 600, "y": 100}]}
def call(path, body=None):
    k = json.load(open(note, encoding="utf-8")); q = urllib.request.Request(k["address"] + path, None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=90) as a: return json.loads(a.read() or b"null")
    except urllib.error.HTTPError as e: raise RuntimeError(f"{path}: {e.code} {e.read().decode('utf-8', 'replace')[:600]}")
run = lambda v: call("/flow/video?name=" + urllib.parse.quote(v))["run"]
def until(f, s=900):
    t0 = time.time(); most = 0
    while time.time() - t0 < s:
        d = safe.heavy.now(); most = max(most, bool(d["works"]) + len(d.get("beside", []))); x = f()
        if x: return round(time.time() - t0, 1), most
        time.sleep(0.4)
    return None, most
def over(v): r = run(v); return r["state"] == "finished" or any(s["state"] == "failed" for s in r["steps"].values())
rep = {}
def keep(v, t, tag):
    r = run(v); d = os.path.join(T, "projects", v.split("/", 1)[1]); f = os.path.join(d, "flow", "ledger.jsonl"); L = [json.loads(l) for l in open(f, encoding="utf-8")] if os.path.isfile(f) else []; n = lambda k: r["resources"][k]["v"]
    for k in ("film", "score"):
        if not n(k): continue
        c = json.load(open(os.path.join(d, "flow", k, f"v{n(k)}.json"), encoding="utf-8"))
        if k == "score": safe.write_json(os.path.join(OUT, f"{t}, {tag}, score.json"), c.get("data"))
        else: [shutil.copy(x, os.path.join(OUT, f"{t}, {tag}.mp4")) for x in c["files"]]
    rep[f"{t}, {tag}"] = {"state": r["state"], "credits by the app": {k: s["credits"] for k, s in r["steps"].items()}, "credits by the ledger": round(sum(x["credits"] for x in L), 3), "calls": [f"{x['worker']}:{x['why']} {x['model']} {x['credits']} cr {x['seconds']} s in {x['in']} out {x['out']}" for x in L], "errors": [s["error"] for s in r["steps"].values() if s["error"]], "said": [x["text"][:400] for x in r["says"]][-6:]}
WORK = os.path.join(T, "work"); os.makedirs(WORK); json.dump({"work": WORK.replace("\\", "/")}, open(note, "w", encoding="utf-8"))
FS.new("Silent words", SKILL); app = subprocess.Popen([sys.executable, os.path.join(APP, "engine", "app.py"), "--no-open", "--port", str(PORT)], env={**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PYTHONIOENCODING": "utf-8"}, cwd=APP, stdout=open(os.path.join(T, "app out.txt"), "w"), stderr=subprocess.STDOUT)
try:
    for _ in range(240):
        time.sleep(0.25)
        try: call("/videos"); break
        except (OSError, ValueError, KeyError, RuntimeError): pass
    V = {}
    for t, s in SCRIPTS.items(): v = V[t] = call("/flow/video/new", {"skill": "Silent words", "branch": "main", "title": t})["video"]; call("/flow/video/give", {"video": v, "resource": "script", "material": {"text": s}})
    for v in V.values(): call("/flow/video/run", {"video": v})
    secs, most = until(lambda: all(over(v) for v in V.values())); rep["first"] = {"seconds": secs, "films side by side, at most": most}
    for t in V: keep(V[t], t, "first")
    t = "Cold coffee"; v = V[t]; call("/flow/video/note", {"video": v, "on": "score", "text": "The key words should be blue, and calmer: nothing should jump at me."}); a, _ = until(lambda: run(v)["resources"]["score"]["state"] == "approval" or any(s["error"] for s in run(v)["steps"].values()), 300)
    call("/flow/video/approve", {"video": v, "resource": "score"}); b, _ = until(lambda: run(v)["state"] == "finished", 300); rep["note"] = {"seconds to the new score": a, "seconds from the yes to the new film": b}; keep(v, t, "after the note")
finally:
    rep["what the films held (megabytes, graphics)"] = safe.heavy.book(); safe.write_json(os.path.join(OUT, "report.json"), rep); print(json.dumps(rep, ensure_ascii=False, indent=1))
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(app.pid)], capture_output=True)
