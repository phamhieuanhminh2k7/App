# How a chat changes the app while its owner may be using it. There is ONE app; nobody works in its folder. A chat makes a temporary copy, works and checks there, brings the finished change in:
#   python tools/change_app.py new <name>       a copy (a git worktree) in "<app> data\Trying out\<name>", with data of its own beside it
#   ... change it, run the checks in it, commit there ...
#   python tools/change_app.py finish <name>    laid on the newest state, started once to see that it answers, brought into the app, the copy and its data removed (projects made in it stay).
#                                               Is the app open, the change waits (the branch "ready") and comes in the next time it is opened (engine/start.py): nothing changes under an open app
#   python tools/change_app.py drop <name>      the copy goes without being brought in (--sure when there is work in it)
#   python tools/change_app.py list             the copies there are, and what waits
# Nothing is pushed to GitHub unless the owner says so.
import os, re, sys, json, stat, time, shutil, tempfile, subprocess, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "engine")); import places, safe
import start as ST
MAIN = places.MAIN; TRY = os.path.join(places._all, "Trying out"); git = ST.git
class No(Exception): pass
def must(*a, at=MAIN):
    r = git(*a, at=at)
    if r.returncode: raise No(f"git {' '.join(a)}: {(r.stderr or r.stdout).strip()[-900:]}")
    return r.stdout.strip()
def name_of(n):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", n or "") or n.endswith("-data"): raise No("a name of small letters, numbers and - please")
    return n
def tip(): return ST.READY if ST.ready(MAIN) else "main"
def gone(d):
    def again(f, p, _): os.chmod(p, stat.S_IWRITE); f(p)
    for _ in range(12):
        if not os.path.exists(d): return
        try: shutil.rmtree(d, onexc=again)
        except OSError: time.sleep(0.5)
    if os.path.exists(d): print(f"could not be removed whole: {d}")
def opens(d):
    """does this copy start and answer? It is asked in a folder of its own, without a window -> "" or what it said"""
    T = tempfile.mkdtemp(prefix="change_app_"); note = os.path.join(T, "state", "app.json"); os.makedirs(os.path.dirname(note)); log = open(os.path.join(T, "said.txt"), "w+", encoding="utf-8", errors="replace")
    p = subprocess.Popen([sys.executable, os.path.join(d, "engine", "app.py"), "--no-open", "--port", "8960"], cwd=T, env={**os.environ, "APP_NOTE": note, "WORKSPACE": os.path.join(T, "workspace"), "HEAVY_LOCK": os.path.join(T, "heavy.lock"), "PYTHONPYCACHEPREFIX": os.path.join(T, "python"), "PHONE_BIND": "127.0.0.1", "PYTHONIOENCODING": "utf-8"}, stdin=subprocess.DEVNULL, stdout=log, stderr=log, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); why = "it did not answer in a minute"
    try:
        for _ in range(240):
            time.sleep(0.25)
            if p.poll() is not None: why = "it ended at once"; break
            try:
                k = json.load(open(note, encoding="utf-8")); ask = lambda w: urllib.request.urlopen(urllib.request.Request(f"{k['address']}/{w}", headers={"X-Key": k["key"]}), timeout=20).read()
                json.loads(ask("flow/skills")); json.loads(ask("folder"))
                if b"<title>" in ask("") and ask("app.js"): why = ""; break
            except (OSError, ValueError, KeyError): pass
    finally: p.kill(); p.wait(); log.seek(0); said = log.read()[-1500:]; log.close(); shutil.rmtree(T, ignore_errors=True)
    return why and f"{why}\n{said}"
def new(n):
    d = os.path.join(TRY, name_of(n))
    if os.path.exists(d): raise No(f"there is a copy of this name already: {d}")
    os.makedirs(TRY, exist_ok=True); must("worktree", "add", "-q", "-b", f"change/{n}", d, tip()); return f"{d}\nWork, check and commit there; its data lies in \"{d} data\". Then: python tools/change_app.py finish {n}"
def finish(n):
    if os.path.normcase(os.path.realpath(os.path.dirname(HERE))) != os.path.normcase(os.path.realpath(MAIN)): sys.exit(subprocess.run([sys.executable, os.path.join(MAIN, "tools", "change_app.py"), "finish", n], cwd=MAIN).returncode)      # called inside a copy: the app's own one does it, it looks at the app's own lock
    d = os.path.join(TRY, name_of(n)); b = f"change/{n}"
    if not os.path.isdir(d): raise No(f"there is no copy {d}")
    loose = must("status", "--porcelain", at=d)
    if loose: raise No("not committed yet:\n" + loose[:900])
    if (h := safe.Lock(os.path.join(d + " data", "Memory", "app.lock")).holder()) and h.get("pid"): raise No(f"the app of this copy is still open: process {h['pid']}")
    t = tip(); behind = must("rev-list", "--count", f"{b}..{t}") != "0"
    if behind and git("rebase", t, at=d).returncode: git("rebase", "--abort", at=d); raise No(f"the app went on meanwhile and both changed the same lines. In the copy: git rebase {t}, put it right, check, then finish again")
    why = opens(d)
    if why: raise No(f"this copy does not start, so nothing was brought in: {why}")
    must("branch", "-f", ST.READY, b); lock = ST.held()
    try: said = "The app is open. The change waits and comes in the next time it is opened." if not lock else ("could not come in: " + why) if (why := ST.bring(MAIN)) else "The change is in the app."
    finally: lock and lock.free()
    if said.startswith("could"): raise No(f"it {said}\nIt waits (the branch {ST.READY}); the copy stays.")
    kept = away(n); return said + kept + (" It was laid on a newer state of the app." if behind else "")
def away(n, all_=False):
    """the copy goes, and its data. Projects that were made in it stay until somebody looked at them -> a line about that"""
    d = os.path.join(TRY, n); git("worktree", "remove", "--force", d); gone(d); P = os.path.join(d + " data", "Workspace", "Projects"); L = os.listdir(P) if os.path.isdir(P) else []; git("worktree", "prune"); git("branch", "-D", f"change/{n}")
    if L and not all_: return f"\nProjects were made in this copy ({', '.join(L[:5])}). They stay in \"{d} data\": delete the folder, or keep what is worth it in Old things."
    gone(d + " data"); return ""
def drop(n, sure):
    d = os.path.join(TRY, name_of(n))
    if not os.path.isdir(d): raise No(f"there is no copy {d}")
    if not sure and (git("status", "--porcelain", at=d).stdout.strip() or git("rev-list", "--count", f"{tip()}..change/{n}").stdout.strip() not in ("", "0")): raise No("there is work in it that is not in the app. --sure throws it away")
    return "The copy is gone." + away(n, sure)
def names(): return sorted(x for x in (os.listdir(TRY) if os.path.isdir(TRY) else []) if os.path.exists(os.path.join(TRY, x, ".git")))
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--sure"]
    try: print({"new": new, "finish": finish, "drop": lambda n: drop(n, "--sure" in sys.argv)}[a[0]](a[1]) if len(a) == 2 and a[0] in ("new", "finish", "drop") else "\n".join([f"copy: {os.path.join(TRY, x)}" for x in names()] + [f"waits until the app is opened again: {git('log', '-1', '--format=%h %s', ST.READY, at=MAIN).stdout.strip()}"] * bool(ST.ready(MAIN))) or "No copy, and nothing waits.")
    except No as e: print(e); sys.exit(1)
