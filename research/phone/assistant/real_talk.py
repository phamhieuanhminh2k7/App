# One real talk with the assistant (engine/lead.py) in a test copy of the app: its own skills folder, port and notes; every agent of the videos is a free stand-in, only the
# assistant itself is a real model. Writes the talk with what each turn cost, and pictures of its panel. No sound. Costs some credits each time.
#   python research/phone/assistant/real_talk.py <out.json> [port]
import os, sys, json, time, shutil, tempfile, threading, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); OUT = os.path.abspath(sys.argv[1]); PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8930
T = tempfile.mkdtemp(prefix="lead_talk_", dir=os.path.join(APP, "cache")); note = os.path.join(T, "state", "app.json"); os.makedirs(os.path.dirname(note)); os.makedirs(os.path.join(T, "work"))
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=note, PHONE_BIND="127.0.0.1", HEAVY_LOCK=os.path.join(T, "heavy.lock"), LEARN_WAIT="6000", LEAD_REAL="1")
json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8"))
S = lambda a, b: f"=== script ===\n# {a}\n{b}\n\n## Shot 1\nThe first line of {a} takes its time and says everything twice.\n\n## Shot 2\nThe second line is short."
json.dump({"writer.0": S("The count", "How high can it go?"), "Red Boats/writer.0": S("Red boats", "Why are they red?"), "Green Tower/writer.0": S("The green tower", "Who built it?"), "judge.0": "=== review ===\nfine",
    "Red Boats/filmer.0": ["=== question for the owner: button ===\nHow big should the boat look?\n- Fill the frame\n- Keep it far", "=== shots ===\nThe shots."]}, open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8"))
sys.path[:0] = [os.path.join(APP, "engine")]
import app as AP, flow_skill as FS
MADE = []; main = AP.Server(("127.0.0.1", PORT), AP.Answer); app = AP.Answer.app = AP.App(PORT); every, make = app.flows.videos, app.flows.new_video
app.flows.videos = lambda: [v for v in every() if os.path.basename(v["name"]) in MADE]; app.flows.new_video = lambda *x, **k: (lambda o: (MADE.append(os.path.basename(o["video"])), o)[1])(make(*x, **k)); threading.Thread(target=main.serve_forever, daemon=True).start()
def wait(c, s=60):
    t0 = time.time()
    while not c() and time.time() - t0 < s: time.sleep(0.1)
    return bool(c())
def shot(name, w=1600, h=900):
    d = tempfile.mkdtemp(prefix="lead_chrome_"); p = subprocess.Popen(["C:/Program Files/Google/Chrome/Application/chrome.exe", "--headless=new", "--mute-audio", "--no-first-run", f"--user-data-dir={d}", f"--window-size={w},{h}", "--timeout=12000", f"--screenshot={os.path.join(HERE, name + '.png')}", f"{app.address}/?key={app.key}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try: p.wait(40)
    except subprocess.TimeoutExpired: subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
    shutil.rmtree(d, ignore_errors=True)
R = [{"id": "idea", "name": "Idea", "type": "variable"}, {"id": "script", "name": "The script", "gate": True}, {"id": "shots", "name": "Shots"}, {"id": "review", "name": "Review", "kind": "list"}]
A = [{"id": "writer", "name": "Script writer", "model": "opus", "reads": ["idea"], "steps": [{"works": ["write"], "gives": ["script"]}], "x": 0}, {"id": "filmer", "name": "Film maker", "model": "sonnet", "reads": ["script"], "steps": [{"works": ["film"], "gives": ["shots"]}], "x": 300}, {"id": "judge", "name": "Final reviewer", "model": "sonnet", "reads": ["shots"], "steps": [{"works": ["judge"], "gives": ["review"]}], "x": 600}]
FS.new("Minecraft Short", {"resources": R, "agents": A}); FS.new("Count Shorts", {"resources": R, "agents": A}); run = lambda i: app.flows.run(f"projects/{i}"); TALK = []
def video(title):
    i = app.phone.act("new_video", {"project": "minecraft_short", "title": title}, {"id": "x"})["video"]; r = run(i); r.give("idea", {"text": "x"}); r.start(); wait(lambda: r.R["script"]["state"] == "approval"); return i
def facts(): return {i: {"state": run(i).status(), "script": f"v{run(i).R['script']['v']} {run(i).R['script']['state']}", "notes": [{k: n.get(k) for k in ("text", "reach", "when", "reason")} for n in run(i).r["notes"]], "answers": [q["answer"] for q in run(i).r["questions"]]} for i in MADE}
def say(text):
    n = len(app.lead.chat.log); k = len(app.lead.chat.turns); t0 = time.time(); app.lead.say(text); wait(lambda: len(app.lead.chat.turns) > k or any(e["kind"] == "error" for e in app.lead.chat.log[n:]), 180); wait(lambda: not app.lead.at_work(), 10); time.sleep(1.5)
    x = {"he": text, "seconds": round(time.time() - t0 - 1.5, 1), "cost": app.lead.chat.turns[k:], "log": [{q: e.get(q) for q in ("kind", "text", "failed", "choices") if e.get(q)} for e in app.lead.chat.log[n + 1:]], "after": facts()}; TALK.append(x); print(json.dumps(x, ensure_ascii=False), flush=True)
try:
    a, b = video("Red Boats"), video("Green Tower")
    say("What is waiting for me?")
    say("Start a new video in Minecraft Short, call it Why Beds Explode. It's about why a bed blows up in the Nether")
    say("the first line of the script in red boats is too slow, it says everything twice")
    shot("panel after a note"); shot("panel after a note"); say("ok the script looks good, go on")
    say("approve the script of Green Tower"); shot("panel after a yes")
    say("make it shorter"); shot("panel asking")
    say("Red Boats"); say("Tell the script writer of red boats to never start with a question, in every video, because people scroll away")
    say("approve the red boats script"); wait(lambda: app.lead.look() and any(q["state"] == "open" for q in run(a).r["questions"]), 20)
    say("does the filmmaker need something?"); say("keep it far for the boat"); wait(lambda: run(a).status() == "finished", 20)
    say("is red boats done?"); say("which of the two scripts is better, just approve the better one"); shot("panel at the end", 1280, 720)
finally:
    json.dump({"talk": TALK, "lines": app.lead.state()["lines"], "context": app.lead.chat.context}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    app.lead.close(); app.flows.end(); main.shutdown(); time.sleep(1)
    for d in [os.path.join(APP, "projects", n) for n in MADE] + [T]:
        for _ in range(20):
            shutil.rmtree(d, onexc=lambda fn, p, e: (os.chmod(p, 0o700), fn(p)) if os.path.exists(p) else None) if os.path.exists(d) else None      # OneDrive marks folders read-only while it looks at them
            if not os.path.exists(d): break
            time.sleep(0.5)
    os._exit(0)
