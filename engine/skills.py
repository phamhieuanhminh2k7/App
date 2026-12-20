# Skills: what the app has learnt about making one kind of video, as ONE file (skills/<Name>.skill, JSON) the owner chooses.
# The contract (file shape, functions, command lines, create.json) is skills/README.md. The FILE is the only truth of what a skill is;
# formats/<name>/ is a cache (runs, the creation's state, copies of the examples, judge notes) that may be deleted at any time and is
# rebuilt from the file. Every write of the file is whole or nothing and holds the skill's lock (engine/safe.py).
# A skill holds no Python: its pieces are templates of the app's edit calls with slots, expanded here by a small bounded expression
# language (see README "Templates"); every expanded call passes `gate` (no file but the ones given, no other project); finding things on
# screen is engine/find.py; the calls go through the crew runner as a plan.
import os, sys, re, json, ast, time, glob, uuid, shutil, hashlib, hmac, subprocess, copy
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(APP, "tools")]
import formats, builtins, safe
from safe import LimitReached, DiskFull
_list, _open = builtins.list, builtins.open
SKILLS = os.environ.get("SKILLS_HOME") or os.path.join(APP, "skills"); TOOLS = os.path.join(APP, "tools")
TEST = os.environ.get("SKILLS_CACHE") or os.path.join(APP, "cache", "skills")
LOCKS = os.path.join(SKILLS, ".locks"); KEYF = os.path.join(SKILLS, ".machine"); COSTS = os.path.join(SKILLS, "costs.json")
GAPS = os.path.join(TEST, "gaps.md"); KEEP_HISTORY = 30; MODELS = ("haiku", "sonnet", "opus", "fable"); MAX_FILE = 8 << 20
class SkillError(Exception): pass
class OverBudget(SkillError): pass
def now(): return time.strftime("%Y-%m-%d %H:%M")
def _slug(x): return re.sub(r"[^a-z0-9_]+", "_", str(x).lower()).strip("_")[:60] or "skill"
def _ex(n): return re.sub(r"[^a-z0-9_]", "", str(n).lower())[:20] or "x"        # an example's name, safe in a path

# ---------- the file: read, checked, written whole under the skill's lock ----------
def _file_of(name):
    f = os.path.join(SKILLS, f"{_slug(name)}.skill"); return f.replace("\\", "/") if os.path.isfile(f) else None
def _has(name): return _file_of(name) is not None
def names(): return sorted(os.path.splitext(os.path.basename(f))[0] for f in glob.glob(os.path.join(SKILLS, "*.skill")) if re.fullmatch(r"[a-z0-9_]+", os.path.splitext(os.path.basename(f))[0]))
SHAPE = {"style": dict, "needs": _list, "writer": dict, "beats": dict, "pieces": dict, "frame": dict, "jobs": _list, "checks": _list, "judge": dict, "rules": _list,
         "measured": dict, "examples": _list, "history": _list, "material": _list, "consts": dict, "timing": dict, "video": dict, "private": dict, "trial": _list,
         "open_questions": _list, "material_missing": _list, "sound": dict, "allowance": dict, "workflow": dict, "title": str, "about": str, "note": str, "state": str, "id": str, "name": str}
def _depth(x, most=64):
    st = [(x, 1)]
    while st:
        y, k = st.pop()
        if k > most: return False
        if isinstance(y, dict): st += [(v, k + 1) for v in y.values()]
        elif isinstance(y, _list): st += [(v, k + 1) for v in y]
    return True
def validate(d, where="the file"):
    """the shape of a skill, checked before anything uses it -> d, or SkillError in plain words"""
    if not isinstance(d, dict) or "skill" not in d or not isinstance(d.get("name"), str) or not d["name"].strip(): raise SkillError(f"this is not a skill file: {where}")
    if not _depth(d): raise SkillError(f"this skill file is nested too deeply to be a skill: {where}")
    for k, t in SHAPE.items():
        if d.get(k) is not None and not isinstance(d[k], t): raise SkillError(f"this skill file is damaged: '{k}' must be {'an object' if t is dict else 'a list' if t is _list else 'words'} ({where})")
    def objs(L, what):
        if any(not isinstance(x, dict) for x in L or []): raise SkillError(f"this skill file is damaged: every element of '{what}' must be an object ({where})")
    for k in ("needs", "jobs", "checks", "rules", "examples", "history", "material", "trial"): objs(d.get(k), k)
    for k, kd in (d.get("beats") or {}).items():
        if not isinstance(kd, dict) or not isinstance(kd.get("slots") or {}, dict) or any(not isinstance(v, dict) for v in (kd.get("slots") or {}).values()) or not isinstance(kd.get("pieces") or [], _list):
            raise SkillError(f"this skill file is damaged: the beat kind '{k}' must be {{what, slots: {{...}}, pieces: [...]}} ({where})")
        if kd.get("find") is not None and not isinstance(kd["find"], dict): raise SkillError(f"this skill file is damaged: the find rule of '{k}' must be an object ({where})")
    for k, p in (d.get("pieces") or {}).items():
        if not isinstance(p, dict) or not isinstance(p.get("calls") or [], _list): raise SkillError(f"this skill file is damaged: the piece '{k}' must be {{what, calls: [...]}} ({where})")
    for k in ("start", "end"):
        if not isinstance((d.get("frame") or {}).get(k) or [], _list): raise SkillError(f"this skill file is damaged: frame.{k} must be a list of calls ({where})")
    if any(not isinstance(c.get("rule"), str) for c in d.get("checks") or []): raise SkillError(f"this skill file is damaged: every check needs a rule in words ({where})")
    w = (d.get("writer") or {}).get("who")
    if w is not None and w not in MODELS: raise SkillError(f"the writer of this skill is '{w}', which is not a model of the app ({', '.join(MODELS)})")
    for j in d.get("jobs") or []:
        if j.get("who") is not None and j["who"] not in MODELS + ("code", "find"): raise SkillError(f"the job '{j.get('id')}' is done by '{j['who']}', which is not a model of the app")
    if any(x not in MODELS for x in (d.get("judge") or {}).get("by") or []): raise SkillError("a judge of this skill is not a model of the app")
    if d.get("sound"):
        import skill_sound
        bad = skill_sound.check_part(d["sound"])
        if bad: raise SkillError(f"the sound part of this skill: {bad[0]} ({where})")
    if d.get("allowance"):
        import resources
        try: resources.check_allowance(d["allowance"])
        except ValueError as e: raise SkillError(f"the allowance of this skill: {e} ({where})")
    if d.get("workflow") is not None: wf_check(d["workflow"], where)
    return d
_MEM = {}
def _read(path):
    """the file as stored (with its private part), from a small memory of the last read"""
    try: st = os.stat(path)
    except OSError: raise SkillError(f"there is no skill file {path}")
    if st.st_size > MAX_FILE: raise SkillError(f"this skill file is too large to be a skill ({st.st_size >> 20} MB; at most {MAX_FILE >> 20}): {path}")
    key = (st.st_mtime_ns, st.st_size); m = _MEM.get(path)
    if m and m[0] == key: return copy.deepcopy(m[1])
    try:
        with _open(path, encoding="utf-8") as h: raw = h.read()
        d = json.loads(raw)
    except UnicodeDecodeError: raise SkillError(f"this is not a skill file (not text): {path}")
    except (ValueError, RecursionError) as e: raise SkillError(f"this skill file is broken or cut short ({type(e).__name__}): {path}")
    validate(d, path); _MEM[path] = (key, d); return copy.deepcopy(d)
_HELD = {}
class _locked:
    """the skill's lock (re-entrant inside one process): no two writers interleave"""
    def __init__(self, name): self.name = _slug(name)
    def __enter__(self):
        if _HELD.get(self.name): _HELD[self.name][1] += 1; return self
        L = safe.Lock(os.path.join(LOCKS, f"{self.name}.lock"), f"skill {self.name}").wait(120); _HELD[self.name] = [L, 1]; return self
    def __exit__(self, *a):
        h = _HELD[self.name]; h[1] -= 1
        if not h[1]: h[0].free(); del _HELD[self.name]

# ---------- the private part: paths and the examples' own inputs, signed by this PC (a path from elsewhere is never used) ----------
def _key():
    k = safe.read_json(KEYF)
    if not k:
        os.makedirs(SKILLS, exist_ok=True); safe.write_json(KEYF, {"key": uuid.uuid4().hex + uuid.uuid4().hex, "note": "this PC's own key: it signs the paths in skill files; never share it"}); k = safe.read_json(KEYF)
    return k["key"].encode()
def _sig(*parts): return hmac.new(_key(), "|".join(str(p) for p in parts).encode("utf-8"), hashlib.sha256).hexdigest()[:24]
def _ok(sig, *parts): return isinstance(sig, str) and hmac.compare_digest(sig, _sig(*parts))
def _ex_ok(e): return _ok(e.get("sig"), "example", e.get("name"), e.get("path"), e.get("hash"))
def _m_ok(m): return _ok(m.get("sig"), "material", m.get("id"), m.get("path"))
def private(name):
    """the private part of the file: {"examples": [{name, path, seconds, items, hash, sig, beats, media, input, flagship_cost}], "material": {id: {path, sig}}}"""
    p = (_read(_file_of(name)) if _has(name) else {}).get("private") or {}
    p.setdefault("examples", []); p.setdefault("material", {}); return p
PRIVATE_NOTE = "Paths to the examples and material, and the examples' own inputs. A copy saved to share leaves this part out."

# ---------- private names: words from the examples' own inputs never ride along in instructions, samples and rules ----------
COMMON = set("""a an the and or but if then else when while of to in on at by for with from into onto over under up down out off is are was were be been
being am do does did done have has had i you he she it we they me him her us them my your his its our their this that these those there here who what
which why how all any each every some no not only just also very more most less much many one two three four five six seven eight nine ten first last
next new old big small long short good bad best better yes ok okay oh hey hi wow lol bro guys man dude please thanks sorry well so too now never always
again still yet video videos clip shot shots beat beats card cards line lines chat text caption captions meme memes sound sounds voice music pov
picture pictures frame frames game player players round end start skill style red blue green yellow orange pink purple black white brown cyan lime
maroon rose banana gray grey tan coral emergency meeting vote voted voting skip skipped impostor imposter crewmate crewmates sus kill killed body report
reported task tasks vent vented ejected dead alive where why among us youtube shorts short title hook ending""".split())
STAND = ["Alex", "Sam", "Robin", "Kim", "Jo", "Max", "Lee", "Ari", "Noa", "Pat", "Rae", "Tam"]
PATH_RX = re.compile(r"(?:\b[A-Za-z]:[\\/]|(?<![\w\\])\\\\[\w.-]+\\|/Users/|/home/)[^\s\"'<>|]*(?:(?:[ ][^\s\"'<>|]*){0,3}?[ ][^\s\"'<>|]*[\\/][^\s\"'<>|]*)*")      # a path, also with spaces in its folders
TAG = re.compile(r"^(?=.*[A-Z])(?=.*(\d|_|[a-z][A-Z]))|[A-Za-z]{3,}\d{2,}|\d{2,}[A-Za-z]{3,}")      # a player's tag: Joel2003, xX_Pro, TroLoL (not drop_turn, x300, mp4)
NAME_SLOTS = re.compile(r"^(who|name|speaker|player|by|author|user)$", re.I)
def private_words(priv):
    """the proper names and literal texts that came from the examples' own input -> {"names": [...], "texts": [...]}"""
    names_, texts = set(), set()
    for e in (priv or {}).get("examples") or []:
        B = (e.get("beats") or {}).get("beats") if isinstance(e.get("beats"), dict) else None
        for b in B if isinstance(B, _list) else []:
            if not isinstance(b, dict): continue
            for k, v in b.items():
                if k == "kind" or not isinstance(v, str) or len(v.strip()) < 3: continue
                v = v.strip(); W = v.split()
                if NAME_SLOTS.match(k) and len(W) <= 3: names_.add(v)
                elif len(W) >= 3: texts.add(v)
                else: names_.update(w for w in W if TAG.search(w) and w.lower() not in COMMON)
        t = str(e.get("input") or "")
        for q in re.findall(r"[\"“]([^\"”\n]{6,120})[\"”]", t):
            if len(q.split()) >= 3: texts.add(q.strip())
        for sent in re.split(r"(?<=[.!?:])\s+|\n+", t):
            for w in re.findall(r"[A-Za-z][\w'-]*", sent):
                if TAG.search(w) and w.lower() not in COMMON and len(w) >= 3: names_.add(w)          # a player's tag (digits, _, inner capitals); plain words stay
    return {"names": sorted(n for n in names_ if n.lower() not in COMMON), "texts": sorted(texts, key=len, reverse=True)}
SCRUB_PATHS = (("about",), ("title",), ("note",), ("learning_why",), ("style", "summary"), ("style", "from"), ("style", "findings", "*", "finding"), ("style", "findings", "*", "why"),
               ("style", "tryouts", "*", "finding"), ("writer", "text"), ("writer", "sample"), ("jobs", "*", "text"), ("jobs", "*", "what"), ("jobs", "*", "gets"),
               ("jobs", "*", "gives"), ("jobs", "*", "why"), ("jobs", "*", "verdict"), ("rules", "*", "rule"), ("rules", "*", "source"), ("history", "*", "what"),
               ("open_questions",), ("checks", "*", "what"), ("material", "*", "what"), ("material", "*", "why"), ("material", "*", "used_instead"),
               ("needs", "*", "what"), ("beats", "*", "what"), ("beats", "*", "slots", "*", "what"), ("pieces", "*", "what"), ("from",))
TEMPLATE_PATHS = ("pieces", "frame", "consts", "beats", "checks")
def scrub(d, priv):
    """replaces the examples' own names (by made-up ones), literal texts (by generic words) and paths in the skill's WORDS -> (d, report).
    Templates are never changed (the examples must still rebuild): a private word found there is only reported (`left`)"""
    W = private_words(priv); rx = []
    for k, n in enumerate(W["names"]): rx.append((n, re.compile(r"(?<![\w@])" + re.escape(n) + r"(?!\w)", re.I), STAND[k % len(STAND)] + ("" if k < len(STAND) else str(k // len(STAND) + 1))))
    for t in W["texts"]: rx.append((t, re.compile(re.escape(t), re.I), "(a line from the video)"))
    rep = {"replaced": 0, "left": []}
    def clean(x):
        if isinstance(x, str):
            y = PATH_RX.sub("(a file of yours)", x)
            for _, r, by in rx: y = r.sub(by, y)
            if y != x: rep["replaced"] += 1
            return y
        if isinstance(x, dict): return {k: clean(v) for k, v in x.items()}
        if isinstance(x, _list): return [clean(v) for v in x]
        return x
    def walk(o, P):
        if not P or o is None: return
        k, rest = P[0], P[1:]
        if k == "*": keys = range(len(o)) if isinstance(o, _list) else _list(o.keys()) if isinstance(o, dict) else []
        else: keys = [k] if isinstance(o, dict) and k in o else []
        for key in keys:
            if rest: walk(o[key], rest)
            else: o[key] = clean(o[key])
    for P in SCRUB_PATHS: walk(d, P)
    for part in TEMPLATE_PATHS:
        t = json.dumps(d.get(part), ensure_ascii=False)
        for w, r, _ in rx:
            if r.search(t): rep["left"].append(f"{part}: {'a line' if len(w.split()) >= 3 else 'a name'} from an example")         # never the word itself: this report is in a shared copy too
        if PATH_RX.search(t): rep["left"].append(f"{part}: a path")
    rep["left"] = sorted(set(rep["left"]))[:20]; rep["words"] = len(rx)
    return d, rep

# ---------- show, save, open ----------
def show(name):
    """the whole skill as in its file (without its private part; examples and material paths shown as the page reads them)"""
    f = _file_of(name)
    if not f: raise SkillError(f"there is no skill '{name}'")
    d = _read(f); p = d.pop("private", None) or {}
    d["name"] = _slug(name)
    d["examples"] = [{k: e.get(k) for k in ("name", "path", "seconds", "items", "hash")} | {"trusted": _ex_ok(e)} for e in p.get("examples") or []] if p.get("examples") else d.get("examples") or []
    for m in d.get("material") or []:
        pm = (p.get("material") or {}).get(m.get("id"))
        if pm:
            m["path"] = pm.get("path")
            if _m_ok({"id": m.get("id"), **pm}): m["have"] = bool(m["path"] and os.path.exists(m["path"])) or bool(m.get("there_in")); m.pop("trusted", None)
            else: m.update(have=bool(m.get("there_in")), trusted=False, note="given on another PC: give it again")
    if isinstance(d.get("workflow"), dict): d["workflow"]["trusted"] = wf_trusted(d["workflow"], p)
    if d.get("skill"): d.update({k: v for k, v in zip(("stage", "next", "counts"), path_parts(name, d))})
    return d
def path_parts(name, d):
    try: p = path(name, d); return p["stage"], p["next"], p["counts"]
    except Exception: return d.get("stage"), d.get("next"), d.get("counts")
def _stored(name, d, priv):
    """the dict written to the file: the view's paths go back into the private part (only signed ones are carried)"""
    d = copy.deepcopy(d)
    for k in ("stage", "next", "counts"): d.pop(k, None)
    if isinstance(d.get("workflow"), dict): d["workflow"].pop("trusted", None)
    d["examples"] = [{k: e.get(k) for k in ("name", "seconds", "items", "hash")} for e in priv.get("examples") or []] if priv.get("examples") else [{k: v for k, v in e.items() if k not in ("path", "trusted")} for e in d.get("examples") or []]
    for m in d.get("material") or []:
        for k in ("path", "trusted", "note"): m.pop(k, None)
    d = _derived(name, d)
    for k in ("stage", "next", "counts"): d.pop(k, None)
    d, rep = scrub(d, priv); d["privacy"] = rep
    if priv.get("examples") or priv.get("material") or priv.get("workflow"): d["private"] = {"note": PRIVATE_NOTE, **priv}
    else: d.pop("private", None)
    return d
def _write(name, d, priv):
    f = os.path.join(SKILLS, f"{_slug(name)}.skill").replace("\\", "/"); s = _stored(name, d, priv)
    txt = json.dumps(s, ensure_ascii=False, indent=1)
    if len(txt.encode("utf-8")) > MAX_FILE: raise SkillError(f"the skill would be larger than {MAX_FILE >> 20} MB: not saved")
    safe.write_text(f, txt); _MEM.pop(f, None); _cache(name, s); return f
def _put(name, d, why=None, cost=0.0, save_file=True, private_part=None):
    """writes the skill (whole, under its lock); a change with a why is a new version (bounded history). The private part on disk is kept unless one is given.
    What the owner gave meanwhile (material paths: private; accepted trial videos) is never lost"""
    name = _slug(name)
    with _locked(name):
        old = _read(_file_of(name)) if _has(name) else {}
        priv = private_part if private_part is not None else (old.get("private") or {"examples": [], "material": {}})
        if old.get("trial"): d["trial"] = old["trial"] + [t for t in d.get("trial") or [] if t not in old["trial"]]
        if why:
            d["version"] = max(int(d.get("version") or 0), int(old.get("version") or 0)) + 1
            d["history"] = ((d.get("history") or []) + [{"version": d["version"], "when": now(), "what": why, "cost": round(cost, 4)}])[-KEEP_HISTORY:]
        d["saved"] = now(); d["name"] = name; d.setdefault("id", old.get("id") or "s-" + uuid.uuid4().hex[:8]); d.setdefault("skill", 1)
        _write(name, d, priv)
        if why and not d.get("adopted"):                                     # an adopted format's folder is its own, not a cache: nothing is added to it
            try: formats.write(name, f"versions/skill_v{d['version']}.json", d)                # a snapshot in the cache (the file keeps the history list)
            except OSError: pass
    return show(name)
def change(name, fn, why=None, cost=0.0):
    """read the file again under its lock, let fn change the skill (a dict), write it -> the skill. Two writers never lose each other's change"""
    with _locked(name):
        d = show(name); fn(d); return _put(name, d, why, cost)
BACK_PARTS = ("title", "about", "state", "video", "style", "needs", "writer", "timing", "consts", "beats", "pieces", "frame", "jobs", "checks", "judge", "rules", "open_questions", "material_missing")
def back(name, version):
    """the skill as it was at `version` (from its copy in the working store), saved as a NEW version (what was given meanwhile - material,
    examples, the trial list, the history - stays) -> the new version number"""
    name = _slug(name); v = int(version); snap = formats.read(name, f"versions/skill_v{v}.json") if os.path.isfile(formats.home(name, "versions", f"skill_v{v}.json")) else None
    if not isinstance(snap, dict): raise SkillError(f"version {v} of {name} is not kept any more (its copy in the working folder is gone), so it cannot be gone back to")
    if v == show(name).get("version"): raise SkillError(f"version {v} is the one in use already")
    def f(d):
        for k in BACK_PARTS:
            if k in snap: d[k] = copy.deepcopy(snap[k])
            else: d.pop(k, None)
    return change(name, f, f"back to version {v}")["version"]
def change_private(name, fn):
    with _locked(name):
        p = private(name); fn(p); return _put(name, show(name), None, 0.0, private_part=p)
def save(name, path=None, share=False):
    """writes the .skill file -> its path. path: a copy there (the skill's own file is skills/<name>.skill). share: the copy leaves out the private part"""
    if not _has(name): raise SkillError(f"there is no skill '{name}'")
    if not path and not share: return _file_of(name)
    s = _read(_file_of(name))
    if share: s.pop("private", None); s["examples"] = [{k: e.get(k) for k in ("name", "seconds", "items")} for e in s.get("examples") or []]; s["shared"] = now()
    path = os.path.abspath(path or os.path.join(SKILLS, f"{_slug(name)}_share.skill")).replace("\\", "/")
    if os.path.normcase(path) == os.path.normcase(os.path.abspath(_file_of(name))): return _file_of(name)
    safe.write_json(path, s); return path
def open(path):  # noqa: A001 (the contract's name)
    """a .skill file from anywhere -> {name, file, did: loaded|renamed|updated|kept, was?}. The original is never written: the app works on its
    copy skills/<name>.skill. Paths inside a file made on another PC are kept but not used until given again here"""
    path = os.path.abspath(path).replace("\\", "/"); d = _read(path)
    if safe.inside(path, SKILLS) and os.path.dirname(os.path.normcase(path)) == os.path.normcase(os.path.abspath(SKILLS)):
        n = os.path.splitext(os.path.basename(path))[0]
        if re.fullmatch(r"[a-z0-9_]+", n): return {"name": n, "file": _file_of(n), "did": "loaded"}
    d.setdefault("id", "s-" + uuid.uuid4().hex[:8]); base = _slug(d["name"]); d["from"] = path
    same = next((n for n in names() if _safe_id(n) == d["id"]), None)
    if same:
        here = _read(_file_of(same))
        if int(d.get("version") or 0) <= int(here.get("version") or 0): return {"name": same, "file": _file_of(same), "did": "kept", "why": "the skill here is as new or newer"}
        mine = here.get("private") or {}; theirs = d.pop("private", None) or {}
        p = {"examples": (mine.get("examples") or []) + [e for e in theirs.get("examples") or [] if _ex(e.get("name")) not in {_ex(x.get("name")) for x in mine.get("examples") or []}],
             "material": {**{k: v for k, v in (theirs.get("material") or {}).items() if isinstance(v, dict)}, **(mine.get("material") or {})}}
        _clean_private(p); _put(same, d, None, 0.0, private_part=p); return {"name": same, "file": _file_of(same), "did": "updated"}
    name, k = base, 1
    while _has(name) or os.path.isdir(formats.home(name)): k += 1; name = f"{base}_{k}"
    p = d.pop("private", None) or {}; _clean_private(p); d["name"] = name
    with _locked(name): _write(name, d, p)
    return {"name": name, "file": _file_of(name), "did": "loaded" if name == base else "renamed", **({"was": base} if name != base else {})}
def _safe_id(n):
    try: return _read(_file_of(n)).get("id")
    except SkillError: return None
def _clean_private(p):
    """a private part from a file: only its known fields, example names safe in a path"""
    E = []
    for e in p.get("examples") or []:
        if isinstance(e, dict): E.append({**{k: e.get(k) for k in ("path", "seconds", "items", "hash", "sig", "beats", "media", "input", "flagship_cost") if k in e}, "name": _ex(e.get("name"))})
    p["examples"] = E; p["material"] = {str(k): {"path": v.get("path"), "sig": v.get("sig")} for k, v in (p.get("material") or {}).items() if isinstance(v, dict)}
    return p
def adopt_examples(name, examples, trust=True):
    """example entries for the private part (signed when they come from this PC: given by the owner or found in the app's own folders)"""
    out = []
    for e in examples:
        e = {**e, "name": _ex(e.get("name"))}
        if trust: e["sig"] = _sig("example", e["name"], e.get("path"), e.get("hash"))
        out.append(e)
    return out
def list():  # noqa: A001
    out = []
    for n in names():
        try: d = show(n)
        except SkillError as e: out.append({"name": n, "title": n, "file": os.path.join(SKILLS, n + ".skill").replace("\\", "/"), "state": "broken", "note": str(e), "version": None, "price": {}, "waiting": 0}); continue
        _cache(n, d); m = d.get("measured") or {}; st = status(n) or {}                       # the cache comes back for the pages that list formats/
        state = d.get("state", "ready") if st.get("state") not in ("working", "waiting", "limit") else "creating"
        out.append({"name": n, "title": d.get("title", n), "file": _file_of(n), "state": state, "version": d.get("version"),
                    "price": {"flagship": (m.get("flagship") or {}).get("price"), "now": (m.get("now") or {}).get("price")},
                    "waiting": len(formats.queue(n, waiting=True)), "saved": d.get("saved"), "note": d.get("note", ""),
                    **{k: v for k, v in path(n, d).items()}, "missing": sum(1 for m in d.get("material") or [] if not m.get("have"))})
    return out
def brief(name):
    """under 120 words for the chat's context"""
    d = show(name); w = [f"Skill {d.get('title', name)} (file {os.path.basename(_file_of(name) or name + '.skill')}, {d.get('state', 'ready')}): {d.get('about', '')}"]
    if d.get("needs"): w.append("Needs: " + "; ".join(str(x.get("what", "")) for x in d["needs"] if x.get("required", True))[:160] + ".")
    if d.get("state") == "learning": w.append("Still learning: follow its style and rules yourself, then let the app build it.")
    elif d.get("jobs"): w.append("Made by: " + ", ".join(f"{j.get('id')} {j.get('who')}" for j in d["jobs"]) + ".")
    R = [str(r.get("rule", "")) for r in d.get("rules", []) if r.get("active", True) and r.get("scope") == "from now on" and r.get("sure") == "sure"]
    R += [str(f.get("finding", "")) for f in (d.get("style") or {}).get("findings", []) if isinstance(f, dict) and f.get("sure") == "sure"]
    t = " ".join(w)
    for r in R:
        if len((t + " Rule: " + r).split()) > 118: break
        t += " Rule: " + r
    return t

# ---------- the cache formats/<name>/: rebuilt from the file whenever it is gone ----------
def _cache(name, d=None):
    """what the older readers of formats/<name>/ need (format.json, so the pages list it); everything else is made when used"""
    try:
        if not os.path.isfile(formats.home(name, "format.json")): formats.create(name, (d or {}).get("channel", ""), (d or {}).get("about", ""))
    except (OSError, ValueError): pass
def example_dir(name, n):
    """formats/<name>/examples/<n>/ with what a rebuild needs (project.json, measured.json from the example's own folder when its fingerprint
    still matches and the path was given on this PC; media.json, skill_beats.json, input.md from the file) -> the folder, or None"""
    n = _ex(n); e = next((x for x in private(name).get("examples") or [] if x.get("name") == n), None); d = formats.home(name, "examples", n)
    if e is None: return d if os.path.isfile(os.path.join(d, "project.json")) else None
    os.makedirs(d, exist_ok=True)
    if not os.path.isfile(os.path.join(d, "project.json")) and _ex_ok(e) and e.get("path"):
        src = os.path.join(e["path"], "project.json")
        try:
            with _open(src, "rb") as h: raw = h.read()
            if hashlib.sha1(raw).hexdigest()[:12] == e.get("hash"):
                for f in ("measured.json",):
                    if os.path.isfile(os.path.join(e["path"], f)): shutil.copyfile(os.path.join(e["path"], f), os.path.join(d, f))
                safe.write_text(os.path.join(d, "project.json"), raw, "wb")
        except OSError: pass
    if e.get("media") is not None: formats.write(name, f"examples/{n}/media.json", e["media"])
    if e.get("beats"): formats.write(name, f"examples/{n}/skill_beats.json", e["beats"])
    if e.get("input") is not None and not os.path.isfile(os.path.join(d, "input.md")): formats.write(name, f"examples/{n}/input.md", e["input"])
    return d if os.path.isfile(os.path.join(d, "project.json")) else None
def example_beats(name):
    """{example name: its edit list} from the file"""
    return {e["name"]: e["beats"] for e in private(name).get("examples") or [] if e.get("beats")}
def set_example_beats(name, eb):
    """the edit lists of the examples (as the take-apart wrote them) into the file's private part; only examples the skill has"""
    def f(p):
        for e in p.get("examples") or []:
            b = (eb or {}).get(e["name"]) or (eb or {}).get(str(e["name"]))
            if isinstance(b, dict): e["beats"] = b
    change_private(name, f)
    for n, b in (eb or {}).items():
        if isinstance(b, dict) and os.path.isdir(formats.home(name, "examples", _ex(n))): formats.write(name, f"examples/{_ex(n)}/skill_beats.json", b)

# ---------- older files and older formats into the one store ----------
def _example_entry(name, n, where=None):
    """an example of the cache formats/<name>/examples/<n>/ as an entry of the private part (code; the copy of the accepted project is its fingerprint)"""
    d = formats.home(name, "examples", n); pj = os.path.join(d, "project.json")
    if not os.path.isfile(pj): return None
    with _open(pj, "rb") as h: raw = h.read()
    try: P = json.loads(raw)
    except ValueError: return None
    w = where or (formats.read(name, f"examples/{n}/where.json") or {}).get("project") or d
    e = {"name": _ex(n), "path": str(w).replace("\\", "/"), "seconds": round(formats.tnum(P.get("end")), 2), "items": sum(len(t.get("items") or []) for t in P.get("tracks", [])), "hash": hashlib.sha1(raw).hexdigest()[:12]}
    b = formats.read(name, f"examples/{n}/skill_beats.json") if os.path.isfile(os.path.join(d, "skill_beats.json")) else None
    if b: e["beats"] = b
    m = formats.read(name, f"examples/{n}/media.json") if os.path.isfile(os.path.join(d, "media.json")) else None
    if m is not None: e["media"] = m
    if os.path.isfile(os.path.join(d, "input.md")): e["input"] = formats.read(name, f"examples/{n}/input.md")
    c = formats.read(name, f"examples/{n}/cost.json") if os.path.isfile(os.path.join(d, "cost.json")) else None
    if c and c.get("flagship"): e["flagship_cost"] = c["flagship"]
    return e
def migrate(name, trust=False):
    """a file of the first shape (paths and examples at the top, the examples' beats only in the cache) -> the private part. trust: the file was
    made on this PC (the one-off move of the skills made before the store; never for a file opened from elsewhere)"""
    with _locked(name):
        s = _read(_file_of(name)); p = s.get("private") or {"examples": [], "material": {}}
        if not p.get("examples"):
            E = []
            for x in s.get("examples") or []:
                e = _example_entry(name, _ex(x.get("name")), x.get("path")) or {k: x.get(k) for k in ("path", "seconds", "items", "hash")} | {"name": _ex(x.get("name"))}
                if x.get("hash"): e["hash"] = x["hash"]
                E.append(e)
            p["examples"] = adopt_examples(name, E, trust)
        for m in s.get("material") or []:
            if m.get("path") and m.get("id") not in (p.get("material") or {}):
                p.setdefault("material", {})[m["id"]] = {"path": m["path"], **({"sig": _sig("material", m["id"], m["path"])} if trust else {})}
        s.pop("private", None); _put(name, s, None, 0.0, private_part=_clean_private(p) if not trust else p)
    return show(name)
ADOPT_NOTE = ("Adopted from the older format formats/{n}/: its look and its jobs are Python code of the app (engine/formats.py, tools/format_*.py), not pieces "
              "of a skill, so this file holds what code could carry over: what it is, its style, its rules, who does which job and what it cost, and its examples. "
              "To make it run from the file alone, build it from its examples (Create a skill with these examples). Its folder formats/{n}/ holds the old format's "
              "own data: it is not a cache, never delete it.")
def adopt(name):
    """an older format (formats/<name>/, no .skill file) -> skills/<name>.skill by code, where its data allows. Nothing of the folder is changed or deleted.
    -> {name, file, did: "adopted"|"exists", carried: [...], not_carried: [...]}"""
    name = _slug(name)
    if _has(name): return {"name": name, "file": _file_of(name), "did": "exists", "carried": [], "not_carried": []}
    F = formats.read(name, "format.json")
    if not F: raise SkillError(f"there is no older format '{name}' (formats/{name}/format.json)")
    carried, left = ["what it is"], []
    sty = formats.read(name, "reader/style.json") if os.path.isfile(formats.home(name, "reader", "style.json")) else None
    style = {"summary": "", "from": None, "findings": [], "tryouts": []}
    if sty:
        style.update(summary=str(sty.get("summary") or ""), findings=[{"id": f.get("id") or f"f{i + 1}", "finding": str(f.get("finding") or f.get("what") or ""), "why": str(f.get("why") or ""),
                     "sure": "sure" if f.get("sure") is True or str(f.get("sure", "")).lower().startswith("sure") else "unsure"} for i, f in enumerate(sty.get("findings") or []) if isinstance(f, dict)]); carried.append(f"the style ({len(style['findings'])} findings)")
    elif os.path.isfile(formats.home(name, "style.md")): style["summary"] = formats.read(name, "style.md")[:4000]; carried.append("the style (its words)")
    L = (formats.read(name, "learned.json") or {}).get("rules") or []
    rules = [{"id": f"r{k + 1}", "rule": str(r.get("rule") or r.get("note") or ""), "scope": r.get("scope") or "from now on", "jobs": r.get("jobs") or [], "sure": r.get("sure") or "sure",
              "source": r.get("source") if isinstance(r.get("source"), dict) else {"how": "owner"}, "added": r.get("added") or r.get("when") or now(), "active": r.get("active", True)} for k, r in enumerate(L) if isinstance(r, dict)]
    if rules: carried.append(f"{len(rules)} learnt rule(s)")
    wf = formats.read(name, "workflow.json") or {}; jobs = []
    for j in wf.get("jobs") or []:
        if not isinstance(j, dict): continue
        who_ = j.get("who") if j.get("who") in MODELS + ("code",) else "code" if j.get("who") in (None, "") else "opus"
        jobs.append({"id": str(j.get("id")), "what": str(j.get("what") or j.get("owns") or ""), "who": who_, "text": str(j.get("text") or "")[:4000], **({"price": j["price"]} if isinstance(j.get("price"), (int, float)) else {}),
                     **({"confirmed": j["confirmed"]} if isinstance(j.get("confirmed"), dict) else {}), "how": "Python code of the app (engine/formats.py)"})
    if jobs: carried.append(f"who does each of its {len(jobs)} jobs")
    E = [e for e in (_example_entry(name, n) for n in formats.examples(name)) if e]
    if E: carried.append(f"{len(E)} example(s): their paths, fingerprints, inputs and files")
    fl = [e["flagship_cost"] for e in E if e.get("flagship_cost")]
    left += ["the look and the jobs themselves (Python code, not pieces): build the skill from its examples to carry them",
             "the replays, judge records and tryouts (they stay in the folder)"]
    if not E: left.append("examples: none were kept in the folder")
    d = {"skill": 1, "id": "s-" + uuid.uuid4().hex[:8], "name": name, "title": name.replace("_", " ").capitalize() + (f" ({F.get('channel')})" if F.get("channel") else ""),
         "about": str(F.get("about") or ""), "state": "learning", "note": ADOPT_NOTE.format(n=name), "version": 0, "made": now(), "video": {"shape": "short"}, "style": style,
         "needs": [], "writer": {"who": "opus", "text": "Make this kind of video in the chat by its style and rules (the older format's workflow makes it in the app)."},
         "timing": {"length": "dur"}, "consts": {}, "beats": {}, "pieces": {}, "frame": {}, "jobs": jobs, "checks": [], "judge": {"by": ["sonnet", "opus"], "fps": 2, "orders": 2},
         "rules": rules, "measured": ({"flagship": {"price": round(sum(fl) / len(fl), 2), "from": f"the diary of {len(fl)} example chat(s)"}} if fl else {}),
         "examples": [], "history": [], "open_questions": [], "adopted": {"from": f"formats/{name}", "when": now(), "workflow_version": F.get("workflow"), "carried": carried, "not_carried": left}}
    if isinstance(F.get("material_missing"), _list): d["material_missing"] = [m for m in F["material_missing"] if isinstance(m, dict)]
    validate(d, f"formats/{name}")
    with _locked(name): _put(name, d, "adopted from the older format by code", 0.0, private_part={"examples": adopt_examples(name, E, True), "material": {}})
    return {"name": name, "file": _file_of(name), "did": "adopted", "carried": carried, "not_carried": left}

# ---------- which skill a video uses ----------
def use(video_folder, path_or_none):
    b = os.path.join(video_folder, "belongs.json")
    if path_or_none is None:
        if os.path.isfile(b): os.remove(b)
        return None
    if os.path.isfile(path_or_none): name = open(path_or_none)["name"]
    elif _has(path_or_none): name = _slug(path_or_none)
    else: raise SkillError(f"no skill file or skill named {path_or_none}")
    f = _file_of(name); safe.write_json(b, {"format": name, "skill": f}, indent=None)
    return {"name": name, "file": f}
def of(video_folder):
    b = os.path.join(video_folder, "belongs.json")
    d = safe.read_json(b)
    if not isinstance(d, dict): return None
    n = d.get("format") or d.get("skill_name")
    return {"name": n, "file": d.get("skill") or (_file_of(n) if n else None)} if n else None
def queue(name): return formats.queue(name)
def answer(name, id, choice, note="", scope=None):
    """as formats.answer; a note with "from now on" is also learnt by the skill (skills.learn); an accepted "watch" counts for the trial (kept in the file)"""
    r = formats.answer(name, id, choice, note, scope)
    it = r["item"]
    if it.get("kind") == "compare" and it.get("tryout") and it.get("job") and _has(name):     # a try-out of a workflow job: the owner settled the pair
        w = wf(show(name)) or {}; t = next((x for x in ((w.get("jobs") or {}).get(it["job"]) or {}).get("tryouts") or [] if x.get("id") == it["tryout"]), None)
        if t: tryout_result(name, it["job"], {**t, "verdict": "held" if choice in (it.get("crew"), "same") else "lost", "by": "owner"})
        return r
    if it.get("kind") == "compare" and it.get("crew") and _has(name):        # the owner settles a pair: the skill's model jobs are proven (or not) on a whole video
        holds = choice in (it["crew"], "same")
        def f(d):
            for j in d.get("jobs") or []:
                if j.get("who") not in ("code", "find"): j["confirmed"] = {"judge": "owner", "holds": holds, "when": now(), "ref": it.get("ref")}
        change(name, f, f"the owner judged a pair: the skill's video {'holds' if holds else 'lost'}")
    if it.get("kind") == "watch" and _has(name):
        t = {"version": it.get("version"), "choice": choice, "when": now(), "item": it.get("id"), "run": it.get("ref")}
        change(name, lambda d: d.setdefault("trial", []).append(t))
    if note and (scope or (it.get("answer") or {}).get("scope")) == "from now on" and _has(name): r["learnt"] = learn(name, note, "from now on")
    return r

# ---------- where a skill stands on its path (learn, first videos, build, trial, automated) and the ONE next step ----------
STAGES = ("learn", "first videos", "build", "trial", "automated")
TRIAL = 3
def trial_of(name, d):
    """the trial of the current version: (passed, made). Accepted videos are kept in the file (`trial`); videos still waiting are in the cache's queue"""
    v = d.get("version_built", d.get("version")); T = [t for t in d.get("trial") or [] if t.get("version") == v]
    try: W = [q for q in formats.queue(name) if q.get("kind") == "watch" and q.get("version") == v]
    except (OSError, ValueError): W = []
    passed = sum(1 for t in T if t.get("choice") == "accept"); seen = {t.get("item") for t in T}
    return passed, max(len(W), len(T) + sum(1 for q in W if q.get("id") not in seen and q.get("answer") is None))
def kept_examples(name):
    """first videos kept as examples in the working store (formats/<name>/examples/<n>/ with where.json) whose video folder is still there"""
    try: E = formats.examples(name)
    except (OSError, ValueError): return 0
    return sum(1 for e in E if os.path.isfile(os.path.join(str((formats.read(name, f"examples/{e}/where.json") or {}).get("project") or "?"), "project.json")))
def trial_wants(name, d=None):
    """-> (wanted, k): one more video of the current version goes to the owner to watch while fewer than 3 are ACCEPTED (a video with notes
    does not use up a place) and the ones still waiting could not make up the rest; k = its place (1..3)"""
    d = d or show(name); v = d.get("version_built", d.get("version")); passed, _ = trial_of(name, d); T = {t.get("item") for t in d.get("trial") or []}
    try: waiting = sum(1 for q in formats.queue(name) if q.get("kind") == "watch" and q.get("version") == v and q.get("answer") is None and q.get("id") not in T)
    except (OSError, ValueError): waiting = 0
    return passed + waiting < TRIAL, passed + waiting + 1
def path(name, d=None):
    """-> {stage, counts, next: {words, function}}"""
    d = d or show(name); ex = len(d.get("examples") or []); st = d.get("state", "ready"); passed, made = trial_of(name, d)
    if wf(d):                                                                # a workflow of agents: it is built when adopted; videos made with it are its trial
        w = wf(d); made_ = len([r for r in runs(name) if not r.get("tryout")]) if _has(name) else 0; proven_ = sum(1 for k, j in (w.get("jobs") or {}).items() if j.get("proven") == "whole video")
        counts = {"examples": [ex, 0], "trial": [passed, TRIAL], "style": bool((d.get("style") or {}).get("findings")), "videos_made": made_, "jobs_proven": proven_}
        if not w.get("trusted"): return {"stage": "build", "counts": counts, "next": {"words": "This workflow was not written on this PC: adopt it again here before it runs.", "function": "skills.adopt_workflow(name)"}}
        if not made_: return {"stage": "trial", "counts": counts, "next": {"words": "Make the first video with it: it stops at every place where you are asked, and each box shows what its job cost.", "function": "skills.run(name, input, go=True)"}}
        if passed < TRIAL: return {"stage": "trial", "counts": counts, "next": {"words": f"Make videos with it and accept the good ones ({passed} of {TRIAL}). Try a cheaper model on a job from its box.", "function": "skills.run(name, input, go=True); skills.tryout(name, job, models, run)"}}
        return {"stage": "automated", "counts": counts, "next": {"words": "Make videos. Try cheaper models job by job; a model counts only after a whole video holds.", "function": "skills.run(name, input, go=True)"}}
    if st in ("rules", "learning") and not d.get("adopted"): ex = max(ex, kept_examples(name))      # a first video kept with "Keep as an example" counts before the build takes it into the file
    proven = any(j.get("proven") == "whole video" for j in d.get("jobs") or [] if j.get("who") not in ("code", "find"))
    counts = {"examples": [ex, 2], "trial": [passed, TRIAL], "style": bool((d.get("style") or {}).get("findings")), "videos_made": len((d.get("measured") or {}).get("runs") or [])}
    if st in ("rules", "learning") and not counts["style"] and ex == 0:
        return {"stage": "learn", "counts": counts, "next": {"words": "Give two or more finished videos of this kind to learn the style, or make the first video in the chat.", "function": "skills.create(name, about, videos=[...])"}}
    if st == "learning" and ex >= 1 and d.get("adopted"):
        return {"stage": "build", "counts": counts, "next": {"words": f"Build it from its {ex} examples, so it runs from the file alone (its old workflow still makes it meanwhile).", "function": "skills.create(name, about, examples=[the examples' video folders], go=False)"}}
    if st in ("rules", "learning") and ex >= 2:
        return {"stage": "build", "counts": counts, "next": {"words": f"Build it from its {ex} kept first videos: Claude takes them apart and proves the result. The plan and the cost come first.", "function": "skills.create(name, about, examples=[the kept videos' folders], go=False)"}}
    if st in ("rules", "learning") or ex < 1:
        return {"stage": "first videos", "counts": counts, "next": {"words": f"Make a video of this kind in the chat with this skill (a fresh chat each), then give it here ({ex} of 2 made).", "function": "skills.create(name, about, examples=[video folders], go=False)"}}
    pairs = [q for q in formats.queue(name, waiting=True) if q.get("kind") == "compare"]
    if st == "ready" and not proven and pairs:
        return {"stage": "build", "counts": counts, "next": {"words": f"Look at the pair waiting for you (the judges did not agree): which video is better? {len(pairs)} waiting.", "function": "skills.answer(name, id, 'A'|'B'|'same', note)"}}
    if st in ("creating", "failed") or not proven:
        return {"stage": "build", "counts": counts, "next": {"words": "Build it, then prove it: one whole video made by the skill is compared with the flagship's in blind pairs." if st != "ready" else "Prove it: make a video with this skill from the recording of one of its first videos (Make a video with this skill); it is compared blind with that first video.",
                "function": "skills.create(name, ...go=True)" if st != "ready" else "skills.run(name, input, go=True)  (python tools/skill_run.py <name> ... --against <the flagship's video>)"}}
    if passed < TRIAL:
        return {"stage": "trial", "counts": counts, "next": {"words": f"Watch the videos it makes: {passed} of {TRIAL} passed" + (f", {made - passed} waiting or with notes" if made > passed else "") + ". Make the next one.", "function": "skills.run(name, input, go=True); skills.answer(name, id, 'accept'|'notes', note)"}}
    return {"stage": "automated", "counts": counts, "next": {"words": "Make videos. The agents judge; only what they cannot settle waits for you.", "function": "skills.run(name, input, go=True)"}}
KINDS_IN = {"video": "recording", "audio": "file", "picture": "file", "text": "text", "folder": "folder"}
def inputs(d):
    """what a new video needs from the owner, typed for a form: recording | file | files | seconds | text | folder"""
    out = []
    for n in d.get("needs") or []:
        if n.get("material"): continue
        t = "files" if n.get("many") else KINDS_IN.get(n.get("kind"), "file")
        out.append({"id": n["id"], "type": t, "kind": n.get("kind"), "what": n.get("what", ""), "required": n.get("required", True), **({"pattern": n["pattern"]} if n.get("pattern") else {})})
    if not any(x["type"] == "text" for x in out): out.append({"id": "text", "type": "text", "what": "what happens in it, or the idea or script", "required": not wf(d)})
    if any(x["type"] == "recording" for x in out) and not wf(d): out.append({"id": "stretch", "type": "seconds", "what": "which stretch of the recording (from, to); empty = all of it", "required": False})
    return out
def give(name, id, path):
    """the owner gives one thing of the material list -> the item"""
    full = os.path.abspath(path).replace("\\", "/"); id = str(id)
    with _locked(name):
        def f(d):
            M = d.setdefault("material", []); it = next((m for m in M if m.get("id") == id), None)
            if not it: M.append({"id": id, "what": id, "why": ""})
            next(m for m in M if m.get("id") == id).update(have=os.path.exists(full), given=now())
        change_private(name, lambda p: p.setdefault("material", {}).__setitem__(id, {"path": full, "sig": _sig("material", id, full)}))
        d = change(name, f, f"material given: {id}")
    return next(m for m in d["material"] if m.get("id") == id)
MATERIAL_KINDS = [  # what a style may name that a new video cannot make by itself: (key, words that name it in the style, what, why, instead, words of a file name that is already there)
    ("meme", r"\bmemes?\b|reaction pictures?", "Meme and reaction pictures that answer each line", "the style answers every chat card with a meme or reaction picture", "your own reaction clips, when you give them", r"meme|reaction_pic"),
    ("voice", r"voiced|voices?\b|read aloud|reads? (each|the) (chat|card)", "Voices that read each chat card aloud", "the style has every chat card read by a voice", "no voice: a hit on each card instead (a voice from a paid service only with your yes)", r"voice|vo_"),
    ("watermark", r"watermark", "The channel's own watermark (a small picture in the corner)", "the style carries a small watermark all through the video", "none: it would be another channel's brand", r"watermark|logo"),
    ("sounds", r"sound effects?|loud hit|\bhits?\b on|booms?\b|thuds?\b", "Sound hits (a boom or thud on each new card)", "the style puts a loud hit on almost every new card", "the hits the examples already used", r"hit_|boom|thud")]
MATERIAL_ASK = ("A skill makes one kind of video. Write for the owner and call him \"you\" (never \"the owner\"). Below: its style and what a video of it asks the owner for each time. Name up to 2 MORE things (only files the owner would have to bring: not what the app draws itself, such as caption bubbles, arrows, shapes or text) the style needs that the owner must provide once for all videos "
                "(pictures, sounds, voices, a logo, a font, a music library) and that are not in the lists below. Plain words, no jargon. JSON only: {\"add\": [{\"what\": \"...\", \"why\": \"...\", \"instead\": \"what is used when it is missing\"}]} or {\"add\": []}.")
def fill_material(name, d=None, ask_model=True):
    """what the style needs that the examples do not have: by code from the style's words and the old material_missing, then ONE small model call for what code cannot see;
    things the owner gave (path) stay; -> d (not saved)"""
    d = d if d is not None else show(name); sty = d.get("style") or {}
    text = " ".join([sty.get("summary", ""), d.get("about", "")] + [f.get("finding", "") + " " + f.get("why", "") for f in sty.get("findings", [])] + [str(q) for q in d.get("open_questions") or []]).lower()
    media = []
    for x in d.get("examples") or []:
        try: media += [os.path.basename(m).lower() for m in media_of(name, x.get("name"))]
        except Exception: pass
    old = {m.get("key") or m.get("id"): m for m in d.get("material") or [] if m.get("path") or m.get("have")}
    out = []
    for key, rx, what, why, instead, there in MATERIAL_KINDS:
        if not re.search(rx, text): continue
        m = old.get(key) or {"id": key, "key": key, "what": what, "why": why, "have": False, "used_instead": instead, "path": None}
        if not m.get("have") and any(re.search(there, f) for f in media): m.update(have=True, there_in="the examples")
        out.append(m)
    for k, mm in enumerate(d.get("material_missing") or []):                          # the older shape of the same idea
        w_ = str(mm.get("what", "")).lower()
        if not any(re.search(r, w_) for _, r, *_ in MATERIAL_KINDS) and not re.search(r"style (rules|list|description)", w_):
            out.append({"id": f"m{k + 1}", "key": f"m{k + 1}", "what": mm.get("what", ""), "why": mm.get("why") or "the style uses it", "have": False, "used_instead": mm.get("used_instead", ""), "path": None})
    if ask_model and text.strip():
        have = "; ".join(m["what"] for m in out) or "(none)"; asks = "; ".join(x.get("what", "") for x in d.get("needs") or []) or "(none)"
        a, w = ask(f"skill {name}: material", "haiku", "You answer with JSON only.", f"{MATERIAL_ASK}\n\nSTYLE\n{text[:2500]}\n\nASKED OF THE OWNER FOR EACH VIDEO\n{asks[:900]}\n\nALREADY IN THE LIST\n{have}", effort="low", step="material")
        d["material_cost"] = round(w, 4); d["material_by_model"] = not a.startswith("(failed")
        try:
            for x in (json_in(a).get("add") or [])[:3]:
                wt = str(x.get("what") or "").strip()
                if wt and not any(wt.lower()[:20] == m["what"].lower()[:20] for m in out): out.append({"id": f"m{len(out) + 1}", "key": f"m{len(out) + 1}", "what": wt, "why": str(x.get("why") or "the style uses it"), "have": False, "used_instead": str(x.get("instead") or ""), "path": None})
        except ValueError: pass
    d["material"] = out; return d
def refresh_material(name, ask_model=True):
    """brings the material list of a skill up to date (one small model call, cents) and re-saves the file"""
    d = fill_material(name, show(name), ask_model); return _put(name, d, "the list of material it needs was worked out from its style", d.get("material_cost", 0.0)).get("material")
def material_files(d):
    """the files of the material given ON THIS PC (a path from a file made elsewhere is not used)"""
    out = []
    for m in d.get("material") or []:
        p = m.get("path") if m.get("trusted", True) else None
        if p and os.path.isdir(p): out += sorted(os.path.join(p, f).replace("\\", "/") for f in os.listdir(p))
        elif p and os.path.isfile(p): out.append(p)
    return out
def _derived(name, d):
    """the fields a page reads that follow from the rest: inputs, material, proven per job, stage and next"""
    if "material" not in d:
        d["material"] = [{"id": f"m{k + 1}", "what": m.get("what", ""), "why": m.get("why") or "the style uses it", "have": False, "used_instead": m.get("used_instead", ""), "path": None} for k, m in enumerate(d.get("material_missing") or [])]
    d["inputs"] = inputs(d)
    for j in d.get("jobs") or []:
        if j.get("who") in ("code", "find"): j.setdefault("proven", "tested alone" if d.get("examples") else "not tested")
        elif (j.get("confirmed") or {}).get("holds") and (j.get("confirmed") or {}).get("judge") not in (None, "the yardstick itself"): j["proven"] = "whole video"
        else: j["proven"] = "tested alone" if j.get("score") is not None or j.get("price") is not None else j.get("proven") or "not tested"
    p = path(name, d); d["stage"], d["next"], d["counts"] = p["stage"], p["next"], p["counts"]; return d

# ---------- the expression language of the templates (no Python in a skill) ----------
class Obj(dict):
    def __missing__(self, k): return None
def obj(x):
    if isinstance(x, dict) and not isinstance(x, Obj): return Obj({k: obj(v) for k, v in x.items()})
    if isinstance(x, (_list, tuple)): return [obj(v) for v in x]
    return x
def _wrap(text, n=32):
    out, line = [], ""
    for w in str(text or "").split():
        if line and len(line) + 1 + len(w) > n: out.append(line); line = w
        else: line = (line + " " + w).strip()
    return "\n".join(out + [line])
def _half(text, at=12):
    t = str(text or "")
    if len(t) <= at: return t
    cut = [k for k, c in enumerate(t) if c in " -"]
    if not cut: return t
    k = min(cut, key=lambda k: abs(k - len(t) / 2)); return (t[:k + 1].rstrip() + "\n" + t[k + 1:].lstrip()) if t[k] == "-" else t[:k] + "\n" + t[k + 1:]
def _fit(text, base, width=900, per=0.72): return int(min(base, width / (per * max(1, max(len(l) for l in str(text or " ").split("\n"))))))
def _num(x, d=0.0):
    try: return float(x)
    except (TypeError, ValueError): return d
def _name(p): return re.sub(r"[^a-z0-9_]+", "_", os.path.splitext(os.path.basename(str(p or "")))[0].lower()).strip("_")
MOST_LEN, MOST_STEPS, MOST_CALLS, MOST_EXPR = 100_000, 200_000, 5000, 2000      # the bounds of the language: a crafted skill cannot hang the app or fill its memory
_STEPS = [0]
def budget(): _STEPS[0] = 0
def _charge(n=1):
    _STEPS[0] += n
    if _STEPS[0] > MOST_STEPS: raise SkillError(f"the skill's templates take too many steps (more than {MOST_STEPS}): a loop that never ends, or a list far too long")
def _big(x):
    if isinstance(x, (str, _list, tuple)) and len(x) > MOST_LEN: raise SkillError(f"a value of the skill's templates grew too large ({len(x)} elements; at most {MOST_LEN})")
    return x
def _op_(op, a, b):
    if op == "pow":
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and (abs(b) > 64 or (abs(a) > 1e6 and abs(b) > 4)): raise SkillError(f"{a} ** {b} is too large for a skill")
        return a ** b
    if op == "lshift":
        if isinstance(b, int) and b > 64: raise SkillError("a shift that large is not allowed in a skill")
        return a << b
    for x, y in ((a, b), (b, a)):                                             # "x" * n, [0] * n
        if isinstance(x, (str, _list, tuple)) and isinstance(y, int) and not isinstance(y, bool) and len(x) * max(0, y) > MOST_LEN: raise SkillError(f"a repeat of {y} is too large for a skill")
    return a * b
def _it_(L):
    if isinstance(L, range) and len(L) > MOST_LEN: raise SkillError(f"range of {len(L)} is too long for a skill (at most {MOST_LEN})")
    L = _list(L) if not isinstance(L, (_list, tuple, str, dict)) else L; _charge(len(L)); return L
def _range(*a):
    r = range(*[int(x) for x in a])
    if len(r) > MOST_LEN: raise SkillError(f"range of {len(r)} is too long for a skill (at most {MOST_LEN})")
    return r
FUNCS = {"round": round, "min": min, "max": max, "abs": abs, "int": int, "float": float, "str": str, "len": len, "sum": lambda x, s=0: sum(_it_(x), s), "sorted": lambda x, **k: sorted(_it_(x), **k), "range": _range,
         "list": lambda x=(): _list(_it_(x)), "any": lambda x: any(_it_(x)), "all": lambda x: all(_it_(x)), "bool": bool, "wrap": _wrap, "half": _half, "fit": _fit, "num": _num, "name": _name,
         "upper": lambda s: str(s or "").upper(), "lower": lambda s: str(s or "").lower(), "strip": lambda s: str(s or "").strip(), "replace": lambda s, a, b: _big(str(s or "").replace(str(a), str(b), max(0, MOST_LEN // max(1, len(str(b)))) if a else 0)),
         "split": lambda s, sep=None: str(s or "").split(sep), "join": lambda L, sep=" ": _big(str(sep).join(str(x) for x in _it_(L or []))), "words": lambda s: str(s or "").split(),
         "startswith": lambda s, x: str(s or "").startswith(x), "endswith": lambda s, x: str(s or "").endswith(x), "contains": lambda s, x: x in (s or ""),
         "count": lambda L, x: sum(1 for y in (L or []) if y == x), "get": lambda d, k, e=None: (d or {}).get(k, e) if isinstance(d, dict) else e,
         "match": lambda pat, s: bool(re.search(pat, str(s or ""))), "lines": lambda s: str(s or "").split("\n"), "isnum": lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)}
OK_NODES = (ast.Expression, ast.Constant, ast.Name, ast.Load, ast.Store, ast.Attribute, ast.Subscript, ast.Slice, ast.List, ast.Tuple, ast.Dict, ast.BinOp, ast.UnaryOp, ast.BoolOp,
            ast.Compare, ast.IfExp, ast.Call, ast.keyword, ast.ListComp, ast.comprehension, ast.operator, ast.unaryop, ast.boolop, ast.cmpop, ast.expr_context)
class _Attr(ast.NodeTransformer):
    def visit_Call(self, n):                                                 # a function always wins over a slot of the same name ("num", "lines")
        self.generic_visit(n)
        if isinstance(n.func, ast.Name) and n.func.id in FUNCS: n.func = ast.copy_location(ast.Name("_fn_" + n.func.id, ast.Load()), n.func)
        return n
    def visit_Attribute(self, n):
        self.generic_visit(n); return ast.copy_location(ast.Call(func=ast.Name("_get_", ast.Load()), args=[n.value, ast.Constant(n.attr)], keywords=[]), n)
    def visit_BinOp(self, n):                                                # powers, shifts and repeats are bounded
        self.generic_visit(n); op = {ast.Pow: "pow", ast.LShift: "lshift", ast.Mult: "mul"}.get(type(n.op))
        if not op: return n
        return ast.copy_location(ast.Call(func=ast.Name("_op_", ast.Load()), args=[ast.Constant(op), n.left, n.right], keywords=[]), n)
    def visit_comprehension(self, n):                                        # every loop is counted against the skill's steps
        self.generic_visit(n); n.iter = ast.copy_location(ast.Call(func=ast.Name("_it_", ast.Load()), args=[n.iter], keywords=[]), n.iter); return n
_CODE = {}
KW = ("from", "as", "with", "class", "pass", "return", "global", "del", "def", "yield", "import", "raise", "try", "while", "break", "continue", "except", "finally", "assert", "nonlocal", "lambda")
_KW = re.compile(r"(?<![\w])(" + "|".join(KW) + r")(?!\w)")
def _kw(e):
    """a slot named like a word of Python ("from") is read as a name"""
    out, q = [], None
    for part in re.split(r"(\"[^\"]*\"|'[^']*')", e):
        out.append(part if part[:1] in ("'", '"') else _KW.sub(lambda m: m[1] + "_", part))
    return "".join(out)
def _compile(e):
    if e in _CODE: return _CODE[e]
    if len(e) > MOST_EXPR: raise SkillError(f"an expression of the skill is too long ({len(e)} letters; at most {MOST_EXPR})")
    try: tree = ast.parse(_kw(e.strip()), mode="eval")
    except SyntaxError as x: raise SkillError(f"cannot read the expression '{e[:200]}': {x.msg}")
    except (RecursionError, MemoryError, ValueError): raise SkillError(f"the expression '{e[:200]}' is nested too deeply")
    for n in ast.walk(tree):
        if not isinstance(n, OK_NODES): raise SkillError(f"'{e}': {type(n).__name__} is not allowed in a skill's expression")
        if isinstance(n, ast.Name) and n.id.startswith("_"): raise SkillError(f"'{e}': names may not start with _")
        if isinstance(n, ast.Attribute) and n.attr.startswith("_"): raise SkillError(f"'{e}': names may not start with _")
        if isinstance(n, ast.Call) and not (isinstance(n.func, ast.Name) and n.func.id in FUNCS): raise SkillError(f"'{e}': only these functions: {', '.join(FUNCS)}")
        if isinstance(n, ast.ListComp) and len(n.generators) > 1: raise SkillError(f"'{e}': one 'for' in a list at a time")
        if isinstance(n, ast.Call) and any(isinstance(a, ast.Starred) for a in n.args): raise SkillError(f"'{e}': *lists are not allowed in a skill's expression")
    tree = ast.fix_missing_locations(_Attr().visit(tree)); _CODE[e] = compile(tree, "<skill>", "eval"); return _CODE[e]
def _get_(o, k):
    if not isinstance(o, dict): return None
    return o.get(k) if k in o or not (k.endswith("_") and k[:-1] in KW) else o.get(k[:-1])
class _NS(dict):
    def __missing__(self, k):
        if k == "_get_": return _get_
        if k == "_op_": return _op_
        if k == "_it_": return _it_
        if k.startswith("_fn_"): return FUNCS[k[4:]]
        if k in FUNCS: return FUNCS[k]
        if k.endswith("_") and k[:-1] in KW: return self.get(k[:-1])
        return None
def val(e, ns):
    """the value of one expression in a namespace"""
    _charge()
    try: return _big(eval(_compile(str(e)), {"__builtins__": {}, "_get_": _get_, "_op_": _op_, "_it_": _it_, **FUNCS}, _NS(ns)))
    except SkillError: raise
    except RecursionError: raise SkillError(f"'{str(e)[:200]}' is nested too deeply")
    except Exception as x: raise SkillError(f"'{str(e)[:200]}' failed: {type(x).__name__}: {str(x)[:200]}")
def _show(v):
    if isinstance(v, float): v = round(v, 3); return str(int(v)) if v == int(v) else str(v)
    return "" if v is None else str(v)
def fill(x, ns):
    """a template value with the namespace filled in"""
    if isinstance(x, str):
        if x.startswith("="): return obj(val(x[1:], ns))
        if "${" in x: return _big(re.sub(r"\$\{([^{}]+)\}", lambda m: _show(val(m[1], ns)), x))
        return x
    if isinstance(x, _list):
        out = []
        for y in x:
            if isinstance(y, dict) and ("each" in y or "if" in y):
                if "each" in y:
                    L = _it_(val(str(y["each"]).lstrip("="), ns) or [])
                    for n, it in enumerate(L):
                        ns2 = {**ns, "item": obj(it), "n": n, "items": L}
                        if "if" in y and not val(str(y["if"]).lstrip("="), ns2): continue
                        out.append(fill({k: v for k, v in y.items() if k not in ("each", "if")}, ns2))
                elif val(str(y["if"]).lstrip("="), ns): out.append(fill({k: v for k, v in y.items() if k != "if"}, ns))
            else: out.append(fill(y, ns))
        return out
    if isinstance(x, dict): return {k: fill(v, ns) for k, v in x.items() if k not in ("stage", "let")}
    return x
def _tidy(x):
    if isinstance(x, float): return round(x, 3)
    if isinstance(x, _list): return [_tidy(y) for y in x]
    if isinstance(x, dict): return {k: _tidy(v) for k, v in x.items()}
    return x
def _let(lets, ns):
    for k, e in (lets or {}).items(): ns[k] = obj(fill(e, ns)) if not isinstance(e, str) or e.startswith("=") or "${" in e else obj(val(e, ns))
    return ns
def times(skill, edl):
    """each beat's start t and length d"""
    B = edl.get("beats") or []; T = skill.get("timing") or {"length": "dur"}; out = []
    if T.get("start"):
        S = [_num(b.get(T["start"])) for b in B]; total = _num(edl.get("total"), 0) or (S[-1] + _num(B[-1].get(T.get("length", "dur")), 2) if B else 0)
        out = [(S[k], (S[k + 1] if k + 1 < len(S) else total) - S[k]) for k in range(len(B))]
    else:
        t = 0.0
        for b in B:
            kd = ((skill.get("beats") or {}).get(b.get("kind")) or {}).get("slots", {}).get(T.get("length", "dur"), {})
            d = _num(b.get(T.get("length", "dur")), _num(kd.get("default"), 1.0)); out.append((t, d)); t += d
        total = t
    return out, round(total, 3)
def expand(skill, edl, inp=None, have=()):
    """the edit list's beats -> every edit call of the video (code; nothing paid)"""
    budget(); edl = obj(edl); B = edl.get("beats") or []
    if not isinstance(B, _list) or any(not isinstance(b, dict) for b in B): raise SkillError("the edit list's beats must be a list of objects")
    TD, total = times(skill, edl); K = skill.get("beats") or {}; P = skill.get("pieces") or {}
    base = {"edl": edl, "input": obj(inp or {}), "have": sorted(have), "total": total, "beats": len(B), "skill": obj({k: skill.get(k) for k in ("name", "consts")}),
            "consts": obj(skill.get("consts") or {}), "kinds": [b.get("kind") for b in B]}
    calls = []
    def emit(tmpl, ns, stage_default, where):
        for c in tmpl or []:
            if not isinstance(c, dict): raise SkillError(f"{where}: a call must be an object")
            st = c.get("stage", stage_default)
            try: got = fill([c], ns)
            except SkillError as e: raise SkillError(f"{where}: {e}")
            calls.extend((_num(st, stage_default), len(calls), _tidy(g)) for g in got)
            if len(calls) > MOST_CALLS: raise SkillError(f"the skill makes more than {MOST_CALLS} calls for one video: a template repeats far too often")
    F = skill.get("frame") or {}
    emit(F.get("start"), _let(F.get("let"), {**base, "t": 0.0, "d": total}), 0, "frame.start")
    for k, b in enumerate(B):
        kd = K.get(b.get("kind"))
        if not kd: raise SkillError(f"beat {k + 1}: there is no beat kind '{b.get('kind')}' in this skill")
        t, d = TD[k]; ns = {**base, **{s: obj(v.get("default")) for s, v in (kd.get("slots") or {}).items()}, **{x: y for x, y in b.items() if y is not None},
                            "beat": b, "t": round(t, 3), "d": round(d, 3), "i": f"b{k + 1:02d}", "k": k, "first": k == 0, "last": k == len(B) - 1,
                            "prev": B[k - 1] if k else None, "next": B[k + 1] if k + 1 < len(B) else None, "prev_kind": B[k - 1].get("kind") if k else None,
                            "next_kind": B[k + 1].get("kind") if k + 1 < len(B) else None}
        if kd.get("find") and kd["find"].get("otherwise") is not None:      # nothing found (or not looked for): the rule's nearest guess, never a stop
            for slot, what in gives(kd):
                if what == "crop" and ns.get(slot) is None: ns[slot] = obj(kd["find"]["otherwise"])
        _let(kd.get("let"), ns)
        for p in kd.get("pieces") or []:
            pn, w = (p, {}) if isinstance(p, str) else (p.get("piece"), p.get("with") or {})
            if pn not in P: raise SkillError(f"beat kind '{b.get('kind')}': there is no piece '{pn}'")
            if isinstance(p, dict) and "if" in p and not val(str(p["if"]).lstrip("="), ns): continue
            ns2 = dict(ns); ns2.update({x: obj(fill(y, ns)) for x, y in w.items()}); _let(P[pn].get("let"), ns2)
            emit(P[pn].get("calls"), ns2, 1, f"beat {k + 1} ({b.get('kind')}), piece {pn}")
    emit(F.get("end"), _let(F.get("let"), {**base, "t": total, "d": 0.0}), 3, "frame.end")
    out = [c for _, _, c in sorted(calls, key=lambda x: (x[0], x[1])) if c.get("do") != "new"]    # the video exists already (the runner makes it in the skill's shape)
    return gate(out, (inp or {}).get("files") or [])
# ---------- the gate: what a skill's calls may do (a skill file is data from anywhere) ----------
SKILL_DO = ("bring_in", "style", "mark", "end", "add", "show", "remove", "cut", "trim", "pause", "move", "set", "replace", "find", "animate")      # animate: a piece of the animation kit (engine/animkit.py); a cut-out's ready-made `piece` is an add
PATHLIKE = re.compile(r"^[A-Za-z]:[\\/]|^[\\/]{2}|(^|[\\/])\.\.([\\/]|$)")
def _norm(f): return os.path.normcase(os.path.abspath(str(f)))
def gate(calls, files):
    """every call a skill makes: only the edit functions a skill needs (never new, take_over, undo, redo); bring_in only of a file given for this
    video (its inputs and material); no path anywhere else -> the calls, or SkillError in plain words"""
    ok = {_norm(f) for f in files or []}
    def paths(x, where):
        if isinstance(x, str) and PATHLIKE.search(x): raise SkillError(f"{where}: a skill may not name a file or folder ('{x[:80]}'): files come from what is given for the video")
        if isinstance(x, dict):
            for k, v in x.items(): paths(v, where)
        elif isinstance(x, _list):
            for v in x: paths(v, where)
    for k, c in enumerate(calls, 1):
        if not isinstance(c, dict): raise SkillError(f"call {k}: a call must be an object")
        do = c.get("do")
        if do not in SKILL_DO: raise SkillError(f"call {k}: a skill may not use '{do}' (it may use: {', '.join(SKILL_DO)})")
        if do == "bring_in":
            for key in ("file", "analysis"):
                if c.get(key) is not None and _norm(c[key]) not in ok: raise SkillError(f"call {k}: it brings in a file that was not given for this video: {os.path.basename(str(c[key]))}")
            paths({x: y for x, y in c.items() if x not in ("file", "analysis")}, f"call {k}")
        else: paths(c, f"call {k}")
    return calls

# ---------- checks by code ----------
def check(skill, edl):
    """problems of an edit list (plain words), before anything is built"""
    budget(); out = []; K = skill.get("beats") or {}; B = (edl or {}).get("beats") if isinstance(edl, dict) else None
    if not isinstance(B, _list) or not B: return ["the edit list has no beats"]
    if any(not isinstance(b, dict) for b in B): return ["every beat must be an object {\"kind\": ..., its slots}"]
    for k, b in enumerate(B):
        kd = K.get(b.get("kind"))
        if not kd: out.append(f"beat {k + 1}: unknown kind '{b.get('kind')}' (kinds: {', '.join(K)})"); continue
        for s, sd in (kd.get("slots") or {}).items():
            v = b.get(s)
            if v is None and sd.get("required") and "default" not in sd and not (kd.get("find") and s in [x for x, _ in gives(kd)]): out.append(f"beat {k + 1} ({b['kind']}): '{s}' is missing")
            elif v is not None and sd.get("type") in ("seconds", "number") and not isinstance(v, (int, float)): out.append(f"beat {k + 1} ({b['kind']}): '{s}' must be a number")
            elif v is not None and sd.get("type") == "span" and not (isinstance(v, _list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v) and v[1] > v[0]): out.append(f"beat {k + 1} ({b['kind']}): '{s}' must be [from, to]")
            elif v is not None and sd.get("choices") and v not in sd["choices"]: out.append(f"beat {k + 1} ({b['kind']}): '{s}' must be one of {sd['choices']}")
    seen = {}                                                                   # a beat's own name (slot n, id or name) must be its own: two cards named c_win make the build refuse the whole video
    for k, b in enumerate(B):
        for s in ("n", "id", "name"):
            v = b.get(s)
            if isinstance(v, str) and v.strip() and s in ((K.get(b.get("kind")) or {}).get("slots") or {}):
                if not re.fullmatch(r"[a-z][a-z0-9]*(_[a-z][a-z0-9]*)*", v): out.append(f"beat {k + 1} ({b.get('kind')}): the name '{v}' must be small letters, with '_' between words, each word starting with a letter (c_hundred, not c_100): names of things in the video are made from it")
                if (s, v) in seen: out.append(f"beat {k + 1} ({b.get('kind')}): the name '{v}' is used by beat {seen[(s, v)] + 1} already: every beat needs its own name")
                else: seen[(s, v)] = k
    try: TD, total = times(skill, edl)
    except Exception as e: return out + [f"the beat times cannot be read: {e}"]
    ns = {"total": total, "beats": len(B), "kinds": [b.get("kind") for b in B], "edl": obj(edl)}
    for c in skill.get("checks") or []:
        try:
            if c.get("per") == "beat":
                for k, b in enumerate(B):
                    if c.get("kinds") and b.get("kind") not in c["kinds"]: continue
                    dflt = {s_: obj(v.get("default")) for s_, v in ((K.get(b.get("kind")) or {}).get("slots") or {}).items()}
                    if not val(c["rule"], {**ns, **dflt, **{x: y for x, y in b.items() if y is not None}, "beat": obj(b), "d": TD[k][1], "t": TD[k][0], "k": k, "last": k == len(B) - 1}): out.append(f"beat {k + 1} ({b.get('kind')}): {c.get('what', c['rule'])}")
            elif not val(c["rule"], ns): out.append(c.get("what", c["rule"]) + f" (the video is {total:.1f} s, {len(B)} beats)")
        except SkillError as e: gap(skill.get("name", "?"), f"the check {c.get('id')} could not be read: {e}")
    return out

def guesses(skill):
    """beat kinds whose pieces cut or place by a slot the writer would have to guess (a named crop, a box) with no find rule"""
    out = []
    for k, kd in (skill.get("beats") or {}).items():
        if kd.get("find"): continue
        sl = set((kd.get("slots") or {}).keys()); boxy = [s for s, v in (kd.get("slots") or {}).items() if v.get("type") == "box"]
        def walk(x):
            if isinstance(x, dict):
                for key, v in x.items():
                    if key in ("crop", "region", "regions") and isinstance(v, (str, dict)):
                        refs = set(re.findall(r"[A-Za-z_]\w*", json.dumps(v))) & sl
                        if refs: out.append(f"beat kind '{k}': its cut-out comes from the slot {', '.join(sorted(refs))} that the writer must guess; give the kind a find rule (code finds the words on screen) and cut the found box")
                    walk(v)
            elif isinstance(x, _list):
                for v in x: walk(v)
        for p in kd.get("pieces") or []:
            pn = p if isinstance(p, str) else p.get("piece"); walk(((skill.get("pieces") or {}).get(pn) or {}).get("calls"))
        if boxy: out.append(f"beat kind '{k}': the box slot(s) {', '.join(boxy)} would be guessed by the writer; give the kind a find rule")
    return sorted(set(out))

# ---------- finding things on screen (engine/find.py), as the skill's data says ----------
FOUND = {"crop": "crop", "region": "crop", "box": "crop", "hold": "hold", "text": "text", "seen": "text"}
def gives(kd):
    """[(slot of the beat, what find returns: crop|hold|text)]; read either way round ({"crop": "crop"}, {"spot": "region"} or {"region": "spot"})"""
    fr = kd.get("find") or {}; sl = set((kd.get("slots") or {}).keys()); out = []
    for a, b in (fr.get("gives") or {"region": "crop"}).items():
        if a in sl and b in FOUND: out.append((a, FOUND[b]))
        elif b in sl and a in FOUND: out.append((b, FOUND[a]))
        elif a in FOUND and b in FOUND: out.append((a, FOUND[b]))
        else: out.append((a, FOUND.get(b, "crop")))
    return out
def find_slots(skill, edl, inp, note=None):
    """for every beat whose kind has a find rule: code finds its words on screen and fills the slots it gives -> (edl, found, missed)"""
    import find as F
    budget(); K = skill.get("beats") or {}; found = missed = 0; TD, total = times(skill, edl)
    for k, b in enumerate(edl.get("beats") or []):
        fr = (K.get(b.get("kind")) or {}).get("find")
        if not fr: continue
        ns = {**{s: obj(v.get("default")) for s, v in (K[b["kind"]].get("slots") or {}).items()}, **b, "input": obj(inp), "t": TD[k][0], "d": TD[k][1], "beat": obj(b)}
        clip = fill(fr.get("clip", "=input.clip"), ns); words = fill(fr.get("words", "${text}"), ns); at = _num(fill(fr.get("at", "=hold"), ns), -1)
        alt = fill(fr["alt"], ns) if fr.get("alt") else None
        if not clip or not os.path.isfile(str(clip)) or at < 0 or not str(words).strip(): missed += 1; continue
        try: r = F.cut(str(clip), str(words).strip()[:300], at, fr.get("cut", "strip") if fr.get("cut") in ("strip", "card", "words") else "strip", alt=str(alt)[:300] if alt else None)
        except Exception as e: r = None; note and note(f"finding failed near {at} s: {type(e).__name__}")         # OCR or ffmpeg on one beat (past the end of the clip...): that beat is not found
        if r:
            for slot, key in gives(K[b["kind"]]): b[slot] = r.get(key, b.get(slot))
            b["seen"] = r.get("text"); found += 1
        else:
            missed += 1; b["seen"] = "not found"
            box = next((x for x, y in gives(K[b["kind"]]) if y == "crop"), None)
            if fr.get("otherwise") is not None and box and b.get(box) is None: b[box] = fr["otherwise"]
            if note: note(f"not found on screen: '{words}' near {at} s")
    return edl, found, missed

# ---------- asking a model once (no tools, no app needed) ----------
def spend_file(): return os.environ.get("FORMAT_SPEND") or os.path.join(TEST, "spend.jsonl")
def book(what, worth, **more):
    f = spend_file(); os.makedirs(os.path.dirname(f), exist_ok=True)
    with _open(f, "a", encoding="utf-8") as h: h.write(json.dumps({"at": time.strftime("%H:%M:%S"), "what": what, "worth": round(worth, 4), **more}, ensure_ascii=False) + "\n")
# ---------- the money of one job: its cap (1.5 x the upper end of its estimate) and the measured table of real costs ----------
BUDGET = {"cap": None, "spent": 0.0, "high": None}
def budget_set(high, spent=0.0, cap=None):
    """the job about to pay: it stops (OverBudget) before a paid call once it has cost more than half again the upper end of its estimate"""
    BUDGET.update(high=high, spent=float(spent or 0), cap=cap if cap is not None else (round(1.5 * high, 4) if high else None))
def _guard():
    if BUDGET["cap"] is not None and BUDGET["spent"] > BUDGET["cap"]:
        raise OverBudget(f"it has cost ${BUDGET['spent']:.2f}, more than half again the ${BUDGET['high']:.2f} planned: go on?")
def ask(what, model, system, text, pics=(), effort="low", step=None):
    """one model, one question -> (answer, dollars); every dollar is booked and measured (skills/costs.json under `step`).
    Raises LimitReached when the usage limit of the Claude plan is reached (as engine/chat.py reads it), OverBudget before a call the plan did not show"""
    import crew, chat
    if model not in MODELS: raise SkillError(f"'{model}' is not a model of the app")
    _guard(); ev = {}
    def heard(o):
        if o.get("type") == "rate_limit_event" and (o.get("rate_limit_info") or {}).get("status") == "rejected": ev["at"] = (o["rate_limit_info"].get("resetsAt") or 0) or None; ev["hit"] = True
    w = crew.Worker(what, {"model": model, "effort": effort, "tools": [], "prompt": system}, ("", ""), chat.program(), heard)
    try:
        try: a = w.ask(text, pics)
        except RuntimeError as e:
            lim = safe.limit_in(str(e), ev.get("at")) if (ev.get("hit") or safe.LIMIT.search(str(e))) else None
            if lim: raise lim
            a = f"(failed: {e})"
        return a, w.worth
    finally:
        w.close(); book(what, w.worth, model=model); BUDGET["spent"] += w.worth or 0.0
        if step and w.worth: measured_cost(step, model, w.worth)
def costs():
    """the measured table: {"steps": {step: {model: {"n", "low", "mean", "high", "last": [...]}}}}"""
    return safe.read_json(COSTS, {"steps": {}})
def measured_cost(step, model, dollars):
    """one real cost into the table (kept for every step and model; the last 20 of each)"""
    try:
        with safe.Lock(os.path.join(LOCKS, "costs.lock"), "costs").wait(20):
            T = costs(); c = T.setdefault("steps", {}).setdefault(step, {}).setdefault(str(model), {"n": 0, "last": []})
            c["last"] = (c.get("last") or [])[-19:] + [round(float(dollars), 4)]; c["n"] = int(c.get("n") or 0) + 1
            c["low"], c["high"], c["mean"] = min(c["last"]), max(c["last"]), round(sum(c["last"]) / len(c["last"]), 4); T["updated"] = now()
            safe.write_json(COSTS, T)
    except (OSError, TimeoutError): pass
FIRST_GUESS = {"take_apart": (0.5, 1.6), "fix": (0.15, 0.35), "learning": (0.05, 0.5), "material": (0.0005, 0.003), "replay_beats": (0.001, 0.12), "write": (0.002, 0.12),
               "learn": (0.1, 0.6), "judge_pair": (0.04, 0.14), "crew": (0.0, 0.03), "reader": (0.4, 1.0),
               "crew_job:haiku": (0.002, 0.04), "crew_job:sonnet": (0.02, 0.35), "crew_job:opus": (0.08, 1.5), "crew_job:fable": (0.08, 1.5)}
def price(step, model=None, n=1):
    """(low, high, from) of n calls of one step, from the measured table (else a first guess, said so)"""
    T = (costs().get("steps") or {}).get(step) or {}; c = T.get(str(model)) if model else None
    if not c and T and not model: c = {"low": min(x["low"] for x in T.values()), "high": max(x["high"] for x in T.values())}
    if c and c.get("high") is not None: return round(c["low"] * n, 4), round(c["high"] * n, 4), "measured"
    lo, hi = FIRST_GUESS.get(step, (0.0, 0.5)); return round(lo * n, 4), round(hi * n, 4), "first guess"
def json_in(a):
    a = re.sub(r"^```(?:json)?\s*|\s*```\s*$", "", a.strip())
    s = a.find("{")
    if s < 0: raise ValueError("no JSON in the answer: " + a[:300])
    try: return json.JSONDecoder().raw_decode(a[s:])[0]
    except ValueError:
        m = re.search(r"\{.*\}", a, re.S)
        if not m: raise ValueError("no JSON in the answer: " + a[:300])
        return json.loads(m[0])
def gap(name, what):
    """something a skill needs that the general pieces cannot express: a line for the app's builders (never a refusal)"""
    os.makedirs(TEST, exist_ok=True)
    with _open(GAPS, "a", encoding="utf-8") as h: h.write(f"- {now()} {name}: {what}\n")

# ---------- the test by code: an example's own beats, expanded, against the accepted video ----------
def _example_files(name, n):
    d = example_dir(name, n) or formats.home(name, "examples", _ex(n)); return os.path.join(d, "project.json"), os.path.join(d, "measured.json")
def media_of(name, n):
    """the files given for an example (from the file's private part; used only when the example's path was given on this PC)"""
    e = next((x for x in private(name).get("examples") or [] if x.get("name") == _ex(n)), None) if _has(name) else None
    if e is not None: m = (e.get("media") or []) if _ex_ok(e) else []
    else: m = formats.read(name, f"examples/{_ex(n)}/media.json") or []
    return [os.path.join(APP, x) if not os.path.isabs(x) else x for x in m if isinstance(x, str)]
def inputs_of(skill, files):
    """files given for a video -> the input names of the skill's needs (input.clip, input.sounds, ...); the material given is added"""
    files = __import__("builtins").list(files) + [m for m in material_files(skill) if m not in files]
    files = [os.path.abspath(f).replace("\\", "/") for f in files if f]; inp = {}; left = _list(files)
    kinds = {"video": (".mp4", ".mov", ".mkv", ".webm"), "audio": (".wav", ".mp3", ".m4a", ".ogg"), "picture": (".png", ".jpg", ".jpeg", ".webp")}
    N = skill.get("needs") or []
    for nd in sorted(N, key=lambda x: (not x.get("pattern"), x.get("many", False))):
        ext = kinds.get(nd.get("kind"), ()); pat = nd.get("pattern")
        ok = [f for f in left if (not ext or f.lower().endswith(ext)) and (not pat or __import__("fnmatch").fnmatch(os.path.basename(f).lower(), pat.lower()))]
        if nd.get("many"):
            if not ok and pat and files and nd.get("beside", True):
                ok = sorted(f.replace("\\", "/") for f in glob.glob(os.path.join(os.path.dirname(files[0]), "*")) if __import__("fnmatch").fnmatch(os.path.basename(f).lower(), pat.lower()) and (not ext or f.lower().endswith(ext)))
            inp[nd["id"]] = ok; left = [f for f in left if f not in ok]
        elif ok: inp[nd["id"]] = ok[0]; left.remove(ok[0])
    inp["files"] = files; return inp
def compare(name, skill, n, beats):
    """expand the example's own beats with the pieces, apply them offline to an empty copy of its project, compare with the accepted one
    -> {score 0-10, ok, why, diff (plain lines for the take-apart), refused?}"""
    import edit as E
    n = _ex(n); pj, mj = _example_files(name, n)
    if not os.path.isfile(pj) or not os.path.isfile(mj): return {"score": None, "why": "the example's project is gone", "diff": ""}
    ref = json.load(_open(pj, encoding="utf-8"))
    inp = inputs_of(skill, media_of(name, n)); have = {_name(f) for f in inp["files"]}
    try: C = expand(skill, beats, inp, have)
    except SkillError as e: return {"score": 0.0, "why": f"the pieces could not be expanded: {e}", "diff": f"EXPANSION FAILED: {e}", "refused": str(e)}
    d = os.path.join(TEST, "test", _slug(name), n)
    if not safe.inside(d, os.path.join(TEST, "test")): raise SkillError("an example's test folder must lie in the app's cache")
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    blank = copy.deepcopy(ref); blank["styles"] = {}; blank["markers"] = {}; blank["end"] = 1.0
    for t in blank["tracks"]: t["items"] = []
    for r in blank.get("resources", {}).values(): r.pop("regions", None)
    E.write_project(os.path.join(d, "project.json"), blank); shutil.copyfile(mj, os.path.join(d, "measured.json"))
    res = set(ref.get("resources", {})); C2 = [c for c in C if not (c.get("do") == "bring_in" and c.get("id") in res)]
    safe.write_json(os.path.join(d, "calls.json"), C, indent=0)
    ok, said = E.Edit(os.path.join(d, "project.json")).run(C2, "skill test")
    if not ok:
        m = re.search(r"at call (\d+)", str(said)); bad = C2[int(m[1]) - 1] if m and int(m[1]) <= len(C2) else None
        return {"score": 0.0, "why": "the app refused the calls", "diff": "THE APP REFUSED THE CALLS (nothing else could be compared): " + " ".join(str(said).split())[:900] + (f"\nTHE REFUSED CALL (as expanded): {json.dumps(bad, ensure_ascii=False)[:800]}" if bad else ""), "refused": str(said)[:900], "calls": len(C)}
    got = json.load(_open(os.path.join(d, "project.json"), encoding="utf-8"))
    A, B = formats.cutlist(marks_out(ref)), formats.cutlist(marks_out(got)); s, why = formats.score(A, B, None, ["cut", "aim", "captions", "fx", "sound"])
    lt = 1 - min(1, abs(A["total"] - B["total"]) / max(1, A["total"]))
    st = sum(1 for k in A["styles"] if k in B["styles"]) / max(1, len(A["styles"]))
    score = round(2 * s * 0.85 + 10 * 0.1 * lt + 10 * 0.05 * st, 2)
    return {"score": score, "why": f"{why}; length {A['total']:.1f}/{B['total']:.1f} s; styles {st:.2f}", "diff": diff(A, B), "calls": len(C)}
def marks_out(p):
    """times written as "marker(m) + 0.6" -> seconds, so two projects compare"""
    p = copy.deepcopy(p); M = p.get("markers") or {}
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ("start", "at", "end") and isinstance(v, str) and "marker(" in v: x[k] = round(formats.fact_time(v, M), 3)
                else: walk(v)
        elif isinstance(x, _list):
            for v in x: walk(v)
    walk(p.get("tracks"))
    R = p.get("resources") or {}
    def boxes(x):                                                            # a cut-out's crop named by a region of its resource -> the box
        if isinstance(x, dict):
            if isinstance(x.get("crop"), str) and x.get("resource") in R: x["crop"] = ((R[x["resource"]].get("regions") or {}).get(x["crop"])) or x["crop"]
            for v in x.values(): boxes(v)
        elif isinstance(x, _list):
            for v in x: boxes(v)
    boxes(p.get("tracks")); return p
def diff(A, B, n=40):
    """what differs between the accepted video (A) and the one made from the pieces (B), as short lines"""
    L = [f"length: accepted {A['total']:.2f} s, made {B['total']:.2f} s; shots {len(A['shots'])} / {len(B['shots'])}; texts {len(A['texts'])} / {len(B['texts'])}; sounds {len(A['sounds'])} / {len(B['sounds'])}"]
    miss = [k for k in A["styles"] if k not in B["styles"]]
    if miss: L.append("styles missing: " + ", ".join(miss))
    for k in A["styles"]:
        if k in B["styles"] and A["styles"][k] != B["styles"][k]: L.append(f"style {k}: accepted {json.dumps(A['styles'][k])} made {json.dumps(B['styles'][k])}")
    def sh(s): return {x: s[x] for x in ("a", "b", "src", "view", "effects", "enter", "cutouts") if s.get(x)}
    for k in range(max(len(A["shots"]), len(B["shots"]))):
        a = A["shots"][k] if k < len(A["shots"]) else None; b = B["shots"][k] if k < len(B["shots"]) else None
        if a and b and json.dumps(sh(a), sort_keys=True) == json.dumps(sh(b), sort_keys=True): continue
        L.append(f"shot {k + 1}: accepted {json.dumps(sh(a)) if a else '-'}\n   made {json.dumps(sh(b)) if b else '-'}")
    tk = lambda t: (t["a"], t["text"], t.get("style"))
    for t in A["texts"]:
        if not any(tk(t) == tk(u) for u in B["texts"]): L.append(f"text missing or different: {json.dumps(t, ensure_ascii=False)}")
    for u in B["texts"]:
        if not any(tk(t) == tk(u) for t in A["texts"]): L.append(f"text made but not accepted: {json.dumps(u, ensure_ascii=False)}")
    sa = sorted((s["a"], s["resource"]) for s in A["sounds"]); sb = sorted((s["a"], s["resource"]) for s in B["sounds"])
    if sa != sb: L.append(f"sounds accepted {sa}\n   made {sb}")
    return "\n".join(L[:n])[:7000]

# ---------- create: the state a page sees (create.json) ----------
STEPS = [("gather", "Reading the examples, the style and your words"), ("take_apart", "Taking the examples apart into the parts a video is made of"),
         ("test", "Rebuilding the examples from those parts to check them"), ("who", "Finding the cheapest model that does each job well enough"), ("save", "Saving the skill file")]
def _creator(name): return safe.Lock(os.path.join(LOCKS, f"create_{_slug(name)}.lock")).holder()
def status(name):
    """create.json, corrected: a creator that was killed (app or PC closed) is "stopped", never "working" for ever"""
    f = formats.home(_slug(name), "create.json"); st = safe.read_json(f) if os.path.isfile(f) else None
    if isinstance(st, dict) and st.get("state") == "working" and not _creator(name):
        for x in st.get("steps") or []:
            if x.get("state") == "working": x["state"] = "waiting"; x["note"] = "stopped in the middle (the app or the PC was closed): Go on does this step again"
        st.update(state="stopped", note="The creator was stopped in the middle. Go on starts the unfinished step again; finished steps are kept.", updated=now())
        try: formats.write(_slug(name), "create.json", st)
        except OSError: pass
    return st if isinstance(st, dict) else None
def stop(name, run=None):
    """asks a creation (or, with run = its id, a run) to stop after its current step -> {stopped}"""
    name = _slug(name)
    if run is not None:
        r = safe.read_json(formats.home(name, "runs", _ex(run), "run.json"))
        if not r or r.get("state") not in ("working", "limit"): return {"stopped": False}
        formats.write(name, f"runs/{_ex(run)}/stop.json", {"when": now()})
        if r.get("state") == "limit" or not safe.alive(r.get("pid")): r["state"] = "stopped"; formats.write(name, f"runs/{_ex(run)}/run.json", r)
        return {"stopped": True}
    st = status(name)
    if not st or st.get("state") not in ("working", "waiting", "limit", "over"): return {"stopped": False}
    if st.get("state") == "working": formats.write(name, "create/stop.json", {"when": now()})
    else: st["state"] = "stopped"; formats.write(name, "create.json", st)
    return {"stopped": True}
def go_on(name):
    """a creation that stopped, failed, waits for the limit or went over its estimate is made ready to go on (finished steps are kept) -> create.json"""
    st = status(name)
    if st and st.get("steps") and st.get("state") in ("failed", "stopped", "limit", "over"):
        if st["state"] == "over": st["cap"] = round(float(st.get("cost") or 0) + float((st.get("estimate") or {}).get("high") or 0), 2)     # the owner said go on: one more estimate's worth
        for x in st["steps"]:
            if x.get("state") in ("failed", "limit"): x["state"] = "waiting"
        st["state"] = "waiting"; st.pop("asks", None); st.pop("until", None); st.pop("until_at", None); formats.write(name, "create.json", st)
    return st
def kind_of(videos, examples, words):
    return "full" if examples else "learning" if videos else "rules" if words else None
def flagship_price(examples=()):
    """one video made by the flagship in a fresh chat: the examples' own diaries, else the measured $1.3-2.4"""
    return 2.2
def estimate(videos, examples, words):
    """the plan: the steps, what each may cost (from the measured table, skills/costs.json), and why"""
    k = kind_of(videos, examples, words); new_videos = [v for v in videos if not _style_folder(v)]; ne = max(1, len(examples))
    cost = {i: (0.0, 0.0) for i, _ in STEPS}; why = []; src = set()
    def p(step, model=None, n=1):
        lo, hi, f = price(step, model, n); src.add(f); return lo, hi
    if new_videos: cost["gather"] = p("reader", None, len(new_videos)); why.append(f"{len(new_videos)} finished video{'s' if len(new_videos) != 1 else ''} watched by helper models")
    if k == "full":
        cost["take_apart"] = p("take_apart", "opus"); cost["test"] = (0.0, p("fix", "opus", 2)[1])
        R = [p("replay_beats", m, ne) for m in ("opus", "sonnet", "haiku")]; cost["who"] = (sum(x[0] for x in R), 2 * sum(x[1] for x in R))
        why.append(f"Opus takes {len(examples)} example{'s' if len(examples) != 1 else ''} apart once; code then checks for free that the parts rebuild them, and only what does not match goes back to Opus (at most twice); cheaper models then write the examples again to find the cheapest one that is good enough")
    elif k == "learning": cost["take_apart"] = p("learning", "opus"); why.append("a temporary skill from the style: Opus writes a first guess of the jobs and the instruction the flagship follows")
    elif k == "rules": why.append("your words become rules marked sure, by code: nothing to pay")
    if k in ("full", "learning"): cost["save"] = p("material", "haiku")
    full = k == "full"; fl = flagship_price(examples); wl, wh = p("write", "opus"); cl, ch = p("crew", None); sk = round((wl + wh) / 2 + (cl + ch) / 2, 3) if full else fl
    mid = sum(a + b for a, b in cost.values()) / 2; first = 0.0 if full or k is None else 2 * fl
    money = {"so_far": 0.0, "to_come": round(mid + first, 2), "video": {"flagship": fl, "skill": sk if full else None},
             "pays_back_after": (int(-(-(mid + first) // max(0.01, fl - sk))) if full else None),
             "note": "the first two videos by the flagship, about $" + f"{fl:.2f}" + " each, are still to come" if not full else "the examples were made already",
             "from": "measured" if src == {"measured"} or not src else "measured where known, else a first guess" if "measured" in src else "first guess"}
    steps = [{"id": i, "title": t, "state": "waiting", "cost": 0.0, "note": "", "may_cost": [round(cost[i][0], 2), round(cost[i][1], 2)]} for i, t in STEPS]
    if k != "full":
        for x in steps:
            if x["id"] in ("test", "who"): x["state"] = "skipped"; x["note"] = "needs an example made in the app"
    return {"kind": k, "steps": steps, "estimate": {"low": round(sum(a for a, _ in cost.values()), 2), "high": round(sum(b for _, b in cost.values()), 2), "why": "; ".join(why) or "nothing to pay", **money}}
def _style_folder(v):
    v = str(v); return os.path.isdir(v) and os.path.isfile(os.path.join(v, "style.json"))
def buildable(name):
    """a skill that is still learning (or rules only) is BUILT under its own name from its kept first videos: the same file, a new version"""
    try: return _has(name) and show(name).get("state") in ("learning", "rules")
    except (OSError, ValueError, SkillError): return False
def create(name, about, videos=(), examples=(), words="", go=False, title=None):
    """go=False: the plan and the cost, nothing paid; go=True: the creator starts in the background (or goes on where it stopped)"""
    name = _slug(name); videos, examples = [str(v) for v in videos or ()], [str(e) for e in examples or ()]
    if go and _creator(name): h = _creator(name); return {"job": name, "pid": h.get("pid"), "already": True, "command": []}
    if not (videos or examples or (words or "").strip()):
        old = safe.read_json(formats.home(name, "create", "args.json"))
        if not old: raise SkillError("a skill is made from finished videos, examples made in the app, or your own words: give at least one")
        about, videos, examples, words, title = old["about"], old["videos"], old["examples"], old["words"], old.get("title")
    if _has(name) and (status(name) or {}).get("state") in ("done", None) and not go and not (examples and buildable(name)): raise SkillError(f"there is a skill '{name}' already: choose another name")
    os.makedirs(formats.home(name), exist_ok=True); args = {"name": name, "about": about, "videos": videos, "examples": examples, "words": words, "title": title}
    formats.write(name, "create/args.json", args); cmd = [sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(TOOLS, "skill_create.py"), name, "--go"]
    st = go_on(name) if go else status(name)
    if not go and st and st.get("state") == "done" and examples and buildable(name): st = None      # the learning creation is over: the build is a new plan
    if not st or not st.get("steps"):
        e = estimate(videos, examples, words); st = {"name": name, "state": "waiting", "steps": e["steps"], "estimate": e["estimate"], "file": None, "cost": 0.0, "kind": e["kind"], "started": None, "updated": now()}
        formats.write(name, "create.json", st)
    if not go: return {"name": name, "plan": {"steps": st["steps"], "estimate": st["estimate"]}, "command": cmd}
    log = _open(formats.home(name, "create", "log.txt"), "a", encoding="utf-8")
    p = subprocess.Popen(cmd, cwd=APP, stdout=log, stderr=subprocess.STDOUT, env={**os.environ, "PYTHONIOENCODING": "utf-8"}, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return {"job": name, "pid": p.pid, "command": cmd}
RUN_LOCK = os.path.join(LOCKS, "run.lock")
def busy():
    """the video being made now (one at a time: the app has one crew runner) -> {skill, run, since, pid} or None"""
    h = safe.Lock(RUN_LOCK).holder()
    if not h: return None
    m = re.match(r"skill (\S+) run (\S+)", str(h.get("what") or "")); return {"skill": m[1] if m else None, "run": m[2] if m else None, "since": h.get("since"), "pid": h.get("pid")}
def runs(name):
    """every run of the skill (run.json), newest first; a run whose process is gone is "stopped", never "working" for ever"""
    out = []
    for f in sorted(glob.glob(formats.home(_slug(name), "runs", "*", "run.json")), reverse=True):
        r = safe.read_json(f)
        if not isinstance(r, dict): continue
        if r.get("state") == "working" and not safe.alive(r.get("pid")):
            r.update(state="stopped", note="stopped in the middle (the app or the PC was closed): Go on makes it from the last finished step")
            try: safe.write_json(f, r)
            except OSError: pass
        out.append(r)
    return out
def flagship_for(name, files):
    """{n, video} when one of the files is the RECORDING of a kept first video that has its exported video (examples/<n>/video.mp4): a video
    the skill makes from it can be compared with the flagship's. The recording is the example's largest video file (reaction clips are small)"""
    try: E = [e for e in private(name).get("examples") or [] if os.path.isfile(formats.home(_slug(name), "examples", _ex(e.get("name")), "video.mp4"))]
    except (OSError, ValueError, SkillError): return None
    norm = lambda f: os.path.normcase(os.path.abspath(str(f))); given = {norm(f) for f in files or []}
    def size(f):
        try: return os.path.getsize(f)
        except OSError: return -1
    for e in E:
        vids = [m for m in e.get("media") or [] if str(m).lower().endswith((".mp4", ".mov", ".mkv", ".webm", ".m4v")) and size(m) >= 0]
        if vids and norm(max(vids, key=size)) in given: return {"n": str(e.get("name")), "video": formats.home(_slug(name), "examples", _ex(e.get("name")), "video.mp4").replace("\\", "/")}
    return None
def run(name, input, go=False, resume=None):  # noqa: A002
    """input = {files, text, title} -> the plan (from the measured table), or the run started in the background; resume = a run id to go on with"""
    d = show(name)
    if wf(d): return wf_run(name, d, input, go, resume)
    cmd = [sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(TOOLS, "skill_run.py"), name, "--text", input.get("text", ""), "--title", input.get("title") or d.get("title", name)]
    for f in input.get("files") or []: cmd += ["--file", f]
    who_ = str((d.get("writer") or {}).get("who", "opus")); who_ = who_ if who_ in MODELS else "opus"
    wl, wh, f1 = price("write", who_); cl, ch, f2 = price("crew")
    lo, hi = round(wl + cl, 3), round(2 * wh + ch, 3)
    plan = {"steps": [{"id": "write", "title": f"{who_.capitalize()} writes the list of moments of the video", "low": wl, "cost": round(2 * wh, 3)}, {"id": "find", "title": "Finding things on screen", "low": 0, "cost": 0},
                      {"id": "build", "title": "Building the video", "low": cl, "cost": ch}, {"id": "check", "title": "Checking the video", "low": 0, "cost": 0}],
            "estimate": {"low": lo, "high": hi, "from": "measured" if "measured" in (f1, f2) else "first guess",
                         "why": "what this step really cost on this PC (the edit list may be written twice when code finds problems); finding, building and checking are done by code"}}
    if d.get("state") in ("learning", "rules"): plan["note"] = "This skill is still learning: the chat's Claude makes this video by its style and rules."
    fl = flagship_for(name, input.get("files") or [])
    if fl and d.get("state") == "ready":                                        # the recording of a kept first video: the skill's video is compared blind with the flagship's (this is what proves a skill)
        jl, jh, f3 = price("judge_pair", None, 4); plan["steps"].append({"id": "judge", "title": "Comparing it blind with your first video of the same recording (two judges, both orders)", "low": jl, "cost": jh})
        plan["estimate"].update(low=round(lo + jl, 3), high=round(hi + jh, 3)); plan["note"] = f"This is the recording of first video {fl['n']}: the new video is compared with it, which proves the skill (or asks you)."; plan["against"] = fl["video"]
    snd = d.get("sound") or {}
    if snd.get("voice") or snd.get("music") or snd.get("effects"):              # the sound: the voice file, the voices (by characters), what the resources lack
        import skill_sound, resources, credits as C
        vw = (snd.get("voice") or {}).get("writer", "haiku"); vl, vh, _ = price("voice_writer", vw) if vw else (0.0, 0.0, "code")
        chars = len(str(input.get("text") or "")) or 600; vd = C.voice_dollars(chars) if snd.get("voice") else 0.0
        miss = skill_sound.needs(d, _slug(name)); fl, fh, _ = price("finder", "haiku", 3 * len(miss)) if miss else (0.0, 0.0, "")
        plan["steps"].insert(2, {"id": "sound", "title": "The sound: " + ", ".join(x for x in ("the voice file and the voices" if snd.get("voice") else "", f"fetching {len(miss)} missing resource(s)" if miss else "", "music and effects from the resources") if x),
                                 "low": round(vl + vd * 0.5 + fl, 4), "cost": round(2 * vh + vd + fh, 4), "voice_chars": chars if snd.get("voice") else 0})
        plan["steps"].append({"id": "sound_check", "title": "Checking the sound by measurement and speech-to-text (nobody but you can hear it)", "low": 0, "cost": 0})
        plan["estimate"]["low"] = round(plan["estimate"]["low"] + vl + fl, 4); plan["estimate"]["high"] = round(plan["estimate"]["high"] + 2 * vh + vd + fh, 4)
        plan["allowance"] = resources.allowance(_slug(name))
    import credits as C
    plan = C.add_credits(plan)
    if not go: return {"plan": plan, "command": cmd}
    b = busy()
    if b: return {"busy": b, "plan": plan}
    cmd.append("--go")
    if resume: cmd += ["--resume", _ex(resume)]
    os.makedirs(formats.home(_slug(name), "runs"), exist_ok=True)
    p = subprocess.Popen(cmd, cwd=APP, stdout=_open(formats.home(_slug(name), "runs", "last_log.txt"), "w", encoding="utf-8"), stderr=subprocess.STDOUT, env={**os.environ, "PYTHONIOENCODING": "utf-8"}, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return {"job": f"{name}-run", "pid": p.pid, "command": cmd}

# ---------- learn: one note from the owner ----------
LEARN = ("You keep a video SKILL up to date: JSON data (no code) that says how the app makes one kind of video. The owner gave a note. "
         "Change ONLY what the note touches: the writer's instruction, a job's text, a beat kind, a piece (its calls), the frame (styles and calls before/after the beats), a constant, or a check. Keep everything else exactly as it is. "
         "Pieces are lists of the app's edit calls; a string \"=expr\" is an expression, \"${expr}\" puts a value inside a text; {\"if\": expr} keeps a call only when true; {\"each\": expr} repeats it (item, n). "
         "Answer with JSON only: {\"rule\": \"the note as one short rule in plain words\", \"changes\": {\"writer\": {...whole new writer...} or absent, "
         "\"jobs\": {\"<id>\": {...whole new job...}}, \"beats\": {\"<kind>\": {...whole new kind...}}, \"pieces\": {\"<name>\": {...whole new piece...}}, \"frame\": {...whole new frame...} or absent, \"consts\": {...whole new consts...} or absent, \"checks\": [...whole new list...] or absent}, "
         "\"touched\": [\"writer\" | \"jobs.<id>\" | \"beats.<kind>\" | \"pieces.<name>\" | \"checks\"], \"why\": \"one sentence\"}")
def learn(name, note, scope="from now on", model="opus"):
    d = show(name); rule = {"id": f"r{len(d.get('rules', [])) + 1}", "rule": note, "scope": scope, "jobs": [], "sure": "sure", "source": {"note": note, "how": "owner"}, "added": now(), "active": True}
    if scope != "from now on":
        d = change(name, lambda c: c.setdefault("rules", []).append({**rule, "id": f"r{len(c.get('rules') or []) + 1}"}), f"a note for this video only: {note[:80]}"); return {"version": d["version"], "changed": [], "check": {"ok": True, "why": "nothing built changed"}, "cost": 0.0, "file": _file_of(name)}
    part = {k: d.get(k) for k in ("writer", "jobs", "beats", "pieces", "checks", "frame", "consts")}
    a, w = ask(f"learn {name}", model, "You change JSON data carefully and minimally.", LEARN + "\n\nTHE NOTE\n" + note + "\n\nTHE SKILL (the parts you may change)\n" + json.dumps(part, ensure_ascii=False), effort="low", step="learn")
    try: o = json_in(a); ch = o.get("changes") or {}
    except ValueError: return {"version": d.get("version"), "changed": [], "check": {"ok": False, "why": "the answer could not be read"}, "cost": w, "file": _file_of(name)}
    before = {n: (compare(name, d, n, b) or {}).get("score") for n, b in _example_beats(name).items()}
    new = copy.deepcopy(d)
    if isinstance(ch.get("writer"), dict): new["writer"] = ch["writer"]
    for sec in ("jobs",):
        for k, v in (ch.get(sec) or {}).items():
            J = new.setdefault("jobs", []); i = next((x for x, j in enumerate(J) if j.get("id") == k), None)
            if i is None: J.append({"id": k, **v})
            else: J[i] = {**J[i], **v, "id": k}
    for sec in ("beats", "pieces"):
        for k, v in (ch.get(sec) or {}).items(): new.setdefault(sec, {})[k] = v
    if isinstance(ch.get("checks"), _list): new["checks"] = ch["checks"]
    for k in ("frame", "consts"):
        if isinstance(ch.get(k), dict): new[k] = ch[k]
    after = {n: (compare(name, new, n, b) or {}).get("score") for n, b in _example_beats(name).items()}
    broke = [n for n in after if before.get(n) is not None and (after[n] is None or after[n] < before[n] - 2.5 and not ch.get("pieces"))]
    rule.update(rule=o.get("rule") or note, jobs=o.get("touched") or [], source={**rule["source"], "why": o.get("why", "")})
    try: validate({**new, "skill": 1, "name": name}, "the change")
    except SkillError as e: return {"version": d.get("version"), "changed": [], "check": {"ok": False, "why": f"the change was not taken: {e}"}, "cost": w, "file": _file_of(name)}
    def apply(cur):
        for k in ("writer", "jobs", "beats", "pieces", "checks", "frame", "consts"):
            if k in new: cur[k] = new[k]
        cur.setdefault("rules", []).append({**rule, "id": f"r{len(cur.get('rules') or []) + 1}"})
    new = change(name, apply, f"from now on: {(o.get('rule') or note)[:80]}", w)
    return {"version": new["version"], "changed": o.get("touched") or [], "check": {"ok": not broke, "why": f"the examples rebuilt from their beats: before {before}, after {after} (0-10; a note that changes the look moves them on purpose)"},
            "cost": round(w, 4), "file": _file_of(name)}
def _example_beats(name): return example_beats(name)

# ==================== a WORKFLOW of agents in the skill (the owner's own design) ====================
# One skill file may hold `workflow`: its agents (instructions, model, effort, tools), its stages in order - a stage of crew steps (who needs
# what, steps done by code, one agent per part, send-backs), a STOP for the owner ("he approves the script", "he records the side footage")
# or a service step (the voice) - and per job: the model now, a draft model, how far it is proven, the measured credits and seconds, its
# try-outs. Data only. The crew engine runs it (engine/crew.py loads `crew_parts()`), so there is one engine, not two. A workflow is signed
# with this PC's key when the app itself writes it (adopt, the owner's changes on the canvas): one from elsewhere, or edited by hand,
# is shown but never run until it is adopted here again.
WF_STEP_KEYS = {"id", "title", "about", "agent", "code", "needs", "each", "only", "gives", "back_to", "rounds", "task", "hears", "makes", "file", "what", "tell", "skip_if", "model_file", "uses"}
WF_STOP_KINDS = ("approve", "record", "look", "other"); WF_SERVICES = ("voice",); WF_PROOF = ("not tested", "tested alone", "whole video")
WF_GIVEN = ("folder", "recording", "state", "script", "example", "idea", "music", "plan", "title")      # what an input may be handed to the crew as
def wf(d):
    """the skill's workflow, or None"""
    w = (d or {}).get("workflow"); return w if isinstance(w, dict) and w.get("stages") else None
def _wid(x): return isinstance(x, str) and bool(re.fullmatch(r"[a-z0-9_]{1,40}", x))
def wf_check(w, where="the file"):
    """the shape of a workflow, in plain words when it is wrong"""
    def bad(m): raise SkillError(f"the workflow of this skill: {m} ({where})")
    A, S, J = w.get("agents") or {}, w.get("stages") or [], w.get("jobs") or {}
    if not isinstance(A, dict) or not isinstance(S, _list) or not isinstance(J, dict): bad("agents and jobs must be objects, stages a list")
    for i, a in A.items():
        if not _wid(i) or not isinstance(a, dict): bad(f"the agent '{i}' is not well formed")
        if a.get("model") not in MODELS: bad(f"the agent '{i}' has the model '{a.get('model')}' ({', '.join(MODELS)})")
        if a.get("effort", "low") not in ("low", "medium", "high"): bad(f"the agent '{i}' has an effort the app does not know")
        if not isinstance(a.get("tools") or [], _list) or any(t not in ("edit", "look") for t in a.get("tools") or []): bad(f"the agent '{i}' may only have the tools edit and look")
        if not isinstance(a.get("prompt"), str) or not a["prompt"].strip() or len(a["prompt"]) > 60000: bad(f"the agent '{i}' has no instructions, or too long ones")
    seen = set()
    for st in S:
        if not isinstance(st, dict) or not _wid(st.get("id")) or st["id"] in seen: bad("every stage needs an id of its own (a-z, 0-9, _)")
        seen.add(st["id"])
        if st.get("stop") is not None:
            sp = st["stop"]
            if not isinstance(sp, dict) or sp.get("kind") not in WF_STOP_KINDS or not str(sp.get("asks") or "").strip(): bad(f"the stop '{st['id']}' needs a kind ({', '.join(WF_STOP_KINDS)}) and what it asks")
            continue
        if st.get("service") is not None:
            sv = st["service"]
            if not isinstance(sv, dict) or sv.get("name") not in WF_SERVICES: bad(f"the service step '{st['id']}' names a service the app does not have")
            continue
        steps = st.get("steps")
        if not isinstance(steps, _list) or not steps: bad(f"the stage '{st['id']}' has no steps")
        ids = [x.get("id") for x in steps if isinstance(x, dict)]
        for x in steps:
            if not isinstance(x, dict) or not _wid(x.get("id")): bad(f"a step of '{st['id']}' has no id")
            extra = set(x) - WF_STEP_KEYS
            if extra: bad(f"the step '{st['id']}/{x['id']}' holds what a step may not hold: {', '.join(sorted(extra))}")
            if bool(x.get("agent")) == bool(x.get("code")): bad(f"the step '{st['id']}/{x['id']}' must be done by one agent or by code")
            if x.get("agent") and x["agent"] not in A: bad(f"the step '{st['id']}/{x['id']}' names the agent '{x['agent']}', which the workflow does not hold")
            if x.get("code") and not _wid(x["code"]): bad(f"the step '{st['id']}/{x['id']}' names a code that is not a plain name")
            if any(n not in ids for n in x.get("needs") or []) or (x.get("back_to") and x["back_to"] not in ids): bad(f"the step '{st['id']}/{x['id']}' needs or sends back to a step that is not in its stage")
            if x.get("file") is not None and (not isinstance(x["file"], str) or PATHLIKE.search(x["file"]) or os.path.isabs(x["file"])): bad("a step may only name a file inside the video's own folder")
    for k, j in J.items():
        if not isinstance(j, dict): bad(f"the job '{k}' is not an object")
        if j.get("model") is not None and j["model"] not in MODELS: bad(f"the job '{k}' has a model the app does not know")
        if (j.get("draft") or {}).get("model") not in (None,) + MODELS: bad(f"the draft of '{k}' has a model the app does not know")
        if j.get("proven") not in (None,) + WF_PROOF: bad(f"the job '{k}' says it is proven as '{j.get('proven')}'")
        if any(m not in MODELS for m in j.get("trying") or []): bad(f"the job '{k}' tries a model the app does not know")
    for r in w.get("resources") or []:
        if not isinstance(r, dict) or not _wid(r.get("id")) or (r.get("app") is not None and (PATHLIKE.search(str(r["app"])) or os.path.isabs(str(r["app"])))): bad("a resource needs an id, and may name only a folder inside the app")
    def walk(x, at):
        if isinstance(x, str) and PATHLIKE.search(x): bad(f"'{at}' names a file or folder outside the app: a workflow names no paths")
        if isinstance(x, dict): [walk(v, f"{at}.{k}") for k, v in x.items()]
        elif isinstance(x, _list): [walk(v, at) for v in x]
    walk({k: v for k, v in w.items() if k != "agents"}, "workflow")
    return w
def wf_digest(w): return hashlib.sha1(json.dumps({"agents": w.get("agents"), "stages": w.get("stages"), "resources": w.get("resources")}, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
def wf_trusted(w, priv): return _ok(((priv or {}).get("workflow") or {}).get("sig"), "workflow", wf_digest(w))
def _wf_put(name, d, why, cost=0.0):
    """write the skill with its workflow signed by this PC (only the app's own code calls this)"""
    with _locked(name):
        p = private(name) if _has(name) else {"examples": [], "material": {}}
        p["workflow"] = {"sig": _sig("workflow", wf_digest(d["workflow"])), "when": now()}
        d["workflow"].pop("trusted", None); return _put(name, d, why, cost, private_part=p)
def job_keys(w):
    """every job of a workflow in order: (key "stage/step", stage, step) for agent and code steps, (stage id, stage, None) for stops and services"""
    out = []
    for st in w.get("stages") or []:
        if st.get("steps"): out += [(f"{st['id']}/{x['id']}", st, x) for x in st["steps"]]
        else: out.append((st["id"], st, None))
    return out
def job_model(w, key):
    """the model a job runs with now: the proven choice of the job, else its agent's own"""
    st, x = next(((s, x) for k, s, x in job_keys(w) if k == key), (None, None))
    if not x or not x.get("agent"): return None
    return ((w.get("jobs") or {}).get(key) or {}).get("model") or (w.get("agents") or {}).get(x["agent"], {}).get("model")
def wf_flow_id(n, stage, variant=None): return f"sk__{n}__{stage}" + (f"__try__{variant[0].replace('/', '_')}__{variant[1]}" if variant else "")
def wf_agent_id(n, stage, step, model): return f"sk__{n}__{stage}__{step}__{model}"
_PARTS = {"key": None, "v": None}
def crew_parts():
    """the agents and flows that the skills' workflows hold, in the crew's own form (engine/crew.py adds them to its own). Only signed workflows.
    -> {"agents": [{id, title, about, model, effort, tools ("edit, look"), prompt, made_by: "skill", skill}], "flows": [{id, name, about, steps, skill, stage, video?}]}"""
    key = tuple((n, os.path.getmtime(f)) for n in names() if (f := _file_of(n)))
    if _PARTS["key"] == key: return copy.deepcopy(_PARTS["v"])
    agents, flows, seen = [], [], set()
    for n in names():
        try: raw = _read(_file_of(n))
        except SkillError: continue
        w = raw.get("workflow")
        if not isinstance(w, dict) or not w.get("stages") or not wf_trusted(w, raw.get("private")): continue
        A, J = w.get("agents") or {}, w.get("jobs") or {}
        for st in w["stages"]:
            if not st.get("steps"): continue
            for v in [None] + [(k, m) for k, j in J.items() if k.startswith(st["id"] + "/") for m in j.get("trying") or []]:
                steps = []
                for x in st["steps"]:
                    y = {k: copy.deepcopy(val) for k, val in x.items() if k != "uses"}
                    if x.get("agent"):
                        jk = f"{st['id']}/{x['id']}"; a = A[x["agent"]]; model = (v[1] if v and v[0] == jk else None) or (J.get(jk) or {}).get("model") or a["model"]
                        y["agent"] = aid = wf_agent_id(n, st["id"], x["id"], model)
                        if aid not in seen:
                            seen.add(aid); agents.append({"id": aid, "title": a.get("title") or x["agent"], "about": a.get("about") or "", "model": model, "effort": a.get("effort", "low"), "tools": ", ".join(a.get("tools") or []), "prompt": a["prompt"], "made_by": "skill", "skill": n})
                    steps.append(y)
                flows.append({"id": wf_flow_id(n, st["id"], v), "name": f"{raw.get('title') or n}: {st.get('title') or st['id']}" + (f" (try-out: {v[1].capitalize()} for {v[0]})" if v else ""), "about": st.get("about") or "",
                              "needs_from_you": "", "made_by": "skill", "skill": n, "stage": st["id"], **({"video": False} if st.get("video") is False else {}), "steps": steps})
    _PARTS.update(key=key, v={"agents": agents, "flows": flows}); return copy.deepcopy(_PARTS["v"])

# ---------- adopt: crew flows (crew/flows/*.json, crew/agents/*.md) -> one skill with their agents; again = updated, what the skill learnt is kept ----------
CREW = os.path.join(APP, "crew")
def _crew_agent(i):
    f = os.path.join(CREW, "agents", f"{i}.md")
    s = _open(f, encoding="utf-8-sig").read().replace("\r\n", "\n"); m = re.match(r"\s*---\n(.*?)\n---\n(.*)", s, re.S)
    if not m: raise SkillError(f"the agent {i} has no header (crew/agents/{i}.md)")
    a = {"title": "", "about": "", "model": "sonnet", "effort": "low", "tools": ""}
    for l in m[1].splitlines(): k, _, v = l.partition(":"); a[k.strip()] = v.strip()
    return {"title": a["title"] or i, "about": a["about"], "model": a["model"] if a["model"] in MODELS else "sonnet", "effort": a["effort"] if a["effort"] in ("low", "medium", "high") else "low",
            "tools": [t.strip() for t in a["tools"].split(",") if t.strip() in ("edit", "look")], "prompt": m[2].strip(), "from": f"crew/agents/{i}.md", "hash": hashlib.sha1(m[2].strip().encode("utf-8")).hexdigest()[:12]}
# the owner's Among Us workflow (OWNER DESIGN.md): which crew flows, in which order, and where he is asked. Data for adopt_workflow, nothing else
AMONG_US = {
    "title": "Among Us Short (your workflow)", "workflow_about": "The owner's own workflow (his design of 2026-12-20): crew stages, stops for him, the voice service. Run by the crew engine.",
    "about": "A Short from one Among Us recording: a script writer picks the cuts and asks for side footage, you approve, the voice comes first, then the allocator, effects, animations, captions and music, a fit check and a rater. You are asked at every stop.",
    "needs": [{"id": "recording", "what": "the analyzed recording (its '- state.md' beside it)", "kind": "video", "required": True, "given_as": "recording"},
              {"id": "folder", "what": "the video's work folder (script, voice, side footage, audio go in it)", "kind": "folder", "required": True, "given_as": "folder"}],
    "resources": [{"id": "stickers", "what": "Stickers and memes", "held": ["picture"], "tags_not": ["animkit"], "why": "place lays stickers that say what the sentence says (engine/stickers.py)"},
                  {"id": "anim", "what": "Animation pieces (in the game's look)", "held": ["picture"], "tags": ["animkit"], "why": "agent 3 names a piece of the kit instead of animating from scratch (engine/animkit.py)"},
                  {"id": "music", "what": "Background music", "held": ["music"], "or_input": "folder", "why": "music and sounds are laid by rule; the video's folder audio/ holds the music"}],
    "stages": [
        {"id": "script", "title": "Write the script", "flow": "write_short_script", "video": False, "done_when": "script/1 *.md", "given_words": "your approved script is in the folder already"},
        {"id": "approve_script", "title": "You approve the script", "stop": {"kind": "approve", "asks": "Read the script (script/1 - script to approve.md in the video's folder). Correct it, or say it is approved: nothing else starts before you do.", "gives": "the approved script", "given_asks": "A script is in the video's folder already (script/1 - script to approve.md): is it the one you approved? Say approved, or correct it first. Nothing is voiced or edited before you do."}},
        {"id": "side", "title": "What you must record", "flow": "side_footage", "video": False},
        {"id": "record_side", "title": "You record the side footage", "when": {"issues_in": "side"}, "stop": {"kind": "record", "asks": "Record the side footage listed in 'side footage/TO RECORD.txt' of the video's folder (your colour, the exact words) and put the clips in that folder; then say done. Or go without: those moments become animations.", "gives": "the side footage", "choices": ["done", "go without", "stop"], "on": {"go without": {"write": "side footage/go without.txt", "text": "go without"}}}, "uses": ["in:folder"]},
        {"id": "side_check", "title": "Is the side footage there", "flow": "side_footage", "video": False, "when": {"issues_in": "side"}, "must_be_clear": "record_side"},
        {"id": "voice", "title": "Write the voice file", "flow": "prepare_voice", "video": False, "done_when": "script/2*voice*.md", "given_words": "the voice file is in the folder already"},
        {"id": "voice_yes", "title": "You say yes to the voice", "done_when": "voice/line*.wav", "stop": {"kind": "approve", "asks": "Read the voice file (script/2 - voice.md). Say yes to record it: Google's voice is a paid service, about 17 credits for every 1,000 characters.", "gives": "your yes for the voice"}},
        {"id": "voice_record", "title": "Record the voice", "done_when": "voice/line*.wav", "given_words": "the takes are in the folder already: nothing to pay", "service": {"name": "voice", "file": "script/2 - voice.md", "into": "voice"}, "uses": ["service:voice", "in:folder"]},
        {"id": "video", "title": "Make the video", "flow": "make_short", "video": True},
        {"id": "look", "title": "You look at it", "stop": {"kind": "look", "asks": "Watch the video and read the rater's verdict (its record is in the folder 'records'). Say what to change, or accept it. Nothing is changed until you say so.", "gives": "your verdict"}}],
    "uses": {"script/read": ["in:recording"], "video/setup": ["in:recording", "in:folder"], "video/effects": ["res:stickers"], "video/animate": ["res:anim"], "video/finish": ["res:music"]},
}
def adopt_workflow(name="among_us_short", spec=None):
    """crew flows -> skills/<name>.skill with a workflow (agents copied from crew/agents/*.md). Adopting again takes the crew's new steps and
    instructions and KEEPS what the skill learnt: the model chosen per job, drafts, proofs, measured credits and seconds, try-outs, rules, history.
    A job whose agent's instructions changed since its proof is marked so. -> {name, file, did: adopted|updated, carried, not_carried, changed}"""
    spec = spec or AMONG_US; name = _slug(name); agents, stages, left, changed = {}, [], [], []
    for st in spec["stages"]:
        if st.get("flow"):
            fl = safe.read_json(os.path.join(CREW, "flows", st["flow"] + ".json"))
            if not isinstance(fl, dict) or not fl.get("steps"): raise SkillError(f"there is no crew flow '{st['flow']}' (crew/flows/{st['flow']}.json)")
            steps = []
            for s in fl["steps"]:
                y = {k: copy.deepcopy(v) for k, v in s.items() if k in WF_STEP_KEYS}; drop = sorted(set(s) - WF_STEP_KEYS)
                if drop: left.append(f"{st['id']}/{s.get('id')}: {', '.join(drop)}")
                if s.get("agent") and s["agent"] not in agents: agents[s["agent"]] = _crew_agent(s["agent"])
                u = spec.get("uses", {}).get(f"{st['id']}/{s.get('id')}")
                if u: y["uses"] = _list(u)
                steps.append(y)
            stages.append({"id": st["id"], "title": st.get("title") or fl.get("name") or st["id"], "about": fl.get("about") or "", "from_flow": st["flow"], "video": st.get("video", fl.get("video", True)) is not False, "steps": steps, **{k: copy.deepcopy(st[k]) for k in WF_STAGE_MORE if k in st}})
            if stages[-1]["video"]: stages[-1].pop("video")
            else: stages[-1]["video"] = False
        elif st.get("steps"):                                                # a stage written in the spec itself, with the spec's own agents
            for x in st["steps"]:
                if x.get("agent") and x["agent"] not in agents:
                    a = (spec.get("agents") or {}).get(x["agent"])
                    if not isinstance(a, dict): raise SkillError(f"the step '{st['id']}/{x.get('id')}' names the agent '{x['agent']}', which the spec does not hold")
                    agents[x["agent"]] = {**copy.deepcopy(a), "hash": hashlib.sha1(str(a.get("prompt", "")).strip().encode("utf-8")).hexdigest()[:12]}
            stages.append(copy.deepcopy(st))
        else: stages.append(copy.deepcopy(st))
    old = show(name) if _has(name) else None; ow = wf(old) or {}
    jobs = copy.deepcopy(ow.get("jobs") or {})
    for i, a in agents.items():
        was = (ow.get("agents") or {}).get(i)
        if was and was.get("hash") != a["hash"]:
            changed.append(i)
            for k, st, x in job_keys({"stages": stages}):
                if x and x.get("agent") == i and k in jobs: jobs[k]["instructions_changed"] = now()
    keys = {k for k, _, _ in job_keys({"stages": stages})}
    for k, st, x in job_keys({"stages": stages}):
        if st.get("stop"): continue
        j = jobs.setdefault(k, {}); j.setdefault("proven", "not tested")
        crew_m = agents[x["agent"]]["model"] if x and x.get("agent") else None
        if j.get("proof"): continue                                           # a model a whole video proved is the skill's own: kept
        if j.get("model") and j["model"] != crew_m: j.setdefault("was", []).append({"model": j["model"], "until": now(), "why": "not proven in the skill; the crew's step is now " + (crew_m or "code")})
        if crew_m: j["model"] = crew_m
        else: j.pop("model", None)
    gone = [k for k in jobs if k not in keys]
    for k in gone: jobs[k]["gone"] = True
    w = {"about": spec.get("workflow_about") or "A workflow of agents: crew stages, stops for you, service steps. Run by the crew engine.", "from": _list(dict.fromkeys(s["flow"] for s in spec["stages"] if s.get("flow"))), "adopted": now(),
         "agents": agents, "stages": stages, "jobs": jobs, "resources": copy.deepcopy(spec.get("resources") or [])}
    wf_check(w, "the crew flows")
    if old:
        d = old; d["workflow"] = w; d["needs"] = copy.deepcopy(spec.get("needs") or []); why = "adopted again from the crew flows" + (f"; new instructions for {', '.join(changed)}" if changed else ""); did = "updated"
    else:
        d = {"skill": 1, "id": "s-" + uuid.uuid4().hex[:8], "name": name, "title": spec.get("title") or name, "about": spec.get("about") or "", "state": "ready", "note": "Made by a workflow of agents (the crew engine runs it); you are asked at every stop.",
             "version": 0, "made": now(), "video": {"shape": "short"}, "style": {"summary": "", "findings": [], "tryouts": []}, "needs": copy.deepcopy(spec.get("needs") or []), "writer": {}, "jobs": [], "checks": [],
             "judge": {"by": ["sonnet", "opus"], "fps": 2, "orders": 2}, "rules": [], "measured": {}, "examples": [], "history": [], "workflow": w}
        why = "adopted from the crew flows " + ", ".join(w["from"]); did = "adopted"
    validate({**d, "workflow": {k: v for k, v in w.items()}}, "the adopted workflow")
    _wf_put(name, d, why)
    return {"name": name, "file": _file_of(name), "did": did, "carried": [f"{len(agents)} agents", f"{len(stages)} stages ({sum(1 for s in stages if s.get('stop'))} stops for you)", "the models, proofs and costs learnt before" if old else "the agents' own models"],
            "not_carried": left, "changed": changed, "gone": gone}

# ---------- the owner's changes: a model per job is a DRAFT until a whole video proves it ----------
def set_job_model(name, key, model):
    """the owner picks a model for one job on the canvas: kept as a draft; the job runs with its proven model until a try-out holds on a whole video
    -> the job"""
    if model not in MODELS: raise SkillError(f"'{model}' is not a model of the app ({', '.join(MODELS)})")
    d = show(name); w = wf(d)
    if not w: raise SkillError("this skill has no workflow")
    if job_model(w, key) is None: raise SkillError(f"'{key}' is not a job done by an agent")
    j = w.setdefault("jobs", {}).setdefault(key, {})
    if model == job_model(w, key): j.pop("draft", None); why = f"{key}: the draft model was taken back"
    else: j["draft"] = {"model": model, "when": now(), "note": "a draft until a whole video proves it"}; why = f"{key}: draft model {model} (not proven yet)"
    _wf_put(name, d, why); return wf(show(name))["jobs"][key]
def job_measured(name, key, rec):
    """one run of one job into the skill: the last 10 per job ({run, model, credits, seconds, state, tryout?})"""
    def f(d):
        w = wf(d)
        if not w: return
        j = w.setdefault("jobs", {}).setdefault(key, {}); j["runs"] = (j.get("runs") or [])[-9:] + [rec]
        if not rec.get("tryout"): j["last"] = rec
    with _locked(name):
        d = show(name); f(d); _put(name, d, None)

# ---------- making a video with a workflow: the plan (from what each job really cost), the run (tools/skill_run.py), the stops, the try-outs ----------
def wf_given(d, files):
    """the files given for a video -> what the crew is handed ({folder, recording, ...}) by the skill's needs (`given_as`)"""
    g, ext = {}, {"video": (".mp4", ".mov", ".mkv", ".webm"), "audio": (".wav", ".mp3", ".m4a", ".ogg"), "picture": (".png", ".jpg", ".jpeg", ".webp"), "text": (".md", ".txt")}
    for nd in d.get("needs") or []:
        k = nd.get("given_as")
        if k not in WF_GIVEN: continue
        if nd.get("kind") == "folder": f = next((x for x in files if os.path.isdir(x)), None)
        else: f = next((x for x in files if os.path.isfile(x) and (not ext.get(nd.get("kind")) or str(x).lower().endswith(ext[nd["kind"]]))), None)
        if f: g[k] = os.path.abspath(f).replace("\\", "/")
    return g
def wf_job_price(w, key, model=None):
    """(low, high, from) of one job: its own measured runs with that model, else the measured table, else a first guess"""
    model = model or job_model(w, key); R = [r for r in ((w.get("jobs") or {}).get(key) or {}).get("runs") or [] if r.get("model") == model and isinstance(r.get("dollars"), (int, float)) and r.get("state") == "done"]
    if R: L = [r["dollars"] for r in R]; return round(min(L), 4), round(max(L), 4), "measured"
    return price("crew_job:" + str(model))
def stop_answer(name, rec, sid):
    """the owner's answer to a stop of a run: the choice, or None while it waits"""
    q = ((rec or {}).get("steps") or {}).get(sid, {}).get("queue")
    if not q: return None
    it = next((x for x in formats.queue(_slug(name)) if x.get("id") == q), None)
    return ((it or {}).get("answer") or {}).get("choice") if it else None
STOP_GO_ON = ("done", "approved", "yes", "accept", "go without")
WF_STAGE_MORE = ("done_when", "given_words", "skip_if_given", "when", "must_be_clear")      # what a stage may say beside its flow (checked in wf_check)
def wf_given_already(st, folder):
    """a stage or stop whose result is in the video's folder before it ran (`done_when`: a file pattern inside the folder) -> the file, or None"""
    pat = st.get("done_when")
    if not pat or not folder or PATHLIKE.search(str(pat)) or os.path.isabs(str(pat)) or ".." in str(pat): return None
    L = sorted(glob.glob(os.path.join(glob.escape(str(folder)), str(pat)))); return L[0].replace("\\", "/") if L else None
def wf_needed(st, rec):
    """a stage or stop with `when: {issues_in: <stage>}` is needed only when that stage of this run reported something to do"""
    w = st.get("when") or {}
    if not w.get("issues_in"): return True
    r = ((rec or {}).get("steps") or {}).get(w["issues_in"]) or {}
    return r.get("given") is None and sum(int(j.get("issues") or 0) for j in r.get("jobs") or []) > 0
def wf_plan(name, d, rec=None, start=None, folder=None):
    """the plan of what runs now, up to the next stop for the owner -> {steps, estimate, waits?}. What the video's folder holds already
    (`done_when`) is not made again; a stage or stop needed only `when` another reported something is said so"""
    w = wf(d); done = (rec or {}).get("steps") or {}; steps, lo, hi, waits = [], 0.0, 0.0, None; on = start is None
    folder = folder or ((rec or {}).get("given") or {}).get("folder"); given = {k for k, v in done.items() if v.get("given")}
    for st in w["stages"]:
        on = on or st["id"] == start
        if not on or (done.get(st["id"]) or {}).get("done"): continue
        f = wf_given_already(st, folder) if not done.get(st["id"]) else None
        if f or (st.get("skip_if_given") and st["skip_if_given"] in given):
            given.add(st["id"]); steps.append({"id": st["id"], "kind": "given", "title": f"Given already, not made again: {st.get('title') or st['id']}" + (f" ({st['given_words']})" if st.get("given_words") else ""), "low": 0.0, "cost": 0.0}); continue
        if rec is not None and st.get("when") and not wf_needed(st, rec) and (st["when"].get("issues_in") in done): continue
        maybe = bool(st.get("when")) and not (rec is not None and wf_needed(st, rec))
        if st.get("stop") and maybe: steps.append({"id": st["id"], "kind": "stop", "title": f"Only if needed, it waits for you: {st.get('title') or st['id']}", "asks": st["stop"]["asks"], "low": 0.0, "cost": 0.0}); continue
        if st.get("stop"):
            if (stop_answer(name, rec, st["id"]) or "") in STOP_GO_ON: continue
            steps.append({"id": st["id"], "kind": "stop", "title": f"Then it waits for you: {st.get('title') or st['id']}", "asks": st["stop"]["asks"], "low": 0.0, "cost": 0.0}); waits = st["id"]; break
        if st.get("service"):
            c = 0.0
            if st["service"]["name"] == "voice":
                import credits as C
                f = os.path.join(str((rec or {}).get("given", {}).get("folder") or ""), st["service"].get("file") or "")
                try: c = C.voice_dollars(len(_open(f, encoding="utf-8").read()) // 2)
                except (OSError, AttributeError): c = 0.03
            steps.append({"id": st["id"], "kind": "service", "title": st.get("title") or st["id"], "low": round(c * 0.8, 4), "cost": round(c, 4)}); lo += c * 0.8; hi += c; continue
        J = []; a = b = 0.0
        for x in st["steps"]:
            k = f"{st['id']}/{x['id']}"
            if not x.get("agent"): J.append({"key": k, "who": "code"}); continue
            l, h, fr = wf_job_price(w, k); many = 4 if x.get("each") else 1; rounds = 1 + int(x.get("rounds") or 0) if any(y.get("back_to") == x["id"] for y in st["steps"]) else 1
            a += l * many; b += h * many * rounds; J.append({"key": k, "who": job_model(w, k), "from": fr})
        steps.append({"id": st["id"], "kind": "crew", "title": st.get("title") or st["id"], "low": round(a, 4), "cost": round(b, 4), "jobs": J}); lo += a; hi += b
    return {"steps": steps, "estimate": {"low": round(lo, 3), "high": round(hi, 3), "from": "measured where a job ran before, else a first guess",
            "why": "each job's own runs with its model (parts counted as 4, a send-back as one more round); it stops at the next stop and waits for you"}, **({"waits": waits} if waits else {})}
def wf_run(name, d, input, go=False, resume=None):  # noqa: A002
    rec = safe.read_json(formats.home(_slug(name), "runs", _ex(resume), "run.json")) if resume else None
    cmd = [sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(TOOLS, "skill_run.py"), name, "--title", input.get("title") or d.get("title", name)]
    for f in input.get("files") or []: cmd += ["--file", f]
    import credits as C
    gv = (rec or {}).get("given") or {**wf_given(d, input.get("files") or []), **({"idea": str(input["text"])[:4000]} if str(input.get("text") or "").strip() else {})}
    plan = wf_plan(name, d, rec, folder=gv.get("folder")); plan["given"] = gv
    miss = [nd["what"] for nd in d.get("needs") or [] if nd.get("required", True) and nd.get("given_as") in WF_GIVEN and nd["given_as"] not in plan["given"]]
    if miss: plan["missing"] = miss; plan["note"] = "Not given yet: " + "; ".join(miss)
    if not (wf(d) or {}).get("trusted"): plan["note"] = "This workflow was not written by this app (another PC, or changed by hand): adopt it again here before it runs."
    plan = C.add_credits(plan)
    if not go: return {"plan": plan, "command": cmd}
    if plan.get("missing") or not wf(d).get("trusted"): raise SkillError(plan["note"])
    b = busy()
    if b: return {"busy": b, "plan": plan}
    cmd.append("--go")
    if resume: cmd += ["--resume", _ex(resume)]
    os.makedirs(formats.home(_slug(name), "runs"), exist_ok=True)
    p = subprocess.Popen(cmd, cwd=APP, stdout=_open(formats.home(_slug(name), "runs", "last_log.txt"), "w", encoding="utf-8"), stderr=subprocess.STDOUT, env={**os.environ, "PYTHONIOENCODING": "utf-8"}, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return {"job": f"{name}-run", "pid": p.pid, "command": cmd}
def tryout_plan(name, key, models, base):
    """try this job with these models: the job's stage again on the same inputs as the run `base`, once per model -> {plan, command}"""
    d = show(name); w = wf(d); models = [m for m in dict.fromkeys(models) if m]
    if not w or job_model(w, key) is None: raise SkillError(f"'{key}' is not a job done by an agent")
    if any(m not in MODELS for m in models) or not models: raise SkillError(f"try it with models of the app: {', '.join(MODELS)}")
    rec = safe.read_json(formats.home(_slug(name), "runs", _ex(base), "run.json")); st = key.split("/")[0]
    if not rec or not ((rec.get("steps") or {}).get(st) or {}).get("done"): raise SkillError("a try-out replays a job on the inputs of a video where its stage was done: choose such a video")
    S = next(s for s in w["stages"] if s["id"] == st); whole = S.get("video", True) is not False and bool(rec.get("video_file"))
    base_cost = sum(j.get("dollars") or 0 for j in rec["steps"][st].get("jobs") or [])
    steps = []
    for m in models:
        l, h, fr = wf_job_price(w, key, m); now_ = ((w["jobs"].get(key) or {}).get("last") or {}).get("dollars") or 0.0; rest = max(0.0, base_cost - now_)
        steps.append({"id": m, "title": f"{m.capitalize()} does '{key}': the stage '{S.get('title')}' again on the same inputs" + ("; then a blind compare of the two whole videos" if whole else " (scored by its checks; a whole video proves it later)"), "low": round(rest + l, 4), "cost": round(rest + h + (price("judge_pair", None, 4)[1] if whole else 0), 4)})
    import credits as C
    plan = C.add_credits({"steps": steps, "estimate": {"low": round(sum(x["low"] for x in steps), 3), "high": round(sum(x["cost"] for x in steps), 3), "from": "the stage's cost in that video, with this job's own price per model"}, "whole": whole})
    return {"plan": plan, "command": [sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(TOOLS, "skill_run.py"), name, "--tryout", key, "--models", ",".join(models), "--base", _ex(base), "--go"]}
def tryout(name, key, models, base, go=False, judge=True):
    """go=False: the plan; go=True: the try-out starts in the background (the job's draft models are written into the file as `trying`, so the crew has them)"""
    p = tryout_plan(name, key, models, base)
    if not go: return p
    b = busy()
    if b: return {"busy": b, **p}
    cmd = p["command"] + ([] if judge else ["--no-judge"]); os.makedirs(formats.home(_slug(name), "runs"), exist_ok=True)
    pr = subprocess.Popen(cmd, cwd=APP, stdout=_open(formats.home(_slug(name), "runs", "last_tryout_log.txt"), "w", encoding="utf-8"), stderr=subprocess.STDOUT, env={**os.environ, "PYTHONIOENCODING": "utf-8"}, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return {"job": f"{name}-tryout", "pid": pr.pid, **p}
def tryout_result(name, key, t):
    """a try-out's result onto its job (the box shows it): {id, model, run, base, score, verdict: held|lost|waiting|alone, ...}. A verdict 'held' on a whole
    video makes the model the job's own (proven); the draft goes"""
    def f(d):
        w = wf(d); j = w["jobs"].setdefault(key, {}); T = [x for x in j.get("tryouts") or [] if x.get("id") != t["id"]]; j["tryouts"] = (T + [t])[-12:]
        if t.get("verdict") in ("held", "lost", "alone", "failed"): j["trying"] = [m for m in j.get("trying") or [] if m != t.get("model")] or None
        if j.get("trying") is None: j.pop("trying", None)
        if t.get("verdict") == "held" and t.get("whole"):
            j["model"] = t["model"]; j["proven"] = "whole video"; j["proof"] = {"how": t.get("by") or "judge", "when": now(), "tryout": t["id"]}
            if (j.get("draft") or {}).get("model") == t["model"]: j.pop("draft", None)
        elif t.get("verdict") in ("alone",) and j.get("proven") in (None, "not tested") and t.get("model") == j.get("model"): j["proven"] = "tested alone"
    with _locked(name):
        d = show(name); f(d); return _wf_put(name, d, f"try-out of {key} with {t.get('model')}: {t.get('verdict')}")
