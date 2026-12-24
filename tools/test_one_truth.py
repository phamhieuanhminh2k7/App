# Free check: how a video stands is ONE truth (engine/standing.py). One stand-in run is driven through every state, and at each point every place that
# shows it is asked: the projects' list, the video page, the event the pages follow, the bar's number, Notifications, Activity, Search, Recent, the phone and its tab, the
# assistant, and the file of the run read cold. They have to agree on the state, on how much waits, and on whether Stop is offered. No model, nothing paid.
#   python tools/test_one_truth.py [port]
import os, re, sys, json, time, copy, shutil, tempfile, threading, http.client, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8940
T = tempfile.mkdtemp(prefix="test_truth_"); STATE = os.path.join(T, "state"); note = os.path.join(STATE, "app.json"); os.makedirs(STATE); os.makedirs(os.path.join(T, "work"))
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=note, PHONE_BIND="127.0.0.1", HEAVY_LOCK=os.path.join(T, "heavy.lock"), LEARN_WAIT="600"); os.environ.pop("FLOW_STAND_IN_WAIT", None)
json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8"))
SCRIPT = "=== script ===\n# The count\n\n" + "\n\n".join(f"## Shot {k}\nThe line of shot {k}." for k in range(1, 5))
A_ = {"writer.0": SCRIPT, "side.0": "=== extras ===\nextras", "filmer.0": ["=== question for the owner: button ===\nHow big is the button?\n- Fill the frame\n- Keep it far", "=== shots ===\nThe shots."], "crew.0": "=== pieces ===\nThe pieces.", "judge.0": {"fail": "The PC went to sleep."}}
json.dump(A_, open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8"))
sys.path[:0] = [os.path.join(APP, "engine"), HERE]
import app as AP, flow_skill as FS, phone_app as PA, standing
AP.Info.ask = lambda self: None
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name)
    else: bad += 1; print("FAIL", name, ascii(more)[:1500])
def wait(cond, s=30):
    t0 = time.time()
    while not cond() and time.time() - t0 < s: time.sleep(0.05)
    return bool(cond())
def get(path): c = http.client.HTTPConnection("127.0.0.1", app.port, timeout=60); c.request("GET", urllib.parse.quote(path, safe="/?=&:%"), headers={"X-Key": app.key}); a = c.getresponse(); b = a.read(); c.close(); return json.loads(b)
def post(what, **a): app.flows.post(f"video/{what}", {"video": f"projects/{V}", **a})
phone = lambda what, **a: app.phone.act(what, a, {"id": "phone"}); slow = lambda s: os.environ.update(FLOW_STAND_IN_WAIT=str(s)) if s else os.environ.pop("FLOW_STAND_IN_WAIT", None)
box = lambda kind: [x for x in app.phone.state()["inbox"] if x["video"] == V and x["open"] and x["kind"] == kind]
def places():
    """what each place says of the video: {place: (state, how much waits, may he stop it)}; None where a place does not say it"""
    n, r = f"projects/{V}", app.flows.run(f"projects/{V}"); S = app.phone.state(); v = next(v for v in S["videos"] if v["id"] == V); back = {b: a for a, b in PA.STATES.items()}; D = get("/desk/notifications"); mine = lambda L: [x for x in L if x["video"] == V]
    L = next(v for s in get("/flow/skills")["skills"] for v in s["videos"] if v["name"] == n); P = get(f"/flow/video?name={n}")["run"]["now"]; B = next(x for x in app.lead.look() if x["id"] == V); r.tell(True); E = next(e["run"]["now"] for e in reversed(EV) if e["type"] == "flow" and e["video"] == n)
    talk = app.lead.state()["now"]; m = re.search(r"(\d+) things? waits? for you", talk); W = {w.lower(): k for k, w in standing.WORDS.items()} | {"waits for him": "waits"}; block = app.lead.block([B], ""); said = re.search(r': "[^"]*" in [^:]*: ([^;\n\]]+)', block)[1]; listed = block.split("Waits for him:\n")[1].split("He said")[0].count("- item ")
    out = {"projects": (L["state"], L["waits"], None), "video page": (P["state"], len(P["waits"]), P["can_stop"]), "event": (E["state"], len(E["waits"]), E["can_stop"]), "Notifications": (D["videos"][V]["state"], sum(x["counts"] for x in mine(D["items"])), None), "the bar": (None, D["waits"], None),
           "phone": (back.get(v["state"], v["state"]), sum(x["counts"] for x in mine(S["inbox"])), v["can_stop"]), "the assistant": (B["state"], int(m[1]) if m else 0, B["can_stop"]), "what it tells its model": (W[said], listed, None), "Search": (next(x["state"] for x in get("/desk/search?q=truth")["items"] if x["kind"] == "video"), None, None), "Recent": (next(x["state"] for x in get("/desk/recent")["items"] if x["video"] == V), None, None),
           "the engine": (r.status(), None, r.r["state"] == "running" or r.at_work())}
    if not r.at_work(): out["its file, read cold"] = (standing.state(json.load(open(r.file(), encoding="utf-8")).get("run"), False), None, standing.can_stop(json.load(open(r.file(), encoding="utf-8")).get("run"), False))
    return out, {"at work": {S["pc"]["working"] == 1, v["at_work"], P["at_work"], B["at_work"], r.at_work(), "at work" in talk and "Nothing" not in talk}}
def agree(name, state, waits, stop):
    """asked again for a moment: between two questions the run itself may have moved"""
    for _ in range(12):
        P, more = places(); wrong = {k: x for k, x in P.items() if any(a is not None and a != b for a, b in zip(x, (state, waits, stop)))}
        if not wrong and len(more["at work"]) == 1: break
        time.sleep(0.15)
    t(f"{name}: {len(P)} places say \"{standing.WORDS[state]}\", {waits} waiting, Stop {'offered' if stop else 'not offered'}", not wrong and len(more["at work"]) == 1, (wrong, more))
    acts = get(f"/desk/activity?video={V}")["items"]; due = {x["kind"] for x in acts if x["what_to_do"]}; last = {"stopped": "stopped", "parked": "parked", "failed": "failed"}.get(state)
    t("  ... and Activity offers what fits", (last in due) if last else not due & {"stopped", "parked"}, due)
main = None; EV = []; slow(0)
try:
    for p in range(PORT, PORT + 20):
        try: main = AP.Server(("127.0.0.1", p), AP.Answer); break
        except OSError: continue
    assert AP.places.PROJECTS.startswith(T); app = AP.Answer.app = AP.App(p); tell = app.tell; app.tell = lambda o: (EV.append(copy.deepcopy(o)), tell(o))[1]; threading.Thread(target=main.serve_forever, daemon=True).start()
    one = lambda i, name, reads, gives, x, **k: {"id": i, "name": name, "model": "sonnet", "reads": reads, "steps": [{"works": ["work"], "gives": gives}], "x": x, **k}
    FS.new("Truth", {"resources": [{"id": "idea", "name": "Idea", "type": "variable"}, {"id": "script", "name": "The script", "gate": True}, {"id": "extras", "name": "Extras"}, {"id": "shots", "name": "Shots"}, {"id": "pieces", "name": "Pieces"}, {"id": "review", "name": "Review", "kind": "list"}],
        "agents": [one("writer", "Script writer", ["idea"], ["script"], 0), one("side", "Side things", ["idea"], ["extras"], 10), one("filmer", "Filmer", ["script"], ["shots"], 300), one("crew", "Cutters", ["shots"], ["pieces"], 600, kind="crew", crew={"rule": "One subagent per shot.", "size": "1 per shot"}), one("judge", "Judge", ["pieces"], ["review"], 900)]})
    V = phone("new_video", project="truth", title="truth in one place")["video"]; r = app.flows.run(f"projects/{V}")
    agree("new, one thing missing", "new", 1, False); post("give", resource="idea", material={"text": "How many?"}); agree("new, nothing missing", "new", 0, False)
    slow(6); post("run"); wait(r.at_work); agree("working", "working", 0, True); slow(0)
    t("(the script waits)", wait(lambda: r.R["script"]["state"] == "approval", 40)); wait(lambda: not r.at_work()); agree("waits for his approval", "waits", 1, True)
    slow(6); post("again", agent="side"); wait(r.at_work); agree("waits for his approval while another agent spends", "waits", 1, True); slow(0); wait(lambda: not r.at_work())
    x = box("approve")[0]; phone("not_yet", id=x["id"]); agree("he said \"Not yet\"", "waits", 0, True); t("  ... and he can still approve", box("approve")[0]["id"] == x["id"])
    phone("approve", id=x["id"]); t("(the question)", wait(lambda: box("question"))); wait(lambda: not r.at_work()); agree("an agent asks him", "waits", 1, True)
    slow(4); phone("answer", id=box("question")[0]["id"], choice="Keep it far"); t("(the crew at work)", wait(lambda: r.S["crew.0"]["state"] == "working", 40)); agree("a crew in the middle of its pieces", "working", 0, True)
    phone("stop", video=V); wait(lambda: not r.at_work()); agree("stopped by him", "stopped", 0, False); slow(0)
    phone("run", video=V); t("(the judge breaks)", wait(lambda: r.S["judge.0"]["state"] == "failed", 60)); agree("an agent stopped by a problem", "failed", 1, True)
    phone("answer", id=box("permission")[0]["id"], choice=standing.REST); wait(lambda: r.r["state"] == "parked"); agree("the whole video rests", "parked", 1 if box("permission") else 0, False)
    r.maker.spec["judge.0"] = "=== review ===\nfine"; phone("run", video=V); t("(finished)", wait(lambda: r.r["state"] == "finished", 40)); agree("finished", "finished", 0, False)
    slow(6); post("note", on="extras", text="Shorter.", reach="video"); wait(r.at_work); post("park", text="tomorrow"); agree("it rests, but an agent still ends its work: that can be stopped", "parked", 0, True); phone("stop", video=V); wait(lambda: not r.at_work()); agree("  ... and is stopped", "parked", 0, False); slow(0)
    d = json.loads(json.dumps(r.d["run"])); d["state"] = "running"; d["parked"] = None; d["steps"]["judge.0"]["state"] = "working"; t("a run that the app's end cut off, read cold: stopped, nothing to stop", standing.state(d, False) == "stopped" and not standing.can_stop(d, False) and not standing.at_work(d, False))
    d["steps"]["judge.0"]["state"] = "waits"; d["hold"] = {"why": "video"}; t("  ... one at its ceiling waits for him, also before anybody opened it", standing.state(d, False) == "waits")
    src = {f: open(os.path.join(APP, *f.split("/")), encoding="utf-8").read() for f in ("engine/desk.py", "engine/lead.py", "engine/phone_app.py", "engine/flow_app.py")}
    t("no place has a rule of its own any more", not [f for f, s in src.items() if ".status()" in s or "def state_of" in s], [f for f, s in src.items() if ".status()" in s])
except Exception as e: import traceback; traceback.print_exc(); bad += 1; print("FAIL", "the check broke off:", repr(e))
finally:
    main and app.phone.close(); main and app.flows.end(); main and app.shut(); main and main.shutdown(); time.sleep(0.5)
    for _ in range(20):
        shutil.rmtree(T, ignore_errors=True)
        if not os.path.exists(T): break
        time.sleep(0.5)
print(f"{ok} passed, {bad} failed"); sys.stdout.flush(); os._exit(1 if bad else 0)
