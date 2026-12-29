# The app: the preview with its timeline, and Claude Code beside it. A small server on this PC; its window is a browser window
# without the browser around it. Nothing is rendered to look at a video.
# usage: python engine/app.py [project.json] [--port 8770] [--no-open]      without a project it starts with the list of videos
# Only this PC can reach it, and only with the key it makes at each start (the window gets it by itself).
import os, re, sys, io, json, time, glob, uuid, base64, queue, shutil, socket, secrets, argparse, ctypes, threading, subprocess, urllib.request, urllib.error
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote
BODY = 128 << 20                                                              # the largest message of a page: drawn marks go along as pictures
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import places; APP = os.path.dirname(HERE); PAGE = os.path.join(APP, "preview"); NOTE = places.NOTE      # APP_NOTE: a test copy of the app has its own state
from PIL import Image, ImageDraw, ImageOps
from preview import Show, script
from edit import Edit, check
from changes import History
from chat import Chat, FIRST, same, program, size, in_words
from claude_info import Info
from library import Settings
import safe, render, workspace, footage, project_files, library, diary, crew, credits, skills, workflow, skills_ui as SU, flow_app, phone_app, lead, desk
from skill_chat import SkillChat
CHAT_EVENTS = ("chat", "chat_all", "busy", "live", "behind", "resume", "choice")
from media import font

EXTRA = (APP,)                                                              # what else it may read without asking (the app's folder also holds the skill video-editor, so Claude has it in every folder)
PLAIN = {"fps": 30, "zones": {}, "picture_zone": "frame"}
SHAPES = {"upright": {"width": 1080, "height": 1920, **PLAIN}, "wide": {"width": 1920, "height": 1080, **PLAIN}}
SHORT = {"width": 1080, "height": 1920, "fps": 30, "zones": {"band": [0, 388, 1080, 1137]}, "picture_zone": "band", "outside": {"fill": "blurred_copy", "of": "band", "brightness": 0.8}}
KIND = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8"}

NO_FOLDER = "Choose your workspace first: Settings, General."
KINDS = {"picture": ("jpg", "jpeg", "png", "webp", "gif", "bmp"), "video": ("mp4", "mov", "mkv", "webm", "avi", "m4v"), "sound": ("mp3", "wav", "m4a", "ogg", "flac", "aac"), "PDF": ("pdf",)}
def version():
    """of the program itself: an app that was left open from before a change is not the same one"""
    return max(os.stat(f).st_mtime_ns for f in glob.glob(os.path.join(HERE, "*.py")) + glob.glob(os.path.join(PAGE, "*.*")))

class Quiet(subprocess.Popen):
    """ffmpeg and the others work without a black window popping up"""
    def __init__(self, *a, **k): k.setdefault("creationflags", getattr(subprocess, "CREATE_NO_WINDOW", 0)); super().__init__(*a, **k)
subprocess.Popen = Quiet

import move_data
AGAIN = json.loads(os.environ.pop("APP_AGAIN", "") or "{}")                  # the data was moved: the same address and key again, so the open window goes on
class App:
    data_to = None
    def __init__(self, port):
        if bool(os.environ.get("APP_NOTE")) != places.COPY: raise RuntimeError("APP_NOTE has to be set before anything of the engine is imported: this copy would work in the real folders")
        self.port, self.key = port, AGAIN.get("key") or secrets.token_urlsafe(24); self.moving = None; self.address = f"http://127.0.0.1:{port}"; self.ears, self.guard, self.change = [], threading.Lock(), threading.RLock()
        self.show = self.chat = self.making = None; self.seen = time.time(); self.stays = False; self.picking = threading.Lock(); self.version = version(); self.files = {}; self.settings = Settings(os.path.join(os.path.dirname(NOTE), "settings.json")); self.covered = (None, 0); self.crew = None; self.news = []; self.mine = []; self.awake = False; self.picked = set(); self.folders_picked = set(); self.skill_chats = {}; self.panel_key = None; self.flows = flow_app.Flows(self); self.phone = phone_app.Phone(self, os.path.dirname(NOTE)); self.lead = lead.Lead(self, os.path.dirname(NOTE)); self.desk = desk.Desk(self, os.path.dirname(NOTE))
        try: d = json.load(open(NOTE, encoding="utf-8"))
        except (OSError, ValueError): d = {}
        self.work = places.proposed().replace("\\", "/") or d.get("work") or ""; self.recent = [self.work] if places.proposed() else d.get("recent") or ([self.work] if self.work else [])      # his workspace (places.SPACE, where Claude works too), and the ones before it
        if places.proposed(): os.makedirs(self.work, exist_ok=True)
        self.strange = []
        if self.work and os.path.isdir(self.work): self.settled()
        self.info = Info(os.path.join(os.path.dirname(NOTE), "claude.json"), program, lambda: self.work if self.work and os.path.isdir(self.work) else places.STATE, self.tell); self.info.ask()
    # ---------- telling the window ----------
    def tell(self, o):
        s = json.dumps(o, ensure_ascii=False)             # as it was written: "$5" in a script or an agent's words is content (the app says its own costs in credits where it makes them)
        with self.guard: ears = list(self.ears)
        for q in ears: q.put(s)
        self.lead.heard(o)
    def state(self): s = self.show; return {"type": "state", "version": s.version, "problem": s.problem, "sound": s.sound, "left": s.left, "changed": s.changed, "who": s.who, "project": self.name(), "undo": s.steps()[0], "redo": s.steps()[1], "format": None, "skill": None} if s else {"type": "state", "version": 0, "problem": "", "sound": 0, "left": 0, "changed": [], "who": "", "project": None, "undo": 0, "redo": 0, "format": None, "skill": None}
    # ---------- the videos ----------
    def videos(self):
        on = self.name() if self.chat and (self.chat.at_work() or self.chat.waits_for_limit()) else None; return [{**v, "working": v["name"] == on} for v in library.projects(APP)]
    def recordings(self):
        """the recordings of the open video's project, newest first"""
        out = []
        for c in footage.cards(places.project_of(self.show.dir)) if self.show and places.project_of(self.show.dir) else []:
            if footage.there(c): f = footage.path(c); out.append({"name": c["name"], "path": f.replace("\\", "/"), "at": os.path.getmtime(f), "size": os.path.getsize(f), "analyzed": bool(c.get("analysis"))})
        return sorted(out, key=lambda x: -x["at"])[:30]
    def there(self, name):
        hit = next((v for v in self.videos() if v["name"] == name), None)
        if not hit: raise check.Refused("This video is not there any more.")
        return hit
    def shut(self):
        """no video is open any more"""
        with self.change:
            if self.chat: self.chat.close()
            if self.show and not self.flows.let_go(self.show): self.show.over = True
            self.show = self.chat = None; self.tell(self.state())
    def name(self): return None if not self.show else places.name(self.show.dir)
    def open(self, path, keep_chat=False, by_run=False):
        """keep_chat: Claude opened it, so the conversation goes along"""
        with self.change:
            path = os.path.abspath(path)
            if not os.path.exists(path): raise check.Refused(f"there is no project here: {path}")
            if not self.work: raise check.Refused(NO_FOLDER)
            if self.show and self.show.path == path: return
            if self.crew and self.crew.running() and not by_run: self.crew.stop()      # it builds in the video that is open (a skill's run opens its own)
            if self.show and not self.flows.let_go(self.show): self.show.over = True      # a workflow that is at work in it goes on with it
            self.mine = []; self.show = self.flows.adopt(path)
            if self.show: self.show.tell = lambda: self.tell(self.state())
            else: self.show = Show(path, lambda: self.tell(self.state())); threading.Thread(target=self.show.watch, daemon=True).start()
            if self.chat and keep_chat: self.chat.go_along(self.show.dir)
            else:
                if self.chat: self.chat.close()
                self.chat = Chat(self.show.dir, self.work, [d for d in EXTRA if os.path.isdir(d)], self.video_tell, self.address, self.key, self.info, self.chat, lambda: self.settings.d)
            diary.note("video", opened=self.name(), by="the skill's run" if by_run else "Claude" if keep_chat else "you"); self.remember(); self.tell(self.state()); self.panel_key or self.tell({"type": "chat_all", **self.chat.state()}); self.tell(self.folders())
    # ---------- his workspace: the folder with everything of his, in which Claude works too ----------
    def folders(self): return {"type": "folder", "work": self.work, "recent": [self.work] if self.work else [], "elsewhere": []}
    def usual(self):
        """the folder that is proposed while none was chosen. It is made only when it is taken"""
        if places.proposed(): return places.proposed().replace("\\", "/")
        here = os.path.splitdrive(APP)[0]; top = os.path.expanduser("~") if here.lower() == os.path.splitdrive(os.path.expanduser("~"))[0].lower() else here + os.sep      # on the disk he put the app on
        return os.path.join(top, "Video workspace").replace("\\", "/")
    def work_in(self, folder):
        """stays until the owner chooses another one, also after the app was closed"""
        if safe.network(folder) and not self.chosen(folder) and str(folder).replace("\\", "/") not in self.recent: raise check.Refused("Choose this folder in the window.")
        folder = os.path.abspath(str(folder)).replace("\\", "/")
        if not os.path.isdir(folder): raise check.Refused(f"there is no folder {folder}")
        with self.change:
            if self.work and same(folder) == same(self.work): return
            if places.proposed(): raise check.Refused("Your workspace is a part of your data folder. Settings moves the whole folder.")
            if any(safe.inside(folder, x) or safe.inside(x, folder) for x in places.CLOSED): raise check.Refused("The app itself lies here. Choose a folder outside it.")
            if self.working(): raise check.Refused("Something is still being made. Wait until it is done, or press Stop, then change the workspace.")
            self.shut(); self.flows.emptied()
            for c in list(self.skill_chats.values()): c.close()
            self.skill_chats.clear(); self.work = folder; self.recent = [folder, *(f for f in self.recent if same(f) != same(folder))][:8]; self.settled(); self.remember(); self.tell(self.folders()); self.tell({"type": "flow_skill", "name": ""}); self.desk.told("workspace")
    def settled(self):
        """the workspace is made ready; projects that came with it from another PC wait for his one yes (trust_them)"""
        places.choose(self.work)
        try:
            for x in workspace.settle(self.work): print("workspace:", x, flush=True); diary.note("workspace", did=x)
        except OSError as e: print("workspace:", repr(e), flush=True)
        self.strange = workspace.strangers(); import flow_maker; flow_maker.renew_all()
    def trust_them(self): n = workspace.trust_all(self.strange); self.strange = []; import flow_maker; [flow_maker.renew(x) for x in n]; diary.note("workspace", did="trusted", projects=n); [self.flows.told(x) for x in n]; return n
    def pick(self, what, begin=None):
        """the window of Windows to choose a folder, or files"""
        if not self.picking.acquire(blocking=False): raise check.Refused("The window to choose is already open; it may be behind this one.")
        try: r = subprocess.run([sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(HERE, "pick.py"), what, begin or self.work or os.path.expanduser("~")], capture_output=True, text=True, encoding="utf-8")
        finally: self.picking.release()
        if r.returncode: print("pick:", r.stderr, flush=True); raise check.Refused("The window to choose could not be opened.")
        got = [x for x in r.stdout.splitlines() if x.strip()]; self.picked |= {same(y) for x in got for y in (x, os.path.realpath(x))}; self.folders_picked |= {same(y) for x in got if os.path.isdir(x) for y in (x, os.path.realpath(x))}; return got
    def may(self, path, writing=False):
        """nothing outside the app's folders, the chosen work folder, or what the owner chose in a window of Windows is read or written because a page or a tool said so
        (writing: only his workspace, or a place chosen in the window "Save a copy")"""
        p = str(path or "").strip().strip('"')
        if not p: raise check.Refused("choose a file first")
        no = check.Refused(f"I only use files from this app, from your workspace, or ones you choose in the window: {os.path.basename(p) or p}")
        if safe.network(p) and not self.chosen(p) and not (self.work and safe.network(self.work) and same(p).startswith(same(self.work).rstrip("\\/") + os.sep)): raise no      # told from the text: only to look would make Windows call the other machine
        q = same(os.path.realpath(os.path.abspath(p)))
        roots = [places.SPACE] if writing else [APP, places.SPACE]
        inside = lambda r: q == r or q.startswith(r.rstrip("\\/") + os.sep)
        if self.secret(q): raise no
        if any(inside(same(os.path.realpath(r))) for r in roots) or q in self.picked or any(inside(d) for d in self.picked if os.path.isdir(d)): return p.replace("\\", "/")
        raise no
    def chosen(self, path):
        """he chose this very file (or a folder it lies in) in a window of Windows since the app started. Told from the text alone"""
        q = same(str(path or "").strip().strip('"') or "?"); return q in self.picked or any(q.startswith(d.rstrip("\\/") + os.sep) for d in self.folders_picked)
    def secret(self, q):
        """the files that hold a key: no page and no tool gets them as a file"""
        home = os.path.dirname(NOTE); return q in {same(os.path.realpath(f)) for f in (NOTE, os.path.join(home, "phone.json"), os.path.join(home, "phone", "link.json"), skills.KEYF, SU.key_state()["path"]) if f and not safe.network(f)}
    # ---------- files for Claude ----------
    def give(self, path, copied=False):
        """a file the owner adds to the next message. A chosen file stays where it is; a dropped or pasted one was copied into the video's folder"""
        path = os.path.abspath(path).replace("\\", "/")
        if not os.path.isfile(path): raise check.Refused(f"there is no file {path}")
        kind = next((k for k, v in KINDS.items() if path.rsplit(".", 1)[-1].lower() in v), "file"); i = uuid.uuid4().hex[:12]; P = self.panel(); marks = os.path.join(P.folder if P else os.path.join(places.STATE, "flow chats"), "marks"); os.makedirs(marks, exist_ok=True); thumb = os.path.join(marks, i + ".jpg")
        try:
            if kind == "picture":
                with Image.open(path) as im: im = ImageOps.exif_transpose(im).convert("RGBA"); im.thumbnail((480, 480)); out = Image.new("RGB", im.size, (255, 255, 255)); out.paste(im, mask=im.getchannel("A")); out.save(thumb, quality=85)
            elif kind == "video": subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", "1", *safe.SAFE_IN, "-i", path, "-frames:v", "1", "-vf", "scale=480:-2", thumb], timeout=20, stderr=subprocess.DEVNULL)
        except (OSError, ValueError, subprocess.SubprocessError, Image.DecompressionBombError):
            if kind == "picture": kind = "file"                              # a picture only by its name
        f = {"id": i, "name": os.path.basename(path), "kind": kind, "size": os.path.getsize(path), "path": path, "copied": copied, "thumb": i + ".jpg" if os.path.exists(thumb) else ""}; self.files[i] = f; return f
    def place_for(self, d, name, length):
        """where a file that is copied into the video's folder d goes: a clean name, never over one that is there"""
        name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", os.path.basename(str(name).replace("\\", "/"))).strip(" .")[-120:].strip(" .") or "file"; name = f"_{name}" if safe.device(name) else name; folder = os.path.join(d, places.GIVEN); os.makedirs(folder, exist_ok=True)
        if length > shutil.disk_usage(folder).free - 2e9: raise check.Refused(f"There is not enough free space on the disk for {name} ({size(length)}).")
        stem, ext = os.path.splitext(name); path, n = os.path.join(folder, name), 2
        while os.path.exists(path): path = os.path.join(folder, f"{stem} {n}{ext}"); n += 1
        return path
    def take_in(self, name, length, read):
        """a file that was dropped on the window or pasted: copied piece by piece, so a long recording is no problem"""
        if not self.show: raise check.Refused("Open a video first, then give Claude the file.")
        path = self.place_for(self.show.dir, name, length)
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
    def new(self, title, keep_chat=False, shape="short", by_run=False, show=True, project=""):
        """project: whose video it is. show=False: made from the phone, so what is open on the PC stays open"""
        if show and not self.work: raise check.Refused(NO_FOLDER)      # only a video that is opened here needs it: the pages ask for it before (preview/folder.ts)
        title = " ".join(str(title).split())[:80] or "New video"; base = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")[:40] or "video"; name, n = base, 2
        while places.video(name) or os.path.exists(places.new_video(name, project)) or desk.holds(name): name = f"{base}_{n}"; n += 1
        path = os.path.join(places.new_video(name, project), "project.json"); shutil.rmtree(places.cache(os.path.dirname(path)), ignore_errors=True); ok, a = Edit(path).run([{"do": "new", "title": title, **SHAPES.get(shape, SHORT)}], "you")
        if not ok: raise check.Refused(a)
        if show: self.open(path, keep_chat, by_run)
        return path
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
    def look(self, at, place=None, show=None):
        s = show or self.show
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
    def out(self):
        """the finished video lies with its video"""
        return (os.path.join(self.show.dir, places.FINISHED) if self.show else places.SPACE).replace("\\", "/")
    def export(self, folder=None, name=None, phone=None):
        """makes the finished file and puts it where the owner wants it: never over a file that is there already"""
        if self.making and self.making["busy"]: return f"It is being made: {self.making['text']}"
        s = self.show
        if not s: raise check.Refused("open a video first")
        if s.problem: raise check.Refused(s.problem)
        if not s.plan: raise check.Refused("The video is still being opened. Try again in a moment.")
        if not any(t["items"] for t in s.plan["tracks"]): raise check.Refused("there is nothing in this video yet")
        if folder and safe.network(folder) and not self.chosen(folder) and same(folder) != same(self.out()): raise check.Refused("Choose this folder in the settings first.")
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
        def wait(line): self.making.update(text=line or "getting ready"); self.tell({"type": "making", **self.making})
        with safe.heavy("the finished video", say=wait, sort="render"): self._made(path, folder, name, phone)
    def _made(self, path, folder, name, phone):
        m, tmp = self.making, os.path.join(places.cache(os.path.dirname(path)), "finished.mp4"); last = ""; t0 = time.time()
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
        m.update(busy=False, share=1 if ok else 0, text=f"The video is ready: {os.path.basename(f)}{small}" if ok else f"The video could not be made: {why}", file=f if ok else "", format=None); diary.note("export done", ok=ok, file=m["file"], seconds=round(time.time() - t0), why="" if ok else why); self.tell({"type": "making", **m})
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
            long = float(subprocess.run(["ffprobe", "-v", "error", *safe.SAFE_IN, "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True, timeout=60).stdout); rate = min(6000, int(most * 8000 / long) - 128); to, log = free(f[:-4] + "_phone.mp4"), os.path.join(work, "two")
            if os.path.getsize(f) < most * 1e6: shutil.copyfile(f, to); return True
            for n, out in ((1, ["-an", "-f", "null", "NUL"]), (2, ["-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", to])):
                if subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *safe.SAFE_IN, "-i", f, "-vf", "scale='if(gt(iw,ih),-2,720)':'if(gt(iw,ih),720,-2)'", "-c:v", "libx264", "-preset", "medium", "-b:v", f"{rate}k", "-pass", str(n), "-passlogfile", log, *out]).returncode: return False
            return os.path.getsize(to) < 30e6
        except (OSError, ValueError, subprocess.SubprocessError) as e: print("phone copy:", repr(e), flush=True); return False
    def reveal(self, path):
        """shows it in the Windows Explorer"""
        path = os.path.normpath(path)
        if not os.path.exists(path): raise check.Refused(f"it is not there any more: {path}")
        subprocess.Popen(f'explorer /select,"{path}"' if os.path.isfile(path) else ["explorer", path])
    # ---------- what the window and Claude ask for ----------
    def crew_start(self, a):
        """a flow of the crew (today the footage analysis: it needs no open video)"""
        flow = next((f for f in crew.flows() if f["id"] == a.get("flow")), None)
        if not flow: raise check.Refused(f"there is no flow '{a.get('flow')}'. There are: {', '.join(f['id'] for f in crew.flows())}")
        if flow.get("video") is not False and not self.show: raise check.Refused("open a video first")
        if self.crew and self.crew.running(): raise check.Refused("The crew is still at work. Wait until it is done, or stop it.")
        bad = crew.wrong(flow, [x["id"] for x in crew.agents()])
        if bad: raise check.Refused("this crew cannot work yet: " + "; ".join(bad))
        r = crew.Run(self, flow, a, program, a.get("title") or ""); self.crew = r; diary.note("crew", video=self.name(), run=r.id, flow=r.flow["id"], given=a)
        self.chat and self.show and self.chat.say("crew", r.title, run=r.id); threading.Thread(target=self.crew_run, args=(r,), daemon=True).start(); return r
    def crew_run(self, r):
        r.tell(True); r.go()
        said = {"done": "is done", "stopped": "was stopped", "failed": "did not get through"}[r.state]; words = r.report or next((j["report"] for j in reversed(r.jobs) if j["report"] and j["state"] in ("done", "failed") and j["agent"]), ""); self.news.append(f"the crew ({r.title}) {said}: {words}"[:1500])
        if self.chat and self.show and r.video == self.name(): self.chat.say("note", f"The crew {said}" + (f", after {round(r.ended - r.started)} s" if r.ended and r.ended - r.started < 90 else f", after {round((r.ended - r.started) / 60)} min" if r.ended else "") + (f": {words.splitlines()[0][:300]}" if words and r.state != "stopped" else ". What it did so far stays in the video." if r.state == "stopped" else "."))
    def tool(self, name, a, who=""):
        text = lambda s, bad=False: {"content": [{"type": "text", "text": str(s or "")}], **({"isError": True} if bad else {})}
        try:
            if who == "Lead":                                                  # the assistant of the whole app: it reads a refusal in words, and never a program's error, or it would say it to him
                try: return text(self.lead.tool(name, a))
                except check.Refused: raise
                except Exception as e: import traceback; print("lead tool", name, "failed:", traceback.format_exc().encode("ascii", "backslashreplace").decode(), flush=True); return text(f"Refused: {e}" if isinstance(e, ValueError) and not isinstance(e, (json.JSONDecodeError, UnicodeError)) and not lead.RAW.search(str(e)) else "This did not work: the app made a mistake, and nothing was passed on. Tell him that in one plain sentence.", True)
            if who.startswith(("Flow ", "FlowSkill ")):                         # an agent of a skill of format 2 at work, or its chat beside the builder
                s, more = self.flows.tool(name, a, who)
                if isinstance(s, bytes): return {"content": [{"type": "image", "data": base64.b64encode(s).decode(), "mimeType": "image/jpeg"}, *([{"type": "text", "text": more}] if more else [])]}
                return text(s, bool(more))
            if name == "workflow" and not who and self.show and os.path.isfile(os.path.join(self.show.dir, "flow.json")): return text(self.flows.chat_tool(a))
            if name in ("workflow", "my_skill", "run_my_step"): return text(self.skill_tool(name, a, who))
            if name != "videos" and not self.show and not (name == "crew" and any(f["id"] == a.get("flow") and f.get("video") is False for f in crew.flows())): raise check.Refused("no video is open in the app")
            if who.startswith("Crew") and not (self.crew and self.crew.running() and self.crew.show is self.show and who.startswith(f"Crew {self.crew.id}:")): raise check.Refused("the crew was stopped")
            if name == "edit":
                calls = a.get("calls"); calls = json.loads(calls) if isinstance(calls, str) else calls; calls = [calls] if isinstance(calls, dict) else calls
                if not isinstance(calls, list) or not calls: raise check.Refused('send calls: a list like [{"do": "show"}]')
                if who.startswith("Skill "): raise check.Refused("an agent's chat does not change the video by hand: run your step")
                if who.startswith("Crew") and self.crew and hasattr(self.crew, "edit") and isinstance(self.crew, workflow.SkillRun): ok, s = self.edit(calls, re.sub(r"^Crew \S+:", "Crew:", who)); self.crew.logged(who, calls, ok); return text(s, not ok)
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
            if name == "crew":
                if a.get("flow"):
                    r = self.crew_start(a); return text(f"The crew works on \"{r.title}\". The owner sees it live in the card below, and a line in the chat says when it is done; you will read the result with their next message. Tell them that in one sentence and end your turn.")
                r = self.crew; return text("Flows: " + "; ".join(f"{f['id']}: {f['about']}" for f in crew.flows()) + (f"\nLast run \"{r.title}\": {r.state}." if r else ""))
            raise check.Refused(f"there is no tool '{name}'")
        except (check.Refused, ValueError, KeyError, TypeError) as e: return text(f"Refused: {e}", True)
        except (Exception, SystemExit) as e: print("tool", name, "failed:", repr(e), flush=True); return text(f"The app made a mistake ({e.__class__.__name__}: {e}). Nothing was changed by this call.", True)
    # ---------- skills: one workflow each (engine/skills.py), its run (engine/workflow.py), its chats (engine/skill_chat.py) ----------
    def video_tell(self, o):
        """the open video's chat: its chat events wait while a skill's chat is in the panel"""
        if not (self.panel_key and o.get("type") in CHAT_EVENTS): self.tell(o)
    def skill_chat(self, name, branch=None, agent=None):
        n = skills.read(name)["name"]; b = branch or skills.MAIN; k = (n, b, agent or "")
        if agent: skills.agent(skills.read(n), b, agent)                      # it is there
        if k not in self.skill_chats: self.skill_chats[k] = SkillChat(self, n, b, agent, lambda o, k=k: self.tell(o) if self.panel_key == k or o.get("type") not in CHAT_EVENTS else None)
        return self.skill_chats[k]
    def panel(self):
        """the chat the panel talks to: a skill's chat, or the open video's"""
        return self.skill_chats.get(self.panel_key) if self.panel_key else self.chat
    def skill_run(self, name):
        r = self.crew; return r if isinstance(r, workflow.SkillRun) and r.skill == name else None
    def skill_view(self, name, branch=None):
        v = skills.view(name, branch); r = self.skill_run(v["name"]); last = None if r else workflow.last(v["name"])
        B = r.boxes() if r else (last or {}).get("boxes") or {}
        for a in v["agents"]: a.update({"state": "", "credits": None, "seconds": None, **B.get(a["id"], {})})
        v["run"] = r.view() if r else (last or {}).get("view"); return v
    def skill_start(self, name, branch=None, recording="", folder="", only=None, chat=None, project=False):
        """project: the run makes the video that is open, in that project's own folder (work), and asks its questions in that video's chat"""
        n = skills.read(name)["name"]
        if self.crew and self.crew.running(): raise check.Refused("A run is still going on. Wait until it is done, or stop it.")
        if project:
            if not self.show: raise check.Refused("Open a video first.")
            folder = os.path.join(self.show.dir, "work").replace("\\", "/")
        if not folder: raise check.Refused("say the folder of the video")
        folder = self.may(folder); recording = self.may(recording) if recording else ""
        if not only and not recording: raise check.Refused("say the recording")
        given = {"recording": recording, "folder": folder, **({"project": self.show.path} if project else {})}
        if project: json.dump({"skill": n, "branch": branch or skills.MAIN, "recording": recording}, open(os.path.join(self.show.dir, "skill.json"), "w", encoding="utf-8"), ensure_ascii=False)
        try: r = workflow.SkillRun(self, n, branch, given, program, only, (lambda: self.chat) if project else (lambda: self.skill_chat(n, branch)))
        except (ValueError, skills.SkillError) as e: raise check.Refused(str(e))
        self.crew = r; diary.note("skill run", skill=n, branch=r.branch, run=r.id, only=only, folder=folder, recording=recording)
        threading.Thread(target=self.skill_ran, args=(r,), daemon=True).start(); return r
    def project_skill(self):
        """the skill the open project is made with (its skill.json) -> {skill, branch, recording} or None"""
        if not self.show: return None
        try: d = json.load(open(os.path.join(self.show.dir, "skill.json"), encoding="utf-8"))
        except (OSError, ValueError): return None
        return d if isinstance(d, dict) and d.get("skill") else None
    def project_run(self):
        """the run that makes the open project (never one of another project or of the Skills page)"""
        r = self.crew
        if not (self.show and isinstance(r, workflow.SkillRun) and r.given.get("project") and not r.only): return None
        return r if os.path.normcase(os.path.abspath(r.given["project"])) == os.path.normcase(os.path.abspath(self.show.path)) else None
    def project_workflow(self):
        """GET /project/workflow: the open project's skill as a row of boxes, live from its run, else as the run left them (work/records/boxes.json)"""
        k = self.project_skill()
        if not k: return None
        n, b = k["skill"], k.get("branch") or skills.MAIN; r = self.project_run(); live = r if r and r.running() else None
        try: d = skills.read(n); A = {a["id"]: a for a in skills.agents(d, b)}; order = skills.order(d); links = d["links"]
        except (skills.SkillError, OSError): A, order, links = {}, [], []
        if live: B = live.boxes(); rep = live.box_reports()
        else:
            try: f = json.load(open(os.path.join(self.show.dir, "work", "records", workflow.BOXES), encoding="utf-8"))
            except (OSError, ValueError): f = {}
            if r and not f: f = r.boxes_file()
            B = {i: x for i, x in (f.get("boxes") or {}).items()}; rep = {i: str(x.get("report") or "") for i, x in B.items()}
        agents = [{"id": i, "title": A[i]["title"], "model": A[i]["model"], "state": (B.get(i) or {}).get("state") or "", "credits": (B.get(i) or {}).get("credits"), "seconds": (B.get(i) or {}).get("seconds"), "report": rep.get(i, "")[:1500]} for i in order]
        return {"skill": n, "branch": b, "recording": k.get("recording") or "", "agents": agents, "links": links, "run": live.view() if live else None}
    def project_tool(self, a):
        """the tool workflow in the open video's chat: the run of the skill this project is made with"""
        k = self.project_skill()
        if not k: raise check.Refused("this video was not made with a skill: there is no workflow to run here")
        what = a.get("do") or "status"; r = self.project_run()
        if what == "run":
            if r and r.running(): raise check.Refused("the workflow of this video is running already")
            r = self.skill_start(k["skill"], k.get("branch"), k.get("recording") or "", project=True); return f"The workflow runs (branch {r.branch}). The owner sees each box under the preview; its questions come here."
        if what == "answer":
            if not r or not r.waiting: raise check.Refused("the workflow is not waiting for an answer")
            r.answer(str(a.get("answer") or "")); return "Passed on to the workflow."
        if what == "stop":
            if not r or not r.running(): raise check.Refused("the workflow of this video is not running")
            r.stop(); return "The workflow is being stopped."
        v = self.project_workflow(); R = v["run"]
        return "\n".join([f"Skill {v['skill']}, branch {v['branch']}. " + (f"Run: {R['state']}, {R['credits']} credits, {R['seconds']} s" + (f"; waiting for the owner: {R['waiting']['question']}" if R.get("waiting") else "") if R else "No run going on.")]
                         + [f"- {x['title']} ({x['id']}, {x['model']}): {x['state'] or '-'}" + (f", {x['credits']} credits, {x['seconds']} s" if x.get("credits") is not None else "") + (f": {workflow.first_sentence(x['report'])}" if x.get("report") else "") for x in v["agents"]])
    def skill_ran(self, r):
        r.go(); c = self.chat if r.given.get("project") else self.skill_chats.get((r.skill, r.branch, ""))
        if c: c.say("note", f"The run {'is done' if r.state == 'done' else 'was stopped' if r.state == 'stopped' else 'did not get through'}" + (f": {r.report.splitlines()[0][:300]}" if r.report and r.state == "failed" else ".") + f" {r.out()['credits']:,} credits, {round((r.ended or time.time()) - r.started)} s.")
    def skill_tool(self, name, a, who):
        """the tools of the skills' chats; who says which chat (the app gave it to that chat's tools). The video's own chat has the tool workflow for its project"""
        if name == "workflow" and not who: return self.project_tool(a)
        try: n, b, agent = json.loads(who[len("Skill "):])
        except (ValueError, TypeError): raise check.Refused("this tool belongs to a skill's chat")
        if name == "workflow":
            if agent: raise check.Refused("only the workflow's chat runs the workflow")
            what = a.get("do") or "status"; r = self.skill_run(n)
            if what == "run": r = self.skill_start(n, b, str(a.get("recording") or ""), str(a.get("folder") or "")); return f"The run started (branch {r.branch}). The owner sees each box on the grid; his stops come here as questions."
            if what == "answer":
                if not r or not r.waiting: raise check.Refused("the run is not waiting for an answer")
                r.answer(str(a.get("answer") or "")); return "Passed on to the run."
            if what == "stop":
                if not r or not r.running(): raise check.Refused("no run of this skill is going on")
                r.stop(); return "The run is being stopped."
            v = self.skill_view(n, b); R = v["run"]
            return "\n".join([f"Run: {R['state']}, {R['credits']} credits, {R['seconds']} s; folder {R['folder']}" + (f"; waiting for the owner: {R['waiting']['question']}" if R.get("waiting") else "") if R else "No run yet."] + [f"- {x['title']} ({x['id']}, {x['model']}): {x['state'] or '-'}" + (f", {x['credits']} credits, {x['seconds']} s" if x.get("credits") is not None else "") for x in v["agents"]])
        if not agent: raise check.Refused("this tool belongs to an agent's own chat")
        if name == "my_skill":
            d = skills.read(n); me = skills.agent(d, b, agent); what = a.get("do") or "read"
            if what == "read": return f"Your skill text (branch {b}, {len(me['skill'])} letters):\n" + (me["skill"] or "(empty)")
            if what == "write": t = str(a.get("text") or "")
            elif what == "replace":
                old, new = str(a.get("old") or ""), str(a.get("new") or "")
                if not old or me["skill"].count(old) != 1: raise check.Refused("old must be a piece of your skill text that is there exactly once (read it first)")
                t = me["skill"].replace(old, new)
            else: raise check.Refused("do is read, write (text: the whole new skill text) or replace (old, new)")
            if not t.strip(): raise check.Refused("a skill text cannot be empty")
            skills.agent_set(n, b, agent, skill=t); self.tell({"type": "skill", "name": n}); diary.note("skill text changed", skill=n, branch=b, agent=agent, by="its chat", letters=len(t)); return f"Your skill text is changed on the branch {b} ({len(t)} letters)."
        if name == "run_my_step":
            folder = str(a.get("folder") or "")
            if not folder and self.show: folder = (workflow.folder_of_project(self.show.path) or "")
            if not folder: raise check.Refused("say the video's work folder (the owner can tell you)")
            r = self.skill_start(n, b, str(a.get("recording") or ""), folder, only=agent); t0 = time.time()
            while r.running() and time.time() - t0 < 3600: time.sleep(2)
            j = [x for x in r.jobs if x["agent"] == agent]
            return f"Your step {'is done' if r.state == 'done' else 'did not get through'} ({r.out()['credits']:,} credits, {round(time.time() - t0)} s). " + (r.report[:400] if r.state != "done" else "") + "\nWhat you answered:\n" + "\n".join(str(x["report"])[:3000] for x in j)
        raise check.Refused(f"there is no tool '{name}' here")
    def skill_post(self, what, a):
        """POST /skill/... of the pages"""
        name = str(a.get("name") or ""); branch = a.get("branch") or None
        try:
            if what == "skill":
                do = a.get("do")
                if do == "voice_key":
                    for f in self.pick("key")[:1]:
                        self.picked.discard(same(os.path.realpath(f)))
                        if not os.path.isfile(f): raise check.Refused("this file is not there")
                        self.settings.change({"voice_key_file": f.replace("\\", "/")}); self.tell({"type": "settings", "settings": self.choices()}); return {"ok": True, "key": SU.key_state()}
                    return {"ok": False, "key": SU.key_state()}
                if do == "voice_key_default": self.settings.change({"voice_key_file": ""}); self.tell({"type": "settings", "settings": self.choices()}); return {"ok": True, "key": SU.key_state()}
                if do == "new": n = skills.new(name); diary.note("skill", event="made", skill=n); return {"ok": True, "name": n}
                if do == "rename":
                    if self.skill_run(name) and self.skill_run(name).running(): raise check.Refused("a run of this skill is going on")
                    n = skills.rename(name, a.get("to")); [c.close() for k, c in list(self.skill_chats.items()) if k[0] == name]; self.skill_chats = {k: c for k, c in self.skill_chats.items() if k[0] != name}; diary.note("skill", event="renamed", skill=name, to=n); return {"ok": True, "name": n}
                if do == "delete":
                    if self.skill_run(name) and self.skill_run(name).running(): raise check.Refused("a run of this skill is going on")
                    i = self.desk.put("old skill", name); diary.note("skill", event="deleted", skill=name); return {"ok": True, "id": i}
                raise check.Refused("do is new, rename or delete")
            if what == "skill/branch":
                do, b = a.get("do"), str(a.get("branch") or "")
                if do == "new": b = skills.branch_new(name, b)
                elif do == "up": skills.branch_up(name, b); [c.close() for k, c in self.skill_chats.items() if k[0] == name and k[1] == b]
                elif do == "delete": skills.branch_delete(name, b)
                else: raise check.Refused("do is new, up or delete")
                diary.note("skill branch", skill=name, do=do, branch=b); self.tell({"type": "skill", "name": name}); return {"ok": True, "branch": b}
            if what == "skill/agent":
                x = skills.agent_set(name, branch, str(a.get("agent") or ""), a.get("model"), a.get("skill"), a.get("x"), a.get("y"), a.get("effort"))
                c = self.skill_chats.get((skills.read(name)["name"], branch or skills.MAIN, x["id"]))
                if c and (a.get("model") or a.get("skill") is not None) and c.alive() and not c.at_work(): c.close()      # its chat goes on with the new model and text
                return {"ok": True, "agent": {k: x.get(k) for k in ("id", "title", "model", "effort", "skill", "tools")}}
            if what == "skill/run": r = self.skill_start(name, branch, str(a.get("recording") or ""), str(a.get("folder") or ""), project=bool(a.get("project"))); return {"ok": True, "run": r.view()}
            if what == "skill/stop":
                r = self.skill_run(skills.read(name)["name"]) if name else self.crew
                if r and r.running(): r.stop()
                return {"ok": True}
            if what == "skill/answer":
                r = self.skill_run(skills.read(name)["name"])
                if not r or not r.waiting: raise check.Refused("the run is not waiting for an answer")
                r.answer(str(a.get("answer") or "")); return {"ok": True}
            if what == "skill/pick":
                got = self.pick("files" if a.get("what") == "recording" else "folder")
                got = [f for f in got if a.get("what") != "recording" or f.lower().rsplit(".", 1)[-1] in KINDS["video"]]
                return {"path": got[0].replace("\\", "/") if got else None}
            if what == "skill/chat":
                if not name: self.panel_key = None; c = self.chat
                else: c = self.skill_chat(name, branch, a.get("agent")); self.panel_key = c.ident()
                self.tell({"type": "chat_all", **(c.state() if c else {"log": [], "busy": False, "behind": 0, "others": 0, "live": "", "resume": 0, "model": "", "effort": "", "mode": "default", "context": None, "shorten": False})}); return {"ok": True}
        except (skills.SkillError, OSError, TimeoutError) as e: raise check.Refused(str(e))
        return None
    def post(self, what, a):
        if what == "tool": return self.tool(a.get("name"), a.get("args") or {}, a.get("who") or "")
        if what.startswith("flow/"): return self.flows.post(what[5:], a)
        if what == "phone": return self.phone.hand(a)
        if what == "lead": return self.lead.post(a)
        if what.startswith("desk/"): return self.desk.post(what[5:], a)
        if what == "skill" or what.startswith("skill/"): return self.skill_post(what, a)
        if what == "crew" and a.get("do") == "stop": self.crew and self.crew.stop(a.get("job")); return {"ok": True}
        talk = self.panel_key and what in ("say", "attach", "stop", "fresh", "choose", "go_on", "shorten", "chat_back", "answer", "stop_helper", "drop", "usage")      # a skill's chat is in the panel
        if talk:
            c = self.panel()
            if what == "say": c.ask(a["text"], f"{c.line()[:-1]}; {a.get('context', '')}]", [], [self.files.pop(i) for i in a.get("files") or [] if i in self.files], a.get("mentions") or [])
            elif what == "answer": c.answer(a["ask"], bool(a.get("yes")), bool(a.get("always")), a.get("answers"))
            elif what == "stop": c.stop(); r = self.crew if isinstance(self.crew, workflow.SkillRun) and self.crew.only and self.crew.skill == c.skill else None; r and r.running() and r.stop()
            elif what == "fresh": c.fresh()
            elif what == "choose": c.choose(a.get("model"), a.get("effort"), a.get("mode"))
            elif what == "chat_back":
                if c.at_work(): raise check.Refused("Claude is still working. Wait until it is done, or press Stop.")
                c.bring_back(str(a["id"]))
            elif what == "stop_helper": c.stop_helper(a.get("id"))
            elif what == "go_on": c.go_on() if a.get("yes") else c.wait_until(0)
            elif what == "shorten": c.shorten = bool(a.get("yes", True)); c.told()
            elif what == "attach": return {"files": [self.give(f) for f in self.pick("files")]}
            elif what == "drop": self.drop(a["id"])
            elif what == "usage": c.refresh() if c.alive() else self.info.ask()
            return {"ok": True}
        if what in ("edit", "say", "attach", "stop", "fresh", "choose", "export", "go_on", "shorten", "chat_back", "picture", "version", "answer", "stop_helper", "drop") and not self.show: raise check.Refused("Open a video first.")
        if what == "edit": ok, s = self.edit([{**c, "owner_said": "clicked in the app"} for c in a["calls"]], "you"); return {"ok": ok, "answer": s}
        if what == "open": self.open(self.there(a["name"])["path"])
        elif what == "new": self.new(a.get("title"), shape=a.get("shape"))
        elif what == "export": return {"answer": self.export(a.get("folder"), a.get("name"), a.get("phone"))}
        elif what == "rename":
            v = self.there(a["name"]); library.rename(APP, v["name"], a["title"]); diary.note("renamed", video=v["name"], title=a["title"])
            if self.show and v["name"] == self.name(): self.show.now()
        elif what == "copy": return {"ok": True, "name": library.copy(APP, self.there(a["name"])["name"])}
        elif what == "bin":
            if not str(a["name"]).startswith("projects/"): raise check.Refused("An example stays.")
            return {"ok": True, "id": self.desk.put("video", a["name"])}      # the app's own trash (engine/desk.py)
        elif what == "settings": self.settings.change({k: v for k, v in a.items() if k != "voice_key_file"}); self.tell({"type": "settings", "settings": self.choices()})
        elif what == "pick_out":
            for f in self.pick("out", self.out() if os.path.isdir(self.out()) else None)[:1]: return {"ok": True, "out": f.replace("\\", "/")}      # for this one file
            return {"ok": True}
        elif what == "reveal":
            if a.get("workspace"): self.reveal(places.SPACE)
            elif a.get("data"): self.reveal(places.DATA)
            elif a.get("project"): self.reveal(places.project(flow_app.FS.read(str(a["project"]))["name"]))
            elif a.get("out"): os.makedirs(self.out(), exist_ok=True); self.reveal(self.out())      # the open video's finished films
            elif a.get("project_file"):                                      # a project he has just exported (engine/desk.py), and no other file
                f = str(a["project_file"]).replace("\\", "/")
                if f not in self.desk.exported: raise check.Refused("This file was not exported here.")
                self.reveal(f)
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
            self.chat.ask(a["text"], f"[app: video \"{self.show.plan['title'] if self.show.plan else self.name()}\" ({self.name()}); {a.get('context', '')}{'; since your last answer the owner ' + ' and '.join(mine) + ', so the video is not as you remember it: look with show before you change or describe it' if mine else ''}{'; since your last answer ' + ' | '.join(news) if news else ''}]", a.get("marks") or [], [self.files.pop(i) for i in a.get("files") or [] if i in self.files], a.get("mentions") or [])
        elif what == "answer": self.chat.answer(a["ask"], bool(a.get("yes")), bool(a.get("always")), a.get("answers"))
        elif what == "stop": self.chat.stop()
        elif what == "stop_helper": self.chat.stop_helper(a.get("id"))
        elif what == "fresh": self.chat.fresh()
        elif what == "folder":
            if "trust" in a: return {"ok": True, "projects": self.trust_them() if a["trust"] else []}
            if a.get("usual"): os.makedirs(self.usual(), exist_ok=True)
            self.work_in(self.usual() if a.get("usual") else a["path"])
        elif what == "pick":
            for f in self.pick("folder")[:1]: self.work_in(f)
        elif what == "attach": return {"files": [self.give(f) for f in self.pick("files")]}
        elif what == "drop": self.drop(a["id"])
        elif what == "choose": self.chat.choose(a.get("model"), a.get("effort"), a.get("mode"))
        elif what == "usage": self.chat.refresh() if self.chat and self.chat.alive() else self.info.ask()
        elif what == "data":                                                   # the folder with all his data goes elsewhere (engine/move_data.py)
            if a.get("do") == "pick":
                for f in self.pick("folder", os.path.dirname(places.DATA))[:1]: self.data_to = move_data.look(self, f); return {"ok": True, **self.data_to}
                return {"ok": True}
            if not self.data_to or same(str(a.get("to") or "")) != same(self.data_to["to"]): raise check.Refused("Choose the place first.")
            to, self.data_to = self.data_to["to"], None; move_data.go(self, to)
        elif what == "leave":
            if self.ears or self.working(): return {"ok": False}
            threading.Timer(0.3, self.end).start()
        else: return None
        return {"ok": True}
    def choices(self): return {**self.settings.d, "credits_per_dollar": credits.PER_DOLLAR, "voice_key": SU.key_state(), "phone_door": self.phone.view(), "data": places.DATA.replace("\\", "/"), "moving": self.moving}
    def working(self): return bool(self.moving or (self.chat and (self.chat.at_work() or self.chat.waits_for_limit())) or any(c.at_work() for c in self.skill_chats.values()) or (self.crew and self.crew.running()) or self.flows.at_work() or self.lead.at_work() or (self.making and self.making["busy"]))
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
        self.crew and self.crew.stop(); self.phone.close(); self.lead.close(); self.flows.end(); self.chat and self.chat.close()
        for c in list(self.skill_chats.values()):
            try: c.close()
            except Exception as e: print("end:", repr(e), flush=True)
        os._exit(0)
    def rest(self):
        """closes itself a while after its window was closed, when nothing is going on"""
        while True:
            time.sleep(5)
            try: self.stay_awake(); self.info.tick(bool(self.ears)); self.cover()
            except Exception as e: print("rest:", repr(e), flush=True)
            if self.ears or self.working() or self.stays or self.phone.server: self.seen = time.time()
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
        body = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode(); self.send_response(code)
        for k, v in (("Content-Type", kind), ("Content-Length", str(len(body))), ("Cache-Control", "max-age=86400" if keep else "no-store"), *more): self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)
    def mine(self):
        """the window (its cookie) or the app's own tools (their header), and nobody else: no other page may reach this"""
        a = self.app; host = self.headers.get("Host", ""); same = lambda x: bool(x) and secrets.compare_digest(x.encode(), a.key.encode()); origin = self.headers.get("Origin")
        cookie = re.search(rf"\bkey{a.port}=([\w-]+)", self.headers.get("Cookie", "")); return host in (f"127.0.0.1:{a.port}", f"localhost:{a.port}") and origin in (None, f"http://{host}") and (same(self.headers.get("X-Key")) or same(cookie[1] if cookie else ""))
    def do_GET(self):
        a = self.app; self.path = (self.requestline.split() + ["", ""])[1]; u = urlparse(self.path)      # as it was sent: Python's own server makes / of // before it shows it
        try: part = safe.address(self.path)
        except safe.Crooked: return self.give(b"", "text/plain", code=404 if self.mine() else 403)
        key = parse_qs(u.query).get("key", [""])[0]
        if part == [""] and key and secrets.compare_digest(key.encode(), a.key.encode()) and self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost"): return self.give(b"", "text/plain", code=303, more=(("Location", "/"), ("Set-Cookie", f"key{a.port}={a.key}; HttpOnly; SameSite=Strict; Path=/")))
        if not self.mine(): return self.give("This window has no key. Open the app with \"Open the app.cmd\".".encode(), "text/plain; charset=utf-8", code=403)
        s = a.show; q = parse_qs(u.query)
        def file(path, kind, keep=False):
            with open(path, "rb") as f: self.give(f.read(), kind, keep)
        try:
            if part == [""]:
                with open(os.path.join(PAGE, "index.html"), "rb") as f: b = f.read()
                self.give(b.replace(b"</title>", b" (a chat's copy)</title>", 1) if places.TRIAL and not places.COPY else b, KIND[".html"])      # a chat's temporary copy says so in its window: nobody takes it for the app
            elif len(part) == 1 and re.fullmatch(r"[a-z_]+\.js", part[0]) and os.path.exists(os.path.join(PAGE, part[0][:-3] + ".ts")): self.give(script(part[0][:-3] + ".ts"), "text/javascript; charset=utf-8")
            elif len(part) == 1 and re.fullmatch(r"[a-z]+\.css", part[0]) and os.path.exists(os.path.join(PAGE, part[0])): file(os.path.join(PAGE, part[0]), KIND[".css"])
            elif part == ["events"]: self.events()
            elif part == ["here"]: self.give({"pid": os.getpid(), "version": a.version})      # is the app open? Answered at once, however many videos there are
            elif part == ["videos"]: self.give(a.videos())
            elif part == ["cover"]: b = library.cover(APP, q.get("name", [""])[0]); self.give(b or b"", "image/jpeg" if b else "text/plain", bool(b), 200 if b else 404)
            elif part == ["days"]: self.give(diary.days())
            elif part[0] == "day" and len(part) == 2 and part[1] in diary.days(): self.give(diary.told(part[1], in_words, {os.path.basename(v["name"]): v["title"] for v in library.projects(APP)}))
            elif part == ["recordings"]: self.give(a.recordings())
            elif part == ["folder"]: self.give({"work": a.work, "there": bool(a.work) and os.path.isdir(a.work), "usual": a.usual(), "strange": a.strange})
            elif part[0] == "flow" and len(part) > 1:
                o = a.flows.get("/".join(part[1:]), {k: v[0] for k, v in q.items()}); self.give(o if o is not None else b"", code=200 if o is not None else 404)
            elif part == ["thing"]:                                            # the picture of a recording or a material on the page Files
                f = project_files.thing(q.get("name", [""])[0], q.get("of", [""])[0], q.get("id", [""])[0], places.STATE); self.piece(f) if f else self.give(b"", "text/plain", code=404)
            elif part == ["made"]: self.made(a, {k: v[0] for k, v in q.items()})
            elif part == ["lead"]: self.give(a.lead.page())
            elif part[0] == "desk" and len(part) == 2: o = a.desk.get(part[1], {k: v[0] for k, v in q.items()}); self.give(o if o is not None else b"", code=200 if o is not None else 404)
            elif part == ["skills"]: self.give(skills.listing())
            elif part == ["skill"]: self.give(a.skill_view(q.get("name", [""])[0], q.get("branch", [None])[0]))
            elif part == ["skill", "agent"]: x = skills.agent(skills.read(q.get("name", [""])[0]), q.get("branch", [None])[0] or skills.MAIN, q.get("agent", [""])[0]); self.give({k: x.get(k) for k in ("id", "title", "model", "effort", "skill", "tools")})
            elif part == ["project", "workflow"]: self.give(a.project_workflow())
            elif part == ["chats"] and a.panel_key: self.give(a.panel().earlier())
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
    def made(self, a, q):
        """a film or a picture that an agent of a workflow made: the file of one version of a resource, never a path from outside"""
        try: f = a.flows.made_file(q.get("name", ""), q.get("id", ""), int(q.get("v") or 0), int(q.get("n") or 0))
        except (ValueError, check.Refused): f = None
        if not f: return self.give(b"", "text/plain", code=404)
        self.piece(f)
    def piece(self, path, held=True):
        n = os.path.getsize(path); m = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", "")); lo, hi = 0, n - 1      # a player asks for pieces, so that it can jump
        if m and (m[1] or m[2]): lo, hi = (int(m[1]), min(n - 1, int(m[2] or n - 1))) if m[1] else (max(0, n - int(m[2])), n - 1)
        if lo > hi: return self.give(b"", "text/plain", code=416)
        self.send_response(206 if m else 200); end = path.rsplit(".", 1)[-1].lower()
        for k, v in (("Content-Type", {"webm": "video/webm", "mov": "video/quicktime", "wav": "audio/wav", "jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "gif": "image/gif", "webp": "image/webp", "bmp": "image/bmp"}.get(end, "video/mp4")), ("Content-Length", str(hi - lo + 1)), ("Accept-Ranges", "bytes"), ("Cache-Control", "no-store"), *([("Content-Range", f"bytes {lo}-{hi}/{n}")] if m else [])): self.send_header(k, v)
        self.end_headers()
        left = hi - lo + 1
        while not held and left > 0:
            with open(path, "rb") as f: f.seek(hi - left + 1); b = f.read(min(left, 1 << 18))
            if not b: return
            self.wfile.write(b); left -= len(b)
        if left <= 0: return
        with open(path, "rb") as f:
            f.seek(lo)
            while left > 0 and (b := f.read(min(left, 1 << 18))): self.wfile.write(b); left -= len(b)
    def events(self):
        a = self.app; q = queue.Queue(); self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Cache-Control", "no-store"); self.send_header("Connection", "close"); self.end_headers(); self.close_connection = True
        with a.guard: a.ears.append(q)
        try:
            for o in (a.state(), {"type": "settings", "settings": a.choices()}, *([{"type": "chat_all", **a.panel().state()}] if a.panel() else []), a.folders(), a.info.state(), *([{"type": "crew", "run": a.crew.out()}] if a.crew else []), *([{"type": "making", **a.making}] if a.making else [])): q.put(json.dumps(o, ensure_ascii=False))
            while True:
                try: s = q.get(timeout=10)
                except queue.Empty: s = None
                self.wfile.write((f"data: {s}\n\n" if s else ": still here\n\n").encode()); self.wfile.flush()
        except OSError: pass
        finally:
            with a.guard: a.ears.remove(q); a.seen = time.time()
    def length(self, most):
        """how long the body is, or None when it is not said or too long"""
        try: n = int(self.headers.get("Content-Length") or 0)
        except ValueError: return None
        return n if 0 <= n <= most else None
    def do_POST(self):
        self.path = (self.requestline.split() + ["", ""])[1]
        try: part = safe.address(self.path)
        except safe.Crooked: self.close_connection = True; return self.give(b"", "text/plain", code=404 if self.mine() else 403)
        if part == ["upload"]:
            self.close_connection = True                                     # after a refusal of who asks, the rest is not read
            if not self.mine() or self.headers.get("Content-Type") != "application/octet-stream": return self.give(b"", "text/plain", code=403)
            n = self.length(1 << 42)
            if n is None: return self.give(b"", "text/plain", code=400)
            if self.app.moving: return self.give(b"Your data is being moved. Wait until it is done.", "text/plain", code=400)
            left = [n]
            def read(k): b = self.rfile.read(k); left[0] -= len(b); return b
            to = unquote(self.headers.get("X-Project", ""))                    # a recording or a material for a project (the page Files)
            try:
                if self.headers.get("X-Chat"): return self.give(self.app.flows.for_chat(unquote(self.headers["X-Chat"]), unquote(self.headers.get("X-Name", "")), n, read))
                if to: return self.give(self.app.flows.drop_in(to, self.headers.get("X-To", ""), unquote(self.headers.get("X-Name", "")), n, read))
                return self.give(self.app.take_in(unquote(self.headers.get("X-Name", "")), n, read))
            except (BrokenPipeError, ConnectionError): return
            except Exception as e:
                try:
                    while 0 < left[0] < 4e9 and read(min(left[0], 1 << 20)): pass      # who is still sending does not hear the answer, only a broken connection: the rest is taken and thrown away
                except OSError: return
                return self.sorry(e)
        n = self.length(BODY)                                                  # who asks and how much: looked at before anything is read
        if not self.mine() or not self.headers.get("Content-Type", "").startswith("application/json"): self.close_connection = True; return self.give(b"", "text/plain", code=403)
        if n is None: self.close_connection = True; return self.give(b"This is too much at once.", "text/plain", code=413)
        body = self.rfile.read(n)
        try:
            if self.app.moving and part not in (["reveal"], ["leave"]): raise check.Refused("Your data is being moved. Wait until it is done.")
            out = self.app.post("/".join(part), json.loads(body or b"{}")); self.give(out if out is not None else b"", code=200 if out is not None else 404)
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

def front(name=None):
    """the window of this app that is open already comes to the front, out of the taskbar too. True: there is one. It is known by the end of its title, the product's name (preview/app.ts)"""
    if os.name != "nt" or places.COPY: return False                             # a check's app has the same title as his: it never touches his window
    from ctypes import wintypes as w
    u = ctypes.WinDLL("user32"); name = name or places.product_name() + (" (a chat's copy)" if places.TRIAL and not places.COPY else ""); found = []; each = ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
    for f in (u.GetWindowTextW, u.GetClassNameW): f.argtypes = [w.HWND, w.LPWSTR, ctypes.c_int]
    for f in (u.IsWindowVisible, u.IsIconic, u.SetForegroundWindow, u.BringWindowToTop): f.argtypes = [w.HWND]
    u.ShowWindow.argtypes = [w.HWND, ctypes.c_int]; u.GetForegroundWindow.restype = w.HWND; u.GetWindowThreadProcessId.argtypes = [w.HWND, ctypes.c_void_p]
    def look(h, _):
        t, c = ctypes.create_unicode_buffer(400), ctypes.create_unicode_buffer(80); u.GetWindowTextW(h, t, 400); u.GetClassNameW(h, c, 80)
        if u.IsWindowVisible(h) and c.value.startswith("Chrome_WidgetWin") and (t.value == name or t.value.endswith(" - " + name)): found.append(h)
        return True
    if not name: return False
    u.EnumWindows(each(look), 0)
    if not found: return False
    h = found[0]; u.IsIconic(h) and u.ShowWindow(h, 9)                          # 9: as it was before it went into the taskbar
    if not u.SetForegroundWindow(h) or u.GetForegroundWindow() != h:           # Windows lets only the program in front do this: joined to it for a moment
        me, his = ctypes.WinDLL("kernel32").GetCurrentThreadId(), u.GetWindowThreadProcessId(u.GetForegroundWindow(), None)
        u.AttachThreadInput(me, his, True); u.BringWindowToTop(h); u.SetForegroundWindow(h); u.AttachThreadInput(me, his, False)
    return True

def answers(port):
    """something answers there. Asked with little patience: Windows itself tries for two seconds to reach a program that is gone"""
    try:
        with socket.create_connection(("127.0.0.1", port), 0.3) as c: c.settimeout(1.5); c.sendall(b"GET /here HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n"); return bool(c.recv(12))
    except OSError: return False
def running():
    """the app that is already open, if there is one"""
    try:
        d = json.load(open(NOTE, encoding="utf-8"))
        if not answers(int(d["address"].rsplit(":", 1)[1])): return None
        try:
            with urllib.request.urlopen(urllib.request.Request(d["address"] + "/here", headers={"X-Key": d["key"]}), timeout=3) as r: return d if r.status == 200 else None
        except urllib.error.HTTPError as e: return d if e.code == 404 else None      # our key opens it, but it is from before it knew this question
    except (OSError, ValueError, KeyError): return None

def leave(old):
    """an app of an older version that has no window any more makes room. True: it is gone"""
    try:
        with urllib.request.urlopen(urllib.request.Request(old["address"] + "/leave", b"{}", {"X-Key": old["key"], "Content-Type": "application/json"}), timeout=3) as r:
            if not json.load(r).get("ok"): return False
    except urllib.error.HTTPError: return False                            # from before it could leave: it stays the one app of these videos
    except (OSError, ValueError): return False
    time.sleep(1.5); return True

def show(old, project=None):
    """the window of the app that is open already: the one there is comes to the front; only when it was closed a new one is opened"""
    if project: urllib.request.urlopen(urllib.request.Request(old["address"] + "/tool", json.dumps({"name": "videos", "args": {"open": os.path.basename(os.path.dirname(os.path.abspath(project)))}}).encode(), {"X-Key": old["key"], "Content-Type": "application/json"}))
    d = safe.read_json(os.path.join(os.path.dirname(NOTE), "app.lock"), {}) or {}; till = (d.get("at") or 0) + 12      # clicked twice quickly: the first start is only just opening its window
    while not front():
        if not 0 < till - time.time() <= 12: return window(f"{old['address']}/?key={old['key']}")
        time.sleep(0.25)
def say_plain(words):
    """to him, when there is no window to say it in"""
    if os.name == "nt" and sys.stdout is None: ctypes.windll.user32.MessageBoxW(0, words, places.product_name() or "The app", 0x40)
    else: print(words, flush=True)
def alone(no_open=False, project=None, patience=60):
    """one app for one folder of videos: two would work on the same videos and pay twice. -> the lock, held as long as this process lives; or None: another one has them, and its window was opened, or it was said that it runs"""
    os.makedirs(os.path.dirname(NOTE), exist_ok=True); f = os.path.join(os.path.dirname(NOTE), "app.lock"); lock = safe.Lock(f, "the app"); t0 = time.time()
    while True:
        with safe.door(f + ".door"): mine = lock.take()                        # behind a door: two that start together never both clear away the lock of one that died
        d = {} if mine else lock.holder() or {}
        if no_open:
            if mine: return lock
            if d.get("pid"): say_plain(f"The app runs already for this folder of videos: process {d['pid']}" + (f", http://127.0.0.1:{d['port']}" if d.get("port") else ", still starting") + f", since {d.get('since')}. It was not started a second time."); return None
        else:
            old = running()                                                    # also one from before there was this lock
            if old and old.get("version") != version() and leave(old):         # an older one without a window makes room
                if mine: return lock
                old = None
            if old: lock.free(); show(old, project); return None
            if mine: return lock
        if time.time() - t0 > patience: say_plain("The app is open already, but it does not answer at this moment: it may be busy. Wait a little and open it again. A second one was not started, because two would work on the same videos."); return None
        time.sleep(0.5)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("project", nargs="?"); ap.add_argument("--port", type=int, default=8770); ap.add_argument("--no-open", action="store_true"); g = ap.parse_args(); app = None
    try: sys.stdout and os.fstat(sys.stdout.fileno())
    except (OSError, ValueError): sys.stdout = sys.stderr = None               # started without a black window, and with outputs that lead nowhere
    if sys.stdout: sys.stdout.reconfigure(encoding="utf-8")
    if places.lost(): say_plain(f"Your data lies in {places.lost()}, and this folder is not there now. Is the disk connected? Connect it and open the app again."); sys.exit(1)
    lock = alone(g.no_open, g.project)
    if not lock: sys.exit(1 if g.no_open else 0)
    if sys.stdout is None: sys.stdout = sys.stderr = open(os.path.join(os.path.dirname(NOTE), "app.log"), "w", encoding="utf-8", buffering=1)      # started without a black window
    for port in range(first := AGAIN.get("port") or g.port, first + 20):
        try: server = Server(("127.0.0.1", port), Answer); break
        except OSError: continue
    else: raise SystemExit("no free port was found")
    lock.tell(port=port); workspace.moved()
    app = Answer.app = App(port); app.stays = g.no_open; diary.note("app starts", address=app.address, copy=places.COPY)
    app.remember(); app.phone.wake()
    if g.project and os.path.exists(g.project) and app.work: app.open(g.project)
    threading.Thread(target=app.rest, daemon=True).start(); url = f"{app.address}/?key={app.key}"; print(f"the app is at {url if g.no_open else app.address}", flush=True)
    if not g.no_open and port != AGAIN.get("port"): window(url)               # after the data was moved the window that is open goes on
    threading.Thread(target=move_data.left, daemon=True).start()
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: app and app.chat and app.chat.close(); lock.free()

if __name__ == "__main__": main()
