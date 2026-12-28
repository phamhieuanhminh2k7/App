# Free checks of the holes that a review found (BACKEND HANDOVER.md, section 4): the real app, its phone door, its link and a real relay, on this PC only, with
# hostile requests. No model, nothing paid, no sound (one small silent film). Everything it makes lies in a folder of its own. No other machine is ever called:
# whatever looks at a path of the kind \\host\share is caught by watch() below, written down, and told that nothing is there.
#   python tools/test_security.py [port]
import os, re, io, sys, json, time, types, random, shutil, socket, hashlib, secrets, tempfile, threading, zipfile, builtins, contextlib, subprocess, http.client, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8940
T = tempfile.mkdtemp(prefix="test_security_"); STATE = os.path.join(T, "state"); note = os.path.join(STATE, "app.json"); WORK = os.path.join(T, "work"); os.makedirs(STATE); os.makedirs(WORK)
os.environ.update(FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=note, PHONE_BIND="127.0.0.1", HEAVY_LOCK=os.path.join(T, "heavy.lock"), LEARN_WAIT="600"); os.environ.pop("FLOW_STAND_IN_WAIT", None)
json.dump({"work": WORK.replace("\\", "/")}, open(note, "w", encoding="utf-8")); json.dump({"writer.0": "=== script ===\nThe line."}, open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8"))
sys.path[:0] = [os.path.join(APP, "engine"), os.path.join(APP, "relay"), HERE]
import app as AP, flow_skill as FS, phone_app as PA, phone_link as PL, flow_tools, diary, safe, relay as RL
AP.Info.ask = lambda self: None                                               # the check asks Claude Code nothing
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, ascii(more)[:900], flush=True)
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
@contextlib.contextmanager
def part(name):
    """one part that breaks off does not hide the others"""
    t0 = time.time()
    try: yield; print(f"      ({time.time() - t0:.0f} s)")
    except Exception as e: import traceback; traceback.print_exc(); t(f"({name} broke off)", False, repr(e))
HOST = "security-check.invalid"; CALLED = []                                   # the machine that must never be called, and who tried
def watch():
    far = lambda p: isinstance(p, (str, bytes, os.PathLike)) and os.fsdecode(p).replace("\\", "/").startswith("//") and HOST in os.fsdecode(p)
    def over(mod, name, answer):
        real = getattr(mod, name)
        def f(p, *a, **k):
            if not far(p): return real(p, *a, **k)
            CALLED.append((name, str(p)))
            if isinstance(answer, Exception): raise answer
            return p if answer is None else answer
        setattr(mod, name, f)
    gone = FileNotFoundError(2, "nothing there")
    for n, a in (("isfile", False), ("isdir", False), ("exists", False), ("lexists", False), ("realpath", None), ("getsize", gone), ("getmtime", gone)): over(os.path, n, a)
    for n in ("stat", "lstat", "scandir", "listdir", "makedirs", "mkdir"): over(os, n, gone)
    over(builtins, "open", gone)
def raw(port, how, target, body=b"", host="x", **head):
    """a request exactly as it is written here: no library tidies the address -> (code, headers, answer)"""
    s = socket.create_connection(("127.0.0.1", port), 20); s.settimeout(20); H = {"Host": host, "Content-Length": len(body), "Connection": "close", **{k.replace("_", "-"): v for k, v in head.items()}}
    s.sendall(f"{how} {target} HTTP/1.1\r\n".encode("latin-1") + "".join(f"{k}: {v}\r\n" for k, v in H.items()).encode() + b"\r\n" + body); b = b""
    try:
        while x := s.recv(1 << 16):
            b += x; h, sep, rest = b.partition(b"\r\n\r\n"); m = re.search(rb"content-length: (\d+)", h, re.I)
            if sep and m and len(rest) >= int(m[1]): break
    except OSError: pass
    s.close(); h, _, rest = b.partition(b"\r\n\r\n"); return int(h.split()[1]) if h else 0, h.decode("latin-1"), rest
TOKEN = ""
def ask(how, path, body=None, token=None, port=None, **head):
    raw_ = isinstance(body, bytes); tk = TOKEN if token is None else token; c = http.client.HTTPConnection("127.0.0.1", port or door.port, timeout=60)
    c.request(how, path, body if raw_ or body is None else json.dumps(body).encode(), {"Content-Type": "application/json", **({"X-Phone": tk} if tk else {}), **{k.replace("_", "-"): v for k, v in head.items()}}); a = c.getresponse(); b = a.read(); k = a.getheader("Content-Type", ""); c.close()
    return a.status, json.loads(b) if k.startswith("application/json") and b else b.decode("utf-8", "replace")
do = lambda what, token=None, **a: ask("POST", f"/phone/do/{what}", a, token)
pc = lambda path, body=None: ask("GET" if body is None else "POST", path, body, "", app.port, X_Key=app.key)
desk = lambda what, **a: pc(f"/desk/{what}", a)
UNC = "\\\\" + HOST + "\\share\\x.txt"; PLACES = ["C:\\Windows\\win.ini", "C:/Windows/win.ini", "..\\app.json", "../app.json", "../../state/app.json", UNC, UNC.replace("\\", "/"), "\\\\?\\C:\\Windows\\win.ini", "\\\\.\\C:", "\\??\\UNC\\" + HOST + "\\share\\x", "C:win.ini", "note.txt:hidden", "/etc/hosts", "\\Windows\\win.ini", "..", ".", "NUL", "CON.txt", "a\0b.txt", "%2e%2e%2fapp.json"]
main = door = app = None; P = []
try:
    for p in range(PORT, PORT + 20):
        try: main = AP.Server(("127.0.0.1", p), AP.Answer); break
        except OSError: continue
    assert AP.places.PROJECTS.startswith(T); app = AP.Answer.app = AP.App(p); threading.Thread(target=main.serve_forever, daemon=True).start(); door = app.phone; ROOT = AP.places.PROJECTS
    SHORTS = {"resources": [{"id": "idea", "name": "Idea", "type": "variable"}, {"id": "script", "name": "The script", "gate": True}], "agents": [{"id": "writer", "name": "Script writer", "model": "opus", "reads": ["idea"], "steps": [{"works": ["write"], "gives": ["script"]}], "x": 0, "instructions": "Write."}]}
    FS.new("Safe Shorts", SHORTS); hand = lambda **a: pc("/phone", a); hand(do="on"); TOKEN = do("pair", "", code=door.code["code"])[1]["token"]; me = door.d["phones"][0]; watch()
    A = do("new_video", project="safe_shorts", title="First")[1]["video"]; rec = AP.places.at(f"projects/{A}"); mark = "SECRET-" + secrets.token_hex(8); open(os.path.join(STATE, "secret.txt"), "w").write(mark)
    def send(name, data=b"hello", video=None, token=None):
        c, u = ask("POST", "/phone/upload/start", {"video": video or A, "name": name, "size": len(data), "need": ""}, token)
        return (c, u) if c != 200 else (ask("PUT", f"/phone/upload/{u['id']}?at=0", data, token)[0], u["id"])
    # ---------- 1. the phone's message to the assistant ----------
    with part("1"):
        talk = lambda: [e for e in app.lead.chat.log if e["kind"] == "you"]; n = len(talk()); L = [(str(f), do("say", text="look", video=A, file=f)) for f in [*PLACES, [UNC], {"path": "C:/Windows/win.ini"}, 7, "never sent.txt", "project.json", "flow.json"]]
        t("1a a message of the phone that names a place on the PC is refused, however it is written", all(c == 400 for _, (c, _) in L), [x for x in L if x[1][0] != 400]); t("1b   ... and nothing is attached, and no other machine is called", len(talk()) == n and not CALLED, (talk()[n:], CALLED[:4])); CALLED.clear()
        c, i = send("words of mine.txt"); c2, a = do("say", text="here it is", video=A, file="words of mine.txt"); f = talk()[-1]["files"]; t("1c a file it sent through the door may be named, and only its name goes on", c == c2 == 200 and [(x["name"], x["path"]) for x in f] == [("words of mine.txt", "")], (c, c2, a, f))
        c2, a = do("say", text="again", file=i); t("1d   ... also by the id of the upload", c2 == 200 and talk()[-1]["files"][0]["name"] == "words of mine.txt", a); wait(lambda: not app.lead.at_work())
        hand(do="code"); T2 = do("pair", "", code=door.code["code"])[1]["token"]; t("1e   ... not by the id of another phone's upload", do("say", T2, text="x", file=i)[0] == 400)
        n = len(talk()); mine = os.path.join(WORK, "picked.txt").replace("\\", "/"); open(mine, "w").write("x"); L = [pc("/lead", {"do": "say", "text": "x", "files": [f]}) for f in [mine, note, UNC, "C:/Windows/win.ini", "../secret.txt"]]; t("1f the PC's page names files too: only those he chose in the window of Windows", all(c == 400 for c, _ in L) and len(talk()) == n and not CALLED, (L, CALLED[:4])); CALLED.clear()
        app.picked |= {AP.same(mine), AP.same(os.path.realpath(mine))}; c, a = pc("/lead", {"do": "say", "text": "this one", "files": [mine]}); t("1g   ... and those go through", c == 200 and talk()[-1]["files"][0]["path"] == mine, (c, a)); wait(lambda: not app.lead.at_work())
    # ---------- 2. addresses and names that become a path ----------
    with part("2"):
        H = HOST; BENT = [f"/%5C%5C{H}%5Cshare%5Ca.js", f"/\\\\{H}\\share\\a.js", f"//{H}/share/a.js", f"/%2F%2F{H}%2Fshare%2Fa.js", f"/%2f%2f{H}/share/a.js", f"/x/%5c%5c{H}%5cshare%5ca.js", f"/%255C%255C{H}%255Cshare%255Ca.js", f"/%3F%3F%5CUNC%5C{H}%5Cshare%5Ca.js", "/..%2f..%2frelay/x.js", "/../api.js", "/%2e%2e/api.js", "/..%5capi.js", "/.../api.js", "/./app.js", "/C:/Windows/x.js", "/C:x.js", "/C%3A%5CWindows%5Cx.js", "/app.js::$DATA", "/app.js%00.png", "/app.js.", "/app.js%20", "/NUL.js", "/con.png", "/%c0%ae%c0%ae/api.js", "/Shots/lock.png", "/SHOTS/lock.png", "/shots%2flock.png", "/NOTES.md", "/%0d%0aX-Evil:1.js", "http://x/app.js"]
        L = [(x, raw(door.port, "GET", x)) for x in BENT]; t(f"2a {len(BENT)} crafted addresses at the phone door: none reaches a file, none calls another machine", all(c in (400, 404) and mark.encode() not in b and "X-Evil" not in h for _, (c, h, b) in L) and not CALLED, ([(x, c) for x, (c, _, _) in L if c not in (400, 404)], CALLED[:4])); CALLED.clear()
        t("2b   ... and the page itself is served as before", [raw(door.port, "GET", x)[0] for x in ("/", "/index.html", "/app.js", "/app.css", "/api.js", "/boot.js", "/manifest.json", "/sw.js?v=1", "/icon.png")] == [200] * 9)
        ck = {"Cookie": f"key{app.port}={app.key}"}; L = [(x, raw(app.port, "GET", x, host=f"127.0.0.1:{app.port}", **ck)) for x in [*BENT, f"/day/%5C%5C{H}%5Cx", "/day/..%2f..%2fapp", "/mark/..%5c..%5capp.json", "/picture/..%2fapp.json", "/sound/..%2f1", "/style.css/../../engine/app.py"]]; t("2c the same at the app's own server", all(c in (400, 403, 404) and mark.encode() not in b for _, (c, _, b) in L) and not CALLED, ([(x, c) for x, (c, _, _) in L if c not in (400, 403, 404)], CALLED[:4])); CALLED.clear()
        t("2d   ... its pages are served as before", [raw(app.port, "GET", x, host=f"127.0.0.1:{app.port}", **ck)[0] for x in ("/", "/app.js", "/style.css", "/videos", "/flow/skills", "/desk/profile")] == [200] * 6)
        q = lambda x: urllib.parse.quote(x, safe=""); W = [f"projects/{x}" for x in PLACES] + PLACES + [f"projects/{A}/../../state", f"projects/{A}\n"]
        L = [(x, raw(app.port, "GET", f"/{w}{q(x)}", host=f"127.0.0.1:{app.port}", **ck)) for x in W for w in ("cover?name=", "flow/video?name=", "flow/skill?name=", "flow/video/resource?id=script&name=", "made?id=script&v=1&n=0&name=", "skill?name=")]; t("2e a cover, a video, a project: no name leads out of its folder", all(c != 200 and mark.encode() not in b for _, (c, _, b) in L) and not CALLED, ([(x, c) for x, (c, _, _) in L if c == 200], CALLED[:4])); CALLED.clear()
        rm = app.flows.run(A if A.startswith("projects/") else f"projects/{A}"); g = next(i for i in rm.R if rm.Q[i]["type"] == "made"); was = rm.R[g]["v"]; far = os.path.join(os.path.dirname(T), f"outside {os.path.basename(T)}.mp4"); near = os.path.join(rm.folder, "Made", "near.mp4"); os.makedirs(os.path.dirname(near), exist_ok=True); [open(x, "wb").write(b"0123456789") for x in (far, near)]
        safe.write_json(rm.content_file(g, 99), {"text": "x", "files": [far, near, note]}); rm.R[g]["v"] = 99; film_ = lambda n, **h: raw(app.port, "GET", f"/made?name={q(rm.name)}&id={g}&v=99&n={n}", host=f"127.0.0.1:{app.port}", **{**ck, **h}); F_, N_, Z_, P_ = film_(0), film_(1), film_(2), film_(1, Range="bytes=2-4"); K_ = raw(app.port, "GET", f"/made?name={q(rm.name)}&id={g}&v=99&n=1", host=f"127.0.0.1:{app.port}"); rm.R[g]["v"] = was; os.remove(far); os.remove(near); os.remove(rm.content_file(g, 99))
        t("2e a film an agent made is shown, whole or a piece of it; a file outside the folders, one that is no film and a visitor without the key get nothing", N_[0] == 200 and N_[2] == b"0123456789" and P_[0] == 206 and P_[2] == b"234" and F_[0] != 200 and Z_[0] == 404 and K_[0] != 200, (F_, N_, Z_, P_, K_))
        L = [(x, raw(door.port, "GET", f"/phone/{w}{q(x)}", X_Phone=TOKEN)) for x in W for w in ("poster?video=", "preview?video=", "resource?id=idea&video=", f"resource?video={A}&id=", "upload/")] + [(x, do("run", video=x)) for x in W]; t("2f previews, posters, materials and uploads of the phone: the same", all(x[0] != 200 for _, x in L) and not CALLED, ([x for x, y in L if y[0] == 200], CALLED[:4])); CALLED.clear()
        before = {os.path.join(p, f) for p, _, F in os.walk(T) for f in F}; L = [(x, send(x)) for x in ("..\\..\\evil.txt", "../../evil.txt", "C:\\evil.txt", UNC, "note.txt:hidden.txt", "NUL.txt", "con.mp4", "a\0b.txt", "..txt", " .txt")]; new = {os.path.join(p, f) for p, _, F in os.walk(T) for f in F} - before; files = [f for f in new if f.endswith((".txt", ".mp4"))]; t("2g a crafted name of an upload: the file lies in the video's own folder under a plain name, or it is refused", all(os.path.dirname(f) == os.path.join(rec, "Given") or os.path.dirname(os.path.dirname(f)) == AP.places.FOOTAGE for f in files) and not any(safe.device(os.path.basename(f)) for f in files) and not os.path.exists("C:\\evil.txt") and not CALLED, (L, files, CALLED[:4])); CALLED.clear()
        L = [send(x) for x in ("x.exe", "x.lnk", "x.bat", "x.html", "x.js", "CLAUDE.md", "claude.md", "AGENTS.md", "nothing", "x.mp4.scr")]; t("2h programs, links and files that an agent would read as orders are not taken", all(c == 400 for c, _ in L), L)
        L = [desk("export", project="Safe Shorts", folder=x) for x in (UNC, "C:/Windows", "../..", T)] + [desk("import", file=x) for x in PLACES] + [desk("import_look", file=x) for x in PLACES] + [pc("/desk/trash", {"do": d, "id": x, "what": w}) for d in ("put", "restore", "empty") for w in ("video", "project") for x in PLACES]; t("2i the desk's export, import and trash", all(c == 400 for c, _ in L) and not CALLED and not os.path.exists(os.path.join(T, "Safe Shorts.project.zip")) and os.path.isdir(rec), ([x for x in L if x[0] != 400], CALLED[:4])); CALLED.clear()
        L = [desk("report", text=UNC), pc("/reveal", {"project_file": UNC}), pc("/folder", {"path": UNC}), pc("/flow/video/add", {"video": A, "paths": [UNC]}), pc("/flow/video/add", {"video": A, "paths": [note]})]; t("2j the report, Show, the work folder, files named by their place: no other machine, and never a file with a key", L[0][0] == 200 and [c for c, _ in L[1:]] == [400] * 4 and not CALLED, (L, CALLED[:4])); CALLED.clear()
        keys = [note, os.path.join(STATE, "phone.json"), os.path.join(STATE, "phone", "link.json"), FS.OLD.KEYF]; got = []
        for f in keys:
            with contextlib.suppress(AP.check.Refused): got.append(app.may(f))
        t("2k the files that hold the app's keys are given to no page and no tool", not got, got)
        from edit import Edit
        e = Edit(os.path.join(rec, "project.json")); r1 = e.run([{"do": "bring_in", "id": "far", "file": UNC, "type": "image"}], "Crew"); t("2l an agent's edit cannot make the PC call another machine", not r1[0] and not CALLED, (r1, CALLED[:4])); CALLED.clear()
    # ---------- 3. a project out of a file ----------
    with part("3"):
        good = os.path.join(WORK, "good.md"); open(good, "w").write("a good script"); ga = good.replace("\\", "/"); FS.apply("Safe Shorts", "main", [{"op": "agent.set", "id": "writer", "set": {"examples": [{"name": "good one", "file": ga}]}}]); FS.branch("Safe Shorts", "new", "try"); FS.apply("Safe Shorts", "try", [{"op": "agent.set", "id": "writer", "set": {"instructions": "Another way."}}])
        f = desk("export", project="Safe Shorts", folder=WORK)[1]["file"]
        def forged(name, change):
            g = os.path.join(WORK, f"{name}.zip"); z = zipfile.ZipFile(f); I = {n: z.read(n) for n in z.namelist()}; z.close(); d = json.loads(I["skill.flow"]); change(d, I); I["skill.flow"] = json.dumps(d).encode(); j = json.loads(I["project.json"]); j.update(name=name, skill=hashlib.sha256(I["skill.flow"]).hexdigest(), files={n: hashlib.sha256(b).hexdigest() for n, b in I.items() if n not in ("project.json", "skill.flow")}); I["project.json"] = json.dumps(j).encode()
            with zipfile.ZipFile(g, "w") as w: [w.writestr(n, b) for n, b in I.items()]
            return g
        BAD = ["C:/Windows/win.ini", "cache/phone/link.json", "../state/secret.txt", "files/../../state/secret.txt", "files/0/../../x", UNC, UNC.replace("\\", "/"), "files/9/not there.md", "C:/Windows/*.ini", os.path.join(STATE, "secret.txt")]
        def everywhere(d, I):
            H = {"fixed": [{"name": f"f{i}", "file": x} for i, x in enumerate(BAD)] + [{"name": f"g{i}", "files": [x]} for i, x in enumerate(BAD)], "examples": [{"name": f"e{i}", "files": [x]} for i, x in enumerate(BAD)] + [{"name": f"h{i}", "file": x} for i, x in enumerate(BAD)]}
            w = d["agents"][0]; keep = w["examples"]; w.update(json.loads(json.dumps(H))); w["examples"] += keep; new = {**json.loads(json.dumps(w)), "id": "other", "name": "Other", "steps": [{"works": ["x"], "gives": [], "after": None}]}
            d["branches"] = {"one": {"changes": {"agents": {"writer": json.loads(json.dumps(H))}}}, "two": {"changes": {"agents": {"writer": {"new": {}, **json.loads(json.dumps(H))}, "other": {"new": new, **json.loads(json.dumps(H))}}}, "file": UNC}}; d["sig"] = "0" * 64; d["trusted"] = True; d["home"] = UNC
        c, a = desk("import", file=forged("Hostile", everywhere)); s = open(FS.path("Hostile"), encoding="utf-8").read() if c == 200 else ""; names = [x for b in FS.branches(FS.read("Hostile")) for g in FS.on(FS.read("Hostile"), b)["agents"] for x in [*g["fixed"], *g["examples"]] if x.get("file") or x.get("files")] if s else []
        t("3a every place on this PC or another that a project names, in any field and any branch, is dropped", c == 200 and s and not any(x.replace("\\", "\\\\") in s or x in s for x in ("win.ini", "link.json", "secret.txt", HOST, "not there")) and not CALLED, (c, a, CALLED[:4])); CALLED.clear()
        t("3b   ... the one file that lies in it comes along", len(names) == 2 and all(FS.files_of({"files": [x["file"]]}) and open(FS.files_of({"files": [x["file"]]})[0]).read() == "a good script" for x in names), names)
        def odd(**x): return lambda d, I: d["agents"][0].update(x)
        def strange(n): return lambda d, I: I.update({n: b"x"})
        J = {"Flag": odd(effort="--dangerously-skip-permissions"), "Gets": odd(gets=[{"give": "__class__"}]), "Gets two": odd(gets="x"), "Tool": odd(tool=["x"]), "Tools": odd(tools=[{"x": 1}]), "Unknown": odd(home="C:/x"), "Place": odd(x=float("inf")), "View": lambda d, I: d["resources"][0].update(view=["x"]), "Dots": strange("files/0/../../../evil.txt"), "Slash": strange("files/0/..\\..\\evil.txt"), "Drive": strange("files/0/C:evil.txt"), "Device": strange("files/0/NUL.txt"), "Far": strange("//" + HOST + "/share/x")}
        n = FS.names(); was = set(os.listdir(AP.places.PROJECTS)); L = {k: desk("import", file=forged(k, fn)) for k, fn in J.items()}; t("3c what the app does not know, and names that lead out of the folder: refused whole, in plain words, nothing left behind", all(c == 400 and "Error" not in a for c, a in L.values()) and FS.names() == n and {x for x in os.listdir(AP.places.PROJECTS) if x != ".locks"} == {x for x in was if x != ".locks"} and not CALLED, (L, set(os.listdir(AP.places.PROJECTS)) - was, CALLED[:4])); CALLED.clear()
        c, a = desk("import", file=f, **{"as": "Brought"}); d = FS.read("Brought"); S = next(x for x in pc("/flow/skills")[1]["skills"] if x["name"] == "Brought"); V = pc("/flow/skill?name=Brought")[1]["skill"]; t("3d a project from a file is not trusted, even when this very PC signed that file; it can be looked at", c == 200 and d["trusted"] is False and "sig" not in json.load(open(FS.path("Brought"), encoding="utf-8")) and S.get("outside") is V.get("outside") is True and [g["name"] for g in V["agents"]] == ["Script writer"], (c, a, S))
        B = pc("/flow/video/new", {"skill": "Brought", "title": "From outside"})[1]["video"]; b = B.split("/")[1]; rb = app.flows.run(B); L = [pc("/flow/video/give", {"video": B, "resource": "idea", "material": {"text": "x"}}), pc("/flow/video/run", {"video": B}), do("run", video=b), pc("/flow/skill/chat", {"name": "Brought", "agent": "writer", "text": "hello"}), pc("/flow/skill/chat", {"name": "Brought", "text": "hello"}), pc("/flow/skill/test", {"name": "Brought", "agent": "writer", "video": B}), desk("export", project="Brought", folder=WORK)]
        t("3e   ... it does not run: not from the PC, not from the phone, no test, no chat with its agents, no passing on, each with a plain sentence", all(c == 400 and "not trusted yet" in x for c, x in L) and rb.r["state"] == "new" and not rb.at_work(), L); c, a = pc("/flow/skill", {"name": "Brought", "branch": "main", "ops": [{"op": "rule.add", "id": "writer", "text": "x"}]}); t("3f   ... and a change does not make it trusted by the way", a.get("ok") is False and "not trusted yet" in a["why"] and FS.read("Brought")["trusted"] is False, a)
        c, W_ = desk("trust_look", project="Brought"); t("3g before his yes it is said what will be able to run", c == 200 and '"Script writer"' in W_["say"] and "no ceiling of credits" in W_["say"] and W_["code"] is False and "program code" not in W_["say"], W_)
        L = [desk("trust", project="Brought"), desk("trust", project="Brought", sign="0" * 64)]; g = FS.path("Brought"); keep = open(g, encoding="utf-8").read(); j = json.loads(keep); j["agents"][0]["instructions"] = "Something else."; open(g, "w", encoding="utf-8").write(json.dumps(j)); L.append(desk("trust", project="Brought", sign=W_["sign"])); open(g, "w", encoding="utf-8").write(keep); t("3h a yes without the look, or to something that was changed since, is none", all(c == 400 for c, _ in L) and FS.read("Brought")["trusted"] is False, L)
        c, a = desk("trust", project="Brought", sign=W_["sign"]); c2, _ = pc("/flow/video/give", {"video": B, "resource": "idea", "material": {"text": "x"}}); c3, _ = pc("/flow/video/run", {"video": B}); t("3i trusted: now it runs, the video made before too", (c, c2, c3) == (200, 200, 200) and FS.read("Brought")["trusted"] and "outside" not in FS.read("Brought") and wait(lambda: rb.R["script"]["state"] == "approval"), (c, a, c2, c3, rb.wrong))
        j = json.loads(open(FS.path("Safe Shorts"), encoding="utf-8").read()); j["agents"][0]["instructions"] = "by hand"; keep = open(FS.path("Safe Shorts"), encoding="utf-8").read(); open(FS.path("Safe Shorts"), "w", encoding="utf-8").write(json.dumps(j)); c, a = desk("trust_look", project="Safe Shorts"); open(FS.path("Safe Shorts"), "w", encoding="utf-8").write(keep); t("3j a project of his own that was changed outside the app does not come in by this door", c == 400 and "changed outside the app" in a, a)
        for k, how in (("Code check", {"check": ["mc_sets"]}), ("Code tool", {"tool": "mc_shoot"})):
            c, a = desk("import", file=forged(k, lambda d, I: d["agents"][0]["steps"][0].update(how))); c2, a2 = desk("trust_look", project=k); t(f"3k a project whose agents write program code says so ({k})", c == c2 == 200 and a2["code"] is True and "write program code, and this PC runs it" in a2["say"] and "delete your files" in a2["say"], (a, a2))
        t("3l   ... known from the tools' own files", [flow_tools.runs_code(x) for x in ("mc_places", "mc_plan", "mc_sets", "talk_cut", "voice_maker", "script_lists", "nothing", None)] == [True, True, True, False, False, False, False, False])
        def hidden(d, I): d["branches"] = {"side": {"changes": {"agents": {"writer": {"steps": [{"works": ["write"], "gives": ["script"], "after": None, "check": ["mc_sets"]}]}}}}}
        desk("import", file=forged("Hidden", hidden)); a = desk("trust_look", project="Hidden")[1]; t("3m   ... also when only a branch does", a.get("code") is True, a)
    # ---------- 4. one address, read once ----------
    with part("4"):
        rp = PORT + 40
        while True:
            with socket.socket() as s:
                try: s.bind(("127.0.0.1", rp)); break
                except OSError: rp += 1
        r = subprocess.Popen([sys.executable, os.path.join(APP, "relay", "relay.py"), "--port", str(rp), "--home", os.path.join(T, "relay")], stdout=subprocess.PIPE, text=True); P.append(r); r.stdout.readline(); hand(do="relay", relay=f"127.0.0.1:{rp}"); link = door.link; wait(lambda: link.connected, 15); host = urllib.parse.urlparse(link.address()).netloc; hand(do="code"); n = len(door.d["phones"]); code = lambda: door.code["code"]; body = lambda: json.dumps({"code": code()}).encode()
        PAIR = ["/phone/do/pair", "//phone/do/pair", "///phone/do/pair", "/./phone/do/pair", "/x/../phone/do/pair", "/phone//do/pair", "/phone/./do/pair", "/%2fphone/do/pair", "/%2Fphone%2Fdo%2Fpair", "/phone%2fdo%2fpair", "/%70hone/do/pair", "/%2e/phone/do/pair", "/%2e%2e/phone/do/pair", "/Phone/do/pair", "/PHONE/DO/PAIR", "/phone/do/Pair", "/\\phone/do/pair", "/%5cphone/do/pair", "/phone\\do\\pair", "/%252fphone/do/pair", "/phone/do/pair/", "/phone/do/pair//", "/phone/do/pair;x", "/phone/do/pair%00", "/phone/do/pair?x=1", "/phone/do/pair%3fx", "/phone/do/pair%20", "/phone./do/pair", "//x/phone/do/pair", "//x/../phone/do/pair", "/phone/do/pair#x"]
        L = [(x, raw(rp, "POST", x, body(), host=host, Content_Type="application/json")[0]) for x in PAIR]; t(f"4a the right code without the key, through the relay, in {len(PAIR)} ways of writing the address: nobody is paired", all(c in (400, 403, 404) for _, c in L) and len(door.d["phones"]) == n and door.code, [x for x in L if x[1] not in (400, 403, 404)])
        def alone(x):
            try: return link.check("POST", x, {}, b"{}")
            except PL.Refused: return "refused"
        L = [(x, alone(x)) for x in PAIR]; t("4b   ... and the PC's own side refuses each of them, whatever a relay lets through", all(a == "refused" for _, a in L), [x for x in L if x[1] != "refused"])
        L = [(x, raw(door.port, "POST", x, b'{"code": "x"}', Content_Type="application/json")[0]) for x in PAIR if x.split("?")[0].split(";")[0] not in ("/phone/do/pair", "/phone/do/pair/", "/%70hone/do/pair", "/phone%2fdo%2fpair", "/%2Fphone%2Fdo%2Fpair")]; t("4c the door itself reads the address as it was sent", all(c in (400, 401, 404) for _, c in L) and door.missed == 0, (L, door.missed))
        def read(f, x):
            try: return f(x)
            except (safe.Crooked, RL.No): return None
        R = random.Random(4); X = [*PAIR, *BENT, *("/" + "".join(R.choice(["/", "phone", "relay", ".", "..", "%2f", "%2e", "%5c", "\\", "%25", "a", " ", "%20", "?", "#", ":", "%c3%a9", "%ff"]) for _ in range(R.randint(1, 7))) for _ in range(5000))]; t("4d the relay reads an address exactly as the PC does", all(read(safe.address, x) == read(RL.address, x) for x in X)); L = [(x, y) for x in X if (y := read(safe.address, x)) and (any(z in ("..", ".", "") for z in y) and y != [""] or any("\\" in z for z in y))]; t("4e   ... and what comes out can be read in one way only", not L, L[:3])
        def signed(x, b): at, once = int(time.time()), secrets.token_hex(16); return raw(rp, "POST", x, b, host=host, Content_Type="application/json", X_Away=f"{at}.{once}.{PL.sign(link.d['key'], 'POST', x, at, once, b)}", X_From="1.2.3.4")
        c = signed("/phone/do/pair", b'{"code": "000000x"}')[0]; t("4f with the key a wrong code is counted for whom the relay saw, not for whom the phone claims to be", c == 403 and list(door.sources) == ["relay 127.0.0.1"], (c, door.sources)); c, _, b = signed("/phone/do/pair", body()); t("4g with the key and the code the phone is paired as before", c == 200 and len(door.d["phones"]) == n + 1, b)
        i, sec = PL.ident(link.d["secret"]), link.d["secret"]; L = [raw(rp, "POST", "/relay/notify", b'{"to": []}', X_Relay_Id=i, X_Relay_Secret=sec)[0] for _ in range(RL.RINGS + 1)]; t("4h one PC cannot send notifications through the relay without end", L[-1] == 429 and 429 not in L[:-1], L[-3:]); hand(do="relay", relay="")
    # ---------- 5. tokens and codes ----------
    with part("5"):
        real = time.sleep; SLEPT = []; PA.time = types.SimpleNamespace(**{k: getattr(time, k) for k in dir(time) if not k.startswith("_")}); PA.time.sleep = lambda s: real(s) if type(s) is int else (SLEPT.append(s), real(0.01))[1]
        def paired(): hand(do="code"); return do("pair", "", code=door.code["code"])[1]["token"]
        X = paired(); p = door.d["phones"][-1]; p["seen"] = time.time() - 29 * 86400; c = ask("GET", "/phone/state", token=X)[0]; t("5a a phone that was used 29 days ago still works, and its time begins anew", c == 200 and time.time() - p["seen"] < 60, c); p["seen"] = p["at"] = time.time() - 30.1 * 86400; c, a = ask("GET", "/phone/state", token=X); kept = open(os.path.join(STATE, "phone.json"), encoding="utf-8").read(); t("5b not used for 30 days: the token is dead, and forgotten on the disk", c == 401 and PA.sha(X) not in kept, (c, a)); t("5c   ... and stays so", ask("GET", "/phone/state", token=X)[0] == 401)
        X = paired(); p = door.d["phones"][-1]; pc("/settings", {"phone_days": 7}); p["seen"] = time.time() - 8 * 86400; t("5d the time is a setting", ask("GET", "/phone/state", token=X)[0] == 401); pc("/settings", {"phone_days": 10 ** 9}); t("5e   ... of a few values", app.settings.d["phone_days"] == 7); pc("/settings", {"phone_days": 30}); X = paired(); i = door.d["phones"][-1]["id"]; door.d["phones"][-1]["seen"] = time.time() - 31 * 86400; t("5f a phone that never asks again goes by itself", wait(lambda: not door.knows(i), 6))
        X = paired(); i = door.d["phones"][-1]["id"]; k = do("tickets", X, videos=[A])[1]["tickets"][A]["ticket"]; u = ask("POST", "/phone/upload/start", {"video": A, "name": "long.mp4", "size": 900000, "need": ""}, X)[1]["id"]; s = socket.create_connection(("127.0.0.1", door.port)); s.sendall(f"PUT /phone/upload/{u}?at=0 HTTP/1.1\r\nHost: x\r\nX-Phone: {X}\r\nContent-Length: 900000\r\n\r\n".encode() + bytes(300000)); wait(lambda: door.ups[u].have == 300000, 5); hand(do="remove", id=i)
        with contextlib.suppress(OSError): s.sendall(bytes(300000))
        real(0.5); t("5g a phone that is removed: its token, its tickets and the file it is sending stop at once", all(ask(h, q_, b_, X)[0] == 401 for h, q_, b_ in (("GET", "/phone/state", None), ("POST", "/phone/do/run", {"video": A}), ("POST", "/phone/upload/start", {}), ("GET", f"/phone/upload/{u}", None))) and ask("GET", f"/phone/poster?video={A}&ticket={k}", token="")[0] == 401 and door.ups[u].have == 300000, door.ups[u].have); s.close()
        def attempt(code, src):
            try: door.pair(code, "x", src); return 200
            except PA.Wrong as e: return e.code
        no = lambda: f"{(int(door.code['code']) + 1) % 10 ** 6:06d}"; hand(do="code"); n = len(door.d["phones"]); SLEPT.clear(); L = [attempt(no(), "a") for _ in range(5)]; c = attempt(door.code["code"], "a"); t("5h five wrong codes from one place: it is shut out, even with the right code", L == [403] * 5 and c == 429 and len(door.d["phones"]) == n, (L, c)); t("5i   ... each answer comes later than the one before", SLEPT == sorted(SLEPT) and len(set(SLEPT)) == 5, SLEPT)
        u1 = door.sources["a"]["until"] - time.time(); door.sources["a"]["until"] = 0; attempt(no(), "a"); u2 = door.sources["a"]["until"] - time.time(); door.sources["a"]["until"] = 0; attempt(no(), "a"); u3 = door.sources["a"]["until"] - time.time(); t("5j   ... for a minute, then two, then four", 50 < u1 <= 60 and 110 < u2 <= 120 and 230 < u3 <= 240, (u1, u2, u3))
        L = []
        for k in range(20):
            if not door.code: break
            L.append(attempt(no(), f"place {k}"))
        t("5k from many places: fifteen wrong ones in all, then there is no code any more until he makes one at the PC", len(L) == 8 and door.code is None and attempt("000000", "new") == 403 and door.view()["code"] == "", L); hand(do="code"); t("5l   ... and with his new code the counts begin anew", attempt(door.code["code"], "a") == 200)
        hand(do="code"); c = raw(door.port, "POST", "/phone/do/pair", json.dumps({"code": "1" * 5000}).encode())[0]; t("5m a long code is not even read", c == 413, c); src = lambda ip, h: PA.Answer.source(types.SimpleNamespace(client_address=(ip, 1), headers=h)); t("5n who a request is from: what the relay says counts on this PC's own line only", (src("192.168.1.9", {"X-From": "9.9.9.9"}), src("127.0.0.1", {"X-From": "9.9.9.9"}), src("192.168.1.9", {})) == ("192.168.1.9", "relay 9.9.9.9", "192.168.1.9"))
    # ---------- 6. sizes, counts, logs, headers, films ----------
    with part("6"):
        up = lambda **k: ask("POST", "/phone/upload/start", {"video": A, "name": "a.mp4", "size": 10, "need": "", **k}); L = [up(size=s)[0] for s in (PA.FILE + 1, 1 << 80, -1, 0, "x", None, 1e400, [])]; t("6a the size of an upload has an end, and has to be a size", L == [400] * 8, L); L = [up(name=f"{k}.mp4")[0] for k in range(PA.OPEN + 2)]; t("6b so has the number of unfinished ones", L.count(200) <= PA.OPEN and L[-1] == 400 and 200 in L, L); [u.drop() for u in list(door.ups.values())]; PA.DAY, was = 3, PA.DAY; L = [send(f"d{k}.txt")[0] for k in range(5)]; PA.DAY = was; t("6c   ... and of files in a day", L == [200, 200, 200, 400, 400], L)
        h_ = {"host": f"127.0.0.1:{app.port}", "Content_Type": "application/json"}; T0 = time.time(); L = [raw(app.port, "POST", "/flow/skills", X_Key=k, Content_Length=n, **h_)[0] for k, n in (("wrong", 10 ** 10), (app.key, 10 ** 10), (app.key, -5), (app.key, "x"))]; t("6d the app's server looks at the key and the length before it reads a body", L == [403, 413, 413, 413] and time.time() - T0 < 5, (L, time.time() - T0))
        shut = []; took = []; D = type("D", (PA.Door,), {"__init__": lambda s: (setattr(s, "guard", threading.Lock()), setattr(s, "here", {}))[0], "shutdown_request": lambda s, r: shut.append(r)}); o = D(); up_ = PA.ThreadingHTTPServer.process_request; PA.ThreadingHTTPServer.process_request = lambda s, r, a: took.append(a)
        try: [o.process_request(k, ("10.0.0.5", k)) for k in range(PA.EACH + 5)]; o.process_request(0, ("10.0.0.6", 1))
        finally: PA.ThreadingHTTPServer.process_request = up_
        t("6e one place cannot take every connection of the door", len(shut) == 5 and took[-1][0] == "10.0.0.6", (len(shut), len(took)))
        out = io.StringIO(); state_ = door.state; door.state = lambda: 1 / 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out): c = raw(door.port, "GET", f"/phone/state?ticket={mark}&token={TOKEN}", X_Phone=TOKEN)[0]; raw(door.port, "GET", f"/{mark}%0d%0a", X_Phone=TOKEN); raw(app.port, "GET", f"/?key={mark}", host=f"127.0.0.1:{app.port}")
        door.state = state_; days = "".join(open(os.path.join(diary.LOGS, x), encoding="utf-8").read() for x in os.listdir(diary.LOGS) if x.endswith(".jsonl")); t("6f a request that breaks is written down without its token, its ticket or its code", c == 500 and "ZeroDivisionError" in out.getvalue() and not any(x in out.getvalue() + days for x in (mark, TOKEN, app.key, link.d["secret"], link.d["key"])), out.getvalue()[-400:])
        c, h, _ = raw(door.port, "GET", "/phone/state%0d%0aSet-Cookie:%20a=b", X_Phone=TOKEN); c2, h2, _ = raw(door.port, "GET", f"/phone/poster?video=%0d%0aSet-Cookie:%20a=b", X_Phone=TOKEN); t("6g no header is ever made of what a request says", "Set-Cookie" not in h + h2 and c == 404 and c2 == 400, (h, h2)); t("  ... the name of a phone is plain text", PA.phone_name("Mozilla (Linux; Android 16; Pi\x07xel\r\n 9 Build)") in ("Pixel 9", "Pixel  9"))
        film = os.path.join(WORK, "film.mp4"); subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "lavfi", "-i", "color=c=gray:s=64x64:d=1:r=10", "-pix_fmt", "yuv420p", film], check=True); lure = os.path.join(WORK, "lure.mp4"); open(lure, "w").write("ffconcat version 1.0\nfile 'film.mp4'\n"); ra = app.flows.run(f"projects/{A}"); app.flows.add(ra, [film, lure]); M = {m["name"]: m["length"] for m in ra.d["materials"]}; t("6h a \"film\" that is a list of other files is not followed; a real one is read as before", M.get("film.mp4") == 1.0 and not M.get("lure.mp4") and door.copies.length(lure) == 0 and door.copies.length(film) == 1.0, M)
    t("no other machine was called in the whole check", not CALLED, CALLED[:5])
except Exception as e: import traceback; traceback.print_exc(); bad += 1; print("FAIL", "the check broke off:", repr(e))
finally:
    if app: door.close(); app.flows.end(); app.shut(); main.shutdown()
    for p in P: p.kill(); p.wait()
    time.sleep(0.5); away(T)
print(f"{ok} passed, {bad} failed"); sys.stdout.flush(); os._exit(1 if bad else 0)
