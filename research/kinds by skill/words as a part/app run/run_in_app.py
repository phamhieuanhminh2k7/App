# A DATA STORY WITH THE TWO PARTS PLUGGED IN (Words, Sound), run whole in a TEST COPY of the app: agents on Sonnet 5.6, code tools, one real voice. No gates. "real" COSTS CREDITS.
# The harness is taken over from research/kinds by skill/data story/app run/run_in_app.py; the workflow is made by make_flow.py beside this file.
# usage (from the app's folder): python "research/kinds by skill/words as a part/app run/run_in_app.py" rehearse | skill | real | go_on | note <resource> "<text>" | approve <resource> | sounds | state | call <path> ['<json>'] | stop
import os, re, sys, json, time, shutil, subprocess, urllib.request, urllib.parse, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); KIND = os.path.join(os.path.dirname(os.path.dirname(HERE)), "data story"); APP = os.path.abspath(os.path.join(KIND, "..", "..", "..")); PORT = 8788
DO = sys.argv[1] if len(sys.argv) > 1 else ""; FREE = "rehearse" in sys.argv[1:]; SPEAKS = False
T = os.path.join(APP, "cache", "kinds by skill", "words as a part", "rehearsal" if FREE else "app"); note = os.path.join(T, "state", "app.json"); LOG = os.path.join(T, "run log.txt"); LAST = os.path.join(T, "video.txt"); N = "Data Story with Words"
TITLE = "Norway changes its cars"; os.makedirs(os.path.dirname(note), exist_ok=True); os.environ.pop("FLOW_STAND_IN", None); os.environ.pop("VOICE_STANDIN", None)
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), APP_NOTE=note, PHONE_BIND="127.0.0.1", LEARN_WAIT="999999")
if FREE: os.environ.update(FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit")
sys.path[:0] = [os.path.join(APP, "engine"), HERE]; sys.stdout.reconfigure(encoding="utf-8")
def read(*p):
    with open(os.path.join(APP, *p), encoding="utf-8") as f: return f.read()

# ---------- what is given for this video ----------
IDEA = "How fast new cars in Norway became electric, and where the rest of the world stands. For somebody who has never thought about it. Find the one finding in the numbers that surprises, and tell that."
NUMBERS = read(KIND, "tests", "numbers", "norway cars.json")
from make_flow import flow as skill

# ---------- the copy of the app ----------
def say(*a):
    t = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a); print(t, flush=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(t + "\n")
def call(path, body=None):
    with open(note, encoding="utf-8") as f: k = json.load(f)
    q = urllib.request.Request(k["address"] + path, None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=60) as a: return json.loads(a.read() or b"null")
    except urllib.error.HTTPError as e: raise RuntimeError(f"{path}: {e.code} {e.read().decode('utf-8', 'replace')[:600]}")
def run_of(v): return call("/flow/video?name=" + urllib.parse.quote(v))["run"]
def last():
    with open(LAST, encoding="utf-8") as f: return f.read().strip()
def end(pid):
    """ends this copy with what it started (node, Chrome), and takes away the lock of the PC when it was this copy's: it stays behind otherwise and everybody waits"""
    subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True); f = os.environ.get("HEAVY_LOCK") or os.path.join(APP, "cache", "heavy.lock")
    try:
        with open(f) as h: mine = h.read().strip().endswith(f" {pid}")
        if mine: os.remove(f); say("the lock of the PC was this copy's: taken away")
    except OSError: pass
def key_path():
    """the owner's setting that says WHERE his voice key lies goes into the copy's own settings: only the path, never printed, and the file is not opened"""
    env = {k: v for k, v in os.environ.items() if k not in ("APP_NOTE", "PROJECTS_HOME", "SKILLS_HOME", "LOGS_HOME")}; r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, 'engine'); sys.stdout.reconfigure(encoding='utf-8'); import voice; sys.stdout.write(voice.key_file())"], cwd=APP, env=env, capture_output=True, text=True, encoding="utf-8")
    if r.returncode or not r.stdout: say("where the voice key lies is not known: the film will be silent"); return
    f = os.path.join(T, "state", "settings.json"); d = {}
    if os.path.isfile(f):
        with open(f, encoding="utf-8") as h: d = json.load(h)
    with open(f, "w", encoding="utf-8") as h: json.dump({**d, "voice_key_file": r.stdout}, h, ensure_ascii=False, indent=1)
def start():
    out = open(os.path.join(T, "app out.txt"), "a", encoding="utf-8"); app = subprocess.Popen([sys.executable, os.path.join(APP, "engine", "app.py"), "--no-open", "--port", str(PORT)], env={**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PYTHONIOENCODING": "utf-8"}, cwd=APP, stdout=out, stderr=subprocess.STDOUT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    for _ in range(720):                                                      # three minutes: with five leads at work on this PC one was not enough
        time.sleep(0.25)
        if app.poll() is not None: break
        try: call("/videos"); return app
        except (OSError, ValueError, KeyError, RuntimeError): pass
    end(app.pid); raise SystemExit("the test copy did not start: see " + out.name)
def follow(v, minutes=180):
    """tells every change of the run until it is finished or nothing goes on by itself any more"""
    was, heard, t0, still = "", set(), time.time(), 0
    while time.time() - t0 < minutes * 60:
        try: r = run_of(v)
        except (OSError, RuntimeError) as e: say("no answer:", e); return None
        if r["resources"]["sounds"]["state"] == "give" and "sounds" not in heard: heard.add("sounds"); say("the video asks for sounds; he has none on this PC: gone on without"); call("/flow/video/give", {"video": v, "resource": "sounds", "material": None})
        now = " | ".join(f"{k} {s['state']}{' (' + s['mode'] + ')' if s['mode'] else ''} {s['credits']}" + (f" ERROR {s['error']}" if s["error"] else "") for k, s in r["steps"].items() if s["state"] != "todo")
        if now != was: say(f"[{r['state']}, {r['credits']} credits]", now); was = now
        for x in r["says"]:
            if x["id"] not in heard: heard.add(x["id"]); say("  SAYS", x["who"] + ":", x["text"].replace("\n", " / "))
        if r["state"] == "finished": return r
        still = 0 if any(s["state"] == "working" for s in r["steps"].values()) else still + 1
        if still > 15: say("nobody works any more"); return r
        time.sleep(1 if FREE else 2)
    return None
def write_skill(keep=True):
    import flow_skill as FS
    d = skill(); f = FS.path(N); assert os.path.abspath(f).startswith(os.path.abspath(T))      # only ever in the test copy's own folder
    if os.path.isfile(f): os.remove(f)
    FS.new(N, d)
    if keep:
        with open(os.path.join(HERE, "flow.json"), "w", encoding="utf-8", newline="\n") as h: json.dump({"name": N, **d}, h, ensure_ascii=False, indent=1)
    return d
def leave(v, r):
    """what a finished run leaves beside this file"""
    folder = os.path.join(T, "projects", v.split("/")[-1]); d = os.path.join(HERE, "rehearsal" if FREE else "result with sounds" if DO == "sounds" else "result after the note" if DO in ("note", "approve") else "result"); os.makedirs(d, exist_ok=True)
    def newest(rid): F = os.path.join(folder, "flow", rid); return json.load(open(os.path.join(F, max((x for x in os.listdir(F) if re.fullmatch(r"v\d+\.json", x)), key=lambda x: int(x[1:-5]))), encoding="utf-8"))
    for rid, to in (("script", "script.txt"), ("seconds", "seconds.txt"), ("story", "story.json"), ("fact_check", "remarks on the script.txt"), ("look_check", "remarks on the pictures.txt"), ("waits", "where the picture waits.txt"), ("places", "places.json"), ("place_notes", "what each place is like.txt"), ("words", "words.json"), ("word_check", "remarks on the words.txt"), ("taken", "log of places.txt"), ("hits", "hits.txt"), ("sound_ask", "sound request.txt"), ("final", "sounds placed.txt"), ("last_words", "final remarks.txt")):
        with open(os.path.join(d, to), "w", encoding="utf-8", newline="\n") as h: h.write(newest(rid)["text"])
    shutil.copyfile(newest("video")["files"][0], os.path.join(d, "main film without the words.mp4")); shutil.copyfile(newest("final")["files"][0], os.path.join(d, "video.mp4")); shutil.copyfile(newest("compare")["files"][0], os.path.join(d, "old above new.png"))
    for i, f in enumerate(newest("word_sheets")["files"], 1): shutil.copyfile(f, os.path.join(d, f"place {i}.png"))
    with open(os.path.join(d, "run.json"), "w", encoding="utf-8", newline="\n") as h: json.dump({"credits": r["credits"], "steps": {k: {x: s.get(x) for x in ("credits", "seconds", "tries")} for k, s in r["steps"].items()}}, h, indent=1)
    say("left in", d)

if __name__ == "__main__":
    if DO == "call": print(json.dumps(call(sys.argv[2], json.loads(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != "rehearse" else None), ensure_ascii=False, indent=1)[:20000])
    elif DO == "state": print(json.dumps(run_of(last()), ensure_ascii=False, indent=1)[:20000])
    elif DO == "stop":
        with open(note, encoding="utf-8") as f: end(json.load(f)["pid"])
    elif DO == "skill": d = write_skill(); print("written:", len(d["agents"]), "agents and tools,", len(d["resources"]), "resources")
    elif DO in ("real", "rehearse", "go_on", "note", "approve", "sounds"):
        json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8")); os.makedirs(os.path.join(T, "work"), exist_ok=True)
        if FREE:
            import stand_in
            with open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8") as h: json.dump(stand_in.answers(), h, ensure_ascii=False)
            NUMBERS = read(KIND, "from skill", "order norway", "numbers.json")
        else: key_path()
        if DO not in ("go_on", "note", "approve", "sounds"): write_skill()
        app = start(); say("the copy works on port", PORT, "with STAND-INS" if FREE else "with real models")
        try:
            if DO == "note": v = last(); call("/flow/video/note", {"video": v, "on": sys.argv[2], "text": sys.argv[3]}); time.sleep(3)
            elif DO == "sounds":                                                # the sounds the owner allowed to be downloaded (../sounds/SOURCES.md), given the way he gives his own
                v = last(); S = os.path.join(os.path.dirname(HERE), "sounds"); M = call("/flow/video/add", {"video": v, "paths": [os.path.join(S, x) for x in sorted(os.listdir(S)) if not x.endswith(".md")]})["materials"]["variable"]; say("given:", [m["name"] for m in M]); call("/flow/video/give", {"video": v, "resource": "sounds", "material": [m["id"] for m in M]}); time.sleep(3)
            elif DO == "approve": v = last(); call("/flow/video/approve", {"video": v, "resource": sys.argv[2]}); time.sleep(3)      # a test pressing the button in a test copy; it says nothing of what the owner thinks
            elif DO == "go_on":
                v = last(); r = run_of(v); F = [k.split(".")[0] for k, s in r["steps"].items() if s["state"] == "failed"]
                if F: [call("/flow/video/go_on", {"video": v, "agent": a}) for a in F]
                else: call("/flow/video/run", {"video": v})
            else:
                say("shape:", call("/flow/skill", {"name": N, "ops": [{"op": "shape", "to": "upright"}, {"op": "numbers", "set": {"asks": 0}}]})["ok"]); v = call("/flow/video/new", {"skill": N, "branch": "main", "title": TITLE})["video"]
                with open(LAST, "w", encoding="utf-8") as h: h.write(v)
                say("the video", v); call("/flow/video/give", {"video": v, "resource": "idea", "material": {"text": IDEA}}); call("/flow/video/give", {"video": v, "resource": "numbers", "material": {"text": NUMBERS}}); call("/flow/video/run", {"video": v})
            r = follow(v); say("the run ended as", r and r["state"]); r and r["state"] == "finished" and leave(v, r)
        finally: end(app.pid); say("the copy is stopped")
    else: print("say what: rehearse | skill | real | go_on | state | call | stop  (real costs credits)")
