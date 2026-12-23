# The relay: a small always-on server between a phone that is away from home and the PC. The PC calls OUT to it (engine/phone_link.py) and keeps a few
# lines open; a phone's request is put on one of them and the answer is passed back as it comes. Nothing is stored, nothing of a request is logged, and no
# file is ever whole in memory. Python's standard library only (the notifications need one package more: push.py).
#   python relay/relay.py [--port 8870] [--bind 127.0.0.1] [--domain localhost] [--home cache/relay] [--contact mailto:...]
# It speaks plain http. On a real host a web server with a certificate stands before it (README.md).
#
# Who is who: a PC makes a secret; its id is computed from the secret (ident below), so there is no list of PCs to keep and nobody can take another's id.
# The id is the first part of the address: http://<id>.localhost:8870/ . So each PC's page is an origin of its own in the phone's browser.
# A line, after "101": the relay writes {"ping":1} now and then, and the PC {"pong":1}. A request is one line of JSON {method, path, headers, length} and
# the body; the PC says {"got":1} at once, then one line {status, headers, length} and the body. After that the line is free again.
import os, re, sys, json, time, uuid, base64, hashlib, asyncio, argparse, ipaddress
from urllib.parse import unquote
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import push
MOST, PIECE, LINES = 8 << 20, 1 << 16, 32                                     # the largest body of one request (the page sends pieces of 4 MB); what is passed on at a time; lines per PC
PING, GOT, WAIT, ANSWER, STALL = float(os.environ.get("RELAY_PING") or 20), 3, 8, 90, 120      # seconds: between pings; for "got"; for a PC that is coming back; for its answer; for a side that takes or gives nothing
CROWD, EACH, QUEUE, RINGS = 2000, 100, 200, 120                               # connections at once: in all, and from one address; requests that wait for one PC; notifications of one PC in a minute
HOP = {"connection", "keep-alive", "proxy-connection", "transfer-encoding", "upgrade", "te", "trailer", "content-length"}
WORDS = {100: "Continue", 200: "OK", 204: "No Content", 206: "Partial Content", 400: "Bad Request", 401: "Unauthorized", 403: "Forbidden", 404: "Not Found", 405: "Method Not Allowed", 409: "Conflict", 413: "Content Too Large", 416: "Range Not Satisfiable", 429: "Too Many Requests", 503: "Service Unavailable"}

def ident(secret): return base64.b32encode(hashlib.sha256(b"phone relay " + secret.encode()).digest()).decode().lower()[:26]

class No(Exception):
    def __init__(self, code, what): super().__init__(what); self.code = code
def address(target):
    """the path of a request -> its parts. The same as in engine/safe.py, line for line (the relay stands alone on its host): what can be read in two ways is refused"""
    path = str(target or "").partition("?")[0]
    if not re.fullmatch(r"/[!-~]*", path) or "#" in path: raise No(403, "This address is not read here.")
    try: p = unquote(path, errors="strict")
    except UnicodeDecodeError: raise No(403, "This address is not read here.") from None
    parts = (p[:-1] if len(p) > 1 and p.endswith("/") else p)[1:].split("/")
    if re.search(r"[\\%:\x00-\x1f\x7f]", p) or parts != [""] and any(not x.strip(" .") or x[-1] in " ." for x in parts): raise No(403, "This address is not read here.")
    return parts
def near(ip):
    """this very machine: the web server that stands before the relay"""
    try: return ipaddress.ip_address(ip).is_loopback
    except ValueError: return False

class Line:
    def __init__(self, r, w): self.r, self.w, self.free, self.at = r, w, False, time.monotonic()
    def dead(self): return self.r.at_eof() or self.r.exception() is not None or self.w.is_closing()
    async def tell(self, d): self.w.write(json.dumps(d).encode() + b"\n"); await asyncio.wait_for(self.w.drain(), STALL)
    async def hear(self, s):
        x = await asyncio.wait_for(self.r.readline(), s)
        if not x.endswith(b"\n"): raise ConnectionError("the PC is gone")
        return json.loads(x)

class Pc:
    def __init__(self): self.idle, self.lines, self.waiting = [], set(), []
    def put(self, line):
        line.free = True; line.at = time.monotonic(); self.idle.append(line)
        while self.waiting:
            f = self.waiting.pop(0)
            if not f.done(): f.set_result(None); break
    def drop(self, line):
        self.lines.discard(line); line.free = False; line in self.idle and self.idle.remove(line); line.w.close()
    async def take(self, until):
        while True:
            while self.idle:
                line = self.idle.pop(); line.free = False
                if not line.dead(): return line
                self.drop(line)
            if len(self.waiting) >= QUEUE: raise No(503, "Too much at once. Try again in a moment.")
            f = asyncio.get_running_loop().create_future(); self.waiting.append(f)
            try: await asyncio.wait_for(f, max(0.01, until - time.monotonic()))
            except asyncio.TimeoutError: raise No(503, "The PC is not connected now. It may be off or asleep.")
            finally: f in self.waiting and self.waiting.remove(f)

async def pipe(r, w, n):
    while n > 0:
        x = await asyncio.wait_for(r.read(min(n, PIECE)), STALL)
        if not x: raise ConnectionError("cut off")
        w.write(x); n -= len(x); await asyncio.wait_for(w.drain(), STALL)

class Relay:
    def __init__(self, a): self.a, self.pcs, self.sent, self.here, self.rings = a, {}, {}, {}, {}; self.push = push.Push(a.home, a.contact or f"https://{a.domain}"); self.allow = os.path.join(a.home, "allowed.txt")
    def may(self, i):
        """if home/allowed.txt is there, only the ids in it are served"""
        if not os.path.isfile(self.allow): return True
        with open(self.allow, encoding="utf-8") as h: return i in h.read().split()
    async def head(self, r, s):
        raw = await asyncio.wait_for(r.readuntil(b"\r\n\r\n"), s); L = raw[:-4].decode("latin-1").split("\r\n"); m = re.fullmatch(r"([A-Z]+) (/[!-~]*) HTTP/1\.1", L[0]); H = {}
        if not m: raise No(400, "This is not a request the relay reads.")
        for x in L[1:]:
            k, c, v = x.partition(":"); k = k.lower()
            if not c or not re.fullmatch(r"[a-z0-9!#$%&'*+.^_`|~-]+", k) or k in H and k in ("host", "content-length", "transfer-encoding") or re.search(r"[\r\n\0]", v): raise No(400, "This is not a request the relay reads.")
            H[k] = v.strip()
        n = H.get("content-length", "0")
        if "transfer-encoding" in H or not re.fullmatch(r"\d{1,12}", n): raise No(400, "The length of the body must be said first.")
        return m[1], m[2], H, int(n)
    async def meet(self, r, w):
        """one connection: a PC's line, or a phone with one request after another"""
        s = 20; ip = str((w.get_extra_info("peername") or ("?",))[0]); self.here[ip] = self.here.get(ip, 0) + 1
        try:
            if sum(self.here.values()) > CROWD or self.here[ip] > EACH and not near(ip): return
            while True:
                how, path, H, n = await self.head(r, s); s = 75; part = address(path)      # read once: every decision below is made with these parts
                if n > MOST: raise No(413, "This is too much at once.")
                H["x-from"] = (H.get("x-forwarded-for", "").split(",")[-1].strip() if near(ip) else "")[:60] or ip      # who asks, for the PC's count of wrong codes; what a phone writes there itself is thrown away
                if part == ["relay", "line"]: return await self.line(r, w, H)
                if H.get("expect", "").lower() == "100-continue": w.write(b"HTTP/1.1 100 Continue\r\n\r\n")
                if part[0] == "relay": await self.own(how, "/" + "/".join(part), H, n, r, w)
                else: await self.carry(how, path, H, n, r, w)
                if H.get("connection", "").lower() == "close": return
        except No as e:
            try: await self.say(w, e.code, str(e), close=True); await self.drain(r)
            except Exception: pass
        except (asyncio.IncompleteReadError, asyncio.LimitOverrunError, asyncio.TimeoutError, ConnectionError, OSError, ValueError): pass
        finally:
            self.here[ip] -= 1
            if not self.here[ip]: del self.here[ip]
            try: w.close()
            except Exception: pass
    async def drain(self, r):
        """what is left of a refused request is thrown away for a moment, so the refusal is read before the line is cut"""
        t = time.monotonic() + 3
        while time.monotonic() < t and await asyncio.wait_for(r.read(PIECE), 1): pass
    async def say(self, w, code, what, close=False):
        b = json.dumps(what).encode() if isinstance(what, dict) else what.encode(); kind = "application/json" if isinstance(what, dict) else "text/plain; charset=utf-8"
        w.write(f"HTTP/1.1 {code} {WORDS.get(code, 'Answer')}\r\nContent-Type: {kind}\r\nContent-Length: {len(b)}\r\nCache-Control: no-store\r\n{'Connection: close' + chr(13) + chr(10) if close else ''}\r\n".encode() + b); await w.drain()
    # ---------- the PC's side ----------
    def pc_of(self, H):
        secret = H.get("x-relay-secret", ""); i = ident(secret)
        if len(secret) < 32 or H.get("x-relay-id") != i: raise No(403, "The relay does not know this PC: its id and its secret do not belong together.")
        if not self.may(i): raise No(403, "This relay does not serve this PC.")
        return i
    async def line(self, r, w, H):
        i = self.pc_of(H); pc = self.pcs.setdefault(i, Pc())
        if len(pc.lines) >= LINES: raise No(503, "This PC has too many lines open.")
        w.write(b"HTTP/1.1 101 Switching Protocols\r\nUpgrade: phone-relay\r\nConnection: Upgrade\r\n\r\n"); await w.drain(); line = Line(r, w); pc.lines.add(line); pc.put(line)
        try:
            while line in pc.lines:
                await asyncio.sleep(min(1, PING))
                if line.free and line.dead(): break
                if line.free and time.monotonic() - line.at >= PING:
                    pc.idle.remove(line); line.free = False; await line.tell({"ping": 1})
                    if not (await line.hear(10)).get("pong"): break
                    pc.put(line)
        except (asyncio.TimeoutError, ConnectionError, OSError, ValueError): pass
        finally:
            pc.drop(line)
            if not pc.lines and not pc.waiting and self.pcs.get(i) is pc: del self.pcs[i]
    # ---------- the phone's side ----------
    async def carry(self, how, path, H, n, r, w):
        host = re.sub(r":\d+$", "", H.get("host", "")).lower(); i, _, rest = host.partition(".")
        if rest != self.a.domain or not re.fullmatch(r"[a-z2-7]{26}", i): raise No(404, "There is nothing here.")
        if how not in ("GET", "POST", "PUT", "OPTIONS"): raise No(405, "The relay does not carry this.")
        pc = self.pcs.setdefault(i, Pc()); until = time.monotonic() + WAIT
        try:
            while True:
                line = await pc.take(until)
                try: await line.tell({"method": how, "path": path, "headers": {k: v for k, v in H.items() if k not in HOP}, "length": n}); ok = (await line.hear(GOT)).get("got")
                except (asyncio.TimeoutError, ConnectionError, OSError, ValueError): ok = False
                if ok: break
                pc.drop(line); [pc.drop(x) for x in list(pc.idle)]; until = max(until, time.monotonic() + WAIT / 2)      # one line was dead without a word: the others are of the same time, so new ones are waited for
        finally:
            if not pc.lines and not pc.waiting and self.pcs.get(i) is pc: del self.pcs[i]
        whole = begun = False
        try:
            await pipe(r, line.w, n); a = await line.hear(ANSWER); m = int(a["length"]); begun = True
            w.write((f"HTTP/1.1 {int(a['status'])} {WORDS.get(a['status'], 'Answer')}\r\n" + "".join(f"{k}: {v}\r\n" for k, v in a["headers"] if k.lower() not in HOP and not re.search(r"[\r\n\0]", k + v)) + f"Content-Length: {m}\r\n\r\n").encode("latin-1", "replace"))
            await pipe(line.r, w, m); whole = True
        except (asyncio.TimeoutError, ConnectionError, OSError, ValueError, KeyError):
            if begun: raise ConnectionError("cut off in the middle")               # the phone sees a cut line and asks again
            raise No(503, "The line to the PC was cut. Try again.")
        finally: pc.put(line) if whole and line in pc.lines else pc.drop(line)
    # ---------- the relay's own few words ----------
    async def own(self, how, path, H, n, r, w):
        body = await asyncio.wait_for(r.readexactly(n), 20) if n <= 1 << 16 else None
        if body is None: raise No(413, "This is too much at once.")
        if (how, path) == ("GET", "/relay/ok"): return await self.say(w, 200, {"ok": True, "pcs": sum(bool(p.lines) for p in self.pcs.values())})
        if (how, path) == ("GET", "/relay/push"): return await self.say(w, *((200, {"key": self.push.key}) if self.push.key else (503, self.push.problem)))
        if (how, path) == ("POST", "/relay/notify"):
            i = self.pc_of(H); now = time.monotonic(); L = [t for t in self.rings.get(i, []) if t > now - 60]
            if len(L) >= RINGS: raise No(429, "Too many notifications. Try again in a minute.")
            self.rings[i] = [*L, now]; self.rings = {k: v for k, v in self.rings.items() if v[-1] > now - 60}
            try: a = json.loads(body); to = a["to"][:20]; words = {k: str(a.get(k) or "")[:300] for k in ("title", "body", "tag", "open")}
            except (ValueError, KeyError, TypeError): raise No(400, "This is not a notification.")
            if not self.push.key: return await self.say(w, 503, self.push.problem)
            done = await asyncio.gather(*(self.once(i, s, words) for s in to)); return await self.say(w, 200, {"sent": done.count("sent"), "gone": [s["endpoint"] for s, d in zip(to, done) if d == "gone"], "bad": [d for d in done if d not in ("sent", "gone")]})
        raise No(404, "There is nothing here.")
    async def once(self, i, sub, words):
        """a PC that did not hear the answer asks again: the same notification goes to the same phone only once. Only a hash of it is remembered, in memory"""
        k = hashlib.sha256(json.dumps([i, sub, words["tag"] or uuid.uuid4().hex]).encode()).digest()
        if k in self.sent: return "sent"
        self.sent[k] = True; d = "not sent"
        try: d = await asyncio.to_thread(self.push.send, sub, words)
        finally:
            if d != "sent": self.sent.pop(k, None)
        while len(self.sent) > 20000: del self.sent[next(iter(self.sent))]
        return d

async def serve(a):
    relay = Relay(a); s = await asyncio.start_server(relay.meet, a.bind, a.port, limit=PIECE); print(f"relay: http://<id of a PC>.{a.domain}:{s.sockets[0].getsockname()[1]}/  notifications: {relay.push.problem or 'on'}", flush=True)
    async with s: await s.serve_forever()
def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument("--port", type=int, default=8870); p.add_argument("--bind", default="127.0.0.1"); p.add_argument("--domain", default="localhost"); p.add_argument("--home", default=os.path.join(os.path.dirname(HERE), "cache", "relay")); p.add_argument("--contact", default="")
    a = p.parse_args(argv); os.makedirs(a.home, exist_ok=True)
    try: asyncio.run(serve(a))
    except KeyboardInterrupt: pass
if __name__ == "__main__": main()
