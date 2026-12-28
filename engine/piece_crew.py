# STEP 3 of the night of 28 December 2026 (research/inside the app/who tells whom): inside every agent a Sonnet manager gives jobs to Haiku workers, code runs and measures each piece, what fails goes back to the manager's order (no Sonnet ever builds in a worker's place), a Sonnet reviewer looks when the manager wants one. Read from the disk each time.
# A piece is one LAYER(...) call; an agent's layer file is its pieces one after the other, so two workers never write into the same place. Kept: layers/<agent>/<job>.js, layers/<agent>/jobs.json
import concurrent.futures, json, os, re, shutil
import bench as B, piece_team as T, record, safe
from flow import Broke, content
KIND, text_of = T.KIND, T.text_of
HAIKU_TRIES = 3                                                                 # the first and two more; then the manager writes the order anew, once
def way(S): f = os.path.join(KIND, f"crew {S['way'].removesuffix(' ask')}.md"); return text_of(f if os.path.isfile(f) else os.path.join(KIND, "crew team.md"))
def folder(S, i): d = os.path.join(S["d"], "layers", i); os.makedirs(d, exist_ok=True); return d
def jobs_faults(o, plan):
    if not isinstance(o, dict) or not isinstance(o.get("jobs"), list) or not o["jobs"]: return ["it is not one JSON object with \"jobs\""]
    ids = [str(j.get("id")) for j in o["jobs"]]; return [f"the job id '{i}' is not small letters, numbers and _" for i in ids if not re.fullmatch(r"[a-z][a-z0-9_]*", i)] + ([f"two jobs have the same id"] if len(set(ids)) < len(ids) else []) + [f"job {j.get('id')} has no order" for j in o["jobs"] if not j.get("order")]
HEADS = ("YOUR SKILL\n", "THE STYLE OF THE FILM\n", "THE KIT YOUR WORKERS BUILD WITH", "THE MATERIAL (each", "HOW YOU WRITE THE JOBS\n")
def cut(s): return re.split("\n\n(?=" + "|".join(re.escape(h) for h in HEADS) + ")", s)
def crew(job, maker):
    S = T.setup(job); i = job.agent["id"]; plan = next(job.read(x)["text"] for x in job.used if (job.read(x).get("data") or {}).get("plan")); g = job.gives[0]
    if not T.wanted(S, plan, i): return {g: content("Not needed in this film.", [], {"layer": i, "not_needed": True}), "said": "not needed"}
    shutil.rmtree(folder(S, i), ignore_errors=True); folder(S, i); d = S["d"]; S["starts"] = [float(m['from']) for m in T.moments(plan)[1:]]
    system = "\n\n".join([text_of(os.path.join(KIND, "manager aims.md" if S["way"].startswith("team aims") else "manager.md")).replace("{WORK}", S["of"][i]["work"]), "YOUR SKILL\n" + T.skill(S, i), "THE STYLE OF THE FILM\n" + S["style"], "THE KIT YOUR WORKERS BUILD WITH (each of them has it whole)\n" + S["kit"], "THE MATERIAL (each of them has this list)\n" + T.W.told_material(), "HOW YOU WRITE THE JOBS\n" + way(S) + (f"\nEvery piece is one LAYER(\"{i}\", ...) call and the workers know it: give no layer a name of its own; the job\'s id is only for you. Give a job \"z\": 35 when its things lie behind the man, 50 when they lie in front of him; leave it out where that says nothing. A worker may answer that an order cannot be: he is asked to say so." if S.get("up") else "")]); mine = []
    if S.get("managers"):      # "managers: low": less thinking, and the long texts (kit, style, material) word for word the same for all five, so they are paid once and read again at a twentieth
        for x in ("THE STYLE OF THE FILM\n", "THE KIT YOUR WORKERS BUILD WITH", "THE MATERIAL (each"): system = "\n\n".join(p for p in cut(system) if not p.startswith(x))
        mine, system = [system], T.shared(S)
    w = maker.plain(job, "sonnet", system, i + ".manager", "first", S.get("managers") or "medium", **({"cache": True} if mine else {}))
    try:
        a = maker.talk(job, w, "\n\n".join(mine + T.brief(job, S, i, plan) + ["THE PICTURE is the reference, one still a second: the level, not a pattern to copy.\n\nYOUR JOB NOW: write the jobs." + (T.STRIPS if S.get("strips") else "")]), [T.sheet(d, w=300), *(T.strips(d, T.named_clips(S, plan, i)) if S.get("strips") else [])])
        for _ in range(2):
            o = T.obj(a); bad = jobs_faults(o, plan); record.check(job.run.name, i, "manager", "jobs", bad)
            if not bad: break
            a = maker.talk(job, w, "Not yet: " + "; ".join(bad) + ". Answer with the whole again.")
    finally: w.close()
    if bad: raise Broke(f"the manager of {i} wrote no jobs that can be read")
    T.why(job, i, o.get("decisions"), "sonnet manager"); safe.write_json(os.path.join(folder(S, i), "jobs.json"), o); J = o["jobs"]
    with concurrent.futures.ThreadPoolExecutor(8) as X: list(X.map(lambda j: (takes if S["way"].startswith("team aims") else piece)(job, maker, S, i, j, o, plan), J))
    laid(S, i, J); bad, F, M = together(S, i, plan); record.check(job.run.name, i, "pieces together", "joined", bad)
    if o.get("review", True) or bad:
        faults = look(job, maker, S, i, o, plan, bad)
        if faults: mended(job, maker, S, i, o, plan, faults); bad, F, M = together(S, i, plan); record.check(job.run.name, i, "pieces together", "after the reviewer", bad)
    log = T.log_of(M, i); safe.write_text(os.path.join(d, "layers", f"{i}.log"), log or "nothing with a name"); return {g: content("WHERE MY THINGS STAND (measured by code)\n" + log, [], {"layer": i}), "said": f"{len(J)} jobs"}
def laid(S, i, J): safe.write_text(os.path.join(S["d"], "layers", f"{i}.js"), "\n\n".join(f"/* {j['id']} */\n" + text_of(f) for j in J if os.path.isfile(f := os.path.join(folder(S, i), f"{j['id']}.js"))))
def together(S, i, plan):
    page = T.stage(S, [i, *(S["of"][i].get("after") or [])], f"try {i}")
    try: F, said, M = T.seen(S, page, T.times(plan), f"try {i}", T.grid(plan))
    except B.No as e: return [f"the page broke: {str(e)[:600]}"], {}, {}
    return [f"the page said: {x[:400]}" for x in said][:6] + T.faults_of(M, i, starts=S.get('starts') or ()), F, M
def span(j):
    s = j.get("seconds"); s = s if isinstance(s, list) and len(s) == 2 and all(isinstance(x, (int, float)) for x in s) else [0, 24.9]; return s
def tried(S, i, j, code):
    """one piece alone on the stage -> (faults, places)"""
    a, z = span(j); p = T.W.stage_page(S["d"], f"try {i} {j['id']}", {**{x: T.text_of(q) for x in (S["of"][i].get("after") or []) if os.path.isfile(q := os.path.join(S["d"], "layers", f"{x}.js"))}, i: code}, S["z"], S["js"])      # with the layers before it: a passage there ends what stands in the scene
    try: F, said, M = T.seen(S, p, [round(a + (z - a) * .6, 2)], f"try {i} {j['id']}", [round(k * .4 + .2, 2) for k in range(62)])
    except B.No as e: return [f"the page broke: {str(e)[:600]}"], {}
    N = {round(t, 1): [x for x in L if x["layer"] == i] for t, L in M.items()}; out = [f"the page said: {x[:400]}" for x in said][:5] + T.faults_of(M, i, starts=S.get('starts') or ()); early = [t for t, L in N.items() if L and (t < a - .8 or t > z + .8 and S["of"][i].get("after"))]
    if early: out.append(f"your things stand at {early[0]:.1f} s; your seconds are {a:g} to {z:g}")
    if S["of"][i].get("named", True) and not any(L for t, L in N.items() if a <= t <= z): out.append(f"nothing with a data-name is seen between {a:g} and {z:g} s")
    H = [t for t, L in N.items() if L and a <= t <= z]
    if H and z - H[-1] > 1.6: out.append(f"your things are last seen at {H[-1]:g} s, your seconds run to {z:g}: a thing belongs to the scene it begins in and leaves with it, unless it is given through: true with its own end")
    b = j.get("box")
    if isinstance(b, list) and len(b) == 4:
        for t, L in N.items():
            for x in L:
                if x["text"] and (x["x0"] < b[0] - 12 or x["y0"] < b[1] - 12 or x["x1"] > b[0] + b[2] + 12 or x["y1"] > b[1] + b[3] + 12): out.append(f"at {t} s \"{x['name']}\" stands at x {x['x0']} to {x['x1']}, y {x['y0']} to {x['y1']}; your box is x {b[0]} to {b[0] + b[2]}, y {b[1]} to {b[1] + b[3]}"); break
            else: continue
            break
    return out, M
def order(S, i, j, o):
    a, z = span(j); N = safe.read_json(T.W.PIECE["words"], []); said = " ".join(f"{w.strip()}[{x:.2f}]" for w, x, y in N if a - .3 <= x <= z + .3)
    return "\n\n".join(([f"YOUR DEPTH: the third argument of LAYER is {j['z']}" + (" (behind the man)." if j["z"] < 40 else " (in front of the man).")] if S.get("up") and isinstance(j.get("z"), (int, float)) else []) + (["WHAT HOLDS FOR ALL WORKERS OF THIS LAYER\n" + (o["shared"] if isinstance(o["shared"], str) else json.dumps(o["shared"], ensure_ascii=False))] if o.get("shared") else []) + ["YOUR ORDER\n" + (j["order"] if isinstance(j["order"], str) else json.dumps(j["order"], ensure_ascii=False, indent=1)), f"YOUR SECONDS: {a:g} to {z:g}. The words spoken in them, each with the second it begins: {said or 'none'}"] + ([f"YOUR BOX: x {j['box'][0]} to {j['box'][0] + j['box'][2]}, y {j['box'][1]} to {j['box'][1] + j['box'][3]}. What is to be read stays inside it."] if isinstance(j.get("box"), list) and len(j["box"]) == 4 and all(isinstance(q, (int, float)) for q in j["box"]) else []))
def named(a, i): return re.sub(r"\bLAYER\(\s*([\"'`])[\w\- ]*\1", f'LAYER("{i}"', a or "")      # a worker who writes his job's name there has built the right thing: code puts the layer's name in (in nearly every run of step 3 a try was lost on it, once a new order)
def no(a): return (re.findall(r"(?m)^\W*ORDER:\s*(.+)$", a or "") or [""])[0].strip()
def worker_system(S, i): return "\n\n".join([text_of(os.path.join(KIND, "worker.md")).replace("{ID}", i), *([text_of(os.path.join(KIND, "worker up.md"))] if S.get("up") else []), "THE KIT\n" + S["kit"], "THE STYLE OF THE FILM\n" + S["style"], "THE MATERIAL\n" + T.W.told_material()])
def piece(job, maker, S, i, j, o, plan, faults=None):
    """one Haiku, one piece; code sends exact faults back. NO SONNET EVER WRITES A PIECE (the owner's word, 28 December 2026): after three tries the job goes back to its manager, who finds what was wrong in his ORDER and writes it anew; a fresh Haiku has three tries at that; what still fails stays as it is and is written down"""
    f = os.path.join(folder(S, i), f"{j['id']}.js"); tail = "Answer with one ```js block."; best = None; word = ""
    for turn in ("", "again "):
        text = order(S, i, j, o)
        if faults: text += "\n\nYOUR PIECE AS IT IS\n```js\n" + text_of(f) + "\n```\n\nSOMEBODY LOOKED AT IT AND SENDS IT BACK\n" + "\n".join(f"- at {p.get('at')} s: {p.get('seen')} Wanted: {p.get('wanted')}" for p in faults) + "\n\nYOUR JOB NOW: mend exactly this, leave the rest as it stands. " + tail
        else: text += "\n\nYOUR JOB NOW: write your piece. " + tail
        w = maker.plain(job, "haiku", worker_system(S, i), f"{i}.{j['id']}", turn + ("mend" if faults else "first"), "low")
        try:
            a = maker.talk(job, w, text)
            for k in range(HAIKU_TRIES):
                c, bad = T.layer_code(named(a, i), i); q = re.sub(r"```.*?```", "", a or "", flags=re.S).strip()
                if faults and len(q) > 40: record.line(job.run.name, {"what": "why", "agent": i, "worker": j["id"], "by": "haiku", "about": "what he says beside his code", "chose": "the worker says", "assumed": q[:500]})      # goes to whoever compares old and new; until 05:15 nobody read it
                if not bad: bad, _ = tried(S, i, j, c)
                record.check(job.run.name, i, f"{j['id']} (haiku)", turn + ("mend " if faults else "") + f"try {k + 1}", bad)
                if c and (best is None or len(bad) <= len(best[1])): best = (c, bad)      # the later of two equal ones
                if S.get("up") and no(a): word = no(a); record.line(job.run.name, {"what": "up", "agent": i, "worker": j["id"], "says": word})
                if not bad: safe.write_text(f, c); return
                if word and not turn: break      # he says the order is at fault: straight to the one who wrote it
                if k < HAIKU_TRIES - 1: a = maker.talk(job, w, "Code ran it alone and found:\n- " + "\n- ".join(bad[:8]) + "\n\nMend it. " + tail)
        finally: w.close()
        if not turn: j = reordered(job, maker, S, i, j, o, best, bad, word)
    if best: safe.write_text(f, best[0]) if not (faults and os.path.isfile(f)) else None; record.line(job.run.name, {"what": "left", "agent": i, "worker": j["id"], "faults": best[1]})
def takes(job, maker, S, i, j, o, plan):
    """the way "team aims": three Haikus build the same order each for himself, with the clips before their eyes; code runs each; a Sonnet who wrote none of it picks from stills. NOBODY BUT A HAIKU WRITES CODE"""
    f = os.path.join(folder(S, i), f"{j['id']}.js"); N = T.named_clips(S, plan, i); body = json.dumps(j, ensure_ascii=False); N = [c for c in N if c in body] or N
    def one(k):
        w = maker.plain(job, "haiku", worker_system(S, i) + "\n\nWhat your order leaves free is yours to choose: choose it from the pictures and the described ranges of the kit, for this one thing, not the examples' values.", f"{i}.{j['id']}", f"take {k}", "low"); best = None
        try:
            a = maker.talk(job, w, order(S, i, j, o) + (T.STRIPS.replace("further ", "") if N else "") + "\n\nYOUR JOB NOW: write your piece. Answer with one ```js block.", T.strips(S["d"], N) if N else [])
            for q in range(HAIKU_TRIES):
                c, bad = T.layer_code(named(a, i), i)
                if not bad: bad, _ = tried(S, i, {**j, "id": f"{j['id']} {k}"}, c)
                if S.get("up") and no(a): said.append(no(a)); record.line(job.run.name, {"what": "up", "agent": i, "worker": j["id"], "says": no(a)})
                record.check(job.run.name, i, f"{j['id']} (haiku)", f"take {k}, try {q + 1}", bad)
                if c and (best is None or len(bad) <= len(best[1])): best = (c, bad)
                if not bad: break
                if q < HAIKU_TRIES - 1: a = maker.talk(job, w, "Code ran it alone and found:\n- " + "\n- ".join(bad[:8]) + "\n\nMend it. Answer with one ```js block.")
        finally: w.close()
        return best
    said = []
    for turn in range(2):
        with concurrent.futures.ThreadPoolExecutor(3) as X: L = [b for b in X.map(one, "ABC"[:max(1, min(3, S.get("takes") or 3))]) if b]
        good = [b for b in L if not b[1]]
        if good or turn: break
        j = reordered(job, maker, S, i, j, o, min(L, key=lambda b: len(b[1])) if L else None, ["no worker gave code that can be read"], " / ".join(said))
    if not L: record.line(job.run.name, {"what": "left", "agent": i, "worker": j["id"], "faults": ["nothing that can be read"]}); return
    if not good: good = [min(L, key=lambda b: len(b[1]))]; record.line(job.run.name, {"what": "left", "agent": i, "worker": j["id"], "faults": good[0][1]})
    if len(good) == 1: safe.write_text(f, good[0][0]); return
    a, z = span(j); TT = [round(a + (z - a) * q, 2) for q in ((.12, .4, .65, .9) if z - a > 6 else (.35, .75))]; rows = []
    for n, (c, _) in zip("ABC", good):
        p = T.W.stage_page(S["d"], f"pick {i} {j['id']} {n}", {**{x: T.text_of(q) for x in (S["of"][i].get("after") or []) if os.path.isfile(q := os.path.join(S["d"], "layers", f"{x}.js"))}, i: c}, S["z"], S["js"]); F = T.seen(S, p, TT, f"pick {i} {j['id']} {n}", [])[0]; rows.append([(q, f"{n}  {t:.1f} s") for t, q in F.items()])
    w = maker.plain(job, "sonnet", "Several workers each built the same small order for a video. You see their results in stills, one row for each. You pick the one that does what the order means and looks best to a viewer; you change nothing.", f"{i}.reviewer", "picks", "low")
    try: a = maker.talk(job, w, order(S, i, j, o) + '\n\nYOUR JOB NOW: pick. Answer with one ```json block: {"best": "A" | "B" | "C", "because": "one sentence", "mend": [at most 2 of {"at": second, "seen": "...", "wanted": "..."} for what is plainly wrong in the best one, or nothing]}', [B.jpg(S["d"], B.board(rows, len(TT), 480), f"pick {i}")])
    finally: w.close()
    r = T.obj(a) or {}; k = "ABC".find(str(r.get("best") or "A")[:1]); safe.write_text(f, good[k if 0 <= k < len(good) else 0][0]); record.line(job.run.name, {"what": "review", "agent": i, "worker": j["id"], "faults": [{"picked": r.get("best"), "of": len(good), "because": r.get("because"), "mend": r.get("mend")}]})
    M = [p for p in r.get("mend") or [] if isinstance(p, dict) and p.get("wanted")]
    if M: piece(job, maker, S, i, j, o, plan, M)
def reordered(job, maker, S, i, j, o, best, bad, word=""):
    """the manager looks at his own order: why could it not be built? -> the job with a new order. He writes no code"""
    w = maker.plain(job, "sonnet", "\n\n".join([text_of(os.path.join(KIND, "manager.md")).replace("{WORK}", S["of"][i]["work"]), "THE KIT YOUR WORKERS BUILD WITH\n" + S["kit"]]), i + ".manager", "new order", "low")
    try: a = maker.talk(job, w, "ONE OF YOUR JOBS\n" + json.dumps(j, ensure_ascii=False, indent=1) + "\n\nThe worker tried it three times. Its best try:\n```js\n" + (best[0] if best else "nothing that could be read") + "\n```\nWhat code still finds:\n- " + "\n- ".join(best[1] if best else bad) + (f"\n\nTHE WORKER HIMSELF SAYS ABOUT YOUR ORDER: {word}" if word else "") + '\n\nYOUR JOB NOW: find what in the job made this happen (an order that contradicts itself or the kit, a number that cannot be, something missing) and write the job anew so that a fresh worker can do it. You write no code. Answer with one ```json block: {"job": {the whole job in the same form, with the same id}, "began": "manager" | "worker" | "orchestrator" | "kit" | "check", "decisions": [{"about", "chose", "instead_of", "because", "assumed"}]}')
    finally: w.close()
    r = T.obj(a) or {}; T.why(job, i, r.get("decisions"), "sonnet manager"); n = r.get("job"); n = {**j, **n, "id": j["id"]} if isinstance(n, dict) and n.get("order") else j; record.line(job.run.name, {"what": "review", "agent": i, "worker": j["id"], "faults": [{"new order": True, "began": r.get("began")}]})
    for x in o["jobs"]: x["id"] == j["id"] and x.update(n)
    safe.write_json(os.path.join(folder(S, i), "jobs.json"), o); return n
def look(job, maker, S, i, o, plan, bad):
    """the reviewer of this one layer: did the workers do what the manager wrote, and do the pieces fit together"""
    M = T.moments(plan); F = together(S, i, plan)[1]; w = maker.plain(job, "sonnet", text_of(os.path.join(KIND, "reviewer.md")), i + ".reviewer", "looks", "low")
    try: a = maker.talk(job, w, "\n\n".join(["THE ORDER THE MANAGER HAD\n" + T.order_of(S, plan, i), "THE JOBS HE GAVE\n" + json.dumps(o["jobs"], ensure_ascii=False, indent=1), "WHAT CODE FOUND WITH ALL PIECES TOGETHER\n" + ("\n".join("- " + b for b in bad) or "- nothing"), "THE PICTURE: stills of this layer with those that lie there already; other layers are still missing.\n\nYOUR JOB NOW: answer in the form."]), [B.jpg(S["d"], B.board([[(q, f"{t:.1f} s") for t, q in list(F.items())[k:k + 3]] for k in range(0, len(F), 3)], 3, 620), f"crew {i}")])
    finally: w.close()
    r = T.obj(a) or {}; L = [p for p in r.get("faults") or [] if isinstance(p, dict) and p.get("weight") != "small"]; record.line(job.run.name, {"what": "review", "agent": i, "faults": r.get("faults")}); return L
def elsewhere(job, S, i, p):
    """a fault this layer's reviewer saw in somebody else's layer: kept for the reviewer of the whole film"""
    f = os.path.join(S["d"], "elsewhere.json"); L = safe.read_json(f, []); L.append({"seen by": i, "in": p.get("job"), "at": p.get("at"), "seen": p.get("seen"), "wanted": p.get("wanted")}); safe.write_json(f, L); record.line(job.run.name, {"what": "elsewhere", "agent": i, "fault": L[-1]})
def mended(job, maker, S, i, o, plan, L):
    J = {j["id"]: j for j in o["jobs"]}; by = {}
    for p in L:
        n = str(p.get("job")); k = n if n in J else next((x for x in J if re.search(rf"\b{re.escape(x)}\b", n)), None) or (next(iter(J)) if len(J) == 1 and n in ("", "None", i) else None)
        if k: by.setdefault(k, []).append(p)
        else: elsewhere(job, S, i, p)      # until 05:15 such a fault went to the first worker of this layer, who had nothing to do with it (seen in 3f: he tore a right piece out)
    for k, P in by.items():      # a change may take the letters out of the old box: the box goes with it, or the worker stands between two orders (seen in 3f)
        n = next((p["box"] for p in reversed(P) if isinstance(p.get("box"), list) and len(p["box"]) == 4 and all(isinstance(q, (int, float)) for q in p["box"])), None)
        if n: J[k]["box"] = n
    safe.write_json(os.path.join(folder(S, i), "jobs.json"), o)
    with concurrent.futures.ThreadPoolExecutor(8) as X: list(X.map(lambda k: piece(job, maker, S, i, J[k], o, plan, by[k]), by))
    laid(S, i, o["jobs"])
def mend(job, maker, S, i, plan, problems):
    """faults of the film's reviewer: the manager says whose each is, its worker mends"""
    S["starts"] = [float(m['from']) for m in T.moments(plan)[1:]]; o = safe.read_json(os.path.join(folder(S, i), "jobs.json")); w = maker.plain(job, "sonnet", text_of(os.path.join(KIND, "manager mends.md")), i + ".manager", "mend", "low"); T_ = sorted({round(float(p["at"]), 2) for p in problems if isinstance(p.get("at"), (int, float))})[:6] or T.times(plan)[:3]; F, _, _ = T.seen(S, T.stage(S), T_, f"mend {i}")
    try: a = maker.talk(job, w, "\n\n".join(["THE JOBS YOU GAVE\n" + json.dumps(o["jobs"], ensure_ascii=False, indent=1), "THE PIECES AS THEY ARE\n```js\n" + text_of(os.path.join(S["d"], "layers", f"{i}.js")) + "\n```", "THE KIT\n" + S["kit"], "SENT BACK BY SOMEBODY WHO SAW THE WHOLE FILM\n" + json.dumps(problems, ensure_ascii=False, indent=1), "THE PICTURE shows those seconds of the whole film.\n\nYOUR JOB NOW: answer in the form."]), [B.jpg(S["d"], B.board([[(q, f"{t:.1f} s") for t, q in list(F.items())[k:k + 3]] for k in range(0, len(F), 3)], 3, 620), f"mend {i}")])
    finally: w.close()
    r = T.obj(a) or {}; T.why(job, i, r.get("decisions"), "sonnet manager"); L = [p for p in r.get("mends") or [] if isinstance(p, dict)]
    if L: mended(job, maker, S, i, o, plan, L)
    bad, F, M = together(S, i, plan); record.check(job.run.name, i, "pieces together", "after the film's reviewer", bad); log = T.log_of(M, i); safe.write_text(os.path.join(S["d"], "layers", f"{i}.log"), log or "nothing with a name"); return log
