# The PC's side of the relay (relay/relay.py): lets a paired phone reach the phone door (engine/phone_app.py) from anywhere. OFF unless a relay address is
# set. It calls OUT and keeps a few lines open, so nothing is opened at home; each request that comes on a line is asked at the door on 127.0.0.1 and the
# answer goes back as it comes. A line that breaks is opened again by itself.
#   What the relay may not do: everything under /phone/ that comes this way must be signed (X-Away) with a key made here, which the phone gets in the part
#   of the address after "#" (never sent anywhere) or typed by hand. So the token and the code, which the relay does see, are worth nothing to it.
#   phone: the door's Phone (uses .home, .server, .port, .who(token), .d["phones"], .state(), and .told() when the connection comes or goes). Kept in its home: link.json (relay, secret, key, the phones that want
#   notifications, what they were told).
import os, sys, ssl, hmac, json, time, base64, socket, hashlib, secrets, threading, http.client
from urllib.parse import urlparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import safe
IDLE, MOST, BODY, WINDOW = 4, 16, 8 << 20, 300                                # free lines kept open; lines at most; the largest body; how old a signature may be, in seconds
PASS = ("x-phone", "content-type", "range", "if-range", "user-agent", "x-from"); HOP = {"connection", "keep-alive", "transfer-encoding", "content-length", "server", "date"}
MANY = 5000                                                                   # how many notifications are remembered as told
QUIET, LOOK = 50, 8                                                           # a line on which no ping came for so long is dead; seconds between two looks for news

def ident(secret): return base64.b32encode(hashlib.sha256(b"phone relay " + secret.encode()).digest()).decode().lower()[:26]      # the same as in relay.py
def new_key(): return "-".join("".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(4)) for _ in range(4))
def plain(key): return "".join(c for c in str(key).upper() if c.isalnum())
def sign(key, how, path, at, once, body): return hmac.new(plain(key).encode(), "\n".join((how, path, str(at), once, hashlib.sha256(body).hexdigest())).encode(), "sha256").hexdigest()
class Refused(Exception):
    def __init__(self, code, what, away=""): super().__init__(what); self.code, self.away = code, away

class Link:
    def __init__(self, phone):
        self.phone, self.file, self.guard = phone, os.path.join(phone.home, "link.json"), threading.RLock(); d = safe.read_json(self.file, {}) or {}; self.d = {"relay": "", "secret": secrets.token_urlsafe(32), "key": new_key(), "push": [], "told": None, **d}
        self.on = 0; self.lines = {}; self.connected, self.since, self.problem, self.notices = False, 0, "", ""; self.once, self.born, self.stopped = {}, time.time(), threading.Event()
    def save(self):
        with self.guard: os.makedirs(self.phone.home, exist_ok=True); safe.write_json(self.file, self.d)
    # ---------- on and off ----------
    def set(self, relay):
        """the address of a relay from the settings; "" turns this off"""
        a = str(relay or "").strip().rstrip("/"); a = a if "://" in a or not a else ("http://" if a.split(":")[0] in ("127.0.0.1", "localhost") else "https://") + a
        if a:
            u = urlparse(a)
            try: port = u.port != 0
            except ValueError: port = False
            if not port or u.scheme not in ("http", "https") or not u.hostname or u.path or u.query or u.fragment or u.username or any(c.isspace() for c in a): raise ValueError("This is not the address of a relay.")
            if u.scheme == "http" and u.hostname not in ("127.0.0.1", "localhost"): raise ValueError("A relay outside this PC must have an https address.")
        self.stop(); self.d["relay"] = a; self.save(); self.start()
    def renew(self): self.d["key"] = new_key(); self.save()                   # every phone has to be given the new key
    def start(self):
        with self.guard:
            if self.on or not self.d["relay"] or not self.phone.server: return      # the door is shut: nothing to reach
            self.save(); self.on += 1; self.stopped = threading.Event(); self.born = time.time(); mine = self.stopped
        for _ in range(IDLE): self.more(mine)
        threading.Thread(target=self.look, args=(mine,), daemon=True).start()
    def stop(self):
        with self.guard: self.on = 0; self.stopped.set(); L = [s for s, _ in self.lines.values() if s]; self.lines = {}
        for s in L: shut(s)
        self.mark(False, "")
    def mark(self, on, problem=None):
        """never called with the guard held: the settings page is told, and that asks the door"""
        with self.guard:
            was = self.connected, self.problem
            if on != self.connected: self.connected, self.since = on, time.time()
            if problem is not None: self.problem = problem
            new = was != (self.connected, self.problem)
        if new and hasattr(self.phone, "told"): self.phone.told()
    def address(self):
        if not self.d["relay"]: return ""
        u = urlparse(self.d["relay"]); h = "localhost" if u.hostname == "127.0.0.1" else u.hostname; return f"{u.scheme}://{ident(self.d['secret'])}.{h}" + (f":{u.port}" if u.port else "")
    def view(self):
        """for the settings page of the PC. open: the address a phone opens once, with the key in the part that is never sent"""
        with self.guard: return {"relay": self.d["relay"], "on": bool(self.on), "connected": self.connected, "since": self.since, "problem": self.problem, "address": self.address(), "key": self.d["key"], "open": f"{self.address()}/#key={self.d['key']}" if self.d["relay"] else "", "notify": len(self.wanting()), "notices": self.notices}
    # ---------- the lines ----------
    def more(self, mine):
        with self.guard:
            if mine.is_set() or len(self.lines) >= MOST: return
            t = threading.Thread(target=self.hold, args=(mine,), daemon=True); self.lines[t] = (None, False); t.start()
    def put(self, mine, s, busy):
        with self.guard:
            if mine.is_set(): raise OSError("off")
            self.lines[threading.current_thread()] = (s, busy)
    def idle(self): return sum(not b for _, b in self.lines.values())
    def dial(self):
        u = urlparse(self.d["relay"]); s = socket.create_connection((u.hostname, u.port or (443 if u.scheme == "https" else 80)), timeout=15)
        try:
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            if u.scheme == "https": s = ssl.create_default_context().wrap_socket(s, server_hostname=u.hostname)
            s.sendall(f"GET /relay/line HTTP/1.1\r\nHost: {u.netloc}\r\nConnection: Upgrade\r\nUpgrade: phone-relay\r\nX-Relay-Id: {ident(self.d['secret'])}\r\nX-Relay-Secret: {self.d['secret']}\r\n\r\n".encode())
            f = s.makefile("rb"); a = f.readline(1000).decode("latin-1").split(" ", 2); n = 0
            while (x := f.readline(4000)).strip():
                if x.lower().startswith(b"content-length:"): n = min(2000, int(x.split(b":")[1]))
            if len(a) < 2 or a[1] != "101": raise Refused(int(a[1]) if len(a) > 1 and a[1].isdigit() else 0, f.read(n).decode("utf-8", "replace") or "The relay did not answer.")
            return s, f
        except BaseException: s.close(); raise
    def hold(self, mine):
        """one line, for as long as it is needed"""
        me, fails = threading.current_thread(), 0
        while not mine.is_set():
            s = None
            try:
                s, f = self.dial(); self.put(mine, s, False); self.mark(True, ""); fails = 0; s.settimeout(QUIET)
                while True:
                    x = f.readline(1 << 17)
                    if not x.endswith(b"\n"): break
                    q = json.loads(x)
                    if "ping" in q: s.sendall(b'{"pong":1}\n'); continue
                    self.put(mine, s, True); s.settimeout(120); self.idle() < 2 and [self.more(mine) for _ in range(2)]
                    s.sendall(b'{"got":1}\n'); self.serve(q, f, s); s.settimeout(QUIET)
                    if self.idle() >= IDLE: break                            # enough others are free
                    self.put(mine, s, False)
            except Refused as e: fails = 6; self.mark(self.connected, str(e))
            except (OSError, ValueError, KeyError) as e: s or self.mark(self.connected, "The relay cannot be reached.")
            except Exception as e: print("phone link:", repr(e), flush=True)
            if s: shut(s)
            with self.guard:
                if me in self.lines: self.lines[me] = (None, False)
                gone = not mine.is_set() and not any(x for x, _ in self.lines.values()); over = mine.is_set() or self.idle() > IDLE
                if over: self.lines.pop(me, None)
            if gone: self.mark(False)
            if over: return
            fails += 1; mine.wait(min(30, 0.25 * 2 ** min(fails, 7)) * (0.7 + secrets.randbelow(60) / 100))
    # ---------- one request ----------
    def serve(self, q, f, s):
        n = int(q["length"]); how, path = q["method"], q["path"]; H = {k.lower(): v for k, v in q["headers"].items()}
        if not 0 <= n <= BODY: raise ValueError("too large")
        body = f.read(n)                                                      # at most 8 MB; it is handed on only when it is whole and its signature is right
        if len(body) < n: raise OSError("cut off")
        try:
            what = self.check(how, path, H, body)
            if what == "do/push" and how == "POST": return answer(s, 200, [("Content-Type", "application/json")], json.dumps(self.want(H.get("x-phone"), json.loads(body or b"{}"))).encode())
        except Refused as e: return answer(s, e.code, [("Content-Type", "text/plain; charset=utf-8"), ("Cache-Control", "no-store"), *([("X-Away", e.away)] if e.away else [])], str(e).encode())
        c = http.client.HTTPConnection("127.0.0.1", self.phone.port, timeout=100)
        try:
            try: c.request(how, path, body if n or how in ("POST", "PUT") else None, {k: v for k, v in H.items() if k in PASS and (k != "x-phone" or what is not None)}); a = c.getresponse()
            except (OSError, http.client.HTTPException): return answer(s, 503, [("Content-Type", "text/plain; charset=utf-8")], b"The app on the PC does not answer.")
            m = 0 if a.status in (204, 304) else a.length
            if m is None: return answer(s, 503, [("Content-Type", "text/plain; charset=utf-8")], b"The app on the PC does not answer.")
            say(s, {"status": a.status, "headers": [(k, v) for k, v in a.getheaders() if k.lower() not in HOP], "length": m})
            while m > 0:
                x = a.read(min(m, 1 << 16))
                if not x: raise OSError("the door stopped in the middle")
                s.sendall(x); m -= len(x)
        finally: c.close()
    def check(self, how, path, H, body):
        """-> the part after /phone/, or None for the page's own files. The path is read exactly as the door reads it (safe.address), and what can be read in two ways goes no further"""
        if how not in ("GET", "POST", "PUT", "OPTIONS"): raise Refused(403, "The PC does not know this.")
        try: part = safe.address(path)
        except safe.Crooked as e: raise Refused(403, str(e))
        if part[0].lower() != "phone": return None
        what = "/".join(part[1:])
        if how == "OPTIONS" or how == "GET" and what in ("preview", "poster") and not H.get("x-phone"): return what      # a picture or a film with its ticket: the door looks at that
        try: at, once, mac = H.get("x-away", "").split("."); t = int(at)
        except ValueError: raise Refused(403, "This phone needs the key that the PC shows in its settings.", "key")
        if not 8 <= len(once) <= 64 or not hmac.compare_digest(sign(self.d["key"], how, path, at, once, body).encode(), mac.encode()): raise Refused(403, "The key on this phone is not the one the PC shows in its settings.", "key")
        now = time.time()
        with self.guard:
            self.once = {k: u for k, u in self.once.items() if u > now}
            if abs(now - t) > WINDOW or t < self.born - 1: raise Refused(403, "The clocks of the phone and the PC differ too much.", f"clock {int(now)}")
            if once in self.once: raise Refused(403, "This request was already used.")
            self.once[once] = t + WINDOW + 1
        return what
    # ---------- notifications ----------
    def want(self, token, a):
        """this phone wants to be told ({subscription}), or not any more ({off: true})"""
        try: me = self.phone.who(token)["id"]
        except Exception as e: raise Refused(getattr(e, "code", 401), str(e))
        s = a.get("subscription") or {}; k = s.get("keys") or {}
        if not a.get("off") and not (str(s.get("endpoint", "")).startswith("https://") and len(str(s["endpoint"])) < 2000 and k.get("p256dh") and k.get("auth")): raise Refused(400, "This is not a subscription.")
        first = not a.get("off") and not self.wanting(); there = [x["id"] for x in self.phone.state()["inbox"]] if first else []
        with self.guard:
            self.d["push"] = [x for x in self.d["push"] if x["phone"] != me] + ([] if a.get("off") else [{"phone": me, "sub": {"endpoint": s["endpoint"], "keys": {"p256dh": str(k["p256dh"])[:200], "auth": str(k["auth"])[:100]}}}])
            if first: self.d["told"] = list(dict.fromkeys([*(self.d["told"] or []), *there]))[-MANY:]      # nobody was told until now: what is there already is not news
            self.save()
        return {"ok": True}
    def wanting(self): P = {p["id"] for p in self.phone.d["phones"]}; return [x["sub"] for x in self.d["push"] if x["phone"] in P]      # a phone that was removed is told nothing more
    def look(self, mine):
        """looks for new things that wait for him, and videos that are finished, while a phone wants to be told"""
        while not mine.wait(LOOK):
            try:
                if self.connected and self.wanting(): self.tell()
            except Exception as e: print("phone link: notifications", repr(e), flush=True)
    def skip(self, ids):
        """these are no news: he caused them himself"""
        with self.guard:
            new = [i for i in ids if self.d["told"] is not None and i not in self.d["told"]]
            if new: self.d["told"] = (self.d["told"] + new)[-MANY:]; self.save()
    def tell(self):
        young = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time() - 1)); S = self.phone.state(); T = {v["id"]: v["title"] for v in S["videos"]}
        for x in reversed(S["inbox"]):                                        # the oldest first
            if x["id"] in self.d["told"] or x.get("at", "") > young: continue     # one that is this new waits for the next look: skip() may still come
            title = words(x) if x.get("open") and not x.get("aside") else ""
            if title:
                to = self.wanting(); c, a = self.post({"to": to, "title": title, "body": T.get(x["video"], ""), "tag": x["id"], "open": f"notifications/{x['id']}"})
                if c != 200: self.notices = a if isinstance(a, str) else "The relay did not take a notification."; return      # tried again at the next look
                with self.guard: self.notices = "; ".join(a["bad"]); self.d["push"] = [p for p in self.d["push"] if p["sub"]["endpoint"] not in a["gone"]]
            self.skip([x["id"]])
    def post(self, a):
        u = urlparse(self.d["relay"]); c = (http.client.HTTPSConnection if u.scheme == "https" else http.client.HTTPConnection)(u.hostname, u.port, timeout=40)
        try:
            c.request("POST", "/relay/notify", json.dumps(a).encode(), {"X-Relay-Id": ident(self.d["secret"]), "X-Relay-Secret": self.d["secret"], "Content-Type": "application/json"}); r = c.getresponse(); b = r.read().decode("utf-8", "replace"); return r.status, json.loads(b) if r.status == 200 else b
        finally: c.close()

def words(x):
    """the title of a notification: the real question, or "" for what is no reason to ring"""
    t = " ".join(str(x["title"]).split()).rstrip("."); k = x["kind"]; first = next((l.strip() for l in str(x.get("text") or "").splitlines() if l.strip()), "")
    if k == "question": return (first or t)[:140]
    if k == "approve": n = t.removesuffix(" waits for your approval"); return f"Approve {'the ' + n[4:] if n.startswith('The ') else n}?"
    if k == "give": return (first or t)[:140] if x.get("choices") else ""     # what a video lacks before it starts is no news
    if k in ("permission", "credits"): return f"{t}. Go on?"
    return t if t in ("The video is finished", "The work cannot go on") else ""
def shut(s):
    try: s.shutdown(socket.SHUT_RDWR)
    except OSError: pass
    s.close()
def say(s, d): s.sendall(json.dumps(d).encode() + b"\n")
def answer(s, code, headers, body): say(s, {"status": code, "headers": headers, "length": len(body)}); s.sendall(body)
