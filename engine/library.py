# The videos outside the editor: the list for the start page, their covers, rename, copy, the recycle bin, and the settings.
# Pure functions: the server calls them. Names from the page are checked before anything is touched.
import os, re, json, shutil, subprocess, ctypes, places
from ctypes import wintypes

NAME = re.compile(r"^projects/[\w\- .()]+\Z")
LEFT_OUT = {"cache", "history", "marks", "chat.json", "video.mp4", places.FINISHED}          # what a copy does not take along


def folder(app, name):
    """the folder of a video by its name from the page, or ValueError"""
    if not isinstance(name, str) or not NAME.match(name) or name.endswith((".", " ")) or "/.." in name: raise ValueError(f"not a video: {name!r}")
    d = places.video(name.split("/")[1])
    if not d or not os.path.isfile(os.path.join(d, "project.json")): raise ValueError(f"not a video: {name!r}")
    return os.path.realpath(d)


def read(path):
    with open(path, encoding="utf-8") as f: return json.load(f)


def save(path, d, project=False):
    if project:
        try: from edit import write_project; return write_project(path, d)
        except ImportError: pass
    tmp = path + ".new"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False, indent=1); f.write("\n")
    os.replace(tmp, path)


def size(d):
    n = 0
    for top, dirs, files in os.walk(d):
        if top == d: dirs[:] = [x for x in dirs if x != "cache"]
        for f in files:
            try: n += os.path.getsize(os.path.join(top, f))
            except OSError: pass
    return n


def length(d, p):
    """seconds, cheaply: what the server noted with the cover, else a plain number as the end, else None"""
    try:
        n = read(os.path.join(places.cache(d), "cover.json")).get("length")
        if isinstance(n, (int, float)): return round(n, 2)
    except (OSError, ValueError): pass
    e = p.get("end"); return round(e, 2) if isinstance(e, (int, float)) and not isinstance(e, bool) and e > 1 else None


def projects(app):
    out = []
    for d in places.videos():
        n = os.path.basename(d); f = os.path.join(d, "project.json")
        try:
            if not NAME.match(f"projects/{n}"): continue
            st = os.stat(f); p = read(f); c = p.get("canvas", {})
            out.append({"name": f"projects/{n}", "path": f, "title": str(p["title"]), "at": st.st_mtime, "made": os.stat(d).st_ctime, "length": length(d, p),
                        "width": c.get("width"), "height": c.get("height"), "size": size(d), "example": False})
        except (OSError, ValueError, KeyError, TypeError, AttributeError): continue
    return sorted(out, key=lambda v: v["at"], reverse=True)


def keep_cover(project_dir, jpeg, length=None):
    """the server calls this when the preview changed: the start page shows this picture"""
    c = places.cache(project_dir); os.makedirs(c, exist_ok=True)
    with open(os.path.join(c, "cover.jpg.new"), "wb") as f: f.write(jpeg)
    os.replace(os.path.join(c, "cover.jpg.new"), os.path.join(c, "cover.jpg"))
    if length is not None: save(os.path.join(c, "cover.json"), {"length": length})


def cover(app, name):
    d = folder(app, name); c = os.path.join(places.cache(d), "cover.jpg"); v = os.path.join(d, "video.mp4")
    if not os.path.isfile(c):                                            # the picture the phone door made of it (engine/phone_app.py, Posters)
        try: p = os.path.join(places.cache(d), "phone", os.path.basename(str(read(os.path.join(places.cache(d), "phone", "poster.json"))["file"]))); c = p if os.path.isfile(p) else c
        except (OSError, ValueError, KeyError, TypeError): pass
    if not os.path.isfile(c) and os.path.isfile(v):
        os.makedirs(os.path.dirname(c), exist_ok=True)
        try: subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", "1", "-i", v, "-frames:v", "1", "-vf", "scale=-2:'min(480,ih)'", "-q:v", "4", c], timeout=20,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except (OSError, subprocess.SubprocessError): return None
    try:
        with open(c, "rb") as f: return f.read() or None
    except OSError: return None


def rename(app, name, title):
    title = " ".join(str(title).split())[:80]
    if not title: raise ValueError("the title is empty")
    f = os.path.join(folder(app, name), "project.json")
    try:                                                                  # through the engine: it can be undone like any change
        from edit import Edit
        ok, a = Edit(f).run([{"do": "set", "items": "video", "title": title}], "you")
        if ok: return title
    except Exception: pass
    p = read(f); p["title"] = title; save(f, p, True); return title


def copy(app, name):
    """a new project beside it: same pictures and sounds, no chat, no history, no finished file. -> its name"""
    old = folder(app, name); p = read(os.path.join(old, "project.json")); first = re.sub(r" \(copy(?: \d+)?\)$", "", p["title"])[:68]; there = {v["title"] for v in projects(app)}; title, k = f"{first} (copy)", 2
    while title in there: title = f"{first} (copy {k})"; k += 1
    base = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")[:40] or "video"; n, k = base, 2
    home = os.path.dirname(old)                                         # in the same project
    while places.video(n) or os.path.exists(os.path.join(home, n)): n = f"{base}_{k}"; k += 1
    new = os.path.join(home, n); os.makedirs(home, exist_ok=True)
    shutil.copytree(old, new, ignore=lambda d, names: [x for x in names if os.path.samefile(d, old) and x in LEFT_OUT])
    o = os.path.normcase(os.path.realpath(old))
    for k2, v in (p.get("folders") or {}).items():                   # media inside the old folder: the copy's own; inside its cache (not copied): still the old one
        full = os.path.realpath(v if os.path.isabs(v) else os.path.join(old, v) if os.path.exists(os.path.join(old, v)) else places.at(v) if not os.path.isabs(v) and v.replace("\\", "/").startswith("projects/") else os.path.join(app, v)); rel = os.path.relpath(os.path.normcase(full), o) if os.path.splitdrive(full)[0].lower() == os.path.splitdrive(o)[0].lower() else ".."
        if rel.startswith(".."): p["folders"][k2] = v if os.path.isabs(v) else full.replace("\\", "/")
        elif rel.split(os.sep)[0] in LEFT_OUT: p["folders"][k2] = full.replace("\\", "/")
        else: p["folders"][k2] = os.path.join(new, os.path.relpath(full, os.path.realpath(old))).replace("\\", "/").rstrip("/.") or new.replace("\\", "/")
    p["title"] = title; save(os.path.join(new, "project.json"), p, True)
    for f in ("cover.jpg", "cover.json"):                                # it looks the same until it is changed
        if os.path.exists(os.path.join(places.cache(old), f)): os.makedirs(places.cache(new), exist_ok=True); shutil.copyfile(os.path.join(places.cache(old), f), os.path.join(places.cache(new), f))
    return f"projects/{n}"


class SHFILEOPSTRUCTW(ctypes.Structure):
    _fields_ = [("hwnd", wintypes.HWND), ("wFunc", wintypes.UINT), ("pFrom", wintypes.LPCWSTR), ("pTo", wintypes.LPCWSTR), ("fFlags", ctypes.c_ushort),
                ("fAnyOperationsAborted", wintypes.BOOL), ("hNameMappings", ctypes.c_void_p), ("lpszProgressTitle", wintypes.LPCWSTR)]


def bin(app, name):
    """into the Windows recycle bin, so it can be put back. Only own videos, never the examples"""
    if not str(name).startswith("projects/"): return False
    try: d = folder(app, name)
    except ValueError: return False
    op = SHFILEOPSTRUCTW(None, 3, d + "\0\0", None, 0x0040 | 0x0010 | 0x0004 | 0x0400, False, None, None)   # FO_DELETE; ALLOWUNDO, NOCONFIRMATION, SILENT, NOERRORUI
    r = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op)); return r == 0 and not op.fAnyOperationsAborted and not os.path.exists(d)


class Settings:
    ACCENTS = ["clay", "blue", "green", "violet", "rose"]
    RULES = {"theme": ("dark", ["system", "dark", "light"]), "accent": ("clay", ACCENTS), "text": ("normal", ["small", "normal", "large"]),
             "small": (True, bool), "resume": (True, bool), "awake": (True, bool), "tell": (False, bool), "guard": (0, [0, 15, 30, 50]), "phone": (False, bool), "voice_key_file": ("", str), "lead_model": ("sonnet", ["sonnet", "opus"]), "agent_model": ("opus", ["opus", "sonnet", "haiku"]), "user_name": ("", "name"), "phone_days": (30, [7, 30, 90, 365]),
             "materials_mb": (0, "number")}                                     # how much the materials of a project may take when nothing is said for it (project_files.py); 0 = no limit

    def __init__(self, file):
        self.file = file; self.d = {k: v[0] for k, v in self.RULES.items()}
        try: self.change(read(file), keep=False)
        except (OSError, ValueError, AttributeError): pass

    def change(self, new, keep=True):
        """only known keys with good values are taken. -> what changed"""
        did = {}
        for k, v in dict(new).items():
            if k not in self.RULES: continue
            ok = self.RULES[k][1]
            if (isinstance(ok, list) and v in ok) or (ok is bool and isinstance(v, bool)) or (ok is str and isinstance(v, str) and len(v) < 1000 and (not v or os.path.isabs(v))) or (ok == "number" and isinstance(v, (int, float)) and not isinstance(v, bool) and (v == 0 or 1 <= v <= 1_000_000)) or (ok == "name" and isinstance(v, str) and len(v) <= 60 and (not v or v.isprintable())):
                if self.d[k] != v: self.d[k] = v; did[k] = v
        if did and keep: os.makedirs(os.path.dirname(os.path.abspath(self.file)), exist_ok=True); save(self.file, self.d)
        return did
