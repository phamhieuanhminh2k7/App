# What "Open the app.cmd" starts. A chat may have finished a change of the app while the app was open (tools/change_app.py): it waits in git as the branch "ready" and comes
# in here, before the app opens, whole or not at all. So nothing ever changes under an app that is open. Then the app itself is started (app.py), in a program of its own: it reads only the new files.
#   --after <pid>   first waits until that program is gone (the data was moved, engine/move_data.py)
import os, sys, time, subprocess
sys.dont_write_bytecode = True                                                 # the app's folder is only read
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import places, safe
READY = "ready"
def git(*a, at=APP): return subprocess.run(["git", *a], cwd=at, capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
def ready(at=APP): r = git("rev-parse", "--verify", "-q", f"refs/heads/{READY}", at=at); return r.stdout.strip() if not r.returncode else ""
def quiet():
    """how the next program is started. Without a black window (pythonw, his double-click) nothing is said about its outputs: one that is told of a single one gets broken ones for the others and dies at its first print"""
    try: os.fstat(sys.stdout.fileno()); return {"stdin": subprocess.DEVNULL}
    except (AttributeError, OSError, ValueError): return {}
def note(words):
    os.makedirs(places.LOGS, exist_ok=True)
    with open(os.path.join(places.LOGS, "changes of the app.txt"), "a", encoding="utf-8") as f: f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {words}\n")
def bring(at=APP):
    """what waits comes in. Only by whoever holds the app's lock -> "" or why not"""
    if not ready(at): return ""
    r = git("merge", "--ff-only", READY, at=at)
    if r.returncode and git("merge-base", "--is-ancestor", "HEAD", READY, at=at).returncode:      # notes were committed here meanwhile: both together, or nothing
        r = git("merge", "--no-edit", READY, at=at)
        if r.returncode: git("merge", "--abort", at=at)
    if r.returncode: return (r.stderr or r.stdout).strip()[-600:]
    git("branch", "-D", READY, at=at); return ""
def held(seconds=0):
    """the app's own lock, so that nobody opens it in the middle; None: it is open"""
    f = os.path.join(places.STATE, "app.lock"); os.makedirs(places.STATE, exist_ok=True); lock = safe.Lock(f, "a change comes in"); t = time.time()
    while True:
        with safe.door(f + ".door"): mine = lock.take()
        if mine: return lock
        if time.time() - t >= seconds: return None
        time.sleep(0.25)
def take():
    if places.TRIAL or not os.path.isdir(os.path.join(APP, ".git")) or places.lost() or not ready(): return
    lock = held()
    if not lock:                                                               # it is open: an app whose window was closed makes room, one with a window goes on as it is
        import app; old = app.running()
        if not old or not app.leave(old): return
        lock = held(10)
        if not lock: return
    try: why = bring(); note("a finished change came in" if not why else f"a finished change could NOT come in, the app opens as it was: {why}")
    finally: lock.free()
def main():
    a = sys.argv[1:]
    if a[:1] == ["--after"]:
        t = time.time()
        while safe.alive(int(a[1])) and time.time() - t < 60: time.sleep(0.2)
        a = a[2:]
    try: take()
    except Exception as e: note(f"a change could not be looked for: {e!r}") if os.path.isdir(places.STATE) else None      # the app opens all the same
    env = {**os.environ, "PYTHONPYCACHEPREFIX": os.path.join(places.MEMORY, "python")}; subprocess.Popen([sys.executable, os.path.join(HERE, "app.py"), *a], cwd=APP, env=env, **quiet())
if __name__ == "__main__": main()
