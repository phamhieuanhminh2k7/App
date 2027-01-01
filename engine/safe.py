# What every writer of the app's own files shares, so a file is whole or not there, two processes never interleave, a full disk says so
# in plain words, a killed process is seen as gone, and heavy jobs run side by side only as far as the PC's memory allows (heavy.lock, .2, .3, one for the whole PC: held while
# the owner lives, a line in the order of asking). Who works, who waits and how full the PC is, in words: python engine/safe.py
import os, re, json, time, errno, uuid, ctypes, threading, contextlib, places
from urllib.parse import unquote
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TMP = os.path.join(places.STATE, "tmp"); HEAVY = os.environ.get("HEAVY_LOCK") or os.path.join(places.SHARED, "heavy.lock")        # one line for the whole PC: the copy he uses, the one being built and every test copy stand in it
class DiskFull(OSError): pass
def _full(e): return getattr(e, "errno", None) == errno.ENOSPC or getattr(e, "winerror", None) in (112, 39)
FAIL = None                                                                    # tests: a function(path) that raises, to play a full disk
def write_text(path, text, mode="w"):
    """the whole file or nothing: written beside under a unique name, flushed, then put in place"""
    d = os.path.dirname(os.path.abspath(path)); os.makedirs(d, exist_ok=True)
    tmp = os.path.join(d, f".{os.path.basename(path)}.{os.getpid()}.{uuid.uuid4().hex[:6]}.tmp")
    try:
        with open(tmp, mode, **({} if "b" in mode else {"encoding": "utf-8", "newline": "\n"})) as h:
            if FAIL: FAIL(path)
            h.write(text); h.flush(); os.fsync(h.fileno())
        for k in range(20):                                                    # Windows: a reader holding the old file makes replace fail for a moment
            try: os.replace(tmp, path); return path
            except PermissionError:
                if k == 19: raise
                time.sleep(0.05 * (k + 1))
    except OSError as e:
        try: os.remove(tmp)
        except OSError: pass
        if _full(e): raise DiskFull(errno.ENOSPC, f"the disk of {d[:2]} is full: nothing was saved (the old file is unchanged). Free some room and try again") from None
        raise
def write_json(path, data, indent=1): return write_text(path, json.dumps(data, ensure_ascii=False, indent=indent))
def read_json(path, empty=None):
    """a missing or broken file -> empty (a broken one is never half-read)"""
    for k in range(10):
        try:
            with open(path, encoding="utf-8") as h: return json.load(h)
        except PermissionError: time.sleep(0.02 * (k + 1))                     # Windows: it is being put in place at this very moment
        except (OSError, ValueError, RecursionError): return empty
    return empty

def alive(pid):
    """is this process still running (Windows and others)"""
    try: pid = int(pid)
    except (TypeError, ValueError): return False
    if pid <= 0: return False
    if os.name == "nt":
        k = ctypes.windll.kernel32; h = k.OpenProcess(0x1000, False, pid)      # PROCESS_QUERY_LIMITED_INFORMATION
        if not h: return ctypes.GetLastError() == 5                           # access denied: it exists
        try:
            code = ctypes.c_ulong(); k.GetExitCodeProcess(h, ctypes.byref(code)); return code.value == 259    # STILL_ACTIVE
        finally: k.CloseHandle(h)
    try: os.kill(pid, 0); return True
    except OSError: return False

def born(pid):
    """when this process began, in seconds since 1970, or None when it cannot be told"""
    if os.name != "nt": return None
    k = ctypes.windll.kernel32; h = k.OpenProcess(0x1000, False, int(pid))
    if not h: return None
    try: t = [ctypes.c_ulonglong() for _ in range(4)]; return t[0].value / 1e7 - 11644473600 if k.GetProcessTimes(h, *map(ctypes.byref, t)) else None
    finally: k.CloseHandle(h)
def owns(pid, at):
    """is this still the process that wrote its number down at that moment? Windows gives the number of a program that is gone to a new one"""
    if not alive(pid): return False
    b = born(pid); return b is None or b <= float(at or 0) + 5
class Lock:
    """a lock file made exclusively: {pid, since, what}. Stale when its process is gone or it is older than `stale` seconds. more: what else is written into it"""
    def __init__(self, path, what="", stale=None, **more): self.path, self.what, self.stale, self.mine, self.more = path, what, stale, False, more
    def tell(self, **more):
        """the owner writes something more into its lock"""
        d = read_json(self.path)
        if self.mine and d: self.more.update(more); write_json(self.path, {**d, **more}, None)
    def holder(self):
        d = read_json(self.path)
        if d is None:
            if not os.path.exists(self.path): return None
            try:
                if time.time() - os.path.getmtime(self.path) > 5: return None    # an empty or broken lock older than a moment: its writer died while making it
            except OSError: return None
            return {"pid": None, "since": None, "what": "?"}
        if not (owns(d.get("pid"), d["at"]) if d.get("at") else alive(d.get("pid"))): return None
        if self.stale and time.time() - float(d.get("at") or 0) > self.stale: return None
        return d
    def take(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        for _ in range(3):
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                with os.fdopen(fd, "w", encoding="utf-8") as h: h.write(json.dumps({"pid": os.getpid(), "at": time.time(), "since": time.strftime("%Y-%m-%d %H:%M"), "what": self.what, **self.more}))
                self.mine = True; return True
            except PermissionError: return False                                # Windows: the lock file of another process is being removed ("delete pending"): held a moment longer, try again
            except FileExistsError:
                if self.holder(): return False
                try: os.remove(self.path)                                     # stale: its process is gone
                except OSError: pass
        return False
    def wait(self, most=60.0, every=0.05):
        if self.mine: return self
        t = time.time()
        while not self.take():
            if time.time() - t > most: raise TimeoutError(f"{self.what or self.path} is held by another process ({(self.holder() or {}).get('what', '?')})")
            time.sleep(every)
        return self
    def free(self):
        if not self.mine: return
        d = read_json(self.path) or {}
        if d.get("pid") == os.getpid():
            try: os.remove(self.path)
            except OSError: pass
        self.mine = False
    def __enter__(self): return self.wait()
    def __exit__(self, *a): self.free()

# ---------- whose work a thread does (the step of a run: engine/flow.py), so that Stop reaches what is started or waited for deep inside ----------
WORK = threading.local()
def job_here(): return getattr(WORK, "job", None)
@contextlib.contextmanager
def working_for(job):
    was = job_here(); WORK.job = job
    try: yield job
    finally: WORK.job = was

@contextlib.contextmanager
def door(path):
    """for a moment nobody else, thread or program, does what stands behind it. Windows itself opens it again when a program dies"""
    if os.name == "nt": import msvcrt
    else: import fcntl
    with open(path, "a+b") as h:
        while True:
            try:
                if os.name == "nt": h.seek(0); msvcrt.locking(h.fileno(), msvcrt.LK_NBLCK, 1)
                else: fcntl.flock(h, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError: time.sleep(0.02)
        try: yield
        finally:
            if os.name == "nt": h.seek(0); msvcrt.locking(h.fileno(), msvcrt.LK_UNLCK, 1)
class heavy:
    """heavy work on this PC (renders, OCR over a stretch, long ffmpeg), whichever copy of the app or tool asks: AS MANY AT ONCE AS THE MEMORY ALLOWS, never more than MOST.
    sort: what sort of work it is (SORTS); work that does not say it has the PC for itself, as it always was. A job starts beside others only when the memory AND the
    graphics memory, as measured at this moment (engine/pc.py), stay under FULL with everything the jobs at work may still take and what this one takes. What a sort takes is said in
    SORTS and corrected by what its jobs were seen to hold. Two jobs of the same video never work at once (they may share files). Memory cannot be measured: one job at a time.
    Graphics memory cannot be: of the sorts that use it, BLIND at once. HEAVY_MOST=1 (the environment) is one at a time too.
    Held as long as its owner lives and renews it; free at once when the owner is gone; the others wait in the order in which they asked (nobody is overtaken, so a
    large job is not starved by small ones), and a step that is stopped leaves the line.
    A lock's text ends with the owner's process id, as it always did: tools that read it themselves go on working.
    job: the step it is for (else the one this thread works for): asked while waiting whether it was stopped, and told whom it waits for. say: a function that gets that line, and None when the wait is over"""
    POLL, BEAT, SILENT = 0.5, 5.0, 240                                         # seconds between two looks, and between two signs of life; looks without a sign of life until a living process counts as hung (counted, not timed: after the PC slept everybody's sign is old)
    SORTS = {"render": (3000, 1200), "stills": (1500, 800), "cut": (1500, 300), "speech": (2500, 0), "browser": (1500, 1000), "blender": (4000, 4000), "minecraft": (5000, 3000), "cutout": (6500, 100), "studio": (4200, 1500), "look": (3500, 0)}      # megabytes of memory and of graphics memory, until enough jobs were measured
    FULL, BLIND, PATIENCE = 0.80, 2, 120                                       # the share of either memory that may be used; seconds a job waits for memory when nobody else works (other programs hold it), before it starts all the same, as it always did
    held = threading.local()
    def __init__(self, what="heavy job", job=None, say=None, sort=None):
        self.what, self.job, self.say, self.sign, self.ticket, self.saw, self.over = " ".join(str(what).split()), job, say, uuid.uuid4().hex[:8], None, {}, None
        if sort is not None and sort not in self.SORTS: raise ValueError(f"no sort of heavy work: {sort}")
        self.sort, self.slot, self.programs, self.peak, self.has = sort, HEAVY, [], (0, 0), (0, 0)
    # the line is a folder beside the lock, one small file for each who waits; all of it is read and changed behind a door
    line = property(lambda s: HEAVY + ".line")
    @staticmethod
    def most():
        try: return max(1, int(os.environ.get("HEAVY_MOST") or 3))
        except ValueError: return 1
    @staticmethod
    def slots(): return [HEAVY, *(f"{HEAVY}.{n}" for n in range(2, 9))]        # the first is the lock as older copies know it
    @staticmethod
    def door(): os.makedirs(HEAVY + ".line", exist_ok=True); return door(HEAVY + ".door")
    @staticmethod
    def read(f):
        """a lock or a place in the line -> {what, since, sign, pid, beat, sort, of}, or None when it is not there"""
        for _ in range(20):
            try:
                beat = os.path.getmtime(f)
                with open(f, encoding="utf-8", errors="replace") as h: t = h.read().strip()
                m = re.fullmatch(r"(.*?)(?: \| as (\w+) of (\w+))?(?: \| since (\d+) \| (\w+))?(?: (\d+))?", t, re.S); return {"what": m[1] or "?", "since": float(m[4] or beat), "sign": m[5], "pid": int(m[6]) if m[6] else None, "beat": beat, "sort": m[2], "of": m[3]}
            except FileNotFoundError: return None
            except OSError: time.sleep(0.02)                                   # Windows: it is being written or taken away at this moment
        return {"what": "?", "since": time.time(), "sign": None, "pid": os.getpid(), "beat": 0, "sort": None, "of": None}      # it is there and cannot be read: somebody's
    def gone(self, f, d):
        """is who left this file dead?"""
        if d["pid"] is None: return time.time() - d["beat"] > (1200 if d["what"] != "?" else 5)      # a lock of another tool without a number: its age counts, as before
        if not owns(d["pid"], max(d["since"], d["beat"])): return True
        if not d["sign"]: return False                                         # written by an older copy that gives no sign of life: held while it lives
        n = self.saw.get(f); n = self.saw[f] = (d["beat"], n[1] + 1 if n and n[0] == d["beat"] else 0); return n[1] >= self.SILENT
    def whose(self):
        """the video it works for, as a short mark: "none" when it is for no video"""
        import hashlib
        f = getattr(getattr(self.job, "run", None), "folder", None); return hashlib.sha1(os.path.normcase(str(f)).encode("utf-8")).hexdigest()[:8] if f else "none"
    def write(self, f, at):
        with os.fdopen(os.open(f, os.O_CREAT | os.O_EXCL | os.O_WRONLY), "w", encoding="utf-8") as h: h.write(self.what + (f" | as {self.sort} of {self.whose()}" if self.sort else "") + f" | since {at:.0f} | {self.sign} {os.getpid()}")
    # ---------- what the jobs take ----------
    @staticmethod
    def book(): d = read_json(HEAVY + ".sizes.json", {}); return d if isinstance(d, dict) else {}      # {"seen": {sort: [[memory, graphics], ... the last eight jobs' highest]}, "now": {sign: what that job holds now}}
    @classmethod
    def size(cls, sort, book=None):
        """what a job of this sort may take: the highest of the last eight, and a quarter more. Until three were measured never less than what SORTS says"""
        L = ((cls.book() if book is None else book).get("seen") or {}).get(sort) or []; said = cls.SORTS[sort]
        return tuple(max([round(1.25 * max(x[k] for x in L)), said[k] if len(L) < 3 else said[k] // 4]) for k in (0, 1)) if L else said
    def fits(self, H):
        """beside these jobs? -> "" or why not, in words"""
        import pc
        if H and not (self.sort and all(d["sort"] in self.SORTS for d in H)): return "it needs the PC for itself" if not self.sort else "the work before it needs the PC for itself"
        if len(H) >= self.most(): return "no more work side by side than this" if len(H) > 1 else "one at a time"
        if H and self.whose() != "none" and any(d["of"] == self.whose() for d in H): return "it is for the same video"
        ram, gpu = pc.memory(), pc.graphics()
        if not self.sort: return ""
        if not ram: return "the memory of this PC cannot be measured, so one at a time" if H else ""
        B = self.book(); mine = self.size(self.sort, B); now = B.get("now") or {}; come = [sum(max(0, self.size(d["sort"], B)[k] - (now.get(d["sign"]) or (0, 0))[k]) for d in H) for k in (0, 1)]
        for k, x, name in ((0, ram, "memory"), (1, gpu, "graphics memory")):
            if x and mine[k] and x[0] + come[k] + mine[k] > self.FULL * x[1]: return f"the {name} is not free enough: {x[0] / 1024:.1f} of {x[1] / 1024:.0f} GB used" + (f", {come[k] / 1024:.1f} still to come" if come[k] else "") + f", it needs {mine[k] / 1024:.1f}"
        if not gpu and self.SORTS[self.sort][1] and sum(bool(self.SORTS[d["sort"]][1]) for d in H) >= self.BLIND: return "the graphics memory cannot be measured, so two at a time"
        return ""
    def turn(self):
        """one look -> (is it ours now, (who works, how many stand before us, why not beside them))"""
        with self.door():
            if not self.ticket: self.at = time.time(); self.ticket = os.path.join(self.line, f"{time.time_ns():020d} {self.sign}")
            try:
                if os.path.exists(self.ticket): os.utime(self.ticket)
                else: self.write(self.ticket, self.at)
            except OSError: return False, None
            before = 0
            for n in sorted(os.listdir(self.line)):
                f = os.path.join(self.line, n)
                if f == self.ticket: break
                d = self.read(f)
                if d and not self.gone(f, d): before += 1; continue
                try: os.remove(f)
                except OSError: before += bool(d)
            H, free = [], []
            for f in self.slots():
                d = self.read(f)
                if d and not before and self.gone(f, d):
                    try: os.remove(f); d = None
                    except OSError: pass
                H.append(d) if d else free.append(f)
            if before: return False, (H, before, "")
            why = self.fits(H)
            if why and (H or time.time() - self.at < self.PATIENCE): return False, (H, before, why)
            try: self.slot = free[0]; self.write(self.slot, time.time())
            except OSError: return False, None
            self.leave(); return True, None
    def leave(self):
        try: self.ticket and os.remove(self.ticket)
        except OSError: pass
    def waiting(self, line):
        for f in (self.say, getattr(self.job, "waits", None)): f and f(line)
    def __enter__(self):
        if getattr(self.held, "by", None): self.held.by.append(self); return self      # this very thread has it already
        self.job = self.job or job_here(); told = None
        try:
            while True:
                self.job is not None and self.job.check(); mine, who = self.turn()
                if mine: break
                if who:
                    H, before, why = who; key = [d["sign"] for d in H], before, why.partition(":")[0]
                    if key != told:
                        told = key; self.waiting("Waits for its turn" + (f": {H[0]['what']} is at work since {time.strftime('%H:%M', time.localtime(H[0]['since']))}" if H else "") + (f" and {len(H) - 1} more" if len(H) > 1 else "") + (f"; {before} stand{'s' if before == 1 else ''} before it" if before else "") + (f"; {why}" if why and "memory" in why else ""))
                time.sleep(self.POLL)
        except BaseException:
            with self.door(): self.leave()
            raise
        finally: told and self.waiting(None)
        self.held.by = [self]; self.over = threading.Event(); threading.Thread(target=self.renew, daemon=True).start(); return self
    def started(self, p):
        """a program that this work started (engine/programs.py): what it holds, with all it starts, is measured"""
        self.programs.append(p.pid)
    def measure(self):
        """what its programs hold now; written into the book, so that the others know how much is still to come"""
        if not self.sort or not self.programs: return
        import pc
        x = pc.held(self.programs); self.peak = tuple(max(a, b) for a, b in zip(self.peak, x))
        if all(abs(a - b) < 100 for a, b in zip(x, self.has)): return
        self.has = x
        with self.door():
            if not self.over.is_set(): B = self.book(); B.setdefault("now", {})[self.sign] = x; write_json(HEAVY + ".sizes.json", B, None)
    def seen(self):
        """behind the door, at the end: its highest is kept for its sort, and what it held is held no more"""
        B = self.book(); had = (B.get("now") or {}).pop(self.sign, None); new = self.sort and self.peak[0] >= 100
        if new: B.setdefault("seen", {}).setdefault(self.sort, []).append(self.peak); del B["seen"][self.sort][:-8]
        if new or had: write_json(HEAVY + ".sizes.json", B, None)
    def renew(self):
        t = time.time()
        while not self.over.wait(min(self.BEAT, 1.0)):
            try: self.measure()
            except Exception as e: print("heavy: measuring", repr(e), flush=True)
            if time.time() - t < self.BEAT: continue
            t = time.time()
            try: os.utime(self.slot)
            except FileNotFoundError: return
            except OSError: pass
    def __exit__(self, *a):
        self.held.by.pop()
        if self.over is None: return
        self.over.set()
        with self.door():
            try: self.seen()
            except OSError: pass
        for _ in range(50):
            with self.door():
                d = self.read(self.slot)
                if not d or d["sign"] != self.sign: return
                try: os.remove(self.slot); return
                except OSError: pass
            time.sleep(0.05)
    @classmethod
    def now(cls):
        """-> {"works": who has it or None, "waits": [who waits, the next first]}, and "beside": who works beside the first, when somebody does. Each {what, since, pid}"""
        x = cls("a look"); one = lambda f: (d := x.read(f)) and not x.gone(f, d) and {k: d[k] for k in ("what", "since", "pid")} or None
        with cls.door(): H = sorted((d for f in cls.slots() if (d := one(f))), key=lambda d: d["since"]); return {"works": H[0] if H else None, "waits": [d for n in sorted(os.listdir(x.line)) if (d := one(os.path.join(x.line, n)))], **({"beside": H[1:]} if len(H) > 1 else {})}
    @classmethod
    def told(cls):
        """the same in one plain line"""
        d = cls.now(); w = d["works"]; at = lambda x: time.strftime("%H:%M", time.localtime(x["since"])); one = lambda x: f"{x['what']}, since {at(x)} (process {x['pid']})"
        return ("At work: " + "; ".join(one(x) for x in [w, *d.get("beside", [])]) + "." if w else "No heavy job is at work.") + (" Waiting, in this order: " + "; ".join(f"{k}. {one(x)}" for k, x in enumerate(d["waits"], 1)) + "." if d["waits"] else " Nobody waits.")
    @classmethod
    def room(cls):
        """how full the PC is, in one plain line"""
        import pc
        say = lambda x, name: f"{name}: {x[0] / 1024:.1f} of {x[1] / 1024:.0f} GB used ({x[0] / x[1]:.0%})" if x else f"{name} cannot be measured here"
        return f"{say(pc.memory(), 'Memory')}. {say(pc.graphics(), 'Graphics memory')}. At most {cls.most()} heavy jobs side by side, each memory under {cls.FULL:.0%}."

def tmpdir(prefix="t_"):
    """a temporary folder on the app's own drive (C: has little room)"""
    os.makedirs(TMP, exist_ok=True); d = os.path.join(TMP, f"{prefix}{os.getpid()}_{uuid.uuid4().hex[:6]}"); os.makedirs(d); return d
def inside(path, root):
    """is path inside root (after resolving .. and links)"""
    try: p, r = os.path.normcase(os.path.realpath(path)), os.path.normcase(os.path.realpath(root))
    except (OSError, ValueError): return False
    return p == r or p.startswith(r.rstrip("\\/") + os.sep)
def short(path, start):
    """the path as seen from start; whole when the two lie on different drives (the app on one, the workspace on another)"""
    try: return os.path.relpath(path, start).replace("\\", "/")
    except ValueError: return os.path.abspath(path).replace("\\", "/")
# ---------- what comes from outside: an address, a name, a path (checks: tools/test_security.py) ----------
DEVICES = {"con", "prn", "aux", "nul", "conin$", "conout$", *(f"{a}{n}" for a in ("com", "lpt") for n in "123456789¹²³")}      # names that Windows keeps for itself, whatever stands after the dot
SERVED = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_. -]*")
class Crooked(ValueError): pass
def address(target):
    """the path of a request -> its parts, read ONCE and by everybody in the same way: the relay (its own copy in relay.py), the link, the door, the app's server.
    What can be read in two ways is refused, not repaired: // and . and .. and a backslash, also when they are written as %2f %2e %5c or locked twice"""
    path = str(target or "").partition("?")[0]
    if not re.fullmatch(r"/[!-~]*", path) or "#" in path: raise Crooked("This address is not read here.")
    try: p = unquote(path, errors="strict")
    except UnicodeDecodeError: raise Crooked("This address is not read here.") from None
    parts = (p[:-1] if len(p) > 1 and p.endswith("/") else p)[1:].split("/")
    if re.search(r"[\\%:\x00-\x1f\x7f]", p) or parts != [""] and any(not x.strip(" .") or x[-1] in " ." for x in parts): raise Crooked("This address is not read here.")
    return parts
def device(name): return str(name).split(".")[0].strip().lower() in DEVICES
def network(path):
    """does this text name another machine, or a device: \\\\host\\share, //host/share, \\\\?\\..., \\\\.\\... Told from the text alone: only to look at such a path makes Windows call there"""
    p = str(path or "").strip().strip('"').strip().replace("\\", "/"); return p.startswith(("//", "/??/"))
def served(root, parts):
    """the file that lies at these parts inside root, or None. The text is judged first, then the real place, and only then the file is touched"""
    if not parts or not all(isinstance(x, str) and SERVED.fullmatch(x) and ".." not in x and x[-1] not in " ." and not device(x) for x in parts): return None
    f = os.path.realpath(os.path.join(root, *parts)); return f if inside(f, root) and os.path.isfile(f) else None
# ffmpeg and ffprobe open a file from outside only as plain media: no playlist (#EXTM3U), concat list or other format that opens further files or addresses
DEMUX = "mov,mp4,m4a,3gp,matroska,webm,ogg,flac,aac,wav,mp3,avi,aiff,asf,mpegts,mpeg,gif,image2,png_pipe,jpeg_pipe,webp_pipe,gif_pipe,bmp_pipe,tiff_pipe"
SAFE_IN = ["-protocol_whitelist", "file", "-format_whitelist", DEMUX]
def free_bytes(path):
    import shutil
    try: return shutil.disk_usage(path).free
    except OSError: return None

# ---------- the usage limit of the Claude plan (as engine/chat.py reads it) ----------
LIMIT = re.compile(r"usage limit|limit (is )?reached|hit your (usage )?limit|rate.?limit|out of (extra )?usage|limit will reset|resets? (at|in) ", re.I)
class LimitReached(RuntimeError):
    def __init__(self, at=None, text=""):
        self.at = at; super().__init__(text or "the usage limit of the Claude plan is reached")
    def until(self): return time.strftime("%H:%M", time.localtime(self.at)) if self.at else None
def limit_in(text, event_at=None):
    """-> LimitReached or None, from an error text ("Claude AI usage limit reached|1734567890", "You've hit your limit · resets 5pm") or a rejected rate_limit_event's resetsAt"""
    t = str(text or "")
    if not (event_at or LIMIT.search(t)): return None
    at = event_at
    m = re.search(r"\|(\d{10})\b", t)
    if not at and m: at = int(m[1])
    m = re.search(r"resets?\s+(?:at\s+)?(\d{1,2})(?::(\d\d))?\s*(am|pm)?", t, re.I)
    if not at and m:
        h, mi = int(m[1]) % 12 if m[3] else int(m[1]), int(m[2] or 0)
        if (m[3] or "").lower() == "pm": h += 12
        lt = time.localtime(); base = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, h, mi, 0, 0, 0, -1))
        at = int(base + (86400 if base < time.time() - 60 else 0))
    return LimitReached(at, t[:300])

if __name__ == "__main__": print(heavy.told()); print(heavy.room())
