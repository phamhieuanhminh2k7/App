# HOW SHALL THE FINAL REVIEWER LOOK? Known faults are put into a finished video, then the reviewer looks at it in four ways, many times each, through the app's engine.
#   python "research/inside the app/user/variants/eyes.py" <video folder> <times> [ways]      "sum" prints the table
# Ways:  watchers  Opus names moments, Haiku watchers look at them picture by picture, Opus judges with their answers (as built)
#        sheet     Opus sees only two pictures a second
#        dense     Opus names moments and looks at their strips itself, no watchers
#        everything  Haiku watchers look at every second of the video with one fixed question, Opus judges with their answers
# The faults (pictures from-to) are known, so code can count which ones a verdict names.
import copy, json, os, re, shutil, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")); BOX = os.path.join(APP, "cache", "inside the app", "variants"); OUT = os.path.join(HERE, "eyes results.jsonl"); sys.stdout.reconfigure(encoding="utf-8")
os.environ.update(APP_NOTE=os.path.join(BOX, "app.json"), LEARN_WAIT="999999"); os.environ.pop("FLOW_STAND_IN", None); sys.path.insert(0, os.path.join(APP, "engine")); WAYS = ("sheet", "watchers", "dense", "everything")
def table():
    import statistics as S
    R = [json.loads(l) for l in open(OUT, encoding="utf-8")]; F = list(next(r for r in R if not r.get("error"))["found"]); print("| Way | Runs | Planted faults found, of " + str(len(F)) + " | " + " | ".join(F) + " | Other faults named | Credits | Seconds |\n|" + "---|" * (len(F) + 6))
    for w in WAYS:
        L = [r for r in R if r["way"] == w and not r.get("error")]
        if L: print(f"| {w} | {len(L)} | {S.mean(sum(r['found'].values()) for r in L):.1f} | " + " | ".join(f"{sum(r['found'][f] for r in L)} of {len(L)}" for f in F) + f" | {S.mean(r['others'] for r in L):.1f} | {S.mean(r['credits'] for r in L):.0f} | {S.mean(r['seconds'] for r in L):.0f} |")
    E = [r for r in R if r.get("error")]; E and print(len(E), "runs broke:", {(r["way"], r["error"][:120]) for r in E})
if sys.argv[1] == "sum": table(); sys.exit()
import numpy as np
from PIL import Image
import flow, flow_skill as FS, flow_work, flow_tools as T, flow_tools_mc as M, flow_tools_short as S, crew, safe
flow_work.ROOM = threading.Semaphore(8); src, times = os.path.abspath(sys.argv[1]), int(sys.argv[2]); ways = sys.argv[3].split(",") if len(sys.argv) > 3 else WAYS
D = json.load(open(os.path.join(src, "flow.json"), encoding="utf-8")); real = json.load(open(os.path.join(os.path.dirname(os.path.dirname(src)), "skills", D["skill"] + ".flow"), encoding="utf-8")); guard = threading.Lock(); HOLD = {}
class Host:
    address = key = ""; program = staticmethod(__import__("chat").program)
    def show(self, run): return None
    def worker(self, who, a, heard): return crew.Worker(who, a, ("", ""), Host.program(), heard)
class R0:                                                                      # the finished video, read only
    skill = real; R = D["run"]["resources"]
    def load(x): return json.load(open(os.path.join(src, "flow", x, f"v{D['run']['resources'][x]['v']}.json"), encoding="utf-8"))
def plant(to):
    """the faults, painted anew from the raw pictures -> {name: (from, to)}"""
    t = R0.load("seconds")["text"]; Wd = [(w, int(n)) for w, n in M.WORD.findall(t)]; whole = int(re.search(r"(\d+) pictures", t)[1]); K = S.look(R0); fr = (R0.load("film")["data"])["frames"]; Q, _ = S.subs_of(R0.load("subs")["text"], Wd, whole); X = [x for x in S.rows_json(R0.load("effects")["text"])[0] if x.get("do") in S.FX]; L = S.read_log(R0.load("anim_log")["text"]); small = os.path.join(to, "flow", "mc", "final"); P = {}
    raw = lambda f: np.asarray(Image.open(os.path.join(fr, f"f{f:05d}.png")).convert("RGB")); put = lambda f, im: Image.fromarray(im).resize((360, 640), Image.BILINEAR).save(os.path.join(small, f"f{f:05d}.jpg"), quality=84); near = lambda f: [q for q in L if q["a"] <= f <= q["b"]]
    n = len(Q); a = Q[n // 5]; wrong = {**a, "text": a["text"][0] + a["text"][2:] if len(a["text"]) > 4 else a["text"] + "x"}; w2 = next(q for q in Q[n // 5:] if len(re.sub(r"\W", "", q["text"])) >= 6); wrong = {**w2, "text": w2["text"][:3] + w2["text"][4:], "stress": ""}
    for f in range(w2["a"], w2["b"] + 1): put(f, S.painted(raw(f), f, X, [wrong], near(f), K))
    P["a letter missing in a subtitle"] = (w2["a"], w2["b"])
    g = next(q for q in Q[n // 2:] if q["b"] - q["a"] >= 12); [put(f, S.painted(raw(f), f, X, [], near(f), K)) for f in range(g["a"], g["b"] + 1)]; P["a subtitle missing"] = (g["a"], g["b"])
    lab = next(q for q in L if q["name"].startswith("label") and q["b"] - q["a"] >= 20 and q["a"] > whole * .25 and not (g["a"] - 40 < q["a"] < g["b"] + 40)); b = lab["box"]; cap = {"do": "caption", "words": "WOW", "from": lab["a"], "to": lab["b"], "x": (b[0] + b[2]) / 2, "y": (b[1] + b[3]) / 2, "size": 12, "colour": "red"}
    for f in range(lab["a"], lab["b"] + 1): put(f, S.painted(raw(f), f, X + [cap], Q, near(f), K))
    P["big letters on a label"] = (lab["a"], lab["b"])
    k = int(whole * .72); k += next(d for d in range(40) if (k + d - 8) % 15 == 3); [Image.new("RGB", (360, 640)).save(os.path.join(small, f"f{f:05d}.jpg")) for f in range(k, k + 7)]; P["seven black pictures"] = (k, k + 6)
    z = int(whole * .86); [shutil.copyfile(os.path.join(small, f"f{z:05d}.jpg"), os.path.join(small, f"f{f:05d}.jpg")) for f in range(z + 1, z + 45)]; P["the picture stands still for 1.5 s"] = (z, z + 44); return P, whole
def one(way, k):
    n = f"{way} {k}"; to = os.path.join(BOX, "eyes", n); shutil.rmtree(to, ignore_errors=True); shutil.copytree(os.path.join(src, "flow"), os.path.join(to, "flow"), ignore=shutil.ignore_patterns("asked", "stills", "places", "moments", "cut", "silent*")); shutil.copyfile(os.path.join(src, "project.json"), os.path.join(to, "project.json")); P, whole = plant(to); d = os.path.join(to, "flow", "mc")
    A = [copy.deepcopy(a) for a in real["agents"] if a["id"] in ("reviewer", "strips", "watchers")]; rv = A[0]; everyone = {a["id"]: a["name"] for a in real["agents"]}
    skill = f"e {n}"; f = FS.path(skill); os.path.isfile(f) and os.remove(f); stay = [copy.deepcopy(a) for a in real["agents"] if a["id"] not in ("reviewer", "strips", "watchers")]
    if way == "dense": rv["sees"] = ["sheet", "moments"]; rv["steps"][1]["reads"] = [x for x in rv["steps"][1]["reads"] if x != "seen"] + ["moments"]; rv["reads"] = list(dict.fromkeys(x for s in rv["steps"] for x in s["reads"]))
    if way == "sheet": rv["steps"][1]["reads"] = [x for x in rv["steps"][1]["reads"] if x != "seen"]; rv["steps"] = [{**rv["steps"][1]}]; rv["reads"] = rv["steps"][0]["reads"]
    if way == "everything": rv["steps"] = [{**rv["steps"][1]}]; rv["reads"] = rv["steps"][0]["reads"]
    if way in ("sheet",): A = [rv]
    RS = [r for r in copy.deepcopy(real["resources"])]; FS.new(skill, {"resources": RS, "agents": stay + A}); FS.apply(skill, None, [{"op": "shape", "to": "upright"}]); st = json.loads(json.dumps(D)); st.update(skill=skill, branch="main", testing=[skill, "x"]); st["run"].update(requests=[], hold=None, notes=[], questions=[], sent={}, went_back=[]); safe.write_json(os.path.join(to, "flow.json"), st); m = flow_work.Maker(Host()); r = flow.FlowRun(to, m, name="variants/" + n); m.may = None
    sheets = []; small = os.path.join(d, "final"); SH = M.shots_of(R0.load("plan")["text"]); at = lambda q: next((s["n"] for s in SH if s["first"] <= q <= s["last"]), 0); L = list(range(8, whole + 1, 15))
    for q in range(0, len(L), 24): png = os.path.join(d, f"sheet {q // 24 + 1}.png"); sheets.append(png); S.sheet([(os.path.join(small, f"f{p:05d}.jpg"), f"{p}  S{at(p)}") for p in L[q:q + 24]], 8, 190, png)
    r.store("sheet", {**R0.load("sheet"), "files": [s.replace("\\", "/") for s in sheets]}); t0, res = time.time(), {"way": way, "k": k}; issues = []
    if way == "everything": r.store("look_orders", flow.content("\n".join(f"## Moment {i + 1} | {a}-{min(whole, a + 47)} | What is wrong in these pictures: a word misspelled, missing or covered, a black or repeated picture, a thing that jumps or stands inside another? Or nothing?" for i, a in enumerate(range(1, whole - 6, 48)))))
    seq = {"sheet": [("reviewer", 0)], "everything": [("strips", 0), ("watchers", 0), ("reviewer", 0)], "watchers": [("reviewer", 0), ("strips", 0), ("watchers", 0), ("reviewer", 1)], "dense": [("reviewer", 0), ("strips", 0), ("reviewer", 1)]}[way]
    try:
        for x in r.S.values(): x["credits"] = 0
        for aid, step in seq:
            a = r.A[aid]; key = f"{aid}.{step}"; used = {x: r.R[x]["v"] for x in r.needs(key)}; j = flow.Job(r, a, step, "", used, {}, 1); j.asks_left = j.questions_left = 0; s = r.S[key]; s.update(state="working", job=j.id, t0=None, credits=0); r.jobs[key] = j; j.sent = False
            with safe.working_for(j): out = m(j)
            r.jobs.pop(key, None); s["state"] = "done"; [r.store(g, out[g]) for g in j.gives if out.get(g)]
            for g in j.gives: r.R[g]["state"] = "ready"
            issues = out.get("issues") or issues
        names = [f"{x.get('at') or ''} {x['problem']} {x.get('fix', '')}" for x in issues]; found = {}; used_ = set()
        for f_, (a, b) in P.items():
            hit = [i for i, t in enumerate(names) if any(a - 8 <= int(q) <= b + 8 for q in re.findall(r"(?<![\d.,])(\d{2,4})(?![\d,]*\s*(?:t\b|tonnes|%))", t)) or any(a / 30 - .4 <= float(q) <= b / 30 + .4 for q in re.findall(r"^(\d+(?:\.\d+)?) ", t))]; found[f_] = bool(hit); used_ |= set(hit)
        res.update(found=found, others=len(names) - len(used_), issues=names, planted=P, verdict=(r.load_content("verdict", r.R["verdict"]["v"]) or {}).get("text", "")[:400], credits=round(sum(x["credits"] for x in r.S.values())), seconds=round(time.time() - t0))
    except Exception as e: import traceback; res["error"] = f"{type(e).__name__}: {e} {traceback.format_exc()[-300:]}"
    m.shut()
    with guard, open(OUT, "a", encoding="utf-8") as h: h.write(json.dumps(res) + "\n")
    print(json.dumps(res)[:1500], flush=True); shutil.rmtree(to, ignore_errors=True)
J = iter([(w, k) for k in range(times) for w in ways]); lock = threading.Lock()
def hand():
    while True:
        with lock: j = next(J, None)
        if not j: return
        one(*j)
TH = [threading.Thread(target=hand) for _ in range(4)]; [t.start() for t in TH]; [t.join() for t in TH]; table()
