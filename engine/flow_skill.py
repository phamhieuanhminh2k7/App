# A skill in FORMAT 2: resources + agents + where they sit on the drawing. One file each, skills/<Name>.flow (JSON, data only), beside the
# old skills/<Name>.skill and signed with the same key of this PC (engine/skills.py): a file changed outside the app opens but does not run.
#   resource: {id, name, type variable|made, kind text|list|video|sound|change|log, gate, about, x, y, asked_by (the resource that asks the owner for it)}
#   agent:    {id, name, kind one|crew|tool, model, reads, fixed [{name, files, text}], always, steps [{works, gives, after, ...}], crew {rule, size, jobs},
#              tool, breaks, finds, instructions, examples [{name, file|text}], checks, rules, x, y, back [agent ids], waits [resource ids], gets, tools, effort}
#   a step may also carry what only code knows: tool (this step is registered code), before [code that runs first], check (code that looks at the answer).
# A branch holds only what differs from main, per item and field; "up to main" writes it into main. Every write is whole, under the skill's lock.
import os, re, sys, json, glob, uuid, copy, time
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import skills as OLD
from skills import SkillError, clean_name, clean_branch, slug, now, MAIN, _locked, _sig, trusted
TYPES, KINDS = ("variable", "made"), ("text", "list", "video", "sound", "change", "log")
WHO, MODELS, BREAKS, FINDS = ("one", "crew", "tool"), ("opus", "sonnet"), ("retry_once", "stop"), ("send_back", "tell_me")
R_KEYS = {"name": "", "type": "variable", "kind": "text", "gate": False, "about": "", "x": 0, "y": 0, "asked_by": None, "view": None}
A_KEYS = {"name": "", "kind": "one", "model": "opus", "reads": [], "fixed": [], "always": [], "steps": [], "crew": None, "tool": None, "breaks": "retry_once", "finds": None, "instructions": "",
          "examples": [], "checks": [], "rules": [], "x": 0, "y": 0, "back": [], "waits": [], "gets": [], "tools": None, "effort": "high"}
HIDDEN = ("tool", "before", "check")                                          # of a step: the pages do not know them, so a new list of steps keeps them
S_KEYS, C_KEYS = ("works", "gives", "after", *HIDDEN), ("rule", "size", "jobs")
MAX = 4 << 20
LONG = 60                                                                     # letters of a name: the drawing has no room for more
ID = re.compile(r"^[a-z][a-z0-9_]{0,39}$")
def home(): return OLD.SKILLS
def path(name): return os.path.join(home(), clean_name(name) + ".flow")
def bad(why): raise SkillError(why)

# ---------- the shape ----------
def known(o, what):
    """what comes in through a door is refused when a part of it would be forgotten or cut: never without a word"""
    K = {"agent": A_KEYS, "resource": R_KEYS}[what]; who = str(o.get("name") or o.get("id") or f"this {what}")[:LONG]; odd = [k for k in o if k not in K and k != "id"]
    if what == "agent":
        odd += [f"{k} (in a step)" for s in o.get("steps") or [] if isinstance(s, dict) for k in s if k not in S_KEYS]
        if isinstance(o.get("crew"), dict): odd += [f"{k} (in the crew)" for k in o["crew"] if k not in C_KEYS]
    if odd: bad(f"{who}: the app does not know {', '.join(dict.fromkeys(odd))}, so it would be forgotten: take it out, or say it in words the agent reads")
    n = len(" ".join(str(o.get("name") or "").split()))
    if n > LONG: bad(f"the name '{who}...' has {n} letters; a name has at most {LONG}")
def words_list(v, what):
    if not isinstance(v, list) or not all(isinstance(x, str) for x in v): bad(f"{what} is a list of texts")
    return [x for x in v]
def named(v, old, what):
    """fixed resources and examples: the pages send names (or {name, count}); a name that is known keeps its files"""
    if not isinstance(v, list): bad(f"{what} is a list")
    have = {x["name"]: x for x in old or []}; out = []
    for x in v:
        x = {"name": x} if isinstance(x, str) else x
        if not isinstance(x, dict) or not str(x.get("name") or "").strip(): bad(f"each of {what} needs a name")
        n = str(x["name"]).strip()[:200]; new = {"name": n, **{k: have[n][k] for k in ("files", "file", "text") if n in have and k in have[n]}}
        if isinstance(x.get("files"), list): new["files"] = [str(f).replace("\\", "/") for f in x["files"]]
        for k in ("file", "text"):
            if isinstance(x.get(k), str): new[k] = x[k]
        out.append(new)
    return out
def step(s, old=()):
    if not isinstance(s, dict): bad("a step is {works, gives, after}")
    new = {"works": words_list(s.get("works") or [], "works"), "gives": list(dict.fromkeys(words_list(s.get("gives") or [], "gives"))), "after": s.get("after") or None}
    was = next((o for o in old if set(o["gives"]) & set(new["gives"])), None)
    for k in HIDDEN:
        v = s.get(k, (was or {}).get(k))
        if v: new[k] = v
    return new
def resource(r, old=None):
    base = copy.deepcopy(old) if old else {**R_KEYS}
    for k, v in r.items():
        if k in R_KEYS: base[k] = v
    if base["type"] not in TYPES: bad(f"a resource's type is one of {', '.join(TYPES)}")
    if base["kind"] not in KINDS: bad(f"a resource's kind is one of {', '.join(KINDS)}")
    base["name"] = " ".join(str(base["name"] or "").split())[:60] or bad("a resource needs a name"); base["gate"] = bool(base["gate"]); base["about"] = str(base["about"] or "")[:2000]; base["asked_by"] = base["asked_by"] or None
    base["x"], base["y"] = place(base); return base
def place(o):
    try: return round(float(o.get("x") or 0)), round(float(o.get("y") or 0))
    except (TypeError, ValueError): bad("x and y are numbers")
def agent(a, old=None):
    base = copy.deepcopy(old) if old else copy.deepcopy(A_KEYS)
    for k, v in a.items():
        if k not in A_KEYS: continue
        if k in ("reads", "always", "back", "waits", "checks"): v = [x for x in dict.fromkeys(words_list(v or [], k))]
        elif k in ("fixed", "examples"): v = named(v or [], base[k], k)
        elif k == "steps":
            if not isinstance(v, list): bad("steps is a list")
            v = [step(s, base["steps"]) for s in v]
        elif k == "rules":
            if not isinstance(v, list): bad("rules is a list")
            v = [{"text": str(x.get("text") if isinstance(x, dict) else x)[:2000], "date": str((x.get("date") if isinstance(x, dict) else "") or ""), "video": str((x.get("video") if isinstance(x, dict) else "") or "")} for x in v]
        elif k == "crew" and v is not None:
            if isinstance(v, str): v = {"rule": v}
            if not isinstance(v, dict): bad("crew is {rule, size, jobs}")
            c = dict(base["crew"] or {}); c.update({x: v[x] for x in ("rule", "size", "jobs") if x in v}); J = c.get("jobs") or []
            v = {"rule": str(c.get("rule") or ""), "size": str(c.get("size") or ""), "jobs": [{"name": str(j.get("name") or "")[:80], "text": str(j.get("text") or "")} if isinstance(j, dict) else {"name": str(j)[:80], "text": ""} for j in J]}
        elif k == "instructions":
            v = str(v or "")
            if len(v) > 200_000: bad("this text is too long")
        base[k] = v
    if base["kind"] not in WHO: bad(f"an agent's kind is one of {', '.join(WHO)}")
    if base["kind"] == "tool": base["model"] = None
    elif base["model"] is None: base["model"] = "opus"
    if base["model"] is not None and base["model"] not in MODELS: bad(f"the model is one of {', '.join(MODELS)}")
    if base["kind"] == "crew" and not base["crew"]: base["crew"] = {"rule": "", "size": "", "jobs": []}
    if base["breaks"] not in BREAKS: bad(f"breaks is one of {', '.join(BREAKS)}")
    base["finds"] = base["finds"] or None
    if base["finds"] is not None and base["finds"] not in FINDS: bad(f"finds is one of {', '.join(FINDS)}")
    base["name"] = " ".join(str(base["name"] or "").split())[:60] or bad("an agent needs a name"); base["x"], base["y"] = place(base)
    if not base["steps"]: base["steps"] = [{"works": [], "gives": [], "after": None}]
    return base

def tidy(d):
    """what hangs on something that is not there any more is let go; a resource an agent gives is a made one"""
    R = {r["id"]: r for r in d["resources"]}; A = {a["id"] for a in d["agents"]}; made = {g for a in d["agents"] for s in a["steps"] for g in s["gives"]}
    for r in d["resources"]:
        if r["id"] in made: r["type"] = "made"; r["asked_by"] = None
        if r.get("asked_by") not in R or r.get("asked_by") == r["id"]: r["asked_by"] = None
    for a in d["agents"]:
        for k in ("reads", "always", "waits"): a[k] = [x for x in a[k] if x in R]
        a["waits"] = [x for x in a["waits"] if x in a["reads"]]; a["back"] = [x for x in a["back"] if x in A and x != a["id"]]
        for s in a["steps"]:
            s["gives"] = [g for g in s["gives"] if g in R]
            if s["after"] not in R or not R[s["after"]]["gate"]: s["after"] = None
    return d
def needs(d, a, n):
    """what a step waits for: the agent's reads, the resource whose approval it comes after, what its own earlier steps made, and what it always gets (never what is made from its own work)"""
    s = a["steps"][n]; return list(dict.fromkeys(a["reads"] + ([s["after"]] if s["after"] else []) + [g for m in a["steps"][:n] for g in m["gives"]] + [x for x in a["always"] if x not in made_from(d, a)]))
def made_from(d, a, memo=None):
    """every resource that comes, over any road, from this agent's work (by reads, after and ask) -> {resource id}"""
    seen, todo = set(), [g for s in a["steps"] for g in s["gives"]]
    while todo:
        g = todo.pop()
        if g in seen: continue
        seen.add(g); todo += [r["id"] for r in d["resources"] if r.get("asked_by") == g]
        for b in d["agents"]:
            hit = g in b["reads"]
            for s in b["steps"]:                                               # a later step comes from everything its agent made before
                if hit or s["after"] == g: todo += s["gives"]
                hit = hit or g in s["gives"] or s["after"] == g
    return seen
def check(d):
    """what a drawing may never be: two makers of one thing, work that waits for itself"""
    ids = [x["id"] for x in d["resources"] + d["agents"]]
    if len(set(ids)) != len(ids): bad("two things have the same id")
    if not all(isinstance(i, str) and ID.match(i) for i in ids): bad("an id is small letters, numbers and _")
    R = {r["id"]: r for r in d["resources"]}; maker = {}
    for a in d["agents"]:
        for s in a["steps"]:
            for g in s["gives"]:
                if g in maker: bad(f"{R[g]['name']} is already made by {maker[g]}")
                maker[g] = a["name"]
    L = [(a, n) for a in d["agents"] for n in range(len(a["steps"]))]; done, have = set(), {i for i in R if i not in maker and not R[i]["asked_by"]}; asked = {i: R[i]["asked_by"] for i in R if i not in maker and R[i]["asked_by"]}
    while True:
        new = [(a, n) for a, n in L if (a["id"], n) not in done and (n == 0 or (a["id"], n - 1) in done) and all(x in have for x in a["reads"] + ([a["steps"][n]["after"]] if a["steps"][n]["after"] else []))]
        more = {i for i, q in asked.items() if q in have and i not in have}
        if not new and not more: break
        for a, n in new: done.add((a["id"], n)); have |= set(a["steps"][n]["gives"])
        have |= more
    if len(done) < len(L): bad("these wait for each other in a circle: " + ", ".join(dict.fromkeys(a["name"] for a, n in L if (a["id"], n) not in done)))
    return d
def no_circle(d):
    """what an agent "always gets" is waited for as well: two that always get each other's work would wait for ever"""
    made = {g for a in d["agents"] for s in a["steps"] for g in s["gives"]}; have, L, grew = set(), [(a, n) for a in d["agents"] for n in range(len(a["steps"]))], True
    while grew:
        new = {r["id"] for r in d["resources"] if r["id"] not in made and (not r["asked_by"] or r["asked_by"] in have)}; go = [(a, n) for a, n in L if all(x in have | new for x in needs(d, a, n))]; grew = bool(go or new - have)
        have |= new | {g for a, n in go for g in a["steps"][n]["gives"]}; L = [x for x in L if x not in go]
    if L: bad("these wait for each other for ever, because of what they always get: " + ", ".join(dict.fromkeys(a["name"] for a, _ in L)))
    return d
def validate(d, where="the file"):
    if not isinstance(d, dict) or d.get("kind") != "flow" or d.get("format") != 2: bad(f"{where}: this is not a skill of this app (format 2)")
    try:
        for r in d["resources"]: resource(r)
        for a in d["agents"]: agent(a)
        check(d)
    except (KeyError, TypeError, AttributeError) as e: bad(f"{where}: it is broken ({type(e).__name__})")
    if not isinstance(d.get("branches"), dict) or not all(isinstance(b, dict) and isinstance(b.get("changes", {}), dict) for b in d["branches"].values()): bad(f"{where}: its branches are broken")
    return d

# ---------- branches: only what differs from main ----------
def diff(main, own):
    """per list, per item: the fields that differ; a new item whole; None for one that was taken out"""
    out = {}
    for k in ("resources", "agents"):
        M, O, c = {x["id"]: x for x in main[k]}, {x["id"]: x for x in own[k]}, {}
        for i, o in O.items():
            if i not in M: c[i] = {"new": o}
            elif M[i] != o: c[i] = {f: v for f, v in o.items() if M[i].get(f) != v}
        for i in M:
            if i not in O: c[i] = None
        if c: out[k] = c
    return out
def laid(main, changes):
    """main with a branch's changes laid over it -> {resources, agents}"""
    out = {}
    for k in ("resources", "agents"):
        c = (changes or {}).get(k) or {}; L = [{**copy.deepcopy(x), **copy.deepcopy(c.get(x["id"]) or {})} for x in main[k] if not (x["id"] in c and c[x["id"]] is None)]
        have = {x["id"] for x in L}; L += [copy.deepcopy(v["new"]) for i, v in c.items() if v and "new" in v and i not in have]; out[k] = [{f: v for f, v in x.items() if f != "new"} for x in L]
    return tidy(out)
def on(d, branch=None):
    """the skill as one branch sees it -> {resources, agents}"""
    b = branch or MAIN
    if b == MAIN: return laid(d, None)
    if b not in d["branches"]: bad(f"there is no branch '{b}'")
    return laid(d, d["branches"][b].get("changes"))

# ---------- the file ----------
def read(name):
    f = path(name)
    if not os.path.isfile(f): bad(f"there is no skill '{name}'")
    if os.path.getsize(f) > MAX: bad(f"the file of '{name}' is too large to be a skill")
    for k in range(20):
        try:
            with open(f, encoding="utf-8") as h: d = json.load(h); break
        except PermissionError:                                                # it is being put in place at this very moment
            if k == 19: raise
            time.sleep(0.05 * (k + 1))
        except (ValueError, UnicodeDecodeError) as e: bad(f"the file of '{name}' is broken ({type(e).__name__})")
    validate(d, os.path.basename(f)); ok = trusted(d); d.pop("sig", None); d["name"] = os.path.splitext(os.path.basename(f))[0]; d["trusted"] = ok; return d
def write(name, d, did=None, **more):
    d = copy.deepcopy(d); d.pop("trusted", None); d["name"] = clean_name(name); d.update(kind="flow", format=2); d.setdefault("branches", {}); d.setdefault("history", [])
    if did: d["history"].append({"at": now(), "did": did, **more}); del d["history"][:-OLD.KEEP_HISTORY]
    validate(d); d["version"] = int(d.get("version") or 0) + 1; d["sig"] = _sig(d); f = path(name); os.makedirs(home(), exist_ok=True); tmp = f"{f}.{uuid.uuid4().hex[:6]}.new"
    with open(tmp, "w", encoding="utf-8", newline="\n") as h: json.dump(d, h, ensure_ascii=False, indent=1)
    for k in range(20):
        try: os.replace(tmp, f); break
        except PermissionError:                                                # a reader holds the old file for a moment
            if k == 19: raise
            time.sleep(0.05 * (k + 1))
    return f.replace("\\", "/")
def change(name, fn, did=None, **more):
    with _locked(name):
        d = read(name)
        if not d["trusted"]: bad(f"the file of '{name}' was changed outside the app: it cannot be changed or run")
        r = fn(d); write(name, d, did, **more); return r
def names(): return sorted((os.path.splitext(os.path.basename(f))[0] for f in glob.glob(os.path.join(glob.escape(home()), "*.flow"))), key=str.lower)
def new(name, d=None):
    n = clean_name(name)
    with _locked(n):
        if os.path.exists(path(n)): bad(f"there is a skill '{n}' already")
        d = copy.deepcopy(d) if d else {"resources": [], "agents": []}
        for r in d["resources"]: known(r, "resource")
        for a in d["agents"]: known(a, "agent")
        d["resources"] = [{"id": r["id"], **resource(r)} for r in d["resources"]]; d["agents"] = [{"id": a["id"], **agent(a)} for a in d["agents"]]; no_circle(check(tidy(d))); write(n, {**d, "kind": "flow", "format": 2, "branches": d.get("branches") or {}, "history": []}, "made")
    return n
def rename(name, to):
    to = clean_name(to); a, b = path(name), path(to)
    with _locked(name):
        d = read(name)
        if os.path.exists(b) and os.path.normcase(a) != os.path.normcase(b): bad(f"there is a skill '{to}' already")
        if not d["trusted"]: bad(f"the file of '{name}' was changed outside the app: it cannot be changed or run")
        os.replace(a, b); write(to, d, f"renamed from {name}")
    return to
def branch(name, do, b, source=None):
    """new, up, delete -> the branches there are now"""
    if do == "new":
        b = clean_branch(b)
        def fn(d):
            if b in d["branches"]: bad(f"there is a branch '{b}' already")
            on(d, source); d["branches"][b] = {"made": now(), "changes": copy.deepcopy(d["branches"][source].get("changes") or {}) if source and source != MAIN else {}}
        change(name, fn, f"new branch {b}")
    elif do == "up":
        with _locked(name):
            d = read(name)
            if not d["trusted"]: bad(f"the file of '{name}' was changed outside the app: it cannot be changed or run")
            if b not in d["branches"]: bad(f"there is no branch '{b}'")
            own = on(d, b); c = d["branches"].pop(b).get("changes") or {}; before = diff(own, {"resources": d["resources"], "agents": d["agents"]}); d.update(own); no_circle(check(d)); write(name, d, f"branch {b} up to main: " + (", ".join(i for k in c.values() for i in k) or "no changes"), before=before)
    elif do == "delete":
        def fn(d):
            if d["branches"].pop(b, None) is None: bad(f"there is no branch '{b}'")
        change(name, fn, f"branch {b} deleted")
    else: bad("do is new, up or delete")
    return branches(read(name))
def branches(d): return [MAIN, *sorted(d["branches"])]

# ---------- what the builder does: a list of ops, all of them or none ----------
def fresh_id(want, taken):
    i = want if isinstance(want, str) and ID.match(want) else re.sub(r"[^a-z0-9]+", "_", str(want or "").lower()).strip("_")[:30] or "new"
    if not i[0].isalpha(): i = "n_" + i
    if i in taken and i == want: bad(f"there is already something with the id '{i}'")
    k, base = 2, i
    while i in taken: i = f"{base}_{k}"; k += 1
    return i
def do_op(d, o, author=""):
    if not isinstance(o, dict): bad("an op is an object")
    what = str(o.get("op") or ""); L = {"agent": d["agents"], "resource": d["resources"]}; every = d["resources"] + d["agents"]; taken = {x["id"] for x in every}
    def one(items, i, kind):
        x = next((x for x in items if x["id"] == i), None); return x or bad(f"there is no {kind} '{i}'")
    if what in ("agent.add", "resource.add"):
        k = what.split(".")[0]; new = o.get(k)
        if not isinstance(new, dict): bad(f"{what} needs {k}")
        known(new, k)
        i = fresh_id(new.get("id") or new.get("name"), taken); L[k].append({"id": i, **(agent if k == "agent" else resource)(new)}); return f"{L[k][-1]['name']} added"
    if what in ("agent.set", "resource.set"):
        k = what.split(".")[0]; x = one(L[k], o.get("id"), k); s = o.get("set")
        if not isinstance(s, dict): bad(f"{what} needs set")
        odd = [f for f in s if f not in (A_KEYS if k == "agent" else R_KEYS) and f != "id"]
        if odd: bad(f"there is no {', '.join(odd)} here")
        known(s, k)
        if s.get("type") == "variable" and any(x["id"] in st["gives"] for a in d["agents"] for st in a["steps"]): bad(f"{x['name']} is made by an agent: take that line out first")
        x.update((agent if k == "agent" else resource)(s, x)); return f"{x['name']}: {', '.join(s)}"
    if what in ("agent.delete", "resource.delete"):
        k = what.split(".")[0]; x = one(L[k], o.get("id"), k); L[k].remove(x); return f"{x['name']} taken out"
    if what == "move": x = one(every, o.get("id"), "agent or resource"); x["x"], x["y"] = place(o); return ""
    if what == "rule.add":
        a = one(d["agents"], o.get("id"), "agent"); t = str(o.get("text") or "").strip()
        if not t: bad("a rule needs words")
        a["rules"].append({"text": t[:2000], "date": str(o.get("date") or now()[:10]), "video": str(o.get("video") or "")}); return f"{a['name']}: a rule learnt"
    if what == "rule.delete":
        a = one(d["agents"], o.get("id"), "agent"); n = o.get("index")
        if not isinstance(n, int) or not 0 <= n < len(a["rules"]): bad("there is no such rule")
        a["rules"].pop(n); return f"{a['name']}: a rule taken out"
    bad(f"there is no op '{what}'")
def apply(name, branch_, ops):
    """-> the name of the skill afterwards (rename is an op too). Refused whole when one op does not fit"""
    if not isinstance(ops, list) or not ops: bad("ops is a list")
    b = branch_ or MAIN; to = [o for o in ops if isinstance(o, dict) and o.get("op") == "rename"]; rest = [o for o in ops if o not in to]
    if rest:
        with _locked(name):
            d = read(name)
            if not d["trusted"]: bad(f"the file of '{name}' was changed outside the app: it cannot be changed or run")
            own = on(d, b); said = [x for x in (do_op(own, o) for o in rest) if x]; no_circle(check(tidy(own)))
            if b == MAIN: d.update(own)
            else: d["branches"][b]["changes"] = diff({"resources": d["resources"], "agents": d["agents"]}, own)
            write(name, d, ("; ".join(said)[:300] + ("" if b == MAIN else f" (branch {b})")) if said else None)
    for o in to: name = rename(name, o.get("to"))
    return name

# ---------- what the pages get ----------
def files_of(x):
    """the files a fixed resource names: full paths, or under the app's folder; * stands for many -> [path]"""
    out = []
    for f in x.get("files") or []:
        f = f if os.path.isabs(f) else os.path.join(APP, f); out += sorted(glob.glob(f)) if glob.has_magic(f) else [f] if os.path.exists(f) else []
    return [os.path.abspath(f).replace("\\", "/") for f in out]
def count(x):
    F = files_of(x)
    if len(F) == 1 and F[0].endswith("index.json"):                            # a library: what is in it
        try: return max((len(v) for v in json.load(open(F[0], encoding="utf-8")).values() if isinstance(v, list)), default=1)
        except (OSError, ValueError, AttributeError): return 1
    return len(F) or (1 if x.get("text") else 0)
def view(name, branch_=None):
    """SKILL of the contract. More than it says: a resource's asked_by, an agent's waits, back, tools and effort, a crew's jobs, the branches"""
    d = read(name); b = branch_ or MAIN; o = on(d, b)
    A = [{**{k: a.get(k, A_KEYS.get(k)) for k in ("id", "name", "kind", "model", "reads", "always", "tool", "breaks", "finds", "instructions", "checks", "rules", "x", "y", "back", "waits", "tools", "effort")},
          "fixed": [{"name": f["name"], "count": count(f)} for f in a["fixed"]], "steps": [{k: s[k] for k in ("works", "gives", "after")} for s in a["steps"]], "crew": a["crew"], "examples": [e["name"] for e in a["examples"]]} for a in o["agents"]]
    return {"name": d["name"], "branch": b, "format": 2, "resources": [{k: r.get(k, R_KEYS.get(k)) for k in ("id", "name", "type", "kind", "gate", "about", "x", "y", "asked_by")} for r in o["resources"]], "agents": A,
            "back": [{"from": a["id"], "to": t} for a in o["agents"] for t in a["back"]], "branches": branches(d), "trusted": d["trusted"]}
