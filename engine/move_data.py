# The data folder (places.DATA: workspace, memory, references, old things) goes to another place, when he says so in Settings. The app stays open while it is copied and does nothing else.
# Every file is copied and read back (on the same disk it gets a second name instead, which takes no time and no room); only then the app closes, opens again from the new place, puts its paths right
# (workspace.moved) and removes the old folder, file by file, only what is there in the new one. Breaks it off before that, the old folder is as it was.
import os, sys, json, time, shutil, hashlib, threading, subprocess
import places, safe, diary
from edit import check
SKIP = ("app.lock", "app.lock.door", "app.json", "app.log")                    # of the app that is open: the next one makes its own
_long = lambda p: "\\\\?\\" + os.path.abspath(p) if os.name == "nt" and not p.startswith("\\\\") else p
def windowless():
    """started by his double-click, without a black window (engine/start.py, quiet)"""
    return sys.__stdout__ is None
def files(top):
    """every file and every folder below it -> [(name, size or None for a folder)]"""
    out = []; T = _long(top)
    for d, D, F in os.walk(T):
        r = os.path.relpath(d, T); r = "" if r == "." else r
        if r.lower() == "memory": D[:] = [x for x in D if x not in ("python", "tmp")]; F = [f for f in F if f not in SKIP]
        out += [(r, None)] * bool(r)
        for f in F:
            try: out.append((os.path.join(r, f), os.path.getsize(os.path.join(d, f))))
            except FileNotFoundError: pass                                     # the app wrote it for a moment only
    return out
def print_of(p):
    h = hashlib.blake2b()
    with open(p, "rb") as f:
        while b := f.read(1 << 22): h.update(b)
    return h.digest()
def at_work():
    """a chat's temporary copy of the app lies in the data folder at this moment"""
    d = os.path.join(places.DATA, "Trying out")
    return any(os.path.exists(os.path.join(d, x, ".git")) for x in (os.listdir(d) if os.path.isdir(d) else []))
def look(app, parent):
    """may it go there? -> {to, size, free}. It is laid INTO the folder he chose, under its own name (into an empty folder of that name directly)"""
    if places.COPY or places.TRIAL: raise check.Refused("This is a copy for trying out: its data stays with it.")
    parent = os.path.abspath(parent); own = os.path.basename(places.DATA); to = parent if os.path.basename(parent).lower() == own.lower() and not os.listdir(parent) else os.path.join(parent, own)
    if safe.network(to): raise check.Refused("Choose a folder on this PC.")
    if os.path.normcase(to) == os.path.normcase(places.DATA): raise check.Refused("Your data lies there already.")
    if safe.inside(to, places.DATA): raise check.Refused("This folder lies inside your data. Choose one outside it.")
    if safe.inside(to, places.APP): raise check.Refused("The app itself lies here. Choose a folder outside it.")
    if os.path.isdir(to) and os.listdir(to): raise check.Refused(f"There is a folder {own} with something in it already. Choose another place.")
    n = sum(s or 0 for _, s in files(places.DATA)); free = shutil.disk_usage(parent).free; near = os.stat(parent).st_dev == os.stat(places.DATA).st_dev
    if not near and free < n * 1.02 + (200 << 20): raise check.Refused(f"There is not enough room: it takes {n / 1e9:.1f} GB, {free / 1e9:.1f} GB are free.")
    return {"to": to.replace("\\", "/"), "size": n, "free": free}
def go(app, to):
    if app.moving: raise check.Refused("Your data is being moved already.")
    if app.working(): raise check.Refused("Something is still being made. Wait until it is done, or press Stop, then move your data.")
    if at_work(): raise check.Refused("A chat is changing the app at this moment. Move your data when it is done.")
    to = look(app, os.path.dirname(to) if not os.path.isdir(to) else to)["to"]; app.moving = {"to": to, "done": 0, "all": 1}
    app.shut(); app.flows.emptied(); [c.close() for c in list(app.skill_chats.values())]; app.skill_chats.clear(); app.phone.close()
    threading.Thread(target=carry, args=(app, to), daemon=True).start()
def carry(app, to):
    was = places.DATA; there = os.path.isdir(to); say = lambda **k: app.tell({"type": "moving", "to": to, **k})
    try:
        diary.note("data", did="moves", to=to); L = files(was); total = sum(s or 0 for _, s in L) or 1; done = 0; last = 0; A, B = _long(was), _long(to); os.makedirs(B, exist_ok=True); near = os.stat(B).st_dev == os.stat(A).st_dev
        for r, s in L:
            a, b = os.path.join(A, r), os.path.join(B, r)
            if s is None: os.makedirs(b, exist_ok=True); continue
            os.makedirs(os.path.dirname(b), exist_ok=True)
            if r.lower().startswith("memory" + os.sep) and not os.path.exists(a): continue
            if near and not r.lower().startswith("memory" + os.sep): os.link(a, b)
            else:
                shutil.copy2(a, b)
                if print_of(a) != print_of(b): raise OSError(f"{r} did not arrive whole")
            done += s
            if time.time() - last > 0.3: last = time.time(); app.moving.update(done=done, all=total); say(done=done, all=total)
        safe.write_text(os.path.join(to, "Memory", "left.txt"), was); places.point(to)      # no .json: workspace.moved would write the new place into it
        say(done=total, all=total, over=True); time.sleep(0.6)
        subprocess.Popen([sys.executable, os.path.join(places.APP, "engine", "start.py"), "--after", str(os.getpid())], cwd=places.APP, env={**os.environ, "APP_AGAIN": json.dumps({"port": app.port, "key": app.key})}, **({} if windowless() else {"stdin": subprocess.DEVNULL})); app.end()
    except Exception as e:
        print("data:", repr(e), flush=True); places.point(was); full = isinstance(e, OSError) and getattr(e, "winerror", 0) == 112
        shutil.rmtree(_long(to), ignore_errors=True); there and os.makedirs(to, exist_ok=True); app.moving = None; app.phone.wake(); diary.note("data", did="stayed", why=repr(e))
        say(problem="The disk is full. Your data stays where it was." if full else "Your data could not be moved. It stays where it was.")
def left():
    """after the app opened from the new place: the old folder goes, but only what is in the new one too"""
    f = os.path.join(places.STATE, "left.txt")
    if not os.path.isfile(f): return
    with open(f, encoding="utf-8") as h: old = h.read().strip()
    if not old: return
    old = os.path.abspath(old); A, B = _long(old), _long(places.DATA)
    if os.path.normcase(old) != os.path.normcase(places.DATA) and not safe.inside(places.DATA, old) and os.path.isdir(A):
        for d, D, F in os.walk(A, topdown=False):
            r = os.path.relpath(d, A); mem = r.lower().split(os.sep)[0] == "memory"
            for x in F:
                if os.path.exists(os.path.join(B, r, x)) or mem and (x in SKIP or r.lower().split(os.sep)[1:2] in (["python"], ["tmp"])):
                    for k in range(8):
                        try: os.remove(os.path.join(d, x)); break
                        except PermissionError: k and os.chmod(os.path.join(d, x), 0o666); time.sleep(0.25)      # written protected, or a player still has it
                        except OSError: break
            try: os.rmdir(d)
            except OSError: pass
    if not os.path.isdir(A): os.remove(f)
    diary.note("data", did="moved", to=places.DATA, left_behind=os.path.isdir(A))
