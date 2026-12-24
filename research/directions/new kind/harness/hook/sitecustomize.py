# Loaded by every Python that nk.py starts. It writes down how long the one heavy lock of the PC (engine/safe.py) was waited for and held, and
# lets a program inside a held lock not wait for its own parent. It changes nothing else. NK_LOG: the file; without it nothing happens.
import os, sys, json, time, importlib.abc, importlib.util
if os.environ.get("NK_LOG"):
    def patch(m):
        H = m.heavy; enter, leave = H.__enter__, H.__exit__
        def note(**k):
            try:
                with open(os.environ["NK_LOG"], "a", encoding="utf-8") as f: f.write(json.dumps({"pid": os.getpid(), "time": time.strftime("%H:%M:%S"), **k}) + "\n")
            except OSError: pass
        def __enter__(self):
            if os.environ.get("NK_INSIDE") or getattr(self.held, "by", None): self.nk = None; self.nk_free = bool(os.environ.get("NK_INSIDE")); return self if self.nk_free else enter(self)
            t = time.time(); self.nk_free = False
            try: r = enter(self)
            except BaseException: note(what=self.what, waited=round(time.time() - t, 1), held=0, asked=t, gave_up=True); raise
            self.nk = (t, time.time()); return r
        def __exit__(self, *a):
            if self.nk_free: return
            r = leave(self, *a)
            if self.nk: t, g = self.nk; note(what=self.what, waited=round(g - t, 1), held=round(time.time() - g, 1), asked=t)
            return r
        H.__enter__, H.__exit__ = __enter__, __exit__
    class Find(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path=None, target=None):
            if name != "safe": return None
            sys.meta_path.remove(self); s = importlib.util.find_spec("safe")
            if s and s.loader and s.origin and s.origin.replace("\\", "/").endswith("engine/safe.py"):
                run = s.loader.exec_module
                def exec_module(m): run(m); patch(m)
                s.loader.exec_module = exec_module
            return s
    sys.meta_path.insert(0, Find())
