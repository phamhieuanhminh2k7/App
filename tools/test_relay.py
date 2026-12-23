# Free check of the way from outside: phone -> relay (relay/relay.py) -> the PC's link (engine/phone_link.py) -> the phone door, all on 127.0.0.1 with own
# ports. First with a stand-in door in a program of its own, then once with the REAL door (engine/phone_app.py) started as tools/test_phone.py does it.
# No model, nothing paid, no sound; nothing leaves this PC (the sending of notifications is a stand-in that writes them into a file).
#   python tools/test_relay.py            about two minutes; needs 250 MB of disk for a moment
import os, re, sys, json, time, glob, shutil, socket, hashlib, secrets, tempfile, threading, subprocess, http.client, urllib.parse, ctypes
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [os.path.join(APP, "engine"), os.path.join(APP, "relay"), HERE]
MB = 1 << 20

# ---------- the parts that run as programs of their own ----------
def run_relay(port, home):
    import relay, push
    class Stand:                                                              # in place of the push services
        def __init__(self, home, contact): self.key, self.problem, self.f = "stand-in-key", "", os.path.join(home, "pushed.txt")
        def send(self, sub, words):
            if sub["endpoint"].endswith("/gone"): return "gone"
            with open(self.f, "a", encoding="utf-8") as h: h.write(json.dumps({"to": sub["endpoint"], **words}) + "\n")
            return "sent"
    push.Push = Stand; relay.main(["--port", str(port), "--home", home])
class Fake(BaseHTTPRequestHandler):
    """the stand-in door: it answers the same routes in the same way, with nothing behind them"""
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def give(self, b, code=200, **h):
        b = b if isinstance(b, bytes) else json.dumps(b).encode(); self.send_response(code); [self.send_header(k.replace("_", "-"), v) for k, v in h.items()]; self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        p = self.server.phone; u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query)); p.seen.append(self.path)
        if u.path == "/": return self.give(b"<p>page of " + p.name.encode(), Content_Type="text/html")
        if u.path == "/phone/preview" and q.get("ticket") != "good" or u.path == "/phone/state" and self.headers.get("X-Phone") != p.token: return self.give(b"no", 401)
        if u.path == "/phone/state": return self.give(p.state() | {"name": p.name, "seen": len(p.seen)}, Content_Type="application/json")
        if u.path == "/phone/preview":
            n = os.path.getsize(p.file); m = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range") or ""); a, b = (int(m[1]), int(m[2]) if m[2] else n - 1) if m else (0, n - 1); self.send_response(206 if m else 200); self.send_header("Content-Length", str(b - a + 1)); m and self.send_header("Content-Range", f"bytes {a}-{b}/{n}"); self.end_headers()
            with open(p.file, "rb") as f:
                f.seek(a); left = b - a + 1
                while left: x = f.read(min(left, 1 << 18)); self.wfile.write(x); left -= len(x)
            return
        self.give(b"The PC does not know this.", 404)
    def do_PUT(self):
        p = self.server.phone; at = int(self.path.split("at=")[1]); b = self.rfile.read(int(self.headers["Content-Length"]))
        with open(p.file, "ab") as f: have = f.tell(); ok = have == at and self.headers.get("X-Phone") == p.token; ok and f.write(b)
        self.give({"have": have + len(b) * ok}, 200 if ok else 409, Content_Type="application/json")
class FakePhone:
    def __init__(self, home, name): self.home, self.name, self.token, self.file, self.d, self.seen = home, name, "token-of-" + name, os.path.join(home, "big.bin"), {"phones": [{"id": "p1"}]}, []; self.server = ThreadingHTTPServer(("127.0.0.1", 0), Fake); self.server.daemon_threads = True; self.server.handle_error = lambda *a: None; self.server.phone = self; self.port = self.server.server_address[1]; threading.Thread(target=self.server.serve_forever, daemon=True).start()
    def who(self, t):
        if t != self.token: raise ValueError("This phone is not paired with the PC.")
        return {"id": "p1"}
    def state(self):
        try: return json.load(open(os.path.join(self.home, "state.json"), encoding="utf-8"))
        except OSError: return {"videos": [], "inbox": []}
def run_pc(relay, home, name):
    import phone_link as PL
    PL.LOOK, PL.QUIET = 0.5, 6; os.makedirs(home, exist_ok=True); p = FakePhone(home, name); link = PL.Link(p); link.set(relay); print(json.dumps(link.view()), flush=True)
    for x in sys.stdin:                                                       # "view" asks how it stands; the end of the line ends it
        if x.strip() == "view": print(json.dumps(link.view()), flush=True)
    link.stop()
if len(sys.argv) > 2:
    if sys.argv[1] == "--relay": run_relay(int(sys.argv[2]), sys.argv[3])
    elif sys.argv[1] == "--pc": run_pc(*sys.argv[2:5])
    sys.exit()

# ---------- the check ----------
T = tempfile.mkdtemp(prefix="test_relay_"); os.environ["APP_NOTE"] = os.path.join(T, "state", "app.json");      # before the engine is read: it takes its folders from it
import phone_link as PL; ok = bad = 0; P = []
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, str(more)[:600], flush=True)
def wait(cond, s=20):
    t0 = time.time()
    while not cond() and time.time() - t0 < s: time.sleep(0.05)
    return bool(cond())
def free():
    with socket.socket() as s: s.bind(("127.0.0.1", 0)); return s.getsockname()[1]
def start(*a, **env): p = subprocess.Popen([sys.executable, os.path.abspath(__file__), *map(str, a)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8", env={**os.environ, **env}); P.append(p); return p
def ask_pc(p, what="view"): p.stdin.write(what + "\n"); p.stdin.flush(); return json.loads(p.stdout.readline())
def memory(p):
    """(now, the most ever) in MB, of a program we started"""
    class M(ctypes.Structure): _fields_ = [("cb", ctypes.c_ulong), ("faults", ctypes.c_ulong)] + [(n, ctypes.c_size_t) for n in ("peak", "now", "a", "b", "c", "d", "e", "f")]
    k = ctypes.WinDLL("kernel32"); k.K32GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong]; m = M(cb=ctypes.sizeof(M)); k.K32GetProcessMemoryInfo(int(p._handle), ctypes.byref(m), m.cb); return m.now / MB, m.peak / MB
class Between:
    """a wire between the PC and the relay that can be cut (everything ends, nobody gets through) or gone dead (nothing arrives, nobody is told)"""
    def __init__(self, to): self.to, self.cut, self.dead, self.L = to, False, False, []; self.s = socket.create_server(("127.0.0.1", 0)); self.port = self.s.getsockname()[1]; threading.Thread(target=self.run, daemon=True).start()
    def run(self):
        while True:
            a, _ = self.s.accept()
            if self.cut: a.close(); continue
            b = socket.create_connection(("127.0.0.1", self.to)); box = {"dead": False}; self.L.append((a, b, box))
            for x, y in ((a, b), (b, a)): threading.Thread(target=self.pump, args=(x, y, box), daemon=True).start()
    def pump(self, x, y, box):
        try:
            while d := x.recv(1 << 16):
                if box["dead"]: continue
                y.sendall(d)
        except OSError: pass
        if not box["dead"]:
            for s in (x, y):
                try: s.shutdown(socket.SHUT_RDWR)
                except OSError: pass
    def break_all(self):
        L, self.L = self.L, []
        for a, b, box in L:
            for s in (a, b):
                try: s.shutdown(socket.SHUT_RDWR)
                except OSError: pass
    def deaden(self):
        L, self.L = self.L, []
        for _, _, box in L: box["dead"] = True
def ask(v, how, path, body=None, token="", key=None, signed=True, host=None, away=None, raw=False, **head):
    """a phone somewhere -> (code, answer, headers). v: what the PC's settings page shows"""
    b = body if isinstance(body, bytes) else b"" if body is None else json.dumps(body).encode(); h = {"Host": host or urllib.parse.urlparse(v["address"]).netloc, "Content-Type": "application/json", **({"X-Phone": token} if token else {}), **{k.replace("_", "-"): x for k, x in head.items()}}
    if signed: at, once = int(time.time()), secrets.token_hex(16); h["X-Away"] = away or f"{at}.{once}.{PL.sign(key or v['key'], how, path, at, once, b)}"
    c = http.client.HTTPConnection("127.0.0.1", RP, timeout=60); c.request(how, path, b if b or how != "GET" else None, h); a = c.getresponse(); H = {k.lower(): x for k, x in a.getheaders()}
    if raw: return a, c, H
    x = a.read(); c.close(); return a.status, json.loads(x) if H.get("content-type", "").startswith("application/json") else x, H
def away(d):
    def again(fn, p, e):
        try: os.chmod(p, 0o700); fn(p)
        except OSError: pass
    for _ in range(40):
        os.path.exists(d) and shutil.rmtree(d, onexc=again)
        if not os.path.exists(d): return
        time.sleep(0.5)
    print("left behind:", d)
main = door = app = link = None; MADE = []
try:
    RP = free(); RH = os.path.join(T, "relay"); relay = start("--relay", RP, RH, RELAY_PING="1"); relay.stdout.readline(); wire = Between(RP); pushed = lambda: [json.loads(x) for x in open(os.path.join(RH, "pushed.txt"), encoding="utf-8")] if os.path.exists(os.path.join(RH, "pushed.txt")) else []
    pa = start("--pc", f"http://127.0.0.1:{wire.port}", os.path.join(T, "a"), "A"); pb = start("--pc", f"http://127.0.0.1:{RP}", os.path.join(T, "b"), "B"); A, B = json.loads(pa.stdout.readline()), json.loads(pb.stdout.readline()); up = lambda p: wait(lambda: ask_pc(p)["connected"], 15); KA, KB = "token-of-A", "token-of-B"
    # ---------- there and back ----------
    t("both PCs reach the relay by themselves", up(pa) and up(pb) and ask_pc(pa)["since"] > 0); s = lambda v=A, k=KA, **m: ask(v, "GET", "/phone/state", token=k, **m)
    c, a, _ = s(); t("a request goes phone, relay, PC and back", c == 200 and a["name"] == "A", (c, a)); c, a, _ = ask(A, "GET", "/", signed=False); t("the page itself comes the same way", c == 200 and a == b"<p>page of A", (c, a))
    T0 = time.time(); L = [s()[0] for _ in range(50)]; t(f"fifty more, {(time.time() - T0) * 20:.0f} ms each", L == [200] * 50, L); L = []; W = [threading.Thread(target=lambda: L.append(s()[0])) for _ in range(40)]; [x.start() for x in W]; [x.join() for x in W]; t("forty at the same moment", L == [200] * 40, L)
    # ---------- who may ----------
    n = s()[1]["seen"]; c, a, h = s(signed=False); t("the token alone is not enough: what the relay sees does not let it act as the phone", c == 403 and h["x-away"] == "key", (c, a, h)); t("  ... nor a wrong key, nor a signature for another request", s(key="AAAA-BBBB-CCCC-DDDD")[0] == 403 and ask(A, "POST", "/phone/do/approve", {"id": 1}, KA, away=(lambda at: f"{at}.{'0' * 16}.{PL.sign(A['key'], 'POST', '/phone/do/approve', at, '0' * 16, b'{}')}")(int(time.time())))[0] == 403)
    at = int(time.time()); x = f"{at}.{'1' * 16}.{PL.sign(A['key'], 'GET', '/phone/state', at, '1' * 16, b'')}"; t("  ... nor the same signed request a second time", s(away=x)[0] == 200 and s(away=x)[0] == 403); at -= 900; x = f"{at}.{'2' * 16}.{PL.sign(A['key'], 'GET', '/phone/state', at, '2' * 16, b'')}"; c, _, h = s(away=x); t("  ... nor an old one, and the phone is told the PC's time", c == 403 and re.fullmatch(r"clock \d+", h["x-away"]), h)
    t("  ... however the address is written", all(ask(A, "GET", p, token=KA, signed=False)[0] == 403 for p in ("/%70hone/state", "/phone%2Fstate", "//x/phone/state", "/phone/state/"))); t("  ... and the door never heard of any of these", s()[1]["seen"] == n + 2, n)
    c, a, _ = s(k=KB); t("the PC's own refusal of a wrong token comes through", c == 401, c)
    def knock(i, secret): c = http.client.HTTPConnection("127.0.0.1", RP, timeout=10); c.request("GET", "/relay/line", headers={"X-Relay-Id": i, "X-Relay-Secret": secret, "Upgrade": "phone-relay", "Connection": "Upgrade"}); a = c.getresponse(); return a.status
    ia = urllib.parse.urlparse(A["address"]).hostname.split(".")[0]; t("a wrong PC secret is refused, and so is none", knock(ia, secrets.token_urlsafe(32)) == 403 and knock(ia, "") == 403 and s()[1]["name"] == "A")
    n = ask(B, "GET", "/phone/state", token=KB)[1]["seen"]; [s() for _ in range(5)]; b = ask(B, "GET", "/phone/state", token=KB)[1]; t("two PCs do not see each other's requests", b["name"] == "B" and b["seen"] == n + 1 and s(v=B, k=KB)[1]["name"] == "B"); t("  ... and one PC's key does not fit the other", s(v=B, k=KB, key=A["key"])[0] == 403)
    c, a, _ = ask(A, "GET", "/", host="a" * 26 + ".localhost", signed=False); t("a PC that is not there: said in plain words", c == 503 and b"not connected" in a, (c, a)); t("nothing under another name", ask(A, "GET", "/", host="127.0.0.1", signed=False)[0] == 404)
    k = socket.create_connection(("127.0.0.1", RP)); k.sendall(f"POST /phone/do/x HTTP/1.1\r\nHost: {ia}.localhost\r\nTransfer-Encoding: chunked\r\nContent-Length: 5\r\n\r\n".encode()); t("a request of two lengths is refused", b" 400 " in k.recv(100)); k.close(); t("a body that is too large is refused", ask(A, "PUT", "/phone/upload/x?at=0", bytes(9 * MB), KA)[0] == 413)
    # ---------- 200 MB up, with the line cut on the way ----------
    m0 = memory(relay)[0], memory(pa)[0]; block, whole, have, size, cuts, again = os.urandom(4 * MB), hashlib.sha256(), 0, 200 * MB, 0, 0; T0 = time.time()
    while have < size:
        x = have.to_bytes(8, "big") + block[8:]; whole.update(x)
        if have in (40 * MB, 120 * MB): threading.Timer(0.005, wire.break_all).start(); cuts += 1
        for _ in range(8):
            try: c, a, _ = ask(A, "PUT", f"/phone/upload/u?at={have}", x, KA)
            except (OSError, http.client.HTTPException): c = 0
            if c in (200, 409): break                                         # 409: the piece had arrived, only the answer was lost
            again += 1; time.sleep(0.3)
        have = a["have"] if c in (200, 409) else have
        if c not in (200, 409): break
    f = os.path.join(T, "a", "big.bin"); sent = time.time() - T0
    with open(f, "rb") as h: got = hashlib.file_digest(h, "sha256").hexdigest()
    t(f"200 MB in pieces through the relay, the line cut {cuts} times on the way ({again} pieces sent again): every byte is right ({sent:.0f} s)", have == size and os.path.getsize(f) == size and got == whole.hexdigest(), (have, c)); m1 = memory(relay)[1], memory(pa)[1]; t(f"  ... with flat memory: the relay grew by {m1[0] - m0[0]:.0f} MB at the most, the PC's side by {m1[1] - m0[1]:.0f} MB", m1[0] - m0[0] < 30 and m1[1] - m0[1] < 60, (m0, m1))
    # ---------- a large film, in parts ----------
    film = "/phone/preview?video=v&ticket=good"; c, a, h = ask(A, "GET", film, signed=False, Range=f"bytes={150 * MB + 3}-{150 * MB + 999_999}")
    with open(f, "rb") as z: z.seek(150 * MB + 3); t("a part of a large film (Range), opened with its ticket", c == 206 and a == z.read(len(a)) and len(a) == 999_997 and h["content-range"] == f"bytes {150 * MB + 3}-{150 * MB + 999_999}/{size}", (c, h))
    t("  ... without a ticket the PC refuses", ask(A, "GET", "/phone/preview?video=v", signed=False)[0] == 401)
    a, c, h = ask(A, "GET", film, signed=False, raw=True); x = hashlib.sha256()
    while d := a.read(1 << 18): x.update(d)
    c.close(); t("  ... the whole of it", x.hexdigest() == got); L = [ask(A, "GET", film, signed=False, raw=True) for _ in range(6)]; [z[0].read(1000) for z in L]; time.sleep(2); m2 = memory(relay)[1], memory(pa)[1]; t(f"six viewers that stop looking do not fill the memory (relay {m2[0] - m0[0]:.0f} MB, PC {m2[1] - m0[1]:.0f} MB above the start)", m2[0] - m0[0] < 40 and m2[1] - m0[1] < 70, m2); t("  ... and others still get their answer", s()[0] == 200); [z[1].close() for z in L]
    # ---------- the PC's connection ----------
    wire.cut = True; wire.break_all(); time.sleep(1); c = s()[0]; t("the PC's line is cut and stays cut: the phone is told", c == 503 and ask_pc(pa)["connected"] is False, c); wire.cut = False; T0 = time.time(); t("it heals by itself and the next request works", wait(lambda: s()[0] == 200, 40)); print(f"      back after {time.time() - T0:.0f} s"); L = ask_pc(pa); t("  ... and the settings page says since when", L["connected"] and time.time() - L["since"] < 45, L)
    wire.cut = True; wire.break_all(); time.sleep(0.3); wire.cut = False; t("a short cut is not even noticed: the relay waits for the PC", s()[0] == 200)
    time.sleep(3); wire.deaden(); T0 = time.time(); t("a line that went dead without a word (a PC that slept): it heals too", wait(lambda: s()[0] == 200, 40)); print(f"      back after {time.time() - T0:.0f} s (with pings every second)")
    # ---------- notifications ----------
    J = lambda S: (json.dump(S, open(os.path.join(T, "a", "new.json"), "w", encoding="utf-8")), os.replace(os.path.join(T, "a", "new.json"), os.path.join(T, "a", "state.json"))); I = lambda i, kind, title, text="", **m: {"id": i, "video": "v1", "kind": kind, "title": title, "text": text, "open": True, **m}; V = [{"id": "v1", "title": "Minecraft Recipes Are Broken"}]
    J({"videos": V, "inbox": [I("old", "question", "Old?")]}); sub = lambda e="1": {"subscription": {"endpoint": "https://fcm.googleapis.com/" + e, "keys": {"p256dh": "x", "auth": "y"}}}
    t("the phone can ask for the relay's key", ask(A, "GET", "/relay/push", signed=False)[1] == {"key": "stand-in-key"}); t("only a paired phone can ask to be told", ask(A, "POST", "/phone/do/push", sub(), "nonsense")[0] == 401 and ask(A, "POST", "/phone/do/push", sub(), KA, signed=False)[0] == 403); c, a, _ = ask(A, "POST", "/phone/do/push", sub(), KA); t("  ... and then it is written down on the PC", c == 200 and ask_pc(pa)["notify"] == 1, (c, a))
    J({"videos": V, "inbox": [I("n5", "told", "The video is finished"), I("n4", "approve", "The script v2 waits for your approval"), I("n3", "told", "Filmer says", "hm"), I("n2", "give", "Idea is missing"), I("n1", "question", "Button", "How big should the button look?\n- Big", choices=["Big"]), I("old", "question", "Old?")]}); wait(lambda: len(pushed()) >= 3, 8); time.sleep(1.5); L = pushed()
    t("the title is the real question, the body the video's name, each once, the oldest first", [(x["title"], x["body"], x["open"]) for x in L] == [("How big should the button look?", V[0]["title"], "notifications/n1"), ("Approve the script v2?", V[0]["title"], "notifications/n4"), ("The video is finished", V[0]["title"], "notifications/n5")], L)
    def notify(tag): c = http.client.HTTPConnection("127.0.0.1", RP); d = json.load(open(os.path.join(T, "a", "link.json"), encoding="utf-8")); c.request("POST", "/relay/notify", json.dumps({"to": [sub("twice")["subscription"]], "title": "Again?", "body": "b", "tag": tag, "open": "notifications/x"}).encode(), {"X-Relay-Id": ia, "X-Relay-Secret": d["secret"]}); a = c.getresponse(); return a.status, json.loads(a.read())
    t("a PC that did not hear the relay's answer asks again: the phone rings once", notify("t1") == notify("t1") == (200, {"sent": 1, "gone": [], "bad": []}) and len([x for x in pushed() if x["title"] == "Again?"]) == 1, pushed()[-2:])
    ask(A, "POST", "/phone/do/push", {"off": True}, KA); n = len(pushed()); J({"videos": V, "inbox": [I("n7", "question", "While it was off?")]}); time.sleep(1.5); ask(A, "POST", "/phone/do/push", sub(), KA); time.sleep(1.5); a = len(pushed()); J({"videos": V, "inbox": [I("n8", "question", "After it was on again?"), I("n7", "question", "While it was off?")]}); wait(lambda: len(pushed()) > a, 6); time.sleep(1)
    t("switched off, nothing is told; switched on again, what came meanwhile does not ring all at once", a == n and [x["title"] for x in pushed()[n:]] == ["After it was on again?"], pushed()[n:])
    ask(A, "POST", "/phone/do/push", sub("gone"), KA); J({"videos": V, "inbox": [I("n6", "permission", "Filmer stopped")]}); t("a phone that does not want it any more is forgotten", wait(lambda: ask_pc(pa)["notify"] == 0, 8))
    t("nobody can send in a PC's name without its secret", (lambda c: (c.request("POST", "/relay/notify", b'{"to":[]}', {"X-Relay-Id": ia, "X-Relay-Secret": "x" * 43}), c.getresponse().status)[1])(http.client.HTTPConnection("127.0.0.1", RP)) == 403)
    import push
    t("notifications go to the push services and nowhere else", push.known("https://web.push.apple.com/x") and not any(map(push.known, ("http://fcm.googleapis.com/x", "https://127.0.0.1/x", "https://fcm.googleapis.com.evil.example/x", "https://evilpush.apple.com.x/", "https://push.apple.com:8443/"))))
    if push.ec:
        mine = push.ec.derive_private_key(int.from_bytes(push.un64("yfWPiYE-n46HLnH0KqZOF1fJJU3MYrct3AELtAQ-oRw"), "big"), push.ec.SECP256R1())
        t("the locking of a notification: the example of RFC 8291", push.b64(push.lock(b"When I grow up, I want to be a watermelon", "BCVxsr7N_eNgVRqvHtD0zTZsEc6-VV-JvLexhqUzORcxaOzi6-AYWXvTBHm4bjyPjs7Vd8pZGH6SRpkNtoIAiw4", "BTBZMqHH6r4Tts7J_aSIgg", mine, push.un64("DGv6ra1nlYgDCS1FRnbzlw"))) == "DGv6ra1nlYgDCS1FRnbzlwAAEABBBP4z9KsN6nGRTbVYI_c7VJSPQTBtkgcy27mlmlMoZIIgDll6e3vCYLocInmYWAmS6TlzAC8wEqKK6PBru3jl7A_yl95bQpu6cVPTpK4Mqgkf1CXztLVBSt2Ks3oZwbuwXPXLWyouBWLVWGNWQexSgSxsj_Qulcy4a-fN")
    else:
        rp = free(); real_ = subprocess.Popen([sys.executable, os.path.join(APP, "relay", "relay.py"), "--port", str(rp), "--home", os.path.join(T, "relay2")], stdout=subprocess.PIPE, text=True); P.append(real_); real_.stdout.readline(); c = http.client.HTTPConnection("127.0.0.1", rp); c.request("GET", "/relay/push"); a = c.getresponse(); b = a.read(); t("the real relay without that package says in plain words that it cannot send", a.status == 503 and b"cannot send notifications yet" in b, b)
        print("NOT RUN  the real sending of notifications: the Python package cryptography is not installed here")
    for x in (pa, pb): x.stdin.close(); x.wait(10)
    # ---------- the real door, started as tools/test_phone.py starts it ----------
    print("--- the real phone door"); note = os.path.join(T, "state", "app.json"); os.makedirs(os.path.dirname(note), exist_ok=True); os.makedirs(os.path.join(T, "work"), exist_ok=True)
    os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=note, PHONE_BIND="127.0.0.1", HEAVY_LOCK=os.path.join(T, "heavy.lock"), LEARN_WAIT="600", FLOW_STAND_IN_WAIT="1.5")
    json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8")); json.dump({"writer.0": "=== script ===\nThe line.\n=== question for the owner: opening ===\nWhich opening?\n- The number first\n- The fall first\nMy guess: The number first"}, open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8"))
    import app as AP, flow_skill as FS
    AP.Info.ask = lambda self: None; p = free(); main = AP.Server(("127.0.0.1", p), AP.Answer); assert AP.places.PROJECTS.startswith(T); app = AP.Answer.app = AP.App(p)
    threading.Thread(target=main.serve_forever, daemon=True).start(); door = app.phone; FS.new("Relay Shorts", {"resources": [{"id": "idea", "name": "Idea", "type": "variable"}, {"id": "clip", "name": "The recording", "type": "variable", "kind": "video"}, {"id": "script", "name": "The script", "gate": True}, {"id": "shots", "name": "Shots"}], "agents": [{"id": "writer", "name": "Script writer", "model": "opus", "reads": ["idea"], "steps": [{"works": ["write"], "gives": ["script"]}], "x": 0}, {"id": "filmer", "name": "Filmer", "model": "sonnet", "reads": ["script"], "steps": [{"works": ["film"], "gives": ["shots"]}], "x": 300}]}); FS.new("Yes Shorts", {"resources": [{"id": "idea", "name": "Idea", "type": "variable"}, {"id": "script", "name": "The script", "gate": True}], "agents": [{"id": "writer", "name": "Script writer", "model": "opus", "reads": ["idea"], "steps": [{"works": ["write"], "gives": ["script"]}], "x": 0}]})
    door.hand({"do": "on"}); link = door.link; PL.LOOK = 0.5; t("without an address the way through a relay is off", door.view()["link"]["on"] is False and door.view()["link"]["open"] == "")
    try: door.hand({"do": "renew"}); x = ""
    except Exception as e: x = str(e)
    t("without a relay there is no key to renew", x == "There is no relay.", x)
    try: door.hand({"do": "relay", "relay": "http://relay.example"}); x = False
    except AP.check.Refused as e: x = str(e)
    t("the settings refuse a relay outside this PC without https, in plain words", x == "A relay outside this PC must have an https address.", x); door.hand({"do": "relay", "relay": f"127.0.0.1:{RP}"}); V = link.view(); t("the real door is open and its link connects", wait(lambda: door.view()["link"]["connected"], 15) and time.time() - door.view()["link"]["since"] < 20, link.view())
    c, a, _ = ask(V, "GET", "/", signed=False); t("design H comes through the relay, told where it is", c == 200 and b"boot.js" in a and b"app.js" in a and ask(V, "GET", "/api.js", signed=False)[0] == 200 and ask(V, "GET", "/sw.js", signed=False)[2]["content-type"].startswith("text/javascript"), c); c, a, h = ask(V, "GET", "/manifest.json", signed=False); t("  ... and can go on the home screen", c == 200 and h["content-type"] == "application/manifest+json" and json.loads(a)["start_url"] == "/", (c, h))
    code = door.code["code"]; t("the right code without the key pairs nobody", ask(V, "POST", "/phone/do/pair", {"code": code}, signed=False)[0] == 403 and not door.d["phones"]); c, a, _ = ask(V, "POST", "/phone/do/pair", {"code": code}, User_Agent="Mozilla/5.0 (iPhone; CPU iPhone OS 19_0 like Mac OS X)"); K = a["token"]; t("paired from outside", c == 200 and door.view()["phones"][0]["name"] == "iPhone", a)
    do = lambda what, **a: ask(V, "POST", f"/phone/do/{what}", a, K); state = lambda: ask(V, "GET", "/phone/state", token=K)[1]; c, a, _ = do("new_video", project="relay_shorts", title="From far away"); MADE.append(a["video"]); vid = a["video"]; t("a new video from outside", c == 200 and [v["title"] for v in state()["videos"]] == ["From far away"], a); titles = lambda: [x["title"] for x in pushed() if x["to"].endswith("/real")]
    t("this phone wants to be told", do("push", **sub("real"))[0] == 200); data = os.urandom(9_000_000); c, u, _ = ask(V, "POST", "/phone/upload/start", {"video": vid, "name": "round 14.mp4", "size": len(data), "need": "clip"}, K); have = u["have"]
    while c == 200 and have < len(data): c, a, _ = ask(V, "PUT", f"/phone/upload/{u['id']}?at={have}", data[have:have + 4 * MB], K); have = a["have"]
    r = app.flows.run("projects/" + vid); t("a file from outside is a material of the video, byte for byte", c == 200 and open(r.d["materials"][0]["path"], "rb").read() == data, (c, a)); x = next(x for x in state()["inbox"] if x.get("needs") == "idea"); do("answer", id=x["id"], text="How many blocks?"); do("run", video=vid)
    t("the run waits for him, and the phone is told with the real question", wait(lambda: {x["title"] for x in pushed() if x["to"].endswith("/real")} >= {"Approve the script?", "Which opening?"}, 30) and all(x["body"] == "From far away" for x in pushed() if x["to"].endswith("/real")), pushed()[-4:]); x = next(x for x in state()["inbox"] if x["kind"] == "approve" and x["open"]); c, a, _ = do("approve", id=x["id"])
    t("his yes from outside finishes the video", c == 200 and wait(lambda: state()["videos"][0]["state"] == "done"), a); t("  ... and he is told that it is finished", wait(lambda: pushed()[-1]["title"] == "The video is finished", 15), pushed()[-1:])
    c, a, _ = do("new_video", project="yes_shorts", title="One yes"); MADE.append(a["video"]); one = a["video"]; x = next(x for x in state()["inbox"] if x["video"] == one and x.get("needs") == "idea"); do("answer", id=x["id"], text="What?"); do("run", video=one); wait(lambda: sum(x["body"] == "One yes" for x in pushed()) == 2, 20); x = next(x for x in state()["inbox"] if x["video"] == one and x["kind"] == "approve" and x["open"]); do("approve", id=x["id"]); time.sleep(4)
    t("a video that is finished with his own yes on the phone is no news: no notification", next(v for v in state()["videos"] if v["id"] == one)["state"] == "done" and titles().count("The video is finished") == 1 and [x["title"] for x in pushed() if x["body"] == "One yes"] in (["Which opening?", "Approve the script?"], ["Approve the script?", "Which opening?"]), pushed()[-4:])
    L = pushed(); t("nothing was told twice, and nothing about what was missing before the start", len({x["tag"] for x in L if x["to"].endswith("/real")}) == len([x for x in L if x["to"].endswith("/real")]) and not any("missing" in x["title"] for x in L), L)
    t("unpaired: out, and told nothing more", do("unpair")[0] == 200 and ask(V, "GET", "/phone/state", token=K)[0] == 401 and not link.wanting()); link.set(""); t("no relay address: off", wait(lambda: ask(V, "GET", "/", signed=False)[0] == 503, 12) and not link.view()["on"]); link.set(f"http://127.0.0.1:{RP}"); link.stop()
    try: link.set("http://relay.example"); x = False
    except ValueError: x = True
    t("a relay outside this PC must have https", x)
except Exception: import traceback; traceback.print_exc(); bad += 1; print("FAIL", "the check broke off")
finally:
    link and link.stop(); door and door.close(); main and (app.flows.end(), app.shut(), main.shutdown())
    for p in P:
        if p.poll() is None: p.kill()
        p.wait()
    time.sleep(0.5)
    for d in [T]: away(d)
print(f"{ok} passed, {bad} failed"); sys.stdout.flush(); os._exit(1 if bad else 0)
