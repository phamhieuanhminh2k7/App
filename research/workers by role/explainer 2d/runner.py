# The runs of this test. From the app's folder:  python "research/workers by role/explainer 2d/runner.py" make NAME:SET[:MANAGER] ...   |  fix NAME ...
import os, sys, json, re, time, shutil, subprocess, threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "tools"); from role_run import call
H = os.path.relpath(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
rd = lambda f: open(f, encoding="utf-8").read()
def wr(f, s):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "w", encoding="utf-8", newline="\n") as h: h.write(s)
ORDER, CARD = rd(f"{H}/ORDER.md"), rd(f"{H}/CARD short.md")
TIMES = rd(f"{H}/times.json")
GATE = threading.Semaphore(8)

def ask(R, role, model, prompt, out, system=None, effort=None):
    with GATE: r = call(R, role, model, prompt, out, system=system, cache=True, effort=effort, timeout=600)
    if not r["ok"]: print(R, role, "FAILED", r["error"], flush=True)
    return r["text"]
def code_of(text):
    m = re.findall(r"```[a-zA-Z]*\n(.*?)```", text, re.S)
    return ("\n".join(m) if m else text).strip() + "\n"
def jsonin(text):
    m = re.search(r"\{.*\}", text, re.S)
    try: return json.loads(m.group(0))
    except Exception: return None
def check(video):
    out = video[:-3] + ".check.json"
    p = subprocess.run(["node", f"{H}/check.mjs", video, "--json", out], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    if p.returncode or not os.path.exists(out): return {"n": 99, "faults": [{"type": "RUN", "id": "code", "msg": "the check itself failed: " + p.stderr[-300:]}], "summary": ""}
    return json.loads(rd(out))
def syntax(code):
    p = subprocess.run(["node", "-e", "const vm=require('vm');let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{try{new vm.Script('(()=>{'+s+'\\n})')}catch(e){console.log(e.message);}})"], input=code, capture_output=True, text=True, encoding="utf-8")
    return p.stdout.strip()

# ---------------- the role sets: the organisation under test ----------------
JOB_END = " Answer with ONLY the JavaScript of your file, no words before or after. It must define `function draw(g, t) {...}` that draws only your parts for second t (and may define `function drawTop(g, t)` for things that must lie over everybody, such as labels). Do not call scene(). Parts are drawn in named groups as the order says."
def R_(name, ids, job, reads=(), draws=True): return {"name": name, "ids": ids, "job": job, "reads": list(reads), "draws": draws}
STATE_API = ("You own no drawing: you own WHAT HAPPENS WHEN. Define these functions on S, each of second t, smooth and following the narrator's seconds: "
             "S.tankK(t) how full the tank is 0..1; S.bowlK(t) how full the bowl is 0..1; S.pipeK(t) how full the pipe is 0..1; S.flapUp(t) 0 closed..1 fully up; S.handleTurn(t) 0 rest..1 pushed; S.tapOpen(t) 0..1; "
             "S.floatY(t) the y of the middle of the float ball: it must be the y of the tank water's surface computed from S.tankK(t) and S.geo exactly as level() computes it. Answer with ONLY JavaScript; no draw function, no words.")
SETS = {
 # C: by parts of the picture, few big roles; one role owns time and is read by the others
 "parts": {"layers": ["room", "water", "mechanism", "actor"], "stages": [["state"], ["room", "water", "mechanism", "actor"]], "roles": [
   R_("state", [], STATE_API, draws=False),
   R_("room", ["tank", "bowl", "pipe"], "The place: the ground, the tank, the bowl and the bent pipe, empty (no water), and all labels (in drawTop). Draw tank as an open box outline with a floor, the bowl and pipe as outlines water can stand in." + JOB_END),
   R_("water", ["tankwater", "bowlwater", "pipewater", "tapflow"], "All water and only water: the water in the tank, the bowl, the pipe and the stream from the tap, each following the state functions." + JOB_END, reads=["state"]),
   R_("mechanism", ["handle", "chain", "flap", "float", "tap"], "The moving parts: handle, chain, flap, float and tap (the metal tap and the float's arm, not the water), each following the state functions; chain ends exactly on the handle's arm and on the flap." + JOB_END, reads=["state"]),
   R_("actor", ["person"], "The one person: stands beside the toilet and pushes the handle with a hand in line 2, reacts to the flush." + JOB_END, reads=["state"])]},
 # D: by kind of knowledge, one after the other; each reads the files before it
 "pipeline": {"layers": ["motion"], "stages": [["places"], ["clock"], ["drawings"], ["motion"]], "roles": [
   R_("places", [], "You know only WHERE things are. Define on S.pts every point, size and path of every part (handle pivot and tip, chain ends, flap closed and open, float, tap, pipe centre line, water polygons for tank, bowl and pipe, where the person stands). Check by arithmetic that touching parts touch. Answer with ONLY JavaScript.", draws=False),
   R_("clock", [], "You know only WHEN things happen. " + STATE_API, reads=["places"], draws=False),
   R_("drawings", [], "You know only HOW things LOOK. Define on S.art one function per part, S.art.tank(g), S.art.flap(g, up), S.art.water(g, points, k), S.art.person(g, t) and so on, each drawing its part inside its named group, using S.pts. Same colour every time. No draw function, no scene(). Answer with ONLY JavaScript.", reads=["places", "clock"], draws=False),
   R_("motion", ["tank","tankwater","bowl","bowlwater","pipe","pipewater","handle","chain","flap","float","tap","tapflow","person"], "You know only MOVEMENT: put it together. Call the S.art functions in the right order with the state functions for second t, add labels." + JOB_END, reads=["places", "clock", "drawings"])]},
 # E: many small roles that read only the shared sheet; the sheet carries the time functions
 "many": {"layers": ["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"], "stages": [["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"]], "roles": [
   R_("shell", ["tank", "bowl", "pipe"], "Only the empty shells: ground, tank walls and floor, bowl, bent pipe. No water." + JOB_END),
   R_("tankwater", ["tankwater"], "Only the water in the tank." + JOB_END),
   R_("bowlwater", ["bowlwater"], "Only the water in the bowl." + JOB_END),
   R_("pipewater", ["pipewater"], "Only the water in the bent pipe, climbing over its top." + JOB_END),
   R_("float", ["float", "tap", "tapflow"], "Only the float with its arm, the tap, and the water stream out of the tap." + JOB_END),
   R_("flap", ["flap"], "Only the rubber flap on the tank floor." + JOB_END),
   R_("chain", ["handle", "chain"], "Only the handle and the chain down to the flap." + JOB_END),
   R_("person", ["person"], "Only the person, who pushes the handle with a hand in line 2 and reacts." + JOB_END),
   R_("labels", [], "Only labels: at most 6, 1 to 3 words, each on its sentence, never on another label or on a part's face. Use drawTop." + JOB_END)]},
}
WORKER = "You are one worker in a team that makes one video together. You have no tools. Do exactly your job and only your job; other workers do the rest. Use exactly the numbers and names of the shared sheet. Never invent another size, colour or second for something the sheet fixes."

def sheet_request(S):
    roles = "\n".join(f"- {r['name']} (draws: {', '.join(r['ids']) or 'nothing'}): {r['job'].split(' Answer with')[0]}" for r in S["roles"])
    need = ("The sheet must ALSO define the time functions every role uses: " + STATE_API.split("Define these functions on S,")[1].split("Answer with")[0]) if S is SETS["many"] else "Do NOT define what happens when; a role does that."
    return (f"You are the manager. You write no drawing. Write the SHARED SHEET that all these roles read, so that their files fit together:\n{roles}\n\nTHE ORDER:\n{ORDER}\nTHE CARD OF THE DRAWING KIT (for sizes and names):\n{CARD}\n"
            "The sheet is plain JavaScript that only assigns to the object S (already there): S.geo (tank {x0,y0,x1,y1}, bowl points, pipe centre line points and width, handle pivot and arm end, chain ends, flap, float x and radius, tap position, person x, ground y; everything above y 1370 and inside x 40..1040), S.col (every colour, one blue for all water). "
            f"{need} Short comments only where a role could misread. No more than 70 lines. Answer with ONLY the JavaScript.")

def join(R, S, files, sheet, name="video.js"):
    """code joins: the sheet, then each role file in a room of its own, then one scene that calls every layer"""
    out = ["globalThis.ROLE_ERRORS = {};", "const S = {};", "const __d = {}, __top = {};", f"try {{\n{sheet}\n}} catch (e) {{ ROLE_ERRORS.sheet = e.message; }}"]
    bad = {}
    for stage in S["stages"]:
        for n in stage:
            code = files.get(n, "")
            e = syntax(code)
            if e: bad[n] = e; out.append(f"ROLE_ERRORS[{json.dumps(n)}] = {json.dumps('does not parse: ' + e)};"); continue
            out.append(f"try {{ (() => {{\n{code}\nif (typeof draw === 'function') __d[{json.dumps(n)}] = draw; if (typeof drawTop === 'function') __top[{json.dumps(n)}] = drawTop;\n}})(); }} catch (e) {{ ROLE_ERRORS[{json.dumps(n)}] = e.message; }}")
    out.append(f"scene(0, 20, (g, t) => {{ for (const [set, list] of [[__d, {json.dumps(S['layers'])}], [__top, {json.dumps(S['layers'])}]]) for (const n of list) if (set[n]) {{ g.c.save(); try {{ set[n](g, t); }} catch (e) {{ ROLE_ERRORS[n] = e.message; }} finally {{ g.c.restore(); }} }} }});")
    wr(f"{R}/{name}", "\n".join(out) + "\n"); return f"{R}/{name}"

def blocks(R, S, files, r):
    return "".join(f"\n\n// ===== the file of the role \"{n}\" (read it; do not repeat it) =====\n{files.get(n, '// missing')}" for n in r["reads"])
def system_of(sheet):
    return f"{WORKER}\n\n{ORDER}\n{CARD}\n# THE SHARED SHEET (already run before your file; S is there)\n```js\n{sheet}```\n"

def owners(S, fault):
    if fault["id"].startswith("role:"): n = fault["id"][5:]; return [n] if any(r["name"] == n for r in S["roles"]) else []
    i = fault["id"]
    own = [r["name"] for r in S["roles"] if i in r["ids"]]
    if not own and any(r["name"] == "labels" for r in S["roles"]): own = ["labels"]
    if not own: own = [r["name"] for r in S["roles"] if "tank" in r["ids"] or r["name"] == "motion"][:1]
    return own

def repair(R, S, files, sheet, faults, model, tag):
    by = {}
    for f in faults:
        who = owners(S, f)
        # "the water does not move in its sentence" is a fault of WHEN: it goes to the role that writes the timing, if the drawer calls it
        timing = next((r["name"] for r in S["roles"] if r["name"] in ("state", "clock")), None)
        if timing and f["type"] == "ACT" and f["id"] in NEEDS and re.search(r"S\.(%s)\b" % "|".join(NEEDS[f["id"]]), "".join(files.get(n, "") for n in who)): who = [timing]
        for n in who: by.setdefault(n, []).append(f"{f['type']}: {f['msg']}")
    rm = {r["name"]: r for r in S["roles"]}
    def one(n):
        r = rm[n]
        p = f"YOUR ROLE: {n}. {r['job']}{blocks(R, S, files, r)}\n\n// ===== your file as it is now =====\n{files.get(n,'')}\n\nCode checked the joined video and found these faults in YOUR parts:\n- " + "\n- ".join(by[n][:8]) + "\n\nAnswer with ONLY your whole corrected file."
        t = ask(R, f"{tag}:{n}", model, p, f"{R}/raw/{tag}-{n}.txt", system=system_of(sheet))
        if t: files[n] = code_of(t); wr(f"{R}/roles/{n}.js", files[n])
    with ThreadPoolExecutor(8) as pool: list(pool.map(one, by))
    return by

def final_look(R, S, video, res, model):
    faults = "\n".join(f"{f['type']} {f['id']}: {f['msg']}" for f in res["faults"][:15]) or "none"
    names = ", ".join(f"{r['name']} ({', '.join(r['ids']) or 'no drawing'})" for r in S["roles"])
    p = f"You are the manager. You judge only the finished result, from this summary made by code; you do not see pictures.\n\nTHE ORDER:\n{ORDER}\nRoles: {names}\n\n{res['summary']}\n\nFaults code found:\n{faults}\n\nDoes the result meet the order? Answer with ONLY JSON: {{\"ok\": true|false, \"role\": \"name of the ONE role that must change, or empty\", \"change\": \"one sentence with numbers\"}}"
    t = ask(R, "manager:look", model, p, f"{R}/raw/look.txt", effort="low" if model == "sonnet" else None)
    return jsonin(t) or {}

NEEDS = {"tankwater": ["tankK"], "bowlwater": ["bowlK"], "pipewater": ["pipeK"], "tapflow": ["tapOpen"], "flap": ["flapUp"], "handle": ["handleTurn"], "float": ["floatY", "tankK", "surfY"]}
def copied_in(S, sheet, files):
    defs = sheet + "".join(files.values()); out = []
    for r in S["roles"]:
        code = files.get(r["name"], "").replace("'", '"')
        if not r["draws"] or r["name"] == "motion": continue
        for i in r["ids"]:
            names = [n for n in NEEDS.get(i, []) if re.search(r"S\.%s\s*=" % n, defs)]
            if names and f'"{i}"' in code and not any(re.search(r"S\.(%s)\b" % n, code) for n in names): out.append(f"{r['name']}: the part {i} does not use S.{names[0]}")
    return out

def make(name, setname, manager="sonnet", look=True, drift=False):
    R = f"{H}/{name}"; shutil.rmtree(R, ignore_errors=True); os.makedirs(f"{R}/roles"); os.makedirs(f"{R}/raw"); wr(f"{R}/times.json", TIMES)
    t0 = time.time(); info = {"name": name, "set": setname, "manager": manager if setname not in ("sonnet", "haiku") else None}
    if setname in ("sonnet", "haiku"):
        p = f"Make the whole video of this order yourself: one file of JavaScript for the drawing kit, using scene(from, to, (g, t) => ...). Answer with ONLY the JavaScript.\n\n{ORDER}\n{CARD}"
        t = ask(R, "alone", setname, p, f"{R}/raw/alone.txt"); wr(f"{R}/video.js", code_of(t))
        res = check(f"{R}/video.js"); info.update(first=res["n"], final=res["n"], minutes=(time.time() - t0) / 60, roles=1); wr(f"{R}/run.json", json.dumps(info, indent=1)); print(name, res["n"], "faults", flush=True); return
    S = SETS[setname]
    sheet = code_of(ask(R, "manager:sheet", manager, sheet_request(S), f"{R}/raw/sheet.txt", effort="low" if manager == "sonnet" else None)); wr(f"{R}/sheet.js", sheet)
    e = syntax(sheet)
    if e:          # code catches a sheet that does not parse before eight roles are paid to read it
        info["sheet_bad"] = e
        sheet = code_of(ask(R, "manager:sheet-again", manager, sheet_request(S) + f"\nYour last sheet did not parse ({e}). Answer with a complete, shorter file.", f"{R}/raw/sheet2.txt", effort="low" if manager == "sonnet" else None)); wr(f"{R}/sheet.js", sheet)
    files, rm, system = {}, {r["name"]: r for r in S["roles"]}, system_of(sheet)
    def one(n):
        r = rm[n]; p = f"YOUR ROLE: {n}. {r['job']}{blocks(R, S, files, r)}"
        t = ask(R, n, "haiku", p, f"{R}/raw/{n}.txt", system=system); files[n] = code_of(t) if t else ""; wr(f"{R}/roles/{n}.js", files[n])
    first = True
    for stage in S["stages"]:
        todo = list(stage)
        if first: one(todo.pop(0)); first = False          # one role first, so the others read the shared part from the store
        with ThreadPoolExecutor(8) as pool: list(pool.map(one, todo))
    def checked(v):
        r = check(v)
        if drift:
            for line in copied_in(S, sheet, files): r["faults"].append({"type": "COPIED", "id": "role:" + line.split(":")[0], "msg": line + ": call that function of S, do not write your own timing"})
            r["n"] = len(r["faults"])
        return r
    video = join(R, S, files, sheet, "video first.js"); res = checked(video); info["first"] = res["n"]; info["first_types"] = sorted({f"{f['type']}:{f['id']}" for f in res["faults"]})
    for rnd_no in (1, 2):
        if not res["n"]: break
        by = repair(R, S, files, sheet, res["faults"], "haiku", f"repair{rnd_no}")
        if not by: break
        video2 = join(R, S, files, sheet, f"video r{rnd_no}.js"); res = checked(video2); info[f"after{rnd_no}"] = res["n"]; info[f"repaired{rnd_no}"] = list(by); video = video2
    if look:
        v = final_look(R, S, video, res, manager); info["look"] = v
        if v.get("ok") is False and v.get("role") in rm:
            repair(R, S, files, sheet, [{"type": "MANAGER", "id": "role:" + v["role"], "msg": v.get("change", "")}], "haiku", "look-fix")
            video2 = join(R, S, files, sheet, "video look.js"); r2 = check(video2); info["after_look"] = r2["n"]
            if r2["n"] <= res["n"]: res, video = r2, video2
    shutil.copy(video, f"{R}/video.js"); shutil.copy(video[:-3] + ".check.json", f"{R}/video.check.json")
    info.update(final=res["n"], minutes=(time.time() - t0) / 60, roles=len(S["roles"])); wr(f"{R}/run.json", json.dumps(info, indent=1))
    print(name, "faults first", info["first"], "final", res["n"], f"{info['minutes']:.1f} min", flush=True)

NOTE = ("The owner's note: the water in a FULL tank stands too high. A full tank's water top should be HALF-WAY down from the tank's rim to its floor "
        "(the float rides on it, so the float sits lower too). Change only that.")
def low(res, video):
    """did the fix happen? -> the full water's depth below the rim as a share of the tank's height, at second 1"""
    j = subprocess.run(["node", "-e", f"import('./{H}/check.mjs').then(m=>{{const R=m.run('{video}');const I=R.frames[10].ids;const a=I.tankwater&&I.tankwater.box,b=I.tank&&I.tank.box;console.log(a&&b?((a[1]-b[1])/(b[3]-b[1])).toFixed(2):'none')}})"], capture_output=True, text=True, encoding="utf-8")
    return j.stdout.strip()
def fix(name):
    R = f"{H}/{name}"; info = json.loads(rd(f"{R}/run.json")); setname = info["set"]; rows0 = len(open(f"{R}/ledger.jsonl", encoding="utf-8").readlines()); t0 = time.time()
    out = {"low_before": low(None, f"{R}/video.js"), "faults_before": info["final"]}
    if setname in ("sonnet", "haiku"):
        t = ask(R, "fix:alone", setname, f"Here is the JavaScript of a video made from the order below. {NOTE}\nAnswer with ONLY the whole corrected file.\n\n{ORDER}\n{CARD}\n```js\n{rd(f'{R}/video.js')}```", f"{R}/raw/fix.txt")
        wr(f"{R}/video fixed.js", code_of(t)); res = check(f"{R}/video fixed.js"); out.update(roles=["all"])
    else:
        S = SETS[setname]; sheet = rd(f"{R}/sheet.js"); files = {r["name"]: rd(f"{R}/roles/{r['name']}.js") for r in S["roles"]}; rm = {r["name"]: r for r in S["roles"]}; manager = info["manager"]
        listing = "\n".join(f"- {r['name']}: {r['job'].split(' Answer with')[0][:160]}" + (f" (reads {', '.join(r['reads'])})" if r["reads"] else "") for r in S["roles"]) + "\n- sheet: the shared numbers, colours" + (" and time functions" if setname == "many" else "") + " (you rewrite it yourself)"
        defs = {n: sorted(set(re.findall(r"S\.(\w+)\s*=", c))) for n, c in [("sheet", sheet)] + list(files.items())}
        listing += "\n\nRead by code: which file WRITES which value (the one who writes a value is the one who can change it):\n" + "\n".join(f"- {n}: {', '.join(v) or 'nothing'}" for n, v in defs.items())
        t = ask(R, "manager:route", manager, f"{NOTE}\n\nWho must change? The roles:\n{listing}\n\nThe shared sheet:\n{sheet}\nName the FEWEST: the one that DECIDES how full the tank is at each second. Name \"sheet\" only if that number is written in the sheet itself and no role computes it; a role is 30 times cheaper than the sheet. Answer with ONLY JSON: {{\"roles\": [\"name\"]}}", f"{R}/raw/route.txt", effort="low" if manager == "sonnet" else None)
        who = [n for n in (jsonin(t) or {}).get("roles", []) if n in rm or n == "sheet"] or ["sheet"]; out["roles"] = who
        if "sheet" in who:
            t = ask(R, "manager:sheet-fix", manager, f"{NOTE}\nHere is the shared sheet. Answer with ONLY the whole corrected sheet, changing as few lines as possible.\n```js\n{sheet}```", f"{R}/raw/sheet-fix.txt", effort="low" if manager == "sonnet" else None)
            if t: sheet = code_of(t); wr(f"{R}/sheet fixed.js", sheet)
        for n in [n for n in who if n != "sheet"]:
            r = rm[n]; t = ask(R, f"fix:{n}", "haiku", f"YOUR ROLE: {n}. {r['job']}{blocks(R, S, files, r)}\n\n// ===== your file as it is now =====\n{files[n]}\n\n{NOTE}\nAnswer with ONLY your whole corrected file.", f"{R}/raw/fix-{n}.txt", system=system_of(sheet))
            if t: files[n] = code_of(t); wr(f"{R}/roles/{n} fixed.js", files[n])
        video = join(R, S, files, sheet, "video fixed.js"); res = check(video)
        old = {(f["type"], f["id"]) for f in json.loads(rd(f"{R}/video.check.json"))["faults"]}
        new = [f for f in res["faults"] if (f["type"], f["id"]) not in old]; out["new_faults_after_first_step"] = len(new)
        if new:           # code tells which other roles must look again: the owners of what broke
            by = repair(R, S, files, sheet, new, "haiku", "fix-follow"); out["followers"] = list(by)
            video = join(R, S, files, sheet, "video fixed.js"); res = check(video)
    out.update(faults_after=res["n"], low_after=low(None, f"{R}/video fixed.js"), seconds=round(time.time() - t0, 1))
    rows = [json.loads(l) for l in open(f"{R}/ledger.jsonl", encoding="utf-8")][rows0:]
    out.update(dollars=sum(x["dollars"] for x in rows), manager_dollars=sum(x["dollars"] for x in rows if x["role"].startswith("manager")), calls=len(rows))
    wr(f"{R}/fix.json", json.dumps(out, indent=1)); print(name, out, flush=True)

if __name__ == "__main__":
    what, args = sys.argv[1], sys.argv[2:]
    if what == "make":
        def go(a):
            p = a.split(":"); make(p[0], p[1], p[2] if len(p) > 2 else "sonnet", look="nolook" not in p, drift="drift" in p)
        with ThreadPoolExecutor(5) as pool: list(pool.map(go, args))
    elif what == "fix":
        with ThreadPoolExecutor(5) as pool: list(pool.map(fix, args))
