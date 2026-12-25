# ONE ROAD: a project makes video after video in a test copy of the app, as its user: give a topic, run, read what the stand-in user says, write his notes, approve. PAID.
#   python "research/inside the app/cheaper/road.py" <name> <port> <split|one> <videos> '<settings of flow_grow, JSON, or off>' [first topic]
# Leaves runs/<name>.json (every video: credits, minutes, notes, scores) and the copy itself in cache/cheaper/<name>.
import os, sys, json, time, shutil, subprocess, urllib.request, urllib.parse, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); os.chdir(APP); sys.stdout.reconfigure(encoding="utf-8"); sys.path.insert(0, HERE)
NAME, PORT, KIND, MANY, GROW = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5]; FIRST = int(sys.argv[6]) if len(sys.argv) > 6 else 0
T = os.path.join(APP, "cache", "cheaper", NAME); note = os.path.join(T, "state", "app.json"); os.makedirs(os.path.dirname(note), exist_ok=True); os.environ.pop("FLOW_STAND_IN", None)
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), APP_NOTE=note, LEARN_WAIT="999999", CLAUDE_CODE_DISABLE_AUTO_MEMORY="1", PYTHONIOENCODING="utf-8")
for k in ("SKILLS_HOME", "PROJECTS_HOME", "LOGS_HOME"): os.makedirs(os.environ[k], exist_ok=True)
import kind as K, flow_skill as FS
SK = "Block shorts"; OUT = os.path.join(HERE, "runs", NAME + ".json"); rep = {"name": NAME, "kind": KIND, "settings": GROW, "videos": []}
if FIRST and os.path.isfile(OUT): rep = json.load(open(OUT, encoding="utf-8"))      # it goes on where it was broken off
def call(path, body=None):
    k = json.load(open(note, encoding="utf-8")); q = urllib.request.Request(k["address"] + path, None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=90) as a: return json.loads(a.read() or b"null")
    except urllib.error.HTTPError as e: raise RuntimeError(f"{path}: {e.code} {e.read().decode('utf-8', 'replace')[:400]}")
run = lambda v: call("/flow/video?name=" + urllib.parse.quote(v))["run"]; text = lambda v, i, n=0: call(f"/flow/video/resource?name={urllib.parse.quote(v)}&id={i}" + (f"&v={n}" if n else ""))["text"]
def finished(v, s=1500):
    """the user at his desk: says yes to what waits for him, goes on past a ceiling, presses Go on once when something broke"""
    t0 = time.time(); again = {}
    while time.time() - t0 < s:
        r = run(v)
        for i, x in r["resources"].items():
            if x["state"] == "approval": call("/flow/video/approve", {"video": v, "resource": i})
        if r["hold"]: call("/flow/video/go_on", {"video": v}); rep.setdefault("ceilings", []).append(v)
        for q in r["questions"]:
            if q["state"] == "open": call("/flow/video/answer", {"video": v, "id": q["id"], "text": q["choices"][0]})
        for k, x in r["steps"].items():
            if x["state"] == "failed":
                if again.get(k, 0) > 1: raise RuntimeError(f"{k}: {x['error']}")
                again[k] = again.get(k, 0) + 1; time.sleep(5); call("/flow/video/go_on", {"video": v, "agent": k.rsplit(".", 1)[0]})
        if r["state"] == "finished": return r
        time.sleep(1)
    raise RuntimeError("it did not end")
def notes(t):
    out = {}
    for l in t.splitlines():
        a, _, b = l.strip().lstrip("-0123456789. ").partition("|"); a = a.strip().lower()
        if a in ("script", "plan", "subs") and b.strip(): out.setdefault(a, []).append(b.strip())
    return out
json.dump({"work": T.replace("\\", "/")}, open(note, "w", encoding="utf-8"))
if not os.path.isfile(FS.path(SK)): FS.new(SK, K.skill(KIND))
app = subprocess.Popen([sys.executable, os.path.join(APP, "engine", "app.py"), "--no-open", "--port", str(PORT)], env=dict(os.environ), cwd=APP, stdout=open(os.path.join(T, "app out.txt"), "a"), stderr=subprocess.STDOUT)
try:
    for _ in range(240):
        time.sleep(0.25)
        try: call("/videos"); break
        except (OSError, ValueError, KeyError, RuntimeError): pass
    if GROW != "off": call("/flow/grow", {"name": SK, "do": "on", "set": json.loads(GROW)})
    for n in range(FIRST, FIRST + MANY):
        K.room(); title, topic = K.TOPICS[n % len(K.TOPICS)]; title += f" {n + 1}"; t0 = time.time(); v = call("/flow/video/new", {"skill": SK, "branch": "main", "title": title})["video"]; call("/flow/video/give", {"video": v, "resource": "topic", "material": {"text": topic}}); call("/flow/video/run", {"video": v}); r = finished(v); t1 = time.time(); N = []
        first = {i: text(v, i, 1) for i in ("script", "plan", "subs")}; credits1 = {k: s["credits"] for k, s in r["steps"].items()}
        for _ in range(2):                                                     # at most two rounds of notes, then it stands as it is
            says = text(v, "verdict"); L = notes(says)
            if not L: break
            N.append(L)
            for i, words in L.items(): call("/flow/video/note", {"video": v, "on": i, "text": " Also: ".join(words)})
            r = finished(v)
        last = {i: text(v, i) for i in first}; t2 = time.time()
        while GROW != "off" and (g := call("/flow/grow?name=" + urllib.parse.quote(SK)))["works"]: time.sleep(1)
        x = {"n": n + 1, "title": title, "minutes": round((t2 - t0) / 60, 2), "minutes to the first version": round((t1 - t0) / 60, 2), "minutes of learning after it": round((time.time() - t2) / 60, 2), "credits": {k: s["credits"] for k, s in r["steps"].items()}, "credits to the first version": credits1, "notes": N, "notes written": sum(len(w) for L in N for w in L.values()), "accepted at the end": not notes(text(v, "verdict")), "score of the first": K.score(**first), "score at the end": K.score(**last)}
        if GROW != "off": x["grow"] = {a["step"]: {"who": a["who"], "parts": a["parts"], "why": a["why"], **(a["videos"][-1] if a["videos"] and a["videos"][-1]["title"] == title else {})} for a in g["agents"]}; x["wrong"] = g["wrong"]
        os.makedirs(os.path.join(T, "book"), exist_ok=True); shutil.copy(FS.path(SK), os.path.join(T, "book", f"after {n + 1}.flow"))      # the store as it was then: variants.py works from it
        rep["videos"].append(x); json.dump(rep, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1); m = lambda d: round(sum(d.values()) / len(d), 2)
        print(time.strftime("%H:%M"), NAME, title, "| credits", {k: v_ for k, v_ in x["credits"].items()}, "| notes", x["notes written"], "| first", m(x["score of the first"]), "end", m(x["score at the end"]), "| min", x["minutes"], "|", {k: (g_["who"], g_.get("near"), g_.get("yardstick"), g_.get("accepted"), g_.get("consistent")) for k, g_ in x.get("grow", {}).items()}, x.get("wrong", ""), flush=True)
finally:
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(app.pid)], capture_output=True)
