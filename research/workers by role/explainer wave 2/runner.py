# The five ways. From the app's folder:  python "research/workers by role/explainer wave 2/runner.py" make W1a W2a ...  |  fix a|b|c W1a ...
import os, sys, json, re, time, shutil, subprocess, threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "tools"); from role_run import call
H = os.path.relpath(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/"); KITDIR = "research/kinds by skill/animation 2d"
rd = lambda f: open(f, encoding="utf-8").read()
def wr(f, s):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "w", encoding="utf-8", newline="\n") as h: h.write(s)
ORDER, CARD = rd(f"{H}/ORDER.md"), rd(f"{KITDIR}/CARD.md")
CARD = CARD[CARD.index("## Picture and clock"):]
T = json.loads(rd(f"{H}/base/times.json")); NL = len(T["lines"])
GATE = threading.Semaphore(6)
IDS = ["fridge", "food", "thermostat", "evaporator", "compressor", "condenser", "valve", "coolant", "heat"]
WORKER = "You are one worker in a team that makes one video together. You have no tools. Do exactly your job and only your job. Answer with only what is asked, no words before or after."

def ask(R, role, model, prompt, out, system=None, note=""):
    with GATE: r = call(R, role, model, prompt, out, system=system or WORKER, cache=True, effort="low" if model == "haiku" else None, timeout=900)
    if not r["ok"]: print(R, role, "FAILED", r["error"], flush=True)
    return r["text"]
def code_of(text):
    m = re.findall(r"```[a-zA-Z]*\n(.*?)```", text, re.S)
    return ("\n".join(m) if m else re.sub(r"^```[a-zA-Z]*\s*|```\s*$", "", text.strip())).strip() + "\n"
def jsonin(text):
    for pat in (r"\[.*\]", r"\{.*\}"):
        m = re.search(pat, text or "", re.S)
        if m:
            try: return json.loads(m.group(0))
            except Exception: pass
    return None
def node(*a, **k):
    return subprocess.run(["node", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600, **k)
def check(video, times=None):
    out = video[:-3] + ".check.json"
    if os.path.exists(out): os.remove(out)
    p = node(f"{H}/check.mjs", video, "--json", out, *(["--times", times] if times else []))
    if p.returncode or not os.path.exists(out): return {"n": 99, "faults": [{"type": "RUN", "id": "code", "msg": "does not load or run: " + p.stderr[-300:]}], "acted": [], "sig": [], "boxes": [], "compressor": {}}
    return json.loads(rd(out))
def fault_lines(res, most=14): return "\n- ".join(f"{f['type']}: {f['msg']}" for f in res["faults"][:most])
def syntax(code):
    p = node("-e", "const vm=require('vm');let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{try{new vm.Script('(()=>{'+s+'\\n})')}catch(e){console.log(e.message);}})", input=code)
    return p.stdout.strip()

# ================= way 1: one Sonnet writes the whole video =================
def make_alone(R, model="sonnet"):
    base = f"Make the whole video of this order yourself: ONE file of JavaScript for the drawing kit, using scene(from, to, (g, t) => ...). Hang every move on at(\"word\") or line(n).s, never on bare seconds. Draw every part named in the order inside g.at({{ id }}).\n\n{ORDER}\n# The drawing kit\n{CARD}"
    t = ask(R, "alone", model, base + "\nAnswer with ONLY the JavaScript.", f"{R}/raw/alone.txt"); wr(f"{R}/video.js", code_of(t)); res = check(f"{R}/video.js"); hist = [res["n"]]
    for k in (1, 2):
        if not res["n"]: break
        t = ask(R, f"repair{k}", model, base + f"\n\nHere is your file:\n```js\n{rd(f'{R}/video.js')}```\nCode checked it and found:\n- {fault_lines(res)}\nAnswer with ONLY the whole corrected file.", f"{R}/raw/repair{k}.txt")
        if not t: break
        wr(f"{R}/video r{k}.js", code_of(t)); r2 = check(f"{R}/video r{k}.js"); hist.append(r2["n"])
        if r2["n"] <= res["n"]: res = r2; shutil.copy(f"{R}/video r{k}.js", f"{R}/video.js")
    res = check(f"{R}/video.js"); return hist, res

# ================= the kits (ways 2, 4, 5): Sonnet draws, once =================
KIT_PARTS = """You draw the LOOK of this video once, as a kit of parts with settings. Cheap workers will later only say which part is shown when and in what state; CODE places the parts, moves coolant through pipes, moves heat symbols, writes the words and does the timing. So the pictures can only be as good as your parts: draw them LARGE, clear, rich in detail that explains how each works, and recognisable without words.

Write one JavaScript file: `const P = {};` and then these functions, each `P.name = (g, s) => {...}` drawing with the kit at the LOCAL origin (0,0 is the middle of the part), never calling g.at with an id, no text:
- P.cabinet(g, s): the fridge cut open, seen from the front/side: walls, inner shelf, door edge, feet; box x -280..280, y -500..500 (it must fill most of it). Other parts are placed over it, so its inside is calm.
- P.food(g, s): a bowl of soup, with steam/warmth when s.hot is high. P.thermostat(g, s): a thermostat with a dial/needle, showing on/off. P.evaporator(g, s): the cold coil (a serpentine tube with fins, frost when cold). P.compressor(g, s): the humming machine that squeezes (piston visibly working when s.on=1, using s.t). P.condenser(g, s): the black coil with many bars that glows hot. P.valve(g, s): the very narrow tube (wide pipe, pinched to a hair-thin tube, spray coming out).
  each of these six inside box x -200..200, y -200..200, filling it (longer side at least 320).
- P.blob(g, s): one drop/bubble of coolant inside -28..28; blue when s.hot=0, orange-red when s.hot=1; s.gas=1 is a bubble, 0 a drop.
- P.heat(g, s): one orange heat symbol (wavy arrows) inside -60..60.
- P.background(g, s): the whole 1080x1920 picture behind everything (a kitchen wall, simple, calm; nothing that competes).
s = { t: seconds (use for motion), on: 0..1 working, hot: 0..1 (0 cold blue, 1 hot orange-red), color: optional string }. When s.color is given, the part's MAIN surfaces use that colour instead (not the background, cabinet, blob, heat).
Never use Math.random. Do not call scene(). Answer with ONLY the JavaScript, at most 300 lines."""
KIT_STAGE = """You draw the whole picture of this video ONCE as one big world: the fridge cut open with every part in its real place and all the pipes, so a viewer sees at once how they are connected. Cheap workers will later only say which part the camera looks at and what state things are in; CODE moves the camera and writes the words and does the timing.

Write one JavaScript file with:
- `const BOXES = { fridge: [x0,y0,x1,y1], food: [...], thermostat: [...], evaporator: [...], compressor: [...], condenser: [...], valve: [...] };` where each part is drawn (world coordinates 1080x1920; keep everything inside x 0..1080, y 200..1380).
- `function STAGE(g, s) {...}` drawing the whole world: a calm background that fills the whole 1080x1920 (and beyond the edges is not needed), then each part inside g.at({ id: "NAME" }, g => ...) for fridge, food, thermostat, evaporator, compressor, condenser, valve, coolant (the flow: drops/bubbles moving inside clearly visible thick pipes that connect evaporator -> compressor -> condenser -> valve -> evaporator, position from s.t, only while s.flow=1), and heat (orange wavy arrows: s.heat is "in" = heat goes from food/inside air into the evaporator, "out" = heat leaves the condenser into the kitchen, "both", or "none").
s = { t, flow: 0|1, heat, and for each of fridge, food, thermostat, evaporator, compressor, condenser, valve: { on: 0..1, hot: 0..1 (0 cold blue, 1 orange-red), color: optional main colour, scale: number, to draw that part bigger about its own middle } }. The compressor's piston visibly works when on=1. Parts are LARGE (longer side at least 220), rich in explaining detail, never lying on each other (pipes and fridge may pass behind). No text at all. Never use Math.random. Do not call scene(). Answer with ONLY the JavaScript, at most 300 lines."""
def make_kit(R, kind):
    os.makedirs(R, exist_ok=True)
    base = (KIT_PARTS if kind == "parts" else KIT_STAGE) + f"\n\nThe video's order, so you know what must be explained:\n{ORDER}\n# The drawing kit (g)\n{CARD}"
    def test(f):
        p = node(f"{H}/kittest.mjs", kind, f)
        try: return json.loads(p.stdout.strip().splitlines()[-1])
        except Exception: return ["the file does not run: " + (p.stderr or p.stdout)[-300:]]
    t = ask(R, "kit", "sonnet", base, f"{R}/raw/kit.txt"); wr(f"{R}/kit.js", code_of(t)); F = test(f"{R}/kit.js"); hist = [len(F)]
    for k in (1, 2):
        if not F: break
        t = ask(R, f"kit-repair{k}", "sonnet", base + f"\n\nHere is your file:\n```js\n{rd(f'{R}/kit.js')}```\nCode tested it and found:\n- " + "\n- ".join(F[:14]) + "\nAnswer with ONLY the whole corrected file.", f"{R}/raw/kit-repair{k}.txt")
        if not t: break
        wr(f"{R}/kit r{k}.js", code_of(t)); F2 = test(f"{R}/kit r{k}.js"); hist.append(len(F2))
        if len(F2) <= len(F): F = F2; shutil.copy(f"{R}/kit r{k}.js", f"{R}/kit.js")
    wr(f"{R}/kit.json", json.dumps({"faults": hist, "left": F}, indent=1)); print(R, "kit faults", hist, F[:5], flush=True)

# ================= ways 2, 4, 5: Haiku fills the settings =================
PARTLIST = "food, thermostat, evaporator (the cold coil inside), compressor (main machine, bottom), condenser (black coil on the back), valve (very narrow tube)"
ROW_SHOW = {
 "parts": f"""For each of the {NL} narrator lines say what the picture shows. Parts: fridge, {PARTLIST}.
A row is {{"line": n, "view": "loop"|"pair"|"big", "parts": [...], "focus": "part or empty", "on": {{"compressor": 0|1}}, "hot": {{"part": 0|1}}, "heat": "in"|"out"|"both"|"none", "flow": true|false}}.
- view "loop": the whole cut-open fridge with all parts and pipes, everything connected (use "focus" to make one part larger). "pair": two parts large, one above the other, coolant running from the first to the second (parts has exactly 2). "big": one part huge (parts has exactly 1).
- the row's part(s) must be the thing the line talks about, and it must be doing what the line says. Use "loop" for the first line, for round-and-round lines and at least 4 lines in all, so the viewer always knows where he is; never the same view and parts three lines in a row.
- "on"/"hot"/"flow" stay as they were until changed. heat: "in" = heat goes into the cold coil from inside, "out" = heat leaves the black coil into the kitchen.""",
 "stage": f"""For each of the {NL} narrator lines say what the picture shows. The picture is one big cut-open fridge with all parts and pipes always there: fridge, {PARTLIST}, coolant, heat. A camera looks at all of it or comes close to one part.
A row is {{"line": n, "focus": "all"|a part name, "on": {{"compressor": 0|1}}, "hot": {{"part": 0|1}}, "heat": "in"|"out"|"both"|"none", "flow": 0|1}}.
- focus is the part the line talks about; use "all" for the first line, for round-and-round lines and at least 4 lines in all, so the viewer knows where he is; never the same focus three lines in a row.
- "on"/"hot"/"flow" stay as they were until changed. heat: "in" = heat goes into the cold coil from inside, "out" = heat leaves the black coil into the kitchen."""}
ROW_WORD = f"""For each of the {NL} narrator lines give one big word or number on top of the picture, 1 to 3 words, or "" for none. A row is {{"line": n, "word": "..."}}. It says in a viewer's glance what happens (like HEAT OUT, SQUEEZE, TINY TUBE), never the same words the subtitle shows, at most 10 non-empty words in all, at least 8."""
LINES_TEXT = lambda lines: "\n".join(f"{i+1}. {l['text']}" for i, l in enumerate(lines))
def table_faults(rows, kind, words=True, show=True):
    F = []
    if not isinstance(rows, list): return ["the answer is not a JSON list"]
    if len(rows) != NL or [r.get("line") for r in rows] != list(range(1, NL + 1)): F.append(f"exactly {NL} rows, line 1 to {NL} in order")
    n = 0
    for r in rows:
        w = str(r.get("word", "") or "")
        if words and w:
            n += 1
            if len(w.split()) > 3 or len(w) > 18: F.append(f"line {r.get('line')}: word '{w}' is longer than 3 words or 18 letters")
        if show:
            if kind == "parts":
                v, p = r.get("view"), r.get("parts") or []
                if v not in ("loop", "pair", "big"): F.append(f"line {r.get('line')}: view must be loop, pair or big")
                if v == "pair" and len(p) != 2 or v == "big" and len(p) != 1: F.append(f"line {r.get('line')}: view {v} needs {2 if v == 'pair' else 1} part(s), got {p}")
                if any(x not in IDS[:7] for x in p): F.append(f"line {r.get('line')}: unknown part in {p}")
            elif r.get("focus") not in ["all"] + IDS[:7]: F.append(f"line {r.get('line')}: focus must be all or a part name")
            if r.get("heat", "none") not in ("in", "out", "both", "none"): F.append(f"line {r.get('line')}: heat must be in, out, both or none")
    if words and n > 10: F.append(f"{n} words; at most 10")
    return F
def compose(R, kind, rows, tweak=None, name="video.js"):
    comp = rd(f"{H}/composer.js" if kind == "parts" else f"{H}/composer_stage.js")
    wr(f"{R}/{name}", rd(f"{R}/kit.js") + f"\nconst TABLE = {json.dumps(rows)};\nconst TWEAK = {json.dumps(tweak or {})};\n" + comp); return f"{R}/{name}"
def merge(show, words):
    w = {r.get("line"): r.get("word", "") for r in words or [] if isinstance(r, dict)}
    return [dict(r, word=w.get(r.get("line"), "")) for r in show or [] if isinstance(r, dict)]
def table_role(R, role, kind, system, ask_text, words, show):
    t = ask(R, role, "haiku", ask_text + "\nAnswer with ONLY the JSON list.", f"{R}/raw/{role}.txt", system=system); rows = jsonin(t) or []
    for k in (1, 2):
        F = table_faults(rows, kind, words, show)
        if not F: break
        t = ask(R, f"{role}-repair{k}", "haiku", ask_text + f"\nYour last answer:\n{json.dumps(rows)}\nCode found:\n- " + "\n- ".join(F[:10]) + "\nAnswer with ONLY the whole corrected JSON list.", f"{R}/raw/{role}-r{k}.txt", system=system); rows = jsonin(t) or rows
    return rows
def make_table(R, way, kit_dir):
    kind = "stage" if way == "W5" else "parts"; os.makedirs(R, exist_ok=True); shutil.copy(f"{kit_dir}/kit.js", f"{R}/kit.js")
    system = f"{WORKER}\n\n{ORDER}"
    lines = LINES_TEXT(T["lines"])
    if way == "W4":
        role_of = {"all": ("alone", ROW_SHOW[kind] + "\nEvery row also has a \"word\". " + ROW_WORD)}
    else: role_of = {"show": ("show", ROW_SHOW[kind]), "words": ("words", ROW_WORD)}
    jobs = list(role_of.items())
    def one(item):
        key, (role, text) = item
        return key, table_role(R, role, kind, system, f"YOUR ROLE: {role}. {text}\n\nThe lines:\n{lines}", words=key != "show", show=key != "words")
    with ThreadPoolExecutor(2) as pool: got = dict(pool.map(one, jobs))
    rows = got["all"] if way == "W4" else merge(got["show"], got["words"])
    wr(f"{R}/table.json", json.dumps(rows)); video = compose(R, kind, rows); res = check(video); hist = [res["n"]]
    best = (res["n"], rows)
    for k in (1, 2):
        if not res["n"]: break
        show_f = [f for f in res["faults"] if f["type"] not in ("WORDS",)]; word_f = [f for f in res["faults"] if f["type"] == "WORDS"]
        rows = best[1]
        def fixit(role, faults, fields):
            text = (ROW_SHOW[kind] if "view" in fields or "focus" in fields else "") + ("\n" + ROW_WORD if "word" in fields else "")
            cur = [{k_: v for k_, v in r.items() if k_ == "line" or (k_ == "word") == (fields == ["word"]) or way == "W4"} for r in rows]
            t = ask(R, f"{role}-fault{k}", "haiku", f"YOUR ROLE: {role}. {text}\n\nThe lines:\n{lines}\n\nYour rows:\n{json.dumps(cur)}\nCode drew the video from them and found:\n- " + "\n- ".join(f"{f['type']}: {f['msg']}" for f in faults[:12]) + "\nChange only what these need. Answer with ONLY the whole corrected JSON list.", f"{R}/raw/{role}-fault{k}.txt", system=system)
            return jsonin(t)
        new = rows
        if way == "W4":
            got = fixit("alone", res["faults"], ["view", "focus", "word"])
            if got: new = got
        else:
            if show_f:
                got = fixit("show", show_f, ["view", "focus"])
                if got: new = merge(got, new)
            if word_f:
                got = fixit("words", word_f, ["word"])
                if got: new = merge(new, got)
        if table_faults(new, kind): hist.append("bad"); continue
        v = compose(R, kind, new, name=f"video r{k}.js"); r2 = check(v); hist.append(r2["n"])
        if r2["n"] <= best[0]: best = (r2["n"], new); res = r2
    wr(f"{R}/table.json", json.dumps(best[1])); video = compose(R, kind, best[1]); res = check(video); return hist, res

# ================= way 3: the wave-1 winner: Haiku manager, nine small Haiku roles, each draws one part =================
TIMEAPI = ("S.on(t) 0..1 the compressor works (from line(n) seconds), S.flow(t) coolant distance moved in points, S.hotK(t) 0..1, S.heatIn(t) 0..1, S.heatOut(t) 0..1, S.boil(t) 0..1, S.cold(t) 0..1; each a function of the second t, following the narrator's lines (use line(n).s and line(n).e, never bare seconds)")
NINE = [("shell", ["fridge"], "Only the cut-open fridge cabinet and the ground. Also the shelf inside."), ("food", ["food", "thermostat"], "Only the bowl of soup inside and the thermostat."),
        ("evaporator", ["evaporator"], "Only the cold coil inside the fridge."), ("compressor", ["compressor"], "Only the compressor at the bottom, visibly working when on."),
        ("condenser", ["condenser"], "Only the black hot coil on the back."), ("valve", ["valve"], "Only the very narrow tube (expansion valve)."),
        ("coolant", ["coolant"], "Only the pipes that connect evaporator, compressor, condenser and valve, and the coolant moving in them (cold blue / hot orange-red)."),
        ("heat", ["heat"], "Only the heat: orange arrows going from the food and inside air into the cold coil, and from the black coil out into the kitchen."),
        ("labels", [], "Only labels: at most 10, 1 to 3 words, each on its line, at y under 250 or beside its part, never on another label.")]
JOB_END = " Answer with ONLY the JavaScript of your file. It must define `function draw(g, t) {...}` drawing only your parts for second t (labels: `function drawTop(g, t)`). Do not call scene(). Parts are drawn in named groups g.at({ id: \"NAME\" }, ...) as the order says."
def nine_system(sheet): return f"You are one worker in a team that makes one video together. You have no tools. Do exactly your job. Use exactly the numbers and names of the shared sheet.\n\n{ORDER}\n{CARD}\n# THE SHARED SHEET (already run before your file; S is there)\n```js\n{sheet}```\n"
def nine_join(R, files, sheet, name="video.js"):
    out = ["globalThis.ROLE_ERRORS = {};", "const S = {};", "const __d = {}, __top = {};", f"try {{\n{sheet}\n}} catch (e) {{ ROLE_ERRORS.sheet = 'sheet: ' + e.message; }}"]
    for n, _, _ in NINE:
        code = files.get(n, ""); e = syntax(code)
        if e: out.append(f"ROLE_ERRORS[{json.dumps(n)}] = {json.dumps('the file of ' + n + ' does not parse: ' + e)};"); continue
        out.append(f"try {{ (() => {{\n{code}\nif (typeof draw === 'function') __d[{json.dumps(n)}] = draw; if (typeof drawTop === 'function') __top[{json.dumps(n)}] = drawTop;\n}})(); }} catch (e) {{ ROLE_ERRORS[{json.dumps(n)}] = 'the file of {n} throws: ' + e.message; }}")
    order = [n for n, _, _ in NINE]
    out.append(f"scene(0, TIMES.length, (g, t) => {{ g.fill('#f1e6d2'); for (const [set, list] of [[__d, {json.dumps(order)}], [__top, {json.dumps(order)}]]) for (const n of list) if (set[n]) {{ g.c.save(); try {{ set[n](g, t); }} catch (e) {{ ROLE_ERRORS[n] = 'the file of ' + n + ' throws: ' + e.message; }} finally {{ g.c.restore(); }} }} }});")
    wr(f"{R}/{name}", "\n".join(out) + "\n"); return f"{R}/{name}"
def nine_owners(f):
    if f["id"] in [n for n, _, _ in NINE]: return f["id"]
    for n, ids, _ in NINE:
        if f["id"] in ids: return n
    return "labels" if f["type"] == "WORDS" else "shell"
def nine_repair(R, files, sheet, faults, tag, note=None):
    by = {}
    for f in faults: by.setdefault(nine_owners(f), []).append(f"{f['type']}: {f['msg']}")
    job = {n: j for n, _, j in NINE}
    def one(n):
        p = f"YOUR ROLE: {n}. {job[n]}{JOB_END}\n\n// ===== your file as it is now =====\n{files.get(n, '')}\n\nCode checked the joined video and found these faults in YOUR parts:\n- " + "\n- ".join(by[n][:8]) + "\n\nAnswer with ONLY your whole corrected file."
        t = ask(R, f"{tag}:{n}", "haiku", p, f"{R}/raw/{tag}-{n}.txt", system=nine_system(sheet))
        if t: files[n] = code_of(t); wr(f"{R}/roles/{n}.js", files[n])
    with ThreadPoolExecutor(6) as pool: list(pool.map(one, by))
    return by
def make_nine(R):
    roles = "\n".join(f"- {n} (draws: {', '.join(i) or 'labels'}): {j}" for n, i, j in NINE)
    req = (f"You are the manager. You write no drawing. Write the SHARED SHEET that these roles read so that their files fit together:\n{roles}\n\n{ORDER}\n# The drawing kit (for sizes and names)\n{CARD}\n"
           f"The sheet is plain JavaScript that only assigns to the object S (already there): S.geo (boxes of fridge, food, thermostat, evaporator, compressor, condenser, valve, pipe centre lines between them, label places; large parts, filling the picture, nothing in y 1385..1515, inside x 40..1040), S.col (every colour). It must ALSO define the time functions every role uses: {TIMEAPI}. No more than 80 lines. Answer with ONLY the JavaScript.")
    sheet = code_of(ask(R, "manager:sheet", "haiku", req, f"{R}/raw/sheet.txt"))
    e = syntax(sheet)
    if e: sheet = code_of(ask(R, "manager:sheet-again", "haiku", req + f"\nYour last sheet did not parse ({e}).", f"{R}/raw/sheet2.txt"))
    wr(f"{R}/sheet.js", sheet); files = {}; system = nine_system(sheet)
    def one(item):
        n, _, j = item; t = ask(R, n, "haiku", f"YOUR ROLE: {n}. {j}{JOB_END}", f"{R}/raw/{n}.txt", system=system); files[n] = code_of(t) if t else ""; wr(f"{R}/roles/{n}.js", files[n])
    one(NINE[0])
    with ThreadPoolExecutor(6) as pool: list(pool.map(one, NINE[1:]))
    video = nine_join(R, files, sheet, "video first.js"); res = check(video); hist = [res["n"]]
    for k in (1, 2):
        if not res["n"]: break
        saved = dict(files); nine_repair(R, files, sheet, res["faults"], f"repair{k}")
        v2 = nine_join(R, files, sheet, f"video r{k}.js"); r2 = check(v2); hist.append(r2["n"])
        if r2["n"] <= res["n"]: res, video = r2, v2
        else: files.clear(); files.update(saved)
    for n, c in files.items(): wr(f"{R}/roles/{n}.js", c)
    shutil.copy(video, f"{R}/video.js"); res = check(f"{R}/video.js"); return hist, res

def bill(R, since=0):
    rows = [json.loads(l) for l in open(f"{R}/ledger.jsonl", encoding="utf-8")][since:]
    return (sum(x["dollars"] for x in rows), len(rows), (max(x["start"] + x["seconds"] for x in rows) - min(x["start"] for x in rows)) if rows else 0)
def nrows(R): return sum(1 for _ in open(f"{R}/ledger.jsonl", encoding="utf-8")) if os.path.exists(f"{R}/ledger.jsonl") else 0
def make(name):
    way, rep = name[:2], name[2]; R = f"{H}/{name}"; kit = f"{H}/kit-{'stage' if way == 'W5' else 'parts'}-{rep}"
    if os.path.exists(R): shutil.rmtree(R)
    os.makedirs(f"{R}/raw"); os.makedirs(f"{R}/roles"); t0 = time.time()
    if way == "W1": hist, res = make_alone(R)
    elif way == "W3": hist, res = make_nine(R)
    else: hist, res = make_table(R, way, kit)
    d, n, clock = bill(R); extra_d = extra_s = extra_n = 0
    if way in ("W2", "W4", "W5"): extra_d, extra_n, extra_s = bill(kit)
    info = {"name": name, "faults": hist, "final": res["n"], "dollars": d + extra_d, "own_dollars": d, "kit_dollars": extra_d, "calls": n + extra_n, "minutes": (clock + extra_s) / 60, "types": sorted({f"{f['type']}:{f['id']}" for f in res["faults"]})}
    wr(f"{R}/run.json", json.dumps(info, indent=1)); print(name, info["faults"], f"${info['dollars']:.3f} (kit ${extra_d:.3f}) {info['minutes']:.1f} min", flush=True)

if __name__ == "__main__":
    what, args = sys.argv[1], sys.argv[2:]
    if what == "kits":
        with ThreadPoolExecutor(4) as pool: list(pool.map(lambda a: make_kit(f"{H}/kit-{a.split(':')[0]}-{a.split(':')[1]}", a.split(':')[0]), args))
    elif what == "make":
        with ThreadPoolExecutor(4) as pool: list(pool.map(make, args))
