# From the app's folder:  python "research/workers by role/product ad/runner.py" make NAME:SET[:MANAGER[:LOOK]] ...   |  fix NAME ...   |  table
import os, sys, json, re, time, shutil, subprocess, threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "tools"); from role_run import call
H = os.path.relpath(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
rd = lambda f: open(f, encoding="utf-8").read()
def wr(f, s):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "w", encoding="utf-8", newline="\n") as h: h.write(s)
ORDER, CARD = rd(f"{H}/ORDER.md"), rd(f"{H}/CARD.md")
GATE = threading.Semaphore(8)
NOTE = "The pot is too narrow. Make the pot's body 1.25 times as wide as it is now, with the same height, everywhere it appears. Its rim stays as wide as the body asks for, the window stays on the body."

def ask(R, role, model, prompt, out, system=None, effort=None):
    assert len(prompt) + len(system or "") < 150000, "prompt too long"
    old = R.replace(H + "/", H + "/void/") + "/raw/" + os.path.basename(out)
    if os.path.exists(old) and not role.startswith(("fix", "repair", "lookfix", "manager:look", "manager:resheet")):   # first answers paid for before the checker was repaired
        row = next(x for x in map(json.loads, rd(R.replace(H + "/", H + "/void/") + "/ledger.jsonl").splitlines()) if x["role"] == role and x["ok"])
        with open(f"{R}/ledger.jsonl", "a", encoding="utf-8") as h: h.write(json.dumps(dict(row, reused=True)) + "\n")
        wr(out, rd(old)); return rd(old)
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
    if os.path.exists(out): os.remove(out)
    p = subprocess.run(["node", f"{H}/check.js", video, "--json", out], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    if p.returncode or not os.path.exists(out): return {"n": 99, "faults": [{"type": "RUN", "id": "code", "msg": "the check itself failed: " + p.stderr[-300:], "at": 0}], "summary": "", "ratio": None}
    return json.loads(rd(out))
def syntax(code):
    p = subprocess.run(["node", "-e", "const vm=require('vm');let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{try{new vm.Script('(()=>{'+s+'\\n})')}catch(e){console.log(e.message);}})"], input=code, capture_output=True, text=True, encoding="utf-8")
    return p.stdout.strip()

# ---------------- the role sets ----------------
END = " Answer with ONLY the JavaScript of your file, no words before or after. Do not call video()."
DRAW = " Your file defines `function draw(t, g) {...}` that draws ONLY your groups at second t, each inside g.group(\"name\", ...)."
def R_(name, ids, job, reads=()): return {"name": name, "ids": ids, "job": job + END, "reads": list(reads)}
PLAN = "Set S.TL = the timeline: an array of the six moments {name, from, to, move}, following the order's lengths and move rules."
SETS = {
 # C: by what is on screen, few big roles, later ones read the earlier files
 "screen": {"layers": ["stage", "pictures", "words"], "stages": [["plan", "product"], ["words", "pictures", "stage"]], "tl": "plan", "roles": [
   R_("plan", [], "You own only WHEN and HOW things enter. " + PLAN + " Draw nothing."),
   R_("product", [], "You own only the pot's LOOK. Set S.pot = function(g, level) that draws the whole product around 0,0 (= bottom middle of the body) with inner groups body, rim, window, water, plant (NOT the outer group 'product'), level 0..1 the water height; and S.potBox = {w, h} its full size. Draw nothing else."),
   R_("stage", ["bg", "product"], "You own the ground and WHERE the product stands and how big it is at every second: draw group bg, and group product by calling S.pot(g, level) inside g.group(\"product\", ...) and g.at(x, y, s, ...)." + DRAW, reads=["plan", "product"]),
   R_("words", ["headline", "sub", "price", "button"], "You own ALL words: groups headline, sub, price and button (shape and its words), with the entrance move of each moment made by the moment's leading words." + DRAW, reads=["plan", "product"]),
   R_("pictures", ["pic1", "pic2", "pic3"], "You own the three moving pictures: groups pic1 (in p1), pic2 (in p2), pic3 (in p3), flat shapes only, clear without words." + DRAW, reads=["plan", "product"])]},
 # D: by kind of knowledge, one after the other
 "knowledge": {"layers": ["motion"], "stages": [["clock"], ["places"], ["look"], ["motion"]], "tl": "clock", "roles": [
   R_("clock", [], "You know only WHEN. " + PLAN + " Draw nothing."),
   R_("places", [], "You know only WHERE. Set S.box[moment][group] = {x, y, w, h} for every moment and every group on screen then (product, headline, sub, pic, price, button); no two boxes of one moment may overlap, all inside the order's limits. Draw nothing.", reads=["clock"]),
   R_("look", [], "You know only HOW things LOOK. Set S.art = { pot(g, level), picture1(g, k), picture2(g, k), picture3(g, k) }: each draws around 0,0 (pot: bottom middle of the body, with inner groups body, rim, window, water, plant; pictures: their middle; k runs 0..1) and set S.artBox = the sizes of each. Draw nothing else.", reads=["places"]),
   R_("motion", ["bg", "product", "headline", "sub", "pic1", "pic2", "pic3", "price", "button"], "You know only MOVEMENT: put it together with S.TL, S.box and S.art, write the words, make each moment's entrance move." + DRAW, reads=["clock", "places", "look"])]},
 # E: many small roles that read only the shared sheet; the sheet carries the timeline and the boxes
 "many": {"layers": ["pot", "pic1", "pic2", "pic3", "price", "button", "headline", "sub"], "stages": [["pot", "pic1", "pic2", "pic3", "price", "button", "headline", "sub"]], "tl": "sheet", "roles": [
   R_("pot", ["bg", "product"], "Only the ground (group bg) and the product (group product with inner groups body, rim, window, water, plant), in all six moments, in its box of the sheet." + DRAW),
   R_("pic1", ["pic1"], "Only the moving picture of p1: 30 days passing." + DRAW),
   R_("pic2", ["pic2"], "Only the moving picture of p2: the water level being read." + DRAW),
   R_("pic3", ["pic3"], "Only the moving picture of p3: nothing to plug in." + DRAW),
   R_("price", ["price"], "Only the price (group price) in the moments price and end; in price it makes the moment's move." + DRAW),
   R_("button", ["button"], "Only the button with its call to act (group button) in the moment end; it makes the moment's move." + DRAW),
   R_("headline", ["headline"], "Only the headline (group headline) in hook, p1, p2, p3 and end; in hook, p1, p2, p3 it makes the moment's move." + DRAW),
   R_("sub", ["sub"], "Only the short sub lines (group sub)." + DRAW)]},
}
WORKER = "You are one worker in a team that makes one video together. You have no tools. Do exactly your job and only your job; other workers do the rest. Use exactly the numbers and names of the shared sheet. In every file S is one shared object; S.now(t) gives the moment {name, from, to, move, i} at second t from S.TL, and S.ease(t, a, b) goes 0..1 smoothly between the seconds a and b."
PRELUDE = """globalThis.ROLE_ERRORS = {};
const S = { box: {}, col: {} }, __d = {};
S.ease = (t, a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
S.now = t => { const L = S.TL || []; let i = L.findIndex(m => t >= m.from && t < m.to); if (i < 0) i = L.length - 1; return { ...L[i], i }; };"""

def sheet_request(S):
    roles = "\n".join(f"- {r['name']} (draws: {', '.join(r['ids']) or 'nothing'}): {r['job'].split(' Answer with')[0]}" for r in S["roles"])
    need = ("The sheet MUST also set S.TL (the timeline array of the six moments {name, from, to, move}) and S.box[moment][group] = {x, y, w, h} (x,y = top left) for every group on screen in that moment, boxes of one moment never overlapping; the product's box in each moment keeps one width:height proportion." if S["tl"] == "sheet" else "Do NOT set the timeline; a role does that.")
    return (f"You are the manager. You write no drawing. Write the SHARED SHEET that all these roles read, so that their files fit together:\n{roles}\n\nTHE ORDER:\n{ORDER}\n{CARD}\n"
            "The sheet is plain JavaScript that only sets things on S (already there; S.ease and S.now exist): S.col (the colours by name), the areas of the screen each owner keeps to, the product's size, the words to be written. "
            f"{need} Short comments only where a role could misread. No more than 60 lines. Answer with ONLY the JavaScript.")

def join(R, S, files, sheet, name="video.js"):
    out = [PRELUDE, f"try {{\n{sheet}\n}} catch (e) {{ ROLE_ERRORS.sheet = e.message; }}"]
    for stage in S["stages"]:
        for n in stage:
            code = files.get(n, ""); e = syntax(code)
            if e: out.append(f"ROLE_ERRORS[{json.dumps(n)}] = {json.dumps('does not parse: ' + e)};"); continue
            out.append(f"try {{ (() => {{\n{code}\nif (typeof draw === 'function') __d[{json.dumps(n)}] = draw;\n}})(); }} catch (e) {{ ROLE_ERRORS[{json.dumps(n)}] = e.message; }}")
    out.append(f"video({{ timeline: S.TL, draw: (t, g) => {{ for (const n of {json.dumps(S['layers'])}) if (__d[n]) {{ try {{ __d[n](t, g); }} catch (e) {{ ROLE_ERRORS[n] = e.message; }} }} }} }});")
    wr(f"{R}/{name}", "\n".join(out) + "\n"); return f"{R}/{name}"

def blocks(files, r):
    return "".join(f"\n\n// ===== the file of the role \"{n}\" (read it; do not repeat it) =====\n{files.get(n, '// missing')}" for n in r["reads"])
def system_of(sheet): return f"{WORKER}\n\n{ORDER}\n{CARD}\n# THE SHARED SHEET (already run before your file)\n```js\n{sheet}```\n"

def owners(S, setname, f):
    names = [r["name"] for r in S["roles"]]; i = f["id"]
    if i.startswith("role:"): n = i[5:]; return [n] if n in names else ([S["tl"]] if n == "sheet" else [])
    if "+" in i:       # two things lie on one another: the lighter one moves
        for k in ("sub", "pic1", "pic2", "pic3", "headline", "price", "button", "product"):
            if k in i.split("+"): i = k; break
    if i == "timeline": return ["manager" if S["tl"] == "sheet" else S["tl"]]
    if setname == "knowledge":
        return ["look"] if i == "product" and "looks different" in f["msg"] else ["motion"]
    if setname == "screen" and i == "product": return ["product"] if ("looks" in f["msg"] or "proportion" in f["msg"] or "has no" in f["msg"]) else ["stage"]
    own = [r["name"] for r in S["roles"] if i in r["ids"]]
    return own[:1] or [{"screen": "stage", "many": "pot"}[setname]]

def repair(R, S, setname, files, sheet, faults, tag):
    by = {}
    for f in faults:
        for n in owners(S, setname, f): by.setdefault(n, []).append(f"{f['type']} at {f.get('at', 0)} s: {f['msg']}")
    rm = {r["name"]: r for r in S["roles"]}
    def one(n):
        r = rm[n]
        p = f"YOUR ROLE: {n}. {r['job']}{blocks(files, r)}\n\n// ===== your file as it is now =====\n{files.get(n,'')}\n\nCode checked the joined video and found these faults in YOUR part:\n- " + "\n- ".join(by[n][:8]) + "\n\nAnswer with ONLY your whole corrected file."
        t = ask(R, f"{tag}:{n}", "haiku", p, f"{R}/raw/{tag}-{n}.txt", system=system_of(sheet))
        if t: files[n] = code_of(t); wr(f"{R}/roles/{n}.js", files[n])
    with ThreadPoolExecutor(8) as pool: list(pool.map(one, [n for n in by if n in rm]))
    return by

def make(name, setname, manager="sonnet", look="always"):
    R = f"{H}/{name}"; shutil.rmtree(R, ignore_errors=True); os.makedirs(f"{R}/roles"); os.makedirs(f"{R}/raw")
    t0 = time.time(); info = {"name": name, "set": setname, "manager": manager, "look_mode": look}
    def end(res, video):
        shutil.copy(video, f"{R}/final.js"); led = [json.loads(l) for l in rd(f"{R}/ledger.jsonl").splitlines() if l.strip()]; re_ = [x for x in led if x.get("reused")]
        extra = (max(x["start"] + x["seconds"] for x in re_) - min(x["start"] for x in re_)) if re_ else 0
        info.update(final=res["n"], minutes=(time.time() - t0 + extra) / 60, faults=[f"{f['type']} {f['id']}: {f['msg']}" for f in res["faults"]])
        wr(f"{R}/run.json", json.dumps(info, indent=1)); print(name, "first", info["first"], "final", res["n"], flush=True)
    if setname in ("sonnet", "haiku"):
        info.update(manager=None, look_mode=None)
        p = f"Make the whole video of this order yourself: one file of JavaScript that calls video({{timeline, draw}}) once. Answer with ONLY the JavaScript.\n\n{ORDER}\n{CARD}"
        t = ask(R, "alone", setname, p, f"{R}/raw/alone.txt"); wr(f"{R}/video.js", code_of(t))
        res = check(f"{R}/video.js"); info["first"] = res["n"]; return end(res, f"{R}/video.js")
    if setname == "haikufix":          # one Haiku, code checks, the same Haiku repairs (no manager at all)
        info.update(manager=None, look_mode=None)
        p = f"Make the whole video of this order yourself: one file of JavaScript that calls video({{timeline, draw}}) once. Answer with ONLY the JavaScript.\n\n{ORDER}\n{CARD}"
        code = code_of(ask(R, "alone", "haiku", p, f"{R}/raw/alone.txt")); wr(f"{R}/video.js", code); res = check(f"{R}/video.js"); info["first"] = res["n"]; best = (res["n"], f"{R}/video.js", res, code)
        for k in (1, 2, 3):
            if not res["n"]: break
            bad = "\n- ".join(f"{f['type']} {f['id']} at {f['at']} s: {f['msg']}" for f in res["faults"][:10])
            t = ask(R, f"repair{k}:alone", "haiku", f"{p}\n\nYour file as it is:\n{code}\nCode checked it and found:\n- {bad}\nAnswer with ONLY your whole corrected file.", f"{R}/raw/repair{k}.txt")
            if not t: break
            code = code_of(t); v = f"{R}/video r{k}.js"; wr(v, code); res = check(v); info[f"after{k}"] = res["n"]
            if res["n"] <= best[0]: best = (res["n"], v, res, code)
        return end(best[2], best[1])
    S = SETS[setname]
    sheet = code_of(ask(R, "manager:sheet", manager, sheet_request(S), f"{R}/raw/sheet.txt", effort="low")); wr(f"{R}/sheet.js", sheet)
    if syntax(sheet): info["sheet_bad"] = syntax(sheet)
    files, rm, system = {}, {r["name"]: r for r in S["roles"]}, system_of(sheet)
    def one(n):
        r = rm[n]; t = ask(R, n, "haiku", f"YOUR ROLE: {n}. {r['job']}{blocks(files, r)}", f"{R}/raw/{n}.txt", system=system)
        files[n] = code_of(t) if t else ""; wr(f"{R}/roles/{n}.js", files[n])
    first = True
    for stage in S["stages"]:
        todo = list(stage)
        if first: one(todo.pop(0)); first = False
        with ThreadPoolExecutor(8) as pool: list(pool.map(one, todo))
    video = join(R, S, files, sheet, "video first.js"); res = check(video); info["first"] = res["n"]
    info["first_faults"] = [f"{f['type']} {f['id']}: {f['msg']}" for f in res["faults"]]
    best = (res["n"], video, res, dict(files), sheet)
    for k in (1, 2):
        if not res["n"]: break
        if S["tl"] == "sheet" and any(f["id"] == "timeline" for f in res["faults"]):
            bad = "\n".join(f"- {f['msg']}" for f in res["faults"] if f["id"] == "timeline")
            t = ask(R, f"manager:resheet{k}", manager, f"{sheet_request(S)}\n\nYour sheet as it is:\n{sheet}\nCode found:\n{bad}\nAnswer with ONLY the corrected sheet.", f"{R}/raw/resheet{k}.txt", effort="low")
            if t: sheet = code_of(t); wr(f"{R}/sheet.js", sheet)
        by = repair(R, S, setname, files, sheet, res["faults"], f"repair{k}")
        if not by: break
        video = join(R, S, files, sheet, f"video r{k}.js"); res = check(video); info[f"after{k}"] = res["n"]; info[f"repaired{k}"] = list(by)
        if res["n"] <= best[0]: best = (res["n"], video, res, dict(files), sheet)
    _, video, res, files, sheet = best                                        # code keeps the version with the fewest faults
    if look == "always" or res["n"]:
        faults = "\n".join(f"{f['type']} {f['id']}: {f['msg']}" for f in res["faults"][:15]) or "none"
        roles = ", ".join(f"{r['name']} ({', '.join(r['ids']) or 'no drawing'})" for r in S["roles"])
        p = f"You are the manager. You judge only the finished result, from this summary made by code; you do not see pictures.\n\nTHE ORDER:\n{ORDER}\nRoles: {roles}\n\n{res['summary']}\nFaults code found:\n{faults}\n\nDoes the result meet the order? Answer with ONLY JSON: {{\"ok\": true|false, \"role\": \"name of the ONE role that must change, or empty\", \"change\": \"one sentence with numbers\"}}"
        v = jsonin(ask(R, "manager:look", manager, p, f"{R}/raw/manager-look.txt", effort="low")) or {}; info["look"] = v
        if v.get("ok") is False and v.get("role") in rm:
            before = res["n"]; f2 = dict(files)
            repair(R, S, setname, f2, sheet, [{"type": "MANAGER", "id": "role:" + v["role"], "msg": v.get("change", "")}], "lookfix")
            v2 = join(R, S, f2, sheet, "video look.js"); r2 = check(v2); info["after_look"] = r2["n"]
            if r2["n"] <= before: video, res, files = v2, r2, f2
    for n, c in files.items(): wr(f"{R}/roles/{n}.js", c)
    wr(f"{R}/sheet.js", sheet); end(res, video)

def fix(name):
    R = f"{H}/{name}"; info = json.loads(rd(f"{R}/run.json")); setname = info["set"]; old = check(f"{R}/final.js")
    t0 = time.time(); out = {"before": old["n"], "ratio_before": old["ratio"]}
    keys = {(f["type"], f["id"]) for f in old["faults"]}
    if setname in ("sonnet", "haiku", "haikufix"):
        t = ask(R, "fix:alone", "sonnet" if setname == "sonnet" else "haiku", f"Here is a video as code, and the order it was made for. A note from the user: \"{NOTE}\" Change only what the note touches (and what must move because of it). Answer with ONLY the whole new JavaScript.\n\n{ORDER}\n{CARD}\n// ===== the video =====\n{rd(R + '/final.js')}", f"{R}/raw/fix.txt")
        wr(f"{R}/fixed.js", code_of(t)); res = check(f"{R}/fixed.js"); out.update(looked=["alone"], after=res["n"])
    else:
        S = SETS[setname]; files = {r["name"]: rd(f"{R}/roles/{r['name']}.js") for r in S["roles"]}; sheet = rd(f"{R}/sheet.js")
        who = {"screen": "product", "knowledge": "look", "many": "pot"}[setname]; r = {x["name"]: x for x in S["roles"]}[who]   # the note is given ON the product: code knows who made it
        t = ask(R, f"fix:{who}", "haiku", f"YOUR ROLE: {who}. {r['job']}{blocks(files, r)}\n\n// ===== your file as it is now =====\n{files[who]}\n\nA note from the user on the product: \"{NOTE}\" Change only what the note touches. Answer with ONLY your whole new file.", f"{R}/raw/fix.txt", system=system_of(sheet))
        files[who] = code_of(t); res = check(join(R, S, files, sheet, "fixed.js")); looked = [who]; out["after_owner"] = res["n"]
        new = [f for f in res["faults"] if (f["type"], f["id"]) not in keys]
        if new:                                        # code says which others the change hurt; only they look again, only at that
            by = repair(R, S, setname, files, sheet, new, "fix:dep"); looked += [n for n in by if n != "manager"]
            res = check(join(R, S, files, sheet, "fixed.js"))
        out.update(looked=looked, after=res["n"])
    rows = [json.loads(l) for l in rd(f"{R}/ledger.jsonl").splitlines() if l.strip()]
    fx = [x for x in rows if x["role"].startswith("fix")]
    out.update(seconds=time.time() - t0, dollars=sum(x["dollars"] for x in fx), ratio_after=res["ratio"], faults=[f"{f['type']} {f['id']}: {f['msg']}" for f in res["faults"]])
    out["applied"] = bool(out["ratio_before"] and res["ratio"] and 1.15 <= res["ratio"] / out["ratio_before"] <= 1.35)
    wr(f"{R}/fix.json", json.dumps(out, indent=1)); print(name, "fix", out["before"], "->", out["after"], out["looked"], "applied" if out["applied"] else "NOT applied", flush=True)

def table():
    for d in sorted(os.listdir(H)):
        R = f"{H}/{d}"
        if not os.path.exists(f"{R}/run.json"): continue
        i = json.loads(rd(f"{R}/run.json")); x = json.loads(rd(f"{R}/fix.json")) if os.path.exists(f"{R}/fix.json") else {}
        rows = [json.loads(l) for l in rd(f"{R}/ledger.jsonl").splitlines() if l.strip()]; m = [r for r in rows if not r["role"].startswith("fix")]
        dm = sum(r["dollars"] for r in m); man = sum(r["dollars"] for r in m if r["role"].startswith("manager"))
        print(f"| {d} | {i['set']} {i.get('manager') or ''} {i.get('look_mode') or ''} | {len(m)} | ${dm:.4f} | {100*man/dm:.0f}% | {i['minutes']:.1f} | {i['first']} -> {i['final']} | ${x.get('dollars',0):.4f} | {x.get('seconds',0):.0f} | {x.get('looked')} {'applied' if x.get('applied') else 'no'} {x.get('before')}->{x.get('after')} | ${dm*3:.4f} | maxin {max(r['in']+r['cache_read']+r['cache_written'] for r in rows)} |")


# ---------------- a second note that does force others to move ----------------
NOTE2 = "The pot is too small in the three selling points. In p1, p2 and p3 make the whole product 1.4 times as big as it is there now (same shape, standing on the same bottom line). Nothing may lie on anything."
def height(res, m="p2"):
    g = re.search(rf"^{m} .*?product\[x\d+-\d+ y(\d+)-(\d+)", res["summary"], re.M)
    return int(g.group(2)) - int(g.group(1)) if g else 0
def fix2(name):
    R = f"{H}/{name}"; setname = json.loads(rd(f"{R}/run.json"))["set"]; old = check(f"{R}/final.js"); t0 = time.time()
    keys = {(f["type"], f["id"]) for f in old["faults"]}; looked = []
    if setname in ("sonnet", "haiku", "haikufix"):
        model = "sonnet" if setname == "sonnet" else "haiku"
        p = f"Here is a video as code, and the order it was made for. A note from the user: \"{NOTE2}\" Change what the note touches and what must move because of it. Answer with ONLY the whole new JavaScript.\n\n{ORDER}\n{CARD}\n// ===== the video =====\n"
        code = code_of(ask(R, "fix2:alone", model, p + rd(R + "/final.js"), f"{R}/raw/fix2.txt")); wr(f"{R}/fixed2.js", code); res = check(f"{R}/fixed2.js"); looked = ["alone"]; first = res["n"]
        for k in (1, 2):
            if not res["n"]: break
            bad = "\n- ".join(f"{f['type']} {f['id']} at {f['at']} s: {f['msg']}" for f in res["faults"][:10])
            code = code_of(ask(R, f"fix2:repair{k}", model, f"{p}{code}\nCode found:\n- {bad}\nAnswer with ONLY the whole corrected file.", f"{R}/raw/fix2r{k}.txt")); wr(f"{R}/fixed2.js", code); res = check(f"{R}/fixed2.js")
    else:
        S = SETS[setname]; files = {r["name"]: rd(f"{R}/roles/{r['name']}.js") for r in S["roles"]}; sheet = rd(f"{R}/sheet.js")
        who = {"screen": "stage", "knowledge": "places", "many": "pot"}[setname]; r = {x["name"]: x for x in S["roles"]}[who]
        t = ask(R, f"fix2:{who}", "haiku", f"YOUR ROLE: {who}. {r['job']}{blocks(files, r)}\n\n// ===== your file as it is now =====\n{files[who]}\n\nA note from the user: \"{NOTE2}\" Change only what the note touches; others will move out of the way afterwards. Answer with ONLY your whole new file.", f"{R}/raw/fix2.txt", system=system_of(sheet))
        files[who] = code_of(t); res = check(join(R, S, files, sheet, "fixed2.js")); looked = [who]; first = res["n"]
        for k in (1, 2):
            new = [f for f in res["faults"] if (f["type"], f["id"]) not in keys]
            if not new: break
            by = repair(R, S, setname, files, sheet, new, f"fix2:dep{k}"); looked += [n for n in by if n != "manager"]
            res = check(join(R, S, files, sheet, "fixed2.js"))
    fx = [x for x in map(json.loads, rd(f"{R}/ledger.jsonl").splitlines()) if x["role"].startswith("fix2")]
    ratio = [round(height(res, m) / max(1, height(old, m)), 2) for m in ("p1", "p2", "p3")]
    out = {"before": old["n"], "after_owner": first, "after": res["n"], "looked": looked, "calls": len(fx), "dollars": sum(x["dollars"] for x in fx), "seconds": time.time() - t0, "grew": ratio, "faults": [f"{f['type']} {f['id']}: {f['msg']}" for f in res["faults"]]}
    wr(f"{R}/fix2.json", json.dumps(out, indent=1)); print(name, "fix2", first, "->", res["n"], looked, f"${out['dollars']:.4f} {out['seconds']:.0f}s grew {ratio}", flush=True)

if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    def safe(f, *a):
        try: f(*a)
        except Exception as e:
            import traceback; traceback.print_exc()
    if cmd == "table": table()
    elif cmd == "fix2":
        with ThreadPoolExecutor(6) as pool: list(pool.map(lambda a: safe(fix2, a), args))
    else:
        with ThreadPoolExecutor(5) as pool: list(pool.map(lambda a: safe(make, *a.split(":")) if cmd == "make" else safe(fix, a), args))
