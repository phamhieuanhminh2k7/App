# What every writer of the app's own files shares, so a file is whole or not there, two processes never interleave, a full disk says so
# in plain words, a killed process is seen as gone, and one heavy job runs at a time (cache/heavy.lock, 20 minutes).
import os, re, json, time, errno, uuid, ctypes, places
from urllib.parse import unquote
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TMP = os.path.join(places.STATE, "tmp"); HEAVY = os.environ.get("HEAVY_LOCK") or os.path.join(APP, "cache", "heavy.lock")        # a test copy in a worktree shares the PC's one lock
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

class Lock:
    """a lock file made exclusively: {pid, since, what}. Stale when its process is gone or it is older than `stale` seconds"""
    def __init__(self, path, what="", stale=None): self.path, self.what, self.stale, self.mine = path, what, stale, False
    def holder(self):
        d = read_json(self.path)
        if d is None:
            if not os.path.exists(self.path): return None
            try:
                if time.time() - os.path.getmtime(self.path) > 5: return None    # an empty or broken lock older than a moment: its writer died while making it
            except OSError: return None
            return {"pid": None, "since": None, "what": "?"}
        if not alive(d.get("pid")): return None
        if self.stale and time.time() - float(d.get("at") or 0) > self.stale: return None
        return d
    def take(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        for _ in range(3):
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                with os.fdopen(fd, "w", encoding="utf-8") as h: h.write(json.dumps({"pid": os.getpid(), "at": time.time(), "since": time.strftime("%Y-%m-%d %H:%M"), "what": self.what}))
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

class heavy:
    """one heavy job at a time on this PC (renders, OCR over a stretch, long ffmpeg): waits while another's lock is younger than 20 minutes;
    removes only its own lock. Also takes the old plain-text locks of the other tools into account (their age counts)"""
    def __init__(self, what="heavy job"): self.what, self.lock = what, None
    def __enter__(self):
        while True:
            if os.path.exists(HEAVY):
                try: age = time.time() - os.path.getmtime(HEAVY)
                except OSError: age = 0
                if age < 1200: time.sleep(2); continue
                try: os.remove(HEAVY)                                         # older than 20 minutes: left by a job that died
                except OSError: pass
            try:
                fd = os.open(HEAVY, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                with os.fdopen(fd, "w") as h: h.write(f"{self.what} {os.getpid()}")
                return self
            except FileExistsError: continue
    def __exit__(self, *a):
        try:
            with open(HEAVY) as h: mine = h.read().strip().endswith(f" {os.getpid()}")
            if mine: os.remove(HEAVY)
        except OSError: pass

def tmpdir(prefix="t_"):
    """a temporary folder on the app's own drive (C: has little room)"""
    os.makedirs(TMP, exist_ok=True); d = os.path.join(TMP, f"{prefix}{os.getpid()}_{uuid.uuid4().hex[:6]}"); os.makedirs(d); return d
def inside(path, root):
    """is path inside root (after resolving .. and links)"""
    try: p, r = os.path.normcase(os.path.realpath(path)), os.path.normcase(os.path.realpath(root))
    except (OSError, ValueError): return False
    return p == r or p.startswith(r.rstrip("\\/") + os.sep)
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
