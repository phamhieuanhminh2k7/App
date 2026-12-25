# THE WORKBENCH FOR A SHORT CUT FROM A TALK (25 December 2026, research/inside the app/talk): the tools of its two agents, on top of engine/bench.py.
#   the Editor: talk (the raw talk at any second), words, cut (tries a cut: code finds the clean edges and counts), store, sounds, log
#   the Maker:  footage (the cut talk at any second), words, store, files, read, write, change, draw, shelf, cutout (the speaker without his background), look, film, log
# HOME cache/talk short/<video>/ (never in git): talk/ (the raw talk made even, its words), editor/ and maker/ (a bench each, as in engine/bench.py; maker/footage, maker/cutout: one picture for every picture of the short)
import glob, json, os, re, shutil, subprocess, sys, time
import bench as B, safe, places
safe.heavy.SORTS.setdefault("cutout", (6500, 100))                              # an app that was open before this sort was written down (engine/safe.py)
from bench import No, say, spec, s_, n_, b_, WHEN
HERE = os.path.dirname(os.path.abspath(__file__)); APP = B.APP
def root(video, *more): d = os.path.join(places.STATE, "talk short", re.sub(r"[^\w \-().]", "_", os.path.basename(str(video))), *more); os.makedirs(d, exist_ok=True); return d
setup = lambda d: safe.read_json(os.path.join(d, "bench.json"), {}) or {}
def tool(n): return dict(next(t for t in B.TOOLS if t["name"] == n))
CROP = {"crop": {**WHEN["crop"], "description": "[x, y, width, height] in the points of the picture: only that part, enlarged"}}; WHEN = {**WHEN, **CROP}
RECORD = spec("log", "The production record, like the one an editor keeps beside a cut: one entry as soon as a piece of work is finished (at least one for every row of the plan, and for everything drawn, tried or corrected), never many at the end. kind: the sort of work in two or three words, the same words for the same sort. row: which row of the plan, or which passage. seconds: which seconds. looked_at: what was looked at for it. made: what stands there now. checked: what was compared or looked at after it, and the result. changed: what is different since. read: true = the whole record.",
              kind=s_, row=s_, seconds=s_, looked_at=s_, made=s_, checked=s_, changed=s_, read=b_)
TOOLS = [
    spec("talk", "See the raw talk at any second. One second alone is shown large; several side by side; from and to give consecutive pictures (30 a second).", **WHEN),
    spec("footage", "See the bare footage of the short (the talk as it was cut, without anything on it) at any second of the short. Same ways to ask as for look.", **WHEN),
    spec("words", "The words spoken, each with the second it begins and ends.", **{"from": n_, "to": n_}),
    spec("cut", "Tries a cut and keeps it: the passages of the talk that make the short, in the order in which they are heard (they may be joined from different places, and pauses, repetitions and slips can be left out by making two passages of one). Code moves each edge to the clean place beside the word, counts the length, tells the words of the short with their new seconds, warns where an edge lies in running speech, and shows the last picture before and the first after each join. The cut you tried last is the one that counts.",
         ["passages"], passages={"type": "array", "minItems": 1, "items": {"type": "object", "required": ["from", "to"], "properties": {"from": n_, "to": n_}}, "description": "from and to in seconds of the raw talk"}),
    spec("store", "What this project owns from its earlier films: kinds of moving pictures as code, drawn things (PNG, see-through), a small ray tracer that made them, the style in words, the record of its maker. Without anything: you see it all on sheets, with the list of its files. read: one of its text files. take: these files are copied into your page's folder, into store/ (the Maker only). Use it, change it or leave it.", read=s_, take={"type": "array", "items": s_}),
    spec("sounds", "The app's own sounds and music, by name, with what they are and how long they last."),
    *[tool(n) for n in ("files", "read", "write", "change", "draw", "shelf")],
    spec("cutout", "The speaker without his background for the seconds you name: see-through pictures of the size of the short, the speaker where he stands in the footage. In the page: await TALK.person(t) (null where none was made). Quick work with a draft edge. For the seconds the plan names, another box makes the same pictures with a finer edge (whole hands, crisper hair) while you work; they take the place of the drafts by themselves, at the same place and size. Ask only for the seconds you need: at most a few hundred pictures.", ["from", "to"], **{"from": n_, "to": n_}),
    spec("look", "See your own picture at any second, the way it will be filmed. beside: true = the bare footage of the same second above it. at: several seconds; from and to: consecutive pictures, to see how something moves.", **WHEN, beside=b_),
    {**tool("film"), "description": "Films every picture of your page, whole or from second to second (some minutes for the whole), and tells what code saw in them: standstills, single wrong pictures, empty ones, letters cut off by the edge. After it, look is fast until you change a file. What is filmed is kept: called again it goes on where it was."}, RECORD]
SHORTEST, LONGEST = 45, 60                                                      # seconds of the short
NAMES = [t["name"] for t in TOOLS]; EDITOR = ["talk", "words", "cut", "store", "sounds", "log"]; MAKER = ["footage", "words", "store", "files", "read", "write", "change", "draw", "shelf", "cutout", "look", "film", "log"]
B.LINES["reference"] = "the talk"; B.REMIND = 12

def film_of(name): return lambda d, a: (B.LINES.__setitem__("reference", name), B.reference(d, a))[1]
def look(d, a): B.LINES["reference"] = "bare footage"; r = _look(d, {**a, "beside": bool(a.get("beside"))}); r["content"][0]["text"] = r["content"][0]["text"].replace("The reference above", "The bare footage above"); return r
_look = B.look

# ---------- the cut ----------
def edges(W, passages, fps=30):
    """[{from, to}] in seconds of the talk -> [{a, b: words, s, e: seconds on whole pictures, tight: [...]}]"""
    out = []
    for n, p in enumerate(passages, 1):
        x, y = float(p["from"]), float(p["to"]); I = [i for i, w in enumerate(W) if (w[1] + w[2]) / 2 > x - .02 and (w[1] + w[2]) / 2 < y + .02]
        if y <= x or not I: raise No(f"passage {n}: no word is spoken between {x} and {y} s")
        a, b = I[0], I[-1]; low = W[a - 1][2] if a else 0; high = W[b + 1][1] if b + 1 < len(W) else W[b][2] + 1; t = []
        if W[a][1] - low < .06 and a: t.append(f"it begins at \"{W[a][0]}\" straight after \"{W[a - 1][0]}\", without a pause")
        if high - W[b][2] < .06 and b + 1 < len(W): t.append(f"it ends at \"{W[b][0]}\" straight before \"{W[b + 1][0]}\", without a pause")
        s = max(low + min(.02, max(0, W[a][1] - low) / 2), W[a][1] - .12); e = min(high - min(.02, max(0, high - W[b][2]) / 2), W[b][2] + .25); out.append({"a": a, "b": b, "s": round(round(s * fps) / fps, 4), "e": round(max(round(e * fps), round(s * fps) + 3) / fps, 4), "tight": t})
    return out
def new_words(W, P):
    out, at = [], 0.0
    for p in P: out += [[w[0], round(max(0, w[1] - p["s"]) + at, 3), round(min(w[2], p["e"]) - p["s"] + at, 3)] for w in W[p["a"]:p["b"] + 1]]; at += p["e"] - p["s"]
    return out, round(at, 3)
def sentences(W, gap=.9):
    """[[first word, last word]]"""
    out, a = [], 0
    for i, w in enumerate(W):
        if i + 1 == len(W) or w[0][-1] in ".?!" or W[i + 1][1] - w[2] > gap or i - a > 45 and w[0][-1] == ",": out.append([a, i]); a = i + 1
    return out
def spoken(W): return "\n".join(f"{W[a][1]:.2f}-{W[b][2]:.2f}  " + " ".join(w[0] for w in W[a:b + 1]) for a, b in sentences(W))
def cut(d, a):
    S = setup(d); W = safe.read_json(S["words"], []); L = a["passages"]; L = json.loads(L) if isinstance(L, str) else L; P = edges(W, L, S["fps"]); N, long = new_words(W, P); safe.write_json(os.path.join(d, "cut.json"), {"passages": P, "seconds": long, "words": N, "asked": L}); warn = []
    for n, p in enumerate(P, 1): warn += [f"passage {n}: {t}" for t in p["tight"]]
    if not SHORTEST <= long <= LONGEST: warn.insert(0, f"the short is {long:.1f} s long; 45 to 60 are wanted")
    at, joins, cells, V = 0, [], [], S.get("views") or []
    for n, p in enumerate(P):
        if n: joins.append(at); F = B.ref_pictures(d, [round(P[n - 1]["e"] * S["fps"]) - 1, round(p["s"] * S["fps"])]); cells.append([(f, f"join {n} at {at:.2f} s, {x}") for f, x in zip(F.values(), ("before", "after"))])
        at = round(at + p["e"] - p["s"], 3)
    text = f"Kept. {long:.2f} seconds, {len(P)} passages: " + ", ".join(f"{p['s']:.2f}-{p['e']:.2f}" for p in P) + ("\nTake care: " + "; ".join(warn) if warn else "") + ("\nThe joins lie at " + ", ".join(f"{j:.2f}" for j in joins) + " s of the short." if joins else "")
    if V: text += "\nThe talk itself changes its camera at " + (", ".join(f"{x:.2f}" for x in views_of(V, P)) or "no place") + " s of the short."
    pics = [B.jpg(d, B.board([sum(cells[k:k + 3], []) for k in range(0, len(cells), 3) if len(cells[k:k + 3]) == 3] + ([sum(cells[len(cells) // 3 * 3:], [])] if len(cells) % 3 else []), min(6, 2 * len(cells)), 256), "joins")] if cells else []
    return say(text + "\n\nTHE SHORT AS IT IS HEARD, in its own seconds:\n" + spoken(N), *pics)
def views_of(V, P):
    out, at = [], 0
    for p in P: out += [round(v - p["s"] + at, 3) for v in V if p["s"] + .05 < v < p["e"] - .05]; at += p["e"] - p["s"]
    return out

# ---------- the store, the sounds ----------
def store_of(d): return setup(d).get("store") or ""
def store(d, a):
    S = store_of(d)
    if not os.path.isdir(S): raise No("this project has no store yet")
    F = sorted(os.path.relpath(f, S).replace("\\", "/") for f in glob.glob(os.path.join(glob.escape(S), "**", "*"), recursive=True) if os.path.isfile(f))
    if a.get("read"):
        if a["read"] not in F or not re.search(r"\.(md|js|html)$", a["read"]): raise No(f"there is no text {a['read']} in the store")
        with open(os.path.join(S, a["read"]), encoding="utf-8") as h: return say(h.read()[:70000])
    if a.get("take"):
        L = a["take"]; L = json.loads(L) if isinstance(L, str) else L
        if not os.path.isdir(os.path.join(d, "page")): raise No("only the Maker takes files out of the store; name them in the plan")
        for f in L:
            if f not in F: raise No(f"there is no {f} in the store")
            to = os.path.join(d, "page", "store", f); os.makedirs(os.path.dirname(to), exist_ok=True); shutil.copyfile(os.path.join(S, f), to)
        return say("In your page's folder now: " + ", ".join("store/" + f for f in L))
    pics = []
    for f in sorted(x for x in F if x.startswith("catalogue")):
        with open(os.path.join(S, f), "rb") as h: pics.append(h.read())
    if os.path.isfile(os.path.join(S, "WHAT.md")):                             # a store that says itself what it holds ("Talk Short (few)")
        with open(os.path.join(S, "WHAT.md"), encoding="utf-8") as h: return say(h.read(), *pics)
    return say("The store. The kinds are drawn with words that mean nothing and a grey place where the speaker stands; their code is code/kinds.js (one block a kind, marked KIND 1 to 27) on code/lib.js (stage, letters, camera, blur, paper, light) and code/set.js. STYLE.md: the style in words and numbers. RECORD.md: what its maker wrote down.\n" + (open(os.path.join(S, "INDEX.md"), encoding="utf-8").read() if "INDEX.md" in F else "") + "\n" + "\n".join(f"{f}  {os.path.getsize(os.path.join(S, f)):,} bytes" for f in F if not f.startswith("catalogue")), *pics)
def sounds(d, a):
    out = []
    for k in ("sounds", "music"): out.append(k.upper() + "\n" + "\n".join(f"- {c['id']}: {c['what']}" + (f" ({c['seconds']:.0f} s)" if c.get("seconds") else "") for c in safe.read_json(os.path.join(APP, "resources", "cards", k + ".json"), []) if (c.get("use") or {}).get("file")))
    return say("\n\n".join(out))

# ---------- the speaker without his background ----------
CUT_PY = os.environ.get("CUTOUT_PY") or os.path.expanduser(r"~\raw-work\tools-env\venv\Scripts\python.exe")
def cut_name(d, f): return os.path.join(d, "cutout", f"f{f + 1:05d}.png")
def talk_js(d):
    """what the page knows of the short: written anew whenever pictures of the speaker were made"""
    S = setup(d); W = safe.read_json(S["words"], []); n = int(round(S["seconds"] * S["fps"])); H = sorted(int(os.path.basename(f)[1:-4]) - 1 for f in glob.glob(os.path.join(glob.escape(d), "cutout", "f*.png"))); R = []; edge = (safe.read_json(os.path.join(d, "edge.json")) or {}).get("fine") or []
    for f in H: R[-1].__setitem__(1, f) if R and R[-1][1] == f - 1 else R.append([f, f])
    T = {"w": S["w"], "h": S["h"], "fps": S["fps"], "pictures": n, "seconds": S["seconds"], "words": W, "joins": S.get("joins") or [], "views": S.get("views_here") or [], "faces": S.get("faces") or [], "cutout": R, "fine": edge}
    safe.write_text(os.path.join(d, "page", "talk.js"), "// Written by the app: the talk as it was cut. words: [word, begins, ends]; joins: seconds where two passages meet; views: seconds where the talk changes its camera; faces: [second, [x, y, width, height], ...] every half second;\n// cutout: the pictures (from, to, counted from 0) of which the speaker without his background is made (fine: of these with the fine edge); await TALK.picture(t): the footage at that second; await TALK.person(t): the speaker alone, or null. Both are ImageBitmaps of the short's size.\nconst TALK = " + json.dumps(T, ensure_ascii=False) + ";\n"
        "TALK.at = t => Math.max(0, Math.min(TALK.pictures - 1, Math.round(t * TALK.fps - 1e-4)));\nTALK.kept = new Map();\nTALK.load = src => { if (!TALK.kept.has(src)) { if (TALK.kept.size > 12) TALK.kept.delete(TALK.kept.keys().next().value); const m = new Image(); m.src = src; TALK.kept.set(src, m.decode().then(() => createImageBitmap(m))); } return TALK.kept.get(src); };\n"
        "TALK.picture = t => TALK.load(`../footage/f${String(TALK.at(t) + 1).padStart(5, '0')}.jpg`);\nTALK.person = async t => { const f = TALK.at(t); return TALK.cutout.some(r => f >= r[0] && f <= r[1]) ? TALK.load(`../cutout/f${String(f + 1).padStart(5, '0')}.png`) : null; };\n"); return R
def give_way(job, most=1e9):
    """long work in the background asks for its turn only when it can have it at once: nobody is overtaken in the line, so a large job that waits there for memory holds up everybody behind it (the Makers waited four minutes for a drawing)"""
    x, t0 = safe.heavy("a look", sort="cutout"), time.time()
    while time.time() - t0 < most:
        job is not None and job.check()
        with x.door(): H = [d for f in x.slots() if (d := x.read(f)) and not x.gone(f, d)]; L = [n for n in os.listdir(x.line)]
        if not L and not any(d["what"].startswith("cutting a fine edge") for d in H) and not x.fits(H): return True
        job is not None and job.tell("Waits until there is room beside the others"); time.sleep(3)
    return False
def cut_out(d, F, seconds=480, how="quick", to="cutout", job=None):
    """the pictures of F that are not there yet, as many as fit -> (made, still missing). how: engine/bench_cutout.py"""
    S = setup(d); os.makedirs(os.path.join(d, to), exist_ok=True); cut_name = lambda d, f: os.path.join(d, to, f"f{f + 1:05d}.png"); todo = [f for f in F if not os.path.isfile(cut_name(d, f))]
    if not todo: return 0, 0
    if not os.path.isfile(CUT_PY): raise No("this PC has no tool that cuts a person out")
    if how == "fine" and not give_way(job, seconds): return 0, len(todo)
    with safe.heavy("cutting a fine edge" if how == "fine" else "cutting the speaker out", job=job, sort="cutout" if how == "fine" else "stills"): r = subprocess.run([CUT_PY, os.path.join(HERE, "bench_cutout.py"), how, S["video"], os.path.join(d, to), f"{seconds:.0f}", str(os.getpid()), *map(str, todo)], capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); left = [f for f in todo if not os.path.isfile(cut_name(d, f))]
    if len(left) == len(todo): raise No("the speaker could not be cut out: " + (r.stderr or r.stdout or "")[-400:])
    return len(todo) - len(left), len(left)
def cutout(d, a):
    from PIL import Image
    fps = setup(d)["fps"]; n = int(round(setup(d)["seconds"] * fps)); x, y = max(0, round(float(a["from"]) * fps)), min(n - 1, round(float(a["to"]) * fps)); t = time.time()
    if y < x: raise No("to comes before from")
    made, left = cut_out(d, range(x, y + 1)); R = talk_js(d); H = [f for f in range(x, y + 1) if os.path.isfile(cut_name(d, f))]; cells = []
    for f in [H[round(k * (len(H) - 1) / 7)] for k in range(8)] if len(H) > 8 else H:
        im = Image.open(cut_name(d, f)).convert("RGBA"); q = Image.new("RGBA", im.size, (208, 208, 212, 255)); q.alpha_composite(im); cells.append((q.convert("RGB"), f"{f / fps:.2f} s"))
    return say(f"{made} pictures made in {time.time() - t:.0f} seconds" + (f", {left} are still missing: call again with the same seconds" if left else "") + ". The speaker is there for: " + ", ".join(f"{p / fps:.2f}-{q / fps:.2f}" for p, q in R) + " s.", B.jpg(d, B.board([cells[k:k + 4] for k in range(0, len(cells), 4)], min(4, len(cells)), 386), "cutout"))
B.EXTRA.update(talk=film_of("the talk"), footage=film_of("bare footage"), cut=cut, store=store, sounds=sounds, cutout=cutout, look=look)
do = B.do
