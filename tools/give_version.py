# Gives the owner a new version of the app HE uses. That one is a copy: chats change this folder, never the copy, so nothing moves under him.
#   python tools/give_version.py            what is committed here now becomes the version that opens next time
#   python tools/give_version.py --back     the version before opens next time
#   python tools/give_version.py --list     which versions lie there, which one opens
# Everything of his lies in ONE folder, D:\Video app: Open the app.cmd opens the version App\current.txt names; App\versions\<date n>\ holds only what the app needs (the newest KEEP
# stay, all are in git); Memory\, Workspace\ and References\ beside it are made when they are not there and never touched by this (engine/places.py).
import os, re, sys, io, json, time, shutil, tarfile, tempfile, subprocess, urllib.request
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(APP, "engine")); import places
HOME = places.USED; LIES = os.path.join(HOME, "App"); KEEP = 5
PARTS = ["engine", "preview", "phone", "relay", "resources", "crew", "format", "tools", ".claude/skills/video-editor", ".claude/skills/workflow"]
# the tools of the older kinds of video still take their code from research/ (for the builders/notes/APP STILL READS FROM RESEARCH.md); these folders and nothing else of it
FOLDERS = ["night of roles/tools for the speaker", "night of roles/design to film/floor", "night of roles/objects", "kinds by skill/data story/kit", "kinds by skill/animation 2d/kit", "kinds by skill/words as a part/tool", "kinds by skill/words on screen/tool", "kinds by skill/words on screen/voice",
           "kinds by skill/map story/tool", "kinds by skill/screen tutorial/tool", "raw to short/kit", "raw to short/explains/tool", "raw to short/fault/tool", "raw to short/watch/tool"]
CODE = ["night of roles/in the app", "night of roles/words B layers", "minecraft film/remake", "minecraft film/tests/sets"]      # only their code
LEAVE = re.compile(r"^(tools/(test_|things for the checks/|stress_|give_version)|phone/\w+/(shots|sheet|live_sheet)|.*\.md$)", re.I); STAY = re.compile(r"^(engine|crew|format|resources|\.claude)/")
OPEN = '@echo off\r\nrem Double-click: opens the video app. Which version it opens stands in App\\current.txt.\r\nset "V="\r\nset /p V=<"%~dp0App\\current.txt"\r\nstart "" pythonw "%~dp0App\\versions\\%V%\\engine\\app.py" %1\r\n'
def git(*a): return subprocess.run(["git", *a], cwd=APP, capture_output=True, check=True).stdout
def versions():
    d = os.path.join(LIES, "versions"); order = lambda n: (n[:10], int((re.findall(r"^\S+ (\d+)$", n) or [0])[0]))
    return sorted((n for n in os.listdir(d) if re.fullmatch(r"\d{4}-\d\d-\d\d \d+", n) and os.path.isfile(os.path.join(d, n, "version.txt"))), key=order) if os.path.isdir(d) else []
def current():
    try: return open(os.path.join(LIES, "current.txt"), encoding="ascii").read().strip()
    except OSError: return ""
def turn(n):
    t = os.path.join(LIES, "current.txt.new"); open(t, "w", encoding="ascii", newline="").write(n + "\r\n"); os.replace(t, os.path.join(LIES, "current.txt"))
def fits(n):
    """a version from before 28 December, afternoon, looks for its memory in another place: it is kept, but not opened any more"""
    try: return "def home_of(" in open(os.path.join(LIES, "versions", n, "engine", "places.py"), encoding="utf-8").read()
    except OSError: return False
def opens(d):
    """does this copy start and answer? It is asked in a folder of its own, without a window -> "" or what it said"""
    T = tempfile.mkdtemp(prefix="give_version_"); note = os.path.join(T, "state", "app.json"); os.makedirs(os.path.dirname(note)); log = open(os.path.join(T, "said.txt"), "w+", encoding="utf-8", errors="replace")
    p = subprocess.Popen([sys.executable, os.path.join(d, "engine", "app.py"), "--no-open", "--port", "8960"], cwd=T, env={**os.environ, "APP_NOTE": note, "WORKSPACE": os.path.join(T, "workspace"), "HEAVY_LOCK": os.path.join(T, "heavy.lock"), "PYTHONPYCACHEPREFIX": os.path.join(T, "python"), "PHONE_BIND": "127.0.0.1", "PYTHONIOENCODING": "utf-8"}, stdin=subprocess.DEVNULL, stdout=log, stderr=log, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); why = "it did not answer in a minute"
    try:
        for _ in range(240):
            time.sleep(0.25)
            if p.poll() is not None: why = "it ended at once"; break
            try:
                k = json.load(open(note, encoding="utf-8")); ask = lambda w: urllib.request.urlopen(urllib.request.Request(f"{k['address']}/{w}", headers={"X-Key": k["key"]}), timeout=20).read()
                json.loads(ask("flow/skills")); json.loads(ask("folder"))
                if b"<title>" in ask(""): why = ""; break
            except (OSError, ValueError, KeyError): pass
    finally: p.kill(); p.wait(); log.seek(0); said = log.read()[-1500:]; log.close(); shutil.rmtree(T, ignore_errors=True)
    return why and f"{why}\n{said}"
def give():
    parts = PARTS + ["research/" + f for f in FOLDERS]; code = ["research/" + f for f in CODE]
    loose = git("status", "--porcelain", "-uall", "--", *PARTS, *(f"research/{f}" for f in FOLDERS + CODE)).decode("utf-8", "replace").strip()
    if loose: return "Not committed yet, so it would not be in the version:\n" + "\n".join(loose.splitlines()[:20])
    day = time.strftime("%Y-%m-%d"); n = 1 + max([int(v.split()[1]) for v in versions() if v.startswith(day)] or [0]); name = f"{day} {n}"; top = os.path.join(LIES, "versions"); d, new = os.path.join(top, name), os.path.join(top, name + " (coming)"); shutil.rmtree(new, ignore_errors=True); os.makedirs(new)
    had = set(git("ls-tree", "-r", "--name-only", "-z", "HEAD").decode().split("\0")); there = lambda p: p in had or any(x.startswith(p + "/") for x in had)
    with tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", "HEAD", "--", *[p for p in parts + code if there(p)]))) as t:
        for m in t.getmembers():
            if not m.isfile() or LEAVE.match(m.name) and not STAY.match(m.name) or any(m.name.startswith(c + "/") for c in code) and not m.name.lower().endswith((".py", ".js", ".mjs", ".json", ".html", ".css")): continue
            t.extract(m, new, filter="data")
    what = git("log", "-1", "--format=%h %cs %s").decode("utf-8", "replace").strip(); open(os.path.join(new, "version.txt"), "w", encoding="utf-8").write(f"{name}\n{what}\n")
    before = {f: os.path.getmtime(os.path.join(a, f)) for a, _, F in os.walk(new) for f in F}; why = opens(new)
    if why: return f"The new version does not start, so the old one stays. It lies in {new}\n{why}"
    after = {f for _, _, F in os.walk(new) for f in F}
    if after - set(before): return f"The new version wrote into its own folder ({', '.join(sorted(after - set(before))[:5])}), so the old one stays."
    os.rename(new, d); [os.makedirs(os.path.join(HOME, x), exist_ok=True) for x in ("Memory", "Workspace", "References")]; f = os.path.join(HOME, "Open the app.cmd"); open(f, "w", encoding="ascii", newline="").write(OPEN); turn(name)
    for v in versions()[:-KEEP]: shutil.rmtree(os.path.join(top, v), ignore_errors=True)
    return f"Version {name} opens next time ({what.split()[0]}). An open window goes on with the old one until it is closed."
if __name__ == "__main__":
    a = sys.argv[1:]; V = versions()
    if "--list" in a: print("\n".join(("-> " if v == current() else "   ") + v + "  " + open(os.path.join(LIES, "versions", v, "version.txt"), encoding="utf-8").read().splitlines()[1] for v in V) or "no version yet")
    elif "--back" in a:
        V = [v for v in V if fits(v)]; i = V.index(current()) if current() in V else 0
        if i: turn(V[i - 1])
        print(f"Version {V[i - 1]} opens next time." if i else "There is no version before.")
    else: s = give(); print(s); sys.exit(0 if s.startswith("Version") else 1)
