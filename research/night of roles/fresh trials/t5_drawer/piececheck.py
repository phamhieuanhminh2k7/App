# code's checks of drawn pieces, on every frame of a short timeline. No model.
#   python check.py RUN [ids...]     RUN = a folder with pieces/<id>.js  ->  RUN/faults.json, RUN/shots/, RUN/sheet_*.png
import os, sys, json, base64, re, io, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path[:0] = [os.path.join(APP, "engine"), os.path.join(APP, "research/night of roles/the stage"), HERE]
import specs, pixels, stage_checks
import safe, programs
PAL = {"A": {"ground": "#1E37D8", "ink": "#12131A", "paper": "#F4F1E8", "accent": "#FFD23F", "second": "#FF6B4A", "third": "#8FB4FF"},
       "B": {"ground": "#17171B", "ink": "#0E0E12", "paper": "#F2EEE6", "accent": "#FFC400", "second": "#FF5A36", "third": "#6C7BFF"}}
SLOT = {"A": dict(x=540, y=900, w=960, h=1100), "B": dict(x=540, y=1000, w=900, h=900)}
HOLD = 7; GLIDE = 7
def timeline(spec, tag):
    n = len(spec["states"]); s = []; settled = []
    for k in range(n):
        settled.append(len(s) + HOLD // 2); s += [float(k)] * HOLD
        if k < n - 1: s += [k + (lambda q: q * q * (3 - 2 * q))((i + 1) / (GLIDE + 1)) for i in range(GLIDE)]
    base = {**spec[tag], **SLOT[tag], "col": PAL[tag]}
    return [{**base, "s": round(v, 4), "t": round(i / 10, 2)} for i, v in enumerate(s)], settled
def build(run, ids):
    files = []
    for i in ids:
        p = f"{run}/pieces/{i}.js"
        src = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
        files.append(f"<script>window.__cur={json.dumps(i)};</script>\n<script>\n{src}\n</script>")
    page = ("<!doctype html><meta charset='utf-8'><meta http-equiv='Content-Security-Policy' content=\"default-src 'unsafe-inline' data:\">\n"
            f"<script>{open(HERE + '/page.js', encoding='utf-8').read()}</script>\n<script>{open(HERE + '/parts.js', encoding='utf-8').read() if os.path.basename(run).lstrip('d_').startswith('g') else ''}</script>\n<script>window.onerror=(m,s,l)=>{{__errors[window.__cur]=m+' (line '+l+')'}}</script>\n" + "\n".join(files))
    open(f"{run}/page.html", "w", encoding="utf-8", newline="\n").write(page)
def shoot(run, jobs, what):
    json.dump(jobs, open(f"{run}/jobs.json", "w", encoding="utf-8"))
    with safe.heavy("drawer 2: " + what):
        p = programs.run(["node", HERE + "/harness.mjs", f"{run}/page.html", f"{run}/jobs.json", f"{run}/frames.json"], 600, what)
    if p.returncode: raise SystemExit("harness: " + p.stderr[-800:])
    return json.load(open(f"{run}/frames.json", encoding="utf-8"))

def norm(s): return re.sub(r"[^a-z0-9]", "", str(s).lower())
def number_there(v, joined):
    forms = [f"{v:,}", str(v)]
    for div, L in ((1e6, "M"), (1e3, "K")):
        if v >= div:
            x = v / div; forms += [f"{x:.1f}{L}", f"{x:.0f}{L}", f"{x:g}{L}", f"{x:.1f} {L}"]
    return any(norm(f) in joined for f in forms)

def analyse(spec, tag, R):
    F = []; n = len(spec["states"]); names = [a for a, _ in spec["states"]]; S = SLOT[tag]; inp = spec[tag]
    x0, y0, x1, y1 = S["x"] - S["w"] / 2, S["y"] - S["h"] / 2, S["x"] + S["w"] / 2, S["y"] + S["h"] / 2
    say = lambda kind, where, what: F.append((kind, where, what))
    if R["load"] or R["error"]: say("LOAD", "", R["load"] or R["error"]); return F, []
    frames, settled = timeline(spec, tag)
    for i, f in enumerate(R["frames"]):
        if f["error"]: say("CRASH", f"s={frames[i]['s']:.2f}", f["error"]); return F, []
        if f["box"] is None: say("CRASH", f"s={frames[i]['s']:.2f}", "box(p) does not give 4 numbers"); return F, []
    if any(f.get("unsteady") for f in R["frames"]): say("UNSTEADY", "", "the same props give different pictures (random or clock?)")
    img = [np.frombuffer(base64.b64decode(f["img"]), np.uint8).reshape(240, 135, 3).astype(np.int16) for f in R["frames"]]
    ground = np.array([int(PAL[tag]["ground"][i:i+2], 16) for i in (1, 3, 5)], np.int16)
    mask = [np.abs(a - ground).sum(2) > 45 for a in img]
    sx0, sy0, sx1, sy1 = [int(round(v / 8)) for v in (x0, y0, x1, y1)]; slot_n = (sx1 - sx0) * (sy1 - sy0)
    for i, m in enumerate(mask):
        o = m.copy(); o[max(0, sy0 - 2):sy1 + 2, max(0, sx0 - 2):sx1 + 2] = False
        if o.sum() > .002 * slot_n: say("OUTSIDE", f"s={frames[i]['s']:.2f}", "paints outside its slot"); break
    for k, i in enumerate(settled):
        ys, xs = np.nonzero(mask[i]); w = f"state {k} '{names[k]}'"
        if len(xs) < .008 * slot_n: say("SMALL", w, f"only {len(xs) / slot_n:.1%} of the slot is painted: draw it much bigger"); continue
        bb = [xs.min() * 8, ys.min() * 8, (xs.max() + 1) * 8, (ys.max() + 1) * 8]
        big = max((bb[2] - bb[0]) / S["w"], (bb[3] - bb[1]) / S["h"])
        if big < .55: say("SMALL", w, f"the drawing is only {big:.0%} of the slot's width or height: draw it bigger")
        b = R["frames"][i]["box"]; tol = (.09 * S["w"] + 16, .09 * S["h"] + 16)
        under = [b[0] - bb[0], b[1] - bb[1], bb[2] - b[2], bb[3] - b[3]]   # painted outside the box it reports: the harmful way
        over = [bb[0] - b[0], bb[1] - b[1], b[2] - bb[2], b[3] - bb[3]]
        if any(under[j] > tol[j % 2] for j in range(4)) or any(over[j] > .35 * (S["w"], S["h"])[j % 2] for j in range(4)): say("BOXLIE", w, f"box(p) says {[int(v) for v in b]} but the painted outline is {[int(v) for v in bb]}")
        if R["frames"][i]["state"] != names[k]: say("STATE", w, f"report(p).state is '{R['frames'][i]['state']}'")
    for k in range(n - 1):
        a, b = settled[k], settled[k + 1]
        d = lambda i, j: (np.abs(img[i] - img[j]).sum(2) > 40).sum() / slot_n
        total = d(a, b); between = f"between state {k} and {k + 1}"
        if total < .0035: say("SAME", between, f"'{names[k]}' and '{names[k + 1]}' look almost the same")
        elif total > .05:
            steps = [d(i, i + 1) for i in range(a, b)]
            if max(steps) > .6 * sum(steps): say("POPS", between, "the picture changes in one jump instead of gliding with p.s")
    seen = {}
    for i in settled:
        for t in R["frames"][i]["texts"]:
            if t.get("contrast") is not None and t["a"] > .6 and t["contrast"] < 2.5 and "CONTRAST" not in seen:
                seen["CONTRAST"] = 1; say("CONTRAST", f"state {settled.index(i)}", f"'{t['txt']}' cannot be read on what lies under it (contrast {t['contrast']}): on the ground use p.col.paper or p.col.accent, keep p.col.ink for text on light fills")
    given = [str(w) for k, v in inp.items() if k in ("label", "name", "distance", "sideNames") for w in (v if isinstance(v, list) else [v])]
    given += [str(q[0]) for k in ("items", "places") for q in inp.get(k, [])]
    written = [norm(t["txt"]) for f in R["frames"] for t in f["texts"]]
    for name in given:
        lost = [w for w in name.split() if norm(w) and not any(norm(w) in t for t in written)]
        if lost: say("BROKENWORD", "", f"'{name}' from the inputs is never written whole: do not cut a word, shorten it or end it with dots; make the letters smaller or wrap between words"); break
    for i, f in enumerate(R["frames"]):
        T = [t for t in f["texts"] if t["a"] > .4 and not t["stroke"]]; w = f"s={frames[i]['s']:.2f}"
        for t in T:
            b = t["b"]
            if t["size"] < 39 and t["size"] > 8 and i in settled and "TINYTEXT" not in seen: seen["TINYTEXT"] = 1; say("TINYTEXT", w, f"'{t['txt']}' is {t['size']} px; at least 40")
            if t.get("squeeze", 1) < .75 and i in settled and "SQUEEZED" not in seen: seen["SQUEEZED"] = 1; say("SQUEEZED", w, f"'{t['txt']}' is squeezed to {t['squeeze']:.0%} of its width by the maxWidth argument: make it smaller or wrap it, never squeeze")
            if (b[0] < x0 - 10 or b[2] > x1 + 10 or b[1] < y0 - 10 or b[3] > y1 + 10) and "TEXTCUT" not in seen: seen["TEXTCUT"] = 1; say("TEXTCUT", w, f"'{t['txt']}' reaches outside the slot ({b})")
        for u in range(len(T)):
            for v in range(u + 1, len(T)):
                a, b = T[u]["b"], T[v]["b"]; area = lambda q: max(0, q[2] - q[0]) * max(0, q[3] - q[1])
                over = area([max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])]); least = max(1, min(area(a), area(b)))
                same = T[u]["txt"] == T[v]["txt"] and abs(a[0] - b[0]) <= 6 and abs(a[1] - b[1]) <= 6
                if over / least > .15 and not same and "TEXTOVER" not in seen: seen["TEXTOVER"] = 1; say("TEXTOVER", w, f"'{T[u]['txt']}' and '{T[v]['txt']}' lie on each other")
    # does it take its inputs
    texts = lambda i: norm(" ".join(t["txt"] for t in R["frames"][i]["texts"] if t["a"] > .4))
    last = texts(settled[-1]); any_ = "".join(texts(i) for i in settled)
    id = spec["id"]
    def need(what, where):
        if norm(what) not in where and norm(what) not in norm(any_): say("DATA", "", f"'{what}' from the inputs is never written")
    if spec["kind"] == "carried": need(inp["label"], any_)
    if id == "bars":
        for nm, v in inp["items"]:
            need(nm, texts(settled[1]))
            if not number_there(v, texts(settled[1])): say("DATA", "state 1", f"the value {v} of '{nm}' is not written when the bars have grown")
    if id == "ring":
        need(inp["label"], any_)
        if str(inp["percent"]) not in texts(settled[1]): say("DATA", "state 1", f"{inp['percent']}% is not written")
    if id == "line":
        if str(inp["points"][0][0]) not in any_ or str(inp["points"][-1][0]) not in any_: say("DATA", "", "the first and last year are not written")
        if not number_there(inp["points"][-1][1], last): say("DATA", "last state", f"the last value {inp['points'][-1][1]} is not written")
    if spec["kind"] == "figure":
        for i, k in zip(settled, range(n)):
            if norm(inp["name"]) not in texts(i): say("DATA", f"state {k}", "the name tag is missing"); break
        for i, k in zip(settled, range(n)):
            a = R["frames"][i]["anchors"].get("feet")
            if not a: say("ANCHOR", f"state {k}", "report().anchors.feet is missing"); break
            if not (x0 - 20 <= a[0] <= x1 + 20 and y0 <= a[1] <= y1 + 20): say("ANCHOR", f"state {k}", f"anchors.feet {a} is outside the slot"); break
        if id == "cook": need(inp["label"], any_)
    if spec["kind"] == "map":
        places = inp["places"]; i = settled[1 if id != "zoom" else 0]
        for p in places:
            if norm(p[0]) not in texts(i) and id != "sides": say("DATA", "state 1", f"place name '{p[0]}' is not written")
            if id == "sides" and norm(p[0]) not in any_: say("DATA", "", f"place name '{p[0]}' is not written")
        A = R["frames"][settled[0]]["anchors"]; miss = [p[0] for p in places if p[0] not in A]
        if miss: say("ANCHOR", "state 0", f"report().anchors lacks {miss}")
        else:
            bad = [(p[0], q[0]) for p in places for q in places for ax in (0, 1) if p[1 + ax] - q[1 + ax] > .2 and A[p[0]][ax] <= A[q[0]][ax]]
            if bad: say("ANCHOR", "state 0", f"places are not where their x, y say: {bad[:2]}")
            if any(not (x0 - 10 <= A[p[0]][0] <= x1 + 10 and y0 - 10 <= A[p[0]][1] <= y1 + 10) for p in places): say("ANCHOR", "state 0", "a place lies outside the slot")
        if id == "sides":
            c = [sum(1 for p in places if p[3] == s) for s in (0, 1)]
            if not all(str(v) in last for v in c): say("DATA", "last state", f"the counts {c[0]} and {c[1]} are not written")
        if id == "zoom" and norm(inp["distance"]) not in last: say("DATA", "last state", "the distance is not written")
    if spec["kind"] == "recipe":
        every = norm(" ".join(t["txt"] for f in R["frames"] for t in f["texts"])); digits = "".join(t["txt"] for f in R["frames"] for t in f["texts"])
        flat = []
        def walk(v):
            if isinstance(v, (list, tuple)): [walk(x) for x in v]
            else: flat.append(v)
        for k, v in inp.items():
            if k != "unit": walk(v)
        for v in flat:
            gone = [w for w in str(v).split() if norm(w) and norm(w) not in every]
            if gone: say("DATA", "", f"'{v}' from the inputs is never written whole"); break
    # ---- the stage's own checks over the same frames
    tf = []; prev = None
    for i, f in enumerate(R["frames"]):
        a = img[i].astype(np.uint8); m = pixels.measure(a, prev); prev = a
        words = [{"txt": t["txt"], "full": t["txt"], "s": t["txt"], "i": None, "tid": t["txt"], "src": "type", "b": t["b"], "a": t["a"], "col": [255, 255, 255], "vis": 1.0, "seen": int(.4 * max(0, t["b"][2] - t["b"][0]) * max(0, t["b"][3] - t["b"][1]))} for t in f["texts"] if not t["stroke"]]
        tf.append({"t": i / 10, "words": words, "pic": None, "names": {}, **m})
    o = stage_checks.check({"w": 1080, "h": 1920, "fps": 10, "kind": "page", "words": [], "screens": [], "frames": tf})
    for k in ("BLANK", "OVER", "CUT"):
        if o.get(k): say("STAGE " + k, f"{o[k][0][0]}-{o[k][0][1]} s", str(o[k][0][2])[:150])
    return F, settled

def check(run, ids=None, sheet=True):
    ids = ids or list(specs.ALL); build(run, ids); jobs = []
    for i in ids:
        for tag in ("A", "B"):
            fr, st = timeline(specs.ALL[i], tag)
            jobs.append({"id": i, "tag": tag, "frames": fr, "shots": st if tag == "A" else [st[-1]] })
    out = shoot(run, jobs, "checks of " + os.path.basename(run))
    faults = {i: [] for i in ids}; os.makedirs(f"{run}/shots", exist_ok=True)
    for R in out:
        spec = specs.ALL[R["id"]]; F, settled = analyse(spec, R["tag"], R)
        faults[R["id"]] += [{"kind": k, "where": w, "what": t, "inputs": R["tag"]} for k, w, t in F]
        for k, shot in enumerate(R["shots"]):
            Image.open(io.BytesIO(base64.b64decode(shot))).convert("RGB").crop((0, 300, 1080, 1500)).resize((216, 240), Image.LANCZOS).save(f"{run}/shots/{R['id']}_{R['tag']}{k}.png")
    json.dump(faults, open(f"{run}/faults.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    os.remove(f"{run}/frames.json"); os.remove(f"{run}/jobs.json")
    if sheet: sheets(run, ids)
    return faults
def sheets(run, ids):
    font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 14)
    for part in range((len(ids) + 5) // 6):
        chunk = ids[part * 6: part * 6 + 6]; W = Image.new("RGB", (6 * 220 + 4, len(chunk) * 244), (120, 120, 120)); g = ImageDraw.Draw(W)
        for r, i in enumerate(chunk):
            n = len(specs.ALL[i]["states"])
            tiles = [f"{run}/shots/{i}_A{k}.png" for k in range(n)]
            for k, p in enumerate(tiles):
                if os.path.exists(p): W.paste(Image.open(p), (k * 220, r * 244))
            p = f"{run}/shots/{i}_B0.png"
            if os.path.exists(p): W.paste(Image.open(p), (5 * 220 + 4, r * 244))
            g.text((4, r * 244 + 2), i, font=font, fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
        W.save(f"{run}/sheet_{part}.png")
def short(faults):
    return {i: sorted({f"{x['kind']}({x['inputs']})" for x in v}) for i, v in faults.items() if v}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    t = time.time(); F = check(os.path.abspath(sys.argv[1]), sys.argv[2:] or None)
    print(json.dumps(short(F))); print(f"passed code: {sum(not v for v in F.values())} of {len(F)}; {time.time() - t:.0f} s")
