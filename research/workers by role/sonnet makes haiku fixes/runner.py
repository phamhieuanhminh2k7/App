# Sonnet makes, Haiku fixes. From the app's folder:  python "research/workers by role/sonnet makes haiku fixes/runner.py" make a1 c1 ...
import os, sys, json, re, time, shutil, subprocess, threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "tools"); from role_run import call
H = os.path.relpath(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/"); KITDIR = "research/kinds by skill/animation 2d"
W2 = "research/workers by role/explainer wave 2"
rd = lambda f: open(f, encoding="utf-8").read()
def wr(f, s):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "w", encoding="utf-8", newline="\n") as h: h.write(s)
CARD = rd(f"{KITDIR}/CARD.md"); CARD = CARD[CARD.index("## Picture and clock"):]
GATE = threading.Semaphore(6)
WORKER = "You are one worker in a team that makes one video together. You have no tools. Do exactly your job and only your job. Answer with only what is asked, no words before or after."
RUNS = {"a1": ("a", "fridge"), "a2": ("a", "fridge"), "a3": ("a", "fridge"), "a4": ("a", "espresso"), "b1": ("b", "fridge"), "b2": ("b", "fridge"), "c1": ("c", "fridge"), "c2": ("c", "fridge"), "c3": ("c", "espresso")}
def subj(name): return f"{H}/subjects/{RUNS[name][1]}"
def subject(name): return json.loads(rd(f"{subj(name)}/subject.json"))
def ask(R, role, model, prompt, out, system=None):
    with GATE: r = call(R, role, model, prompt, out, system=system or WORKER, cache=True, effort="low" if model == "haiku" else None, timeout=900)
    if not r["ok"]: print(R, role, "FAILED", r["error"], flush=True)
    return r["text"]
def node(*a, env=None, **k):
    return subprocess.run(["node", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600, env={**os.environ, **(env or {})}, **k)

# ================= the form =================
def heads(way): return ["LOOK", "TABLE", "PARTS" if way == "c" else "DRAWING"]
def blocks(text, way):
    """the '//== NAME' blocks of an answer -> {NAME: code}"""
    text = re.sub(r"^```[a-zA-Z]*[ \t]*$", "", text or "", flags=re.M)
    parts = re.split(r"^//==[ \t]*([A-Z]+)[^\n]*$", text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() + "\n" for i in range(1, len(parts) - 1, 2)}
def literal(code, name):
    """the JSON after `const NAME =` -> (value, None) or (None, why)"""
    m = re.search(r"const\s+" + name + r"\s*=\s*", code or "")
    if not m: return None, f"there is no `const {name} =`"
    try: v, _ = json.JSONDecoder().raw_decode(code, m.end()); return v, None
    except ValueError as e:
        at_ = getattr(e, "pos", m.end()); return None, f"{name} is not pure JSON (double quotes, no comments, no trailing commas, no expressions) near: {code[max(0, at_ - 60):at_ + 40]!r}"
def join(R, B, way):
    for k, v in B.items(): wr(f"{R}/{k.lower()}.js", v)
    code = "\n".join(B.get(k, "") for k in heads(way)) + ("\n" + rd(f"{H}/player.js") if way == "c" else "")
    wr(f"{R}/video.js", code); return f"{R}/video.js"
def form_faults(B, way):
    F = []
    for k in heads(way):
        if k not in B: F.append(f"the block //== {k} is missing")
    if F: return F
    for k, n in (("LOOK", "LOOK_SHEET"), ("TABLE", "TABLE")):
        v, why = literal(B[k], n)
        if why: F.append(why)
    if way != "c":
        hard = re.findall(r"""\b(?:at|till|line|from|to)\(\s*["'\d][^)]*\)""", B["DRAWING"])
        if hard: F.append(f"the DRAWING names lines or words of the narrator itself ({', '.join(hard[:5])}); only the TABLE may say when")
    return F
def check(video, sub, times=None):
    out = video[:-3] + ".check.json"
    if os.path.exists(out): os.remove(out)
    p = node(f"{H}/check.mjs", video, "--json", out, *(["--times", times] if times else []), env={"SUBJECT": sub})
    if p.returncode or not os.path.exists(out): return {"n": 99, "faults": [{"type": "RUN", "id": "code", "msg": "does not load or run: " + p.stderr[-300:]}], "acted": [], "sig": [], "boxes": [], "frames": [], "compressor": {}}
    return json.loads(rd(out))
def all_faults(R, B, way, sub, times=None):
    F = form_faults(B, way)
    if any("missing" in x or "not pure" in x or "no `const" in x for x in F): return [{"type": "FORM", "id": "form", "msg": x} for x in F], None
    res = check(join(R, B, way), sub, times)
    return [{"type": "FORM", "id": "form", "msg": x} for x in F] + res["faults"], res
def fault_lines(F, most=14): return "\n- ".join(f"{f['type']}: {f['msg']}" for f in F[:most])

# ================= the orders =================
FORM_FREE = """
# THE FORM (ordered; how the file is written, not what it shows: keep your full freedom in what you draw and how rich it is)
Later, a cheap model that NEVER sees your drawing code must be able to change the video by editing only your TABLE and your LOOK. So separate three things, as three blocks of ONE JavaScript file, each starting with its heading line:
//== LOOK
const LOOK_SHEET = {...};   pure JSON: every colour (by name), every size, the letter sizes, and every place on screen by name ([x, y]).
//== TABLE
// comment lines here: explain every column and every allowed value, so clearly that somebody who never sees the drawing can change the video by changing the table
const TABLE = [...];        pure JSON: WHAT HAPPENS. Row by row: when (tied to the narrator's lines and words, like "6" or "6:squeezes", never bare seconds), which part, what it does, its state, size, colour name, place name, and which words and labels show.
//== DRAWING
// PART name: what it draws and which settings it takes          (one such comment line for every part you can draw)
then your own drawing functions, each with settings (size, colour, place, state), then your own small player that reads TABLE and LOOK_SHEET and calls scene(...).
Rules: "pure JSON" means double quotes, no comments inside, no trailing commas, no expressions, no variables. The DRAWING never calls at("...") or line(6) with a word or line number typed in: it gets every "when" from the TABLE. Colours and positions of parts come from LOOK_SHEET or TABLE, not typed into the player. What moves all the time (flow, flames, shaking) may use t."""
FORM_FIXED = """
# THE FORM (the app's fixed template). You write three files; the app already has the player that reads them (you do NOT write it, and you never call scene()).
Answer with three blocks, each starting with its heading line:
//== LOOK            (file look.js)
const LOOK_SHEET = {"colors": {"background": "#..", "word": "#..", "plate": "#..", ...your own names}, "sizes": {"word": 110, "label": 52, ...}, "places": {"name": [x, y], ...}};
//== TABLE           (file table.js)
const TABLE = {"rows": [ ... ]};
//== PARTS           (file parts.js)
const PARTS = {};
// PART name: what it draws and which state settings it takes        (one such line above every part)
PARTS.name = (g, s) => { ... };      draws with the kit round its own 0,0 (a row without "place" puts 0,0 at the top left of the screen, so a part may also draw in screen coordinates, e.g. pipes or the background). s = { t: second of the video, k: seconds since its row began, color: hex or undefined (use it for the part's main surfaces when given), colors: LOOK_SHEET.colors, ...the row's "state" values }. No Math.random, no at(), no line(), no g.text in parts.
LOOK_SHEET and TABLE are pure JSON (double quotes, no comments, no trailing commas, no expressions).
ROWS of the TABLE, drawn in the order written (first = farthest back). Three kinds:
 {"part": "name", "as": "the order's part name this is (if different)", "from": TIME, "to": TIME, "place": "placeName", "size": 1, "color": "colourName", "state": {"on": 0, ...}, "changes": [{"at": TIME, "state": {...}, "place": "..", "size": 1.3, "color": "..", "over": 0.4}], "lens": {"target": "placeName", "r": 240}}
     (every field but "part" may be left out. "changes" move smoothly. "lens": the part is drawn inside a round zoom bubble at "place" with a pointer to "target"; inside the bubble draw within -300..300.)
 {"word": "HEAT OUT", "from": TIME, "to": TIME, "place": "placeName"}           a big word
 {"label": "valve", "from": TIME, "to": TIME, "place": "where the word stands", "point": "the thing it names"}
TIME is a string: "start", "end", "6" (line 6 begins), "6.end", "6:squeezes" (that word begins), "6:squeezes+0.5".
Each part name of the order must be drawn under that id (the part's own name, or "as")."""
def base_prompt(way, order):
    head = "Make the whole video of this order yourself, for the drawing kit, using scene(from, to, (g, t) => ...). " if way != "c" else "Make the whole video of this order yourself. "
    tail = "Draw every part named in the order inside g.at({ id }).\n" if way != "c" else ""
    return f"{head}{tail}\n{order}\n# The drawing kit\n{CARD}\n{FORM_FREE if way != 'c' else FORM_FIXED}"

def make(name):
    way, sname = RUNS[name]; R = f"{H}/runs/{name}"; sub = subj(name)
    if os.path.exists(R): shutil.rmtree(R)
    os.makedirs(f"{R}/raw"); order = rd(f"{sub}/ORDER.md")
    if way == "b":
        src = rd(f"{W2}/{'W1a' if name == 'b1' else 'W1b'}/video.js")
        base = (f"Here is a finished, good video made from this order. Rewrite it into the form below so that it looks EXACTLY the same, picture for picture, second for second. Lose nothing, improve nothing.\n\n{order}\n# The drawing kit\n{CARD}\n{FORM_FREE}\n\n# THE VIDEO TO REWRITE\n```js\n{src}```")
    else: base = base_prompt(way, order)
    t = ask(R, "make", "sonnet", base + "\nAnswer with ONLY the blocks.", f"{R}/raw/make.txt"); B = blocks(t, way); F, res = all_faults(R, B, way, sub); hist = [len(F)]; best = (len(F), dict(B), F)
    for k in (1, 2):
        if not best[0]: break
        cur = "".join(f"//== {h}\n{best[1].get(h, '')}\n" for h in heads(way))
        t = ask(R, f"repair{k}", "sonnet", base + f"\n\nHere is your file:\n```js\n{cur}```\nCode checked it and found:\n- {fault_lines(best[2])}\nAnswer with ONLY the block(s) you have to change, each whole, each with its //== heading.", f"{R}/raw/repair{k}.txt")
        if not t: break
        B2 = dict(best[1], **blocks(t, way)); F2, _ = all_faults(f"{R}/try{k}", B2, way, sub); hist.append(len(F2))
        if len(F2) <= best[0]: best = (len(F2), B2, F2)
    B = best[1]; join(R, B, way); res = check(f"{R}/video.js", sub)
    rows = [json.loads(l) for l in open(f"{R}/ledger.jsonl", encoding="utf-8")]
    T = json.loads(rd(f"{sub}/times.json")); secs = T["length"]
    info = {"name": name, "way": way, "subject": sname, "faults": hist, "left": [f"{f['type']}:{f['id']}: {f['msg']}" for f in best[2]][:8], "dollars": sum(x["dollars"] for x in rows), "calls": len(rows),
            "minutes": (max(x["start"] + x["seconds"] for x in rows) - min(x["start"] for x in rows)) / 60, "seconds_of_video": secs,
            "hex_typed_in_drawing": len(re.findall(r"#[0-9a-fA-F]{3,6}\b", B.get(heads(way)[2], ""))), "size": {k: len(v) for k, v in B.items()}}
    wr(f"{R}/run.json", json.dumps(info, indent=1)); print(name, hist, f"${info['dollars']:.3f} {info['minutes']:.1f} min", info["left"][:3], flush=True)

if __name__ == "__main__":
    what, args = sys.argv[1], sys.argv[2:]
    if what == "make":
        with ThreadPoolExecutor(5) as pool:
            for x in [pool.submit(make, a) for a in args]:
                try: x.result()
                except Exception as e: print("RUN FAILED", repr(e), flush=True)
