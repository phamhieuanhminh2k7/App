# STEP 2 of the night of 28 December 2026 (research/inside the app/who tells whom): Opus plans, agents of one Sonnet each build a layer, code joins and measures, a reviewer looks. Read from the disk each time.
#   lead     Opus: the film's idea and an order for every agent it needs, in the form of the project's WAY (engine/kinds/piece/way <way>.md)
#   askback  (only in ways that have it) every agent says in one short call what it understood, assumes and asks; Opus answers all in one call
#   agent    one Sonnet writes one layer file; code runs it, measures it, sends faults back (twice at most); it sees its own stills once
#   join     code: all layers on one stage, three stills of every moment beside the reference, what code found
#   eye      Sonnet: looks at the stills, names faults and whose they are; those agents mend; at most two rounds
import concurrent.futures, json, os, re, shutil, threading, time
import bench as B, bench_piece as P, piece_work as W, record, safe
from flow import Broke, content
KIND, text_of = W.KIND, W.text_of
def cfg(job):
    """{way, down}: from the resource 'way' (a line 'way: x', a line 'down: folder')"""
    t = "\n".join(job.read(x)["text"] for x in job.used if x in ("way", "handed_down")) or ""; g = lambda k: (re.search(rf"(?m)^{k}:\s*(.+)$", t) or [0, ""])[1].strip(); return {"way": g("way") or "prose", "down": g("down"), "cache": g("cache") == "yes", "look": g("look") or "whole", "compare": g("compare") == "yes", "strips": g("strips") == "yes", "same": g("same plan as"), "up": g("up") == "yes", "managers": g("managers"), "form": g("plan form"), "takes": int(g("takes") or 3)}
_cfg = {}
def setup(job):
    v = job.run.name; c = cfg(job)
    if c["down"]: _cfg[v] = c; safe.write_json(os.path.join(B.home(v), "cfg.json"), c)
    c = _cfg.get(v) or safe.read_json(os.path.join(B.home(v), "cfg.json"), {}); d = W.bench_of(job); D = c["down"]; works = safe.read_json(os.path.join(D, "works.json"), []); return {**c, "d": d, "works": works, "of": {x["id"]: x for x in works}, "kit": text_of(os.path.join(D, "kit.md")), "js": text_of(os.path.join(D, "kit.js")), "style": text_of(os.path.join(D, "style.md")), "z": {x["id"]: x["z"] for x in works}}
def words(d):
    N, out, L = safe.read_json(W.PIECE["words"], []), [], []
    for w, a, b in N: L.append(f"{w.strip()}[{a:.2f}]"); out += [" ".join(L)] * (w.strip()[-1:] in ".?!"); L = [] if w.strip()[-1:] in ".?!" else L
    return "\n".join(out + [" ".join(L)] * bool(L))
def sheet(d, T=None, w=380): T = T or [s + .5 for s in range(25) if s + .5 < 24.8]; F = [round(t * 30) for t in T]; R = B.ref_pictures(d, F); return B.jpg(d, B.board([[(R[f], f"{f / 30:.1f} s") for f in F[k:k + 5]] for k in range(0, len(F), 5)], 5, w), "reference")
def clips(d): C = P.materials()["clips"]; c = [(P.frame(n, x["seconds"] * .4), n) for n, x in C.items()]; return B.jpg(d, B.board([c[k:k + 5] for k in range(0, len(c), 5)], 5, 380), "clips")
def strips(d, names, n=6):
    """the clips named, each at n seconds of its own with the second written on it, five clips a sheet"""
    C = P.materials()["clips"]; L = [c for c in C if c in names]; rows = [[(P.frame(c, x), f"{c} {x:.1f} s") for x in [C[c]["seconds"] * (k + .5) / n for k in range(n)]] for c in L]; return [B.jpg(d, B.board(rows[k:k + 5], n, 300), "strips") for k in range(0, len(rows), 5)]
def named_clips(S, plan, i):
    """the clips in this agent's own orders"""
    T = order_of(S, plan, i).split("WHAT THE OTHERS PUT")[0].split("YOUR ORDERS")[-1]; return [c for c in P.materials()["clips"] if c in T]
STRIPS = "\n\nThe further pictures show the clips of your orders at six seconds each, the second written on it, always the whole 1280 x 720 picture: choose start and crop by them."
def fence(a, lang): M = re.findall(rf"```{lang}\s*\n(.*?)```", a, re.S); return max(M, key=len) if M else ""
def obj(a):
    """the first whole JSON object or list in a text"""
    t = fence(a, "json") or a; k = min([i for i in (t.find("{"), t.find("[")) if i >= 0], default=-1)
    if k < 0: return None
    try: return json.JSONDecoder().raw_decode(t[k:])[0]
    except ValueError:
        try: return json.JSONDecoder().raw_decode(re.sub(r",(\s*[}\]])", r"\1", t[k:]))[0]
        except ValueError: return None
def why(job, agent, L, by):
    """the record of why: written by the model itself, with its answer"""
    for x in L if isinstance(L, list) else []:
        if isinstance(x, dict): record.line(job.run.name, {"what": "why", "agent": agent, "by": by, **{k: str(x.get(k) or "") for k in ("about", "chose", "instead_of", "because", "assumed")}})
WHY = 'a decision log for the people who make the next film, "decisions": 2 to 6 of what you settled that could have been done another way: {"about", "chose", "instead_of", "because", "assumed": what you took for granted without being told, or "nothing"}'

# ---------- Opus ----------
def same(S, name):
    """a run may take the plan and the answers of another one, so that only what lies below them differs"""
    f = os.path.join(os.path.dirname(S["d"]), S["same"], name) if S.get("same") else ""; return text_of(f) if f and os.path.isfile(f) else None
def kit_short(S):
    """one line for each function: its name and its first sentence"""
    f = os.path.join(S["down"], "kit short.md")
    if os.path.isfile(f): return text_of(f)
    return "\n".join(f"- {n}: {x}" for n, x in re.findall(r"(?m)^\*\*K\.(\w+)\(.*?\)\*\*\s*(.+?[.;:])(?:\s|$)", S["kit"]))
def lead(job, maker):
    S = setup(job); d = S["d"]
    if (p := same(S, "plan.md")) is not None: safe.write_text(os.path.join(d, "plan.md"), p); return {job.gives[0]: content(p, [], {"plan": True}), "said": "The plan of " + S["same"]}
    f = os.path.join(KIND, f"way {S['form'] or S['way']}.md"); way = text_of(f if os.path.isfile(f) else os.path.join(KIND, "way table.md")); system = text_of(os.path.join(KIND, "lead.md"))
    body = "\n\n".join(["THE WORDS, each with the second it begins (the film is 24.9 seconds long)\n" + words(d), "THE AGENTS YOU MAY CALL\n" + "\n".join(f"- {x['id']} ({x['name']}): {x['work']}" + (f" Begins after: {', '.join(x['after'])}." if x.get("after") else "") for x in S["works"]), "THE STYLE (every agent has it)\n" + S["style"], *(["THE KIT THE AGENTS BUILD WITH (every agent has it)\n" + S["kit"]] if "idea" not in (S["form"] or S["way"]) else ["WHAT THE AGENTS' KIT CAN DO (they have its description; what is not here they would have to draw by hand, which looks poor)\n" + kit_short(S)] if S["form"] else []), "THE MATERIAL\n" + W.told_material(), "HOW YOU WRITE YOUR ORDERS\n" + way,
        "THE PICTURES: 1. the reference, one still a second. 2. and after: the free clips, with their names (and the seconds, where several stand side by side).\n\nYOUR JOB NOW: plan the film and write the orders."])
    w = maker.plain(job, "opus", system, "lead", "first", "high")
    try:
        a = maker.talk(job, w, body, [sheet(d), *(strips(d, list(P.materials()["clips"])) if S.get("strips") else [clips(d)])])
        for _ in range(2):
            bad = plan_faults(S, a); record.check(job.run.name, "lead", "", "plan", bad)
            if not bad: break
            a = maker.talk(job, w, "Not yet: " + "; ".join(bad) + ". Answer with the whole again.")
    finally: w.close()
    o = obj(a) or {}; why(job, "lead", o.get("decisions") if isinstance(o, dict) else None, "opus"); safe.write_text(os.path.join(d, "plan.md"), a); return {job.gives[0]: content(a, [], {"plan": True}), "said": "The plan stands"}
def plan_faults(S, a):
    if S["way"] == "prose": out = [] if re.search(r"(?m)^## FILM", a) else ["the part ## FILM is missing"]; ids = re.findall(r"(?m)^## (\w+)", a); return out + ([] if any(i in S["of"] for i in ids) else ["no agent has a part of its own (## <id>)"]) + ([] if moments(a, S) else ["the list of moments in the JSON block is missing"])
    o = obj(a)
    if not isinstance(o, dict): return ["it is not one JSON object"]
    out = [f"'{k}' is missing" for k in ("film", "moments", "orders", "decisions") if not o.get(k)]; ids = {str(m.get("id")) for m in o.get("moments") or []}
    for r in o.get("orders") or []:
        if r.get("agent") not in S["of"]: out.append(f"there is no agent '{r.get('agent')}'")
        if str(r.get("moment")) not in ids | {"all"}: out.append(f"an order names the moment '{r.get('moment')}', which is not in the list")
        b = r.get("box")
        if b is not None and not (isinstance(b, list) and len(b) == 4 and all(isinstance(x, (int, float)) for x in b)): out.append(f"box of {r.get('agent')}/{r.get('moment')} is not [x, y, width, height]")
    return out[:12]
def moments(plan, S=None): o = obj(plan); return [m for m in (o or {}).get("moments") or [] if isinstance(m, dict)] if isinstance(o, dict) else []
def wanted(S, plan, i):
    """has the plan work for this agent"""
    if S["way"] == "prose": return bool(re.search(rf"(?m)^## {i}\b", plan))
    return any(r.get("agent") == i for r in (obj(plan) or {}).get("orders") or [])
def order_of(S, plan, i):
    """what this agent reads of the plan"""
    if S["way"] == "prose": return "THE WHOLE PLAN OF THE ORCHESTRATOR (the part headed ## " + i + " is your order; the others are for the other agents)\n" + re.sub(r'"decisions"\s*:\s*\[.*?\]\s*(,|(?=\}))', "", plan, flags=re.S)
    o = obj(plan); mine = [r for r in o["orders"] if r.get("agent") == i]; M = {r.get("moment") for r in mine}
    return "\n\n".join(["THE FILM\n" + json.dumps(o["film"], ensure_ascii=False), "ITS MOMENTS\n" + "\n".join(json.dumps(m, ensure_ascii=False) for m in o["moments"]), "YOUR ORDERS, one a line\n" + "\n".join(json.dumps(r, ensure_ascii=False) for r in mine),
        "WHAT THE OTHERS PUT INTO THE SAME MOMENTS (not yours; so that you know what stands beside you)\n" + ("\n".join(json.dumps({k: r.get(k) for k in ("agent", "moment", "what", "from", "to", "box") if r.get(k) not in (None, "")}, ensure_ascii=False) for r in o["orders"] if r.get("agent") != i and r.get("moment") in M) or "nothing")])

# ---------- asking back ----------
def askback(job, maker):
    S = setup(job)
    if (p := same(S, "answers.md")) is not None: safe.write_text(os.path.join(S["d"], "answers.md"), p); o = {k: re.findall(r"(?m)^- (.+)$", b) for k, b in re.findall(r"(?ms)^## (\w+)\n(.*?)(?=^## |\Z)", p)}; return {job.gives[0]: content(p, [], {"answers": o}), "said": "The answers of " + S["same"]}
    plan = next(job.read(x)["text"] for x in job.used if (job.read(x).get("data") or {}).get("plan")); I = [i for i in S["of"] if wanted(S, plan, i)]; form = text_of(os.path.join(KIND, "ask.md"))
    def one(i):
        w = maker.plain(job, "sonnet", form, i, "asks", "low")
        try: a = maker.talk(job, w, "\n\n".join(["YOUR WORK\n" + S["of"][i]["work"], "YOUR SKILL\n" + skill(S, i), "THE KIT\n" + S["kit"], order_of(S, plan, i)]))
        finally: w.close()
        return i, obj(a) or {"asks": [], "raw": a}
    with concurrent.futures.ThreadPoolExecutor(6) as X: R = dict(X.map(one, I))
    for i, o in R.items():
        for x in o.get("assumes") or []: record.line(job.run.name, {"what": "assumes", "agent": i, "text": str(x)})
    w = maker.plain(job, "opus", text_of(os.path.join(KIND, "lead.md")), "lead", "answers", "medium")
    try: a = maker.talk(job, w, "YOUR PLAN\n" + plan + "\n\nBefore they begin, your agents told in their own words what they understood, what they take for granted and what they do not know:\n" + json.dumps(R, ensure_ascii=False, indent=1) + '\n\nYOUR JOB NOW: correct what was understood wrongly or assumed wrongly, answer what was asked, settle what two of them expect differently. Say nothing about what is right already. Where your own plan was wrong, change it here. Answer with one JSON object {"<agent id>": ["one short, exact sentence", ...], "all": [...]}, only for those who need it.')
    finally: w.close()
    o = obj(a) or {}; T = "\n\n".join(f"## {k}\n" + "\n".join(f"- {x}" for x in (v if isinstance(v, list) else [v])) for k, v in o.items()); safe.write_text(os.path.join(S["d"], "answers.md"), T); return {job.gives[0]: content(T or "nothing", [], {"answers": o}), "said": f"{sum(len(x.get('asks') or []) for x in R.values())} questions, {sum(len(v) for v in o.values() if isinstance(v, list))} answers"}

# ---------- a layer ----------
def skill(S, i): return text_of(os.path.join(S["down"], f"{i}.md"))
def stage(S, only=None, name="page"):
    """the page of all layers that are there (or only these)"""
    L = {i: text_of(f) for i in S["of"] if (only is None or i in only) and os.path.isfile(f := os.path.join(S["d"], "layers", f"{i}.js"))}
    if name == "page": [os.remove(os.path.join(S["d"], "page", f"{i}.js")) for i in S["of"] if i not in L and os.path.isfile(os.path.join(S["d"], "page", f"{i}.js"))]
    return W.stage_page(S["d"], name, L, S["z"], S["js"])
def seen(S, page, T, name, measure=None):
    """stills at T and the places at `measure` -> ({t: file}, what the page said, {t: places})"""
    q = os.path.join(S["d"], "stills", name); shutil.rmtree(q, ignore_errors=True); os.makedirs(q, exist_ok=True); files = {t: os.path.join(q, f"{t:06.2f}.jpg") for t in T}; M = measure if measure is not None else sorted(T)
    r = B.camera(S["d"], page, [{"t": t, "file": f} for t, f in files.items()], measure=M, wait=400); return files, [x for x in r["said"] if not x.startswith("log")], dict(zip(M, r["measured"]))
def times(plan, i=None, S=None, per=(.3, .8)):
    M = moments(plan); return sorted({round(float(m["from"]) + (float(m["to"]) - float(m["from"])) * q, 2) for m in M for q in per})
def grid(plan):
    """where code measures: every 0.4 s, and closer where one moment turns into the next"""
    return sorted({round(k * .4 + .2, 2) for k in range(62)} | {round(float(m["from"]) + q, 2) for m in moments(plan)[1:] for q in (.05, .15, .3, .45)})
def log_of(M, layer):
    """the change log, by code: where everything this agent put there stands, and from when to when"""
    out = {}
    for t in sorted(M):
        for x in M[t]:
            if x["layer"] == layer: out.setdefault(x["name"], []).append((t, x))
    rows = []
    for n, L in out.items():
        runs, k = [], 0
        for a in range(1, len(L) + 1):
            if a == len(L) or L[a][0] - L[a - 1][0] > .8: runs.append(L[k:a]); k = a
        for q in runs: m = q[len(q) // 2][1]; rows.append(f"{n}: {q[0][0]:.1f} to {q[-1][0]:.1f} s, box x {m['x0']} to {m['x1']}, y {m['y0']} to {m['y1']}" + (f", words \"{m['text']}\"" if m["text"] else ""))
    return "\n".join(rows)
def faults_of(M, layer, box=None, starts=()):
    """letters out of the picture; letters covered by, or covering, another layer's letters; things outside their ordered box"""
    out = {}
    for t, L in M.items():
        mine = [x for x in L if x["layer"] == layer]
        for x in mine:
            for y in L if x["text"] and not any(0 <= t - s < .75 for s in starts) else []:        # his head: the measured box of the cut-out is 420 points wide at size 1, head and headphones fill it
                if y["layer"] == "man" and not y["name"].startswith("ground") and y["z"] > x["z"] and y["y0"] < x["y1"]:
                    c, q = min(x["x1"], y["x1"]) - max(x["x0"], y["x0"]), .15 * (x["x1"] - x["x0"])
                    if c > q and not any(f'points of \"{x["name"]}\"' in k for k in out): out.setdefault(f"his head covers {c} of the {x['x1'] - x['x0']} points of \"{x['name']}\" ({x['text'][:30]}): it stands at x {x['x0']} to {x['x1']}, he at x {y['x0']} to {y['x1']}. Either it lies beside him, or, when it is meant to lie IN FRONT of him, the third argument of LAYER is 50", t)
            if x["text"] and (x["x0"] < 0 or x["y0"] < 0 or x["x1"] > 1280 or x["y1"] > 720): out.setdefault(f"\"{x['name']}\" ({x['text'][:30]}) reaches out of the picture: x {x['x0']} to {x['x1']}, y {x['y0']} to {x['y1']}", t)
            for y in L:      # the same thing of the kit in two layers at one place (a band is drawn, it has no text to compare)
                if y["layer"] != layer and y["name"] == x["name"] and not x["text"] and not x["name"].startswith("ground") and min(x.get("o", 1), y.get("o", 1)) >= .5:
                    w, h = min(x["x1"], y["x1"]) - max(x["x0"], y["x0"]), min(x["y1"], y["y1"]) - max(x["y0"], y["y0"])
                    if w > 0 and h > 0 and w * h > .6 * min((x["x1"] - x["x0"]) * (x["y1"] - x["y0"]), (y["x1"] - y["x0"]) * (y["y1"] - y["y0"])): out.setdefault(f"\"{x['name']}\" stands there twice, in {layer} and in {y['layer']}, one on the other. Only one of the two may draw it", t)
            for y in L:      # the same words drawn by two layers: one of them built what is not his
                if x["text"] and y["layer"] != layer and y["text"] and (len(x["text"]) > 3 and x["text"] in y["text"] or len(y["text"]) > 3 and y["text"] in x["text"]) and min(x.get("o", 1), y.get("o", 1)) >= .5 and min(x["x1"], y["x1"]) - max(x["x0"], y["x0"]) > 40 and min(x["y1"], y["y1"]) - max(x["y0"], y["y0"]) > 10: out.setdefault(f"the same words stand there twice, in {layer} (\"{x['name']}\") and in {y['layer']} (\"{y['name']}\"): {x['text'][:40]}. Only one of the two may draw them", t)
            for y in L:
                if y is x or any(0 <= t - s < .75 for s in starts) or min(x.get("o", 1), y.get("o", 1)) < .5 or not (x["text"] and y["text"]) or y["layer"] == layer and (y["name"], y["text"], y["x0"], y["y0"]) >= (x["name"], x["text"], x["x0"], x["y0"]): continue      # each pair once; two things of one name are two things (blind until 04:48)
                w, h = min(x["x1"], y["x1"]) - max(x["x0"], y["x0"]), min(x["y1"], y["y1"]) - max(x["y0"], y["y0"])
                if w > 6 and h > 6 and w * h > .12 * min((x["x1"] - x["x0"]) * (x["y1"] - x["y0"]), (y["x1"] - y["x0"]) * (y["y1"] - y["y0"])) and x["text"] not in y["text"] and y["text"] not in x["text"]: out.setdefault(f"\"{x['name']}\" ({x['text'][:30]}) and \"{y['name']}\" of {y['layer']} ({y['text'][:30]}) stand on each other", t)
    return [f"at {t:.1f} s: {k}" for k, t in out.items()][:10]
def layer_code(a, i):
    c = fence(a, "js") or fence(a, "javascript")
    if "LAYER(" not in c: return "", ["the answer has no ```js block with a LAYER(...) call"]
    ids = re.findall(r"LAYER\(\s*[\"'`]([\w-]+)", c); return c, [f"LAYER is called with '{x}'; your id is '{i}'" for x in ids if x != i][:1]
def tried(S, i, code, plan):
    """the code on the stage with those it comes after -> (faults, stills, places)"""
    os.makedirs(os.path.join(S["d"], "layers"), exist_ok=True); safe.write_text(os.path.join(S["d"], "layers", f"{i}.js"), code); page = stage(S, [i, *(S["of"][i].get("after") or [])], f"try {i}")
    try: F, said, M = seen(S, page, times(plan), f"try {i}", grid(plan))
    except B.No as e: return [f"the page broke: {str(e)[:700]}"], {}, {}
    other = {x["layer"] for L in M.values() for x in L}; return [f"the page said: {x[:500]}" for x in said][:6] + faults_of(M, i, starts=[float(m['from']) for m in moments(plan)[1:]]), F, M
def agent(job, maker):
    S = setup(job); i = job.agent["id"]; plan = next(job.read(x)["text"] for x in job.used if (job.read(x).get("data") or {}).get("plan")); g = job.gives[0]
    if not wanted(S, plan, i): f = os.path.join(S["d"], "layers", f"{i}.js"); os.path.isfile(f) and os.remove(f); return {g: content("Not needed in this film.", [], {"layer": i, "not_needed": True}), "said": "not needed"}
    log = make(job, maker, S, i, plan); return {g: content("WHERE MY THINGS STAND (measured by code)\n" + log, [], {"layer": i}), "said": "The layer stands"}
def brief(job, S, i, plan):
    A = [x for x in (S["of"][i].get("after") or []) if os.path.isfile(os.path.join(S["d"], "layers", f"{x}.log"))]; f = os.path.join(S["d"], "answers.md"); a = next(((job.read(x).get("data") or {}).get("answers") for x in job.used if "answers" in (job.read(x).get("data") or {})), None)
    return [order_of(S, plan, i)] + ["THE ORCHESTRATOR ANSWERED BEFORE YOU BEGAN (this counts above the plan)\n" + "\n".join(f"- {x}" for k in (i, "all") for x in ((a or {}).get(k) or []))] * bool(a and (a.get(i) or a.get("all"))) + ["THE WORDS, each with the second it begins\n" + words(S["d"])] + [f"WHAT {x} HAS PUT THERE ALREADY (measured)\n" + text_of(os.path.join(S["d"], "layers", f"{x}.log")) for x in A]
def shared(S): return "\n\n".join(["You are one of several agents who make a short piece of video together; which one stands in the message.", "THE KIT\n" + S["kit"], "THE STYLE OF THE FILM\n" + S["style"], "THE MATERIAL\n" + W.told_material()])      # word for word the same for every agent, so it is paid once and read again for a tenth or less
def own(S, i): return [text_of(os.path.join(KIND, "agent.md")).replace("{ID}", i).replace("{WORK}", S["of"][i]["work"]), "YOUR SKILL\n" + skill(S, i)]
def system(S, i): a = own(S, i); return shared(S) if S.get("cache") else "\n\n".join([*a, "THE STYLE OF THE FILM\n" + S["style"], "THE KIT\n" + S["kit"], "THE MATERIAL\n" + W.told_material()])
def make(job, maker, S, i, plan, problems=None):
    """one Sonnet, one layer -> its change log. problems: what the reviewer saw; then only those are mended"""
    d = S["d"]; f = os.path.join(d, "layers", f"{i}.js"); text = (own(S, i) if S.get("cache") else []) + brief(job, S, i, plan); pics = [sheet(d, w=300)]; form = "Answer with one ```js block (your whole layer file) and after it one ```json block {" + WHY + "}."
    if problems: F, _, _ = seen(S, stage(S), sorted({round(float(p["at"]), 2) for p in problems if isinstance(p.get("at"), (int, float))})[:6] or times(plan)[:4], f"mend {i}"); pics = [B.jpg(d, B.board([[(q, f"{t:.1f} s") for t, q in list(F.items())[k:k + 3]] for k in range(0, len(F), 3)], 3, 620), "mend")]; text += ["YOUR FILE AS IT IS\n```js\n" + text_of(f) + "\n```", "SOMEBODY WHO SAW THE WHOLE FILM IN STILLS SENDS THIS BACK\n" + "\n".join(f"- at {p.get('at')} s: {p.get('seen')} Wanted: {p.get('wanted')}" for p in problems), "THE PICTURE shows those seconds of the whole film as they are now.\n\nYOUR JOB NOW: mend exactly this and leave everything else as it stands. " + form]
    else: text.append("THE PICTURE is the reference, one still a second: the level, not a pattern to copy.\n\nYOUR JOB NOW: write your layer for the whole film. " + form)
    if S.get("strips") and (N := named_clips(S, plan, i)): pics = [*pics, *strips(d, N)]; text[-1] += STRIPS
    w = maker.plain(job, "sonnet", system(S, i), i, "mend" if problems else "first", "medium", **({"cache": True} if S.get("cache") else {})); best = None
    try:
        a = maker.talk(job, w, "\n\n".join(text), pics); looked = False
        for k in range(4):
            c, bad = layer_code(a, i); F, M = {}, {}
            if not bad: bad, F, M = tried(S, i, c, plan)
            record.check(job.run.name, i, "sonnet", f"try {k + 1}", bad)
            if c and (best is None or len(bad) <= len(best[1])): best = (c, bad, M); why(job, i, (obj(fence(a, "json") or "{}") or {}).get("decisions"), "sonnet")
            if k == 3 or not bad and (looked or problems or S.get("look") == "none"): break
            tail = " Answer with the whole ```js block again" + (" and the ```json block." if not looked else ".")
            if bad: a = maker.talk(job, w, "Code ran your layer together with those you come after and found:\n- " + "\n- ".join(bad) + "\n\nMend it." + tail, [])
            else: looked = True; a = maker.talk(job, w, "It runs. These are stills of it with those you come after (not all layers are there yet). Compare with your order and with the reference: is it what was ordered, does it look like that level? If it is right as it stands, answer only: KEEP. Else mend it." + tail, [B.jpg(d, B.board([[(q, f"{t:.1f} s") for t, q in list(F.items())[k_:k_ + 3]] for k_ in range(0, len(F), 3)], 3, 620), f"own {i}")])
            if looked and re.fullmatch(r"\W*KEEP\W*", a.strip()): break
    finally: w.close()
    if not best: raise Broke(f"{i} wrote no layer that runs")
    c, bad, M = best; bad2, F, M = tried(S, i, c, plan); log = log_of(M, i); safe.write_text(os.path.join(d, "layers", f"{i}.log"), log or "nothing with a name"); return log

# ---------- together ----------
def stills_of(S, plan, per=(.2, .55, .9)):
    T = times(plan, per=per); F, said, M = seen(S, stage(S), T, "all", [round(k * .4 + .2, 2) for k in range(62)]); R = B.ref_pictures(S["d"], [min(746, round(t * 30)) for t in T]); rows = []
    for k in range(0, len(T), 3): rows += [[(R[min(746, round(t * 30))], f"reference {t:.1f} s") for t in T[k:k + 3]], [(F[t], f"ours {t:.1f} s") for t in T[k:k + 3]]]
    ims = [B.board(rows[k:k + 4], 3, 620) for k in range(0, len(rows), 4)]; bad = [f"the page said: {x[:400]}" for x in said] + list(dict.fromkeys(x for i in S["of"] for x in faults_of(M, i, starts=[float(m['from']) for m in moments(plan)[1:]]))); return ims, bad, M
def join(job, maker):
    S = setup(job); plan = text_of(os.path.join(S["d"], "plan.md")); ims, bad, M = stills_of(S, plan); q = os.path.join(S["d"], "sheets"); os.makedirs(q, exist_ok=True); L = []
    for k, im in enumerate(ims, 1): f = os.path.join(q, f"together {k}.jpg"); im.save(f, quality=88); L.append(f)
    record.check(job.run.name, "join", "", "all layers together", bad); return {job.gives[0]: content("What code found with all layers together:\n" + ("\n".join("- " + b for b in bad) or "- nothing"), L, {"stills": True}), "said": f"{len(bad)} faults seen by code"}
def compared(mender, job, maker, S, i, plan, L):
    """mends, then somebody who knows neither version sees both beside the reference: what became worse is taken back (28 December 2026: a crowd "with two separate legs" had become a row of door signs, and nobody saw that the first one was better)"""
    d = S["d"]; keep = [os.path.join(d, "layers", f"{i}{e}") for e in (".js", ".log")] + [os.path.join(d, "layers", i, x) for x in (os.listdir(os.path.join(d, "layers", i)) if os.path.isdir(os.path.join(d, "layers", i)) else [])]; old = {f: text_of(f) for f in keep if os.path.isfile(f)}; T = sorted({round(float(p["at"]), 2) for p in L if isinstance(p.get("at"), (int, float))})[:4] or times(plan)[:2]
    was = {k: _pic(v) for k, v in seen(S, stage(S), T, f"was {i}", [])[0].items()}; t0 = time.time(); mender(job, maker, S, i, plan, L)
    if all(text_of(f) == t for f, t in old.items()): return
    now = seen(S, stage(S), T, f"now {i}", [])[0]; R = B.ref_pictures(d, [min(746, round(t * 30)) for t in T]); im = B.board([[(R[min(746, round(t * 30))], f"{t:.1f} s: reference"), (was[t], "X"), (now[t], "Y")] for t in T], 3, 620); w = maker.plain(job, "sonnet", "You compare two versions of the same seconds of a video, X and Y, beside the reference whose level is wanted. You judge as a viewer who sees them for the first time.", "compare", i, "low")
    try: a = maker.talk(job, w, "The words at these seconds belong to this film:\n" + words(d) + "\n\nWhat was wrong in one of the two:\n" + "\n".join(f"- at {p.get('at')} s: {p.get('seen')}" for p in L) + (meant(job, plan, T, i, t0) if S.get("up") else "") + '\n\nWhich version as a whole stands nearer to the level of the reference, also in what was not complained of? Answer with one ```json block: {"better": "X" | "Y" | "same", "because": "one sentence"}', [B.jpg(d, im, "compare")])
    finally: w.close()
    o = obj(a) or {}; back = o.get("better") == "X"; record.line(job.run.name, {"what": "review", "agent": i, "round": "old or new", "faults": [{"kept": "old" if back else "new", **o}]})
    if back: [safe.write_text(f, t) for f, t in old.items()]
def meant(job, plan, T, i, t0):
    """what the plan wants to be seen at these seconds, and what the one who mended was not sure of: he writes his doubt down, and somebody has to read it"""
    L = [f"- {m.get('from')} to {m.get('to')} s: {m.get('shows') or m.get('what') or ''}" for m in moments(plan) if any(float(m["from"]) <= t <= float(m["to"]) for t in T)]; D = [x for x in record.read(job.run.name) if x.get("t", 0) >= t0 - .2 and x["what"] == "why" and x.get("agent") == i and str(x.get("assumed") or "nothing").strip(" .").lower() != "nothing"]
    return "\n\nWhat the plan wants to be seen there (a version that shows another place or thing than this is the worse one, however rich it looks):\n" + "\n".join(L) + ("\n\nWhat the one who mended was not sure of:\n" + "\n".join(f"- {x['chose']}: {x['assumed']}" for x in D) if D else "")
def _pic(f):
    from PIL import Image
    with Image.open(f) as p: return p.convert("RGB")
def eye(job, maker):
    """looks, names faults, has them mended, looks again; at most two rounds"""
    S = setup(job); d = S["d"]; plan = text_of(os.path.join(d, "plan.md")); I = [i for i in S["of"] if os.path.isfile(os.path.join(d, "layers", f"{i}.js"))]; told = []; mender = make
    if S["way"].startswith("team"): import piece_crew; mender = piece_crew.mend
    for r in range(1, 3):
        ims, bad, M = stills_of(S, plan); w = maker.plain(job, "sonnet", text_of(os.path.join(KIND, "eye up.md" if S.get("up") else "eye.md")), "eye", f"round {r}", "medium")
        try: a = maker.talk(job, w, "\n\n".join(["THE PLAN\n" + re.sub(r'"decisions"\s*:\s*\[.*?\]\s*(,|(?=\}))', "", plan, flags=re.S), "THE AGENTS WHOSE LAYERS YOU SEE\n" + "\n".join(f"- {i}: {S['of'][i]['work']}" for i in I), "THE WORDS\n" + words(d), "WHAT CODE FOUND\n" + ("\n".join("- " + b for b in bad) or "- nothing")] + ["SENT BACK BEFORE, and worked on since\n" + "\n".join(told)] * bool(told) + ["SEEN BY THE REVIEWERS OF SINGLE LAYERS IN SOMEBODY ELSE'S LAYER, and not worked on yet (look whether it is still there, and whose it is)\n" + json.dumps(safe.read_json(os.path.join(d, "elsewhere.json"), []), ensure_ascii=False, indent=1)] * (r == 1 and os.path.isfile(os.path.join(d, "elsewhere.json"))) + ["YOUR JOB NOW: look at the stills (always the reference above, ours below) and answer in the form."]), [B.jpg(d, im, "eye") for im in ims])
        finally: w.close()
        o = obj(a) or {}; L = [p for p in o.get("faults") or [] if isinstance(p, dict) and p.get("agent") in I and p.get("weight") != "small"]; record.line(job.run.name, {"what": "review", "round": r, "faults": o.get("faults"), "good": o.get("good"), "nearer": o.get("nearer")}); safe.write_text(os.path.join(d, f"review {r}.json"), a)
        for k, im in enumerate(ims, 1): im.save(os.path.join(d, "sheets", f"round {r} {k}.jpg"), quality=88)
        if not L: break
        told += [f"- round {r}, {p['agent']}, at {p.get('at')} s: {p.get('seen')}" for p in L]
        for i in [i for i in S["of"] if any(p["agent"] == i for p in L)]: job.tell(f"{i} mends"); (compared if S.get("compare") else mender)(*(([mender] if S.get("compare") else []) + [job, maker, S, i, plan, [p for p in L if p["agent"] == i]]))      # one after the other, lowest layer first: the next one sees what changed
    stage(S); return {job.gives[0]: content("\n".join(told) or "Nothing was sent back.", [], {"home": d}), "said": f"{len(told)} faults sent back"}
