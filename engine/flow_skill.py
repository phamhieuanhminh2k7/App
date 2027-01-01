# A skill in FORMAT 2: resources + agents + where they sit on the drawing. One file each, skills/<Name>.flow (JSON, data only), beside the
# old skills/<Name>.skill and signed with the same key of this PC (engine/skills.py): a file changed outside the app opens but does not run.
#   resource: {id, name, type variable|made, kind text|list|video|sound|change|log, gate, about, x, y, asked_by (the resource that asks the owner for it)}
#   agent:    {id, name, kind one|crew|tool, model, reads, fixed [{name, files, text}], always, steps [{works, gives, after, ...}], crew {rule, size, jobs},
#              tool, breaks, finds, instructions, examples [{name, file|text}], checks, rules, x, y, back [agent ids], waits [resource ids], gets, tools, effort}
#   a step may carry block: a whole workflow of cheap workers inside this one agent, as data (engine/flow_block.py). Without it the agent works as it always did.
#   an agent with mender: "haiku" has small corrections of its work (a few pieces, engine/flow_tools.py TRIM) done by that model first; when they come back, or code still finds fault, the agent does them itself.
#   an agent with sees: [resource ids] gets the files of those it reads as pictures, not only their words (engine/flow_work.py seen_by).
#   an agent with named_in: <a resource it reads> works only when the plan in that resource names it, once for each moment it is named for (the plan's
#   form: engine/flow.py plan_rows). answers_once: true|false says whether its call is the stripped one (engine/flow_work.py lean); not said = yes for a crew on Haiku.
#   an agent with fresh: true reads everything as if for the first time, every time: it is never told what changed, nor what it said before.
#   a step may have reads of its own (reads); without them the agent's count. A resource, an agent or a kind of question may carry off_after: N.
#   beside them, one for the whole project: numbers {asks, warn, stop, video}, shape (of its videos, SHAPES; nothing said = short), and learn, what the finished videos left (engine/flow_learn.py).
#   a step may also carry what only code knows: tool (this step is registered code), before [code that runs first], check (code that looks at the answer), then (code that finishes what the model answered: it cuts, adds pictures).
#   for the drawing only: a resource's holds [lines that stand in its box], an agent's made_with (the model behind a tool, in words), wants (the model this seat is meant for), hidden (code that belongs to no seat: not drawn).
#   two_parts: true = its instructions are the person's part only; how it does the work it writes itself (engine/own_skill.py).
#   hands: true = an agent with all its tools, a whole Claude Code in a folder of its own (engine/hands.py). rests: true = its seat stands and is not used: the model it is meant for (wants) is not there yet.
# A branch holds only what differs from main, per item and field; "up to main" writes it into main. Every write is whole, under the skill's lock.
import os, re, sys, json, glob, uuid, copy, time, hashlib, threading
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import places, supplier, structure, skills as OLD
from skills import SkillError, clean_name, clean_branch, slug, now, MAIN, _sig, trusted
ONE = threading.RLock()
class _locked(OLD._locked):
    """the skill's lock; the old one lets every thread of this process in at once"""
    def __enter__(self):
        ONE.acquire()
        try: return super().__enter__()
        except BaseException: ONE.release(); raise
    def __exit__(self, *a):
        try: super().__exit__(*a)
        finally: ONE.release()
TYPES, KINDS = ("variable", "made"), ("text", "list", "video", "sound", "change", "log")
WHO, MODELS, BREAKS, FINDS = ("one", "crew", "tool"), ("opus", "sonnet", "haiku"), ("retry_once", "stop"), ("send_back", "tell_me")
R_KEYS = {"name": "", "type": "variable", "kind": "text", "gate": False, "about": "", "x": 0, "y": 0, "asked_by": None, "view": None, "off_after": None, "holds": []}
A_KEYS = {"name": "", "about": "", "kind": "one", "model": "opus", "reads": [], "fixed": [], "always": [], "steps": [], "crew": None, "tool": None, "breaks": "retry_once", "finds": None, "instructions": "",
          "examples": [], "checks": [], "rules": [], "x": 0, "y": 0, "back": [], "waits": [], "gets": [], "tools": None, "effort": "high", "off_after": None, "questions": [], "fresh": False, "sees": [], "mender": None, "work": None, "named_in": None, "answers_once": None, "hidden": False, "made_with": None, "wants": None, "helps": [], "hands": False, "rests": False, "helpers": None, "two_parts": False, "later": [], "side_by_side": False}      # later: of what it reads, what it need not wait for: it begins from the rest and fits its work to this when it comes (flow.py coming). side_by_side: it may work on several videos at once, because its workshop holds nothing that serves only one of them, like a game that runs (hands.py alone). helpers: the model of the helpers an agent with all its tools may give work to; None = its own (engine/hands.py). helps: the agents that may call it in the middle of their own work: it reads nothing, gives nothing, and nobody waits for it (engine/flow.py called). work: agents of the same work (one for each type or style of it) are one stack in the drawing
HELPERS = ("sonnet", "opus")                                                   # no Haiku for now (his word)
HIDDEN = ("tool", "before", "check", "then", "block", "once")                                          # of a step: the pages do not know them, so a new list of steps keeps them. once: this work looks at one footage and is done one time for it, whatever video needs it next (engine/footage.py)
S_KEYS, C_KEYS = ("works", "gives", "after", "reads", *HIDDEN), ("rule", "size", "jobs")
NUMBERS = {"asks": 2, "warn": 2, "stop": 5, "video": None}                    # requests a step may make; times the expected credits: a warning, the ceiling; the sum for a whole video
SHAPES = ("short", "upright", "wide")                                         # of a video, as engine/app.py SHAPES has them: short = upright with the picture in a band and a blurred copy around it; upright and wide = the picture fills it
REACH = ("always", "when", "option")
MAX = 4 << 20
LONG = 60                                                                     # letters of a name: the drawing has no room for more
ID = re.compile(r"^[a-z][a-z0-9_]{0,39}$")
def path(name): return places.project(clean_name(name), places.WORKFLOW)
def bad(why): raise SkillError(why)

# ---------- the shape ----------
def known(o, what):
    """what comes in through a door is refused when a part of it would be forgotten or cut: never without a word"""
    K = {"agent": A_KEYS, "resource": R_KEYS}[what]; who = str(o.get("name") or o.get("id") or f"this {what}")[:LONG]; odd = [k for k in o if k not in K and k != "id"]
    if what == "agent":
        odd += [f"{k} (in a step)" for s in o.get("steps") or [] if isinstance(s, dict) for k in s if k not in (*S_KEYS, "inside")]     # inside: what view() says of a block; it comes back from the page and is never kept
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
def after_videos(v):
    """the number of videos after which something not needed switches itself off -> N or None"""
    if v in (None, "", 0): return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != int(v) or not 1 <= v <= 99: bad("the number of videos is a whole number from 1 to 99")
    return int(v)
def rule(x):
    """one rule: its words, how far it reaches and why he wanted it. Without a reach it is one for always, as all rules were before"""
    x = x if isinstance(x, dict) else {"text": x}; out = {"text": str(x.get("text") or "")[:2000], "date": str(x.get("date") or ""), "video": str(x.get("video") or "")}; reach = x.get("reach") or "always"; when, why = (" ".join(str(x.get(k) or "").split())[:500] for k in ("when", "reason"))
    if reach not in REACH: bad(f"a rule's reach is one of {', '.join(REACH)}")
    if reach == "when" and not when: bad("a rule that holds only sometimes needs its condition (when)")
    if reach != "always": out["reach"] = reach
    if when: out["when"] = when
    if why: out["reason"] = why
    if x.get("note"): out["note"] = str(x["note"])[:20]                       # the note it was written from: in that video the agent has the note itself
    return out
def kinds_of_question(v):
    if not isinstance(v, list): bad("questions is a list")
    out = []
    for q in v:
        q = {"name": q} if isinstance(q, str) else q; n = " ".join(str(q.get("name") or "").split()) if isinstance(q, dict) else ""
        if not n or len(n) > 40 or re.search(r"[=:?]", n): bad("a kind of question needs a name of at most 40 letters, without = : ?")
        if n.lower() in [o["name"].lower() for o in out]: bad(f"there are two kinds of question named '{n}'")
        N = after_videos(q.get("off_after")); out.append({"name": n, "about": str(q.get("about") or "")[:1000], **({"off_after": N} if N else {})})
    return out
def bare(base, old=None):
    """what this build added is written only when it is set: a skill without it stays as it was"""
    N = after_videos(base.pop("off_after", None))
    if N: base["off_after"] = N
    if not base.get("questions"): base.pop("questions", None)
    for k in ("holds", "hidden", "made_with", "wants", "helps", "hands", "rests", "helpers", "two_parts", "later", "side_by_side"):
        if not base.get(k): base.pop(k, None)
    if "steps" in base and not base.get("about"): base.pop("about", None)      # of an agent: why it is there, in one sentence
    for k in ("named_in", "answers_once"):
        if base.get(k) is None and k in base and k not in (old or {}): del base[k]      # like fresh: taken back is kept, else a branch could not say it
    if "fresh" in base:
        base["fresh"] = bool(base["fresh"])
        if not base["fresh"] and "fresh" not in (old or {}): del base["fresh"]      # taken back is kept as a no: on a branch it says something else than main
    if "work" in base and not base["work"] and not (old or {}).get("work"): del base["work"]      # taken out again is kept as None, for the same reason
    return base
def step(s, old=()):
    if not isinstance(s, dict): bad("a step is {works, gives, after}")
    new = {"works": words_list(s.get("works") or [], "works"), "gives": list(dict.fromkeys(words_list(s.get("gives") or [], "gives"))), "after": s.get("after") or None}
    was = next((o for o in old if set(o["gives"]) & set(new["gives"])), None)
    own = list(dict.fromkeys(words_list(s.get("reads") or [], "reads")))
    if own: new["reads"] = own
    for k in HIDDEN:
        v = s.get(k, (was or {}).get(k))
        if v: new[k] = v
    if new.get("block"):
        import flow_block
        if (w := flow_block.wrong(new["block"])): bad("the design inside a step: " + "; ".join(w[:3]))
    return new
def resource(r, old=None):
    base = copy.deepcopy(old) if old else {**R_KEYS}
    for k, v in r.items():
        if k in R_KEYS: base[k] = v
    if base["type"] not in TYPES: bad(f"a resource's type is one of {', '.join(TYPES)}")
    if base["kind"] not in KINDS: bad(f"a resource's kind is one of {', '.join(KINDS)}")
    base["name"] = " ".join(str(base["name"] or "").split())[:60] or bad("a resource needs a name"); base["gate"] = bool(base["gate"]); base["about"] = str(base["about"] or "")[:2000]; base["asked_by"] = base["asked_by"] or None
    base["x"], base["y"] = place(base); return bare(base)
def place(o):
    try: return round(float(o.get("x") or 0)), round(float(o.get("y") or 0))
    except (TypeError, ValueError): bad("x and y are numbers")
def agent(a, old=None):
    base = copy.deepcopy(old) if old else copy.deepcopy(A_KEYS)
    for k, v in a.items():
        if k not in A_KEYS: continue
        if k in ("reads", "always", "back", "waits", "checks", "sees", "helps", "later"): v = [x for x in dict.fromkeys(words_list(v or [], k))]
        elif k in ("fixed", "examples"): v = named(v or [], base[k], k)
        elif k == "steps":
            if not isinstance(v, list): bad("steps is a list")
            v = [step(s, base["steps"]) for s in v]
        elif k == "rules":
            if not isinstance(v, list): bad("rules is a list")
            v = [rule(x) for x in v]
        elif k == "questions": v = kinds_of_question(v or [])
        elif k == "work":
            if v is not None and not isinstance(v, str): bad("work is a short text")
            v = " ".join((v or "").split()) or None; v and len(v) > 40 and bad(f"the work '{v[:40]}...' has {len(v)} letters; it has at most 40")
        elif k == "mender": v = v or None; v is None or v in MODELS or supplier.is_gpt(v) or bad(f"mender is one of {', '.join(MODELS)}")
        elif k == "crew" and v is not None:
            if isinstance(v, str): v = {"rule": v}
            if not isinstance(v, dict): bad("crew is {rule, size, jobs}")
            c = dict(base["crew"] or {}); c.update({x: v[x] for x in ("rule", "size", "jobs") if x in v}); J = c.get("jobs") or []
            v = {"rule": str(c.get("rule") or ""), "size": str(c.get("size") or ""), "jobs": [{"name": str(j.get("name") or "")[:80], "text": str(j.get("text") or "")} if isinstance(j, dict) else {"name": str(j)[:80], "text": ""} for j in J]}
        elif k == "instructions":
            v = str(v or "")
            if len(v) > 200_000: bad("this text is too long")
        elif k == "named_in": v = str(v) if v else None
        elif k == "answers_once" and v is not None: v = bool(v)
        elif k in ("hands", "rests", "two_parts", "side_by_side"): v = bool(v)
        elif k == "helpers": v = v or None; v is None or v in HELPERS or bad(f"helpers is one of {', '.join(HELPERS)}, or empty: then they work on the agent's own model")
        base[k] = v
    if base["kind"] not in WHO: bad(f"an agent's kind is one of {', '.join(WHO)}")
    if base["kind"] == "tool": base["model"] = None
    elif base["model"] is None: base["model"] = "opus"
    if base["model"] is not None and base["model"] not in MODELS and not supplier.is_gpt(base["model"]): bad(f"the model is one of {', '.join([*MODELS, *supplier.models()])}")
    if base["kind"] == "crew" and not base["crew"]: base["crew"] = {"rule": "", "size": "", "jobs": []}
    if base["breaks"] not in BREAKS: bad(f"breaks is one of {', '.join(BREAKS)}")
    base["finds"] = base["finds"] or None
    if base["finds"] is not None and base["finds"] not in FINDS: bad(f"finds is one of {', '.join(FINDS)}")
    base["name"] = " ".join(str(base["name"] or "").split())[:60] or bad("an agent needs a name"); base["x"], base["y"] = place(base)
    if not base["steps"]: base["steps"] = [{"works": [], "gives": [], "after": None}]
    if base.get("helpers") and not (base.get("hands") and base["kind"] == "one"): bad(f"{base['name']} cannot give work to helpers: only an agent that has all its tools can")
    return bare(base, old)

def tidy(d):
    """what hangs on something that is not there any more is let go; a resource an agent gives is a made one"""
    R = {r["id"]: r for r in d["resources"]}; A = {a["id"] for a in d["agents"]}; made = {g for a in d["agents"] for s in a["steps"] for g in s["gives"]}
    for r in d["resources"]:
        if r["id"] in made: r["type"] = "made"; r["asked_by"] = None
        if r.get("asked_by") not in R or r.get("asked_by") == r["id"]: r["asked_by"] = None
        if not r["gate"] and not r["asked_by"]: r.pop("off_after", None)
    for a in d["agents"]:
        if not a["finds"]: a.pop("off_after", None)
        for s in a["steps"]:
            if "reads" in s: s["reads"] = [x for x in s["reads"] if x in R]
            if not s.get("reads"): s.pop("reads", None)
        for k in ("reads", "always", "waits"): a[k] = [x for x in a[k] if x in R]
        a["waits"] = [x for x in a["waits"] if x in all_reads(a)]
        if a.get("later") and not (L := [x for x in a["later"] if x in all_reads(a)]): a.pop("later")      # only what it reads can come later
        elif a.get("later"): a["later"] = L
        if a.get("named_in") and a["named_in"] not in all_reads(a): a["named_in"] = None      # it can only be named in a plan it reads
        a["back"] = [x for x in a["back"] if x in A and x != a["id"]]
        if a.get("helps"): a["helps"] = [x for x in a["helps"] if x in A and x != a["id"]]
        for s in a["steps"]:
            s["gives"] = [g for g in s["gives"] if g in R]
            if s["after"] not in R or not R[s["after"]]["gate"]: s["after"] = None
    return d
def reads_of(a, n):
    """what one step reads: its own, else its agent's"""
    return a["steps"][n].get("reads") or a["reads"]
def all_reads(a): return list(dict.fromkeys(x for n in range(len(a["steps"])) for x in reads_of(a, n)))
def needs(d, a, n):
    """what a step waits for: what it reads, the resource whose approval it comes after, what its own earlier steps made, and what it always gets (never what is made from its own work)"""
    s = a["steps"][n]; return list(dict.fromkeys(reads_of(a, n) + ([s["after"]] if s["after"] else []) + [g for m in a["steps"][:n] for g in m["gives"]] + [x for x in a["always"] if x not in made_from(d, a)]))
def made_from(d, a, memo=None):
    """every resource that comes, over any road, from this agent's work (by reads, after and ask) -> {resource id}"""
    seen, todo = set(), [g for s in a["steps"] for g in s["gives"]]
    while todo:
        g = todo.pop()
        if g in seen: continue
        seen.add(g); todo += [r["id"] for r in d["resources"] if r.get("asked_by") == g]
        for b in d["agents"]:
            hit = False
            for n, s in enumerate(b["steps"]):                                 # a later step comes from everything its agent made before
                hit = hit or g in reads_of(b, n) or s["after"] == g
                if hit: todo += s["gives"]
                hit = hit or g in s["gives"]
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
    for a in d["agents"]:
        if a.get("helps") and (all_reads(a) or len(a["steps"]) > 1 or a["steps"][0]["gives"]): bad(f"{a['name']} is called by others: it reads nothing and gives nothing of its own")
    L = [(a, n) for a in d["agents"] for n in range(len(a["steps"]))]; done, have = set(), {i for i in R if i not in maker and not R[i]["asked_by"]}; asked = {i: R[i]["asked_by"] for i in R if i not in maker and R[i]["asked_by"]}
    while True:
        new = [(a, n) for a, n in L if (a["id"], n) not in done and (n == 0 or (a["id"], n - 1) in done) and all(x in have for x in reads_of(a, n) + ([a["steps"][n]["after"]] if a["steps"][n]["after"] else []))]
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
def numbered(d):
    """what may not carry a number: a reviewer whose own work others need"""
    from flow import own_words
    R = {r["id"]: r for r in d["resources"]}
    for a in d["agents"]:
        own = [R[g]["name"] for s in a["steps"] for g in s["gives"] if own_words(R[g])] if a.get("off_after") else []
        if own: bad(f"{a['name']} also writes something itself ({', '.join(own)}), so it cannot switch itself off")
    return d
def validate(d, where="the file"):
    if not isinstance(d, dict) or d.get("kind") != "flow" or d.get("format") != 2: bad(f"{where}: this is not a skill of this app (format 2)")
    try:
        for r in d["resources"]: resource(r)
        for a in d["agents"]: agent(a)
        check(d); d.get("shape") in (None, *SHAPES) or bad(f"the shape of its videos is one of {', '.join(SHAPES)}, not '{d['shape']}'")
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
    if not os.path.isfile(f): bad(f"there is no project '{name}'")
    if os.path.getsize(f) > MAX: bad(f"the file of '{name}' is too large to be a skill")
    for k in range(20):
        try:
            with open(f, encoding="utf-8") as h: d = json.load(h); break
        except PermissionError:                                                # it is being put in place at this very moment
            if k == 19: raise
            time.sleep(0.05 * (k + 1))
        except (ValueError, UnicodeDecodeError) as e: bad(f"the file of '{name}' is broken ({type(e).__name__})")
    validate(d, os.path.basename(f)); ok = trusted(d); d.pop("sig", None); d["name"] = os.path.basename(os.path.dirname(f)); d["trusted"] = ok; return d
def not_run(d):
    """why a project that is not signed does not run. outside: it came from a file (engine/desk.py, bring) and nobody has said yes to it yet"""
    return f"The project {d['name']} came from a file and is not trusted yet, so it does not run: open it and press Trust." if d.get("outside") else f"the file of the skill '{d['name']}' was changed outside the app: it cannot be changed and does not run"
def seal(d):
    """what stands in it and in its own code, as one number: a yes holds for exactly what was shown"""
    h = hashlib.sha256(OLD._body({k: v for k, v in d.items() if k != "trusted"}).encode("utf-8"))
    for f in [*code_files(d["name"]), *kit_files(d["name"])]:
        with open(f, "rb") as x: h.update(os.path.basename(f).encode() + b"\0" + hashlib.sha256(x.read()).digest())
    return h.hexdigest()
def code_files(name):
    """the code that belongs to this project alone (engine/flow_tools.py own)"""
    d = places.project(name, places.CODE); return sorted(os.path.join(d, f) for f in (os.listdir(d) if os.path.isdir(d) else []) if f.lower().endswith(".py"))
def kit_files(name):
    """the finished pieces of its kits (engine/kit.py): code too, run on a page of its own in a browser without a window"""
    import glob; return sorted(glob.glob(places.project(glob.escape(name), places.CODE, "kit", "*", "*.js")) + glob.glob(places.project(glob.escape(name), places.CODE, "kit", "*", "kit.json")))
def trust(name, sign):
    """his yes to a project from a file: signed as it was shown to him, or not at all"""
    with _locked(name):
        d = read(name)
        if d["trusted"]: return d["name"]
        if not d.get("outside"): bad(not_run(d))
        if not isinstance(sign, str) or seal(d) != sign: bad("It is not the same as it was shown any more. Look at it again")
        write(name, d, "trusted by you"); return d["name"]
def write(name, d, did=None, outside=None, **more):
    """outside: {at, file} for a project out of a file: it is kept WITHOUT this PC's signature, so nothing of it runs"""
    d = copy.deepcopy(d); d.pop("trusted", None); d.pop("outside", None); d.pop("sig", None); d["name"] = clean_name(name); d.update(kind="flow", format=2); d.setdefault("branches", {}); d.setdefault("history", [])
    if did: d["history"].append({"at": now(), "did": did, **more}); del d["history"][:-OLD.KEEP_HISTORY]
    validate(d); d["version"] = int(d.get("version") or 0) + 1; d.update({"outside": outside} if outside else {"sig": _sig(d)}); f = path(name); os.makedirs(os.path.dirname(f), exist_ok=True); tmp = f"{f}.{uuid.uuid4().hex[:6]}.new"
    with open(tmp, "w", encoding="utf-8", newline="\n") as h: json.dump(d, h, ensure_ascii=False, indent=1)
    for k in range(20):
        try: os.replace(tmp, f); break
        except PermissionError:                                                # a reader holds the old file for a moment
            if k == 19: raise
            time.sleep(0.05 * (k + 1))
    return f.replace("\\", "/")
def line(d, did):
    """one more line in the project's history, inside a change"""
    d.setdefault("history", []).append({"at": now(), "did": did[:300]})
def change(name, fn, did=None, **more):
    with _locked(name):
        d = read(name)
        if not d["trusted"]: bad(not_run(d))
        r = fn(d); write(name, d, did, **more); return r
def names(): return sorted((n for n in places.projects() if os.path.isfile(places.project(n, places.WORKFLOW))), key=str.lower)
def new(name, d=None, outside=None):
    n = clean_name(name)
    with _locked(n):
        if os.path.exists(path(n)): bad(f"there is a skill '{n}' already")
        d = copy.deepcopy(d) if d else {"resources": [], "agents": []}
        for r in d["resources"]: known(r, "resource")
        for a in d["agents"]: known(a, "agent")
        d["resources"] = [{"id": r["id"], **resource(r)} for r in d["resources"]]; d["agents"] = [{"id": a["id"], **agent(a)} for a in d["agents"]]; outside or structure.ask(structure.whole(tidy(d))); numbered(no_circle(check(tidy(d)))); write(n, {**d, "kind": "flow", "format": 2, "branches": d.get("branches") or {}, "history": []}, "from a file" if outside else "made", outside)
    return n
def rename(name, to):
    to = clean_name(to); a, b = path(name), path(to)
    with _locked(name):
        d = read(name)
        if os.path.exists(b) and os.path.normcase(a) != os.path.normcase(b): bad(f"there is a skill '{to}' already")
        if not d["trusted"]: bad(not_run(d))
        import workspace; workspace.rename(d["name"], to); write(to, read(to) if os.path.normcase(a) != os.path.normcase(b) else d, f"renamed from {name}")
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
            if not d["trusted"]: bad(not_run(d))
            if b not in d["branches"]: bad(f"there is no branch '{b}'")
            own = on(d, b); c = d["branches"].pop(b).get("changes") or {}; before = diff(own, {"resources": d["resources"], "agents": d["agents"]}); d.update(own); numbered(no_circle(check(d))); write(name, d, f"branch {b} up to main: " + (", ".join(i for k in c.values() for i in k) or "no changes"), before=before)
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
    for k in ("agent", "resource", "set"):                                     # what the app itself counts is not the page's to say
        if isinstance(o.get(k), dict) and what != "numbers": o = {**o, k: {f: v for f, v in o[k].items() if f not in ("off", "quiet")}}
    def of(a):
        n = o.get("index")
        if n is None and o.get("was") is not None: n = next((k for k, r in enumerate(a["rules"]) if r["text"] == o["was"]), None)
        return n if isinstance(n, int) and not isinstance(n, bool) and 0 <= n < len(a["rules"]) else bad("there is no such rule")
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
        new = (agent if k == "agent" else resource)(s, x); x.clear(); x.update(new)
        if s.get("off_after") and not (x.get("finds") if k == "agent" else x["gate"] or x["asked_by"]): bad(f"{x['name']}: only a stop, a request to you, a kind of question or a reviewer can switch itself off")
        return f"{x['name']}: {', '.join(s)}"
    if what in ("agent.delete", "resource.delete"):
        k = what.split(".")[0]; x = one(L[k], o.get("id"), k); L[k].remove(x); return f"{x['name']} taken out"
    if what == "move": x = one(every, o.get("id"), "agent or resource"); x["x"], x["y"] = place(o); return ""
    if what == "rule.add":
        a = one(d["agents"], o.get("id"), "agent"); t = str(o.get("text") or "").strip()
        if not t: bad("a rule needs words")
        a["rules"].append(rule({**{k: o.get(k) for k in ("reach", "when", "reason", "note", "video")}, "text": t, "date": o.get("date") or now()[:10]})); return f"{a['name']}: a rule learnt"
    if what == "rule.delete":
        a = one(d["agents"], o.get("id"), "agent"); a["rules"].pop(of(a)); return f"{a['name']}: a rule taken out"
    if what == "rule.set":
        a = one(d["agents"], o.get("id"), "agent"); n = of(a); s = o.get("set")
        if not isinstance(s, dict) or not s or [k for k in s if k not in ("text", "reach", "when", "reason")]: bad("rule.set takes text, reach, when, reason")
        if "text" in s and not str(s["text"] or "").strip(): bad("a rule needs words")
        a["rules"][n] = rule({**a["rules"][n], **s}); return f"{a['name']}: a rule changed"
    bad(f"there is no op '{what}'")
def numbers(d): return {**NUMBERS, **(d.get("numbers") or {})}
def set_numbers(d, s):
    """the project's numbers: one set for all its branches"""
    if not isinstance(s, dict) or not s or [k for k in s if k not in NUMBERS]: bad(f"numbers takes {', '.join(NUMBERS)}")
    new = {**numbers(d), **s}; real = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    if not real(new["asks"]) or new["asks"] != int(new["asks"]) or not 0 <= new["asks"] <= 20: bad("the requests of a step are a whole number from 0 to 20")
    if not real(new["warn"]) or not real(new["stop"]) or not 1 <= new["warn"] <= new["stop"] <= 1000: bad("the warning is at least 1 times the expected, and the ceiling is not below it")
    if new["video"] in ("", 0): new["video"] = None
    if new["video"] is not None and (not real(new["video"]) or new["video"] <= 0): bad("the sum of a video is a number of credits, or empty")
    new["asks"] = int(new["asks"]); d["numbers"] = {k: v for k, v in new.items() if v != NUMBERS[k]}
    if not d["numbers"]: del d["numbers"]
    return "the numbers: " + ", ".join(f"{k} {new[k] if new[k] is not None else 'none'}" for k in s)
def set_shape(d, to):
    """which shape the videos of this project have; it holds for those made from now on"""
    if to not in SHAPES: bad(f"the shape of the videos is one of {', '.join(SHAPES)}, not '{to}'")
    if to == SHAPES[0]: d.pop("shape", None)
    else: d["shape"] = to
    return f"the shape of the videos: {to}"
def carried(o):
    """everything on a drawing that carries a number -> {key: N}"""
    return {**{r["id"]: r["off_after"] for r in o["resources"] if r.get("off_after")}, **{a["id"]: a["off_after"] for a in o["agents"] if a.get("off_after")}, **{f"{a['id']}?{q['name']}": q["off_after"] for a in o["agents"] for q in a.get("questions") or [] if q.get("off_after")}}
def apply(name, branch_, ops, did=None):
    """-> the name of the skill afterwards (rename is an op too). Refused whole when one op does not fit. did: the line of the history, else it is made from the ops"""
    if not isinstance(ops, list) or not ops: bad("ops is a list")
    b = branch_ or MAIN; to = [o for o in ops if isinstance(o, dict) and o.get("op") == "rename"]; nums = [o for o in ops if isinstance(o, dict) and o.get("op") == "numbers"]; form = [o for o in ops if isinstance(o, dict) and o.get("op") == "shape"]; rest = [o for o in ops if o not in to and o not in nums and o not in form]
    if rest or nums or form:
        with _locked(name):
            d = read(name)
            if not d["trusted"]: bad(not_run(d))
            own = on(d, b); N = carried(own); said = [x for x in (do_op(own, o) for o in rest) if x]
            if rest: structure.ask(structure.whole(tidy(own))); numbered(no_circle(check(tidy(own))))      # his structure: a drawing that breaks it is not taken (engine/structure.py)
            if b == MAIN: d.update(own)
            else: d["branches"][b]["changes"] = diff({"resources": d["resources"], "agents": d["agents"]}, own)
            for k, v in carried(own).items():
                if N.get(k) != v: d.setdefault("learn", {}).setdefault("from", {})[k] = round(time.time(), 2)      # the counting starts when he types the number
            line_ = ("; ".join(said)[:300] + ("" if b == MAIN else f" (branch {b})")) if said else ""; line_ = "; ".join(x for x in [line_, *(set_numbers(d, o.get("set")) for o in nums), *(set_shape(d, o.get("to")) for o in form)] if x)
            write(name, d, did or line_ or None)
    for o in to: name = rename(name, o.get("to"))
    return name

# ---------- what the pages get ----------
def files_of(x):
    """the files a fixed resource names: full paths, or under the app's folder; * stands for many -> [path]"""
    out = []
    for f in x.get("files") or []:
        f = f if os.path.isabs(f) else places.at(f); out += sorted(glob.glob(f)) if glob.has_magic(f) else [f] if os.path.exists(f) else []
    return [os.path.abspath(f).replace("\\", "/") for f in out]
def count(x):
    F = files_of(x)
    if len(F) == 1 and F[0].endswith("index.json"):                            # a library: what is in it
        try: return max((len(v) for v in json.load(open(F[0], encoding="utf-8")).values() if isinstance(v, list)), default=1)
        except (OSError, ValueError, AttributeError, RecursionError): return 1
    return len(F) or (1 if x.get("text") else 0)
def quiet(d, key, n):
    """how long a thing was not needed -> (finished videos in a row, the record of the video since which it is off or None, videos passed over since it last looked)"""
    L = d.get("learn") or {}; start = (L.get("from") or {}).get(key, 0); q, since, over = 0, None, 0
    for r in sorted(L.get("videos") or [], key=lambda r: r["at"]):
        v = (r.get("need") or {}).get(key)
        if r["at"] < start: continue
        if v is None: over += since is not None; continue
        over = 0
        if since is not None and v != "no": since, q = None, 0                  # it was needed again: it is back, and the count starts over
        else:
            q = 0 if v == "yes" else q + 1
            if since is None and n and q >= n: since = r
    return q, since, over
def inside(b):
    """who works inside a step (its "block", engine/flow_block.py), for the pages: the manager, the workers, the reviewer, each with the first sentence of its order; what code makes is left out"""
    def one(t):
        t = " ".join(next((l for l in str(t or "").splitlines() if l.strip()), "").split()); t = re.split(r"(?<=[.!?])\s", t, maxsplit=1)[0]; return t if len(t) <= 160 else t[:160].rsplit(" ", 1)[0].rstrip(" ,;:") + "..."
    return [{"id": s["id"], "title": s.get("title") or s["id"], "role": s.get("role") or "worker", "model": s.get("model") or "haiku", "works": one(s.get("works"))} for s in b["steps"] if not s.get("code")]
def pieces(name, a):
    """the finished pieces an agent chooses from, for the page (engine/kit.py); what code lays by itself stands with the words"""
    i = next((f.get("text") for f in a["fixed"] if f["name"] == "kit"), None)
    if not i: return {}
    import kit
    k = kit.read(name, i); return {"pieces": [{"id": f"{i}/{p['name']}", "name": p["name"].replace("_", " "), "about": p["about"], "ready": bool(kit.picture(name, i, p["name"]))} for p in [*([{"name": "world", "seat": "animation", "about": "The figures, places and light all pieces share."}] if k.get("world") else []), *(k.get("pieces") or [])] if p["seat"] == a["id"] or p["seat"] == "code" and a["id"] == "subtitles"]}
def view(name, branch_=None):
    """SKILL of the contract. More than it says: a resource's asked_by, an agent's waits, back, tools and effort, a crew's jobs, the branches"""
    d = read(name); b = branch_ or MAIN; o = on(d, b)
    def count_of(key, x): q, r, _ = quiet(d, key, x.get("off_after")); return {"off_after": x.get("off_after"), "off": {"since": r["title"], "at": time.strftime("%Y-%m-%d", time.localtime(r["at"]))} if r else None, "quiet": q}
    A = [{**{k: a.get(k, A_KEYS.get(k)) for k in ("id", "name", "about", "kind", "model", "reads", "always", "tool", "breaks", "finds", "instructions", "checks", "x", "y", "back", "waits", "tools", "effort", "fresh", "work", "named_in", "answers_once", "hidden", "made_with", "wants", "helps", "hands", "rests", "helpers", "two_parts", "later", "side_by_side")}, **count_of(a["id"], a), "questions": [{"name": q["name"], "about": q.get("about", ""), **count_of(f"{a['id']}?{q['name']}", q)} for q in a.get("questions") or []],
          "rules": [{"text": r["text"], "date": r.get("date", ""), "video": r.get("video", ""), "reach": r.get("reach") or "always", "when": r.get("when", ""), "reason": r.get("reason", "")} for r in a["rules"]],
          "fixed": [{"name": f["name"], "count": count(f)} for f in a["fixed"]], "steps": [{**{k: s[k] for k in ("works", "gives", "after")}, "reads": s.get("reads") or [], **({"inside": inside(s["block"])} if s.get("block") else {})} for s in a["steps"]], "crew": a["crew"], "examples": [e["name"] for e in a["examples"]], **pieces(d["name"], a)} for a in o["agents"]]
    return {"name": d["name"], "branch": b, "format": 2, "numbers": numbers(d), "shape": d.get("shape") or SHAPES[0], "resources": [{**{k: r.get(k, R_KEYS.get(k)) for k in ("id", "name", "type", "kind", "gate", "about", "x", "y", "asked_by", "holds")}, **count_of(r["id"], r)} for r in o["resources"]], "agents": A,
            "back": [{"from": a["id"], "to": t} for a in o["agents"] for t in a["back"]], "branches": branches(d), "trusted": d["trusted"], **({"outside": True} if d.get("outside") and not d["trusted"] else {})}
