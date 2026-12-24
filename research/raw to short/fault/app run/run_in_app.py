# FIND THE FAULT, run whole in a TEST COPY of the app: a raw film and seven earlier videos in, a short out. Agents on Sonnet 5.6, no gates. "real" COSTS CREDITS.
# The harness is taken over from research/kinds by skill/words as a part/app run/run_in_app.py; the workflow is made by make_flow.py beside this file.
# usage (from the app's folder, always through slow.py so that the PC stays usable):
#   python "research/raw to short/fault/tool/slow.py" --free "research/raw to short/fault/app run/run_in_app.py" skill | rehearse | real | go_on | state | stop
import os, re, sys, json, time, shutil, subprocess, urllib.request, urllib.parse, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")); PORT = 8807; WORK = "C:/Users/Quan/raw-work/fault"      # other people's pictures stay outside the app's folder: this copy's videos too
DO = sys.argv[1] if len(sys.argv) > 1 else ""; FREE = "rehearse" in sys.argv[1:]
T = os.path.join(WORK, "app", "rehearsal" if FREE else "real"); note = os.path.join(T, "state", "app.json"); LOG = os.path.join(T, "run log.txt"); LAST = os.path.join(T, "video.txt"); N = "Find the fault"
TITLE = "The button that would not press"; os.makedirs(os.path.dirname(note), exist_ok=True); os.environ.pop("FLOW_STAND_IN", None)
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), APP_NOTE=note, PHONE_BIND="127.0.0.1", LEARN_WAIT="999999")
if FREE: os.environ.update(FLOW_STAND_IN=os.path.join(T, "answers.json"))
sys.path[:0] = [os.path.join(APP, "engine"), HERE]; sys.stdout.reconfigure(encoding="utf-8")
EARLIER = os.path.join(WORK, "person", "keri"); CLIP = "C:/Users/Quan/raw-work/creators/keri/92c780a2-5537-4333-b2ad-c8d48f652ed9.mp4"
from make_flow import flow as skill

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
def write_skill(keep=True):
    import flow_skill as FS
    d = skill(); f = FS.path(N); assert os.path.abspath(f).startswith(os.path.abspath(T))      # only ever in the test copy's own folder
    if os.path.isfile(f): os.remove(f)
    FS.new(N, d)
    if keep:
        with open(os.path.join(HERE, "flow.json"), "w", encoding="utf-8", newline="\n") as h: json.dump({"name": N, **d}, h, ensure_ascii=False, indent=1)
    return d
def seen_ready(v):
    """listening to twenty minutes takes the PC's one place for six minutes, and the line for it is long: what see.py gave for this very film before is laid where the tool raw_see looks for it (it looks by the file's path and size). Said in real run.md"""
    import hashlib; d = os.path.join(T, "projects", v.split("/")[-1], "flow"); F = json.load(open(os.path.join(d, "raw", "v1.json"), encoding="utf-8"))["files"]; k = hashlib.sha256("|".join(map(str, [(f, os.path.getsize(f)) for f in F])).encode()).hexdigest()[:8]; to = os.path.join(d, "raw", "seen " + k); shutil.copytree(os.path.join(WORK, "seen", "keri"), to, dirs_exist_ok=True); [os.remove(os.path.join(to, x)) for x in ("quiet.json", "quiet.txt") if os.path.isfile(os.path.join(to, x))]; say("what was seen before is laid ready:", to)
def leave(v, r):
    """what a finished run leaves: the agents' texts beside this file, everything with a picture in WORK"""
    folder = os.path.join(T, "projects", v.split("/")[-1]); d = os.path.join(HERE, "rehearsal" if FREE else "result"); big = os.path.join(T, "result"); os.makedirs(d, exist_ok=True); os.makedirs(big, exist_ok=True)
    def newest(rid): F = os.path.join(folder, "flow", rid); return json.load(open(os.path.join(F, max((x for x in os.listdir(F) if re.fullmatch(r"v\d+\.json", x)), key=lambda x: int(x[1:-5]))), encoding="utf-8"))
    for rid in ("signs", "person", "quiet", "plan", "middles", "spots", "laid", "caps", "edit", "look_check", "places", "checked", "beside", "verdict"):
        with open(os.path.join(d, rid + ".txt"), "w", encoding="utf-8", newline="\n") as h: h.write(newest(rid)["text"])
    shutil.copyfile(newest("video")["files"][0], os.path.join(big, "short.mp4")); shutil.copyfile(newest("beside")["files"][0], os.path.join(big, "beside.jpg"))
    with open(os.path.join(d, "run.json"), "w", encoding="utf-8", newline="\n") as h: json.dump({"credits": r["credits"], "steps": {k: {x: s.get(x) for x in ("credits", "seconds", "tries")} for k, s in r["steps"].items()}}, h, indent=1)
    say("left in", d, "and", big)

if __name__ == "__main__":
    if DO == "call": print(json.dumps(call(sys.argv[2], json.loads(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != "rehearse" else None), ensure_ascii=False, indent=1)[:20000])
    elif DO == "state": print(json.dumps(run_of(last()), ensure_ascii=False, indent=1)[:20000])
    elif DO == "stop":
        with open(note, encoding="utf-8") as f: end(json.load(f)["pid"])
    elif DO == "skill": d = write_skill(); print("written:", len(d["agents"]), "agents and tools,", len(d["resources"]), "resources")
    elif DO in ("real", "rehearse", "go_on", "note", "approve"):
        json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8")); os.makedirs(os.path.join(T, "work"), exist_ok=True)
        if FREE:
            import stand_in
            with open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8") as h: json.dump(stand_in.answers(), h, ensure_ascii=False)
        if DO not in ("go_on", "note", "approve"): write_skill()
        app = start(); say("the copy works on port", PORT, "with STAND-INS" if FREE else "with real models")
        try:
            if DO == "note": v = last(); call("/flow/video/note", {"video": v, "on": sys.argv[2], "text": sys.argv[3]}); time.sleep(3)
            elif DO == "approve": v = last(); call("/flow/video/approve", {"video": v, "resource": sys.argv[2]}); time.sleep(3)      # a test pressing the button in a test copy; it says nothing of what the owner thinks
            elif DO == "go_on":
                v = last(); r = run_of(v); F = [k.split(".")[0] for k, s in r["steps"].items() if s["state"] == "failed"]
                if F: [call("/flow/video/go_on", {"video": v, "agent": a}) for a in F]
                else: call("/flow/video/run", {"video": v})
            else:
                say("shape:", call("/flow/skill", {"name": N, "ops": [{"op": "shape", "to": "upright"}, {"op": "numbers", "set": {"asks": 0}}]})["ok"]); v = call("/flow/video/new", {"skill": N, "branch": "main", "title": TITLE})["video"]
                with open(LAST, "w", encoding="utf-8") as h: h.write(v)
                say("the video", v); IN = os.path.join(T, "work"); [shutil.copy2(f, IN) for f in [CLIP, *[os.path.join(EARLIER, x) for x in os.listdir(EARLIER) if x.endswith(".jpg")]]]; sheets = [os.path.join(IN, x) for x in sorted(os.listdir(IN)) if x.endswith(".jpg")]; M = {m["name"]: m["id"] for m in call("/flow/video/add", {"video": v, "paths": [os.path.join(IN, os.path.basename(CLIP)), *sheets]})["materials"]["variable"]}; say("given:", list(M))
                call("/flow/video/give", {"video": v, "resource": "raw", "material": [M[os.path.basename(CLIP)]]}); call("/flow/video/give", {"video": v, "resource": "earlier", "material": [M[os.path.basename(x)] for x in sheets]}); call("/flow/video/give", {"video": v, "resource": "numbers", "material": {"text": read(EARLIER, "numbers.txt")}}); seen_ready(v); call("/flow/video/run", {"video": v})
            r = follow(v); say("the run ended as", r and r["state"]); r and r["state"] == "finished" and leave(v, r)
        finally: end(app.pid); say("the copy is stopped")
    else: print("say what: rehearse | skill | real | go_on | state | call | stop  (real costs credits)")
