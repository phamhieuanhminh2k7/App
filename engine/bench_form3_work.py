# FORM 3 of the workflow "Talk Short" (25 December 2026, research/inside the app/structure): the boxes and links of form 2 as they are; the Editor is the orchestrator on Opus and names
# which agent works at which moment; the Thing maker, the Scene maker, Words and the Eye are each a small team inside their box (engine/flow_block.py): Sonnet leads and reviews, Haiku works.
# Here: the Editor's box (lead), and the code between the workers: before, brief, facts, wants, seen, pics, grid, after, and the checks. The teams are data: engine/kinds/talk/form3/blocks.py,
# their skills the .md files beside it. Tables become pictures by engine/bench_split_work.py (X), exactly as in form 2, so both forms are drawn by the same stage.
# ONE WORK, SEVERAL AGENTS: Scene, Words and Thing maker have one agent for each TYPE that Opus's films really showed; the Editor assigns each moment to the one that fits. Inside, the manager
# assigns only the workers this part needs. Who was assigned stands in the project's flow/assigned.json.
# WHO IS NAMED: the plan holds a table | moment | agent | lines |. moment: 3, or "3, 5-7", or all. An agent gets only the moments it is named for; named nowhere, it is not called.
import glob, hashlib, json, os, re, threading
import bench_talk as K, bench_talk_work as TW, bench_split_work as X, bench_work as W, safe
from flow import Broke, content, clock
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); KIND = os.path.join(HERE, "kinds", "talk", "form3"); DRAW = threading.RLock()
AGENTS = {"scene_room": "Scene, room", "scene_standing": "Scene, standing things", "scene_hanging": "Scene, hanging things", "scene_space": "Scene, space", "scene_map": "Scene, map",
          "words_beside": "Words, beside the head", "words_collar": "Words, at the collar", "words_page": "Words, on a page", "things_built": "Thing maker, built", "things_grown": "Thing maker, grown", "things_paper": "Thing maker, paper"}
fam = lambda i: str(i).split("_")[0]
L = lambda v, t: [r for r in (v if isinstance(v, list) else v.get(t) if isinstance(v, dict) and isinstance(v.get(t), list) else []) if isinstance(r, dict)]      # at the end of a block its tables come as lists under their own names
row_of = lambda i: int(m[0]) if (m := re.match(r"\d+", re.sub(r"(?i)^(moment|row)[ _]*", "", str(i if i is not None else "").strip()))) else None
num = lambda x, d=None: float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else d
who = lambda ctx: ctx["_job"].agent["id"]

# ---------- the store: what belongs to which show ----------
def show_of(run):
    """the talk this video is made of (its file's name), or "" """
    return os.path.basename(str(safe.read_json(os.path.join(K.root(run.name, "talk"), "from.json")) or "").rsplit(" ", 1)[0]).lower() if getattr(run, "name", None) else ""
def foreign(run):
    """the things that carry ANOTHER show: its leading picture and what was drawn for it alone. store/shows.json: {thing: a word of the talk's file name}; what is not named there is neutral and free for all. A thing drawn for a new video belongs to that video's show"""
    show = show_of(run); J = safe.read_json(os.path.join(TW.store_of(run) or "?", "shows.json"), {}) or {}; return {n for n, of in J.items() if show and of not in show}
def known(run): no = foreign(run); return {n: x for n, x in X.known(run).items() if n not in no}
def arrangements(run): no = foreign(run); return {n: a for n, a in every_arrangement(run).items() if not any(q.get("thing") in no for q in a["items"])}
def every_arrangement(run):
    if "from scratch" in str((getattr(run, "d", None) or {}).get("branch") or ""): return {}      # the comparison of 25 December: the same team without what was handed down
    f = os.path.join(TW.store_of(run) or "?", "arrangements.json"); return safe.read_json(f if os.path.isfile(f) else os.path.join(KIND, "arrangements.json"), {}) or {}
def flat_things(run):
    """the things of the store that are pictures, not bodies"""
    st = os.path.join(TW.store_of(run) or "?", "things"); out = set()
    for f in glob.glob(os.path.join(glob.escape(st), "*.js")):
        t = X.text_of(f)
        if (t.startswith("PICTURE(") or re.search(r"\bpictures\s*:", t[:3000])) and (m := re.search(r"(?:THING|PICTURE)\(\s*['\"](.*?)['\"]", t)): out.add(m[1])
    return out
def told_arrangements(A): return "\n".join(f"- {n}: {a['about']} (camera tilt {a['tilt']}, {len(a['items'])} members, counted from 1)" for n, a in A.items())
def pair(p): return [num(p[0], 0.0), num(p[1], 0.0)] if isinstance(p, list) and len(p) == 2 else [0.0, 0.0]
def expand(q, A):
    """{"arrangement", "skip": [members], "shift", "one": {"3": {...}}, "acts"} -> its members as single things, each act laid to the members it is for"""
    a = A.get(q.get("arrangement"))
    if not a: return [q]
    skip = {int(x) for x in q.get("skip") or [] if str(x).isdigit()}; keep = [n for n in range(1, len(a["items"]) + 1) if n not in skip]; dx, dy = pair(q.get("shift")); out = []
    for n in keep:
        t = json.loads(json.dumps(a["items"][n - 1])); one = (q.get("one") or {}).get(str(n)) if isinstance(q.get("one"), dict) else None; t.update({k: v for k, v in (one or {}).items() if k != "size"}); t["place"] = [pair(t["place"])[0] + dx, pair(t["place"])[1] + dy]; acts = []
        for x in q.get("acts") or []:
            if not isinstance(x, list) or len(x) < 2: acts.append(x); continue
            o = dict(x[2]) if len(x) > 2 and isinstance(x[2], dict) else {}; w = o.pop("who", None); each = num(o.get("each"), 0.0) if t.get("count") else num(o.pop("each", 0), 0.0); w = [int(v) for v in (w if isinstance(w, list) else [w]) if str(v).isdigit()] if w is not None else keep
            if x[0] == "closes" and n in w and not t.get("count"):              # every member moves towards the middle of all, its place times `to` (0.75 = a quarter nearer)
                P_ = [pair(a["items"][k - 1]["place"]) for k in keep]; mx, my = sum(p[0] for p in P_) / len(P_) + dx, sum(p[1] for p in P_) / len(P_) + dy; f = max(.72, min(1.4, num(o.get("to"), .8))); acts.append(["moves", x[1], {"to": [round(mx + (t["place"][0] - mx) * f, 1), round(my + (t["place"][1] - my) * f, 1)], "in": num(o.get("in"), .8)}])
            elif n in w: acts.append([x[0], round(x[1] + (0 if t.get("count") else each * w.index(n)), 3) if num(x[1]) is not None else x[1], o])
        if acts: t["acts"] = acts
        out.append(t)
    return out

# ---------- the Editor: the orchestrator ----------
plain = lambda t: re.sub(r"[^a-z]", "", str(t).lower())
def named(plan):
    """-> ({agent: {moment: [lines]}}, [names that are no agent]) out of the table === who works ==="""
    b = plan.partition("=== who works ===")[2]; all_ = [r["n"] for r in X.rows(plan)]; me = {plain(x): k for k, v in AGENTS.items() for x in (k, v)}; out, odd = {}, []
    for l in b.splitlines():
        C = [c.strip() for c in l.strip().strip("|").split("|", 2)]
        if not l.strip().startswith("|") or len(C) < 3 or C[0].lower() == "moment" or not C[0].strip("-: ") or C[2].strip(" .-|").lower() in ("", "none"): continue
        if plain(C[1]) not in me: odd.append(C[1]); continue
        N = all_ if re.search(r"\ball\b", C[0], re.I) else [n for a, z in re.findall(r"(\d+)(?:\s*[-–]\s*(\d+))?", C[0]) for n in range(int(a), int(z or a) + 1)]
        for n in dict.fromkeys(N):
            if n in all_: out.setdefault(me[plain(C[1])], {}).setdefault(str(n), []).append(C[2].strip(" |"))
    return out, odd
def bad_lead(plan, cut, T):
    bad = X.bad_plan(plan, cut, T)
    if not cut or not X.rows(plan): return bad
    N, odd = named(plan); both = lambda n, f: [AGENTS[k] for k in N if fam(k) == f and n in N[k]]
    if "=== who works ===" not in plan: return bad + ["the table === who works === with | moment | agent | lines | is missing"]
    if odd: bad.append(f"no agent is called {', '.join(sorted(set(odd)))}; there are: {', '.join(AGENTS.values())}")
    for r in X.rows(plan):
        n = str(r["n"]); full = r["said"]["how"] == "full"; sc = both(n, "scene")
        for f in ("scene", "words"):
            if len(both(n, f)) > 1: bad.append(f"row {n}: {' and '.join(both(n, f))} are both assigned; one agent of a work for each moment, the one that fits")
        if full and sc and sc[0] not in ("Scene, room", "Scene, space") or not full and sc == ["Scene, room"]: bad.append(f"row {n}: {sc[0]} does not fit speaker {r['said']['how']}")
        if (r["old"] or r["new"] or r["big"] or r["said"]["how"] in ("beside", "small", "away")) and not sc: bad.append(f"row {n} shows something, but no Scene agent is assigned to it")
        if r["new"] and not both(n, "things"): bad.append(f"row {n} needs a new thing, but no Thing maker is assigned to it")
        if not both(n, "words") and "".join(X.key(w[0]) for w in X.words_in(cut["words"], r)) != X.key(r["big"]): bad.append(f"row {n}: words are spoken, but no Words agent is assigned to it")
    return bad[:16]
FORM = X.FORM.replace("What stays the same: two or three lines", "=== who works ===\n| moment | agent | lines |\n(moment: 3, or 3, 5-7, or all. agent: its whole name as in the list of agents, like Scene, standing things. lines: what this agent has to do there, short: who, what, on which spoken word; beside the plan's row, not the row again. No line for an agent that is not needed there.)\nWhat stays the same: two or three lines")
def lead(job, maker):
    import flow_work as FW
    t = TW.data(job, "talk"); d = K.root(job.run.name, "editor"); TW.bench_of(job, d, {"video": t["film"], "words": t["words"], "views": t["views"], "seconds": t["seconds"], "fps": X.FPS, "w": t["w"], "h": t["h"]}); T = known(job.run); before = next((job.earlier(g) for g in job.gives if job.run.Q[g]["gate"]), None); C = safe.read_json(os.path.join(d, "cut.json"))
    text = FW.own_things(job.agent) + [FW.told(job.run.Q[x], job.read(x)) for x in job.used] + ["THE STORE: THINGS THAT ARE DRAWN AND READY (name: what is known of it)\n" + X.told_things(T), "THE STORE: ARRANGEMENTS OF THEM THAT STAND READY\n" + told_arrangements(arrangements(job.run)), "THE STORE: SOUNDS AND MUSIC\n" + "\n".join(f"- {c['id']}: {c['what'][:90]}" for k in ("sounds", "music") for c in safe.read_json(os.path.join(APP, "resources", "cards", k + ".json"), []) if (c.get("use") or {}).get("file")), X.examples("\n".join(job.read(x)["text"] for x in job.used))]
    if before and not before.get("none"): text.append("YOUR PLAN AS IT STANDS\n" + before["text"])
    elif C: text.append(f"YOU WERE BROKEN OFF. The last cut you tried: {json.dumps([{'from': p['s'], 'to': p['e']} for p in C['passages']])}.")
    text += TW.notes(job) + ["YOUR JOB NOW: " + ("change the plan (and the cut, if the note touches it) as the note says; what it does not touch stays letter for letter." if job.notes else "choose the passages, find the leading picture, plan the moments, and name for every moment who works.") + FORM]; w, over = W.hands(job, maker, d, ["talk", "cut"], 40)
    try:
        said = maker.talk(job, w, "\n\n".join(x for x in text if x))
        for k in range(5):
            plan = re.split(r"=== ?plan ?===", said)[-1].strip(); C = safe.read_json(os.path.join(d, "cut.json")); bad = bad_lead(plan, C, T)
            if not bad: break
            if k == 4: raise Broke("the plan could not be used after five tries: " + "; ".join(bad[:3]))
            said = maker.talk(job, w, "The plan cannot be used yet:\n- " + "\n- ".join(bad) + "\nGive the whole plan again in the same form.")
    finally: over.set(); w.close()
    N, _ = named(plan); assigned(job.run, {k: {"part": moments_told(N.get(k) or {}), "workers": []} for k in AGENTS}); head = f"The short: {C['seconds']:.2f} s, out of the talk " + ", ".join(f"{clock(p['s'])}-{clock(p['e'])}" for p in C["passages"]) + "\n\n"
    return {**{g: content(plan, [], {"cut": C, "plan": X.coded(plan), "named": N}) if job.run.Q[g]["gate"] else content(head + K.spoken(C["words"]), [], {"cut": C}) for g in job.gives}, "said": f"{C['seconds']:.1f} s, {len(X.rows(plan))} moments; assigned {len(N)} of {len(AGENTS)} agents: " + "; ".join(f"{AGENTS[k]} at {len(N[k])}" for k in AGENTS if k in N)}

def moments_told(M):
    L_ = sorted(map(int, M)); G = []
    for n in L_: G[-1].__setitem__(1, n) if G and G[-1][1] == n - 1 else G.append([n, n])
    return ("moment" + "s" * (len(L_) > 1) + " " + ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in G)) if L_ else ""
def assigned(run, new):
    """who was assigned for what: {agent: {"part", "workers": [step ids]}}"""
    with DRAW: f = os.path.join(run.folder, "flow", "assigned.json"); os.makedirs(os.path.dirname(f), exist_ok=True); D = safe.read_json(f, {}) or {}; [D.__setitem__(k, {**(D.get(k) or {}), **v}) for k, v in new.items()]; safe.write_json(f, D)

# ---------- what a block sees ----------
class See:
    """one look at the job: the plan's rows, who is named, the short's words, the earlier tables of the same agent"""
    def __init__(self, ctx):
        self.job = j = ctx["_job"]; self.id = who(ctx); self.k = fam(self.id); self.plan = TW.data(j, "plan"); self.R = X.rows(self.plan); N = TW.data(j, "named"); self.M = N.get(self.id) or {}; self.me = [r for r in self.R if str(r["n"]) in self.M]; self.A = {str(r["n"]): r for r in self.R}
        try: self.d = X.home_of(j)
        except Broke: self.d = None
        self.S = K.setup(self.d) if self.d else {}; self.N = safe.read_json(self.S["words"], []) if self.S.get("words") else TW.data(j, "cut")["words"]; self.up = self.S.get("h", 0) > self.S.get("w", 0)
        self.scenes = X.has(j, "scenes") or {}
        for r in self.R: r["stands"] = X.standing(self.scenes.get(str(r["n"])))
    def at(self, n, w):
        """the second at which a word is spoken in a moment"""
        q = X.key((str(w or "").split() or [""])[0]); r = self.A.get(str(n)); return next((x[1] for x in X.words_in(self.N, r) if q and X.key(x[0]) == q), None) if r else None
def words_told(s, r): return " ".join(f"{w[0]}@{w[1]:.2f}" for w in X.words_in(s.N, r)) or "(silence)"
def before(ctx):
    """not named by the plan, or everything in the store: nobody is called. Looked at again only because something before it changed, and it still fits: nobody is called either"""
    s = See(ctx); j = s.job
    none = lambda why: {**{g: content(f"({why})", [], {"home": s.d, "scenes": {}, "plan": s.plan} if s.k == "scene" else {"home": s.d, "words": {}, "asked": {}, "plan": s.plan} if s.k == "words" else {"made": []}) for g in j.gives}, "said": why}
    if j.run.d.get("testing"):                                                 # the app's test of one agent on a finished video: made from nothing, not taken from that video
        with j.run.lock: (j.run.d.get("blocks") or {}).pop(j.key, None)
        return None
    if s.k == "eye": return None
    if not s.M: return none(f"Not assigned")
    if s.k == "things" and not (j.notes or j.problems) and not new_things(s): return none("Not called: the store has everything the plan names: " + ", ".join(sorted({x for r in s.me for x in r["old"]})))
    old = next((c["data"] for g in j.gives if (c := j.earlier(g)) and (c.get("data") or {}).get("of")), None)
    if old and j.mode == "adjust" and not (j.notes or j.problems or j.again) and old["of"] == order_of(s):
        if s.k == "words":
            q, b = X.timed(s.R, s.N, old["asked"], {int(n) for n in s.M}); M, said = drawn(s, s.scenes, q); F = X.word_faults(s.me, M)
            if not b and not F: return {**{g: content(j.earlier(g)["text"], [], (j.earlier(g) or {}).get("data")) for g in j.gives}, "said": "It still fits: nobody was called"}
        if s.k == "things" or s.k == "scene" and not set(q["thing"] for v in old["scenes"].values() for q in v.get("things") or [] if q.get("thing")) - set(known(j.run)): return {**{g: j.earlier(g) for g in j.gives}, "said": "It still fits: nobody was called"}
def order_of(s): return hashlib.sha1(json.dumps([s.M, [[r[k] for k in ("n", "a", "b", "speaker", "picture", "things", "big word")] for r in s.me]], sort_keys=True).encode()).hexdigest()
def new_things(s):
    T, out = {X.key(n) for n in known(s.job.run)}, {}
    for r in s.me:
        here = X.key(" ".join(s.M[str(r["n"])]))
        for n, about in r["new"] if len(r["new"]) < 2 or not any(X.key(x) in here for x, _ in r["new"]) else [x for x in r["new"] if X.key(x[0]) in here]:
            if X.key(n) not in T and len(about) >= len(out.get(n, "")): out[n] = about
    return out
def drawn(s, scenes, wd, at=(), pics=False):
    """the page out of these tables, measured; and drawn, when pictures are asked for. The same tables are measured once"""
    LT = [t for r in s.R for t in X.times(r)]; st = os.path.join(TW.store_of(s.job.run), "things"); mark = hashlib.sha1(json.dumps([s.plan, scenes, wd, max((os.path.getmtime(f) for f in glob.glob(os.path.join(glob.escape(X.STAGE), "*.js")) + glob.glob(os.path.join(glob.escape(st), "*.js"))), default=0)], sort_keys=True, ensure_ascii=False).encode()).hexdigest(); f = os.path.join(s.d, "measured", mark + ".json")
    with DRAW:
        had = safe.read_json(f)
        if had is None or at:
            X.page(s.job.run, s.d, s.plan, scenes, wd); P, M, said = X.camera(s.d, at, () if had is not None else LT)
            if had is None: os.makedirs(os.path.dirname(f), exist_ok=True); had = {"m": [[k, v] for k, v in M.items()], "said": [x for x in said if x.startswith(("error", "BROKE"))][:4]}; safe.write_json(f, had, None)
        else: P = {}
    M = {k: v for k, v in had["m"]}; return (P, M, had["said"]) if pics else (M, had["said"])

# ---------- what the workers are told ----------
def brief(ctx):
    """the whole order for the manager and the reviewer: the thought, and only the moments this agent is named for"""
    s = See(ctx); j = s.job; me = s.R if s.k == "eye" else s.me; out = ["\n".join(l for l in s.plan.splitlines()[:4] if not l.strip().startswith("|"))]
    if s.S: out.append(f"THE PICTURE is {s.S['w']} x {s.S['h']}, {'upright' if s.up else 'lying'}.")
    out.append("THE MOMENTS" + (" YOU ARE NAMED FOR" if s.k != "eye" else "") + " (every spoken word with its second)\n" + "\n".join(f"Moment {r['n']} | {r['a']:.2f}-{r['b']:.2f} | speaker: {r['speaker']} | things: {r['things'] or 'none'} | big word: {r['big'] or 'none'} | stressed: {r['stressed'] or 'none'} | comes in: {r['comes in']} | feels: {r['what the viewer feels']}\n   words: {words_told(s, r)}\n   the picture: {r['picture']}" + "".join(f"\n   FOR YOU: {x}" for x in s.M.get(str(r["n"]), [])) for r in me))
    if s.k == "scene": out += [things_told(s), "ARRANGEMENTS OF THE STORE\n" + told_arrangements(arrangements(j.run)), base_log(s)]
    if s.k == "words": out.append("ALREADY WRITTEN IN THE PICTURE\n" + "\n".join(f"Moment {r['n']}: {', '.join(r['stands']) or 'nothing'}" for r in me))
    if s.k == "eye":
        out.append(next((j.read(x)["text"] for x in j.used if x == "stills"), ""))
        if (old := next((c for g in j.gives if (c := j.earlier(g)) and c.get("text")), None)): out.append("NAMED THE LAST TIME, sent back and worked on. Look only whether this is good now, and whether a correction broke something; nothing else\n" + old["text"])
    return "\n\n".join(x for x in out if x)
def things_told(s): T = known(s.job.run); use = {X.key(x) for r in s.me for x in r["old"] + [n for n, _ in r["new"]]}; use |= {u.rstrip("s") for u in use}; return "THE THINGS OF THE STORE FOR THIS SHORT\n" + X.told_things(T, [n for n in T if X.key(n) in use] or ["-"])
def base_log(s):
    """where the person stands on the screen before anything is drawn: measured in the empty film"""
    M, _ = drawn(s, {}, {}); return "WHERE THE PERSON IS ON THE SCREEN, measured (percent of the picture)\n" + X.change_log(s.me, M, ("face", "speaker")).replace("nothing drawn", "nobody")
def seconds(s): return "SECONDS OF THE WORDS\n" + "\n".join(f"Moment {r['n']} | {r['a']:.2f}-{r['b']:.2f} | {words_told(s, r)}" for r in s.me)
def facts(ctx):
    """numbers for the workers: nothing of the plan's words"""
    s = See(ctx); out = [f"THE PICTURE is {s.S['w']} x {s.S['h']}, {'upright' if s.up else 'lying'}. All places in percent of it, x from the left, y from the top."]
    if s.k == "scene": out += [things_told(s), "ARRANGEMENTS OF THE STORE\n" + told_arrangements(arrangements(s.job.run)), base_log(s), seconds(s)]
    if s.k == "words":
        M, _ = drawn(s, s.scenes, {}); out += ["\n".join(f"Moment {r['n']} | {r['a']:.2f}-{r['b']:.2f} | stressed: {r['stressed'] or 'none'} | already in the picture, leave out: {', '.join(r['stands']) or r['big'] or 'nothing'} | spoken: {words_told(s, r)}" for r in s.me), "FREE FIELDS\n" + "\n".join(f"Moment {r['n']}: " + ("; ".join(f"x{q[0]}-{q[2]} y{q[1]}-{q[3]}" for q in X.free_on_screen(s.d, r, [q for t in X.times(r) for q in M.get(t) or []])) or "none large: small, at the calmest edge") for r in s.me), "MEASURED: what stands where\n" + X.change_log(s.me, M, ("face", "big", "thing", "card"))]
    return "\n\n".join(out)
def team(ctx): return {x["id"]: x for x in ctx["_job"].step["block"]["steps"] if x.get("role") == "worker"}
GIVES = {"places": "cast", "acts": "cast", "cams": "drawn", "persons": "views", "bigs": "bigs", "texts": "labels", "ways": "joins"}      # the table a worker of a Scene agent gives -> what it is asked for
table_of = lambda x: next((c["what"] for c in x.get("checks") or [] if c.get("check") == "f3"), "")
def wants(ctx):
    """what each assigned worker has to do, as rows under its own name: a worker who is not assigned, or has nothing to do, is not called"""
    s = See(ctx); M = ctx.get("manage") if isinstance(ctx.get("manage"), dict) else {}; A = [str(x.get("id")) for x in L(M, "assign")]; W_ = team(ctx); out = {}
    if s.k != "scene": out = {"for_" + i: [{"id": "all"}] for i in W_ if i in A}; assigned(s.job.run, {s.id: {"workers": [i for i in W_ if i in A or not isinstance(W_[i].get("each"), dict) or W_[i]["each"]["of"] != "wants"]}}); return out
    cast = [c for c in L(M, "cast") if str(row_of(c.get("id"))) in s.M]; draw = {str(row_of(c.get("id"))) for c in cast}; prev = {r["n"]: r for r in s.R}; movers = [i for i in W_ if table_of(W_[i]) == "acts" and i in A]
    R = {"drawn": [{"id": n} for n in sorted(draw, key=int)], "bigs": [{"id": str(r["n"]), "word": r["big"], "person": r["speaker"]} for r in s.me if r["big"]], "labels": [c for c in L(M, "labels") if str(row_of(c.get("id"))) in s.M],
         "views": [{"id": str(r["n"]), "as planned": r["speaker"], "the moment before": prev[r["n"] - 1]["speaker"] if r["n"] - 1 in prev else "-"} for r in s.me if r["said"]["how"] != "away"], "joins": [{"id": str(r["n"]), "planned": r["comes"], "from": prev[r["n"] - 1]["speaker"] if r["n"] - 1 in prev else "the beginning", "to": r["speaker"], "seconds": round(r["b"] - r["a"], 1)} for r in s.me]}
    for i, x in W_.items():
        t = table_of(x); L_ = cast if t == "places" else [c for c in cast if c.get("moves") == i] if t == "acts" else R.get(GIVES.get(t)) or []; out["for_" + i] = L_ if i in A else []
    out["grounds"] = [{"id": str(r["n"])} for r in s.me if str(r["n"]) in draw or r["said"]["how"] != "full"]; assigned(s.job.run, {s.id: {"workers": [i for i in W_ if out["for_" + i]]}}); return out

# ---------- the Scene maker's tables joined ----------
def scenes_of(ctx, s=None):
    """the workers' tables, joined by the names of the cast, in the form the stage draws"""
    s = s or See(ctx); g = {}; [g.setdefault(t, []).extend(L(v, t)) for x, v in ctx.items() if isinstance(v, dict) and x in {y["id"] for y in ctx["_job"].step["block"]["steps"] if y.get("role") in ("worker", "manager")} for t in v if not (x == "manage" and t in ("labels", "assign", "orders"))]; by = lambda t: {str(r.get("id")).strip(): r for r in g.get(t, [])}; un = lambda r, *no: {a: b for a, b in (r or {}).items() if a not in ("id", "role", "remove", "why", *no) and b not in (None, "", [])}
    A = arrangements(s.job.run); P, AC, S = by("places"), by("acts"), {str(r["n"]): {} for r in s.me}; T = known(s.job.run)
    for n, r in ((str(row_of(r.get("id"))), r) for r in g.get("grounds", [])):
        if n in S: S[n].update({k: r[k] for k in ("world", "ground", "earth") if r.get(k) not in (None, "")}); S[n]["camera"] = {"tilt": num(r.get("tilt"), 16)}
    for q in S.values():
        if s.id == "scene_space" and not q.get("world"): q["world"] = "night"
    for c in g.get("cast", []):
        i = str(c.get("id")).strip(); n = str(row_of(i)); p = P.get(i)
        if n not in S or not p: continue
        q = {**un(p), **un(c, "what", "moves")}; acts = (AC.get(i) or {}).get("acts")
        if q.get("arrangement"): q = {k: v for k, v in q.items() if k in ("arrangement", "skip", "shift", "one")}
        if isinstance(acts, list) and acts: q["acts"] = acts
        if q.get("arrangement") in A and not S[n].get("world"): S[n]["world"] = A[q["arrangement"]]["world"]
        if q.get("arrangement") in A: S[n]["camera"] = {**(S[n].get("camera") or {}), "tilt": A[q["arrangement"]]["tilt"]}; A[q["arrangement"]]["ground"] and S[n].update(ground=A[q["arrangement"]]["ground"])
        S[n].setdefault("things", []).extend(expand(q, A))
    for r in g.get("cams", []):
        n = str(row_of(r.get("id")))
        if n in S and S[n].get("things"): S[n]["camera"] = {**(S[n].get("camera") or {}), **{k: r[k] for k in ("from", "moves") if r.get(k)}}
    for r in g.get("persons", []):
        n = str(row_of(r.get("id"))); q = s.A.get(n)
        if n not in S: continue
        if num(r.get("light")) is not None: S[n]["light"] = max(.15, min(1.0, r["light"]))
        if q["said"]["how"] == "full": S[n]["view"] = {**({"zoom": max(1.0, min(1.6, r["zoom"]))} if num(r.get("zoom")) else {}), **({"side": r["side"]} if r.get("side") in ("left", "middle", "right") else {}), **({"push": bool(r["push"])} if r.get("push") is not None else {})}
        elif q["said"]["how"] in ("beside", "small"): S[n]["speaker"] = {**({"place": [r["place"], 0]} if num(r.get("place")) is not None else {}), **({"tall": r["tall"]} if num(r.get("tall")) else {})}
    for r in g.get("bigs", []):
        n = str(row_of(r.get("id")))
        if n in S and s.A[n]["big"]: S[n]["big"] = {**{k: v for k, v in r.items() if k in ("place", "wide", "colour", "slanted", "front") and v is not None}, "text": s.A[n]["big"], "at": s.at(n, s.A[n]["big"]) or s.A[n]["a"]}
    for r in g.get("texts", []):
        n = str(row_of(r.get("id")))
        if n in S and isinstance(r.get("lines"), list) and r["lines"]: S[n].setdefault("cards", []).append({**{k: v for k, v in r.items() if k in ("lines", "place", "tall", "line") and v is not None}, "at": s.at(n, r.get("word")) or s.A[n]["a"] + .15})
    for r in g.get("marks", []):
        n = str(row_of(r.get("id")))
        if n in S and isinstance(r.get("box"), list) and len(r["box"]) == 4: S[n].setdefault("marks", []).append({"box": r["box"], "at": s.at(n, r.get("word")) or s.A[n]["a"] + .15})
    for r in g.get("ways", []):
        n = str(row_of(r.get("id")))
        if n in S and r.get("comes") in X.COMES: S[n]["comes"] = r["comes"]
    for n, v in S.items():
        if v.get("big") and not v["big"].get("front") and s.A[n]["said"]["how"] == "full": v["light"] = min(num(v.get("light"), .5), .5)      # a white word behind him is read only when his room is dark: a number, so code keeps it
        said = {X.key(q.get("letters")) for q in v.get("things") or [] if q.get("letters")}
        if v.get("big") and (X.key(v["big"]["text"]) in said or said and "".join(sorted("".join(said))) == "".join(sorted(X.key(v["big"]["text"])))): v.pop("big")      # it stands there as letters of card already: never twice
        for c in [(v.get("camera") or {}).get("from"), *[m[1] for m in (v.get("camera") or {}).get("moves") or [] if isinstance(m, list) and len(m) > 1]]:
            if isinstance(c, dict) and isinstance(c.get("to"), list) and len(c["to"]) == 2: z = max(1.0, num(c.get("zoom"), 1.0)); far = 50 * (1 - 1 / z) + 5; c["to"] = [round(max(50 - far, min(50 + far, num(x, 50))), 1) for x in c["to"]]      # all places are set for zoom 1 and the middle: looking further aside shows what nobody placed and cuts what they did
        K_ = [T.get(q.get("thing")) or "" for q in v.get("things") or []]
        if v.get("world") == "paper" and v.get("ground") == "floor" and any(re.search(r"origin\s*:\s*'hang'", k) for k in K_): v["ground"] = "wall"; v["camera"] = {**(v.get("camera") or {}), "tilt": 10}      # what hangs would be cut by the floor
        for q in v.get("things") or []:
            if num(q.get("tall")) is not None and num(q.get("wide")) is not None and not q.get("letters"): q.pop("wide")      # one size only: the stage takes the width before the height, and a book "68 high, 28 wide" filled the picture
            if q.get("thing") in flat_things(s.job.run):                       # a drawn picture has one side only: it is never turned
                q.pop("face", None)
                if q.get("acts"): q["acts"] = [a for a in q["acts"] if a[0] != "turns"]
        if v.get("world", "") == "paper" and v.get("ground") == "floor":        # the floor has a far edge, and what stands on it is no floating thing: numbers, so code keeps them
            far = max(6, 50 - .62 * num((v.get("camera") or {}).get("tilt"), 16))
            for q in v.get("things") or []:
                if isinstance(q.get("place"), list) and len(q["place"]) == 2 and num(q["place"][1]) is not None and not (q.get("air") and q["place"][1] < 48): q.pop("air", None); q["place"] = [q["place"][0], max(far, q["place"][1])]
        for q in [*(v.get("things") or []), *([v["big"]] if v.get("big") else [])]:
            if q.get("colour"): q["colour"] = colour(q["colour"])
            for a in q.get("acts") or []:
                if len(a) > 2 and isinstance(a[2], dict) and a[2].get("colour"): a[2]["colour"] = colour(a[2]["colour"])
    return {n: v for n, v in S.items() if v}
KINDS = {"scene": ("face", "speaker", "big", "thing", "card"), "words": ("word",)}
def now(ctx, at=(), pics=False):
    """the film as this block's tables make it now -> (see, scenes, words, ...)"""
    s = See(ctx)
    if s.k == "scene": sc, wd = scenes_of(ctx, s), {}
    else:
        A = asked(ctx, s); sc, wd = s.scenes, X.timed(s.R, s.N, A, {int(n) for n in s.M})[0]; M, _ = drawn(s, sc, wd)
        if inside(s, wd, M): return s, sc, wd, drawn(s, sc, wd, at, pics)
    return s, sc, wd, drawn(s, sc, wd, at, pics)
def hidden_words(s, M):
    """a big word behind him, of which his outline (out of the cut-out, moved by the view) covers more than a quarter, cannot be read. The cure is named: above his hair when there is room, else before him at the collar"""
    out = []; J = {m["row"]: m for m in (safe.read_json(os.path.join(s.d, "measures.json"), {}) or {}).get("rows", [])}
    for r in s.me:
        m = J.get(r["n"])
        for t in X.times(r)[1:2] if m else ():
            Q = M.get(t) or []; v = next((X.box(q) for q in Q if q["kind"] == "view"), None); O = m["outline"]
            for q in Q if v else ():
                if q["kind"] != "big" or q.get("front"): continue
                b = X.box(q); P = [(b[0] + (b[2] - b[0]) * (i + .5) / 24, b[1] + (b[3] - b[1]) * (k + .5) / 6) for i in range(24) for k in range(6)]; at = lambda x, y: (int((x - v[0]) / max(1, v[2] - v[0]) * 20), int((y - v[1]) / max(1, v[3] - v[1]) * 20)); hit = sum(0 <= a < 20 and 0 <= c < 20 and O[c][a] == "#" for a, c in (at(*p) for p in P)) / len(P)
                top = next((k for k in range(20) if any(O[k][a] == "#" for a in range(20) if b[0] <= v[0] + (a + .5) * (v[2] - v[0]) / 20 <= b[2])), 20); top = v[1] + top * (v[3] - v[1]) / 20
                if hit > .25: out.append(f"row {r['n']}, {t:.1f} s: the big {q.get('name')} is hidden behind him by {100 * hit:.0f}%. " + (f"His hair begins at y{top:.0f}: its lower edge has to be above that" if top - 2 > (b[3] - b[1]) * .8 else f"His hair begins at y{top:.0f}, there is no room above it: beside his head, or before him at the collar (front true, place [50, 80], wide at most 86)"))
    return out
COLOURS = ("blue", "red", "white", "grey", "black", "wood", "steel", "brass", "green")
def colour(c):
    """a colour as a small worker says it ("dark cherry red") -> one the stage has"""
    if not isinstance(c, str) or c.startswith("#"): return c
    t = c.lower(); return next((k for k in COLOURS if re.search(rf"\b{k}", t)), "red" if "cherry" in t else "grey" if "gray" in t or "silver" in t else "black" if "dark" in t or "ink" in t else "white" if "light" in t or "pale" in t or "ivory" in t else "blue")
def inside(s, wd, M):
    """a block of words that reaches over the edge is moved in by exactly what is missing: how long a line is only code knows. -> was anything moved"""
    moved = False
    for r in s.me:
        for b in wd.get(str(r["n"])) or []:
            W_ = {" ".join(w[0] for w in l) for l in b["lines"]}; Q = [X.box(q) for t in X.times(r) for q in M.get(t) or [] if q["kind"] == "word" and any(q.get("name") and (q["name"] in l or l in q["name"]) for l in W_)]
            if not Q: continue
            x0, y0, x1, y1 = min(q[0] for q in Q), min(q[1] for q in Q), max(q[2] for q in Q), max(q[3] for q in Q); dx = 3 - x0 if x0 < 3 else 97 - x1 if x1 > 97 else 0; dy = 3 - y0 if y0 < 3 else 95 - y1 if y1 > 95 else 0
            if abs(dx) > .3 or abs(dy) > .3: b["place"] = [round(b["place"][0] + dx, 1), round(b["place"][1] + dy, 1)]; moved = True
    return moved
def in_each_other(s, M):
    """two things of one kind that cover each other by more than half stand in each other (a ring and its members seen behind one another cover less)"""
    out = []
    for r in s.me:
        Q = [q for q in M.get(X.times(r)[1]) or [] if q["kind"] == "thing" and not str(q.get("name")).startswith(("letters", "thread", "steel", "world"))]; Q = [] if len(Q) > 5 else Q; hit = next(((a, b) for i, a in enumerate(Q) for b in Q[i + 1:] if re.sub(r" \d+$", "", a["name"]) == re.sub(r" \d+$", "", b["name"]) and X.cross(X.box(a), X.box(b)) > .5 * min(X.area(X.box(a)), X.area(X.box(b))) and .6 < X.area(X.box(a)) / X.area(X.box(b)) < 1.7), None)
        if hit: out.append(f"row {r['n']}, {X.times(r)[1]:.1f} s: the thing {hit[0]['name']} stands in {hit[1]['name']}: farther apart, or smaller")
    return out
def zoomed(s, sc, f):
    """does the camera of that moment still stand near at its end? Then the cut is the camera's"""
    m = re.search(r"moment (\d+)", f); c = (sc.get(m[1]) or {}).get("camera") or {} if m else {}; L_ = [x[1].get("zoom") for x in c.get("moves") or [] if isinstance(x, list) and len(x) > 1 and isinstance(x[1], dict) and x[1].get("zoom")]; return num(L_[-1] if L_ else (c.get("from") or {}).get("zoom"), 1) > 1.25
def cut_off(s, M):
    """a thing of which more than two fifths lie outside the picture in the middle AND at the end of its moment is not seen as what it is (hanging things come from above; what leaves is seen in the middle)"""
    out = []; hang = {n for n, x in known(s.job.run).items() if re.search(r"origin\s*:\s*'hang'", x)}
    for r in s.me:
        N_ = []
        for t in X.times(r)[1:]: N_.append({q["name"] for q in M.get(t) or [] if q["kind"] == "thing" and re.sub(r" \d+$", "", str(q.get("name"))) not in hang and not str(q.get("name")).startswith(("thread", "world", "knotted", "twig")) and X.box(q)[1] > -250 and X.cross(X.box(q), [0, 0, 100, 100]) < .6 * X.area(X.box(q)) and X.area(X.box(q)) > 150})
        for n in sorted(N_[0] & N_[1])[:1]: q = next(q for q in M[X.times(r)[1]] if q.get("name") == n); b = X.box(q); out.append(f"row {r['n']}, {X.times(r)[1]:.1f} s: the thing {n} is cut off by the edge (it reaches x{b[0]:.0f}-{b[2]:.0f} y{b[1]:.0f}-{b[3]:.0f}): smaller, or set so that all of it is seen")
    return out
def faults_drawn(s, M, said): F = X.scene_faults(s.me, M) + hidden_words(s, M) + in_each_other(s, M) + cut_off(s, M) if s.k == "scene" else X.word_faults(s.me, M); return [re.sub(r"^row ", "moment ", f) for f in F] + [f"the page said: {x}" for x in said][:3]
def seen(ctx): s, _, _, (M, said) = now(ctx); s.job.tell("Draws it and measures"); bad = faults_drawn(s, M, said); return X.change_log(s.me, M, KINDS[s.k]) + ("\n\nCode still finds:\n- " + "\n- ".join(bad) if bad else "")
def pics(ctx):
    """two stills of every moment as it is now"""
    s = See(ctx); at = lambda r: [r["a"] + (r["b"] - r["a"]) * q for q in (.45, .85)]; _, _, _, (P, _, _) = now(ctx, [t for r in s.me for t in at(r)], True); return X.sheets(s.d, [(P[t], f"moment {r['n']}, {t:.1f} s") for r in s.me for t in at(r) if t in P], "scenes")
def grid(ctx):
    s = See(ctx); T = {r["n"]: X.times(r)[2] for r in s.me}; P, _, _ = drawn(s, s.scenes, {}, list(T.values()), True); return X.sheets(s.d, [(X.grid(P[t], s.S), f"moment {n}, {t:.1f} s") for n, t in T.items() if t in P], "words")

# ---------- Words ----------
def asked(ctx, s):
    """lines and spots joined by their names -> the blocks as X.timed reads them. How large a word is on a phone is a number: code keeps it"""
    P = {str(r.get("id")).strip(): r for r in L(ctx.get("spots"), "spots")}; lo, hi = (4.4, 9.0) if s.up else (8.0, 13.0); out = {}
    for r in L(ctx.get("lines"), "lines"):
        i = str(r.get("id")).strip(); n = str(row_of(i)); p = P.get(i) or {}
        if n in s.M: out.setdefault(n, []).append({"lines": [str(x) for x in r.get("lines") or []], "place": p.get("place") if isinstance(p.get("place"), list) else [50, 78], "align": p.get("align") or "center", "size": max(lo, min(hi, num(p.get("size"), lo)))})
    return out

# ---------- things ----------
def todo(ctx):
    s = See(ctx); j = s.job; T = new_things(s) if not (j.notes or j.problems) else {n: "It is in the store already and has to be corrected. " + str((safe.read_json(os.path.join(TW.store_of(j.run), "things", "things.json"), {}).get(n) or {}).get("about", "")) for n in known(j.run) if any(X.key(n) in X.key(str(p.get("item") or "") + str(p.get("problem") or p.get("text"))) for p in [*j.problems, *j.notes])}
    return {"new": [{"id": n, "about": a, "seen in": [f"moment {r['n']}: {r['picture'][:300]}" for r in s.R if any(X.key(x) == X.key(n) for x, _ in r["new"]) or n in r["old"]][:4]} for n, a in T.items()]}
file_of = lambda name: re.sub(r"[^a-z0-9]+", " ", str(name).lower()).strip()
def thing_faults(v, ctx, c):
    """the builder's code for one thing, put into the store and drawn alone -> faults. A broken one is taken out again"""
    j = ctx["_job"]; st = os.path.join(TW.store_of(j.run), "things"); N = [r["id"] for r in L(ctx.get("todo"), "new")]; name = file_of((ctx.get("piece") or {}).get("name") or (N[0] if len(N) == 1 else "")); f = os.path.join(st, name + ".js"); t = str(v); i = t.find("THING(")
    if i < 0 or not name: return ["the answer holds no THING('name', {...})"]
    code = re.sub(r"\n?```\s*$", "", re.sub(r"THING\(\s*(['\"`]).*?\1", lambda m: f"THING({json.dumps(name)}", t[i:], count=1)).strip() + "\n"; old = X.text_of(f)
    if old == code and os.path.isfile(os.path.join(K.root(j.run.name, "things"), name + " 1.jpg")): return []
    safe.write_text(f, code); d = K.root(j.run.name, "things"); P, bad = X.alone(j, d, st, name)
    if bad: safe.write_text(f, old) if old else os.remove(f); return [str(b)[:300] for b in bad]
    X.save(d, name, P); J = safe.read_json(os.path.join(st, "things.json"), {}) or {}; J[name] = {**(J.get(name) or {}), "by": j.run.title(), "about": next((r["about"] for r in L(ctx.get("todo"), "new") if file_of(r["id"]) == name), "")}; safe.write_json(os.path.join(st, "things.json"), J); f_ = os.path.join(os.path.dirname(st), "shows.json"); O = safe.read_json(f_, {}) or {}
    if show_of(j.run): O[name] = show_of(j.run); safe.write_json(f_, O)
    return []
def thing_files(ctx): d = K.root(ctx["_job"].run.name, "things"); return [f for r in L(ctx.get("todo"), "new") for f in [os.path.join(d, file_of(r["id"]) + " 1.jpg")] if os.path.isfile(f)]
def bytes_of(F):
    out = []
    for f in F:
        with open(f if os.path.isabs(f) else os.path.join(APP, f), "rb") as h: out.append(h.read())
    return out
def thing_pics(ctx): return bytes_of(thing_files(ctx))

# ---------- the Eye ----------
def sheets_of(ctx): j = ctx["_job"]; return [f for x in j.used if x == "stills" for f in j.read(x).get("files") or []]
def eye_pics(ctx):
    """the first time all sheets; when it looks again only those that are new"""
    j = ctx["_job"]; F = sheets_of(ctx); old = set(((next((c for g in j.gives if (c := j.earlier(g))), None) or {}).get("data") or {}).get("sheets") or []); return bytes_of([f for f in F if os.path.basename(f) not in old] or F[:1])
def eye_named(ctx):
    """the deciding pair of eyes sees only the sheets of the moments that were named"""
    N = {row_of(r.get("row")) for x, v in ctx.items() if str(x).startswith("look_") for r in L(v, "finds")}; F = []
    for f in sheets_of(ctx):
        m = re.search(r"rows? (\d+) to (\d+)", os.path.basename(f))
        if not m or any(n is not None and int(m[1]) <= n <= int(m[2]) for n in N): F.append(f)
    return bytes_of(F or sheets_of(ctx)[:1])

def route(ctx):
    """"scenes" and "words" become the agent that was assigned to that moment, "things" the maker who drew it"""
    N = TW.data(ctx["_job"], "named"); out = []
    for f in L(ctx.get("decide"), "faults"):
        n = str(row_of(f.get("row"))); t = {"scenes": "scene"}.get(f.get("to"), f.get("to")); k = next((a for a in N if fam(a) == t and n in N[a]), None)
        if k: out.append({**f, "to": k})
    return {"faults": out}

# ---------- what the agent gives ----------
def after(ctx):
    s = See(ctx); j = s.job; out = {}
    if j.run.d.get("testing") and s.d:                                         # the test's copy is thrown away: what each call cost and said is kept beside its pages
        import shutil
        for f in ("ledger.jsonl", "talk.jsonl"):
            if os.path.isfile(a := os.path.join(j.run.folder, "flow", f)): shutil.copyfile(a, os.path.join(s.d, f"test {s.id} {f}"))
    if s.k == "things":
        N = [file_of(r["id"]) for r in L(ctx.get("todo"), "new")]; F = thing_files(ctx); return {g: content("Made now, and in the store from now on: " + ", ".join(N), F, {"made": N, "of": order_of(s)}) for g in j.gives}
    if s.k == "eye":
        T = L(ctx.get("route"), "faults"); return {g: content("\n".join(f"- moment {f.get('row')}, {f.get('at')} s, {f.get('to')}: {f.get('fault')} -> {f.get('fix')}" for f in T) or "Nothing found.", [], {"sheets": [os.path.basename(f) for f in sheets_of(ctx)]}) for g in j.gives}
    s, sc, wd, (M, said) = now(ctx); bad = faults_drawn(s, M, said); extra = "\n\nCode still finds:\n- " + "\n- ".join(bad) if bad else ""
    for g in j.gives: out[g] = content(X.change_log(s.me, M, KINDS[s.k]) + extra, [], {"home": s.d, "scenes": sc, "plan": s.plan, "of": order_of(s)} if s.k == "scene" else {"home": s.d, "words": wd, "asked": asked(ctx, s), "plan": s.plan, "of": order_of(s)})
    return out

PLACE_KEYS = {"id", "place", "tall", "wide", "face", "lean", "roll", "near", "air", "front", "to", "sag", "ring", "scatter", "one", "says", "state", "from", "end", "on map", "from map", "end map", "skip", "shift", "colour", "remove", "count", "thing"}
# ---------- the checks: a fault goes to the worker whose table it names ----------
def check(v, ctx, c):
    """c: {"what": the worker whose table this is} looks at the table alone; {"what": "drawn"} at the end draws everything and measures"""
    s = See(ctx); out = []; w = c.get("what"); steps = [x["id"] for x in ctx["_job"].step["block"]["steps"] if not x.get("code")]
    def add(text, t=None, i=None):
        """the fault, its table, and at the end of the block the worker who wrote that moment's row"""
        t = t or w; m = re.search(r"\d+", text); n = str(row_of(i)) if i is not None else m[0] if m else ""; S_ = [x for x in steps if isinstance(ctx.get(x), dict) and any(str(row_of(r.get("id"))) == n for r in L(ctx[x], t))] if w == "drawn" else []
        out.append({"text": text, "table": t, "row": str(i) if i is not None else None, **({"step": S_[-1]} if S_ else {})})
    if w == "drawn":
        _, _, _, (M, said) = now({**ctx, "_job": ctx["_job"]}); [add(f, "cams" if "cut off by the edge" in f and zoomed(s, scenes_of({**ctx, "_job": ctx["_job"]}, s), f) else "spots" if s.k == "words" else "bigs" if ": the big" in f else "texts" if ": the card" in f else "places") for f in faults_drawn(s, M, said)]; return out
    want = [str(r.get("id")) for r in L(ctx.get("wants"), c["of"])] if c.get("of") else []; T = L(v, w); have = {str(r.get("id")).strip() for r in T}
    if c.get("of"): [add(f"{i}: there is no row for it", None, i) for i in want if i not in have]; [add(f"{i}: nobody asked for it", None, i) for i in sorted(have - set(want))]
    if w == "cast":
        N = {X.key(n): n for n in known(s.job.run)}; A = arrangements(s.job.run)
        for r in T:
            n = str(row_of(r.get("id")))
            if n not in s.M: add(f"{r.get('id')}: the name begins with the number of one of your moments, like 2/ring", None, r.get("id"))
            if r.get("arrangement") and r["arrangement"] not in A: add(f"{r.get('id')}: there is no arrangement \"{r['arrangement']}\"; there are: {'; '.join(A)}", None, r.get("id"))
            if not r.get("arrangement") and not r.get("letters") and X.key(r.get("thing")) not in N and X.key(r.get("thing")).rstrip("s") not in N: add(f"{r.get('id')}: there is no thing \"{r.get('thing')}\" in the store", None, r.get("id"))
            if X.key(r.get("thing")) == "papertag" and not [x for x in r.get("says") or [] if str(x).strip()]: add(f"{r.get('id')}: a tag with nothing written on it says nothing: says is missing (\"says\": [\"small line\", \"BIG\"], state written 1)", None, r.get("id"))
        for r in s.me:
            if (r["old"] or r["new"]) and not any(row_of(x.get("id")) == r["n"] for x in T): add(f"moment {r['n']} shows {r['things']}, but nothing of it is in the cast")
    if w == "cast":
        W_ = team(ctx); A_ = [str(x.get("id")) for x in L(v, "assign")]; odd = [x for x in A_ if x not in W_ and not any(r.get("id") == x and r.get("remove") for r in L(v, "assign"))]; kind = {t: [i for i in W_ if table_of(W_[i]) == t] for t in GIVES}; need = {"places": bool(T), "bigs": any(r["big"] for r in s.me)}
        if odd: add(f"assign: there is no worker {', '.join(odd)}; there are: {', '.join(W_)}")
        [add(f"assign: this needs {' or '.join(kind[t])}") for t, q in need.items() if q and kind[t] and not set(kind[t]) & set(A_)]
        for r in T:
            if r.get("moves") != "still" and r.get("moves") not in [i for i in kind["acts"] if i in A_]: add(f"{r.get('id')}: moves is still, or one of {', '.join(kind['acts'])}, who is then also in assign", None, r.get("id"))
    if w in ("places", "acts"):
        F = X.forms(); cast = {str(r.get("id")).strip(): r for r in L(ctx.get("manage"), "cast")}
        for r in T:
            i = str(r.get("id")).strip(); q = s.A.get(str(row_of(i)))
            if not q: continue
            if w == "places" and not (cast.get(i) or {}).get("arrangement") and not r.get("on map") and not r.get("from map") and (not isinstance(r.get("place"), list) or len(r["place"]) != 2): add(f"{i}: place is [x, y] in percent", None, i)
            if w == "places" and not (cast.get(i) or {}).get("arrangement"):
                odd = [k for k in r if k not in PLACE_KEYS]
                if odd: add(f"{i}: unknown: {', '.join(odd)} (what changes with time is not yours; one place, one size)", None, i)
                n_ = num((cast.get(i) or {}).get("count"), 1)
                if n_ > 1 and not any(r.get(k) for k in ("to", "ring", "scatter", "from map", "from")) and len(r.get("one") or {}) < n_ - 1: add(f"{i}: {n_:.0f} of them, but nothing says how they stand: to [x, y] (a line from place to there), ring or scatter", None, i)
                if num(r.get("tall")) is None and num(r.get("wide")) is None: add(f"{i}: how large? tall (percent of the picture's height) or wide is missing", None, i)
            for a in (r.get("acts") if isinstance(r.get("acts"), list) else []) if w == "acts" else []:
                if not isinstance(a, list) or len(a) < 2 or not isinstance(a[0], str) or num(a[1]) is None: add(f"{i}: an act is [\"verb\", second, {{...}}]", None, i); continue
                o = a[2] if len(a) > 2 and isinstance(a[2], dict) else {}
                if a[0] == "closes" and (cast.get(i) or {}).get("arrangement"): continue
                if (cast.get(i) or {}).get("arrangement") and a[0] == "moves": add(f"{i}: a whole arrangement is not moved to one place; to draw it together use [\"closes\", second, {{\"to\": 0.78, \"in\": 0.8}}]", None, i); continue
                if num(o.get("up")) is not None and not 3 <= o["up"] <= 45: add(f"{i}: up is how far it rises in percent of the picture's height, 3 to 45, not {o['up']}", None, i)
                if num(o.get("size")) is not None and not .3 <= o["size"] <= 2.5: add(f"{i}: size is 0.3 to 2.5 times", None, i)
                if a[0].lower() not in F["verbs"]: add(f"{i}: there is no verb \"{a[0]}\"; there are: {', '.join(F['verbs'])}", None, i)
                if not q["a"] - .6 <= a[1] <= q["b"] + .3: add(f"{i}: {a[0]} at {a[1]} s lies outside moment {q['n']} ({q['a']:.2f}-{q['b']:.2f})", None, i)
        if w == "places":
            G = {str(row_of(r.get("id"))): r for r in L(v, "grounds")}; need = {str(r.get("id")) for r in L(ctx.get("wants"), "grounds")}
            for n in sorted(need, key=int):
                g = G.get(n) or {}; full = s.A[n]["said"]["how"] == "full"
                if g.get("world") not in (("room", "night") if full else ("paper", "night")): add(f"moment {n}: world is " + ("room or night: he fills the picture" if full else "paper or night: he does not fill the picture") + " (table grounds)", "grounds", n)
    if w == "cams":
        for r in T:
            q = s.A.get(str(row_of(r.get("id"))))
            for m in r.get("moves") or [] if q else []:
                if not isinstance(m, list) or len(m) < 2 or num(m[0]) is None or not isinstance(m[1], dict): add(f"{r['id']}: a move is [second, {{\"to\": [x, y], \"zoom\": 1, \"in\": 0.7}}]", None, r["id"]); continue
                if not q["a"] - .6 <= m[0] <= q["b"]: add(f"moment {r['id']}: the move at {m[0]} s lies outside it ({q['a']:.2f}-{q['b']:.2f})", None, r["id"])
                if m[1].get("zoom") is not None and not .8 <= num(m[1]["zoom"], 0) <= 6: add(f"moment {r['id']}: zoom is 0.8 to 6", None, r["id"])
    if w == "persons":
        last = None
        for r in sorted((r for r in T if s.A.get(str(row_of(r.get("id"))))), key=lambda r: row_of(r["id"])):
            q = s.A[str(row_of(r["id"]))]
            if q["said"]["how"] != "full": last = None; continue
            if not 1 <= num(r.get("zoom"), 0) <= 1.6 or r.get("side") not in ("left", "middle", "right"): add(f"moment {q['n']}: zoom 1.0 to 1.6, side left, middle or right", None, r["id"])
            elif last and last[0] == q["n"] - 1 and abs(last[1] - r["zoom"]) < .15 and last[2] == r["side"]: add(f"moments {last[0]} and {q['n']} show him the same way: 0.2 apart in zoom, or another side", None, r["id"])
            last = (q["n"], num(r.get("zoom"), 1.1), r.get("side"))
    if w == "bigs":
        for r in T:
            if not isinstance(r.get("place"), list) or len(r["place"]) != 2 or not 8 <= num(r.get("wide"), 0) <= 96: add(f"{r.get('id')}: place is [x, y] of its middle, wide 8 to 96, percent of the picture", None, r.get("id"))
    if w == "texts":
        for r in T:
            if not isinstance(r.get("lines"), list) or not 1 <= len(r["lines"]) <= 2 or any(len(str(x)) > 34 for x in r["lines"]): add(f"{r.get('id')}: lines is one or two short lines", None, r.get("id"))
    if w == "ways":
        Q = sorted((r for r in T if row_of(r.get("id"))), key=lambda r: row_of(r["id"])); [add(f"moment {r['id']}: comes is one of {', '.join(X.COMES)}", None, r["id"]) for r in Q if r.get("comes") not in X.COMES]; [add(f"moments {a['id']} and {b['id']} both come in by {b['comes']}: the loud way never twice running", None, b["id"]) for a, b in zip(Q, Q[1:]) if row_of(b["id"]) == row_of(a["id"]) + 1 and a.get("comes") == b.get("comes") != "cut"]
    if w == "lines": _, bad = X.timed(s.R, s.N, asked({"lines": v}, s), {int(n) for n in s.M}); out += [{"text": b.replace("row ", "moment ", 1), "table": "lines", "row": None} for b in bad]
    if w == "spots": want = {str(r.get("id")).strip() for r in L(ctx.get("lines"), "lines")}; [add(f"{i} has no place", None, i) for i in sorted(want - have)]
    if w == "faults": [add(f"{r.get('to')}: to is one of {', '.join(c['to'])}", None, None) for r in T if r.get("to") not in c["to"]]
    return out
