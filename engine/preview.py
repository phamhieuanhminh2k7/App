# What the preview needs of a project: the plan, the footage frames and the sound, always of the project as it is now.
# The page (folder preview, TypeScript) draws; engine/app.py serves it. Nothing is rendered.
import os, sys, io, time, shutil, threading, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); PAGE = os.path.join(os.path.dirname(HERE), "preview")
from draw import Drawer
from changes import History
import plan, sound, places

class Show:
    """the project as it is now. It reads the file again whenever it changes."""
    def __init__(self, path, tell=lambda: None):
        self.path = os.path.abspath(path); self.dir = os.path.dirname(self.path); self.folder = os.path.join(places.cache(self.dir), "preview"); shutil.rmtree(self.folder, ignore_errors=True); self.tell = tell
        self.version, self.problem, self.plan, self.sound, self.dr, self.stamp = 0, "", None, 0, None, None; self.left = 0; self.runs, self.locks, self.guard = [], {}, threading.Lock(); self.drawing, self.reading, self.mixing = threading.Lock(), threading.Lock(), threading.Lock()
        self.known, self.over, self.changed, self.who = {}, False, [], ""   # known: what was worked out before; over: another project is open now
    def steps(self): h = History(self.dir); return max(0, h.at), len(h.steps) - 1 - h.at
    def stamp_now(self):
        out = []
        for f in (self.path, os.path.join(self.dir, "measured.json")):
            try: out.append(os.stat(f).st_mtime_ns)
            except OSError: out.append(0)
        return out
    def watch(self):
        while not self.over:
            if self.stamp_now() != self.stamp: self.now()
            time.sleep(0.4)
    def now(self):
        """reads the project if it changed"""
        with self.reading:
            s = self.stamp_now()
            if s != self.stamp: self.stamp = s; self.read()
    def read(self):
        try: dr = Drawer(self.path, known=self.known); dr.media.fetch(plan.stills(dr)); p = plan.make(dr, self.folder)
        except (Exception, SystemExit) as e: self.problem = str(e) or e.__class__.__name__; print("cannot show it:", self.problem, flush=True); self.tell(); return
        runs = dr.media.runs(dr.needs([n / dr.fps for n in range(dr.count)]))
        with self.guard: self.version += 1; v = self.version; self.dr, self.plan, self.problem, self.runs, self.locks, self.left = dr, p, "", runs, {}, len(runs)
        self.tell(); self.changed, self.who = [], ""; threading.Thread(target=self.prepare, args=(v, dr, runs), daemon=True).start()
    def prepare(self, v, dr, runs):
        """the sound first, then all the footage, while the page is already open"""
        try:
            with self.mixing:                                               # several changes in a row: only the last one is mixed
                if v == self.version:
                    x, _ = sound.finish(sound.mix(dr), dr.p["sound"]["final_loudness"], self.known); sound.write(os.path.join(self.folder, f"sound_{v}.wav"), x)
                    if v == self.version: self.sound = v; self.tell()
                    used = {sound.key_of(dr, i) for i, it in dr.it.items() if it["kind"] in ("voice", "music", "sound") or "own_sound" in it}
                    for k in [k for k in self.known if k[0] == "sound" and k not in used]: del self.known[k]
                    for n in range(1, v - 2):
                        if os.path.exists(f := os.path.join(self.folder, f"sound_{n}.wav")): os.remove(f)
            def one(r):
                if v == self.version and not self.over:
                    self.take(r); self.left = max(0, self.left - 1)
                    if self.left % 5 == 0: self.tell()
            with ThreadPoolExecutor(4) as pool: list(pool.map(one, runs))
        except Exception as e:
            if v == self.version: self.problem = f"reading the media failed: {e}"; self.tell()
            print("reading the media failed:", e, flush=True)
    def take(self, run):
        with self.guard: lock = self.locks.setdefault(run, threading.Lock()); dr = self.dr
        with lock:
            if not all(os.path.exists(dr.media.frame_file(run[0], i)) for i in (run[1], run[2])): dr.media.take(run)
    def frame(self, rn, i):
        """a footage frame; if it is not there yet, its stretch is read now"""
        dr = self.dr; f = dr.media.frame_file(rn, i)
        if not os.path.exists(f): self.take(next((r for r in self.runs if r[0] == rn and r[1] <= i <= r[2]), (rn, i, i)))
        return f
    def real(self, n):
        """the same moment drawn by the engine: for comparing"""
        with self.drawing: dr = self.dr; dr.media.fetch(dr.needs([n / dr.fps])); out = io.BytesIO(); dr.frame(n / dr.fps).save(out, "PNG", compress_level=1); return out.getvalue()

_scripts = {}
def script(name):
    """the TypeScript as the browser needs it. Node does it by itself: nothing to install"""
    f = os.path.join(PAGE, name); s = os.stat(f).st_mtime_ns
    if _scripts.get(name, (0,))[0] != s:
        r = subprocess.run(["node", "--no-warnings", "-e", "const m=require('module'),f=require('fs');process.stdout.write(m.stripTypeScriptTypes(f.readFileSync(process.argv[1],'utf8')))", f], capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if r.returncode: raise RuntimeError(r.stderr.decode("utf-8", "replace"))
        _scripts[name] = (s, r.stdout)
    return _scripts[name][1]
