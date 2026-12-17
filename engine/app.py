# The app: the preview with its timeline, and Claude Code beside it. A small server on this PC; its window is a browser window
# without the browser around it. Nothing is rendered to look at a video.
# usage: python engine/app.py [project.json] [--port 8770] [--no-open]
# Only this PC can reach it, and only with the key it makes at each start (the window gets it by itself).
import os, re, sys, io, json, time, glob, uuid, base64, queue, shutil, socket, secrets, argparse, threading, subprocess, urllib.request, urllib.error
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); APP = os.path.dirname(HERE); PAGE = os.path.join(APP, "preview"); NOTE = os.path.join(APP, "cache", "app.json")
from PIL import Image, ImageDraw, ImageOps
from preview import Show, script
from edit import Edit, check
from chat import Chat, FIRST, same, program, size
from claude_info import Info
import render
from media import font

EXTRA = (APP, "D:/Claude")                                                  # what else it may read without asking (this folder also holds the skill video-editor, so Claude has it in every folder)
SHORT = {"width": 1080, "height": 1920, "fps": 30, "zones": {"band": [0, 388, 1080, 1137]}, "picture_zone": "band", "outside": {"fill": "blurred_copy", "of": "band", "brightness": 0.8}}
KIND = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8"}

KINDS = {"picture": ("jpg", "jpeg", "png", "webp", "gif", "bmp"), "video": ("mp4", "mov", "mkv", "webm", "avi", "m4v"), "sound": ("mp3", "wav", "m4a", "ogg", "flac", "aac"), "PDF": ("pdf",)}
def version():
    """of the program itself: an app that was left open from before a change is not the same one"""
    return max(os.stat(f).st_mtime_ns for f in glob.glob(os.path.join(HERE, "*.py")) + glob.glob(os.path.join(PAGE, "*.*")))

class Quiet(subprocess.Popen):
    """ffmpeg and the others work without a black window popping up"""
    def __init__(self, *a, **k): k.setdefault("creationflags", getattr(subprocess, "CREATE_NO_WINDOW", 0)); super().__init__(*a, **k)
subprocess.Popen = Quiet

class App:
    def __init__(self, port):
        self.port, self.key = port, secrets.token_urlsafe(24); self.address = f"http://127.0.0.1:{port}"; self.ears, self.guard, self.change = [], threading.Lock(), threading.RLock()
        self.show = self.chat = self.making = None; self.seen = time.time(); self.stays = False; self.picking = threading.Lock(); self.version = version(); self.files = {}
        try: d = json.load(open(NOTE, encoding="utf-8"))
        except (OSError, ValueError): d = {}
        self.work = d.get("work") or (FIRST if os.path.isdir(FIRST) else APP); self.recent = d.get("recent") or [self.work]      # the folder Claude works in, and the ones before it
        self.info = Info(os.path.join(os.path.dirname(NOTE), "claude.json"), program, lambda: self.work if os.path.isdir(self.work) else APP, self.tell); self.info.ask()
    # ---------- telling the window ----------
    def tell(self, o):
        s = json.dumps(o, ensure_ascii=False)
        with self.guard: ears = list(self.ears)
        for q in ears: q.put(s)
    def state(self): s = self.show; return {"type": "state", "version": s.version, "problem": s.problem, "sound": s.sound, "left": s.left, "changed": s.changed, "who": s.who, "project": self.name(), "undo": s.steps()[0], "redo": s.steps()[1]} if s else {"type": "state", "version": 0, "problem": "", "sound": 0, "left": 0, "changed": [], "project": None}
    # ---------- the videos ----------
    def videos(self):
        out = []
        for f in sorted(glob.glob(os.path.join(APP, "projects", "*", "project.json")) + glob.glob(os.path.join(APP, "example", "*", "project.json")), key=os.path.getmtime, reverse=True):
            try: out.append({"name": os.path.relpath(os.path.dirname(f), APP).replace("\\", "/"), "title": check.read(f)["title"], "path": f, "at": os.path.getmtime(f)})
            except (ValueError, OSError, KeyError): pass
        return out
    def name(self): return os.path.relpath(self.show.dir, APP).replace("\\", "/") if os.path.splitdrive(self.show.dir)[0].lower() == os.path.splitdrive(APP)[0].lower() else self.show.dir
    def open(self, path, keep_chat=False):
        """keep_chat: Claude opened it, so the conversation goes along"""
        with self.change:
            path = os.path.abspath(path)
            if not os.path.exists(path): raise check.Refused(f"there is no project here: {path}")
            if self.show and self.show.path == path: return
            if self.show: self.show.over = True
            self.show = Show(path, lambda: self.tell(self.state())); threading.Thread(target=self.show.watch, daemon=True).start()
            if self.chat and keep_chat: self.chat.go_along(self.show.dir)
            else:
                if self.chat: self.chat.close()
                self.chat = Chat(self.show.dir, self.work, [d for d in EXTRA if os.path.isdir(d)], self.tell, self.address, self.key, self.info, self.chat)
            self.remember(); self.tell(self.state()); self.tell({"type": "chat_all", **self.chat.state()}); self.tell(self.folders())
    # ---------- the folder Claude works in ----------
    def folders(self): return {"type": "folder", "work": self.work, "recent": [f for f in self.recent if f == self.work or os.path.isdir(f)], "elsewhere": self.chat.elsewhere()}
    def work_in(self, folder):
        """stays until the owner chooses another one, also after the app was closed"""
        folder = os.path.abspath(str(folder)).replace("\\", "/")
        if not os.path.isdir(folder): raise check.Refused(f"there is no folder {folder}")
        with self.change:
            if same(folder) == same(self.work): return
            if self.chat.at_work(): raise check.Refused("Claude is still working. Wait until it is done, or press Stop, then change the folder.")
            self.work = folder; self.recent = [folder, *(f for f in self.recent if same(f) != same(folder))][:8]; self.remember(); self.chat.move(folder); self.tell(self.folders())
    def pick(self, what):
        """the window of Windows to choose a folder, or files"""
        if not self.picking.acquire(blocking=False): raise check.Refused("The window to choose is already open; it may be behind this one.")
        try: r = subprocess.run([sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(HERE, "pick.py"), what, self.work], capture_output=True, text=True, encoding="utf-8")
        finally: self.picking.release()
        if r.returncode: print("pick:", r.stderr, flush=True); raise check.Refused("The window to choose could not be opened.")
        return [x for x in r.stdout.splitlines() if x.strip()]
    # ---------- files for Claude ----------
    def give(self, path, copied=False):
        """a file the owner adds to the next message. A chosen file stays where it is; a dropped or pasted one was copied into the video's folder"""
        path = os.path.abspath(path).replace("\\", "/")
        if not os.path.isfile(path): raise check.Refused(f"there is no file {path}")
        kind = next((k for k, v in KINDS.items() if path.rsplit(".", 1)[-1].lower() in v), "file"); i = uuid.uuid4().hex[:12]; marks = os.path.join(self.chat.folder, "marks"); os.makedirs(marks, exist_ok=True); thumb = os.path.join(marks, i + ".jpg")
        try:
            if kind == "picture":
                with Image.open(path) as im: im = ImageOps.exif_transpose(im).convert("RGBA"); im.thumbnail((480, 480)); out = Image.new("RGB", im.size, (255, 255, 255)); out.paste(im, mask=im.getchannel("A")); out.save(thumb, quality=85)
            elif kind == "video": subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", "1", "-i", path, "-frames:v", "1", "-vf", "scale=480:-2", thumb], timeout=20, stderr=subprocess.DEVNULL)
        except (OSError, ValueError, subprocess.SubprocessError, Image.DecompressionBombError):
            if kind == "picture": kind = "file"                              # a picture only by its name
        f = {"id": i, "name": os.path.basename(path), "kind": kind, "size": os.path.getsize(path), "path": path, "copied": copied, "thumb": i + ".jpg" if os.path.exists(thumb) else ""}; self.files[i] = f; return f
    def take_in(self, name, length, read):
        """a file that was dropped on the window or pasted: copied piece by piece, so a long recording is no problem"""
        name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", os.path.basename(str(name).replace("\\", "/"))).strip(" .")[-120:] or "file"; folder = os.path.join(self.show.dir, "files"); os.makedirs(folder, exist_ok=True)
        if length > shutil.disk_usage(folder).free - 2e9: raise check.Refused(f"There is not enough free space on the disk for {name} ({size(length)}).")
        stem, ext = os.path.splitext(name); path, n = os.path.join(folder, name), 2
        while os.path.exists(path): path = os.path.join(folder, f"{stem} {n}{ext}"); n += 1
        try:
            with open(path, "wb") as f:
                while length > 0:
                    b = read(min(length, 1 << 20))
                    if not b: raise OSError("the file did not come through completely")
                    f.write(b); length -= len(b)
        except OSError: os.path.exists(path) and os.remove(path); raise
        return self.give(path, True)
    def drop(self, i):
        """not this one after all. Only a copy the app made itself is deleted"""
        f = self.files.pop(i, None)
        if f and f["copied"] and os.path.exists(f["path"]): os.remove(f["path"])
    def new(self, title, keep_chat=False):
        title = " ".join(str(title).split())[:80] or "New video"; base = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")[:40] or "video"; name, n = base, 2
        while os.path.exists(os.path.join(APP, "projects", name)): name = f"{base}_{n}"; n += 1
        path = os.path.join(APP, "projects", name, "project.json"); ok, a = Edit(path).run([{"do": "new", "title": title, **SHORT}], "you")
        if not ok: raise check.Refused(a)
        self.open(path, keep_chat)
    def remember(self):
        os.makedirs(os.path.dirname(NOTE), exist_ok=True)
        with open(NOTE, "w", encoding="utf-8") as f: json.dump({"address": self.address, "key": self.key, "pid": os.getpid(), "version": self.version, "last": self.show.path if self.show else None, "work": self.work, "recent": self.recent}, f)
    # ---------- changes ----------
    def edit(self, calls, who):
        with self.change:
            e = Edit(self.show.path); ok, a = e.run(calls, who)
            if ok and e.did: self.show.changed, self.show.who = list(dict.fromkeys(e.changed)), who; self.show.now()
            return ok, a
    def look(self, at, place=None):
        s = self.show
        if not s.dr: raise check.Refused(s.problem or "the project is still being opened")
        if place and place != "video":
            m, media = s.dr.proj.m.get(place, {}), s.dr.media
            if "fps" not in m or s.dr.p["resources"].get(place, {}).get("type") != "footage": raise check.Refused(f"there is no recording '{place}'")
            at = [min(max(0.0, float(t)), m["length"] - 0.02) for t in at[:12]]; media.fetch({place: {media.index(place, t) for t in at}}); w = 1280 if len(at) == 1 else 640; h = round(w * m["height"] / m["width"]); cols = min(3, len(at)); out = Image.new("RGB", (cols * w, -(-len(at) // cols) * h))
            for n, t in enumerate(at):
                im = Image.open(media.frame_file(place, media.index(place, t))).convert("RGB").resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), f"{t:.2f}", font=font("Arial Bold", 24), fill=(255, 255, 0), stroke_width=3, stroke_fill=(0, 0, 0)); out.paste(im, (n % cols * w, n // cols * h))
            f = io.BytesIO(); out.save(f, "JPEG", quality=85); return f.getvalue(), f"Each picture is {w} x {h}; the recording is {m['width']} x {m['height']}, so multiply by {m['width'] / w:.3f} for its own pixels."
        with s.drawing: f = render.look(s.dr, [min(max(0.0, float(t)), s.dr.total - 1e-3) for t in at[:12]], os.path.join(s.folder, "look.jpg"))
        with open(f, "rb") as x: return x.read(), ""
    # ---------- the finished file ----------
    def export(self):
        if self.making and self.making["busy"]: return f"It is being made: {self.making['text']}"
        s = self.show
        if s.problem: raise check.Refused(s.problem)
        if not s.plan or not any(t["items"] for t in s.plan["tracks"]): raise check.Refused("there is nothing in this video yet")
        self.making = {"busy": True, "text": "starting...", "share": 0, "file": ""}; threading.Thread(target=self.make, args=(s.path,), daemon=True).start(); return "Started. The app shows how far it is; it takes a few minutes."
    def make(self, path):
        m = self.making; p = subprocess.Popen([sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(HERE, "render.py"), path], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); last = ""
        for l in p.stdout:
            last = l.strip() or last; g = re.match(r"picture (\d+) of (\d+)", l)
            m.update(text=f"{int(g[1]) * 100 // int(g[2])}%" if g else short_line(last), share=int(g[1]) / int(g[2]) if g else m["share"]); self.tell({"type": "making", **m})
        ok = p.wait() == 0; f = os.path.join(os.path.dirname(path), "video.mp4"); m.update(busy=False, share=1, text=f"The video file is ready: {f}" if ok else f"The video file could not be made: {last}", file=f if ok else ""); self.tell({"type": "making", **m})
    # ---------- what the window and Claude ask for ----------
    def tool(self, name, a):
        text = lambda s, bad=False: {"content": [{"type": "text", "text": s}], **({"isError": True} if bad else {})}
        try:
            if name == "edit":
                calls = a.get("calls"); calls = json.loads(calls) if isinstance(calls, str) else calls; calls = [calls] if isinstance(calls, dict) else calls
                if not isinstance(calls, list) or not calls: raise check.Refused('send calls: a list like [{"do": "show"}]')
                ok, s = self.edit(calls, "Claude"); return text(s, not ok)
            if name == "look": f, s = self.look(a["at"], a.get("in")); return {"content": [{"type": "image", "data": base64.b64encode(f).decode(), "mimeType": "image/jpeg"}, *([{"type": "text", "text": s}] if s else [])]}
            if name == "videos":
                if a.get("new"): self.new(a["new"], True); return text(f"The empty video \"{a['new']}\" is open. Its files lie in {self.show.dir}")
                if a.get("open"):
                    hit = [v for v in self.videos() if a["open"].lower() in (v["name"].lower(), v["title"].lower(), os.path.basename(v["name"]).lower())]
                    if not hit: raise check.Refused(f"there is no video '{a['open']}'. There are: {', '.join(v['name'] for v in self.videos())}")
                    self.open(hit[0]["path"], True); return text(f"\"{hit[0]['title']}\" is open")
                return text("\n".join(f"{v['name']}: {v['title']}{'  (open)' if v['name'] == self.name() else ''}" for v in self.videos()) or "none yet")
            if name == "export": return text(self.export())
            raise check.Refused(f"there is no tool '{name}'")
        except (check.Refused, ValueError, KeyError, TypeError) as e: return text(f"Refused: {e}", True)
        except (Exception, SystemExit) as e: print("tool", name, "failed:", repr(e), flush=True); return text(f"The app made a mistake ({e.__class__.__name__}: {e}). Nothing was changed by this call.", True)
    def post(self, what, a):
        if what == "tool": return self.tool(a.get("name"), a.get("args") or {})
        if what == "edit": ok, s = self.edit([{**c, "owner_said": "clicked in the app"} for c in a["calls"]], "you"); return {"ok": ok, "answer": s}
        if what == "open": self.open(next(v["path"] for v in self.videos() if v["name"] == a["name"]))
        elif what == "new": self.new(a.get("title"))
        elif what == "export": return {"answer": self.export()}
        elif what == "say": self.chat.ask(a["text"], f"[app: video \"{self.show.plan['title'] if self.show.plan else self.name()}\" ({self.name()}); {a.get('context', '')}]", a.get("marks") or [], [self.files.pop(i) for i in a.get("files") or [] if i in self.files])
        elif what == "answer": self.chat.answer(a["ask"], bool(a.get("yes")), bool(a.get("always")), a.get("answers"))
        elif what == "stop": self.chat.stop()
        elif what == "stop_helper": self.chat.stop_helper(a.get("id"))
        elif what == "fresh": self.chat.fresh()
        elif what == "folder": self.work_in(a["path"])
        elif what == "pick":
            for f in self.pick("folder")[:1]: self.work_in(f)
        elif what == "attach": return {"files": [self.give(f) for f in self.pick("files")]}
        elif what == "drop": self.drop(a["id"])
        elif what == "choose": self.chat.choose(a.get("model"), a.get("effort"), a.get("mode"))
        elif what == "usage": self.chat.refresh() if self.chat.alive() else self.info.ask()
        elif what == "leave":
            if self.ears or self.working(): return {"ok": False}
            threading.Timer(0.3, self.end).start()
        else: return None
        return {"ok": True}
    def working(self): return bool((self.chat and self.chat.at_work()) or (self.making and self.making["busy"]))
    def end(self): self.chat and self.chat.close(); os._exit(0)
    def rest(self):
        """closes itself a while after its window was closed, when nothing is going on"""
        while True:
            time.sleep(5)
            if self.ears or self.working() or self.stays: self.seen = time.time()
            if time.time() - self.seen > 45: self.end()

def short_line(s): return s[:200]

class Server(ThreadingHTTPServer):
    daemon_threads = True; allow_reuse_address = False                        # two apps on one address would share its visitors by chance
    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"): self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()
    def handle_error(self, request, address):
        if not isinstance(sys.exc_info()[1], OSError): super().handle_error(request, address)      # a window that closed or reloaded is no error

class Answer(BaseHTTPRequestHandler):
    app = None; protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def give(self, body, kind="application/json", keep=False, code=200, more=()):
        body = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode(); self.send_response(code)
        for k, v in (("Content-Type", kind), ("Content-Length", str(len(body))), ("Cache-Control", "max-age=86400" if keep else "no-store"), *more): self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)
    def mine(self):
        """the window (its cookie) or the app's own tools (their header), and nobody else: no other page may reach this"""
        a = self.app; host = self.headers.get("Host", ""); same = lambda x: bool(x) and secrets.compare_digest(x.encode(), a.key.encode()); origin = self.headers.get("Origin")
        cookie = re.search(rf"\bkey{a.port}=([\w-]+)", self.headers.get("Cookie", "")); return host in (f"127.0.0.1:{a.port}", f"localhost:{a.port}") and origin in (None, f"http://{host}") and (same(self.headers.get("X-Key")) or same(cookie[1] if cookie else ""))
    def do_GET(self):
        a = self.app; u = urlparse(self.path); part = unquote(u.path).strip("/").split("/"); key = parse_qs(u.query).get("key", [""])[0]
        if part == [""] and key and secrets.compare_digest(key.encode(), a.key.encode()) and self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost"): return self.give(b"", "text/plain", code=303, more=(("Location", "/"), ("Set-Cookie", f"key{a.port}={a.key}; HttpOnly; SameSite=Strict; Path=/")))
        if not self.mine(): return self.give("This window has no key. Open the app with \"Open the app.cmd\".".encode(), "text/plain; charset=utf-8", code=403)
        s = a.show
        def file(path, kind, keep=False):
            with open(path, "rb") as f: self.give(f.read(), kind, keep)
        try:
            if part == [""]: file(os.path.join(PAGE, "index.html"), KIND[".html"])
            elif len(part) == 1 and re.fullmatch(r"[a-z]+\.js", part[0]) and os.path.exists(os.path.join(PAGE, part[0][:-3] + ".ts")): self.give(script(part[0][:-3] + ".ts"), "text/javascript; charset=utf-8")
            elif part == ["style.css"]: file(os.path.join(PAGE, "style.css"), KIND[".css"])
            elif part == ["events"]: self.events()
            elif part == ["videos"]: self.give(a.videos())
            elif part == ["plan"]: self.give(s.plan)
            elif part[0] == "frame" and len(part) == 4 and part[2] in s.dr.proj.m: file(s.frame(part[2], int(part[3])), "image/jpeg")
            elif part[0] == "mark" and len(part) == 2 and re.fullmatch(r"[0-9a-f]{12}\.jpg", part[1]): file(os.path.join(a.chat.folder, "marks", part[1]), "image/jpeg", True)
            elif part[0] == "picture" and len(part) == 2 and re.fullmatch(r"[0-9a-f]+\.png", part[1]): file(os.path.join(s.folder, part[1]), "image/png", True)
            elif part[0] == "sound" and len(part) == 2: file(os.path.join(s.folder, f"sound_{int(part[1])}.wav"), "audio/wav")
            elif part[0] == "real" and len(part) == 2: self.give(s.real(int(part[1])), "image/png")
            else: self.give(b"", "text/plain", code=404)
        except (BrokenPipeError, ConnectionError): pass
        except Exception as e: self.sorry(e)
    def events(self):
        a = self.app; q = queue.Queue(); self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Cache-Control", "no-store"); self.send_header("Connection", "close"); self.end_headers(); self.close_connection = True
        with a.guard: a.ears.append(q)
        try:
            for o in (a.state(), {"type": "chat_all", **a.chat.state()}, a.folders(), a.info.state(), *([{"type": "making", **a.making}] if a.making else [])): q.put(json.dumps(o, ensure_ascii=False))
            while True:
                try: s = q.get(timeout=10)
                except queue.Empty: s = None
                self.wfile.write((f"data: {s}\n\n" if s else ": still here\n\n").encode()); self.wfile.flush()
        except OSError: pass
        finally:
            with a.guard: a.ears.remove(q); a.seen = time.time()
    def do_POST(self):
        if urlparse(self.path).path == "/upload":
            self.close_connection = True                                     # after a refusal the rest of the file is not read
            if not self.mine() or self.headers.get("Content-Type") != "application/octet-stream": return self.give(b"", "text/plain", code=403)
            try: return self.give(self.app.take_in(unquote(self.headers.get("X-Name", "")), int(self.headers.get("Content-Length") or 0), self.rfile.read))
            except (BrokenPipeError, ConnectionError): return
            except Exception as e: return self.sorry(e)
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if not self.mine() or not self.headers.get("Content-Type", "").startswith("application/json"): return self.give(b"", "text/plain", code=403)
        try:
            out = self.app.post(urlparse(self.path).path.strip("/"), json.loads(body or b"{}")); self.give(out if out is not None else b"", code=200 if out is not None else 404)
        except (BrokenPipeError, ConnectionError): pass
        except Exception as e: self.sorry(e)
    def sorry(self, e):
        try: self.give((str(e) or e.__class__.__name__).encode(), "text/plain; charset=utf-8", code=400 if isinstance(e, check.Refused) else 500)
        except OSError: pass

def window(url):
    """a window of its own, without address bar"""
    for exe in (r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"):
        if os.path.exists(exe): subprocess.Popen([exe, f"--app={url}", "--window-size=1560,980"]); return
    import webbrowser; webbrowser.open(url)

def running():
    """the app that is already open, if there is one"""
    try:
        d = json.load(open(NOTE, encoding="utf-8"))
        with urllib.request.urlopen(urllib.request.Request(d["address"] + "/videos", headers={"X-Key": d["key"]}), timeout=3) as r: return d if r.status == 200 else None
    except (OSError, ValueError, KeyError): return None

def leave(old):
    """an app of an older version that has no window any more makes room. True: it is gone"""
    try:
        with urllib.request.urlopen(urllib.request.Request(old["address"] + "/leave", b"{}", {"X-Key": old["key"], "Content-Type": "application/json"}), timeout=3) as r:
            if not json.load(r).get("ok"): return False
    except urllib.error.HTTPError as e: return e.code in (403, 404)         # from before it could leave: it stays, and this one takes another address
    except (OSError, ValueError): return False
    time.sleep(1.5); return True

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("project", nargs="?"); ap.add_argument("--port", type=int, default=8770); ap.add_argument("--no-open", action="store_true"); g = ap.parse_args()
    if sys.stdout is None: os.makedirs(os.path.dirname(NOTE), exist_ok=True); sys.stdout = sys.stderr = open(os.path.join(os.path.dirname(NOTE), "app.log"), "w", encoding="utf-8", buffering=1)      # started without a black window
    sys.stdout.reconfigure(encoding="utf-8"); last = None
    try: last = json.load(open(NOTE, encoding="utf-8")).get("last")
    except (OSError, ValueError): pass
    old = None if g.no_open else running()
    if old and old.get("version") != version() and leave(old): old = None
    if old:
        if g.project: urllib.request.urlopen(urllib.request.Request(old["address"] + "/tool", json.dumps({"name": "videos", "args": {"open": os.path.basename(os.path.dirname(os.path.abspath(g.project)))}}).encode(), {"X-Key": old["key"], "Content-Type": "application/json"}))
        window(f"{old['address']}/?key={old['key']}"); return
    for port in range(g.port, g.port + 20):
        try: server = Server(("127.0.0.1", port), Answer); break
        except OSError:
            if port == g.port and not g.no_open:                             # double-clicked twice: the first one is just starting
                for _ in range(8):
                    old = running()
                    if old and old.get("version") == version(): window(f"{old['address']}/?key={old['key']}"); return
                    time.sleep(0.5)
            continue
    else: raise SystemExit("no free port was found")
    app = Answer.app = App(port); app.stays = g.no_open; choice = [p for p in (g.project, last, *(v["path"] for v in app.videos())) if p and os.path.exists(p)]
    if choice: app.open(choice[0])
    else: app.new("My first video")
    threading.Thread(target=app.rest, daemon=True).start(); url = f"{app.address}/?key={app.key}"; print(f"the app is at {url if g.no_open else app.address}", flush=True)
    if not g.no_open: window(url)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: app.chat and app.chat.close()

if __name__ == "__main__": main()
