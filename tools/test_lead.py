# Free checks of the assistant (engine/lead.py): the real app and its real engine inside this process, with stand-in agents and a stand-in for the assistant's
# own model that calls the real tools. No model, nothing paid, no sound. Its own skills folder, port and notes; the videos it makes in projects\ are deleted.
#   python tools/test_lead.py [port]
import os, sys, json, time, shutil, tempfile, threading, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8890
T = tempfile.mkdtemp(prefix="test_lead_"); note = os.path.join(T, "state", "app.json"); os.makedirs(os.path.dirname(note)); os.makedirs(os.path.join(T, "work"))
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=note, PHONE_BIND="127.0.0.1", HEAVY_LOCK=os.path.join(T, "heavy.lock"), LEARN_WAIT="600"); os.environ.pop("FLOW_STAND_IN_WAIT", None); os.environ.pop("LEAD_REAL", None)
json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8"))
SCRIPT = "=== script ===\n# The count\n\n## Shot 1\nThe line of shot 1.\n\n## Shot 2\nThe line of shot 2."
SPEC = {"writer.0": SCRIPT, "filmer.0": "=== shots ===\nThe shots.", "judge.0": "=== review ===\nfine",
    "Red Boats/filmer.0": ["=== question for the owner: button ===\nHow big is the button?\n- Fill the frame\n- Keep it far", "=== shots ===\nThe shots."], "Broken Bridge/filmer.0": {"fail": "The PC went to sleep."}, "Odd Tower/filmer.0": {"fail": "KeyError: 'x7' at 0x7ffe"}}
def answers(lead=()):
    safe.write_json(os.environ["FLOW_STAND_IN"], {**SPEC, "_lead": list(lead)})
sys.path[:0] = [os.path.join(APP, "engine"), HERE]
import safe; answers()
import app as AP, flow_skill as FS, lead as LD
AP.Info.ask = lambda self: None                                               # the check asks Claude Code nothing
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name)
    else: bad += 1; print("FAIL", name, str(more)[:900])
def away(d):
    def again(fn, p, e):
        try: os.chmod(p, 0o700); fn(p)
        except OSError: pass
    for _ in range(40):
        os.path.exists(d) and shutil.rmtree(d, onexc=again)
        if not os.path.exists(d): return
        time.sleep(0.5)
    print("left behind:", d)
def wait(cond, s=20):
    t0 = time.time()
    while not cond() and time.time() - t0 < s: time.sleep(0.05)
    return bool(cond())
EV = []; MADE = []
def fresh(p):
    a = AP.Answer.app = AP.App(p); every = a.flows.videos; a.flows.videos = lambda: [v for v in every() if os.path.basename(v["name"]) in MADE]; make = a.flows.new_video; a.flows.new_video = lambda *x, **k: (lambda o: (MADE.append(os.path.basename(o["video"])), o)[1])(make(*x, **k)); tell = a.tell      # his own videos are not looked at
    a.tell = lambda o: (EV.append(json.loads(json.dumps(o))), tell(o))[1]
    return a
def says(text, *calls, file=None, video=None):
    """he writes, and the stand-in for the model calls these tools -> [(refused, what the tool answered)]"""
    answers([{"when": "", "calls": list(calls), "text": "Fine."}]); app.lead.say(text, file, video); wait(lambda: not app.lead.at_work() and app.lead.chat.log[-1]["kind"] != "you"); return [(bool(o.get("isError")), o["content"][0]["text"]) for o in app.lead.did]
def one(text, name, /, **a): kw = {k: a.pop(k) for k in ("file", "video_") if k in a}; return says(text, [name, a], file=kw.get("file"), video=kw.get("video_"))[0]
lines = lambda: app.lead.state()["lines"]; texts = lambda: [l["text"] for l in lines()]; run = lambda i: app.flows.run(f"projects/{i}"); item = lambda i, k: next((y["id"] for x in app.lead.look() if x["id"] == i for y in x["items"] if y["kind"] == k and y["open"]), "")
main = None
try:
    for p in range(PORT, PORT + 20):
        try: main = AP.Server(("127.0.0.1", p), AP.Answer); break
        except OSError: continue
    app = fresh(p); threading.Thread(target=main.serve_forever, daemon=True).start()
    R = [{"id": "idea", "name": "Idea", "type": "variable"}, {"id": "clip", "name": "The recording", "type": "variable", "kind": "video"}, {"id": "script", "name": "The script", "gate": True}, {"id": "shots", "name": "Shots"}, {"id": "review", "name": "Review", "kind": "list"}]
    A = [{"id": "writer", "name": "Script writer", "model": "opus", "reads": ["idea"], "steps": [{"works": ["write"], "gives": ["script"]}], "x": 0}, {"id": "filmer", "name": "Filmer", "model": "sonnet", "reads": ["script", "clip"], "steps": [{"works": ["film"], "gives": ["shots"]}], "x": 300}, {"id": "judge", "name": "Judge", "model": "sonnet", "reads": ["shots"], "steps": [{"works": ["judge"], "gives": ["review"]}], "x": 600}]
    FS.new("Count Shorts", {"resources": R, "agents": A}); FS.new("Talk Cut", {"resources": [{"id": "talk", "name": "Talk", "type": "variable"}, {"id": "cut", "name": "Cut"}], "agents": [{"id": "cutter", "name": "Cutter", "model": "sonnet", "reads": ["talk"], "steps": [{"works": ["cut"], "gives": ["cut"]}]}]})
    s = app.lead.state(); t("the interface: name, state, now, lines; nothing has happened yet", s == {"name": "Lead", "state": "idle", "now": "Nothing is at work", "lines": []}, s)
    def new(title):
        """a video whose script waits for his yes, made by hand"""
        i = app.phone.act("new_video", {"project": "count_shorts", "title": title}, {"id": "x"})["video"]; r = run(i); r.give("idea", {"text": "How many?"}); r.give("clip", None); r.start(); wait(lambda: r.R["script"]["state"] == "approval"); return i
    # ---------- what happens comes by itself ----------
    a = new("Red Boats"); t("it started, and the script waits: lines by themselves, no model asked", texts() == ['"Red Boats" started in Count Shorts.', "The script waits for your approval."] and not app.lead.chat.log, texts())
    l = lines()[-1]; t("  ... the line points at the video and at the waiting item the phone knows", l["video"] == a and l["card"] == next(x["id"] for x in app.phone.state()["inbox"] if x["kind"] == "approve") and app.lead.state()["now"] == "1 thing waits for you", l)
    t("  ... the pages hear it (event lead)", wait(lambda: any(e["type"] == "lead" and e["lines"] and e["lines"][-1].get("card") == l["card"] for e in EV)) and "busy" in next(e for e in EV if e["type"] == "lead"))
    # ---------- a yes ----------
    w = item(a, "approve"); st = lambda i: run(i).R["script"]["state"]
    o = one("What is waiting for me?", "settle", item=w, do="approve", his_words="What is waiting for me?"); t("a question is no yes", o[0] and st(a) == "approval", o)
    o = one("What is waiting for me?", "settle", item=w, do="approve", his_words="approve the script"); t("words he did not write are refused", o[0] and "copied exactly" in o[1] and st(a) == "approval", o)
    o = one("What is waiting for me?", "settle", item=w, do="approve"); t("a yes without his words is refused", o[0] and st(a) == "approval", o)
    for x in ("Don't approve the script yet", "Is the script approved?", "I will approve the script later", "The script is there, right"): o = one(x, "settle", item=w, do="approve", his_words=x); t(f"no yes: {x}", o[0] and st(a) == "approval", o)
    o = one("Don't approve the script yet", "settle", item=w, do="approve", his_words="approve the script"); t("a yes cut out of a no is refused", o[0] and st(a) == "approval", o)
    b = new("Broken Bridge"); w2 = item(b, "approve"); o = one("looks good, go on", "settle", item=w, do="approve", his_words="looks good, go on"); t("two wait, he names none: nothing moves", o[0] and "does not name" in o[1] and (st(a), st(b)) == ("approval", "approval"), o)
    o = one("approve the script", "settle", item=w, do="approve", his_words="approve the script"); t("two scripts wait, he says only the script: refused, ask which", o[0] and "just as well" in o[1] and st(a) == "approval", o)
    says("Which ones wait?", ["ask", {"question": "Which script?", "choices": ["Approve the script of Red Boats", "Approve the script of Broken Bridge"]}]); q = lines()[-1]; t("its question stands in the talk with choices, and nothing after it", q["choices"] == ["Approve the script of Red Boats", "Approve the script of Broken Bridge"] and q["who"] == "lead", q)
    o = says("hello", ["ask", {"question": "Which?"}], ["settle", {"item": w, "do": "approve", "his_words": "hello"}]); t("after its question it does nothing more in that turn", o[1][0] and "wait for his answer" in o[1][1], o)
    o = one("Approve the script of Red Boats", "settle", item=w2, do="approve", his_words="Approve the script of Red Boats"); t("the other video's script is not the one he named", o[0] and st(b) == "approval", o)
    o = one("Approve the script of Red Boats", "settle", item=w, do="approve", his_words="Approve the script of Red Boats"); t("a plain yes that names it goes to the engine", not o[0] and o[1].startswith("Approved: The script, version 1") and wait(lambda: st(a) == "ready") and st(b) == "approval", o)
    o = app.tool("settle", {"item": w2, "do": "approve", "his_words": "Approve"}, "Lead"); t("without a message of his no tool works", o.get("isError") and st(b) == "approval", o)
    # ---------- a question of an agent ----------
    t("an agent's question comes by itself", wait(lambda: "Filmer asks: button" in texts() or any(x.startswith("Filmer asks") for x in texts())), texts()); q = item(a, "question"); qs = lambda: run(a).r["questions"][0]
    o = one("What does the filmer want in Red Boats?", "settle", item=q, do="answer", choice="Fill the frame", his_words="What does the filmer want in Red Boats?"); t("it does not choose for him", o[0] and qs()["state"] == "open", o)
    o = one("Keep it far for the button", "settle", item=q, do="answer", choice="Fill the frame", his_words="Keep it far for the button"); t("another choice than his is refused", o[0] and qs()["state"] == "open", o)
    o = one("Button: tomorrow, not now", "settle", item=q, do="not_now", his_words="Button: tomorrow, not now"); t("not now: put aside, nothing moved, not counted", not o[0] and qs()["state"] == "open" and run(a).r["state"] == "running" and app.lead.state()["now"] == "1 thing waits for you", (o, app.lead.state()["now"]))
    o = one("Keep it far for the button", "settle", item=q, do="answer", choice="Keep it far", his_words="Keep it far for the button"); t("his choice goes to the engine", not o[0] and qs()["answer"] == "Keep it far" and o[1] == "Passed on: Keep it far.", (o, qs()))
    t("finished: a line by itself, pointing at the video", wait(lambda: '"Red Boats" is finished.' in texts()) and next(l for l in lines() if l["text"] == '"Red Boats" is finished.')["video"] == a, texts())
    # ---------- a note ----------
    rules = lambda i="writer": next(x for x in FS.view("Count Shorts")["agents"] if x["id"] == i)["rules"]; N = lambda i: run(i).r["notes"]
    m = "Tell the script writer that shot 2  drags, it's TOO slow for “kids”"; o = one(m, "note", video=b, agent="Script writer", text="shot 2 drags, it's too slow for \"kids\""); t("a note carries his words exactly as he wrote them", not o[0] and N(b)[-1]["text"] == "shot 2  drags, it's TOO slow for “kids”" and N(b)[-1]["reach"] == "video" and not rules(), (o, N(b)))
    t("  ... the talk shows who got it and the exact words, and the tool never says done", any(l["text"] == f"Told the Script writer: \"{N(b)[-1]['text']}\"" and l["video"] == b for l in lines()) and o[1].startswith("Passed on to Script writer") and "has not changed anything yet" in o[1], (texts()[-3:], o))
    t("  ... the new version waits again, the old yes does not count", wait(lambda: st(b) == "approval" and run(b).R["script"]["v"] == 2) and item(b, "approve") not in ("", w2))
    m = [l["text"] for l in lines()]; answers([{"when": "", "calls": [["note", {"video": b, "agent": "Script writer", "text": "the bridge is too dark"}]], "text": "I passed that on to the script writer for \"Broken Bridge\"."}]); app.lead.say("the bridge is too dark"); wait(lambda: not app.lead.at_work() and any('"the bridge is too dark"' in x for x in texts())); t("  ... and says it once, not twice", not any("I passed that on" in x for x in texts()) and N(b)[-1]["text"] == "the bridge is too dark", texts()[-3:]); wait(lambda: st(b) == "approval"); n = len(N(b))
    o = one("Shot 2 of the bridge is slow", "note", video=b, agent="Script writer", text="Make shot 2 more dynamic and shorter"); t("a note put better than he said it is refused", o[0] and len(N(b)) == n, o)
    o = one("Shot 1 of the bridge is too loud this time", "note", video=b, agent="Script writer", text="too loud this time", reach="always", reach_words="this time"); t("a wider reach without his words is refused", o[0] and len(N(b)) == n and not rules(), o)
    o = one("Shot 1 of the bridge is too loud this time", "note", video=b, agent="Script writer", text="too loud this time", reach="always", reach_words="in every video"); t("  ... also with words he did not write", o[0] and len(N(b)) == n and not rules(), o)
    o = one("Shot 1 of the bridge is too long", "note", video=b, agent="Script writer", text="Shot 1 of the bridge is too long", reason="people leave there"); t("a reason he did not give is refused", o[0] and len(N(b)) == n, o)
    o = one("In every video the first line of the script names the number, because people stay longer. Bridge too.", "note", video=b, agent="Script writer", text="the first line of the script names the number", reach="always", reach_words="In every video", reason="people stay longer"); t("his own words reach further, with his reason", not o[0] and N(b)[-1]["reach"] == "always" and rules() and rules()[-1]["reach"] == "always" and rules()[-1]["reason"] == "people stay longer.", (o, rules()))
    wait(lambda: st(b) == "approval"); c = new("Green Tower"); n = (len(N(b)), len(N(c))); o = one("Make it shorter", "note", video=b, agent="Script writer", text="Make it shorter"); t("two videos could be meant: nothing is sent", o[0] and "did not say which video" in o[1] and (len(N(b)), len(N(c))) == n, o)
    says("Make it shorter", ["ask", {"question": "Which video?", "choices": ["Broken Bridge", "Green Tower"]}]); o = one("Green Tower", "note", video=c, agent="Script writer", text="Make it shorter"); t("  ... after its question the first words go to the one he named", not o[0] and N(c)[-1]["text"] == "Make it shorter" and len(N(b)) == n[0], o)
    wait(lambda: st(c) == "approval"); o = one("A calmer start", "note", video=c, agent="Script writer", text="A calmer start", video_=c); t("written while he looks at a video: that one is meant", not o[0] and N(c)[-1]["text"] == "A calmer start" and lines()[-3 if lines()[-1]["text"] == "Fine." else -2].get("video") == c, (o, lines()[-3:]))
    # ---------- start, stop, go on, files ----------
    f = os.path.join(T, "round 5.mp4"); open(f, "wb").write(b"x" * 2000); have = {x["id"] for x in app.lead.look()}
    o = one("What is going on?", "new_video", project="Count Shorts", his_words="What is going on?"); t("nothing is started that he did not ask for", o[0] and {x["id"] for x in app.lead.look()} == have, o)
    o = one("Start a new video called Blue Whale", "new_video", project="Count Shorts", title="Blue Whale", his_words="Start a new video called Blue Whale"); t("the project was not said: it has to ask", o[0] and "which project" in o[1] and {x["id"] for x in app.lead.look()} == have, o)
    o = one("Start a new video in count shorts called Blue Whale, about how heavy it is", "new_video", project="Count Shorts", title="Blue Whale", words="how heavy it is", files=["round 5.mp4"], run=True, his_words="Start a new video in count shorts", file=f); d = next((x["id"] for x in app.lead.look() if x["id"] not in have), ""); t("a new video with its name, his words and his file, and it runs", not o[0] and d == "blue_whale" and run(d).load_content("idea", 1)["text"] == "how heavy it is" and run(d).d["materials"][0]["name"] == "round 5.mp4" and run(d).R["clip"]["state"] == "ready" and wait(lambda: st(d) == "approval"), o)
    t("  ... what is open on the PC stays open", app.show is None); o = one("Stop the whale", "stop_video", video=d, his_words="Stop the whale"); t("stop", not o[0] and run(d).status() == "stopped" and '"Blue Whale" stopped. You stopped it.' in texts(), o)
    o = one("Is the whale good?", "run_video", video=d, his_words="Is the whale good?"); t("it does not go on by itself", o[0] and run(d).status() == "stopped", o); o = one("Go on with the whale", "run_video", video=d, his_words="Go on with the whale"); t("go on", not o[0] and run(d).r["state"] == "running" and "Nothing is made yet" in o[1], o)
    e = app.phone.act("new_video", {"project": "talk_cut", "title": "First Talk"}, {"id": "x"})["video"]; o = one("The talk of First Talk is about bees", "attach", video=e, words="about bees"); t("his words for what a video needs", not o[0] and run(e).load_content("talk", 1)["text"] == "about bees", o); o = one("Here is a file for First Talk", "attach", video=e, files=["other.mp4"]); t("a file he did not send is refused", o[0] and "sent no file" in o[1], o)
    # ---------- a run that breaks ----------
    app.phone.act("approve", {"id": item(b, "approve")}, {"id": "x"}); t("a run that stops comes by itself, with its reason", wait(lambda: any(x.startswith("Filmer stopped: The PC went to sleep") for x in texts()), 40), texts()); k = item(b, "permission")
    o = one("What stopped?", "settle", item=k, do="answer", choice="Go on", his_words="What stopped?"); t("it does not try again by its own judgement", o[0] and run(b).S["filmer.0"]["state"] == "failed", o); n = sum(z["ask"] == {"kind": "go_on", "agent": "filmer"} for z in run(b).r["says"]); o = one("Let the filmer of the bridge go on", "settle", item=k, do="answer", choice="Go on", his_words="Let the filmer of the bridge go on"); t("his go on: it tries again", not o[0] and wait(lambda: sum(z["ask"] == {"kind": "go_on", "agent": "filmer"} for z in run(b).r["says"]) == n + 1, 30), o)
    y = new("Odd Tower"); app.phone.act("approve", {"id": item(y, "approve")}, {"id": "x"}); wait(lambda: item(y, "permission"), 40); app.lead.chat.say("error", "Claude Code stopped. Traceback (most recent call last): KeyError: 'x8'"); app.lead.chat.say("error", "TypeError: 'x9' in C:/a/b.py"); W = texts(); O = [one("What is going on?", "overview")[1], one("How is the odd tower?", "overview", video=y)[1]]
    t("a program's own error never stands in the talk: one plain sentence instead", any(x == "Filmer stopped: The app does not know the reason." for x in W) and "Claude ended in the middle of the work." in W and "Lead stopped. Write again." in W and not any(LD.RAW.search(x) or "x7" in x or "x8" in x for x in W), W[-8:]); t("  ... nor in what it reads about the videos", not any("KeyError" in x or "x7" in x for x in O), O); t("  ... the raw words stay in the run, for the log and for Activity", "KeyError" in run(y).S["filmer.0"]["error"])
    was_ = app.lead.do_overview; app.lead.do_overview = lambda a: {}["x7"]; o = one("What is going on?", "overview"); app.lead.do_overview = was_; t("  ... nor what one of its own tools breaks with", o[0] and "x7" not in o[1] and "plain sentence" in o[1], o); app.flows.post("video/stop", {"video": f"projects/{y}"})
    # ---------- what it sees ----------
    o = one("What is going on?", "overview")[1]; t("overview: every video, its state, what waits", all(x in o for x in ('"Red Boats" in Count Shorts: finished', '"Green Tower"', "The script waits for your approval", "Projects: Count Shorts, Talk Cut")), o); o = one("Read me the script of the tower", "overview", video=c, read="The script")[1]; t("  ... the text of a thing", o.startswith("The script, version ") and "(stand-in) The script, note" in o, o); o = one("How is the tower?", "overview", video=c)[1]; t("  ... one video with its agents", "agent Script writer" in o and "The script (version" in o, o)
    run(c).approve("script"); B = app.lead.block(app.lead.look(), ""); t("its picture is fresh: what changed behind its back is in the next message", f'video {c}: "Green Tower" in Count Shorts: waits' not in B and item(c, "approve") == "", B)
    app.ears.append(__import__("queue").Queue()); o = one("Open the tower on the PC", "open_video", video=c); t("open a video: the window hears it", not o[0] and any(z == {"type": "lead_open", "video": f"projects/{c}"} for z in EV), o); app.ears.clear(); o = one("Open the tower", "open_video", video=c); t("  ... no window is open: it says so", o[0], o)
    old = one("hello", "edit", calls=[])[1]; t("it has no hand on a video, a skill or a file", "no tool" in old and all(n not in dir(app.lead) for n in ("do_edit", "do_skill_ops", "do_export")), old); t("its tools belong to it alone", app.tool("settle", {}, "").get("isError") and app.tool("settle", {}, "FlowSkill " + json.dumps(["Count Shorts", "main", None])).get("isError"))
    import subprocess; L = json.loads(subprocess.run([sys.executable, os.path.join(APP, "engine", "tools.py")], input='{"id":1,"method":"tools/list"}\n', capture_output=True, text=True, encoding="utf-8", env={**os.environ, "EDITOR_WHO": "Lead"}).stdout)["result"]["tools"]; t("the server editor gives it exactly these tools", sorted(x["name"] for x in L) == sorted(n[3:] for n in dir(LD.Lead) if n.startswith("do_")), [x["name"] for x in L]); L = json.loads(subprocess.run([sys.executable, os.path.join(APP, "engine", "tools.py")], input='{"id":1,"method":"tools/list"}\n', capture_output=True, text=True, encoding="utf-8", env={k: v for k, v in os.environ.items() if k not in ("EDITOR_WHO", "EDITOR_TOOLS")}).stdout)["result"]["tools"]; t("  ... and the video's chat has none of them", not {x["name"] for x in L} & {"settle", "note", "new_video"})
    P = LD.PROMPT; t("the contract in its instructions: his latest message, this video, passed on is not done", all(x in P for x in ("ONLY when his latest message says so", "reaches: this video", 'never "done"', "`ask` once")))
    # ---------- the name, the routes, a restart ----------
    def call(path, body=None):
        q = urllib.request.Request(app.address + path, None if body is None else json.dumps(body).encode(), {"X-Key": app.key, "Content-Type": "application/json"})
        with urllib.request.urlopen(q, timeout=30) as a: return json.loads(a.read() or b"null")
    call("/phone", {"do": "lead", "name": " Mai "}); t("the name setting", call("/lead")["name"] == "Mai" and "You are Mai" in app.lead.chat.about() and app.choices()["phone_door"]["lead"] == "Mai" and wait(lambda: any(e["type"] == "lead" and e["name"] == "Mai" for e in EV)))
    call("/settings", {"lead_model": "opus"}); t("the model setting: Sonnet, or Opus", app.lead.chat.want() == ("Mai", "opus")); call("/settings", {"lead_model": "haiku"}); t("  ... and no other", app.lead.chat.want()[1] == "opus"); answers([{"when": "", "text": "Good evening."}]); t("the page's routes: say, and the state with busy", call("/lead", {"do": "say", "text": "Good evening, Mai"}) == {"ok": True} and wait(lambda: texts()[-1] == "Good evening.") and call("/lead")["busy"] is False)
    was = app.lead.state(); app.flows.end(); app = fresh(p); now = app.lead.state(); K = lambda s: [(l["who"], l["text"]) for l in s["lines"] if "stopped" not in l["text"] and "wait" not in l["text"]]; t("the talk and the name survive a restart", K(now)[-12:] == K(was)[-12:] and now["name"] == "Mai" and len(now["lines"]) > 20, (K(was)[-4:], K(now)[-4:])); app.lead.heard({"type": "flow_skill"}); shutil.rmtree(os.path.join(AP.places.PROJECTS, a), ignore_errors=True); t("a video that is gone takes its lines along", wait(lambda: not any("Red Boats\" is" in x for x in texts())), texts())
except Exception:
    import traceback; traceback.print_exc(); bad += 1
finally:
    try: app.flows.end(); app.lead.close()
    except Exception as e: print(repr(e))
    main and main.shutdown(); time.sleep(0.5)
    for n in MADE: away(os.path.join(AP.places.PROJECTS, n))
    away(T)
print(f"{ok} passed, {bad} failed"); sys.stdout.flush(); os._exit(1 if bad else 0)
