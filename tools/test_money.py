# Free check: what the app itself charges is said in credits, and "$3 billion" in a script, a question, a rule or an agent's words stays as it was written,
# on the desktop's routes, the phone's door, the events to the window and the assistant's tools. Stand-in agents, a folder of its own; no model, nothing paid, no sound.
#   python tools/test_money.py [port]
import os, re, sys, json, time, shutil, tempfile, threading, queue, http.client, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8860
T = tempfile.mkdtemp(prefix="test_money_"); note = os.path.join(T, "state", "app.json"); os.makedirs(os.path.dirname(note)); os.makedirs(os.path.join(T, "work"))
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=note, PHONE_BIND="127.0.0.1", HEAVY_LOCK=os.path.join(T, "heavy.lock"), LEARN_WAIT="600"); os.environ.pop("FLOW_STAND_IN_WAIT", None); os.environ.pop("LEAD_REAL", None)
json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8"))
SUMS = ("$3 billion", "$5", "5 dollars", "$1,200.50"); SAID = "It cost $3 billion, then $5, then 5 dollars, then $1,200.50."; ASKED = "Is it $3 billion, $5, 5 dollars or $1,200.50?"
ANSWERS = {"writer.0": f"=== script ===\n# The deal\n\n## Shot 1\n{SAID}", "filmer.0": [f"=== question for the owner: sum ===\n{ASKED}\n- Write $5\n- Write 5 dollars", f"=== shots ===\n{SAID}"], "judge.0": "=== review ===\nfine"}
def answers(lead=()): open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8").write(json.dumps({**ANSWERS, "_lead": list(lead)}))
answers(); sys.path[:0] = [os.path.join(APP, "engine"), HERE]
import app as AP, flow_skill as FS, diary, crew, credits as C
AP.Info.ask = lambda self: None                                               # the check asks Claude Code nothing
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name)
    else: bad += 1; print("FAIL", name, ascii(more)[:900])
def kept(name, o):
    """every sum stands in it as it was written, and nothing was made credits of it"""
    s = o if isinstance(o, str) else json.dumps(o, ensure_ascii=False); lost = [x for x in SUMS if x not in s]; turned = re.findall(r"3,000 credits|5,000 credits|1,200,500 credits", s); t(name, not lost and not turned, (lost, turned, s[:500]))
def wait(cond, s=20):
    t0 = time.time()
    while not cond() and time.time() - t0 < s: time.sleep(0.05)
    return bool(cond())
def ask(how, path, body=None, port=None, **head):
    c = http.client.HTTPConnection("127.0.0.1", port or app.port, timeout=60); c.request(how, urllib.parse.quote(path, safe="/?=&:%"), None if body is None else json.dumps(body).encode(), {"Content-Type": "application/json", **{k.replace("_", "-"): v for k, v in head.items()}}); a = c.getresponse(); b = a.read(); c.close()
    try: return a.status, json.loads(b)
    except ValueError: return a.status, b.decode("utf-8", "replace")
pc = lambda how, path, body=None: ask(how, path, body, X_Key=app.key)
main = app = None
try:
    for p in range(PORT, PORT + 20):
        try: main = AP.Server(("127.0.0.1", p), AP.Answer); break
        except OSError: continue
    assert AP.places.PROJECTS.startswith(T) and diary.LOGS.startswith(T); app = AP.Answer.app = AP.App(p); threading.Thread(target=main.serve_forever, daemon=True).start(); ear = queue.Queue(); app.ears.append(ear)
    FS.new("Money Shorts", {"resources": [{"id": "idea", "name": "Idea", "type": "variable"}, {"id": "script", "name": "The script", "gate": True}, {"id": "shots", "name": "Shots"}, {"id": "review", "name": "Review", "kind": "list"}],
        "agents": [{"id": "writer", "name": "Script writer", "model": "opus", "reads": ["idea"], "steps": [{"works": ["write"], "gives": ["script"]}], "instructions": SAID}, {"id": "filmer", "name": "Filmer", "model": "sonnet", "reads": ["script"], "steps": [{"works": ["film"], "gives": ["shots"]}]}, {"id": "judge", "name": "Judge", "model": "sonnet", "reads": ["shots"], "steps": [{"works": ["judge"], "gives": ["review"]}]}]})
    v = app.flows.new_video({"skill": "Money Shorts", "title": "The deal"}, show=False)["video"]; i = v.split("/")[1]; r = app.flows.run(v); r.give("idea", {"text": SAID}); r.start(); wait(lambda: r.R["script"]["state"] == "approval")
    # ---------- his material, on every way out ----------
    kept("a script on the desktop's page", pc("GET", f"/flow/video/resource?name={v}&id=script")[1])
    r.approve("script"); t("the filmer asks", wait(lambda: any(q["state"] == "open" for q in r.r["questions"])))
    N = pc("GET", "/desk/notifications")[1]; q = next(x for x in N["items"] if x["kind"] == "question" and x["open"]); kept("a notification, with its choices", q)
    c, a = pc("POST", "/phone", {"do": "on"}); c, a = ask("POST", "/phone/do/pair", {"code": a["phone"]["code"]}, port=app.phone.port); tok = a.get("token") if isinstance(a, dict) else ""; t("a phone is paired", c == 200 and tok, (c, a))
    S = ask("GET", "/phone/state", port=app.phone.port, X_Phone=tok)[1]; kept("the same item on the phone", next(x for x in S["inbox"] if x["id"] == q["id"])); t("  ... in the same words as on the desktop", next(x for x in S["inbox"] if x["id"] == q["id"])["text"] == q["text"])
    kept("the script through the phone's door", ask("GET", f"/phone/resource?video={i}&id=script", port=app.phone.port, X_Phone=tok)[1])
    def lead(name, **a):
        answers([{"when": "", "calls": [[name, a]], "text": SAID}]); app.lead.say("How is the deal?"); wait(lambda: not app.lead.at_work() and app.lead.chat.log[-1]["kind"] != "you"); return app.lead.did[-1]["content"][0]["text"]
    kept("the assistant reads the script", lead("overview", video=i, read="The script")); kept("the assistant reads what waits", lead("overview", video=i)); kept("its own words in the talk", app.lead.state()["lines"][-1]["text"]); kept("  ... on the phone", ask("GET", "/phone/state", port=app.phone.port, X_Phone=tok)[1]["lead"]["lines"][-1]["text"])
    app.phone.act("answer", {"id": q["id"], "choice": "Write $5"}, {"id": "x"}); wait(lambda: r.r["state"] == "finished"); L = pc("GET", f"/desk/activity?video={i}")[1]["items"]; t("his answer in Activity", any("Write $5" in x["text"] and "credits" not in x["text"] for x in L), [x["text"] for x in L])
    kept("an agent's instructions in the builder", pc("GET", "/flow/skill?name=Money Shorts")[1])
    app.flows.edit(r, [{"do": "style", "name": "plain", "font": "Arial Bold", "size": 80, "color": [255, 255, 255]}, {"do": "add", "to": "over_frame", "kind": "text", "id": "word", "style": "plain", "text": SAID, "start": 0, "end": 1, "place": {"x": 540, "y": 900}}], "you"); app.open(os.path.join(AP.places.PROJECTS, i, "project.json"))
    o = app.tool("edit", {"calls": [{"do": "show", "what": "word"}]}); kept("what the tool edit answers an agent", o["content"][0]["text"])
    while not ear.empty(): ear.get()
    app.tell({"type": "a line", "text": SAID}); kept("an event to the window", ear.get(timeout=5))
    # ---------- what the app charges ----------
    w = pc("GET", "/desk/usage")[1]; t("Usage: numbers in credits, no dollar", isinstance(w["credits"], (int, float)) and "$" not in json.dumps(w), w)
    diary.note("crew", video=v, run="r1", flow="task", task=SAID); diary.note("crew job", video=v, run="r1", job="Look", model="sonnet", worth=0.3)
    D = pc("GET", f"/day/{diary.days()[0]}")[1]; e = next((x for x in D if x["kind"] == "crew"), {}); t("the day's page: a job's cost of $0.30 is said as 300 credits", e.get("steps") == ["Look (sonnet): 300 credits"], e or D); kept("  ... and the task he wrote there stays", e.get("text", ""))
    t("a cost as words: 0.3 dollars, 0.0123 dollars", (C.show(C.credits(0.3)), C.show(C.credits(0.0002))) == ("300 credits", "0.2 credits"))
    class Dear(crew.Run):
        def __init__(self): self.state, self.steps, self.parts, self.jobs = "run", [], [], [{"worth": crew.ROOM + 1}]
    try: Dear()._go(); why = ""
    except RuntimeError as x: why = str(x)
    t("a crew that cost too much: the sum in credits", why == "it has cost more than 8,000 credits, so it was stopped", why)
except Exception as e: import traceback; traceback.print_exc(); bad += 1; print("FAIL", "the check broke off:", repr(e))
finally:
    if app: app.phone.close(); app.flows.end(); app.lead.close(); app.shut()
    main and main.shutdown(); time.sleep(0.5)
    for _ in range(20):
        shutil.rmtree(T, ignore_errors=True)
        if not os.path.exists(T): break
        time.sleep(0.25)
print(f"{ok} passed, {bad} failed"); sys.stdout.flush(); os._exit(1 if bad else 0)
