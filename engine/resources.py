# Resources: the files a video is made of that the app did not draw. Two kinds:
#   per video  - the footage and what belongs to one video, in the video's own folder: <video>/resources/
#   per skill  - the style's own: sound effects, music, meme and reaction pictures or clips, a watermark:
#                Projects/<Name>/Materials/ beside the workflow. The skill file's `material` list points into it.
# Each folder has index.json: {"items": [{id, kind, tags, for, source{site,url,page,title,author}, licence, size, length,
#   loudness, peak, attack_ms, description, listened, file, added, scope}]}.
# A skill has an ALLOWANCE, set before it is built: storage in MB, a source option, credits per video. Every download and
# every paid call is checked against it BEFORE it happens (allow) and written to the ledger (book): what, from where,
# size, credits, when, for which skill or video. Over the allowance nothing is fetched: a plain question goes into the
# skill's waiting list instead (ask_owner).
import os, sys, json, time, re, glob, hashlib, shutil, uuid
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [HERE]
import safe, places, credits as C

GLOBAL_HOME = os.environ.get("RESOURCES_HOME") or places.STATE         # tests: a folder of their own
GLOBAL_LEDGER = os.path.join(GLOBAL_HOME, "ledger.jsonl")              # spending that belongs to no skill
KINDS = ("sound", "music", "picture", "clip", "watermark", "footage", "voice")
SOURCES = {   # the source options a skill can have, from the narrowest
    "given": "only what I give",
    "free_licence": "non-copyrighted only (free-licence libraries: public domain, CC0, CC BY)",
    "public": "free to download (anything publicly downloadable)"}
SOURCE_RANK = {"given": 0, "free_licence": 1, "public": 2}
DEFAULT_ALLOWANCE = {"storage_mb": 1000, "source": "free_licence", "credits_per_video": 500, "set": None}

def now(): return time.strftime("%Y-%m-%d %H:%M:%S")
def slug(x): return re.sub(r"[^a-z0-9_]+", "_", str(x).lower()).strip("_")[:60] or "x"

# ---------- where ----------
def skill_folder(name):
    """the fixed materials of a project, found by its name or by the short form of it"""
    return places.project(next((n for n in places.projects() if slug(n) == slug(name)), slug(name)), places.FIXED)
def video_folder(video): return os.path.join(video, "resources")
def folder_of(scope, owner): return skill_folder(owner) if scope == "skill" else video_folder(owner)
def index_file(scope, owner): return os.path.join(folder_of(scope, owner), "index.json")
def index(scope, owner): return safe.read_json(index_file(scope, owner), {"items": []}) or {"items": []}
def items(scope, owner, kind=None, tags=()):
    out = [x for x in index(scope, owner)["items"] if (not kind or x.get("kind") == kind) and all(t in (x.get("tags") or []) for t in tags)]
    for x in out: x["path"] = os.path.join(folder_of(scope, owner), x["file"])
    return out
def ledger_file(skill=None): return os.path.join(skill_folder(skill), "ledger.jsonl") if skill else GLOBAL_LEDGER
GLOBAL_ALLOWANCE = os.path.join(GLOBAL_HOME, "allowance.json")             # the app's own allowance: what the chat's tools fetch or pay with no skill
HOLD_S = 1800                                                               # a hold of a job that died stops counting after this many seconds

def _write_index(scope, owner, I):
    os.makedirs(folder_of(scope, owner), exist_ok=True); safe.write_json(index_file(scope, owner), I)
def _index_lock(scope, owner):
    os.makedirs(folder_of(scope, owner), exist_ok=True); return _locked(index_file(scope, owner), "resources index")

def folder_mb(path):
    n = 0
    for r, _, fs in os.walk(path):
        for f in fs:
            try: n += os.path.getsize(os.path.join(r, f))
            except OSError: pass
    return round(n / 1e6, 2)

# ---------- the allowance ----------
def _skill_file(name): return os.path.join(os.path.dirname(skill_folder(name)), "workflow.skill")
def allowance(name):
    """the skill's allowance: in the skill file (`allowance`), else in its resources folder (set before the file existed), else the defaults"""
    a = None
    if not name: a = safe.read_json(GLOBAL_ALLOWANCE, None)                 # no skill: the app's own allowance (defaults: free licences only)
    else:
        try:
            with open(_skill_file(name), encoding="utf-8") as f: a = json.load(f).get("allowance")
        except (OSError, ValueError, AttributeError): pass
        if not isinstance(a, dict): a = safe.read_json(os.path.join(skill_folder(name), "allowance.json"), None)
    try: return check_allowance(a if isinstance(a, dict) else {})
    except (ValueError, TypeError): return {**DEFAULT_ALLOWANCE, "broken": True}      # a broken allowance file: the narrow defaults, never wider

def check_allowance(a):
    """-> the allowance in its true shape, or ValueError in plain words"""
    a = {**DEFAULT_ALLOWANCE, **(a or {})}
    if a["source"] not in SOURCES: raise ValueError(f"the source option is one of: {', '.join(f'{k} ({v})' for k, v in SOURCES.items())}")
    for k, lo in (("storage_mb", 0), ("credits_per_video", 0)):
        if not isinstance(a[k], (int, float)) or isinstance(a[k], bool) or a[k] < lo: raise ValueError(f"{k} must be a number of at least {lo}")
    return {"storage_mb": float(a["storage_mb"]), "source": a["source"], "credits_per_video": float(a["credits_per_video"]), "set": a.get("set")}

def set_allowance(name, storage_mb=None, source=None, credits_per_video=None):
    """before a skill is built: how much storage it may use, from where it may take things, what one video may cost. Kept beside the
    resources (allowance.json) and, when the skill file exists, in the file too (engine/skills.py keeps it with the rest)."""
    old = allowance(name); old.pop("broken", None); new = check_allowance({**old, **{k: v for k, v in (("storage_mb", storage_mb), ("source", source), ("credits_per_video", credits_per_video)) if v is not None}, "set": now()})
    if not name: safe.write_json(GLOBAL_ALLOWANCE, new); return new              # the app's own (the chat's tools with no skill)
    os.makedirs(skill_folder(name), exist_ok=True); safe.write_json(os.path.join(skill_folder(name), "allowance.json"), new)
    try:
        import skills as S
        if S._has(slug(name)): S.change(slug(name), lambda d: d.__setitem__("allowance", new), why="the allowance")
    except Exception: pass
    return new

def ledger(skill=None, video=None, last=None, holds=False):
    """the ledger's lines (a broken line is skipped). holds: also the holds and their ends (the allowance's own bookkeeping)"""
    out = []
    try:
        with open(ledger_file(skill), encoding="utf-8") as f:
            for line in f:
                try: x = json.loads(line)
                except ValueError: continue
                if not isinstance(x, dict) or (not holds and ("hold" in x or "ends" in x)): continue
                if video is None or x.get("video") == video: out.append(x)
    except OSError: pass
    return out[-last:] if last else out

def used(name):
    """{storage_mb, by_video: {video: credits}}: the skill's folder on disk (no skill: nothing of its own), plus what was downloaded for
    its videos and is still there, plus the HOLDS of jobs running now (allow() holds what it lets pass until the job books or ends it)"""
    mb = folder_mb(skill_folder(name)) if name else 0.0; per = {}; L = ledger(name, holds=True)
    ended = {x["ends"] for x in L if "ends" in x}; now_t = time.time()
    for x in L:
        if "ends" in x: continue
        if "hold" in x:
            if x["hold"] in ended or now_t - float(x.get("t") or 0) > HOLD_S: continue
            mb += x.get("held_mb") or 0
            if x.get("video"): per[x["video"]] = round(per.get(x["video"], 0) + (x.get("held_credits") or 0), 2)
            continue
        if (x.get("scope") == "video" or not name) and x.get("file") and os.path.isfile(x["file"]): mb += (x.get("mb") or 0)
        if x.get("video"): per[x["video"]] = round(per.get(x["video"], 0) + (x.get("credits") or 0), 2)
    return {"storage_mb": round(mb, 2), "by_video": per}

def room(name):
    """MB the skill (or, with no skill, the app) may still take"""
    return max(0.0, allowance(name)["storage_mb"] - used(name)["storage_mb"])

class Over(Exception):
    """over the allowance: nothing was fetched or paid; `question` went into the waiting list"""
    def __init__(self, why, question=None): super().__init__(why); self.why, self.question = why, question

def allow(name, what, mb=0.0, credits_=0.0, source_class=None, video=None, ask=True):
    """checked BEFORE a download or a paid call. -> a hold id (or None when nothing is held), or raises Over (and leaves one plain
    question for the owner). mb: the size it will take (an estimate is fine), credits_: what it costs, source_class: given | free_licence | public.
    No skill (name None): the app's own allowance (cache/allowance.json; defaults: free licences only, 1000 MB, 500 credits a video).
    The check and the hold are one step under the ledger's lock, so two jobs at once cannot both pass the last megabytes or credits;
    the job ends its hold with book(..., hold=id) or end_hold(id); a job that died stops holding after HOLD_S seconds."""
    with _ledger_lock(name):
        why = _over(name, what, mb, credits_, source_class, video)
        if not why:
            if not (mb or credits_): return None
            h = hashlib.sha256(f"{time.time()} {os.getpid()} {what}".encode()).hexdigest()[:12]
            _append(ledger_file(name), {"hold": h, "t": time.time(), "when": now(), "what": what, "held_mb": round(float(mb or 0), 3), "held_credits": round(float(credits_ or 0), 3), "video": video, "pid": os.getpid()})
            return h
    q = ask_owner(name, why[1], why=why[0], kind="question") if ask and name else None
    book(name, what, refused=why[0], video=video)
    raise Over(why[0], q)

def end_hold(name, hold):
    """the job ended without spending what it held (a download that failed, a voice the service refused)"""
    if not hold: return
    with _ledger_lock(name): _append(ledger_file(name), {"ends": hold, "t": time.time()})

def _over(name, what, mb, credits_, source_class, video):
    a = allowance(name); u = used(name); why = None; name = name or "the app (no skill)"
    if source_class and SOURCE_RANK.get(source_class, 9) > SOURCE_RANK[a["source"]]:
        why = (f"'{what}' comes from a source the skill may not use: it is {SOURCES.get(source_class, source_class)}, and the skill allows {SOURCES[a['source']]}.",
               f"May {name} take things from sources that are {SOURCES.get(source_class, source_class)}? Change the source option, or give the file yourself.")
    elif mb and u["storage_mb"] + mb > a["storage_mb"]:
        why = (f"'{what}' needs {mb:.1f} MB; the skill uses {u['storage_mb']:.1f} of its {a['storage_mb']:.0f} MB.",
               f"{name} has used {u['storage_mb']:.0f} of its {a['storage_mb']:.0f} MB. Give it more room, or remove some of its resources?")
    elif credits_ and video is not None and u["by_video"].get(video, 0) + credits_ > a["credits_per_video"]:
        why = (f"'{what}' costs {C.show(credits_)}; this video has spent {C.show(u['by_video'].get(video, 0))} of its {C.show(a['credits_per_video'])}.",
               f"This video of {name} would cost more than its {C.show(a['credits_per_video'])}. Allow more credits per video?")
    return why

def book(skill, what, source="", mb=0.0, credits_=0.0, dollars=0.0, video=None, scope=None, file=None, chars=None, refused=None, hold=None, **more):
    """one line of the ledger: what, from where, size, credits, when, for which skill or video. hold: the allow() hold this spending ends"""
    x = {"when": now(), "what": what, "from": source, "mb": round(mb, 3), "credits": round(credits_ or C.credits(dollars), 3), "dollars": round(dollars, 6), "skill": skill, "video": video, "scope": scope, "file": file}
    if chars is not None: x["chars"] = chars
    if refused: x["refused"] = refused
    x.update(more); f = ledger_file(skill)
    with _ledger_lock(skill):
        _append(f, x)
        if hold: _append(f, {"ends": hold, "t": time.time()})
    return x

import threading, contextlib
_THREADS = {}; _THREADS_LOCK = threading.Lock()
@contextlib.contextmanager
def _locked(f, what):
    """a file's lock: a thread lock inside this process (the file lock knows processes, not threads), then the file lock between processes"""
    with _THREADS_LOCK: tl = _THREADS.setdefault(os.path.normcase(os.path.abspath(f)), threading.Lock())
    with tl:
        with safe.Lock(f + ".lock", what).wait(30): yield
def _ledger_lock(name): return _locked(ledger_file(name), "ledger")

def _append(f, x):
    """one whole line at the end (called under the ledger's lock): a line half-written by a killed process is closed first, so the new
    line is never glued to it"""
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "ab+") as h:
        h.seek(0, 2)
        if h.tell():
            h.seek(-1, 2)
            if h.read(1) != b"\n": h.write(b"\n")
        h.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8")); h.flush()

def ask_owner(name, question, why="", kind="question", moments=(), videos=(), **extra):
    """one plain question (kind question) or a stretch to listen to (kind listen) for the owner: kept in the skill's resources (questions.jsonl), never asked by a model"""
    q = {"id": "q" + uuid.uuid4().hex[:8], "at": now(), "kind": kind, "question": str(question)[:2000], "why": str(why)[:600], "moments": list(moments), "videos": [str(v) for v in videos], **{k: v for k, v in extra.items() if isinstance(v, (str, int, float, list))}}
    f = os.path.join(skill_folder(name), "questions.jsonl"); os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "a", encoding="utf-8") as h: h.write(json.dumps(q, ensure_ascii=False) + "\n")
    return q
def questions(name):
    try: return [json.loads(l) for l in open(os.path.join(skill_folder(name), "questions.jsonl"), encoding="utf-8") if l.strip()]
    except (OSError, ValueError): return []

# ---------- filing a file ----------
def new_id(I, kind, title):
    base = slug(f"{kind}_{title}")[:32]; have = {x["id"] for x in I["items"]}; i = 1; n = base
    while n in have: i += 1; n = f"{base}_{i}"
    return n

def file_in(scope, owner, path, kind, tags=(), for_="", source=None, licence=None, description="", facts=None, move=True, listened=None):
    """puts a checked media file into the folder and its index -> the entry"""
    if kind not in KINDS: raise ValueError(f"kind is one of {', '.join(KINDS)}")
    with _index_lock(scope, owner):                              # two writers at once: neither entry is lost
        I = index(scope, owner); src = source or {}; rid = new_id(I, kind, src.get("title") or os.path.splitext(os.path.basename(path))[0])
        ext = re.sub(r"[^.a-z0-9]", "", os.path.splitext(path)[1].lower())[:6]
        dest = os.path.join(folder_of(scope, owner), kind, rid + ext); os.makedirs(os.path.dirname(dest), exist_ok=True)
        (shutil.move if move else shutil.copy2)(path, dest)
        e = {"id": rid, "kind": kind, "tags": sorted({slug(t) for t in tags if t}), "for": for_, "source": src, "licence": licence, "size_mb": round(os.path.getsize(dest) / 1e6, 3),
             **(facts or {}), "description": description, "file": os.path.relpath(dest, folder_of(scope, owner)).replace("\\", "/"), "added": now(), "scope": scope}
        if kind in ("sound", "music"): e["listened"] = bool(listened)          # nobody but the owner can hear: false until he says so
        I["items"].append(e); _write_index(scope, owner, I)
    e = dict(e); e["path"] = dest; return e

def remove(scope, owner, rid):
    with _index_lock(scope, owner):
        I = index(scope, owner); keep = [x for x in I["items"] if x["id"] != rid]; gone = [x for x in I["items"] if x["id"] == rid]
        for x in gone:
            p = os.path.join(folder_of(scope, owner), x["file"])
            if safe.inside(p, folder_of(scope, owner)) and os.path.isfile(p): os.remove(p)
        I["items"] = keep; _write_index(scope, owner, I); return bool(gone)

def update(scope, owner, rid, **fields):
    """puts more facts on a filed entry (what a later look at it found: its feeling, where it fits ...); never its id, file, scope or kind. -> the entry or None"""
    for k in ("id", "file", "scope", "kind", "added"): fields.pop(k, None)
    with _index_lock(scope, owner):
        I = index(scope, owner); e = next((x for x in I["items"] if x["id"] == rid), None)
        if e is None: return None
        e.update(fields); _write_index(scope, owner, I); return dict(e)

def mark_listened(scope, owner, rid, note=""):
    with _index_lock(scope, owner):
        I = index(scope, owner)
        for x in I["items"]:
            if x["id"] == rid: x["listened"] = True; x["owner_note"] = note
        _write_index(scope, owner, I)

def material_refs(name):
    """the skill's material list as pointers into its resources: [{id, kind, path}] for the skill file's `material`"""
    return [{"id": x["id"], "what": x.get("for") or x.get("description", ""), "kind": x["kind"], "resource": x["file"], "tags": x.get("tags", [])} for x in index("skill", name)["items"]]

def summary(name):
    """what a page shows of a skill's resources"""
    a = allowance(name); u = used(name); L = ledger(name)
    return {"allowance": a, "source_words": SOURCES[a["source"]], "used_mb": u["storage_mb"], "items": items("skill", name),
            "ledger": L[-200:], "credits_spent": round(sum(x.get("credits") or 0 for x in L), 2), "refused": [x for x in L if x.get("refused")][-20:]}
