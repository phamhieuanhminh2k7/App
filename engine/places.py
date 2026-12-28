# Where everything lies. Everybody asks here, nobody builds these paths by hand. Three places, kept apart:
#   APP    the app itself: engine, pages, tools. It is only read.
#   STATE  the app's own memory: settings, talks, logs, caches, locks, the key.
#   SPACE  his workspace, everything of his:
#            Projects\<Project>\  workflow.flow (the agents and their texts), Code\, Materials\, Shelf\ (what its videos built for the next ones)
#            Projects\<Project>\Videos\<video>\  Given\ (from him), Made\ (what the agents make), Finished\, and the video's own files
#            Materials\  his own, for every project      Footage\<name>\  one folder for each footage (footage.py)
#            Trash\      What is here.md, the list to find things by (workspace.py)
# The copy he uses has them side by side in ONE folder (HOME, D:\Video app), which is all he has to copy to a new PC:
#     Open the app.cmd   App\versions\<version>\   Memory\   Workspace\   References\ (other people's finished videos: the app never writes there)
# Where the app is built (it has a .git) they lie beside it: D:\App, D:\App memory, D:\App test workspace. So the two never touch each other.
# A TEST COPY (APP_NOTE is set) has its memory beside its note, and its workspace there too as long as none is chosen (WORKSPACE names one).
# A video is called "projects/<its folder's name>" everywhere (pages, phone, tools): the name says nothing about its project, video() finds it.
import os, sys, json, hashlib
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); COPY = bool(os.environ.get("APP_NOTE"))
BUILDING = not COPY and os.path.exists(os.path.join(APP, ".git"))
def home_of(app):
    """the one folder a version of the app lies in, "" when it lies in none (as where the app is built)"""
    v = os.path.dirname(app); a = os.path.dirname(v); return os.path.dirname(a) if (os.path.basename(a).lower(), os.path.basename(v).lower()) == ("app", "versions") else ""
HOME = home_of(APP); USED = HOME or os.path.abspath(os.environ.get("VIDEO_APP") or os.path.join(os.path.splitdrive(APP)[0] + os.sep, "Video app"))      # USED: the folder of the copy he uses, asked from where the app is built
MEMORY = os.path.join(HOME, "Memory") if HOME else APP + " memory"
SHARED = os.path.join(USED if os.path.isdir(os.path.join(USED, "Memory")) else MEMORY, *(["Memory"] if os.path.isdir(os.path.join(USED, "Memory")) else []), "shared")      # for both: the one line for heavy work of this PC, and the key
NOTE = os.path.abspath(os.environ["APP_NOTE"]) if COPY else os.path.join(MEMORY, "app.json")
STATE = os.path.dirname(NOTE)
CLOSED = (APP, STATE, MEMORY, SHARED, *((os.path.join(HOME, x) for x in ("App", "References")) if HOME else ()))      # none of these can be his workspace, nor a folder in or around one
LOGS = os.path.abspath(os.environ["LOGS_HOME"]) if os.environ.get("LOGS_HOME") else os.path.join(STATE, "logs")
sys.pycache_prefix = os.environ.setdefault("PYTHONPYCACHEPREFIX", os.path.join(MEMORY, "python"))      # Python would write its cache into the app's folder

WORKFLOW, CODE, FIXED, SHELF, VIDEOS = "workflow.flow", "Code", "Materials", "Shelf", "Videos"      # inside a project
GIVEN, MADE, FINISHED = "Given", "Made", "Finished"                            # inside a video
LOOSE = "Without a project"                                                    # the folder of videos that belong to none
_same = lambda p: os.path.normcase(os.path.abspath(p))

# ---------- the workspace ----------
_chosen, _read = [""], [None, ""]
def choose(folder): _chosen[0] = os.path.abspath(folder) if folder else ""; _seen.clear()
def noted():
    """the workspace this copy of the app was told, "" when none"""
    try:
        mark = os.stat(NOTE).st_mtime_ns
        if _read[0] != mark:
            with open(NOTE, encoding="utf-8") as f: _read[1] = json.load(f).get("work") or ""
            _read[0] = mark
    except (OSError, ValueError, AttributeError): return ""
    return _read[1]
def proposed():
    """the workspace that is taken without a question: the one in the one folder, or where the app is built the test workspace"""
    return "" if COPY else os.path.join(HOME, "Workspace") if HOME else APP + " test workspace" if BUILDING else ""
def space(): return os.path.abspath(os.environ.get("WORKSPACE") or _chosen[0] or noted() or proposed() or os.path.join(STATE, "workspace"))
_tops = {"SPACE": (), "PROJECTS": ("Projects",), "FOOTAGE": ("Footage",), "MATERIALS": ("Materials",), "TRASH": ("Trash",)}
def __getattr__(n):
    """places.PROJECTS and the others are asked anew each time: he may choose another workspace while the app is open"""
    if n in _tops: return os.path.join(space(), *_tops[n])
    raise AttributeError(n)

# ---------- projects and videos ----------
def _dirs(d):
    try: return sorted(x.name for x in os.scandir(d) if x.is_dir() and not x.name.startswith("."))
    except OSError: return []
def projects(): return _dirs(os.path.join(space(), "Projects"))
def project(name, *more): return os.path.join(space(), "Projects", str(name), *more)
def is_video(d): return os.path.isfile(os.path.join(d, "project.json")) or os.path.isfile(os.path.join(d, "flow.json"))
def videos(of=None):
    """the folders of all videos, or of one project's"""
    return [d for p in ([of] if of else projects()) for n in _dirs(project(p, VIDEOS)) if is_video(d := project(p, VIDEOS, n))]
_seen = {}
def video(i):
    """the folder of a video by its name, "" when there is none"""
    k = str(i).lower(); d = _seen.get(k)
    if d and is_video(d) and _same(d).startswith(_same(space()) + os.sep): return d
    _seen.clear()
    for d in videos(): _seen.setdefault(os.path.basename(d).lower(), d)
    return _seen.get(k, "")
def new_video(i, of=""): return project(of or LOOSE, VIDEOS, i)
def project_of(d):
    """the project a video's folder lies in; "" when it lies in none"""
    a = os.path.dirname(os.path.abspath(d)); p = os.path.dirname(a)
    return os.path.basename(p) if os.path.basename(a).lower() == VIDEOS.lower() and _same(os.path.dirname(p)) == _same(os.path.join(space(), "Projects")) and os.path.basename(p) != LOOSE else ""
def cache(d):
    """what is only kept to be quick (pictures of the recording, the preview, covers) lies in the app's memory, not beside the video"""
    d = os.path.abspath(d); s = space()
    if not _same(d).startswith(_same(s) + os.sep): return os.path.join(d, "cache")
    return os.path.join(STATE, "videos", hashlib.sha1(_same(s).encode()).hexdigest()[:6], os.path.basename(d))

# ---------- names of files ----------
def at(name):
    """the full path of a name: "projects/<video>/..." a video wherever it lies, "workspace/..." in the workspace, anything else in the app's folder; a full path stays as it is"""
    p = str(name).replace("\\", "/")
    if os.path.isabs(p): return os.path.abspath(name)
    first, _, rest = p.partition("/")
    if first == "projects": i, _, rest = rest.partition("/"); d = video(i) or new_video(i or "_"); return os.path.join(d, *rest.split("/")) if rest else d
    return os.path.join(space(), *rest.split("/")) if first == "workspace" else os.path.join(APP, name)
def name(path):
    """the other way round"""
    path = os.path.abspath(path); s = space()
    try: r = os.path.relpath(path, os.path.join(s, "Projects")).split(os.sep)
    except ValueError: r = [".."]                                              # another drive
    if len(r) >= 3 and r[0] != ".." and r[1].lower() == VIDEOS.lower(): return "/".join(["projects", *r[2:]])
    for base, first in ((s, "workspace/"), (APP, "")):
        try: r = os.path.relpath(path, base)
        except ValueError: continue
        if r != "." and not r.startswith(".."): return (first + r).replace("\\", "/")
    return path

def product_name():
    """the product's name stands in one place: the <title> of preview/index.html (the pages read it there too, preview/name.ts)"""
    import re, html
    try:
        with open(os.path.join(APP, "preview", "index.html"), encoding="utf-8") as f: m = re.search(r"<title>([^<]+)</title>", f.read(4000)); return html.unescape(m[1]).strip() if m else ""
    except OSError: return ""
