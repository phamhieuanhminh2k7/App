# THE PACK, run whole in a TEST COPY of the app: footage in, short out, no gates. "real" COSTS CREDITS. (The harness is taken over from ../../day in pieces/app run/run_in_app.py)
# usage, from the app's folder, through slow.py so that the PC stays usable:
#   python "research/raw to short/day in pieces/tool/slow.py" --free "research/raw to short/pack/app run/run_in_app.py" real|rehearse <name> <film.mp4> ["settings"] [little]      and: state <name> | stop <name>
import os, re, sys, json, time, shutil, subprocess, urllib.request, urllib.parse, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")); WORK = "C:/Users/Quan/raw-work/pack"
DO, WHO = (sys.argv + ["", ""])[1:3]; REST = sys.argv[3:]; FREE = DO == "rehearse"; PORT = 8841 + sum(map(ord, WHO)) % 40
T = os.path.join(WORK, "app", ("rehearsal " if FREE else "") + WHO); note = os.path.join(T, "state", "app.json"); LOG = os.path.join(T, "run log.txt"); LAST = os.path.join(T, "video.txt")
os.makedirs(os.path.dirname(note), exist_ok=True); os.environ.pop("FLOW_STAND_IN", None)
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), APP_NOTE=note, PHONE_BIND="127.0.0.1", LEARN_WAIT="999999")
if FREE: os.environ.update(FLOW_STAND_IN=os.path.join(T, "answers.json"))
sys.path[:0] = [os.path.join(APP, "engine"), HERE]; sys.stdout.reconfigure(encoding="utf-8")
import make_flow

# ---------- the copy of the app ----------
def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as f: return f.read()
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
        now = " | ".join(f"{k} {s['state']}{' (' + s['mode'] + ')' if s['mode'] else ''} {s['credits']}" + (f" ERROR {s['error']}" if s["error"] else "") for k, s in r["steps"].items() if s["state"] != "todo")
        if now != was: say(f"[{r['state']}, {r['credits']} credits]", now); was = now
        for x in r["says"]:
            if x["id"] not in heard: heard.add(x["id"]); say("  SAYS", x["who"] + ":", x["text"].replace("\n", " / "))
        if r["state"] == "finished": return r
        still = 0 if any(s["state"] == "working" for s in r["steps"].values()) else still + 1
        if still > 15: say("nobody works any more"); return r
        time.sleep(1 if FREE else 2)
    return None
def leave(v, r):
    """the agents' texts and the numbers beside this file, everything with a picture in WORK"""
    folder = os.path.join(T, "projects", v.split("/")[-1]); d = os.path.join(T, "result"); os.makedirs(d, exist_ok=True)
    def newest(rid): F = os.path.join(folder, "flow", rid); return json.load(open(os.path.join(F, max((x for x in os.listdir(F) if re.fullmatch(r"v\d+\.json", x)), key=lambda x: int(x[1:-5]))), encoding="utf-8"))
    for rid in ("stills_said", "script", "marks", "reading", "keep", "cut", "video", "checked"):
        with open(os.path.join(d, rid + ".txt"), "w", encoding="utf-8", newline="\n") as h: h.write(newest(rid)["text"])
    shutil.copyfile(newest("video")["files"][0], os.path.join(d, "short.mp4")); shutil.copyfile(newest("checked")["files"][0], os.path.join(d, "sheet.jpg")); shutil.copyfile(newest("reading")["files"][0], os.path.join(d, "marked script.png"))
    with open(os.path.join(d, "run.json"), "w", encoding="utf-8", newline="\n") as h: json.dump({"credits": r["credits"], "steps": {k: {x: s.get(x) for x in ("credits", "seconds", "tries")} for k, s in r["steps"].items()}}, h, indent=1)
    say("left in", d)
if __name__ == "__main__":
    if DO == "state": print(json.dumps(run_of(last()), ensure_ascii=False, indent=1)[:20000])
    elif DO == "stop":
        with open(note, encoding="utf-8") as f: end(json.load(f)["pid"])
    elif DO in ("real", "rehearse"):
        film, words, kind = REST[0], next((x for x in REST[1:] if ":" in x and not x.startswith("seen=")), ""), "little" if "little" in REST[1:] else "none"; N = make_flow.NAMES[kind]; IN = os.path.join(T, "work"); os.makedirs(IN, exist_ok=True); json.dump({"work": IN.replace("\\", "/")}, open(note, "w", encoding="utf-8"))
        if FREE:
            import stand_in; json.dump(stand_in.answers(), open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8"))
        import flow_skill as FS
        f = FS.path(N); assert os.path.abspath(f).startswith(os.path.abspath(T))      # only ever in the test copy's own folder
        if os.path.isfile(f): os.remove(f)
        FS.new(N, make_flow.flow(kind)); app = start(); say("the copy works on port", PORT, "with STAND-INS" if FREE else "with real models")
        try:
            call("/flow/skill", {"name": N, "ops": [{"op": "shape", "to": "upright"}, {"op": "numbers", "set": {"asks": 0}}]}); v = call("/flow/video/new", {"skill": N, "branch": "main", "title": WHO})["video"]
            with open(LAST, "w", encoding="utf-8") as h: h.write(v)
            c = os.path.join(IN, os.path.basename(film)); os.path.isfile(c) or shutil.copy2(film, c); M = call("/flow/video/add", {"video": v, "paths": [c]})["materials"]["variable"]
            call("/flow/video/give", {"video": v, "resource": "raw", "material": [M[0]["id"]]}); call("/flow/video/give", {"video": v, "resource": "settings", "material": {"text": words} if words else None}); SEEN = next((x[5:] for x in REST if x.startswith("seen=")), "")
            if SEEN:                                                          # this very film was seen before (another lead, or an earlier try): hours of the PC are not spent twice. What the seeing took then is in its seen.json ("took")
                import flow_tools; from flow_tools_raw import key_of
                P = os.path.join(T, "projects", v.split("/")[-1]); F = json.load(open(os.path.join(P, "flow", "raw", "v1.json"), encoding="utf-8"))["files"] if os.path.isfile(os.path.join(P, "flow", "raw", "v1.json")) else []; to = os.path.join(P, "flow", "raw", "seen " + key_of(*[(x, os.path.getsize(x)) for x in F])); shutil.copytree(SEEN, to, ignore=shutil.ignore_patterns("*.answer.txt")); open(os.path.join(to, "clips.txt"), "w").close(); say("seen before:", SEEN, "->", os.path.basename(to))
            call("/flow/video/run", {"video": v})
            r = follow(v); say("the run ended as", r and r["state"]); r and r["state"] == "finished" and leave(v, r)
        finally: end(app.pid); say("the copy is stopped")
    else: print("say what: real | rehearse | state | stop")
