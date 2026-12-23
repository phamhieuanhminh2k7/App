# A test copy of the REAL app with its phone door open, for the check of the phone page (node tools/test_phone_page.mjs starts it): its own skills folder, ports
# and notes, stand-in agents, this PC only (127.0.0.1). No model, nothing paid, no sound: the video that is rendered here is silent pictures.
# usage: python tools/phone_copy.py <folder of its own> <port>      it writes <folder>/copy.json {address, code, videos} when it is ready.
# On its standard input it takes one word per line and answers with one line of JSON: code (a new pairing code) | shut | open (the door) | new <title> | link (how the way through a relay stands) | old (cut uploads are a week old) | bare (no projects any more) | end
import os, re, sys, json, time, shutil, threading
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); T, PORT = os.path.abspath(sys.argv[1]), int(sys.argv[2]); note = os.path.join(T, "state", "app.json")
for d in ("state", "work"): os.makedirs(os.path.join(T, d), exist_ok=True)
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=note, PHONE_BIND="127.0.0.1", HEAVY_LOCK=os.path.join(T, "heavy.lock"), LEARN_WAIT="600", FLOW_STAND_IN_WAIT="1.5")
json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8"))
SHOTS = 6; SCRIPT = "=== script ===\n# The count\nHow high can it go?\n\n" + "\n\n".join(f"## Shot {k}\nThe line of shot {k}." for k in range(1, SHOTS + 1))
LONG = "The one time nobody in the whole lobby noticed that the counter had been running backwards"
json.dump({"writer.0": SCRIPT, "writer.0:note": "=== script: change ===\n<<<<\nThe line of shot 2.\n====\nShorter.\n>>>>", "judge.0": "=== review ===\nfine", "_lead": [{"when": "Make the next one shorter", "calls": [["ask", {"question": "Which video do you mean?", "choices": ["How high is the tower", "How far does the bridge go"]}]]}, {"when": "How far does the bridge go", "text": "Nothing was passed on."}],
    "filmer.0": ["=== question for the owner: tower ===\nHow big should the tower look?\nIn shot 4 it is far away and small.\n- Fill the frame\n- Keep it far, with a figure beside it for its size", "=== shots ===\nThe shots."], "How high is the tower/filmer.0": "=== shots ===\nThe shots.",
    LONG[:80].strip() + "/filmer.0": {"fail": "The PC went to sleep in the middle of the work."}}, open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8"))
sys.path[:0] = [os.path.join(APP, "engine"), HERE]
words = os.fdopen(os.dup(0), encoding="utf-8"); nul = os.open(os.devnull, os.O_RDONLY); os.dup2(nul, 0)      # a program started from here must not share the line these words come in on: on Windows it would hang
import app as AP, flow_skill as FS
AP.Info.ask = lambda self: None                                               # the check asks Claude Code nothing
main = app = None
def say(o): print("@" + json.dumps(o), flush=True)
def until(c, s=60):
    t0 = time.time()
    while not c():
        if time.time() - t0 > s: raise TimeoutError("it did not come")
        time.sleep(0.05)
def away(d):
    def again(fn, p, e):
        try: os.chmod(p, 0o700); fn(p)
        except OSError: pass
    for _ in range(40):
        if not os.path.exists(d): return
        shutil.rmtree(d, onexc=again); time.sleep(0.25)
try:
    for p in range(PORT, PORT + 20):
        try: main = AP.Server(("127.0.0.1", p), AP.Answer); break
        except OSError: continue
    app = AP.Answer.app = AP.App(p); threading.Thread(target=main.serve_forever, daemon=True).start(); door = app.phone
    FS.new("Count shorts", {"resources": [{"id": "idea", "name": "Idea", "type": "variable"}, {"id": "clip", "name": "The recording", "type": "variable", "kind": "video"}, {"id": "script", "name": "The script", "gate": True}, {"id": "shots", "name": "Shots"}, {"id": "review", "name": "Review", "kind": "list"}],
        "agents": [{"id": "writer", "name": "Script writer", "model": "opus", "reads": ["idea"], "steps": [{"works": ["write"], "gives": ["script"]}], "x": 0}, {"id": "filmer", "name": "Film maker", "kind": "crew", "crew": {"rule": "One subagent per shot.", "size": "1 per shot"}, "model": "sonnet", "reads": ["script", "clip"], "steps": [{"works": ["film"], "gives": ["shots"]}], "x": 300}, {"id": "judge", "name": "Final reviewer", "model": "sonnet", "reads": ["shots"], "steps": [{"works": ["judge"], "gives": ["review"]}], "x": 600}]})
    FS.new("Talk cut", {"resources": [{"id": "talk", "name": "The conversation", "type": "variable", "kind": "video"}, {"id": "cut", "name": "The cut"}], "agents": [{"id": "cutter", "name": "Cutter", "model": "sonnet", "reads": ["talk"], "steps": [{"works": ["cut"], "gives": ["cut"]}], "x": 0}]})
    def new(title):
        v = app.flows.new_video({"skill": "Count shorts", "title": title}, show=False)["video"]; r = app.flows.run(v); r.give("idea", {"text": "How many blocks?"}); r.give("clip", None); r.start(); until(lambda: r.R["script"]["state"] == "approval"); return r
    def picture(r, seconds=6):
        """something to see in it: the silent zip animation made on this PC when it is here, else one word"""
        f = os.path.join(APP, "projects", "animation_test_1", "project.json"); to = os.path.join(r.folder, "project.json"); d = json.load(open(to, encoding="utf-8"))
        if os.path.isfile(f):
            z = json.load(open(f, encoding="utf-8")); m = os.path.join(os.path.dirname(f), z.get("measured") or "measured.json"); os.path.isfile(m) and shutil.copyfile(m, os.path.join(r.folder, os.path.basename(m))); json.dump({**z, "title": d["title"]}, open(to, "w", encoding="utf-8")); return "zip"
        return app.flows.edit(r, [{"do": "style", "name": "plain", "font": "Arial Bold", "size": 80, "color": [255, 255, 255]}, {"do": "add", "to": "over_frame", "kind": "text", "id": "word", "style": "plain", "text": "One", "start": 0, "end": 2, "place": {"x": 540, "y": 900}}], "you")[1]
    a = new("How high is the tower"); a.approve("script"); until(lambda: a.r["state"] == "finished"); kind = picture(a)
    b = new(LONG); b.approve("script"); until(lambda: b.S["filmer.0"]["state"] == "failed")
    door.d["since"] = 1; app.phone.hand({"do": "on"}); json.dump({"address": door.address(), "code": door.code["code"], "app": app.port, "key": app.key, "videos": [os.path.basename(x.folder) for x in (a, b)], "picture": kind}, open(os.path.join(T, "copy.tmp"), "w")); os.replace(os.path.join(T, "copy.tmp"), os.path.join(T, "copy.json"))
    for l in words:
        w = l.split()[0] if l.split() else ""
        if w == "end": break
        if w == "code": app.phone.hand({"do": "code"}); say({"code": door.code["code"]})
        elif w == "shut": door.close(); say({"ok": True})
        elif w == "open": door.wake(); say({"address": door.address()})
        elif w == "new": say({"video": os.path.basename(new(l.split(" ", 1)[1].strip()).folder)})      # a video made on the PC, up to where its script waits for his yes
        elif w == "link": say(door.link.view())
        elif w == "forget": door.d["phones"] and door.forget(door.d["phones"][-1]["id"]); say({"ok": True})
        elif w == "tickets": [t.update(until=0) for t in door.tickets.values()]; say({"ok": True})
        elif w == "old": [u.d.update(at=1) for u in list(door.ups.values()) if u.how() == "coming"]; say({"ok": True})      # as if the uploads that were cut off had been left for a week
        elif w == "bare": FS.names = lambda: []; app.flows.videos = lambda: []; app.lead.heard({"type": "flow_skill"}); say({"ok": True})
        elif w == "run": say({k: json.loads(json.dumps(v)) for k, v in app.flows.run("projects/" + l.split()[1]).r.items() if k in ("state", "resources", "notes", "questions")})
        else: say({"why": "no such word"})
except Exception as e: import traceback; traceback.print_exc(); json.dump({"skip": repr(e)}, open(os.path.join(T, "copy.json"), "w"))
finally:
    if app: app.phone.close(); app.flows.end(); app.shut()
    main and main.shutdown(); time.sleep(0.5)
    sys.stdout.flush(); os._exit(0)
