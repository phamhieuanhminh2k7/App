# What the boxes of engine/flow_tools_talksplit.py do: the short out of a raw talk, by five agents with one work each and code between them (25 December 2026, research/inside the app/breakdown).
#   edit    the Editor: passages (tool cut) and the plan, in a form code can read       lay    the footage, and what is free in every row (code)
#   things  the Thing maker: only the things that are not in the store                  scenes the Scene maker: a table, drawn and measured by code, shown to it once
#   words   Words: the running words; code gives the seconds                            stills three stills a row, for the Eye (an agent of the engine that sends work back)
# The page is made by code out of the tables: page/data.js + engine/kinds/talk/stage/*.js + the store's things. The change logs are measured in the page (window.measure), never told.
# window.measure(t) -> [{kind: face | speaker | view | big | thing | card | word, name, x0, y0, x1, y1, front}], percent of the picture; view: where the whole footage lies on the screen
import collections, concurrent.futures, glob, hashlib, json, os, re, shutil, threading
import bench as B, bench_talk as K, bench_talk_work as TW, bench_work as W, safe, places
from flow import Broke, content, clock
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); KIND = os.path.join(HERE, "kinds", "talk"); STAGE = os.path.join(KIND, "stage"); FPS = 30
COMES = ("cut", "flash", "whip left", "whip right", "whip up", "whip down", "dive", "soft", "block"); HOW = ("full", "beside", "small", "away")
COLUMNS = ("row", "seconds", "sentence", "what the viewer feels", "speaker", "picture", "things", "big word", "stressed word", "comes in", "why this sentence needs it")
class Open(list):
    """no tools, but its text is kept to be read again (engine/flow_work.py turns that off for an agent whose list of tools is empty): it is asked two or three times"""
    def __bool__(self): return True
def text_of(f):
    try:
        with open(f, encoding="utf-8") as h: return h.read()
    except OSError: return ""
form_of = lambda n: text_of(os.path.join(KIND, "split", n + " form.md"))
key = lambda s: re.sub(r"[^a-z0-9]", "", str(s or "").lower())
def has(job, k):
    if k in ("scenes", "words"):                                               # several agents may each make their own rows of one table (form 3): laid together
        L = [c[k] for x in job.used if isinstance(c := job.read(x).get("data"), dict) and isinstance(c.get(k), dict)]
        if len(L) > 1: return {n: r for t in L for n, r in t.items()}
    try: return TW.data(job, k)
    except Broke: return None

# ---------- the store ----------
def known(run):
    """{name: what is told of it}: the head of every THING in the project's store (its about, size in metres, states, colours), and what things.json adds"""
    st = os.path.join(TW.store_of(run) or "?", "things"); out = {}
    for f in sorted(glob.glob(os.path.join(glob.escape(st), "*.js"))):
        for m in re.finditer(r"THING\(\s*(['\"`])(.*?)\1\s*,\s*\{(.*?)(?=\b(?:pictures|parts|objs|make|load|draw)\s*[:(])", text_of(f), re.S): out[m[2]] = re.sub(r"\s+", " ", m[3]).strip(" ,")[:600]
        if (h := re.match(r"\s*(?://[^\n]*\n\s*)*THING\(\s*(['\"`])(.*?)\1", text_of(f))) and h[2] not in out and (m := re.search(r"\{\s*about\s*:(.*?)(?=\b(?:pictures|parts|objs|make|load|draw)\s*[:(])", text_of(f), re.S)): out[h[2]] = re.sub(r"\s+", " ", "about:" + m[1]).strip(" ,")[:900]      # one that is put together by a function: its head stands at the end
        if (m := re.search(r"PICTURE\('(.*?)','(.*?)',.*?(\[[\d., ]+\])\)", text_of(f))): out[m[1]] = f"about:'{m[2]}',size:{m[3]}"
    J = safe.read_json(os.path.join(st, "things.json"), {}) or {}; return {n: out[n] + (f" (made for {J[n]['by']})" if isinstance(J.get(n), dict) and J[n].get("by") else "") for n in out}
def told_things(T, only=None): return "\n".join(f"- {n}: " + (x if isinstance(x, str) else ", ".join(f"{k} {json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v}" for k, v in x.items() if k not in ("name", "file", "files", "by"))) for n, x in T.items() if only is None or key(n) in {key(o) for o in only}) or "(none)"

# ---------- the plan ----------
def split_things(cell):
    """-> ([names out of the store], [(name, what it is)] new ones)"""
    old, new = [], []; cell = re.sub(r"[`*\"]", "", cell or "")
    if re.match(r"\W*(none|nothing|-)?\W*$", cell, re.I): return old, new
    for part in re.split(r"\s*;\s*|\s*,\s*(?=new:)", cell, flags=re.I):
        m = re.match(r"\s*new:\s*([^-–—:]+?)\s*(?:[-–—:]\s*(.+))?$", part, re.I)
        if m: new.append((m[1].strip(), (m[2] or "").strip())); continue
        for x in re.split(r"[,+]", re.sub(r"\([^)]*\)", "", part)):
            x = re.sub(r"\s*[x×]\s*\d+\b|\b\d+\s*[x×]\s*", "", x).strip()
            if x and not re.match(r"none\b", x, re.I): old.append(x)
    return old, new
def rows(t):
    out = []
    for l in (t or "").splitlines():
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if not l.strip().startswith("|") or len(c) < 10 or not re.match(r"\d+$", c[0]): continue
        m = re.search(r"([\d.]+)\s*(?:-|to|–)\s*([\d.]+)", c[1]); r = {"n": int(c[0]), "a": float(m[1]) if m else None, "b": float(m[2]) if m else None, **dict(zip(COLUMNS[2:], c[2:] + [""] * 9))}; s = r["speaker"].lower(); z = re.search(r"\d(?:\.\d+)?", s)
        r["said"] = {"how": next((h for h in HOW if s.startswith(h)), None), "zoom": float(z[0]) if z else 1.0, "side": next((x for x in ("left", "right", "middle") if x in s), "middle"), "push": "push" in s, "cut": "cut out" in s or s.startswith(("beside", "small"))}
        big = r["big word"].strip(" *\"“”"); r["big"] = "" if re.match(r"(none|-|)$", big, re.I) else big; r["stressed"] = "" if re.match(r"\W*(none\b.*|-|)$", r["stressed word"], re.I) else re.sub(r"\s*\(.*\)", "", r["stressed word"]).strip(" *\"“”"); r["comes"] = next((c_ for c_ in sorted(COMES, key=len, reverse=True) if r["comes in"].lower().strip(" *`").startswith(c_)), None); r["old"], r["new"] = split_things(r["things"]); out.append(r)
    return out
def words_in(N, r): return [w for w in N if r["a"] - .001 <= (w[1] + w[2]) / 2 < r["b"] + .001]
def bad_plan(t, cut, T):
    if not cut: return ["no cut was tried yet: the plan stands on the last cut you tried (tool cut)"]
    R, long, bad, at = rows(t), cut["seconds"], [], 0.0; names = {key(n) for n in T} | {key(n) for r in R for n, _ in r["new"]}; new = {key(n) for r in R for n, _ in r["new"]}
    if not K.SHORTEST <= long <= K.LONGEST: bad.append(f"the short is {long:.1f} s long; 45 to 60 seconds are wanted")
    if not R: return bad + ["there is no table with rows like | 1 | 0.00-2.40 | ... |, eleven columns"]
    for r in R:
        n = r["n"]
        if r["a"] is None or r["b"] <= r["a"]: bad.append(f"row {n}: the seconds cannot be read (from-to)"); continue
        if abs(r["a"] - at) > .35: bad.append(f"row {n} begins at {r['a']:.2f}, the row before it ended at {at:.2f}: the rows follow each other without a hole")
        at = r["b"]
        if not r["said"]["how"]: bad.append(f"row {n}: speaker is one of: full 1.20 left (or middle, right), beside left, small right, away")
        if not r["comes"]: bad.append(f"row {n}: comes in is one of: " + ", ".join(COMES))
        for x in r["old"]:
            if key(x) not in names and key(x.rstrip("s")) not in names: bad.append(f"row {n}: there is no thing \"{x}\" in the store. Use a name from the list, or write new: name - what it is, how big in metres, its material")
        for x, about in r["new"]:
            if len(about) < 12 and not any(key(x) == key(y) and len(z) >= 12 for q in R for y, z in q["new"]): bad.append(f"row {n}: say of the new thing \"{x}\" what it is, how big in metres, and its material")
        if r["big"]:
            H = "".join(key(w[0]) for w in words_in(cut["words"], r))
            if key(r["big"]) not in H: bad.append(f"row {n}: the big word \"{r['big']}\" is not spoken in this row (spoken there: {' '.join(w[0] for w in words_in(cut['words'], r)) or 'nothing'})")
        if not r["picture"] or not r["why this sentence needs it"]: bad.append(f"row {n}: picture and why may not be empty")
    if abs(at - long) > .4: bad.append(f"the last row ends at {at:.2f}, the short at {long:.2f}")
    if len(new) > 2: bad.append(f"{len(new)} new things are too many: two at most, better none")
    return bad[:14]
FORM = ("\n\nWhen the cut stands and you know every moment, answer with the plan and nothing else, in this form:\n=== plan ===\nTitle: ...\nThe thought: one sentence, what a stranger takes away\nThe feeling: one sentence, from the first second to the last\n| " + " | ".join(COLUMNS) + " |\n(one line a moment, its number first; seconds of the short, from-to, without a hole from 0 to the end; a cell never holds the sign |)\n"
        "Four columns are read by code and have a fixed form:\n- speaker: `full 1.20 left` = the footage fills the picture, 1.20 times enlarged (1.0 to 1.6), his head left of the middle (left, middle or right); add `push` for a slow push in, `cut out` where a thing or a big word stands BEHIND him. `beside left` = he stands cut out in black and white on the page, large, at that side. `small right` = the same, small. `away` = the picture takes the whole.\n"
        "- things: names out of the store's list with their number, like `chair x8 (one blue)`, parted by commas; or `new: name - what it is, how big in metres, its material`; or none. At most two new things in the whole short, better none.\n- big word: the one large word (or two, three) that stands in the picture as a thing, spoken in this row; or none. About every third row has one.\n- comes in: how the row begins: " + ", ".join(COMES) + ". (dive: from very near and blurred, for a page; whip: the camera is torn away; soft: melts over; block: a white block is wiped.)\n"
        "What stays the same: two or three lines\nSounds: none, or one line each: - <name of the sound> at <second>\nMusic: none, or <name of the music>")
def examples(heard=""):
    """three rows of each of two plans that were good: how exact a row is. Never the plan of this very talk"""
    said = key(re.sub(r"[\d.]+-[\d.]+  ", "", heard))
    out = []
    for v, want in (("two_astronauts", (3, 7, 16)), ("daniel_speaks", (3, 5, 20))):
        t = text_of(os.path.join(APP, "research", "inside the app", "talk", "capture", v, "plan.md"))
        if said and sum(len(k) > 9 and k in said for k in [key((l.strip("|").split("|") + [""] * 3)[2]) for l in t.splitlines() if l.startswith("|")]) > 2: continue
        out += [f"- {c[2]} ({c[1]} s): {c[5]}" for l in t.splitlines() if l.startswith("|") and (c := [x.strip() for x in l.strip().strip("|").split("|")])[0].isdigit() and int(c[0]) in want and len(c) > 6]
    return "HOW EXACT THE COLUMN picture IS, from two other shorts (their subject, their things and their words are theirs: do not take them over)\n" + "\n".join(out) if out else ""
def edit(job, maker):
    import flow_work as FW
    t = TW.data(job, "talk"); d = K.root(job.run.name, "editor"); TW.bench_of(job, d, {"video": t["film"], "words": t["words"], "views": t["views"], "seconds": t["seconds"], "fps": FPS, "w": t["w"], "h": t["h"]}); T = known(job.run); before = next((job.earlier(g) for g in job.gives if job.run.Q[g]["gate"]), None); C = safe.read_json(os.path.join(d, "cut.json"))
    text = FW.own_things(job.agent) + [FW.told(job.run.Q[x], job.read(x)) for x in job.used] + ["THE STORE: THINGS THAT ARE DRAWN AND READY (name: what is known of it)\n" + told_things(T), examples("\n".join(job.read(x)["text"] for x in job.used))]
    if before and not before.get("none"): text.append("YOUR PLAN AS IT STANDS\n" + before["text"])
    elif C: text.append(f"YOU WERE BROKEN OFF. The last cut you tried: {json.dumps([{'from': p['s'], 'to': p['e']} for p in C['passages']])}.")
    text += TW.notes(job) + ["YOUR JOB NOW: " + ("change the plan (and the cut, if the note touches it) as the note says; what it does not touch stays." if job.notes else "choose the passages and write the plan of the short.") + FORM]; w, over = W.hands(job, maker, d, ["talk", "words", "cut", "sounds"], 60)
    try:
        said = maker.talk(job, w, "\n\n".join(x for x in text if x))
        for k in range(5):
            plan = re.split(r"=== ?plan ?===", said)[-1].strip(); C = safe.read_json(os.path.join(d, "cut.json")); bad = bad_plan(plan, C, T)
            if not bad: break
            if k == 4: raise Broke("the plan could not be used after five tries: " + "; ".join(bad[:3]))
            said = maker.talk(job, w, "The plan cannot be used yet:\n- " + "\n- ".join(bad) + "\nGive the whole plan again in the same form.")
    finally: over.set(); w.close()
    head = f"The short: {C['seconds']:.2f} s, out of the talk " + ", ".join(f"{clock(p['s'])}-{clock(p['e'])}" for p in C["passages"]) + "\n\n"
    return {**{g: content(plan, [], {"cut": C, "plan": coded(plan)}) if "plan" in (job.run.Q[g]["name"] + g).lower() else content(head + K.spoken(C["words"]), [], {"cut": C}) for g in job.gives}, "said": f"{C['seconds']:.1f} s, {len(rows(plan))} moments"}
def coded(plan):
    """for the older boxes (tk_lay, tk_edge), which look for the words "cut out": he is cut out wherever he stands on a page"""
    return re.sub(r"^(\|\s*\d+\s*\|[^|]*\|[^|]*\|[^|]*\|\s*(?:beside|small)(?:(?!cut out)[^|])*?)\s*\|", r"\1, cut out |", plan, flags=re.M | re.I)

# ---------- the footage, and what is free in it ----------
def lay(job, maker):
    out = TW.lay(job, maker); d = K.root(job.run.name, "maker"); S = K.setup(d); R = rows(TW.data(job, "plan")); job.tell("Measures where he stands in every row"); M = measures(d, S, R, job); safe.write_json(os.path.join(d, "measures.json"), M)
    text = (f"The footage of the short: {S['seconds']:.2f} s, {S['w']} x {S['h']}. All places in percent of the footage as it was filmed (a view that is enlarged spreads them), x from the left, y from the top.\n" + "\n".join(told_measure(m) for m in M["rows"]))
    return {**{g: content(text, [], {"home": d, "measures": M}) for g in job.gives}, "said": out.get("said", "")}
def told_measure(m): b = lambda q: f"x{q[0]:.0f}-{q[2]:.0f} y{q[1]:.0f}-{q[3]:.0f}"; return f"Row {m['row']} | {m['a']:.2f}-{m['b']:.2f} | face " + (" and ".join(map(b, m["faces"])) or "none found") + " | he fills " + (b(m["speaker"]) if m["speaker"] else "?") + " | free: " + ("; ".join(f"{b(q)} ({q[4]})" for q in m["free"]) or "nothing large")
def measures(d, S, R, job=None):
    """for every row at three seconds: faces, the outline of the speaker on a grid of 5 percent, the free fields; and the black bars of the footage"""
    import numpy as np
    from PIL import Image
    n = int(round(S["seconds"] * FPS)); w, h = S["w"], S["h"]; pick = {r["n"]: [min(n - 1, round(t * FPS)) for t in (r["a"] + min(.4, (r["b"] - r["a"]) / 4), (r["a"] + r["b"]) / 2, r["b"] - min(.3, (r["b"] - r["a"]) / 4))] for r in R}; F = sorted({f for L in pick.values() for f in L})
    try: K.cut_out(d, F, 300, "quick", "measure", job)
    except B.No: pass
    out, P = [], {f: os.path.join(d, "footage", f"f{f + 1:05d}.jpg") for f in F}; G = {f: np.asarray(Image.open(p).convert("L").resize((w // 4, h // 4)), np.float32) for f, p in P.items() if os.path.isfile(p)}
    top = lambda A: next((i for i, x in enumerate(A) if x > 14), 0); cols = np.max([g.mean(0) for g in G.values()], 0) if G else np.full(w // 4, 99); lines = np.max([g.mean(1) for g in G.values()], 0) if G else np.full(h // 4, 99); trim = [top(cols) * 4, top(lines) * 4, w - top(cols[::-1]) * 4, h - top(lines[::-1]) * 4]
    if trim[2] - trim[0] < w * .6 or trim[3] - trim[1] < h * .6: trim = [0, 0, w, h]
    for r in R:
        O = np.zeros((20, 20), bool); L = pick[r["n"]]; faces = {}
        for f in L:
            q = os.path.join(d, "measure", f"f{f + 1:05d}.png")
            if os.path.isfile(q): O |= np.asarray(Image.open(q).getchannel("A").resize((20, 20), Image.BOX)) > 40
            near = min(S["faces"], key=lambda x: abs(x[0] - f / FPS), default=None)
            for i, (x, y, a, b) in enumerate(near[1:] if near and abs(near[0] - f / FPS) < .6 else []): q = [100 * x / w, 100 * y / h, 100 * (x + a) / w, 100 * (y + b) / h]; o = faces.get(i, q); faces[i] = [min(o[0], q[0]), min(o[1], q[1]), max(o[2], q[2]), max(o[3], q[3])]
        for x0, y0, x1, y1 in faces.values(): O[max(0, int(y0 / 5)):int(y1 / 5) + 1, max(0, int(x0 / 5)):int(x1 / 5) + 1] = True
        mid = G.get(L[1]); free = []
        for q in fields(O):
            g = mid[int(q[1] / 100 * h / 4):int(q[3] / 100 * h / 4), int(q[0] / 100 * w / 4):int(q[2] / 100 * w / 4)] if mid is not None else None; free.append([*q, ("dark" if g.mean() < 80 else "bright" if g.mean() > 165 else "middle") + (", calm" if g.std() < 22 else ", busy") if g is not None and g.size else "?"])
        y, x = np.where(O); out.append({"row": r["n"], "a": r["a"], "b": r["b"], "faces": list(faces.values()), "speaker": [int(x.min()) * 5, int(y.min()) * 5, int(x.max()) * 5 + 5, int(y.max()) * 5 + 5] if len(x) else None, "outline": ["".join("#" if c else "." for c in l) for l in O], "free": free})
    return {"trim": trim, "rows": out}
def fields(O, most=3, least=(4, 3)):
    """the largest empty rectangles of a grid of 20 x 20, in percent, each clear of the ones before it"""
    O = O.copy(); out = []
    for _ in range(most):
        best = None
        for y0 in range(20):
            clear = [True] * 20
            for y1 in range(y0, 20):
                clear = [c and not O[y1][x] for x, c in enumerate(clear)]; x = 0
                while x < 20:
                    if not clear[x]: x += 1; continue
                    z = x
                    while z < 20 and clear[z]: z += 1
                    if z - x >= least[0] and y1 - y0 + 1 >= least[1] and (best is None or (z - x) * (y1 - y0 + 1) > best[0]): best = ((z - x) * (y1 - y0 + 1), x, y0, z, y1 + 1)
                    x = z
        if not best: break
        _, a, b, c, e = best; out.append([a * 5, b * 5, c * 5, e * 5]); O[b:e, a:c] = True
    return out

def home_of(job):
    """the short's folder. When an agent is tested on a finished video (the app's own test, another branch of the project): a folder of its own beside it, that shares footage and cut-outs, so the finished film's page stays as it is"""
    d = TW.data(job, "home")
    if not job.run.d.get("testing"): return d
    to = K.root(f"{os.path.basename(os.path.dirname(d))}, tested on {job.run.d.get('branch')}", "maker"); import _winapi
    for x in os.listdir(d):
        a, b = os.path.join(d, x), os.path.join(to, x)
        if x in ("footage", "cutout") and not os.path.isdir(b): _winapi.CreateJunction(a, b)
        elif os.path.isfile(a) and x.endswith((".json", ".wav")) and not os.path.isfile(b): shutil.copyfile(a, b)
    os.makedirs(os.path.join(to, "page"), exist_ok=True); shutil.copyfile(os.path.join(d, "page", "talk.js"), os.path.join(to, "page", "talk.js")); return to
# ---------- the page, made by code ----------
SCRIPTS = ("talk.js", "data.js", "gl.js", "geo.js", "text.js", "map.js", "thing.js")
def tables(d): T = safe.read_json(os.path.join(d, "tables.json"), {}) or {}; return T.get("scenes") or {}, T.get("words") or {}
def page(run, d, plan, scenes=None, words=None):
    """writes what changed of the page: the same tables give the same page, and nothing is filmed twice"""
    s, w = tables(d); scenes, words = s if scenes is None else scenes, w if words is None else words; safe.write_json(os.path.join(d, "tables.json"), {"scenes": scenes, "words": words}); p = os.path.join(d, "page"); os.makedirs(os.path.join(p, "things"), exist_ok=True); st = os.path.join(TW.store_of(run) or "?", "things"); T = known(run); M = safe.read_json(os.path.join(d, "measures.json"), {}) or {}
    def put(name, t):
        f = os.path.join(p, name)
        if text_of(f) != t: safe.write_text(f, t)
    for src, to in [(f, os.path.basename(f)) for f in glob.glob(os.path.join(glob.escape(STAGE), "*.js"))] + [(f, "things/" + os.path.relpath(f, st).replace("\\", "/")) for f in glob.glob(os.path.join(glob.escape(st), "**", "*.*"), recursive=True) if f.lower().endswith((".js", ".png", ".jpg")) and not os.path.basename(f).startswith("catalogue")]:
        f = os.path.join(p, to)
        if not os.path.isfile(f) or os.path.getsize(f) != os.path.getsize(src) or os.path.getmtime(f) < os.path.getmtime(src): os.makedirs(os.path.dirname(f), exist_ok=True); shutil.copyfile(src, f)
    R = rows(plan); js = lambda x: json.dumps(x, ensure_ascii=False)
    put("data.js", "// Written by the app out of the plan and the tables.\nconst PLAN=[\n" + ",\n".join(js({"n": r["n"], "a": r["a"], "b": r["b"], "sentence": r["sentence"], "speaker": {**r["said"], **((scenes.get(str(r["n"])) or {}).get("view") or {})}, "comes": (scenes.get(str(r["n"])) or {}).get("comes") or r["comes"], "big": r["big"], "stressed": r["stressed"]}) for r in R) + "];\nconst SCENES={\n" + ",\n".join(f"{js(k)}:{js(v)}" for k, v in sorted(scenes.items(), key=lambda x: int(x[0]))) + "};\nconst WORDS={\n" + ",\n".join(f"{js(k)}:{js(v)}" for k, v in sorted(words.items(), key=lambda x: int(x[0]))) + "};\nconst INFO=" + js({"trim": M.get("trim"), "names": list(T)}) + ";\n")
    L = [x for x in SCRIPTS if x in ("talk.js", "data.js") or os.path.isfile(os.path.join(STAGE, x))] + ["play.js"]; S = K.setup(d); w_, h_ = S["w"], S["h"]
    put("index.html", f"<!doctype html><meta charset=utf-8><meta name=\"camera\" content=\"gpu\"><style>html,body{{margin:0;background:#000;overflow:hidden;width:{w_}px;height:{h_}px}}canvas{{position:absolute;left:0;top:0;width:{w_}px;height:{h_}px}}</style><body>\n" + "".join(f"<script src=\"{x}\"></script>" for x in L))
def camera(d, at=(), measure=()):
    """-> ({second: file}, {second: boxes}, what the page said). Broke when the page does not run"""
    F = {t: max(0, min(int(K.setup(d)["seconds"] * FPS) - 1, round(t * FPS))) for t in at}; P, said, M = {}, [], []
    try:
        with safe.heavy("drawing stills", sort="stills"):
            if F: P, said, _, _ = B.mine(d, list(F.values()))
            if measure: r = B.camera(d, B.index(d), [], measure=[round(t, 3) for t in measure], wait=300); M = r.get("measured") or []; said += [x for x in r["said"] if x not in said]
    except B.No as e: raise Broke(f"the page made out of the tables did not run: {e}")
    B.tidy(d, 4); return {t: P[f] for t, f in F.items()}, dict(zip(measure, M)), said
box = lambda q: [q["x0"], q["y0"], q["x1"], q["y1"]]; cross = lambda a, b: max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1])); area = lambda a: max(.01, a[2] - a[0]) * max(.01, a[3] - a[1])
times = lambda r: (r["a"] + min(.5, (r["b"] - r["a"]) / 3), (r["a"] + r["b"]) / 2, r["b"] - min(.15, (r["b"] - r["a"]) / 5))
def change_log(R, M, kinds):
    """one line a row: what is seen where, from when to when, out of the measured boxes"""
    out = []
    for r in R:
        G = collections.OrderedDict()
        for t in times(r):
            for q in M.get(t) or []:
                if q.get("kind") in kinds and q["x1"] > 0 and q["x0"] < 100 and q["y1"] > 0 and q["y0"] < 100: g = G.setdefault((q["kind"], str(q.get("name") or "")), [t, t, *box(q)]); g[1] = t; g[2:] = [min(g[2], q["x0"]), min(g[3], q["y0"]), max(g[4], q["x1"]), max(g[5], q["y1"])]
        out.append(f"Row {r['n']} | {r['a']:.2f}-{r['b']:.2f} | " + ("; ".join(f"{k} {n!r} x{g[2]:.0f}-{g[4]:.0f} y{g[3]:.0f}-{g[5]:.0f}" + ("" if g[0] <= times(r)[0] and g[1] >= times(r)[2] else f" ({g[0]:.1f}-{g[1]:.1f} s)") for (k, n), g in G.items()) or "nothing drawn"))
    return "\n".join(out)
def scene_faults(R, M):
    out = []
    for r in R:
        seen = {}
        for t in times(r):
            Q = M.get(t) or []; face = [box(q) for q in Q if q["kind"] == "face"]
            for q in Q:
                b, k = box(q), q["kind"]; n = f"{k} {q.get('name') or ''}".strip()
                if k in ("big", "card") and (b[0] < -2 or b[1] < -2 or b[2] > 102 or b[3] > 102) and t == times(r)[1]: seen.setdefault(f"the {n} stands partly outside the picture (x{b[0]:.0f}-{b[2]:.0f} y{b[1]:.0f}-{b[3]:.0f})", t)
                if k in ("big", "thing", "card") and q.get("front") and any(cross(b, [f[0], f[1] - .35 * (f[3] - f[1]), f[2], f[3]]) > .06 * area(f) for f in face): seen.setdefault(f"the {n} lies over a face (forehead and hair count)", t)
                if k == "big" and not q.get("front") and any(cross(b, f) > .55 * area(b) for f in face): seen.setdefault(f"the {n} is mostly hidden behind the head", t)
        T = [box(q) for t in times(r)[1:] for q in M.get(t) or [] if q["kind"] == "thing"]
        if T and not any(cross(b, [0, 0, 100, 100]) > .3 * area(b) for b in T): seen["no thing of this row is inside the picture from its middle on"] = times(r)[1]
        out += [f"row {r['n']}, {t:.1f} s: {x}" for x, t in seen.items()]
    return out
def sheet(d, cells, cols, w, what): return B.jpg(d, B.board([cells[i:i + cols] for i in range(0, len(cells), cols)], cols, w), what)
def sheets(d, cells, what):
    S = K.setup(d); up = S["h"] > S["w"]; cols, per, w = (6, 12, 250) if up else (3, 12, 500); return [sheet(d, cells[k:k + per], min(cols, len(cells[k:k + per])), w, what) for k in range(0, len(cells), per)]

# ---------- answers ----------
def json_of(t):
    """the JSON in an answer, with the faults models make in it: a fence round it, a comma too many"""
    t = re.sub(r"```\w*", "", t or ""); a = min((i for i in (t.find("["), t.find("{")) if i >= 0), default=-1); b = max(t.rfind("]"), t.rfind("}"))
    if a < 0 or b <= a: raise ValueError("there is no JSON in the answer")
    t = t[a:b + 1]
    try: return json.loads(t)
    except ValueError as e:
        try: return json.loads(re.sub(r",\s*([\]}])", r"\1", re.sub(r"(?m)^\s*//.*$", "", t)))
        except ValueError: raise ValueError(f"the JSON cannot be read: {e}")
def by_row(x):
    if isinstance(x, dict) and "row" in x: x = [x]
    if isinstance(x, dict) and isinstance(x.get("rows"), list): x = x["rows"]
    if isinstance(x, list): return {str(int(v["row"])): {k: q for k, q in v.items() if k != "row"} for v in x if isinstance(v, dict) and str(v.get("row", "")).strip().isdigit()}
    return {str(int(k)): v for k, v in x.items() if str(k).strip().isdigit()}
def of_rows(job, R):
    """which rows a note or a fault speaks of: by its second, or by "row 7" in its words; none named = all"""
    P = [(p.get("at"), f"{p.get('problem') or p.get('text') or ''} {p.get('fix') or ''}") for p in [*job.problems, *job.notes]]; hit = set()
    for at, t in P:
        N = {int(x) for m in re.finditer(r"\brows?\s+([\d, and]+)", t, re.I) for x in re.findall(r"\d+", m[1])} & {r["n"] for r in R}
        if not N and at is not None: N = {r["n"] for r in R if r["a"] <= float(at) < r["b"]}
        if not N: return {r["n"] for r in R}
        hit |= N
    return hit
def told_faults(job): return "\n\n".join(["SOMEBODY WHO SAW THE STILLS FOR THE FIRST TIME SENDS THIS BACK\n" + "\n".join("- " + (f"at {p['at']} s: " if p.get("at") is not None else "") + str(p["problem"]) + (f" What to do: {p['fix']}" if p.get("fix") else "") for p in job.problems)] * bool(job.problems) + TW.notes(job))
def talk_of(job, maker, folder, turns=12): d = K.root(job.run.name, folder); w, over = W.hands(job, maker, d, Open(), turns); return d, w, over
def asked_until(job, maker, w, text, pics, read, most=2):
    """asks, reads, sends exact faults back. read(answer) -> (result, faults)"""
    said = maker.talk(job, w, text, pics)
    for k in range(most + 1):
        try: out, bad = read(said)
        except (ValueError, KeyError, TypeError, AttributeError) as e: out, bad = None, [str(e)[:300]]
        if not bad or k == most: break
        said = maker.talk(job, w, "Code cannot use this yet:\n- " + "\n- ".join(bad[:16]) + "\nGive only the rows you correct, in the same form.")
    if out is None: raise Broke("the answer could not be read: " + "; ".join(bad[:3]))
    return out, bad
def plan_told(R, N, only=None): return "\n".join(f"Row {r['n']} | {r['a']:.2f}-{r['b']:.2f} | speaker: {r['speaker']} | {r['picture']} | things: {r['things'] or 'none'} | big word: {r['big'] or 'none'} | stressed: {r['stressed'] or 'none'} | feels: {r['what the viewer feels']}\n   words: " + (" ".join(f"{w[0]}@{w[1]:.2f}" for w in words_in(N, r)) or "(silence)") for r in R if only is None or r["n"] in only)

# ---------- the Thing maker ----------
def things(job, maker):
    run = job.run; R, T = rows(TW.data(job, "plan")), known(run); want = {}
    for r in R:
        for n, about in r["new"]:
            if key(n) not in {key(x) for x in T} and len(about) >= len(want.get(n, "")): want[n] = about
    again = {n: "" for n in T if any(key(n) in key(str(p.get("item") or "") + str(p.get("problem") or p.get("text"))) for p in [*job.problems, *job.notes])} if job.problems or job.notes else {}
    if not want and not again:
        n = sorted({x for r in R for x in r["old"]}); return {**{g: content("Nothing new is needed. Out of the store: " + (", ".join(n) or "nothing"), [], {"made": []}) for g in job.gives}, "said": "Nothing new is needed"}
    st = os.path.join(TW.store_of(run), "things"); form = form_of("thing") or text_of(os.path.join(STAGE, "thing.js"))[:9000] + "\n\nAN EXAMPLE\n" + "\n".join(text_of(os.path.join(KIND, "things", x + ".js"))[:2500] for x in ("cup", "round table")); made, files, lock = [], [], threading.Lock()
    def one(n, about):
        name = re.sub(r"[^a-z0-9]+", " ", n.lower()).strip(); f = os.path.join(st, name + ".js"); old = text_of(f); d, w, over = talk_of(job, maker, os.path.join("things")); where = [f"row {r['n']}: {r['picture']}" for r in R if any(key(x) == key(n) for x, _ in r["new"]) or n in r["old"]]; look = {}
        def read(t):
            code = re.sub(r"^\s*```\w*\s*|\s*```\s*$", "", t.strip()); i = code.find("THING(")
            if i < 0: raise ValueError("the answer holds no THING('name', {...})")
            code = re.sub(r"THING\(\s*(['\"`]).*?\1", lambda m: f"THING({json.dumps(name)}", code[i:], count=1); safe.write_text(f, code + "\n"); P, bad = alone(job, d, st, name); look["p"] = P; return code, bad
        try:
            text = f"THE FORM\n{form}\n\nTHE THING: {n}\n{about or 'It is in the store already and has to be corrected.'}\nWHERE IT IS SEEN\n" + "\n".join(where[:6]) + (f"\n\nITS CODE AS IT IS\n{old}\n\n{told_faults(job)}" if old else "") + f"\n\nYOUR JOB NOW: write THING({json.dumps(name)}, ...). Answer with the code only."
            code, bad = asked_until(job, maker, w, text, (), read)
            if look.get("p"):
                said = maker.talk(job, w, "This is your thing as the film's light shows it. Look at it as a stranger: is it known in half a second, solid, whole, right in its proportions? If it is good, answer: good. Else give the whole code again.", look["p"])
                if "THING(" in said:
                    try: code, bad = read(said)
                    except ValueError: pass
        finally: over.set(); w.close()
        if bad:
            safe.write_text(f, old) if old else os.path.isfile(f) and os.remove(f); raise Broke(f"the thing \"{n}\" could not be drawn: {bad[0][:200]}")
        with lock:
            L = safe.read_json(os.path.join(st, "things.json"), {}) or {}; L[name] = {**(L.get(name) or {}), "by": run.title(), **({"about": about} if about else {})}; safe.write_json(os.path.join(st, "things.json"), L); made.append(name); files.extend(save(d, name, look.get("p") or []))
    with concurrent.futures.ThreadPoolExecutor(3) as X: list(X.map(lambda x: one(*x), {**want, **again}.items()))
    return {**{g: content("Made now, and in the store from now on: " + ", ".join(made), files, {"made": made}) for g in job.gives}, "said": "made: " + ", ".join(made)}
def save(d, name, P):
    out = []
    for k, p in enumerate(P):
        f = os.path.join(d, f"{name} {k + 1}.jpg")
        with open(f, "wb") as h: h.write(p)
        out.append(f)
    return out
def alone(job, d, st, name):
    """the thing by itself, lit, on paper (engine/kinds/talk/things/catalogue.py) -> (pictures, faults)"""
    import importlib.util
    s = importlib.util.spec_from_file_location("talk_catalogue", os.path.join(KIND, "things", "catalogue.py")); c = importlib.util.module_from_spec(s); s.loader.exec_module(c)
    try:
        with safe.heavy("drawing a thing", sort="stills"): im, said = c.sheet([name], st)[:2]
    except B.No as e: return [], [str(e)[:500]]
    bad = [x for x in said if x.startswith(("error", "BROKE"))]; from PIL import Image; return ([] if bad else [B.jpg(d, Image.open(im), "thing")]), bad[:3]

# ---------- the Scene maker ----------
def forms(): return safe.read_json(os.path.join(STAGE, "forms.json"), {}) or {}
def scene_bad(S, R, T):
    """what of a table code cannot draw. forms.json: {"keys": [...], "worlds": [...], "verbs": [...]} (lists, or objects whose keys count)"""
    F, bad = forms(), []; A = {str(r["n"]): r for r in R}; names = {key(n): n for n in T}; verbs = {str(v).lower() for v in F.get("verbs") or []}
    for n, s in S.items():
        r = A.get(n)
        if not r: bad.append(f"row {n} is not in the plan"); continue
        if not isinstance(s, dict): bad.append(f"row {n}: a row is an object"); continue
        if F.get("keys") and (x := [k for k in s if k not in F["keys"]]): bad.append(f"row {n}: unknown: {', '.join(x)}. A row knows: {', '.join(F['keys'])}")
        if F.get("worlds") and s.get("world") and s["world"] not in F["worlds"]: bad.append(f"row {n}: world is one of {', '.join(F['worlds'])}")
        when = lambda t, what: bad.append(f"row {n}: {what} at {t} s lies outside the row ({r['a']:.2f}-{r['b']:.2f}); seconds are seconds of the short") if isinstance(t, (int, float)) and not r["a"] - .6 <= t <= r["b"] + .3 else None
        for q in s.get("things") or []:
            t = str(q["letters"]) if q.get("letters") else names.get(key(q.get("thing"))) or names.get(key(str(q.get("thing")).rstrip("s")))
            if not t: bad.append(f"row {n}: there is no thing \"{q.get('thing')}\"; there are: {', '.join(T)}"); continue
            if not q.get("letters"): q["thing"] = t
            for x in q.get("acts") or []:
                if not isinstance(x, list) or len(x) < 2 or not isinstance(x[0], str): bad.append(f"row {n}, {t}: an act is [\"verb\", second, {{...}}]"); continue
                if verbs and x[0].lower() not in verbs: bad.append(f"row {n}, {t}: there is no verb \"{x[0]}\"; there are: {', '.join(sorted(verbs))}")
                when(x[1], f"{t} {x[0]}")
        for q in [s["big"]] if isinstance(s.get("big"), dict) else s.get("big") or []:
            if isinstance(q, dict): when(q.get("at"), "the big word")
        for q in s.get("cards") or []:
            if isinstance(q, dict): when(q.get("at"), "a card")
    return bad
def scenes(job, maker):
    import flow_work as FW
    run = job.run; plan = TW.data(job, "plan"); d = home_of(job); N = safe.read_json(K.setup(d)["words"], []); R, T = rows(plan), known(run); had = None if job.run.d.get("testing") else next((c for g in job.gives if (c := job.earlier(g)) and (c.get("data") or {}).get("scenes") is not None), None); S = dict((had or {}).get("data", {}).get("scenes") or {}); fix = bool(job.problems or job.notes); M = safe.read_json(os.path.join(d, "measures.json"), {}) or {}
    todo = {r["n"] for r in R}
    if had and not job.again:                                                  # asked again: only the rows it is about, or whose plan is another one now
        was = {r["n"]: r for r in rows((had["data"] or {}).get("plan") or "")}; todo = {r["n"] for r in R if {k: v for k, v in r.items()} != was.get(r["n"])} | (of_rows(job, R) if fix else set()); S = {k: v for k, v in S.items() if int(k) in {r["n"] for r in R}}
        if not todo: return {"said": "Nothing of it changes"}
    head = ["THE FORM OF YOUR ANSWER\n" + form_of("scene"), "THE THINGS IN THE STORE\n" + told_things(T, None if len(T) < 40 else [x for r in R for x in r["old"] + [n for n, _ in r["new"]]]), f"THE PICTURE is {K.setup(d)['w']} x {K.setup(d)['h']}.", "THE PLAN\n" + "\n".join(plan.splitlines()[:3]) + "\n" + plan_told(R, N, None if not had or len(todo) > len(R) / 2 else {n + k for n in todo for k in (-1, 0, 1)}), "WHERE THE SPEAKER IS IN THE BARE FOOTAGE\n" + "\n".join(told_measure(m) for m in M.get("rows", []) if m["row"] in todo)]
    if had: head.append("YOUR TABLE AS IT IS, THE ROWS CONCERNED\n" + json.dumps([{"row": int(k), **v} for k, v in S.items() if int(k) in todo], ensure_ascii=False))
    pics, L = [], [r for r in R if r["n"] in todo]
    if fix: head.append(told_faults(job)); P, X, _ = camera(d, [t for r in L for t in times(r)[1:]][:24]); pics = sheets(d, [(P[t], f"row {r['n']}, {t:.1f} s") for r in L for t in times(r)[1:] if t in P], "scenes"); head.append("You see these rows as they are now.")
    head.append("YOUR JOB NOW: " + ("change only what this touches, and give only the rows you change" if had else "make the table for all rows of the plan that need one") + ". Answer with the JSON only: a list of rows, each with \"row\".")
    folder, w, over = talk_of(job, maker, "scenes")
    def read(t): x = by_row(json_of(t)); bad = scene_bad(x, R, T); S.update({k: v for k, v in x.items() if any(str(r["n"]) == k for r in R) and isinstance(v, dict)}); return S, bad or scene_bad(S, R, T)
    try:
        _, bad = asked_until(job, maker, w, "\n\n".join(head), pics, read)
        for k in (0, 1):                                                       # drawn, measured, shown once; then once more only when code finds a fault
            for tries in (0, 1):
                page(run, d, plan, S); L = [r for r in R if r["n"] in todo and str(r["n"]) in S]; job.tell("Draws the rows and measures them")
                try: P, _, said = camera(d, [r["a"] + (r["b"] - r["a"]) * q for r in L for q in (.45, .85)] if not k else []); _, X, _ = camera(d, (), [t for r in R for t in times(r)]); break
                except Broke as e:
                    if tries: raise
                    read(maker.talk(job, w, f"The page made out of your table did not run: {str(e)[:700]}\nGive only the rows you correct."))
            if k: break
            wrong = [x for x in scene_faults(R, X) if int(re.search(r"\d+", x)[0]) in todo] + [f"the page said: {x}" for x in said if x.startswith(("error", "warning"))][:4]; pics = sheets(d, [(P[t], f"row {r['n']}, {t:.1f} s") for r in L for q in (.45, .85) for t in [r["a"] + (r["b"] - r["a"]) * q] if t in P], "scenes")
            a = maker.talk(job, w, "This is what your table gives, two stills a row, without the running words. Measured places (percent of the picture):\n" + change_log([r for r in R if r["n"] in todo], X, ("face", "big", "thing", "card")) + ("\n\nCode found:\n- " + "\n- ".join(wrong[:20]) if wrong else "") + "\n\nLook at every row as a stranger, against the plan. Give only the rows you change, in the same form, or [] when all is good.", pics)
            try: x = by_row(json_of(a))
            except ValueError: x = {}
            if not x: break
            was = dict(S); S.update({n: v for n, v in x.items() if isinstance(v, dict)}); bad = scene_bad(S, R, T)
            if bad:
                try: S.update(by_row(json_of(maker.talk(job, w, "Code cannot use this yet:\n- " + "\n- ".join(bad[:12]) + "\nGive only the rows you correct."))))
                except ValueError: pass
                for n in {re.search(r"row (\d+)", b)[1] for b in scene_bad(S, R, T) if re.search(r"row (\d+)", b)}: S[n] = was[n] if n in was else S.pop(n, None) or {}
    finally: over.set(); w.close()
    S = {k: v for k, v in S.items() if v}; log = change_log(R, X, ("face", "speaker", "big", "thing", "card")); left = scene_faults(R, X); out = {}
    for g in job.gives: out[g] = content(log + ("\n\nCode still finds:\n- " + "\n- ".join(left) if left else ""), [], {"log": log}) if "log" in (run.Q[g]["name"] + g).lower() else content("\n".join(f"Row {k}: {json.dumps(v, ensure_ascii=False)}" for k, v in sorted(S.items(), key=lambda x: int(x[0]))), [], {"home": d, "scenes": S, "plan": plan})
    return {**out, "said": f"{len(S)} rows drawn" + (f", {len(left)} faults left" if left else "")}

# ---------- Words ----------
def standing(s):
    """the words a scene shows by itself"""
    s = s or {}; B_ = s.get("big") or []; B_ = [B_] if isinstance(B_, dict) else B_; out = [str(b.get("text") or "") for b in B_ if isinstance(b, dict)]
    for q in s.get("things") or []:
        if q.get("letters"): out.append(str(q["letters"]))
        L = [x["says"] for x in [q, *(q.get("one") or {}).values()] if isinstance(x, dict) and x.get("says")]; out += [" ".join(map(str, x)) if isinstance(x, list) else str(x) for x in L]
    return [x for x in out if x]
def timed(R, N, A, only=None):
    """the blocks as they were set -> ({row: [{lines: [[[word, second, slanted 0 or 1], ...], ...], place, align, size, until}]}, faults). Every spoken word in its order; the big word is left out"""
    out, bad = {}, []
    for r in R:
        n = str(r["n"])
        if only is not None and r["n"] not in only: continue
        W_, B_ = words_in(N, r), A.get(n) or []; big = key(r["big"]); i = 0; L = []
        if not W_: continue
        if not isinstance(B_, list): bad.append(f"row {n}: a list of blocks is wanted"); continue
        said = "".join(key(w[0]) for w in W_); at = said.find(big) if big else -1; pos, free = 0, set()        # the words of the big word
        spans = [(at, at + len(big))] if at >= 0 else []
        for x in r.get("stands") or []:                                        # what the picture already says: big words and what is written on a thing
            q = key(x); z = said.find(q) if len(q) > 1 else -1
            if z >= 0: spans.append((z, z + len(q)))
        for k, w in enumerate(W_):
            if key(w[0]) and any(p <= pos < q for p, q in spans): free.add(k)
            pos += len(key(w[0]))
        for b in B_:
            rows_ = []
            for l in b.get("lines") or []:
                got = []
                for m in re.finditer(r"\*[^*]+\*|\S+", str(l)):
                    star = m[0].startswith("*"); 
                    for x in m[0].strip("*").split():
                        k = i
                        while k < len(W_) and key(W_[k][0]) != key(x) and (k in free or not key(W_[k][0])): k += 1
                        if k >= len(W_) or key(W_[k][0]) != key(x): bad.append(f"row {n}: \"{x}\" is not the next spoken word; still to come there: " + (" ".join(w[0] for j, w in enumerate(W_) if j >= i and j not in free) or "nothing")); break
                        if k in free and r.get("stands"): bad.append(f"row {n}: \"{W_[k][0]}\" stands in the picture already (big word, or written on a thing): leave it out")
                        got.append([W_[k][0], round(W_[k][1], 2), int(star)]); i = k + 1
                rows_.append(got)
            p = b.get("place"); size = b.get("size")
            if not (isinstance(p, list) and len(p) == 2 and all(isinstance(v, (int, float)) for v in p)): bad.append(f"row {n}: place is [x, y] in percent"); p = [50, 85]
            L.append({"lines": [x for x in rows_ if x], "place": p, "align": b.get("align") if b.get("align") in ("left", "center", "right") else "left", "size": max(3, min(16, float(size or 7))), "until": b.get("until") if isinstance(b.get("until"), (int, float)) else None})
        lack = [w[0] for j, w in enumerate(W_) if j >= i and j not in free and key(w[0])]
        if lack: bad.append(f"row {n}: these spoken words are missing: {' '.join(lack)}")
        L = [b for b in L if b["lines"]]
        for b, c in zip(L, L[1:]): b["until"] = min(b["until"] or 1e9, c["lines"][0][0][1])
        out[n] = L
    return out, bad
def word_faults(R, M, only=None):
    out = []
    for r in R:
        if only is not None and r["n"] not in only: continue
        seen = {}
        for t in times(r):
            Q = M.get(t) or []; Wd = [q for q in Q if q["kind"] == "word"]; rest = [q for q in Q if q["kind"] in ("face", "big", "thing", "card")]
            for q in Wd:
                b = box(q)
                if b[0] < 2 or b[1] < 2 or b[2] > 98 or b[3] > 98: seen.setdefault(f"\"{q.get('name')}\" is too near the edge or outside (x{b[0]:.0f}-{b[2]:.0f} y{b[1]:.0f}-{b[3]:.0f})", t)
                for o in rest:
                    if cross(b, box(o)) > .10 * area(b): seen.setdefault(f"\"{q.get('name')}\" lies on the {o['kind']} {o.get('name') or ''} (x{o['x0']:.0f}-{o['x1']:.0f} y{o['y0']:.0f}-{o['y1']:.0f})", t)
        out += [f"row {r['n']}, {t:.1f} s: {x}" for x, t in list(seen.items())[:4]]
    return out
def free_on_screen(d, r, Q):
    """the free fields of a row on the screen: his outline out of the measures, moved by the view, and everything that is drawn"""
    import numpy as np
    M = safe.read_json(os.path.join(d, "measures.json"), {}) or {}; m = next((x for x in M.get("rows", []) if x["row"] == r["n"]), None); O = np.zeros((20, 20), bool); O[0], O[-1] = True, True; v = next((box(q) for q in Q if q["kind"] == "view"), [0, 0, 100, 100] if r["said"]["how"] == "full" else None)
    if m and v and r["said"]["how"] == "full":
        for y in range(20):
            for x in range(20):
                a, b = ((x + .5) * 5 - v[0]) / max(1, v[2] - v[0]) * 20, ((y + .5) * 5 - v[1]) / max(1, v[3] - v[1]) * 20
                if 0 <= a < 20 and 0 <= b < 20 and m["outline"][int(b)][int(a)] == "#": O[y][x] = True
    for q in Q:
        if q["kind"] in ("face", "big", "thing", "card") or q["kind"] == "speaker" and r["said"]["how"] != "full": O[max(0, int(q["y0"] // 5)):max(0, int(-(-q["y1"] // 5))), max(0, int(q["x0"] // 5)):max(0, int(-(-q["x1"] // 5)))] = True
    return fields(O, 3, (5, 2))
def grid(f, S):
    from PIL import Image, ImageDraw
    im = Image.open(f).convert("RGB"); im.thumbnail((700, 700)); g = ImageDraw.Draw(im, "RGBA")
    for k in range(1, 10): c = (255, 230, 0, 150 if k == 5 else 70); g.line([(im.width * k / 10, 0), (im.width * k / 10, im.height)], fill=c); g.line([(0, im.height * k / 10), (im.width, im.height * k / 10)], fill=c)
    return im
WORDS_FORM = ('Answer with JSON only, a key for every row in which something is spoken:\n{"3": [{"lines": ["when we *first*", "started training"], "place": [70, 12], "align": "left", "size": 7.5, "until": null}, ...], "4": [...]}\n'
              "place: [x, y] in percent of the picture: the top of the block, and its left end, middle or right end, as align says. size: height of a line in percent of the picture's height (lines stand 1.2 times that apart). until: the second at which the block goes, or null: it goes when the next block of the row comes, or with the row.")
def words(job, maker):
    run = job.run; plan = TW.data(job, "plan"); d = home_of(job); S = K.setup(d); N = safe.read_json(S["words"], []); R = rows(plan); had = None if job.run.d.get("testing") else next((c for g in job.gives if (c := job.earlier(g)) and (c.get("data") or {}).get("words") is not None), None); A = dict((had or {}).get("data", {}).get("asked") or {}); fix = bool(job.problems or job.notes); sc = has(job, "scenes") or {}; [r.__setitem__("stands", standing(sc.get(str(r["n"])))) for r in R]
    seconds = [t for r in R for t in times(r)]; todo = {r["n"] for r in R if words_in(N, r)}; begin = []
    if had and not job.again:
        old = rows((had["data"] or {}).get("plan") or ""); X0, b0 = timed(R, N, A); page(run, d, plan, sc, X0); _, M, _ = camera(d, (), seconds); same = {r["n"] for r in R if r in old}; begin = b0 + word_faults(R, M); todo = (of_rows(job, R) if fix else set()) | {int(re.search(r"row (\d+)", x)[1]) for x in begin} | {r["n"] for r in R if r["n"] not in same and words_in(N, r)}
        if not todo: return done_words(job, d, plan, R, A, X0, M, "The words stay as they are")
    else: page(run, d, plan, sc, {}); _, M, _ = camera(d, (), seconds)
    L = [r for r in R if r["n"] in todo]; mid = lambda r: times(r)[2]; P, _, _ = camera(d, [mid(r) for r in L]); pics = sheets(d, [(grid(P[mid(r)], S), f"row {r['n']}, {mid(r):.1f} s") for r in L], "words")
    text = ["THE FORM OF YOUR ANSWER\n" + WORDS_FORM, f"THE PICTURE is {S['w']} x {S['h']}.", "THE ROWS\n" + "\n".join(f"Row {r['n']} | {r['a']:.2f}-{r['b']:.2f} | speaker: {r['speaker']} | words that stand in the picture already, leave them out: {', '.join(r.get('stands') or []) or r['big'] or 'none'} | stressed: {r['stressed'] or 'none'}\n   spoken: " + " ".join(f"{w[0]}@{w[1]:.2f}" for w in words_in(N, r)) + "\n   free fields: " + ("; ".join(f"x{q[0]}-{q[2]} y{q[1]}-{q[3]}" for q in free_on_screen(d, r, [q for t in times(r) for q in M.get(t) or []])) or "none large: small words at the calmest edge") for r in L), "CHANGE LOG OF THE PICTURE, measured by code\n" + change_log(L, M, ("face", "big", "thing", "card"))]
    if had: text += ["YOUR BLOCKS AS THEY ARE, THE ROWS CONCERNED\n" + json.dumps({k: v for k, v in A.items() if int(k) in todo}, ensure_ascii=False), told_faults(job)] + ["CODE FOUND, SINCE THE PICTURE CHANGED\n- " + "\n- ".join(begin)] * bool(begin)
    folder, w, over = talk_of(job, maker, "words"); X = {}
    def read(t):
        A.update({k: v for k, v in by_row(json_of(t)).items() if int(k) in {r["n"] for r in R}}); lo, hi = (4.0, 9.0) if S["h"] > S["w"] else (6.8, 13.0)
        for v in A.values():                                                   # how large a word is on a phone is a number: code keeps it (Haiku wrote 4.5 in a lying picture)
            for b in v if isinstance(v, list) else []:
                if isinstance(b, dict): b["size"] = max(lo, min(hi, float(b.get("size") or lo)))
        q, bad = timed(R, N, A); X["w"] = q; bad = [x for x in bad if int(re.search(r"row (\d+)", x)[1]) in todo]
        if bad: return q, bad
        page(run, d, plan, sc, q); job.tell("Measures the words"); _, X["m"], _ = camera(d, (), seconds); return q, word_faults(R, X["m"], todo)
    try: asked_until(job, maker, w, "\n\n".join(x for x in text if x) + "\n\nYOUR JOB NOW: " + ("change what this touches; give only the rows you change." if had else "set the running words of all these rows."), pics, read)
    finally: over.set(); w.close()
    if "m" not in X: page(run, d, plan, sc, X["w"]); _, X["m"], _ = camera(d, (), seconds)
    return done_words(job, d, plan, R, A, X["w"], X["m"])
def done_words(job, d, plan, R, A, X, M, said=""):
    left = word_faults(R, M); log = change_log(R, M, ("word",)); out = {}
    for g in job.gives: out[g] = content(log + ("\n\nCode still finds:\n- " + "\n- ".join(left) if left else ""), [], {"log": log}) if "log" in (job.run.Q[g]["name"] + g).lower() else content("\n".join(f"Row {k}: " + " / ".join(" ".join(("*" + w[0] + "*") if w[2] else w[0] for l in b["lines"] for w in l) + f" [{b['place'][0]:.0f}, {b['place'][1]:.0f}, size {b['size']:.1f}]" for b in v) for k, v in X.items()), [], {"home": d, "words": X, "asked": A, "plan": plan})
    return {**out, "said": said or f"{sum(len(v) for v in X.values())} blocks" + (f", {len(left)} faults left" if left else "")}

# ---------- the stills for the Eye ----------
def stills(job, maker):
    plan = TW.data(job, "plan"); d = home_of(job); sc, wd = has(job, "scenes") or {}, has(job, "words") or {}; R = rows(plan); page(job.run, d, plan, sc, wd); L = [t for r in R for t in times(r)]; job.tell("Three stills of every row"); P, M, said = camera(d, L, L); S = K.setup(d); up = S["h"] > S["w"]; f = os.path.join(d, "stills"); os.makedirs(f, exist_ok=True); out = []; per = 4 if up else 3
    for k in range(0, len(R), per):                                            # a sheet is named by what is on it: the Eye is shown only those that are new
        cells = [(P[t], f"row {r['n']}, {t:.1f} s") for r in R[k:k + per] for t in times(r)]; h = hashlib.sha1()
        for p, _ in cells:
            with open(p, "rb") as q: h.update(q.read())
        g = os.path.join(f, f"rows {R[k]['n']} to {R[min(k + per, len(R)) - 1]['n']} {h.hexdigest()[:8]}.jpg")
        if not os.path.isfile(g): B.board([cells[i:i + (6 if up else 3)] for i in range(0, len(cells), 6 if up else 3)], 6 if up else 3, 228 if up else 460).save(g, quality=86)
        out.append(g)
    bad = scene_faults(R, M) + word_faults(R, M) + [f"the page said: {x}" for x in said if x.startswith("error")]; text = "Three stills of every row: soon after it begins, its middle, just before its end.\nWhat code measured (it does not know what is meant):\n" + ("\n".join("- " + b for b in bad[:30]) or "- nothing")
    return {**{g: content(text, out if job.run.Q[g]["kind"] == "list" else []) for g in job.gives}, "said": f"{len(P)} stills, code found {len(bad)}"}
