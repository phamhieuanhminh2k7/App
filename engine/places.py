# Where the app keeps what is the owner's: his videos, his skills, the diary, the app's own state. Everybody asks here, nobody builds the path.
# A TEST COPY of the app (APP_NOTE is set) never sees or touches the real ones: what is not named for it lies beside its own note.
#   PROJECTS_HOME, SKILLS_HOME, LOGS_HOME: a folder of their own, for a copy or for the app itself.
import os
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); COPY = bool(os.environ.get("APP_NOTE"))
NOTE = os.path.abspath(os.environ["APP_NOTE"]) if COPY else os.path.join(APP, "cache", "app.json")
STATE = os.path.dirname(NOTE)                                                  # the real app's is cache/
_own = lambda key, name: os.path.abspath(os.environ[key]) if os.environ.get(key) else os.path.join(STATE if COPY else APP, name)
PROJECTS, SKILLS, LOGS = _own("PROJECTS_HOME", "projects"), _own("SKILLS_HOME", "skills"), _own("LOGS_HOME", "logs")

def at(name):
    """the full path of a name inside the app: "projects/x/..." lies in PROJECTS, anything else in the app's folder; a full path stays as it is"""
    p = str(name).replace("\\", "/")
    if os.path.isabs(p): return os.path.abspath(name)
    return os.path.join(PROJECTS, *p.split("/")[1:]) if p.split("/")[0] == "projects" else os.path.join(APP, name)

def top(app, kind):
    """library.py works on any app folder; only this app's own videos can lie elsewhere"""
    return PROJECTS if kind == "projects" and os.path.normcase(os.path.abspath(app)) == os.path.normcase(APP) else os.path.join(app, kind)

def name(path):
    """the other way round: "projects/x" for a folder in PROJECTS, "example/x" for one in the app's folder, else the full path"""
    path = os.path.abspath(path)
    for base, first in ((PROJECTS, "projects/"), (APP, "")):
        try: r = os.path.relpath(path, base)
        except ValueError: continue                                            # another drive
        if r != "." and not r.startswith(".."): return (first + r).replace("\\", "/")
    return path

def product_name():
    """the product's name stands in one place: the <title> of preview/index.html (the pages read it there too, preview/name.ts)"""
    import re, html
    try:
        with open(os.path.join(APP, "preview", "index.html"), encoding="utf-8") as f: m = re.search(r"<title>([^<]+)</title>", f.read(4000)); return html.unescape(m[1]).strip() if m else ""
    except OSError: return ""
