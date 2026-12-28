# The older skills (format 1): one file each (Projects/<Name>/workflow.skill, JSON, data only). A skill is ONE workflow: its agents (each with its own skill text, the
# instructions the owner builds with that agent one-to-one), the links between them (the order of a run), its branches (like git: a
# branch holds only what differs from main; "up to main" writes it into main) and its history. The file is signed by this PC: a file
# changed outside the app opens but does not run. Every write is whole (a new file, then replaced) under the skill's lock.
import os, re, sys, json, time, glob, uuid, copy, hmac, hashlib, ctypes
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import safe, places
LOCKS = os.path.join(places.STATE, "locks"); KEYF = os.path.join(places.STATE if places.COPY else places.SHARED, "this PC.json")      # the locks and the key are the app's own: they do not travel with his workspace alone, only with the whole folder of the app. One key for the PC: a project copied from the test workspace into his is trusted there
MODELS = ("fable", "opus", "sonnet", "haiku"); EFFORTS = ("low", "medium", "high"); KEEP_HISTORY = 60; MAX_FILE = 4 << 20; MAIN = "main"
class SkillError(ValueError): pass
def now(): return time.strftime("%Y-%m-%d %H:%M")
def slug(name): return re.sub(r"[^a-z0-9_]+", "_", str(name).lower()).strip("_")[:60] or "skill"      # the name of its resources folder: "<slug> resources"
def clean_name(name):
    n = " ".join(str(name or "").replace("_", " ").split())[:60]
    if not n or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ()'&.,-]*", n) or n.endswith("."): raise SkillError("a skill's name is letters, numbers and spaces")
    return n
def clean_branch(b):
    b = " ".join(str(b or "").split())[:40]
    if not b or b.lower() == MAIN or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _.-]*", b): raise SkillError("a branch's name is letters, numbers and spaces (not 'main')")
    return b
def path(name): return places.project(clean_name(name), "workflow.skill")

# ---------- the signature: this PC's own key ----------
def _key():
    k = safe.read_json(KEYF)
    if not k:
        safe.write_json(KEYF, {"key": uuid.uuid4().hex + uuid.uuid4().hex, "note": "this PC's own key: it signs the skill files; never share it"}); k = safe.read_json(KEYF)
    return k["key"].encode()
def _body(d): return json.dumps({k: v for k, v in d.items() if k != "sig"}, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
def _sig(d): return hmac.new(_key(), _body(d).encode("utf-8"), hashlib.sha256).hexdigest()
def trusted(d): return isinstance(d.get("sig"), str) and hmac.compare_digest(d["sig"], _sig(d))

# ---------- the shape ----------
def validate(d, where="the file"):
    bad = lambda w: (_ for _ in ()).throw(SkillError(f"{where}: {w}"))
    if not isinstance(d, dict) or d.get("kind") != "workflow": bad("this is not a skill of this app (kind workflow)")
    A = d.get("agents")
    if not isinstance(A, list) or not all(isinstance(a, dict) and isinstance(a.get("id"), str) and re.fullmatch(r"[a-z][a-z0-9_]{0,39}", a["id"]) for a in A): bad("its agents are broken")
    ids = [a["id"] for a in A]
    if len(set(ids)) != len(ids): bad("two agents have the same id")
    for a in A:
        if a.get("model") not in MODELS: bad(f"the agent {a['id']} has a model the app does not know")
        if not isinstance(a.get("skill", ""), str): bad(f"the skill text of {a['id']} is not text")
    L = d.get("links")
    if not isinstance(L, list) or not all(isinstance(x, list) and len(x) == 2 and x[0] in ids and x[1] in ids for x in L): bad("its links are broken")
    if not isinstance(d.get("branches", {}), dict): bad("its branches are broken")
    for b, x in (d.get("branches") or {}).items():
        if not isinstance(x, dict) or not isinstance(x.get("changes", {}), dict): bad(f"the branch {b} is broken")
        for aid, c in (x.get("changes") or {}).items():
            if aid not in ids or not isinstance(c, dict) or ("model" in c and c["model"] not in MODELS) or ("skill" in c and not isinstance(c["skill"], str)): bad(f"the branch {b} changes {aid} wrongly")
    order(d)
    return d
def order(d):
    """the agents in the order of the links (a run goes this way); ties by their place on the grid, left to right -> [id]"""
    ids = [a["id"] for a in d["agents"]]; x = {a["id"]: (a.get("x") or 0, a.get("y") or 0) for a in d["agents"]}; before = {i: {a for a, b in d["links"] if b == i} for i in ids}; out = []
    while len(out) < len(ids):
        ready = sorted((i for i in ids if i not in out and before[i] <= set(out)), key=lambda i: x[i])
        if not ready: raise SkillError("its links go round in a circle")
        out.append(ready[0])
    return out

# ---------- reading and writing the file ----------
_HELD = {}
class _locked:
    """the skill's lock (re-entrant inside one process): no two writers interleave"""
    def __init__(self, name): self.name = slug(name)
    def __enter__(self):
        if _HELD.get(self.name): _HELD[self.name][1] += 1; return self
        L = safe.Lock(os.path.join(LOCKS, f"{self.name}.lock"), f"skill {self.name}").wait(60); _HELD[self.name] = [L, 1]; return self
    def __exit__(self, *a):
        h = _HELD[self.name]; h[1] -= 1
        if not h[1]: h[0].free(); del _HELD[self.name]
def read(name):
    """-> the skill as stored, with "trusted" (signed by this PC) and its "name" from the file name"""
    f = path(name)
    if not os.path.isfile(f): raise SkillError(f"there is no skill '{name}'")
    if os.path.getsize(f) > MAX_FILE: raise SkillError(f"the file of '{name}' is too large to be a skill")
    try: d = json.load(open(f, encoding="utf-8"))
    except (ValueError, UnicodeDecodeError) as e: raise SkillError(f"the file of '{name}' is broken ({type(e).__name__})")
    validate(d, os.path.basename(f)); ok = trusted(d); d.pop("sig", None); d["name"] = os.path.basename(os.path.dirname(f)); d["trusted"] = ok; return d
def write(name, d, did=None, **more):
    """the whole file, signed; `did` adds one line to its history"""
    d = copy.deepcopy(d); d.pop("trusted", None); d["name"] = clean_name(name); d["kind"] = "workflow"; d.setdefault("branches", {}); d.setdefault("history", [])
    if did: d["history"].append({"at": now(), "did": did, **more}); del d["history"][:-KEEP_HISTORY]
    validate(d); d["version"] = int(d.get("version") or 0) + 1; d["sig"] = _sig(d); f = path(name)
    os.makedirs(os.path.dirname(f), exist_ok=True); tmp = f"{f}.{uuid.uuid4().hex[:6]}.new"
    with open(tmp, "w", encoding="utf-8", newline="\n") as h: json.dump(d, h, ensure_ascii=False, indent=1)
    os.replace(tmp, f); return f.replace("\\", "/")
def change(name, fn, did=None, **more):
    """read, change with fn(d), write; all under the lock -> fn's answer"""
    with _locked(name):
        d = read(name)
        if not d["trusted"]: raise SkillError(f"the file of '{name}' was changed outside the app: open it again with the app (Skills) before you change it")
        r = fn(d); write(name, d, did, **more); return r
def names(): return sorted((n for n in places.projects() if os.path.isfile(places.project(n, "workflow.skill"))), key=str.lower)
def listing():
    out = []
    for n in names():
        try: d = read(n); out.append({"name": n, "file": path(n).replace("\\", "/"), "agents": len(d["agents"]), "branches": sorted(d.get("branches") or {}), "trusted": d["trusted"]})
        except (SkillError, OSError) as e: out.append({"name": n, "file": path(n).replace("\\", "/"), "agents": 0, "branches": [], "trusted": False, "problem": str(e)})
    return out

# ---------- the agents as one branch sees them ----------
def agents(d, branch=MAIN):
    """the agents with the branch's changes laid over main -> [{id, title, model, effort, skill, tools, x, y, changed}]"""
    ch = ((d.get("branches") or {}).get(branch) or {}).get("changes") or {} if branch and branch != MAIN else {}
    if branch and branch != MAIN and branch not in (d.get("branches") or {}): raise SkillError(f"there is no branch '{branch}'")
    return [{"title": a["id"].replace("_", " ").capitalize(), "effort": "high", "skill": "", "tools": [], "x": None, "y": None, **a, **ch.get(a["id"], {}), "changed": sorted(ch.get(a["id"], {}))} for a in d["agents"]]      # no place yet: the page lays the boxes out
def agent(d, branch, aid):
    a = next((a for a in agents(d, branch) if a["id"] == aid), None)
    if not a: raise SkillError(f"there is no agent '{aid}' in this skill")
    return a
def agent_set(name, branch, aid, model=None, skill=None, x=None, y=None, effort=None):
    """model, effort and skill text go to the branch (main: into main); the place on the grid is kept on main for every branch"""
    branch = branch or MAIN
    if model is not None and model not in MODELS: raise SkillError(f"the model is one of {', '.join(MODELS)}")
    if effort is not None and effort not in EFFORTS: raise SkillError(f"the effort is one of {', '.join(EFFORTS)}")
    if skill is not None and len(str(skill)) > 200_000: raise SkillError("this skill text is too long")
    def fn(d):
        a = next((a for a in d["agents"] if a["id"] == aid), None)
        if not a: raise SkillError(f"there is no agent '{aid}' in this skill")
        if x is not None: a["x"] = round(float(x))
        if y is not None: a["y"] = round(float(y))
        new = {k: v for k, v in (("model", model), ("skill", None if skill is None else str(skill)), ("effort", effort)) if v is not None}
        if branch == MAIN: a.update(new)
        else:
            if branch not in (d.get("branches") or {}): raise SkillError(f"there is no branch '{branch}'")
            c = d["branches"][branch].setdefault("changes", {}).setdefault(aid, {}); c.update(new)
            for k in [k for k in c if c[k] == a.get(k)]: c.pop(k)                    # the same as main is no change
            if not c: d["branches"][branch]["changes"].pop(aid)
        return agent(d, branch, aid)
    what = ", ".join(k for k, v in (("model", model), ("skill text", skill), ("effort", effort)) if v is not None)
    return change(name, fn, f"{aid}: {what}" + ("" if branch == MAIN else f" (branch {branch})") if what else None)

# ---------- branches ----------
def branch_new(name, b):
    b = clean_branch(b)
    def fn(d):
        if b in d.setdefault("branches", {}): raise SkillError(f"there is a branch '{b}' already")
        d["branches"][b] = {"made": now(), "changes": {}}; return b
    return change(name, fn, f"new branch {b}")
def branch_up(name, b):
    """its changes go into main (one history line, with what main was before) and the branch is removed"""
    with _locked(name):
        d = read(name)
        if not d["trusted"]: raise SkillError(f"the file of '{name}' was changed outside the app: open it again with the app (Skills) before you change it")
        x = (d.get("branches") or {}).pop(b, None)
        if x is None: raise SkillError(f"there is no branch '{b}'")
        before = {}
        for aid, c in (x.get("changes") or {}).items():
            a = next(a for a in d["agents"] if a["id"] == aid); before[aid] = {k: a.get(k) for k in c}; a.update(c)
        write(name, d, f"branch {b} up to main: " + (", ".join(f"{a} ({', '.join(sorted(c))})" for a, c in before.items()) or "no changes"), before=before)
        return sorted(before)
def branch_delete(name, b):
    def fn(d):
        if (d.get("branches") or {}).pop(b, None) is None: raise SkillError(f"there is no branch '{b}'")
    return change(name, fn, f"branch {b} deleted")

# ---------- whole skills ----------
BOXES = [("analysis", "Footage analysis", "sonnet"), ("script_writer", "Script writer", "opus"), ("voice_writer", "Voice instructions", "opus"), ("allocator", "Allocator", "opus"),
         ("effects", "Effects", "opus"), ("animator", "Animator", "opus"), ("finisher", "Finisher", "opus"), ("workflow_reviewer", "Workflow reviewer", "opus"), ("final_reviewer", "Final reviewer", "opus")]
def blank():
    """a new skill: the owner's steps as boxes linked in a row, each with an empty skill text (he builds each one with its agent); the page places them"""
    A = [{"id": i, "title": t, "model": m, "effort": "high", "skill": ""} for i, t, m in BOXES]
    return {"kind": "workflow", "version": 0, "agents": A, "links": [[a["id"], b["id"]] for a, b in zip(A, A[1:])], "branches": {}, "history": []}
def new(name, d=None):
    n = clean_name(name); f = path(n)
    with _locked(n):
        if os.path.exists(f): raise SkillError(f"there is a skill '{n}' already")
        write(n, d or blank(), "made")
    return n
def rename(name, to):
    to = clean_name(to); a, b = path(name), path(to)
    with _locked(name):
        if not os.path.isfile(a): raise SkillError(f"there is no skill '{name}'")
        if os.path.exists(b) and os.path.normcase(a) != os.path.normcase(b): raise SkillError(f"there is a skill '{to}' already")
        d = read(name); ok = d["trusted"]; os.makedirs(os.path.dirname(b), exist_ok=True); os.replace(a, b)
        if ok: write(to, d, f"renamed from {name}")
    return to
def delete(name):
    """into the Windows recycle bin (it can be put back from there)"""
    f = path(name)
    if not os.path.isfile(f): raise SkillError(f"there is no skill '{name}'")
    class OP(ctypes.Structure): _fields_ = [("hwnd", ctypes.c_void_p), ("wFunc", ctypes.c_uint), ("pFrom", ctypes.c_wchar_p), ("pTo", ctypes.c_wchar_p), ("fFlags", ctypes.c_ushort), ("fAnyOperationsAborted", ctypes.c_bool), ("hNameMappings", ctypes.c_void_p), ("lpszProgressTitle", ctypes.c_wchar_p)]
    with _locked(name):
        op = OP(None, 3, os.path.abspath(f) + "\0\0", None, 0x0040 | 0x0010 | 0x0004 | 0x0400, False, None, None)
        if ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op)) != 0 or os.path.exists(f): raise SkillError("it could not be moved to the recycle bin")
def view(name, branch=MAIN):
    """what the grid shows -> {name, branch, branches, trusted, agents: [{id, title, model, x, y}], links}"""
    d = read(name); A = agents(d, branch or MAIN)
    return {"name": d["name"], "branch": branch or MAIN, "branches": sorted(d.get("branches") or {}), "trusted": d["trusted"], "links": d["links"],
            "agents": [{k: a.get(k) for k in ("id", "title", "model", "x", "y")} for a in A]}

# ---------- asking a model once (no tools, no app needed): the finder and the voice file's writer of the sound code use it ----------
def ask(what, model, system, text, pics=(), effort="low", step=None):
    """one model, one question -> (answer, dollars). Raises safe.LimitReached when the usage limit of the Claude plan is reached"""
    import crew, chat
    if model not in MODELS: raise SkillError(f"'{model}' is not a model of the app")
    ev = {}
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
    finally: w.close()
def json_in(a):
    a = re.sub(r"^```(?:json)?\s*|\s*```\s*$", "", a.strip())
    s = a.find("{")
    if s < 0: raise ValueError("no JSON in the answer: " + a[:300])
    try: return json.JSONDecoder().raw_decode(a[s:])[0]
    except ValueError:
        m = re.search(r"\{.*\}", a, re.S)
        if not m: raise ValueError("no JSON in the answer: " + a[:300])
        return json.loads(m[0])
