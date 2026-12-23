# Free checks of the phone door (engine/phone_app.py): the real app and its real door inside this process, on this PC only, with stand-in agents.
# No model, nothing paid, no sound: the one small video that is made here is silent pictures. Its own skills folder, ports and notes; the videos
# it makes in projects\ are deleted at the end.
#   python tools/test_phone.py [port]
import os, re, sys, json, time, shutil, socket, tempfile, threading, subprocess, http.client, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); os.makedirs(os.path.join(APP, "cache"), exist_ok=True); PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8860
T = tempfile.mkdtemp(prefix="test_phone_", dir=os.path.join(APP, "cache")); note = os.path.join(T, "state", "app.json"); os.makedirs(os.path.dirname(note)); os.makedirs(os.path.join(T, "work"))
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=note, PHONE_BIND="127.0.0.1", HEAVY_LOCK=os.path.join(T, "heavy.lock"), LEARN_WAIT="600"); os.environ.pop("FLOW_STAND_IN_WAIT", None)
json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8"))
SCRIPT = "=== script ===\n# The count\n\n## Shot 1\nThe line of shot 1.\n\n## Shot 2\nThe line of shot 2."
json.dump({"writer.0": SCRIPT + "\n=== question for the owner: opening ===\nWhich opening?\n- The number first\n- The fall first\nMy guess: The number first", "writer.0:note": "=== script: change ===\n<<<<\nThe line of shot 2.\n====\nShorter.\n>>>>",
    "filmer.0": ["=== question for the owner: button ===\nHow big is the button?\n- Fill the frame\n- Keep it far", "=== shots ===\nThe shots."], "judge.0": "=== review ===\nfine", "Broken/filmer.0": {"fail": "The PC went to sleep."}, "Broken/writer.0": SCRIPT, "Taught/writer.0": SCRIPT}, open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8"))
sys.path[:0] = [os.path.join(APP, "engine"), HERE]
import app as AP, flow_skill as FS, phone_app as PA
AP.Info.ask = lambda self: None                                               # the check asks Claude Code nothing
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name)
    else: bad += 1; print("FAIL", name, str(more)[:600])
def away(d):
    """deletes a folder of the check; OneDrive marks folders read-only while it looks at them"""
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
TOKEN = ""
def ask(how, path, body=None, token=None, port=None, **head):
    """-> (code, answer, headers)"""
    raw = isinstance(body, bytes); c = http.client.HTTPConnection("127.0.0.1", port or door.port, timeout=60); h = {"Content-Type": "application/octet-stream" if raw else "application/json", **({"X-Phone": TOKEN if token is None else token} if (TOKEN if token is None else token) else {}), **{k.replace("_", "-"): v for k, v in head.items()}}
    c.request(how, path, body if raw or body is None else json.dumps(body).encode(), h); a = c.getresponse(); b = a.read(); H = {k.lower(): v for k, v in a.getheaders()}; c.close()
    if H.get("content-type", "").startswith("application/json"): b = json.loads(b)
    elif H.get("content-type", "").startswith("text/"): b = b.decode("utf-8")
    return a.status, b, H
do = lambda what, token=None, **a: ask("POST", f"/phone/do/{what}", a, token)
state = lambda: ask("GET", "/phone/state")[1]
vid = lambda i: next(v for v in state()["videos"] if v["id"] == i); agent = lambda i, a: next(x for x in vid(i)["agents"] if x["id"] == a); box = lambda i, kind=None, open=True: [x for x in state()["inbox"] if x["video"] == i and x["open"] == open and kind in (None, x["kind"])]
MADE = []
def new(title, project="phone_shorts"):
    c, a, _ = do("new_video", project=project, title=title); MADE.append(a["video"]); return a["video"]
main = door = None
try:
    # ---------- the app, and the door that is shut ----------
    for p in range(PORT, PORT + 20):
        try: main = AP.Server(("127.0.0.1", p), AP.Answer); break
        except OSError: continue
    app = AP.Answer.app = AP.App(p); threading.Thread(target=main.serve_forever, daemon=True).start(); door = app.phone
    FS.new("Phone Shorts", {"resources": [{"id": "idea", "name": "Idea", "type": "variable"}, {"id": "clip", "name": "The recording", "type": "variable", "kind": "video"}, {"id": "script", "name": "The script", "gate": True}, {"id": "shots", "name": "Shots"}, {"id": "review", "name": "Review", "kind": "list"}],
        "agents": [{"id": "writer", "name": "Script writer", "model": "opus", "reads": ["idea"], "steps": [{"works": ["write"], "gives": ["script"]}], "x": 0}, {"id": "filmer", "name": "Filmer", "model": "sonnet", "reads": ["script", "clip"], "steps": [{"works": ["film"], "gives": ["shots"]}], "x": 300}, {"id": "judge", "name": "Judge", "model": "sonnet", "reads": ["shots"], "steps": [{"works": ["judge"], "gives": ["review"]}], "x": 600}]})
    hand = lambda **a: ask("POST", "/phone", a, "", app.port, X_Key=app.key)
    app.phone.wake(); t("the door is shut until he opens it", not door.server and app.choices()["phone_door"]["on"] is False and door.address() == "")
    t("only the app's own window can open it", ask("POST", "/phone", {"do": "on"}, "", app.port)[0] == 403 and not door.server)
    c, a, _ = hand(do="on"); V = a["phone"]; t("opened in the settings: an address on the port after the app's, and a code of six digits", c == 200 and V["on"] and V["address"] == f"http://127.0.0.1:{door.port}" and door.port > app.port and re.fullmatch(r"\d{6}", V["code"]) and 590 < V["until"] - time.time() <= 600, a)
    t("the app's own server still answers nobody without its key", ask("GET", "/videos", token="", port=app.port)[0] == 403 and ask("GET", "/phone/state", token="", port=app.port)[0] == 403)
    # ---------- pairing ----------
    t("no token: 401, whatever is asked", all(ask(h, p, b, "")[0] == 401 for h, p, b in (("GET", "/phone/state", None), ("POST", "/phone/do/run", {"video": "x"}), ("POST", "/phone/do/signin", {}), ("POST", "/phone/do/unpair", {}), ("GET", "/phone/resource?video=x&id=y", None), ("GET", "/phone/preview?video=x", None), ("POST", "/phone/upload/start", {}), ("PUT", "/phone/upload/x?at=0", b"abc"), ("GET", "/phone/upload/x", None))))
    t("a wrong token too", ask("GET", "/phone/state", token="nonsense")[0] == 401 and ask("GET", "/phone/preview?video=x&t=nonsense", token="")[0] == 401)
    wrong = lambda: f"{(int(door.code['code']) + 1) % 10 ** 6:06d}"; t0 = time.time(); c, a, _ = do("pair", "", code=wrong()); t("a wrong code is refused in plain words", c == 403 and a == "That code is not right.", (c, a))
    c1 = door.code["code"]; end = door.code["until"]; L = [do("pair", "", code=wrong()) for _ in range(4)]; t("after five wrong tries there is another code, with no more time, and the tries went slowly", door.code["code"] != c1 and door.code["until"] == end and time.time() - t0 > 4 and "new one" in L[-1][1], L)
    door.code["until"] = time.time() - 1; c, a, _ = do("pair", "", code=door.code["code"]) if door.code else (403, "", 0); t("a code that is too old is refused", c == 403, a); wait(lambda: door.code is None, 5); t("  ... and goes from the settings page", door.view()["code"] == "")
    hand(do="code"); code = door.code["code"]; c, a, _ = ask("POST", "/phone/do/pair", {"code": code}, "", User_Agent="Mozilla/5.0 (iPhone; CPU iPhone OS 19_0 like Mac OS X)"); TOKEN = a.get("token", ""); t("the right code pairs the phone", c == 200 and a["ok"] and len(TOKEN) > 30, a)
    t("a used code works no second time", do("pair", "", code=code)[0] == 403)
    kept = open(os.path.join(T, "state", "phone.json"), encoding="utf-8").read(); t("only the hash of the token is kept", TOKEN not in kept and PA.sha(TOKEN) in kept); t("the settings show the phone, and no hash", [x["name"] for x in door.view()["phones"]] == ["iPhone"] and "hash" not in json.dumps(door.view()))
    c, a, h = ask("OPTIONS", "/phone/state", token=""); t("a page opened elsewhere may ask", c == 204 and h["access-control-allow-origin"] == "*" and "X-Phone" in h["access-control-allow-headers"] and "PUT" in h["access-control-allow-methods"] and ask("GET", "/phone/state", token="")[2]["access-control-allow-origin"] == "*")
    # ---------- the page itself ----------
    api = open(os.path.join(APP, "phone", "api.js"), encoding="utf-8").read(); c, a, _ = ask("GET", "/api.js", token=""); t("/api.js is the shared file", c == 200 and a.replace("\r\n", "\n") == api)
    if door.pages():
        door.d["page"] = door.pages()[0]; c, a, _ = ask("GET", "/", token=""); t("/ is the chosen page, and right after api.js it is told where it is", c == 200 and re.search(r'api\.js"></script><script src="/boot\.js">', a) and "connect(location.origin)" in ask("GET", "/boot.js", token="")[1], a[:300])
    t("nothing else of the PC is served", all(ask("GET", p, token="")[0] == 404 for p in ("/../SPEC.md", "/..%2f..%2fengine%2fapp.py", "/%2e%2e/%2e%2e/cache/app.json", "/NOTES.md", "/..%5c..%5cpreview%5cstyle.css", "/C:/Windows/win.ini")))
    # ---------- the picture of everything ----------
    A = new("First"); node = subprocess.run(["node", "-e", "global.localStorage={getItem(){return null},setItem(){}};global.window=global;require(process.argv[1]);PhoneAPI.state().then(s=>console.log(JSON.stringify(s)))", os.path.join(APP, "phone", "api.js")], capture_output=True, text=True, encoding="utf-8"); demo = json.loads(node.stdout)
    t("a new video from the phone, without opening it on the PC", A == "first" and app.show is None and vid(A)["state"] == "new" and vid(A)["title"] == "First")
    s = state(); keys = lambda L, all_=False: set.intersection(*[set(x) for x in L]) if all_ else set().union(*[set(x) for x in L])
    t("state has the keys of the made-up data", set(s) == set(demo) and set(s["account"]) == set(demo["account"]) and set(s["pc"]) == set(demo["pc"]) and set(s["pc"]["limits"]) == set(demo["pc"]["limits"]), (set(s) ^ set(demo), set(s["account"]) ^ set(demo["account"]), set(s["pc"]) ^ set(demo["pc"])))
    t("  ... projects, videos and agents too", keys(s["projects"]) == keys(demo["projects"]) and keys(s["videos"]) == keys(demo["videos"]) and keys(s["videos"][0]["agents"]) == keys(demo["videos"][0]["agents"]), (keys(s["videos"]) ^ keys(demo["videos"])))
    t("  ... and what is not known is empty, not invented", s["account"]["name"] == s["account"]["credits"] == "" and s["account"]["bills"] == [] and vid(A)["expected"] == 0 and vid(A)["preview"] is None)
    t("the models and kinds in the phone's words", [(a["kind"], a["model"], a["state"]) for a in vid(A)["agents"]] == [("model", "Opus 5.6", "waiting"), ("model", "Sonnet 5.6", "waiting"), ("model", "Sonnet 5.6", "waiting")], vid(A)["agents"])
    t("what is missing before the start: in the video and in the inbox", {n["id"] for n in vid(A)["needs"]} == {"idea", "clip"} and {x["needs"] for x in box(A, "give")} == {"idea", "clip"} and "The recording is missing" in [x["title"] for x in box(A)], box(A))
    # ---------- a file in pieces ----------
    data = os.urandom(3_000_000); start = lambda **k: ask("POST", "/phone/upload/start", {"video": A, "name": "round 14.mp4", "size": len(data), "need": "clip", **k}); c, u, _ = start(); t("an upload starts", c == 200 and u["have"] == 0 and u["id"], u); up = f"/phone/upload/{u['id']}"
    c, a, _ = ask("PUT", up + "?at=0", data[:1_000_000]); t("a piece arrives", c == 200 and a == {"have": 1_000_000}, a)
    c, a, _ = ask("PUT", up + "?at=500000", data[500_000:600_000]); t("a piece at the wrong place is refused, with the true place", c == 409 and a["have"] == 1_000_000, (c, a)); t("more than the file has is refused", ask("PUT", up + "?at=1000000", data)[0] == 400)
    k = socket.create_connection(("127.0.0.1", door.port)); k.sendall(f"PUT {up}?at=1000000 HTTP/1.1\r\nHost: x\r\nX-Phone: {TOKEN}\r\nContent-Length: 1500000\r\n\r\n".encode() + data[1_000_000:1_400_000]); wait(lambda: door.ups[u["id"]].have == 1_400_000, 5); k.close(); time.sleep(0.3)
    have = ask("GET", up)[1]["have"]; t("cut off in the middle of a piece: what arrived counts", have == 1_400_000, have); t("  ... and the phone sees it", [(x["name"], x["have"]) for x in state()["uploads"]] == [("round 14.mp4", 1_400_000)])
    door.close(); door = app.phone = PA.Phone(app, os.path.join(T, "state")); door.wake(); c, a, _ = start(); t("after a new start of the app the door is open again, the phone still paired, and the same file goes on", c == 200 and a == {"id": u["id"], "have": 1_400_000}, a)
    c, a, _ = ask("PUT", up + "?at=1400000", data[1_400_000:]); m = [x for x in vid(A)["materials"] if x["name"] == "round 14.mp4"]; r = app.flows.run("projects/" + A)
    t("whole: it is a material of the video, byte for byte", c == 200 and a == {"have": len(data)} and len(m) == 1 and m[0]["size"] == len(data) and m[0]["kind"] == "video" and m[0]["from"] == "you" and open(r.d["materials"][0]["path"], "rb").read() == data and os.path.dirname(r.d["materials"][0]["path"]).endswith(f"projects/{A}/files"), (a, m))
    t("  ... and fills what was missing", r.R["clip"]["given"] == [m[0]["id"]] and [n["id"] for n in vid(A)["needs"]] == ["idea"] and [x["answer"] for x in box(A, "give", False)] == ["Given: round 14.mp4"], (r.R["clip"], box(A, "give", False))); t("  ... and nothing of it is left behind", state()["uploads"] == [] and not [f for f in os.listdir(os.path.join(T, "state", "phone", "uploads")) if f.endswith(".part")] and ask("GET", up)[1] == {"have": len(data)})
    t("what does not fit the missing thing is refused before it is sent", start(name="words.txt")[0] == 400 and start(size=0)[0] == 400 and start(video="../../engine")[0] == 400 and start(video="nobody")[0] == 400)
    # ---------- the run ----------
    x = next(x for x in box(A, "give") if x["needs"] == "idea"); c, a, _ = do("answer", id=x["id"], text="How many blocks?"); t("words can be given as an answer", c == 200 and vid(A)["needs"] == [], a); do("run", video=A)
    t("run: the writer works and stops for his yes", wait(lambda: box(A, "approve")) and vid(A)["state"] == "waiting", vid(A)); x = box(A, "approve")[0]
    t("the approval: what, whose, the text, and what a yes sets going", x["resource"] == "script" and x["agent"] == "writer" and "The line of shot 1." in x["body"] and x["cost"].startswith("After your yes 1 agent works from it: Filmer."), x); t("the resource can be read", "The line of shot 2." in ask("GET", f"/phone/resource?video={A}&id=script")[1]["text"]); t("the material is marked", [y.get("state") for y in vid(A)["materials"] if y["id"] == "script"] == ["approval"])
    q = box(A, "question")[0]; t("a question it went on from with its guess", q["choices"] == ["The number first", "The fall first"] and q["guess"] == "The number first" and q["waits"] is False and q["title"] == "Which opening?", q)
    c, a, _ = do("note", video=A, agent="writer", text="Shorten shot 2.", reach="kind", reason="people leave"); n = r.r["notes"][-1]; t("a note reaches the engine with its reach and reason", c == 200 and (n["on"], n["text"], n["reach"], n["reason"]) == ("script", "Shorten shot 2.", "when", "people leave"), (a, n))
    R = FS.read("Phone Shorts")["agents"][0]["rules"]; t("  ... and is a rule of the agent, for this kind of video", [(y["text"], y["reach"], y["reason"], y["when"]) for y in R] == [("Shorten shot 2.", "when", "people leave", "in videos like First")] and state()["projects"][0]["learnt"] == 1, R)
    t("  ... the old approval is closed with the note as its answer, the new version waits", wait(lambda: any(y["title"].startswith("The script v2") for y in box(A, "approve"))) and "Note: Shorten shot 2." in [y.get("answer") for y in box(A, "approve", False)], box(A, "approve", False)); talk = state()["chats"][f"{A}/writer"]
    t("  ... and stands in the talk with that agent", any(y["who"] == "you" and y["text"] == "Shorten shot 2." and y["reach"] == "kind" and y["reason"] == "people leave" for y in talk) and talk[-1]["who"] == "Script writer", talk)
    t("the old approval cannot be used for the new version", do("approve", id=x["id"])[0] == 400 and r.R["script"]["state"] == "approval"); y = box(A, "approve")[0]; c, a, _ = do("approve", id=y["id"])
    t("his yes on the phone moves the run on", c == 200 and r.R["script"]["state"] == "ready" and wait(lambda: agent(A, "filmer")["state"] == "asked"), (a, vid(A))); t("  ... and stays readable", any(z["id"] == y["id"] and z["answer"] == "Approved" for z in box(A, "approve", False)))
    y = next(z for z in box(A, "question") if z["agent"] == "filmer"); t("a question that waits", y["waits"] is True and y["text"] == "How big is the button?" and y["guess"] == "" and y["cost"].startswith("Only Filmer waits"), y); c, a, _ = do("answer", id=y["id"], choice="Keep it far")
    t("answered on the phone: the agent goes on with it", c == 200 and next(z for z in r.r["questions"] if z["text"] == y["text"])["answer"] == "Keep it far" and wait(lambda: vid(A)["state"] == "done"), (a, vid(A))); t("  ... and not twice", do("answer", id=y["id"], choice="Fill the frame")[0] == 400)
    t("news: the video is ready, until it is seen", [z["title"] for z in box(A, "told")] == ["The video is ready"] and do("answer", id=box(A, "told")[0]["id"])[0] == 200 and not box(A, "told") and box(A, "told", False)[0]["answer"] == "Seen", box(A)); t("a finished video does not run again by itself", do("run", video=A)[0] == 400)
    B = new("Broken"); rb = app.flows.run("projects/" + B); rb.give("idea", {"text": "x"}); rb.give("clip", None); do("run", video=B); wait(lambda: box(B, "approve")); do("approve", id=box(B, "approve")[0]["id"]); wait(lambda: box(B, "permission")); y = (box(B, "permission") or [{}])[0]
    t("an agent that broke: why, and may it go on", y.get("choices") == ["Go on", "Not now"] and "went to sleep" in y["text"] and y["cost"].startswith("This step usually takes") and agent(B, "filmer")["state"] == "failed" and vid(B)["state"] == "stopped", (y, vid(B)))
    tries = lambda: sum(z["ask"] == {"kind": "go_on", "agent": "filmer"} for z in rb.r["says"]); n = tries(); do("answer", id=y["id"], choice="Go on"); t("  ... go on: it tries again", wait(lambda: tries() == n + 1)); y = box(B, "permission")[0]; do("answer", id=y["id"], choice="Not now"); t("  ... not now: the video rests", rb.r["state"] == "parked" and not box(B, "permission") and vid(B)["state"] == "stopped")
    C = new("Taught"); c, a, _ = do("note", video=C, agent="writer", text="Always open strong.", reach="always", reason="two seconds"); t("an agent can be taught before it has made anything", c == 200 and FS.read("Phone Shorts")["agents"][0]["rules"][-1]["text"] == "Always open strong." and FS.read("Phone Shorts")["agents"][0]["rules"][-1].get("reach", "always") == "always" and state()["chats"][f"{C}/writer"][0].get("reach") == "always", (a, state()["chats"])); t("  ... a note for this video only has nothing to change yet", do("note", video=C, agent="writer", text="x")[0] == 400)
    rc = app.flows.run("projects/" + C); os.environ["FLOW_STAND_IN_WAIT"] = "3"; rc.give("idea", {"text": "x"}); do("run", video=C); t("the agent at work, and the PC says so", wait(lambda: agent(C, "writer")["state"] == "working") and state()["pc"]["working"] == 1); do("stop", video=C); t("stop", vid(C)["state"] == "stopped" and not rc.at_work()); os.environ.pop("FLOW_STAND_IN_WAIT")
    # ---------- the preview ----------
    film = f"/phone/preview?video={C}&t={TOKEN}"; c, a, _ = ask("GET", film, token=""); t("no preview while there is nothing to see: 404 in plain words", c == 404 and a == "There is nothing to see in this video yet.", (c, a))
    good, said = app.flows.edit(rc, [{"do": "style", "name": "plain", "font": "Arial Bold", "size": 80, "color": [255, 255, 255]}, {"do": "add", "to": "over_frame", "kind": "text", "id": "word", "style": "plain", "text": "One", "start": 0, "end": 1, "place": {"x": 540, "y": 900}}], "you")[:2]
    t("(a small silent video for the check)", good, said); t("something to see, and its copy not made yet", vid(C)["preview"]["url"] == "" and ask("GET", film, token="")[0] == 404)
    t("it is made in the background, by the app's own render", wait(lambda: vid(C)["preview"]["url"], 240), app.phone.copies.bad); c, whole, h = ask("GET", film, token=""); t("the preview, whole", c == 200 and h["content-type"] == "video/mp4" and h["accept-ranges"] == "bytes" and whole[4:8] == b"ftyp" and vid(C)["seconds"] > 0, (c, h))
    c, a, h = ask("GET", film, token="", Range="bytes=100-299"); t("a part of it", c == 206 and a == whole[100:300] and h["content-range"] == f"bytes 100-299/{len(whole)}", h); c, a, h = ask("GET", film, token="", Range="bytes=-50"); t("  ... its end; its rest; past its end", c == 206 and a == whole[-50:] and ask("GET", film, token="", Range=f"bytes={len(whole) - 7}-")[1] == whole[-7:] and ask("GET", film, token="", Range=f"bytes={len(whole)}-")[0] == 416)
    # ---------- the end ----------
    t("signing in and out changes nothing on the PC", do("signin", email="a@b.c")[1] == {"ok": True} and do("signout")[1] == {"ok": True} and "a@b.c" not in open(os.path.join(T, "state", "phone.json")).read()); t("what the PC does not know is refused, and so is the lead agent it does not have", do("dance")[0] == 404 and do("say", text="hello")[0] == 400 and s["lead"]["lines"] == [] and ask("GET", "/phone/dance")[0] == 404)
    hand(do="code"); T2 = do("pair", "", code=door.code["code"])[1]["token"]; hand(do="remove", id=door.d["phones"][-1]["id"]); t("a phone removed in the settings is out", ask("GET", "/phone/state", token=T2)[0] == 401 and ask("GET", "/phone/state")[0] == 200); t("unpair: this phone is out", do("unpair")[0] == 200 and ask("GET", "/phone/state")[0] == 401)
    port = door.port; hand(do="off")
    try: ask("GET", "/phone/state", port=port); shut = False
    except OSError: shut = True
    t("turned off: nobody answers there any more, also after the next start", shut and json.load(open(os.path.join(T, "state", "phone.json")))["on"] is False)
except Exception as e: import traceback; traceback.print_exc(); bad += 1; print("FAIL", "the check broke off:", repr(e))
finally:
    door and door.close(); main and app.flows.end(); main and app.shut(); main and main.shutdown(); time.sleep(0.5)
    for d in [os.path.join(APP, "projects", n) for n in MADE] + [T]: away(d)
print(f"{ok} passed, {bad} failed"); sys.stdout.flush(); os._exit(1 if bad else 0)
