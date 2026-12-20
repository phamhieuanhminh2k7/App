# The app: the preview with its timeline, and Claude Code beside it. A small server on this PC; its window is a browser window
# without the browser around it. Nothing is rendered to look at a video.
# usage: python engine/app.py [project.json] [--port 8770] [--no-open]      without a project it starts with the list of videos
# Only this PC can reach it, and only with the key it makes at each start (the window gets it by itself).
import os, re, sys, io, json, time, glob, uuid, base64, queue, shutil, socket, secrets, argparse, ctypes, threading, subprocess, urllib.request, urllib.error
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); APP = os.path.dirname(HERE); PAGE = os.path.join(APP, "preview"); NOTE = os.environ.get("APP_NOTE") or os.path.join(APP, "cache", "app.json")      # APP_NOTE: the hidden helper copy that format work runs against has its own state
from PIL import Image, ImageDraw, ImageOps
from preview import Show, script
from edit import Edit, check
from changes import History
from chat import Chat, FIRST, same, program, size, in_words
from claude_info import Info
from library import Settings
import render, library, diary, crew, credits, formats_ui as FU, skills_ui as SU, sound_ui as SD
from media import font

OUT = "D:/Claude/Finished videos" if os.path.isdir("D:/Claude") else os.path.join(os.path.expanduser("~"), "Videos").replace("\\", "/")      # where finished videos go until the owner chooses
EXTRA = (APP, "D:/Claude")                                                  # what else it may read without asking (this folder also holds the skill video-editor, so Claude has it in every folder)
PLAIN = {"fps": 30, "zones": {}, "picture_zone": "frame"}
SHAPES = {"upright": {"width": 1080, "height": 1920, **PLAIN}, "wide": {"width": 1920, "height": 1080, **PLAIN}}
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
        self.show = self.chat = self.making = None; self.seen = time.time(); self.stays = False; self.picking = threading.Lock(); self.version = version(); self.files = {}; self.settings = Settings(os.path.join(os.path.dirname(NOTE), "settings.json")); self.covered = (None, 0); self.crew = None; self.news = []; self.mine = []; self.awake = False; self.works = {}; self.fetching = None; self.work_lock = threading.Lock(); self.picked = set(); self.planned = {}
        try: d = json.load(open(NOTE, encoding="utf-8"))
        except (OSError, ValueError): d = {}
        self.work = d.get("work") or ""; self.recent = d.get("recent") or ([self.work] if self.work else [])      # the folder Claude works in, and the ones before it
        self.info = Info(os.path.join(os.path.dirname(NOTE), "claude.json"), program, lambda: self.work if self.work and os.path.isdir(self.work) else APP, self.tell); self.info.ask()
    # ---------- telling the window ----------
    def tell(self, o):
        s = json.dumps(FU.nomoney_deep(o), ensure_ascii=False)             # nothing the owner reads says dollars, whoever wrote the text
        with self.guard: ears = list(self.ears)
        for q in ears: q.put(s)
    def state(self): s = self.show; return {"type": "state", "version": s.version, "problem": s.problem, "sound": s.sound, "left": s.left, "changed": s.changed, "who": s.who, "project": self.name(), "undo": s.steps()[0], "redo": s.steps()[1], "format": FU.belongs(s.dir), "skill": SU.of(s.dir)} if s else {"type": "state", "version": 0, "problem": "", "sound": 0, "left": 0, "changed": [], "who": "", "project": None, "undo": 0, "redo": 0, "format": None, "skill": None}
    # ---------- the videos ----------
    def videos(self):
        on = self.name() if self.chat and (self.chat.at_work() or self.chat.waits_for_limit()) else None; return [{**v, "working": v["name"] == on} for v in library.projects(APP)]
    def recordings(self):
        """the raw recordings in the folder Claude works in, newest first: where a new video can begin"""
        out = []
        if not self.work: return out
        for place, done in (("footage", False), ("analyzed footage/*", True)):
            for f in glob.glob(os.path.join(glob.escape(self.work), place, "*.*")):
                if f.rsplit(".", 1)[-1].lower() in KINDS["video"]: out.append({"name": os.path.splitext(os.path.basename(f))[0], "path": f.replace("\\", "/"), "at": os.path.getmtime(f), "size": os.path.getsize(f), "analyzed": done})
        return sorted(out, key=lambda x: -x["at"])[:30]
    def there(self, name):
        hit = next((v for v in self.videos() if v["name"] == name), None)
        if not hit: raise check.Refused("This video is not there any more.")
        return hit
    def shut(self):
        """no video is open any more"""
        with self.change:
            if self.chat: self.chat.close()
            if self.show: self.show.over = True
            self.show = self.chat = None; self.tell(self.state())
    def name(self): return None if not self.show else os.path.relpath(self.show.dir, APP).replace("\\", "/") if os.path.splitdrive(self.show.dir)[0].lower() == os.path.splitdrive(APP)[0].lower() else self.show.dir
    def open(self, path, keep_chat=False):
        """keep_chat: Claude opened it, so the conversation goes along"""
        with self.change:
            path = os.path.abspath(path)
            if not os.path.exists(path): raise check.Refused(f"there is no project here: {path}")
            if not self.work: raise check.Refused("Choose the folder Claude works in first: the start page asks for it.")
            if self.show and self.show.path == path: return
            if self.crew and self.crew.running(): self.crew.stop()           # it builds in the video that is open
            if self.show: self.show.over = True
            self.mine = []; self.show = Show(path, lambda: self.tell(self.state())); threading.Thread(target=self.show.watch, daemon=True).start()
            if self.chat and keep_chat: self.chat.go_along(self.show.dir)
            else:
                if self.chat: self.chat.close()
                self.chat = Chat(self.show.dir, self.work, [d for d in EXTRA if os.path.isdir(d)], self.tell, self.address, self.key, self.info, self.chat, lambda: self.settings.d)
            diary.note("video", opened=self.name(), by="Claude" if keep_chat else "you"); self.remember(); self.tell(self.state()); self.tell({"type": "chat_all", **self.chat.state()}); self.tell(self.folders())
    # ---------- the folder Claude works in ----------
    def folders(self): return {"type": "folder", "work": self.work, "recent": [f for f in self.recent if f == self.work or os.path.isdir(f)], "elsewhere": self.chat.elsewhere() if self.chat else []}
    def work_in(self, folder):
        """stays until the owner chooses another one, also after the app was closed"""
        folder = os.path.abspath(str(folder)).replace("\\", "/")
        if not os.path.isdir(folder): raise check.Refused(f"there is no folder {folder}")
        with self.change:
            if same(folder) == same(self.work): return
            if self.chat and self.chat.at_work(): raise check.Refused("Claude is still working. Wait until it is done, or press Stop, then change the folder.")
            self.work = folder; self.recent = [folder, *(f for f in self.recent if same(f) != same(folder))][:8]; self.remember(); self.chat and self.chat.move(folder); self.tell(self.folders())
    def pick(self, what, begin=None):
        """the window of Windows to choose a folder, or files"""
        if not self.picking.acquire(blocking=False): raise check.Refused("The window to choose is already open; it may be behind this one.")
        try: r = subprocess.run([sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(HERE, "pick.py"), what, begin or self.work or os.path.expanduser("~")], capture_output=True, text=True, encoding="utf-8")
        finally: self.picking.release()
        if r.returncode: print("pick:", r.stderr, flush=True); raise check.Refused("The window to choose could not be opened.")
        got = [x for x in r.stdout.splitlines() if x.strip()]; self.picked |= {same(os.path.realpath(x)) for x in got}; return got
    def may(self, path, writing=False):
        """nothing outside the app's folders, the chosen work folder, or what the owner chose in a window of Windows is read or written because a page or a tool said so
        (writing: only the app's skills folder, the work folder, or a place chosen in the window "Save a copy")"""
        p = str(path or "").strip().strip('"')
        if not p: raise check.Refused("choose a file first")
        q = same(os.path.realpath(os.path.abspath(p)))
        roots = [os.path.join(APP, "skills"), *([self.work] if self.work else [])] if writing else [APP, *([self.work] if self.work else [])]
        inside = lambda r: q == r or q.startswith(r.rstrip("\\/") + os.sep)
        if any(inside(same(os.path.realpath(r))) for r in roots) or q in self.picked or any(inside(d) for d in self.picked if os.path.isdir(d)): return p.replace("\\", "/")
        raise check.Refused(f"I only use files from this app, from the folder Claude works in, or ones you choose in the window: {os.path.basename(p) or p}")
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
        if not self.show: raise check.Refused("Open a video first, then give Claude the file.")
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
    def new(self, title, keep_chat=False, shape="short", fmt=None):
        if not self.work: raise check.Refused("Choose the folder Claude works in first: the start page asks for it.")
        title = " ".join(str(title).split())[:80] or "New video"; base = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")[:40] or "video"; name, n = base, 2
        while os.path.exists(os.path.join(APP, "projects", name)): name = f"{base}_{n}"; n += 1
        path = os.path.join(APP, "projects", name, "project.json"); ok, a = Edit(path).run([{"do": "new", "title": title, **SHAPES.get(shape, SHORT)}], "you")
        if not ok: raise check.Refused(a)
        if fmt: SU.use(os.path.dirname(path), fmt)
        self.open(path, keep_chat)
    def remember(self):
        os.makedirs(os.path.dirname(NOTE), exist_ok=True)
        with open(NOTE, "w", encoding="utf-8") as f: json.dump({"address": self.address, "key": self.key, "pid": os.getpid(), "version": self.version, "work": self.work, "recent": self.recent}, f)
    # ---------- changes ----------
    def edit(self, calls, who):
        with self.change:
            e = Edit(self.show.path); ok, a = e.run(calls, who)
            if ok and e.did: self.show.changed, self.show.who = list(dict.fromkeys(e.changed)), who; self.show.now()
            if who == "you" and ok and any(c.get("do") not in ("show", "find") for c in calls): self.mine.append("went back to an earlier version" if calls[0].get("do") == "undo" else "went forward again to a newer version" if calls[0].get("do") == "redo" else "changed something by hand")
            if who == "you": diary.note("change", video=self.name(), by=who, calls=calls, ok=ok, answer=a[:1000])
            return ok, a
    def look(self, at, place=None):
        s = self.show
        if not s.dr: raise check.Refused(s.problem or "the project is still being opened")
        if place and place != "video":
            m, media = s.dr.proj.m.get(place, {}), s.dr.media
            if "fps" not in m or s.dr.p["resources"].get(place, {}).get("type") != "footage": raise check.Refused(f"there is no recording '{place}'")
            at = [min(max(0.0, float(t)), m["length"] - 0.02) for t in at[:12]]; media.fetch({place: {media.index(place, t) for t in at}}); w = 1280 if len(at) == 1 else 640 if len(at) < 7 else 480; h = round(w * m["height"] / m["width"]); cols = min(3, len(at)); out = Image.new("RGB", (cols * w, -(-len(at) // cols) * h))
            for n, t in enumerate(at):
                im = Image.open(media.frame_file(place, media.index(place, t))).convert("RGB").resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), f"{t:.2f}", font=font("Arial Bold", 24), fill=(255, 255, 0), stroke_width=3, stroke_fill=(0, 0, 0)); out.paste(im, (n % cols * w, n // cols * h))
            f = io.BytesIO(); out.save(f, "JPEG", quality=85); return f.getvalue(), f"Each picture is {w} x {h}; the recording is {m['width']} x {m['height']}, so multiply by {m['width'] / w:.3f} for its own pixels."
        with s.drawing: f = render.look(s.dr, [min(max(0.0, float(t)), s.dr.total - 1e-3) for t in at[:12]], os.path.join(s.folder, "look.jpg"))
        with open(f, "rb") as x: return x.read(), ""
    # ---------- the finished file ----------
    def out(self): return self.settings.d["out"] or OUT
    def export(self, folder=None, name=None, phone=None):
        """makes the finished file and puts it where the owner wants it: never over a file that is there already"""
        if self.making and self.making["busy"]: return f"It is being made: {self.making['text']}"
        s = self.show
        if not s: raise check.Refused("open a video first")
        if s.problem: raise check.Refused(s.problem)
        if not s.plan: raise check.Refused("The video is still being opened. Try again in a moment.")
        if not any(t["items"] for t in s.plan["tracks"]): raise check.Refused("there is nothing in this video yet")
        folder = os.path.abspath(folder or self.out()).replace("\\", "/"); name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", str(name or s.plan["title"]).strip()); name = re.sub(r"\.mp4$", "", name, flags=re.I).strip(" .")[:120] or "video"
        try: os.makedirs(folder, exist_ok=True)
        except OSError: raise check.Refused(f"This folder cannot be used: {folder}")
        if min(shutil.disk_usage(folder).free, shutil.disk_usage(s.dir).free) < 1.5e9: raise check.Refused("There is not enough free space on the disk for a finished video (1.5 GB is needed while it is made).")
        self.making = {"busy": True, "text": "getting ready", "share": 0, "file": "", "project": self.name()}; diary.note("export", video=self.name(), title=s.plan["title"], folder=folder, name=name); self.tell({"type": "making", **self.making}); threading.Thread(target=self.make, args=(s.path, folder, name, self.settings.d["phone"] if phone is None else bool(phone)), daemon=True).start(); return f"Started. It takes a few minutes; the app shows how far it is. The file will be {folder}/{name}.mp4"
    def make(self, *a):
        try: self._make(*a)
        except Exception as e:
            print("make:", repr(e), flush=True); m = self.making; m.update(busy=False, share=0, file="", text=f"The video could not be made ({e.__class__.__name__}: {e})"); diary.note("export done", ok=False, why=repr(e)); self.tell({"type": "making", **m})
    def _make(self, path, folder, name, phone=False):
        m, tmp = self.making, os.path.join(os.path.dirname(path), "cache", "finished.mp4"); last = ""; t0 = time.time()
        p = subprocess.Popen([sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(HERE, "render.py"), path, "--out", tmp], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        for l in p.stdout:
            last = l.strip() or last; g = re.match(r"picture (\d+) of (\d+)", l); done = int(g[1]) / int(g[2]) if g else m["share"]; left = (time.time() - t0) * (1 - done) / done if g and done > 0.04 else 0
            m.update(text=f"{round(done * 100)}%" + (f", about {max(1, round(left / 60))} min left" if left else "") if g else "getting ready", share=done); self.tell({"type": "making", **m})
        ok, f, why = p.wait() == 0, f"{folder}/{name}.mp4", last
        if ok:
            f = free(f)
            try: shutil.move(tmp, f)
            except OSError as e: ok, why = False, f"it could not be put into {folder} ({e})"
        small = ""
        if ok and phone: m.update(text="the copy for the phone", share=1); self.tell({"type": "making", **m}); small = " (and a small copy for the phone)" if self.small_copy(f, os.path.dirname(tmp)) else ". The small copy for the phone did not work"
        m.update(busy=False, share=1 if ok else 0, text=f"The video is ready: {os.path.basename(f)}{small}" if ok else f"The video could not be made: {why}", file=f if ok else "", format=FU.belongs(os.path.dirname(path)) if ok else None); diary.note("export done", ok=ok, file=m["file"], seconds=round(time.time() - t0), why="" if ok else why); self.tell({"type": "making", **m})
    def picture(self, at):
        """this very moment as a picture in full size, for a thumbnail"""
        s = self.show; b = s.real(min(s.dr.count - 1, max(0, round(at * s.dr.fps)))); os.makedirs(self.out(), exist_ok=True); base = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", s.plan["title"]).strip(" .")[:100] or "video"; name = os.path.basename(free(os.path.join(self.out(), f"{base} at {at:.1f} s.jpg")))
        Image.open(io.BytesIO(b)).convert("RGB").save(os.path.join(self.out(), name), quality=95); return name
    def steps(self):
        """every version of the open video, newest first, with the words of the owner that led to it"""
        h = History(self.show.dir); asked = sorted((e["at"], e["text"]) for e in self.chat.everything() if e["kind"] == "you" and e.get("at")); out = []
        for n, s in enumerate(h.steps):
            try: t = time.mktime(time.strptime(s["time"], "%Y-%m-%d %H:%M:%S"))
            except (ValueError, KeyError): t = 0
            why = next((x for at, x in reversed(asked) if at <= t + 1), "") if s.get("who") == "Claude" else ""; out.append({"n": n, "sign": f"{s.get('time')} {s.get('p')} {s.get('m')}", "at": t, "who": s.get("who"), "what": changed(str(s.get("what"))), "why": why[:160], "now": n == h.at})
        return out[::-1]
    def version_back(self, n, sign):
        """exactly the version that was clicked, also if the video was changed while the list was open"""
        with self.change:
            h, p = History(self.show.dir), check.read(self.show.path)
            if not 0 <= n < len(h.steps) or sign != f"{h.steps[n].get('time')} {h.steps[n].get('p')} {h.steps[n].get('m')}": return False, "The list of versions has changed meanwhile. Open it again."
            at = h.at
            if h.load(at)[0] != p:                                           # changed outside the functions: going back keeps that as a version of its own first, and forgets the ones after it
                if n > at: return False, "The video was changed since that version, so there is no way forward to it any more."
                at += 1
            return (True, "") if n == at else self.edit([{"do": "undo" if n < at else "redo", "steps": abs(n - at)}], "you")
    def small_copy(self, f, work, most=28.5):
        """a copy under 30 MB, so it can be sent to the phone. most: megabytes"""
        try:
            long = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True, timeout=60).stdout); rate = min(6000, int(most * 8000 / long) - 128); to, log = free(f[:-4] + "_phone.mp4"), os.path.join(work, "two")
            if os.path.getsize(f) < most * 1e6: shutil.copyfile(f, to); return True
            for n, out in ((1, ["-an", "-f", "null", "NUL"]), (2, ["-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", to])):
                if subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", f, "-vf", "scale='if(gt(iw,ih),-2,720)':'if(gt(iw,ih),720,-2)'", "-c:v", "libx264", "-preset", "medium", "-b:v", f"{rate}k", "-pass", str(n), "-passlogfile", log, *out]).returncode: return False
            return os.path.getsize(to) < 30e6
        except (OSError, ValueError, subprocess.SubprocessError) as e: print("phone copy:", repr(e), flush=True); return False
    def reveal(self, path):
        """shows it in the Windows Explorer"""
        path = os.path.normpath(path)
        if not os.path.exists(path): raise check.Refused(f"it is not there any more: {path}")
        subprocess.Popen(f'explorer /select,"{path}"' if os.path.isfile(path) else ["explorer", path])
    # ---------- what the window and Claude ask for ----------
    def crew_start(self, a):
        """a whole flow, or one job for one agent"""
        flow0 = next((f for f in crew.flows() if f["id"] == a.get("flow")), None) if a.get("flow") and not a.get("agent") else None; alone = bool(flow0 and flow0.get("video") is False)
        if not self.show and not alone: raise check.Refused("open a video first")
        if self.crew and self.crew.running(): raise check.Refused("The crew is still at work. Wait until it is done, or stop it.")
        if self.show and not alone and (self.show.problem or not self.show.plan): raise check.Refused(self.show.problem or "The video is still being opened. Try again in a moment.")
        if a.get("agent"): r = crew.Task(self, a["agent"], str(a.get("task") or ""), program)
        elif not a.get("flow") and a.get("plan"):                            # a plan made on the fly (crew-director); a flow's "plan" is its plan file
            try: r = crew.PlanRun(self, a["plan"], program, a.get("again_job"))
            except ValueError as e: raise check.Refused(str(e) if a.get("again_job") else f"the plan does not fit yet: {e}")
        else:
            flow = next((f for f in crew.flows() if f["id"] == (a.get("flow") or "build_video")), None)
            if not flow: raise check.Refused(f"there is no flow '{a.get('flow')}'. There are: {', '.join(f['id'] for f in crew.flows())}")
            bad = crew.wrong(flow, [x["id"] for x in crew.agents()])
            if bad: raise check.Refused("this crew cannot work yet: " + "; ".join(bad))
            r = crew.Run(self, flow, a, program, a.get("title") or "")
        self.crew = r; diary.note("crew", video=self.name(), run=r.id, flow=r.flow["id"], task=a.get("task"), given=a); said = getattr(self, "pending_said", ""); self.pending_said = ""
        chips = getattr(self, "pending_chips", None); self.pending_chips = None
        if said and self.chat: self.chat.say("you", said, to="crew", **({"mentions": [{k: m.get(k) for k in ("n", "kind", "id", "label", "at") if isinstance(m, dict)} for m in chips[:30]]} if chips else {}))                        # the owner's own words, sent to the crew instead of Claude
        self.chat and self.show and self.chat.say("crew", r.title, run=r.id); threading.Thread(target=self.crew_run, args=(r,), daemon=True).start(); return r
    def crew_run(self, r):
        r.tell(True); r.go()
        if r.given.get("format") and r.state == "done":                         # the reader crew learnt a format's style: it comes into the format
            try: got = FU.learnt(r.given["format"], str(r.given.get("work") or "")); got and setattr(r, "report", (r.report or "") + f" The style came into the format {r.given['format']}: {got['findings']} findings, {got['sure']} sure."); self.tell({"type": "formats"})
            except (OSError, ValueError, KeyError) as e: print("format learnt:", repr(e), flush=True)
        said = {"done": "is done", "stopped": "was stopped", "failed": "did not get through"}[r.state]; words = r.report or next((j["report"] for j in reversed(r.jobs) if j["report"] and j["state"] in ("done", "failed") and j["agent"]), ""); self.news.append(f"the crew ({r.title}) {said}: {words}"[:1500])
        if self.chat and self.show and r.video == self.name(): self.chat.say("note", f"The crew {said}" + (f", after {round(r.ended - r.started)} s" if r.ended and r.ended - r.started < 90 else f", after {round((r.ended - r.started) / 60)} min" if r.ended else "") + (f": {words.splitlines()[0][:300]}" if words and r.state != "stopped" else ". What it did so far stays in the video." if r.state == "stopped" else "."))
    def crew_state(self):
        old = []
        for f in sorted(glob.glob(os.path.join(APP, "projects", "*", "crew", "*.json")) + glob.glob(os.path.join(APP, "cache", "crew", "runs", "*.json")), key=os.path.basename, reverse=True)[:30]:
            d = crew.load(f, None)
            if d: old.append({k: d.get(k) for k in ("id", "flow", "video", "title", "state", "started", "ended", "worth", "percent")}); old[-1]["state"] = "stopped" if d.get("state") == "run" and not (self.crew and self.crew.id == d.get("id") and self.crew.running()) else d.get("state")      # the app was closed in the middle of it
        return {"flows": crew.flows(), "agents": crew.agents(), "kinds": crew.kinds(), "capability": crew.capability(), "runs": sorted(old, key=lambda x: -(x["started"] or 0)), "run": self.crew.out() if self.crew else None}
    def crew_do(self, a):
        try: return self._crew_do(a)
        except check.Refused: raise
        except (ValueError, KeyError, TypeError, AttributeError) as e: raise check.Refused(f"The crew could not do that: {e}")      # said in words, never a crash
    def _crew_do(self, a):
        what = a.get("do")
        if what == "start":
            if a.get("said") and self.chat and not (self.crew and self.crew.running()): self.pending_said = str(a["said"])[:4000]; self.pending_chips = a.get("mentions") if isinstance(a.get("mentions"), list) else None
            try: return {"ok": True, "run": self.crew_start(a).out()}
            finally: self.pending_said, self.pending_chips = "", None      # they belong to this start only, also when it was refused
        if what == "stop" and self.crew: self.crew.stop(a.get("job"))
        elif what == "again" and not a.get("job"):
            r = self.crew
            if not r or r.running() or r.flow["id"] == "task" or not self.show or r.video != self.name(): raise check.Refused("There is no stopped run of this video to go on with.")
            if isinstance(r, crew.PlanRun): raise check.Refused("A plan run cannot go on where it stopped: its parts were built side by side. Do a missing or weak part again with its own button (again on that job), or start the plan once more in a new, empty video.")
            return {"ok": True, "run": self.crew_start({**r.given, "flow": r.flow["id"], "resume": True}).out()}
        elif what == "again":
            j = next((j for j in self.crew.jobs if j["id"] == a.get("job")), None) if self.crew else None
            if not j or not self.show or self.crew.video != self.name(): raise check.Refused("This job cannot be done again: its run is not open any more.")
            if isinstance(self.crew, crew.PlanRun): return {"ok": True, "run": self.crew_start({"plan": self.crew.given, "again_job": j["id"]}).out()}
            if not j["agent"]: raise check.Refused("This job is done by the app itself: it cannot be done again alone.")
            L = next((p["lines"] for p in self.crew.parts if p["n"] == j["part"]), None); s0 = next((x for x in self.crew.steps if x["id"] == j["step"]), {})
            self.crew_start({"agent": j["agent"], "task": j.get("task") or f"{s0.get('task') or j['title']}" + (f" Only for the lines {L[0]} to {L[-1]}: look at what is there first, then make it better." if L else "")})
        elif what == "run":
            f = next((f for f in glob.glob(os.path.join(APP, "projects", "*", "crew", "*.json")) + glob.glob(os.path.join(APP, "cache", "crew", "runs", "*.json")) if os.path.basename(f)[:-5] == str(a.get("id"))), None); d = crew.load(f, None) if f else None
            if d and d.get("state") == "run" and not (self.crew and self.crew.id == d["id"]): d["state"] = "stopped"; [j.update(state="stopped", now="") for j in d["jobs"] if j["state"] in ("run", "wait")]
            return {"ok": bool(d), "run": self.crew.out() if self.crew and d and self.crew.id == d["id"] else d}
        elif what in ("set", "reset", "step"): crew.change(a)
        return {"ok": True}
    def tool(self, name, a, who=""):
        text = lambda s, bad=False: {"content": [{"type": "text", "text": FU.nomoney(s)}], **({"isError": True} if bad else {})}
        try:
            if name != "videos" and not self.show and not (name in ("format", "skill") or name == "crew" and (a.get("check_plan") or a.get("show") == "kinds" or any(f["id"] == a.get("flow") and f.get("video") is False for f in crew.flows()))): raise check.Refused("no video is open in the app")
            if name in ("format", "skill"): r = self.skill_tool(a); return text(*r) if isinstance(r, tuple) else text(r)
            if who.startswith("Crew") and not (self.crew and self.crew.running() and self.crew.show is self.show and who.startswith(f"Crew {self.crew.id}:")): raise check.Refused("the crew was stopped")
            if name == "edit":
                calls = a.get("calls"); calls = json.loads(calls) if isinstance(calls, str) else calls; calls = [calls] if isinstance(calls, dict) else calls
                if not isinstance(calls, list) or not calls: raise check.Refused('send calls: a list like [{"do": "show"}]')
                ok, s = self.edit(calls, re.sub(r"^Crew \S+:", "Crew:", who) or "Claude")
                if who.startswith("Crew") and self.crew and hasattr(self.crew, "logged"): self.crew.logged(who, calls, ok)      # the run's own log: who touched what (the fit check reads it)
                return text(s, not ok)
            if name == "look": f, s = self.look(a["at"], a.get("in")); return {"content": [{"type": "image", "data": base64.b64encode(f).decode(), "mimeType": "image/jpeg"}, *([{"type": "text", "text": s}] if s else [])]}
            if name == "videos":
                if a.get("new"): self.new(a["new"], True, a.get("shape")); return text(f"The empty video \"{a['new']}\" is open. Its files lie in {self.show.dir}")
                if a.get("open"):
                    hit = [v for v in self.videos() if a["open"].lower() in (v["name"].lower(), v["title"].lower(), os.path.basename(v["name"]).lower())]
                    if not hit: raise check.Refused(f"there is no video '{a['open']}'. There are: {', '.join(v['name'] for v in self.videos())}")
                    self.open(hit[0]["path"], True); return text(f"\"{hit[0]['title']}\" is open")
                return text("\n".join(f"{v['name']}: {v['title']}{'  (open)' if v['name'] == self.name() else ''}" for v in self.videos()) or "none yet")
            if name == "export": return text(self.export(a.get("folder"), a.get("name")))
            if name == "crew" and a.get("show") == "kinds": return text(crew.kinds_text())
            if name == "crew" and a.get("check_plan"):
                try: _, parts, jobs = crew.checked(a["check_plan"])
                except ValueError as e: return text(f"The plan does not fit yet: {e}", True)
                return text("The plan fits. Who does what (nothing was started):\n" + crew.drawn_plan(parts, jobs) + f"\nLikely cost: about {FU.dwords(crew.likely(jobs))}")
            if name == "crew" and (a.get("make_agent") or a.get("make_flow") or a.get("show")):
                if a.get("make_agent"): i = crew.write_agent(a["make_agent"]); diary.note("crew agent written", agent=i); return text(f"The agent '{i}' is written and shows on the Crew page. Try it alone first: crew(agent: \"{i}\", task: ...) on a small thing, then tell the owner what it found and what it cost.")
                if a.get("make_flow"): i = crew.write_flow(a["make_flow"]); diary.note("crew flow written", flow=i); f = next(x for x in crew.flows() if x["id"] == i); return text(f"The flow '{i}' is written and fits. It shows on the Crew page.\n{crew.drawn(f)}")
                f = next((x for x in crew.flows() if x["id"] == a["show"]), None)
                if not f: raise check.Refused(f"there is no flow '{a['show']}'. There are: {', '.join(x['id'] for x in crew.flows())}")
                return text(crew.drawn(f) + "\n" + json.dumps({k: v for k, v in f.items() if k in ("name", "about", "steps")}, ensure_ascii=False)[:6000])
            if name == "crew":
                if a.get("agent") or a.get("flow") or a.get("plan"):
                    r = self.crew_start(a); t0 = time.time()
                    while a.get("agent") and r.running() and time.time() - t0 < 100: time.sleep(1)      # one agent is quick: its answer comes back at once
                    if not r.running(): return text(f"The crew's {r.title} {'is done' if r.state == 'done' else 'did not get through'} after {round(time.time() - t0)} s, for {FU.dwords(r.out()['worth'])} of tokens (about {max(1, round(r.out()['worth'] * 2))}% of a 5-hour limit or less). The owner sees the same in the card. It said:\n{r.report or next((j['report'] for j in r.jobs if j['report']), 'nothing')}"[:6000])
                    return text(f"The crew works on \"{r.title}\". The owner sees it live in the card below, and a line in the chat says when it is done; you will read the result with their next message. Tell them that in one sentence, without promising to report it yourself, and end your turn; do not wait or look.")
                r = self.crew; return text("Agents: " + "; ".join(f"{x['id']} ({x['model']}): {x['about']}" for x in crew.agents()) + "\nFlows: " + "; ".join(f"{f['id']}: {f['about']}" for f in crew.flows()) + (f"\nLast run \"{r.title}\": {r.state}, {sum(j['state'] == 'done' for j in r.jobs)} of {len(r.jobs)} jobs done. {r.report}" if r else ""))
            raise check.Refused(f"there is no tool '{name}'")
        except (check.Refused, ValueError, KeyError, TypeError) as e: return text(f"Refused: {e}", True)
        except (Exception, SystemExit) as e: print("tool", name, "failed:", repr(e), flush=True); return text(f"The app made a mistake ({e.__class__.__name__}: {e}). Nothing was changed by this call.", True)
    # ---------- formats: one kind of video of one channel (engine/formats_ui.py) ----------
    def reading(self): return {self.crew.given.get("format")} if self.crew and self.crew.running() and self.crew.given.get("format") else set()
    def formats_list(self):
        L, problem = SU.listing(); SU.settle(self.live()) if not self.live() else None; C = SU.cards(self.reading())
        return {"formats": C, "drafts": SU.drafts(), "work": [w.view() for w in self.works.values()], "waiting": sum(c.get("waiting") or 0 for c in C), "problem": problem, "running": SU.running_name(self)}
    def format_learn(self, a):
        fmt = re.sub(r"[^a-z0-9_]+", "_", str(a.get("format") or a.get("name") or "").lower()).strip("_")
        if not fmt: raise check.Refused("give the format a name")
        vids = [str(v) for v in (a.get("videos") or []) if str(v).strip()]
        for v in vids: self.may(v)
        if fmt not in FU.names(): FU.formats.create(fmt, str(a.get("channel") or ""), str(a.get("about") or "")); diary.note("format", event="created", format=fmt, how="learn from finished videos")
        given, est = FU.learn_given(fmt, vids, a.get("titles") if isinstance(a.get("titles"), dict) else None); r = self.crew_start(given); self.tell({"type": "formats"}); return r, est
    def format_new(self, a):
        fmt = re.sub(r"[^a-z0-9_]+", "_", str(a.get("name") or "").lower()).strip("_")
        if not fmt: raise check.Refused("give the format a name")
        if fmt in FU.names(): raise check.Refused(f"there is a format '{fmt}' already")
        FU.formats.create(fmt, str(a.get("channel") or ""), str(a.get("about") or "")); diary.note("format", event="created", format=fmt, how="from the videos made here"); self.tell({"type": "formats"}); return fmt
    def format_keep(self, fmt=None, video=None):
        if not self.show: raise check.Refused("open the video first")
        fmt = fmt or FU.belongs(self.show.dir)
        if not fmt: raise check.Refused("this video belongs to no format yet: choose one first")
        n, c = FU.keep_example(fmt, self.show.dir, diary.LOGS)
        if video and os.path.isfile(video):
            try: shutil.copyfile(video, FU.formats.home(fmt, "examples", n, "video.mp4"))
            except OSError: pass
        SU.of(self.show.dir) or SU.use(self.show.dir, fmt); self.tell({"type": "formats"}); return n, c
    def format_start(self, fmt, kind, title, steps):
        w = FU.Work(self, fmt, kind, title, steps)
        if self.chat and self.show: w.entry = self.chat.say("work", w.words(), work=w.id, state="run")
        return self.begin(w)
    def format_dry(self, fmt, steps):
        """what the steps will cost, before anything is paid: the tools that know --dry say it; the others from what was measured"""
        out, env = [], {**os.environ, "FORMAT_APP": NOTE, "FORMAT_SPEND": FU.SPEND, "PYTHONIOENCODING": "utf-8"}
        for s in steps:
            if s[0] in ("format_replay.py", "format_run.py") or (s[0] == "format_fact.py" and s[1:2] and s[1] in ("replay", "run")):
                try: r = subprocess.run([sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(FU.TOOLS, s[0]), *s[1:], "--dry"], cwd=APP, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); said = FU.nomoney((r.stdout + r.stderr).strip()[-600:])
                except subprocess.TimeoutExpired: said = "(it took too long to say)"
                out.append(f"{' '.join(s)}: {said or 'no estimate printed'}")
            else: out.append(f"{' '.join(s)}: " + {"apart": f"about {FU.dwords(0.30)} (Opus reads the examples once)", "choose": "free (code)", "add": "free (code)", "undo": "free", "param": "free (code)", "note": f"about {FU.dwords(0.001)} (Haiku)"}.get(s[1] if len(s) > 1 else "", f"about {FU.dwords(0.05)} to {FU.dwords(0.30)} (a judge)" if s[0] == "format_judge.py" else "not known before"))
        return out
    def format_tool(self, a):
        what = str(a.get("do") or a.get("action") or "list"); fmt = str(a.get("format") or "") or (FU.belongs(self.show.dir) if self.show else "") or ""
        need = lambda: FU.known(fmt) if fmt else (_ for _ in ()).throw(check.Refused("say which format"))
        if what == "list":
            L = [FU.card(n, self.reading()) for n in FU.names()]
            return ("\n".join(f"{c['name']} ({c['channel'] or 'no channel'}): {c['stands']}. {c['more']} Examples {c['examples']}, runs {c['runs']}; one video: flagship {FU.dwords(c['price']['flagship'] or 0)}, now {FU.dwords(c['price']['now'] or 0)}; {c['waiting']} waiting for the owner" for c in L) or "No formats yet.") + (f"\nThe open video belongs to {FU.belongs(self.show.dir)}." if self.show and FU.belongs(self.show.dir) else ""),
        if what == "show":
            need(); d = FU.detail(fmt, self.reading())
            return (f"{fmt}: {d['stands']}. {d['more']}\nAbout: {d['about']}\nStyle: {(d['summary'] or d['style'])[:1500]}\nSure ({len(d['sure'])}): " + "; ".join(x['what'][:120] for x in d['sure'][:12]) + f"\nTo try ({len(d['unsure'])}): " + "; ".join(f"{x['what'][:100]} -> {x['try'][:120]}" for x in d['unsure'])
                    + "\nJobs (workflow v" + str(d['current']) + "): " + "; ".join(f"{j['id']} = {j['who']} {FU.dwords(j['price'] or 0)} ({FU.nomoney(j['verdict'][:90])})" for j in d['jobs']) + "\nRules: " + ("; ".join(f"{r['id']} [{r['scope']}, {r['sure']}{'' if r.get('active', True) else ', removed'}] {r['rule'][:120]}" for r in d['rules']) or "none")
                    + f"\nExamples: {', '.join(e['n'] + ' ' + e['title'] for e in d['examples']) or 'none'}\nWaiting for the owner: " + ("; ".join(f"{q['id']} ({q['kind']}): {q['question'][:120]}" for q in d['queue'] if q.get('answer') is None) or "nothing")),
        if what == "learn":
            r, est = self.format_learn({**a, "format": fmt}); return f"The reader crew started on {est['videos']} video(s) for the format {r.given['format']}: {est['words']} The owner sees it live in the card and on the page Formats; when it is done the style comes into the format by itself. Tell them that in one or two sentences and end your turn.",
        if what == "keep_example":
            n, c = self.format_keep(fmt or None); return f"The open video is now example {n} of {fmt or FU.belongs(self.show.dir)} (its chat cost {FU.dwords(c.get('flagship') or 0)})."
        if what in ("run", "judge") and SU.file_of(fmt) and not SU.show(fmt).get("adopted"):      # the older format tools cannot read a skill file
            raise check.Refused(f"{fmt} is a skill with a file: its videos are made on its page with the button 'Make a video with this skill' (the owner gives the recording and what happens; the form shows the cost first). Tell the owner that; a video from a kept first video's recording is compared with the flagship's by itself")
        if what == "build" and SU.file_of(fmt) and not SU.show(fmt).get("adopted"):     # a skill is built by its creator from its kept first videos, not by the older format tools (they never write the file)
            ex = [str((FU.formats.read(fmt, f"examples/{e}/where.json") or {}).get("project") or "") for e in FU.formats.examples(fmt)]; ex = [e.replace("\\", "/") for e in ex if e and os.path.isfile(os.path.join(e, "project.json"))]
            raise check.Refused(f"{fmt} is a skill with a file: build it with do: create, skill: {fmt}, examples: {json.dumps(ex)} (its kept first videos; the first call returns the plan and the cost and starts nothing, then tell the owner and call again with go: true)")
        if what in ("build", "run", "judge"):
            need(); steps = FU.checked(fmt, a.get("steps") or ([["format_build.py", "apart", fmt]] if what == "build" else None)); key = json.dumps(steps)
            if not a.get("go"):                                                      # build, run and judge pay: the cost is told first, every time
                self.format_asked = getattr(self, "format_asked", set()) | {key}; est = self.format_dry(fmt, steps)
                return "Nothing was started. What it will cost:\n" + "\n".join(est) + "\nTell the owner the cost in one sentence; when they agree, call again with the same steps and go: true.",
            if key not in getattr(self, "format_asked", set()): raise check.Refused(f"ask for the cost first: call {what} without go, tell the owner, then call again with go: true")
            w = self.format_start(fmt, what, {"build": f"Building the workflow of {fmt}", "run": f"Making a video with the workflow of {fmt}", "judge": f"Judging a video of {fmt}"}[what], steps)
            return f"Started ({w.id}): {len(steps)} step(s). The owner sees it live in the chat and on the page Formats. Call format(do: status, id: {w.id}) later, or end your turn and read the result with their next message.",
        if what == "status":
            W = [self.works[a["id"]]] if a.get("id") in self.works else list(self.works.values())[-3:]
            return "\n\n".join(w.words() for w in W) or "No format work was started since the app opened.",
        if what == "stop":
            w = self.works.get(str(a.get("id"))) or next((w for w in reversed(list(self.works.values())) if w.state == "run"), None)
            if not w: raise check.Refused("no format work is running")
            w.stop(); return f"{w.title} is being stopped.",
        if what == "update":
            need(); note = str(a.get("note") or "").strip(); scope = str(a.get("scope") or "")
            if not note or scope not in ("this video", "from now on"): raise check.Refused('give note (the owner\'s words) and scope: "this video" or "from now on" (ask the owner once if they did not say)')
            src = str(a.get("video") or (self.name() if self.show else ""))
            if SU.file_of(fmt) and not SU.show(fmt).get("adopted"):            # a skill: the note goes into its file (the only truth), not the older format store (an adopted format keeps its own workflow)
                r = SU.SK.learn(fmt, note, scope); diary.note("skill", event="learnt", skill=fmt, scope=scope, note=note, version=r.get("version"), cost=r.get("cost")); self.tell({"type": "formats"})
                return f"Kept in the skill file {r.get('file')} (version {r.get('version')}, {scope}): changed {', '.join(map(str, r.get('changed') or [])) or 'nothing built'}; check: {(r.get('check') or {}).get('why') or 'ok'}; cost ${float(r.get('cost') or 0):.3f}.",
            if scope == "this video":
                r = FU.formats.learn(fmt, note, "this video", [], "sure", {"note": note, "video": src, "how": "owner"}); diary.note("format", event="updated", format=fmt, scope=scope, rule=r["id"], note=note)
                return f"Kept as {r['id']}, for this video only: the workflow does not change.",
            env = {**os.environ, "FORMAT_APP": NOTE, "FORMAT_SPEND": FU.SPEND, "PYTHONIOENCODING": "utf-8"}
            try: r = subprocess.run([sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(FU.TOOLS, "format_update.py"), "note", fmt, "From now on: " + note, "--source", src], cwd=APP, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=95, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            except subprocess.TimeoutExpired: raise check.Refused("sorting the note took too long; try again")
            if r.returncode: return f"The note could not be sorted: {(r.stdout + r.stderr)[-800:]}", True
            diary.note("format", event="updated", format=fmt, scope=scope, note=note, said=r.stdout[-1500:])
            return "Recorded from now on. What the format tools say (the plan says what follows; a param or rule change is then done with build steps, e.g. format_update.py param, or a replay of the touched job):\n" + r.stdout[-2500:],
        if what == "queue":
            W = [{"format": fmt, "item": i} for i in FU.queue(fmt, True)] if fmt else FU.waiting_all()
            return "\n".join(f"{x['format']} {x['item']['id']} ({x['item']['kind']}): {x['item']['question']} - choices {x['item'].get('choices') or [v['label'] for v in x['item'].get('videos', [])] + ['same']}" for x in W) or "Nothing waits for the owner.",
        if what == "answer":
            need(); o = FU.answer(fmt, str(a.get("id")), str(a.get("choice") or ""), str(a.get("note") or ""), a.get("scope")); self.tell({"type": "formats"}); return f"Answered {a.get('id')}: {o.get('did')}",
        if what == "back":
            need(); k = FU.back_to(fmt, a.get("version")); self.tell({"type": "formats"}); return f"The workflow of {fmt} is back to version {a.get('version')} (saved as version {k}).",
        raise check.Refused("do is one of: list, show, learn, keep_example, build, run, judge, update, queue, answer, back, status, stop")
    # ---------- skills: one file each (engine/skills_ui.py) ----------
    def skill_line(self):
        """'; skill X (file F): brief' - only at the start of a chat or when the video's skill changed, so it is not paid again and again"""
        told = self.__dict__.setdefault("skill_told", {}); p = self.name(); k = SU.of(self.show.dir); key = json.dumps(k, sort_keys=True) if k else ""
        if not (self.chat and getattr(self.chat, "session", None)): told.pop(p, None)
        if told.get(p, "") == key: return ""
        told[p] = key; return f"; skill {k['name']} (file {k['file'] or 'none yet'}): {SU.brief(k['name'])}".replace("\n", " ")[:900] if k else "; this video has no skill now"
    def begin(self, w):
        """the one place where long work starts: only one piece at a time, decided under a lock, so two quick clicks cannot start two paid jobs"""
        with self.work_lock:
            if self.busy(): raise check.Refused("Other skill work is still running. Wait for it, or stop it.")
            self.works[w.id] = w
            for k in [k for k, x in self.works.items() if x.state != "run"][:-12]: self.works.pop(k, None)           # the finished ones are not kept for ever
            threading.Thread(target=w.go, daemon=True).start()
        return w
    def busy(self): return any(x.state == "run" for x in self.works.values()) or bool(self.fetching and self.fetching["state"] == "run")
    def after_work(self, w):
        """a piece of work of a skill ended: what "Allow this once" raised goes back"""
        if w.fmt: SD.restore_once(w.fmt)
    def fetch_start(self, n, kind, line):
        """fetching one thing for a skill, in the background (the finder: a cheap model picks, code downloads, checks, cuts and measures); the page looks at self.fetching"""
        with self.work_lock:
            if self.busy(): raise check.Refused("Other skill work is still running. Wait for it, or stop it.")
            self.fetching = f = {"skill": n, "kind": kind, "line": line, "state": "run", "started": time.time(), "words": "Looking for it...", "got": 0}
            threading.Thread(target=self._fetch, args=(f,), daemon=True).start()
        return f
    def _fetch(self, f):
        try:
            import finder
            r = finder.fetch(f["line"], f["kind"], 1, skill=f["skill"], scope="skill")
            f["got"] = len(r["got"]); f["mb"] = r.get("mb", 0); f["credits"] = r.get("credits", 0); f["refused"] = [FU.plain(x) for x in r.get("refused") or []]; f["problems"] = [FU.plain(x) for x in (r.get("problems") or [])[:3]]
            f["state"] = "done" if r["got"] else "refused" if r.get("refused") else "failed"
            f["words"] = (f"Fetched {f['got']} file, {f['mb']} MB, {FU.cwords(f['credits'], 'free')}." if r["got"] else (" ".join(f["refused"]) or ("Nothing usable was found. " + " ".join(f["problems"])).strip()))
        except Exception as e: print("fetch:", repr(e), flush=True); f["state"] = "failed"; f["words"] = f"The fetch did not work out ({e.__class__.__name__}: {str(e)[:160]})."
        f["ended"] = time.time(); diary.note("skill", event="fetched", skill=f["skill"], kind=f["kind"], state=f["state"]); self.tell({"type": "formats"})
    def live(self):
        """what this app is working on now: a skill being created (its name) or a video being made ("run:" and the name)"""
        return {(x.fmt if x.kind == "create" else "run:" + x.fmt) for x in self.works.values() if x.state == "run"}
    def skill_work(self, name, command):
        """creating a skill: tools/skill_create.py runs in the hidden helper copy of the app; its progress is in formats/<name>/create.json"""
        return self.begin(FU.Work(self, name, "create", f"Creating the skill {SU.pretty(name)}", [command]))
    def shown(self, key):
        """the plan with this key was shown to the owner (a plan is valid for an hour and for one start): the second step of every paid start"""
        self.planned = {k: t for k, t in self.planned.items() if time.time() - t < 3600}; self.planned[key] = time.time()
    def shown_before(self, key, what):
        if self.planned.pop(key, None) is None: raise check.Refused(f"Show {what} and its cost first: nothing is paid before the plan has been shown.")
    def skill_projects(self): return SU.projects_made(self.videos())
    def money_words(self, pl):
        e = pl.get("estimate") or {}; steps = pl.get("steps") or []; D = FU.dwords
        return ("\n".join(f"- {FU.plain(x.get('title', ''))}" + (f" (about {D(x['cost'])})" if x.get("cost") else " (free)" if x.get("cost") == 0 else "") for x in steps) + ("\n" + "\n".join(f"- {x['what']}: {x['words']}" for x in pl.get("lines") or []) if pl.get("lines") else "") + f"\nIn all about {D(e.get('low', 0))}" + (f" to {D(e.get('high', 0))}" if round(e.get('high', 0) * 1000) != round(e.get('low', 0) * 1000) else "") + f". {FU.plain(e.get('why', ''))}").strip()
    def skill_tool(self, a):
        what = str(a.get("do") or a.get("action") or "list"); name = SU.slug(a.get("skill") or a.get("name") or a.get("format") or "") or ((SU.of(self.show.dir) or {}).get("name") if self.show else "") or ""
        need = lambda: FU.known(name) if name else (_ for _ in ()).throw(check.Refused("say which skill"))
        try:
            if what == "list":
                L = SU.cards(self.reading())
                return "\n".join(f"{c['name']}{' (' + c['channel'] + ')' if c['channel'] else ''}: {c['stands']}. File: {c['file'] or 'not written yet'}. One video: flagship {FU.dwords(c['price']['flagship'] or 0)}, now {FU.dwords(c['price']['now'] or 0)}; {c['waiting']} waiting for the owner." for c in L) or "No skills yet. Make one with create."
            if what == "show":
                need(); f = SU.file_of(name); return f"Skill file: {f or 'not written yet'}\n" + self.format_tool({**a, "do": "show", "format": name})
            if what == "open":
                n = SU.open_file(self.may(a.get("file"))); self.tell({"type": "formats"}); return f"Opened the skill {n} from {a.get('file')}. It is in the owner's list now."
            if what == "save":
                need(); f = SU.save_to(name, self.may(a.get("file"), True) if a.get("file") else None); self.tell({"type": "formats"}); return f"The skill file is written: {f}"
            if what == "create":
                for f in [*(a.get("videos") or []), *(a.get("examples") or [])]: self.may(f)
                pl = SU.plan({**a, "name": name}); key = SU.plan_key({**a, "name": name})
                if not a.get("go"):
                    self.shown(key)
                    return "Nothing was started. The plan:\n" + self.money_words(pl) + "\nTell the owner this in two sentences; when they agree, call create again with the same arguments and go: true."
                self.shown_before(key, "the plan")
                SU.start(self, {**a, "name": name}); self.tell({"type": "formats"}); return f"Started creating the skill {name}. The owner sees it live on the page Create a skill (Skills). Ask with status later."
            if what == "status" and (name and SU.progress(name)) and not a.get("id"):
                c = SU.status(name, name in self.live()); return f"{name}: {c.get('state')}, {FU.dwords(c.get('spent', 0), free='nothing paid')} so far.\n" + "\n".join(f"- {s['title']}: {s['state']}" + (f" ({s['note']})" if s.get("note") else "") for s in c.get("steps", [])) + (f"\nFile: {c['file']}" if c.get("file") else "")
            if what == "stop" and name and (SU.progress(name) or {}).get("state") == "working" and not a.get("id"):
                SU.stop(name, name in self.live()); self.tell({"type": "formats"}); return f"The creation of {name} is being stopped. What is done stays; the owner can go on."
            if what == "use":
                if not self.show: raise check.Refused("open a video first")
                r = SU.use(self.show.dir, name or None, self.may(a.get("file")) if a.get("file") else None); diary.note("skill", event="used" if r else "left", skill=(r or {}).get("name"), video=self.name()); self.tell(self.state()); return f"This video now uses the skill {r['name']} ({r['file'] or 'no file yet'})." if r else "This video uses no skill now."
        except (ValueError, KeyError, OSError) as e: raise check.Refused(str(e))
        return self.format_tool({**a, "do": what, "format": name})
    def skill_do(self, a):
        what = a.get("do"); name = SU.slug(a.get("name") or "")
        try:
            if what == "pick_videos": return {"files": [f.replace("\\", "/") for f in self.pick("files") if f.lower().rsplit(".", 1)[-1] in KINDS["video"]]}
            if what == "pick_files": return {"files": [f.replace("\\", "/") for f in self.pick("files")]}
            if what == "pick_folder":                                                  # an input of many files is given by choosing the folder that holds them
                for d in self.pick("pile")[:1]: return {"folder": d.replace("\\", "/"), "files": SU.files_in(d, a.get("kind"), a.get("pattern"))}
                return {"files": []}
            if what == "give": return {"ok": True, "needs": SU.give(name, str(a.get("id")), [self.may(f) for f in a.get("files") or []])}
            if what == "inputs": return {"ok": True, "inputs": SU.inputs(SU.known(name)), "title": SU.pretty(name)}
            if what == "canvas_new": n = SU.new_draft(); self.tell({"type": "formats"}); return {"ok": True, "name": n}
            if what == "canvas_set":
                for f in [*(a.get("videos") or []), *(a.get("examples") or [])]: self.may(f)
                n = SU.draft_set(name, a); self.tell({"type": "formats"}); return {"ok": True, "name": n}
            if what == "canvas_get": return {"ok": True, "without": SU.canvas_state(name).get("without") or []}
            if what == "canvas_drop": SU.draft_drop(name); self.tell({"type": "formats"}); return {"ok": True}
            if what == "wf_job": return {"ok": True, **SU.wf_job(name, str(a.get("job") or ""))}       # a skill's workflow: one box's panel, its model (a draft), try-outs
            if what == "wf_model": j = SU.sure("set_job_model", SU.known(name), str(a.get("job") or ""), str(a.get("model") or "")); self.tell({"type": "formats"}); return {"ok": True, "job": j}
            if what in ("wf_tryout_plan", "wf_tryout_go"):
                job, models, base = str(a.get("job") or ""), [str(m) for m in a.get("models") or []][:3], str(a.get("base") or ""); p = SU.sure("tryout_plan", SU.known(name), job, models, base); key = SU.key_of("tryout", name, job, models, base)
                if what == "wf_tryout_plan": self.shown(key); return {"ok": True, **p["plan"], "words": self.money_words(p["plan"])}
                self.shown_before(key, "what the try-out costs")
                try: self.begin(FU.Work(self, name, "run", f"Trying the job {job} of {SU.pretty(name)} with {', '.join(models)}", [["skill_run.py", SU.known(name), "--tryout", job, "--models", ",".join(models), "--base", base, "--go"]]))
                except check.Refused: self.shown(key); raise
                return {"ok": True}
            if what in ("run_plan", "run_go", "run_on_plan", "run_on") and (miss := SU.run_missing(name)):
                raise check.Refused("Not plugged in yet: " + "; ".join(x["label"] for x in miss) + ". Plug these in on the skill's canvas first (or choose Run without it).")
            if what in ("plan", "start") and not (a.get("videos") or a.get("examples") or str(a.get("words") or "").strip()):
                return {"ok": False, "why": "Not plugged in yet: something to learn from (finished videos, videos made in this app, or your own words)."} if what == "plan" else (_ for _ in ()).throw(check.Refused("Not plugged in yet: something to learn from (finished videos, videos made in this app, or your own words)."))
            if what == "run_plan":
                inp = self.run_input(a); pl = SU.run_plan(name, inp); self.shown(SU.run_key(name, inp)); return {"ok": True, **pl, "words": self.money_words(pl)}
            if what == "run_go":
                inp = self.run_input(a); SU.known(name); self.shown_before(SU.run_key(name, inp), "this video"); cmd = SU.run_command(name, inp)
                try: self.begin(FU.Work(self, name, "run", f"Making a video with the skill {SU.pretty(name)}", [cmd]))
                except check.Refused: self.shown(SU.run_key(name, inp)); raise                       # it was not started: the plan stays valid
                diary.note("skill", event="used", skill=name, video="a new video made from its form"); return {"ok": True}
            if what == "run_on_plan": r = SU.run_on_plan(name, a.get("run")); self.shown(SU.key_of("resume", name, r["id"])); return {"ok": True, **r}
            if what == "run_on":
                r = SU.run_on_plan(name, a.get("run")); key = SU.key_of("resume", name, r["id"]); self.shown_before(key, "what it still costs")
                try: self.begin(FU.Work(self, name, "run", f"Going on with a video of the skill {SU.pretty(name)}", [SU.run_on_command(name, r["id"])]))
                except check.Refused: self.shown(key); raise
                diary.note("skill", event="used", skill=name, video="a video gone on with"); return {"ok": True}
            if what == "allowance": return {"ok": True, **SD.allowance_page(name or None)}
            if what == "set_allowance": r = SD.set_allowance(name, a.get("allowance")); self.tell({"type": "formats"}); return {"ok": True, "allowance": r, **{k: v for k, v in SD.allowance_page(name).items() if k != "allowance"}}
            if what == "resources": return {"ok": True, **SD.resources_page(name)}
            if what == "res_remove": return {"ok": True, **SD.remove(name, str(a.get("id") or ""))}
            if what == "res_listened": return {"ok": True, **SD.listened(name, str(a.get("id") or ""), str(a.get("note") or ""))}
            if what == "res_give": r = SD.give(name, self.may(a.get("file")), str(a.get("kind") or ""), str(a.get("tag") or ""), str(a.get("what") or "")[:160]); self.tell({"type": "formats"}); return {"ok": True, **r}
            if what == "fetch_plan": pl = SD.fetch_plan(name, str(a.get("kind") or ""), a.get("line")); self.shown(SU.key_of("fetch", name, pl["kind"], pl["line"])); return {"ok": True, **pl}
            if what == "fetch_go":
                kind, line = str(a.get("kind") or ""), " ".join(str(a.get("line") or "").split())[:200]; self.shown_before(SU.key_of("fetch", name, kind, line), "what fetching costs")
                try: f = self.fetch_start(SU.known(name), kind, line)
                except check.Refused: self.shown(SU.key_of("fetch", name, kind, line)); raise
                return {"ok": True, "fetching": f}
            if what == "fetch_status": return {"ok": True, "fetching": self.fetching if self.fetching and self.fetching["skill"] == name else None}
            if what == "voice": return {"ok": True, **SD.voice_page(name)}
            if what == "set_voice": return {"ok": True, **SD.set_voice(name, str(a.get("role") or ""), str(a.get("voice") or ""), a.get("style"), a.get("speed"))}
            if what == "sample_plan":
                pl = SD.sample_plan(a.get("text"), str(a.get("voice") or ""), a.get("style"), a.get("speed")); self.shown(SU.key_of("sample", name, pl["text"], a.get("voice"), a.get("style") or "", a.get("speed") or 1)); return {"ok": True, **pl}
            if what == "sample_go":
                pl = SD.sample_plan(a.get("text"), str(a.get("voice") or ""), a.get("style"), a.get("speed")); key = SU.key_of("sample", name, pl["text"], a.get("voice"), a.get("style") or "", a.get("speed") or 1)
                if pl["credits"]: self.shown_before(key, "what the sample costs")
                r = SD.sample(name, a.get("text"), str(a.get("voice") or ""), a.get("style"), a.get("speed"))
                if not r.get("ok") and pl["credits"]: self.shown(key)
                self.tell({"type": "formats"}); return r
            if what == "allow_once": r = SD.allow_once(name, a.get("id")); self.tell({"type": "formats"}); return {"ok": True, **r}
            if what == "log": return {"ok": True, "lines": SD.log_page(name or None), "credits_per_dollar": credits.PER_DOLLAR}
            if what == "sound_check": return {"ok": True, **SD.sound_check(name, a.get("run"))}
            if what == "voice_key":
                for f in self.pick("key")[:1]:
                    self.picked.discard(same(os.path.realpath(f)))                         # chosen only to be the voice key: no page may read it through the other doors
                    if not os.path.isfile(f): raise check.Refused("this file is not there")
                    self.settings.change({"voice_key_file": f.replace("\\", "/")}); self.tell({"type": "settings", "settings": self.choices()}); return {"ok": True, "key": SD.key_state()}
                return {"ok": False, "key": SD.key_state()}
            if what == "voice_key_default": self.settings.change({"voice_key_file": ""}); self.tell({"type": "settings", "settings": self.choices()}); return {"ok": True, "key": SD.key_state()}
            if what == "pick_skill":
                for f in self.pick("skill", SU.SKILLS if os.path.isdir(SU.SKILLS) else None)[:1]: return {"file": f.replace("\\", "/")}
                return {"file": ""}
            if what == "pick_save":
                for f in self.pick("saveskill", SU.default_file(name))[:1]: return {"file": f.replace("\\", "/")}
                return {"file": ""}
            if what == "plan":
                for f in [*(a.get("videos") or []), *(a.get("examples") or [])]: self.may(f)
                try: pl = SU.plan(a)
                except ValueError as e: return {"ok": False, "why": str(e)}
                pl["payback"] = SU.payback(pl.get("estimate") or {}, [FU.card(n) for n in SU.listed()]); self.shown(SU.plan_key(a))
                return {"ok": True, **pl, "words": self.money_words(pl), "videos": FU.estimate(a.get("videos") or []) if a.get("videos") else None}
            if what == "start":
                for f in [*(a.get("videos") or []), *(a.get("examples") or [])]: self.may(f)
                self.shown_before(SU.plan_key(a), "the plan")
                try: r = SU.start(self, a)
                except (ValueError, check.Refused): self.shown(SU.plan_key(a)); raise
                self.tell({"type": "formats"}); return {"ok": True, "create": r}
            if what == "go_on": r = SU.go_on(self, a); self.tell({"type": "formats"}); return {"ok": True, "create": r}
            if what == "status": return {"ok": True, "create": SU.status(name, name in self.live())}
            if what == "stop": r = SU.stop(name, name in self.live()); self.tell({"type": "formats"}); return {"ok": True, "create": r}
            if what == "open": n = SU.open_file(self.may(a.get("file"))); self.tell({"type": "formats"}); return {"ok": True, "name": n}
            if what == "save": f = SU.save_to(name, self.may(a.get("file"), True) if a.get("file") else None, bool(a.get("share"))); self.tell({"type": "formats"}); return {"ok": True, "file": f}
            if what == "reveal":
                f = SU.file_of(name) if name else None
                if not f and a.get("file"): f = self.may(a.get("file"))
                if not f: raise check.Refused("this skill has no file yet")
                self.reveal(f); return {"ok": True}
            if what == "use":
                if not self.show: raise check.Refused("open a video first")
                r = SU.use(self.show.dir, name or None, self.may(a.get("file")) if a.get("file") else None); diary.note("skill", event="used" if r else "left", skill=(r or {}).get("name"), video=self.name()); self.tell(self.state()); return {"ok": True, "skill": r}
        except (ValueError, KeyError, OSError) as e: raise check.Refused(str(e))
        return None
    def run_input(self, a):
        """what the form of "make a video with this skill" sends: its files must be the owner's own choice, its text and title plain text"""
        inp = a.get("input") if isinstance(a.get("input"), dict) else {}
        return {"files": [self.may(f) for f in inp.get("files") or []], "text": str(inp.get("text") or "")[:8000], "title": " ".join(str(inp.get("title") or "").split())[:120]}
    def format_do(self, a):
        what = a.get("do"); fmt = str(a.get("name") or a.get("format") or "")
        try:
            if what == "pick": return {"files": [f.replace("\\", "/") for f in self.pick("files") if f.lower().rsplit(".", 1)[-1] in KINDS["video"]]}
            if what == "estimate": return FU.estimate([str(v) for v in a.get("videos") or []])
            if what == "learn": r, est = self.format_learn(a); return {"ok": True, "run": r.out(), "estimate": est}
            if what == "create": return {"ok": True, "name": self.format_new(a)}
            if what == "answer": o = FU.answer(FU.known(fmt), str(a["id"]), str(a.get("choice") or ""), str(a.get("note") or ""), a.get("scope") or None); self.tell({"type": "formats"}); return {"ok": True, "did": o.get("did", "")}
            if what == "back": k = FU.back_to(FU.known(fmt), int(a["version"])); self.tell({"type": "formats"}); return {"ok": True, "version": k}
            if what == "drop_rule": FU.drop_rule(FU.known(fmt), str(a["id"])); return {"ok": True}
            if what == "keep_example": n, c = self.format_keep(fmt or None, (self.making or {}).get("file") if a.get("made") else None); return {"ok": True, "n": n, "cost": c.get("flagship")}
            if what == "belong":
                if not self.show: raise check.Refused("open a video first")
                SU.use(self.show.dir, fmt or None); diary.note("format", event="video joined" if fmt else "video left", format=fmt or None, video=self.name()); self.tell(self.state()); return {"ok": True}
            if what == "stop": w = self.works.get(str(a.get("id"))); w and w.stop(); return {"ok": bool(w)}
        except (ValueError, KeyError, OSError) as e: raise check.Refused(str(e))
        return None
    def post(self, what, a):
        if what == "tool": return self.tool(a.get("name"), a.get("args") or {}, a.get("who") or "")
        if what == "crew": return self.crew_do(a)
        if what == "format": return self.format_do(a)
        if what == "skill": return self.skill_do(a)
        if what in ("edit", "say", "attach", "stop", "fresh", "choose", "export", "go_on", "shorten", "chat_back", "picture", "version", "answer", "stop_helper", "drop") and not self.show: raise check.Refused("Open a video first.")
        if what == "edit": ok, s = self.edit([{**c, "owner_said": "clicked in the app"} for c in a["calls"]], "you"); return {"ok": ok, "answer": s}
        if what == "open": self.open(self.there(a["name"])["path"])
        elif what == "new": self.new(a.get("title"), shape=a.get("shape"), fmt=a.get("format"))
        elif what == "export": return {"answer": self.export(a.get("folder"), a.get("name"), a.get("phone"))}
        elif what == "rename":
            v = self.there(a["name"]); library.rename(APP, v["name"], a["title"]); diary.note("renamed", video=v["name"], title=a["title"])
            if self.show and v["name"] == self.name(): self.show.now()
        elif what == "copy": return {"ok": True, "name": library.copy(APP, self.there(a["name"])["name"])}
        elif what == "bin":
            v = self.there(a["name"])
            if v["name"] == self.name():
                if self.working(): raise check.Refused("Claude is still working on this video, or its file is being made.")
                self.shut()
            if not library.bin(APP, v["name"]): raise check.Refused("It could not be moved to the recycle bin.")
            diary.note("moved to the recycle bin", video=v["name"])
        elif what == "settings": self.settings.change({k: v for k, v in a.items() if k != "voice_key_file"}); self.tell({"type": "settings", "settings": self.choices()})
        elif what == "pick_out":
            for f in self.pick("out", self.out() if os.path.isdir(self.out()) else None)[:1]: self.settings.change({"out": f.replace("\\", "/")}); self.tell({"type": "settings", "settings": self.choices()})
            return {"ok": True, "out": self.out()}
        elif what == "reveal":
            if a.get("out"): os.makedirs(self.out(), exist_ok=True); self.reveal(self.out())
            elif a.get("made"): self.reveal((self.making or {}).get("file") or self.out())
            else: self.reveal(os.path.dirname(self.there(a["name"])["path"]))
        elif what == "logs": os.makedirs(diary.LOGS, exist_ok=True); self.reveal(diary.LOGS)
        elif what == "version": ok, s = self.version_back(int(a["n"]), a.get("sign")); return {"ok": ok, "answer": s}
        elif what == "chat_back":
            if self.chat.at_work(): raise check.Refused("Claude is still working. Wait until it is done, or press Stop.")
            self.chat.bring_back(str(a["id"]))
        elif what == "picture": return {"ok": True, "name": self.picture(float(a.get("at") or 0))}
        elif what == "shorten": self.chat.shorten = bool(a.get("yes", True)); self.chat.told()
        elif what == "go_on": self.chat.go_on() if a.get("yes") else self.chat.wait_until(0)
        elif what == "say":
            mine, self.mine, news, self.news = list(dict.fromkeys(self.mine)), [], self.news, []
            self.chat.ask(a["text"], f"[app: video \"{self.show.plan['title'] if self.show.plan else self.name()}\" ({self.name()}){self.skill_line()}; {a.get('context', '')}{'; since your last answer the owner ' + ' and '.join(mine) + ', so the video is not as you remember it: look with show before you change or describe it' if mine else ''}{'; since your last answer ' + ' | '.join(news) if news else ''}]", a.get("marks") or [], [self.files.pop(i) for i in a.get("files") or [] if i in self.files], a.get("mentions") or [])
        elif what == "answer": self.chat.answer(a["ask"], bool(a.get("yes")), bool(a.get("always")), a.get("answers"))
        elif what == "stop": self.chat.stop()
        elif what == "stop_helper": self.chat.stop_helper(a.get("id"))
        elif what == "fresh": self.chat.fresh(); self.__dict__.setdefault("skill_told", {}).pop(self.name(), None)
        elif what == "folder": self.work_in(a["path"])
        elif what == "pick":
            for f in self.pick("folder")[:1]: self.work_in(f)
        elif what == "attach": return {"files": [self.give(f) for f in self.pick("files")]}
        elif what == "drop": self.drop(a["id"])
        elif what == "choose": self.chat.choose(a.get("model"), a.get("effort"), a.get("mode"))
        elif what == "usage": self.chat.refresh() if self.chat and self.chat.alive() else self.info.ask()
        elif what == "leave":
            if self.ears or self.working(): return {"ok": False}
            threading.Timer(0.3, self.end).start()
        else: return None
        return {"ok": True}
    def choices(self): return {**self.settings.d, "out": self.out(), "credits_per_dollar": credits.PER_DOLLAR, "voice_key": SD.key_state()}
    def working(self): return bool((self.chat and (self.chat.at_work() or self.chat.waits_for_limit())) or (self.crew and self.crew.running()) or (self.making and self.making["busy"]))
    def cover(self):
        """a small picture of the open video for the start page, a while after it changed"""
        s = self.show
        if not s or not s.dr or not s.version or (s.path, s.version) == self.covered: return
        self.covered = (s.path, s.version)
        if s.plan["total"] < 1.2 and not any(t["items"] for t in s.plan["tracks"]): return
        try: im = Image.open(io.BytesIO(s.real(int(min(1.0, s.plan["total"] / 2) * s.dr.fps)))).convert("RGB"); im.thumbnail((854, 480), Image.LANCZOS); f = io.BytesIO(); im.save(f, "JPEG", quality=86); library.keep_cover(s.dir, f.getvalue(), s.plan["total"])
        except Exception as e: print("cover:", repr(e), flush=True)
    def stay_awake(self):
        """Windows must not fall asleep in the middle of it; the screen may"""
        on = self.settings.d["awake"] and self.working()
        if on != self.awake: self.awake = on; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if on else 0x80000000)
    def end(self):
        for w in list(self.works.values()):                                     # what runs for the owner does not go on without the app: the helper copy and the step end with it
            try: w.state == "run" and w.stop()
            except Exception as e: print("end:", repr(e), flush=True)
        try: FU.Helper.kill_all()
        except Exception as e: print("end:", repr(e), flush=True)
        self.crew and self.crew.stop(); self.chat and self.chat.close(); os._exit(0)
    def rest(self):
        """closes itself a while after its window was closed, when nothing is going on"""
        while True:
            time.sleep(5)
            try: self.stay_awake(); self.info.tick(bool(self.ears)); self.cover()
            except Exception as e: print("rest:", repr(e), flush=True)
            if os.environ.get("APP_PARENT") and not FU.alive(os.environ["APP_PARENT"]): print("the app that started this copy is gone: closing", flush=True); self.end()          # the hidden helper copy never outlives its app
            if self.ears or self.working() or self.stays: self.seen = time.time()
            if time.time() - self.seen > 45: self.end()

def changed(what):
    """what a version changed, without the numbers: only the names of the things"""
    out, gone = [], []
    for x in re.split(r"; |\n", re.sub(r"\[[^\]]*\]|\([^)]*\)", "", what)):
        m = re.match(r"(removed )?(the video|[\w]+(?:, [\w]+)*)(?=[:,]| moved| now|$)", x.strip())
        if m: (gone if m[1] else out).extend(n.strip().replace("_", " ") for n in m[2].split(","))
    say = lambda L: ", ".join(list(dict.fromkeys(L))[:6]) + (f" and {len(set(L)) - 6} more" if len(set(L)) > 6 else ""); return "; ".join(x for x in (say(out) and f"Changed: {say(out)}", say(gone) and f"Removed: {say(gone)}") if x) or what[:80]
def free(f):
    """the same name with a number if there is already such a file: nothing of the owner is ever written over"""
    stem, ext = os.path.splitext(f); n = 2
    while os.path.exists(f): f = f"{stem} {n}{ext}"; n += 1
    return f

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
        body = body if isinstance(body, bytes) else json.dumps(FU.nomoney_deep(body) if self.path.split("?")[0].strip("/") in ("crew", "formats", "skills", "skillmake", "format", "skill", "history", "days") or self.path.startswith("/day/") else body, ensure_ascii=False).encode(); self.send_response(code)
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
        s = a.show; q = parse_qs(u.query)
        def file(path, kind, keep=False):
            with open(path, "rb") as f: self.give(f.read(), kind, keep)
        try:
            if part == [""]: file(os.path.join(PAGE, "index.html"), KIND[".html"])
            elif len(part) == 1 and re.fullmatch(r"[a-z]+\.js", part[0]) and os.path.exists(os.path.join(PAGE, part[0][:-3] + ".ts")): self.give(script(part[0][:-3] + ".ts"), "text/javascript; charset=utf-8")
            elif len(part) == 1 and re.fullmatch(r"[a-z]+\.css", part[0]) and os.path.exists(os.path.join(PAGE, part[0])): file(os.path.join(PAGE, part[0]), KIND[".css"])
            elif part == ["events"]: self.events()
            elif part == ["videos"]: self.give(a.videos())
            elif part == ["cover"]: b = library.cover(APP, q.get("name", [""])[0]); self.give(b or b"", "image/jpeg" if b else "text/plain", bool(b), 200 if b else 404)
            elif part == ["crew"]: self.give(a.crew_state())
            elif part == ["days"]: self.give(diary.days())
            elif part[0] == "day" and len(part) == 2 and part[1] in diary.days(): self.give(diary.told(part[1], in_words, {os.path.basename(v["name"]): v["title"] for v in library.projects(APP)}))
            elif part == ["recordings"]: self.give(a.recordings())
            elif part == ["formats"]: self.give(a.formats_list())
            elif part == ["skills"]: self.give(a.formats_list())
            elif part == ["skillmake"]: self.give({"projects": a.skill_projects(), "work": bool(a.work), "running": SU.running_name(a), "create": SU.status(q.get("name", [""])[0], q.get("name", [""])[0] in a.live()) if q.get("name") and SU.progress(q.get("name", [""])[0]) else None, "open": bool(a.show), **SD.allowance_page(None)})
            elif part == ["skillgraph"]: self.give(SU.graph(q.get("name", [""])[0], a.live(), [w.view() for w in a.works.values()]))
            elif part == ["format"]: n = q.get("name", [""])[0]; d = FU.detail(n, a.reading()); self.give({**d, **SU.extra(n), "jobs": SU.jobs(n, d["jobs"]), "versions": SU.versions(n, d["versions"]), "current": (SU.show(n).get("version") if SU.show(n).get("history") else d["current"])})
            elif part == ["formatfile"]: self.stream(q.get("path", [""])[0])
            elif not s: self.give(b"", "text/plain", code=404)
            elif part == ["steps"]: self.give(a.steps())
            elif part == ["chats"]: self.give(a.chat.earlier())
            elif part == ["plan"]: self.give(s.plan)
            elif part[0] == "frame" and len(part) == 4 and part[2] in s.dr.proj.m: file(s.frame(part[2], int(part[3])), "image/jpeg")
            elif part[0] == "mark" and len(part) == 2 and re.fullmatch(r"[0-9a-f]{12}\.jpg", part[1]): file(os.path.join(a.chat.folder, "marks", part[1]), "image/jpeg", True)
            elif part[0] == "picture" and len(part) == 2 and re.fullmatch(r"[0-9a-f]+\.png", part[1]): file(os.path.join(s.folder, part[1]), "image/png", True)
            elif part[0] == "sound" and len(part) == 2: file(os.path.join(s.folder, f"sound_{int(part[1])}.wav"), "audio/wav")
            elif part[0] == "real" and len(part) == 2: self.give(s.real(int(part[1])), "image/png")
            else: self.give(b"", "text/plain", code=404)
        except (BrokenPipeError, ConnectionError): pass
        except Exception as e: self.sorry(e)
    def stream(self, path):
        """a video or picture of a format (its runs, examples, the queue's videos), with Range, so the page can jump in it"""
        f = os.path.abspath(path); ok = f.lower().endswith((".mp4", ".mov", ".webm", ".m4v", ".jpg", ".jpeg", ".png", ".gif", ".webp", ".wav", ".mp3", ".ogg", ".m4a", ".flac", ".aac")) and os.path.isfile(f)
        listed = {os.path.normcase(os.path.abspath(v.get("path", ""))) for n in FU.names() for i in FU.queue(n) for v in i.get("videos", []) if isinstance(v, dict)}
        if not ok or not (os.path.normcase(f).startswith(os.path.normcase(APP) + os.sep) or os.path.normcase(f) in listed): return self.give(b"", "text/plain", code=404)
        size = os.path.getsize(f); kind = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".gif": "image/gif", ".webp": "image/webp", ".webm": "video/webm", ".wav": "audio/wav", ".mp3": "audio/mpeg", ".ogg": "audio/ogg", ".m4a": "audio/mp4", ".flac": "audio/flac", ".aac": "audio/aac"}.get(os.path.splitext(f)[1].lower(), "video/mp4"); m = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        a0, b0 = (int(m[1]) if m[1] else max(0, size - int(m[2] or 0)), int(m[2]) if m[1] and m[2] else size - 1) if m else (0, size - 1); b0 = min(b0, size - 1)
        self.send_response(206 if m else 200); self.send_header("Content-Type", kind); self.send_header("Accept-Ranges", "bytes"); self.send_header("Content-Length", str(b0 - a0 + 1)); self.send_header("Cache-Control", "no-store")
        if m: self.send_header("Content-Range", f"bytes {a0}-{b0}/{size}")
        self.end_headers()
        with open(f, "rb") as h:
            h.seek(a0); left = b0 - a0 + 1
            while left > 0:
                b = h.read(min(left, 1 << 20))
                if not b: break
                self.wfile.write(b); left -= len(b)
    def events(self):
        a = self.app; q = queue.Queue(); self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Cache-Control", "no-store"); self.send_header("Connection", "close"); self.end_headers(); self.close_connection = True
        with a.guard: a.ears.append(q)
        try:
            for o in (a.state(), {"type": "settings", "settings": a.choices()}, *([{"type": "chat_all", **a.chat.state()}] if a.chat else []), a.folders(), a.info.state(), *([{"type": "crew", "run": a.crew.out()}] if a.crew else []), *([{"type": "making", **a.making}] if a.making else [])): q.put(json.dumps(o, ensure_ascii=False))
            while True:
                try: s = q.get(timeout=10)
                except queue.Empty: s = None
                self.wfile.write((f"data: {s}\n\n" if s else ": still here\n\n").encode()); self.wfile.flush()
        except OSError: pass
        finally:
            with a.guard: a.ears.remove(q); a.seen = time.time()
    def do_POST(self):
        if urlparse(self.path).path == "/canvas_drop":                          # a file dropped from Windows on a resource plug of the skill canvas
            self.close_connection = True
            if not self.mine() or self.headers.get("Content-Type") != "application/octet-stream": return self.give(b"", "text/plain", code=403)
            try:
                n = int(self.headers.get("Content-Length") or 0)
                if n > 300_000_000: raise check.Refused("this file is bigger than 300 MB")
                fn = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", os.path.basename(unquote(self.headers.get("X-Name", "")).replace("\\", "/"))).strip(" .")[-120:] or "file"
                d = os.path.join(SU.canvas_dir(), "given", uuid.uuid4().hex[:8]); os.makedirs(d, exist_ok=True); path = os.path.join(d, fn)
                with open(path, "wb") as f:
                    left = n
                    while left > 0:
                        b = self.rfile.read(min(left, 1 << 20))
                        if not b: break
                        f.write(b); left -= len(b)
                try: r = SD.give(unquote(self.headers.get("X-Skill", "")), path, unquote(self.headers.get("X-Kind", "")), "", "")
                except ValueError as e: raise check.Refused(str(e))
                finally: shutil.rmtree(d, ignore_errors=True)
                self.app.tell({"type": "formats"}); return self.give({"ok": True, **r})
            except (BrokenPipeError, ConnectionError): return
            except Exception as e: return self.sorry(e)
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

def answers(port):
    """something answers there. Asked with little patience: Windows itself tries for two seconds to reach a program that is gone"""
    try:
        with socket.create_connection(("127.0.0.1", port), 0.3) as c: c.settimeout(1.5); c.sendall(b"GET /videos HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n"); return bool(c.recv(12))
    except OSError: return False
def running():
    """the app that is already open, if there is one"""
    try:
        d = json.load(open(NOTE, encoding="utf-8"))
        if not answers(int(d["address"].rsplit(":", 1)[1])): return None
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
    sys.stdout.reconfigure(encoding="utf-8"); app = None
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
                    if answers(port): break                                  # an older app that was left open: not the one that is starting
                    time.sleep(0.5)
            continue
    else: raise SystemExit("no free port was found")
    app = Answer.app = App(port); app.stays = g.no_open; diary.note("app starts", address=app.address)
    if not g.no_open:
        ended = FU.orphans(); ended and print("ended what an earlier run left behind:", ended, flush=True)
        FU.record(app=os.getpid()); SU.settle(())                              # a creation that said "working" when the app was closed is "stopped" now
    app.remember()
    if g.project and os.path.exists(g.project) and app.work: app.open(g.project)
    threading.Thread(target=app.rest, daemon=True).start(); url = f"{app.address}/?key={app.key}"; print(f"the app is at {url if g.no_open else app.address}", flush=True)
    if not g.no_open: window(url)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: app and app.chat and app.chat.close()

if __name__ == "__main__": main()
