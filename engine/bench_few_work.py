# What the boxes of engine/flow_tools_talkfew.py do (25 December 2026, research/inside the app/breakdown few).
#   things  the Drawer: only what the plan calls "new: ..." (nobody is called when there is none)        make  the Maker: film.js on the stage of engine/kinds/talkfew/stage, in a new and short talk each time it is asked
#   stills  five stills a row for the Eye, and what the stage itself saw (a word on a face, out of the picture, two words on each other)
import glob, json, os, re, shutil, sys, time
import bench as B, bench_talk as K, bench_talk_work as TW, bench_work as W, safe
from flow import Broke, content
HERE = os.path.dirname(os.path.abspath(__file__)); KIND = os.path.join(HERE, "kinds", "talkfew"); STAGE = os.path.join(KIND, "stage"); FPS = 30
def text_of(f):
    with open(f, encoding="utf-8") as h: return h.read()
def asked(job): return TW.notes(job) + (["ANOTHER EYE LOOKED AT THE FILM AND FOUND THIS. Correct exactly these; what is not named stays as it is\n" + "\n".join("- " + (f"{p['item']}, " if p.get("item") else "") + (f"at {p['at']} s: " if p.get("at") is not None else "") + str(p["problem"]) + (f" What to do: {p['fix']}" if p.get("fix") else "") for p in job.problems)] if job.problems else [])
def new_of(plan):
    """the things the plan calls new, each once -> [line]"""
    out = {}
    for r in TW.rows(plan):
        for m in re.finditer(r"new:\s*([^;]+)", r.get("from the store") or "", re.I):
            t = m[1].strip(" ."); k = " ".join(re.findall(r"[a-z]+", t.lower())[:2])
            if t and (k not in out or len(t) > len(out[k][0])): out[k] = (t, r["n"])
    return [f"{t} (row {n}: {next(r['picture'] for r in TW.rows(plan) if r['n'] == n)[:700]})" for t, n in out.values()]
def things(job, maker):
    import flow_work as FW
    plan = TW.data(job, "plan"); L = new_of(plan); none = {**{g: content("Nothing new is needed.", [], {"drawn": ""}) for g in job.gives}, "said": "nothing new is needed"}
    if not L and not job.notes: return none
    d = K.root(job.run.name, "drawer"); rt = os.path.join(d, "page", "rt"); os.makedirs(rt, exist_ok=True); src = os.path.join(KIND, "rt")
    for f in os.listdir(src): shutil.copyfile(os.path.join(src, f), os.path.join(rt, f))
    safe.write_json(os.path.join(d, "bench.json"), {"w": 1000, "h": 1000, "fps": 30, "seconds": 1})
    core = text_of(os.path.join(src, "core.js")); there = [f for f in B.page_files(d) if f.startswith("new/")]
    text = FW.own_things(job.agent) + ["THE THINGS THAT ARE MISSING\n" + "\n".join("- " + x for x in L), "THE HELPERS OF rt/core.js (GLSL)\n" + core[core.index("float vn("):core.index("const TAIL")], "ONE FINISHED EXAMPLE, rt/example-tag.html\n" + text_of(os.path.join(src, "example-tag.html")), "ANOTHER, rt/example-fruit.html\n" + text_of(os.path.join(src, "example-fruit.html")),
        "Standing clay people are in rt/people.js (a library: read it when a person is asked for; rt/example-man.html shows how it is used). Look at nothing else."]
    if there: text.append("DRAWN ALREADY: " + ", ".join(there) + ". What stands is not drawn again.")
    text += asked(job) + ["YOUR JOB NOW: draw them."]; w, over = W.hands(job, maker, d, ["footage", "read", "write", "change", "draw"], 60)
    try: said = maker.talk(job, w, "\n\n".join(text))
    finally: over.set(); w.close()
    from PIL import Image
    got = []
    for f in sorted(glob.glob(os.path.join(glob.escape(d), "page", "new", "*.png"))):
        im = Image.open(f).convert("RGBA"); b = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
        if not b: continue
        im.crop((max(0, b[0] - 6), max(0, b[1] - 6), min(im.width, b[2] + 6), min(im.height, b[3] + 6))).save(f) if (b[2] - b[0], b[3] - b[1]) != (im.width, im.height) and min(b[0], b[1]) > 8 else None; got.append((os.path.basename(f)[:-4], *Image.open(f).size))
    if not got: raise Broke("nothing was drawn")
    return {**{g: content("Drawn for this short, as they are called on the stage:\n" + "\n".join(f"new/{n}  {x} x {y}" for n, x, y in got) + "\n\n" + said, [os.path.join(d, "page", "new", n + ".png") for n, _, _ in got], {"drawn": os.path.join(d, "page", "new")}) for g in job.gives}, "said": f"{len(got)} things drawn"}

def comes(s):
    s = re.split(r"[.;]", s.lower())[0]
    if m := re.search(r"whip\w*(?: \w+){0,4}? (left|right|up|down)", s): return "whip " + m[1]
    return next((k for k, r in (("whip left", r"whip"), ("dive", r"dive|dives"), ("block", r"block|sheet|page fall"), ("soft", r"dissolv|soft|fade"), ("flash", r"flash")) if re.search(r, s)), "cut")
def ground(r):
    p, s = r["picture"].lower()[:220], r["speaker"].lower()
    if s.startswith(("full", "beside")): return "footage"
    return "night" if re.search(r"night|stars|space", p) and not re.search(r"paper", p[:60]) else "paper"
def bars(d, t):
    """black edges of the footage at this second -> [left, top, right, bottom] in points"""
    import numpy as np; from PIL import Image
    n = int(round(t * FPS)) + 1; f = os.path.join(d, "footage", f"f{n:05d}.jpg")
    if not os.path.isfile(f): return [0, 0, 0, 0]
    A = np.asarray(Image.open(f).convert("L"), np.float32); dark = lambda L: next((k for k, v in enumerate(L) if v > 14), 0); m = lambda L, n: 0 if L > n * .2 else (L + 3 if L else 0)
    y, x = A.mean(1), A.mean(0); return [m(dark(x), len(x)), m(dark(y), len(y)), m(dark(x[::-1]), len(x)), m(dark(y[::-1]), len(y))]
def lay_stage(job, d, plan):
    """the page: the stage, the things, the rows of the plan; film.js as code can guess it, when nobody has written it yet"""
    p = os.path.join(d, "page"); st = os.path.join(TW.store_of(job.run), "things"); os.makedirs(p, exist_ok=True); S = K.setup(d)
    for f in os.listdir(STAGE): shutil.copyfile(os.path.join(STAGE, f), os.path.join(p, f))
    if not os.path.isdir(os.path.join(p, "things")): shutil.copytree(st, os.path.join(p, "things"))
    drawn = next((job.read(x)["data"]["drawn"] for x in job.used if (job.read(x).get("data") or {}).get("drawn")), "")
    if drawn and os.path.isdir(drawn):
        from PIL import Image
        os.makedirs(os.path.join(p, "new"), exist_ok=True)
        for f in glob.glob(os.path.join(glob.escape(drawn), "*.png")):        # the faint rest of the ground's shadow would stand round the thing as a pale box
            im = Image.open(f).convert("RGBA"); q = im.getchannel("A").point(lambda v: 0 if v < 40 else round((v - 40) * 255 / 215)); im.putalpha(q); b = q.getbbox()
            if b: im.crop(b).save(os.path.join(p, "new", os.path.basename(f)))
    R = TW.rows(plan); T = safe.read_json(os.path.join(st, "things.json"), {}); P = [{"n": r["n"], "a": r["a"], "b": r["b"] if k + 1 < len(R) else S["seconds"] + 1, "stress": re.sub(r"\(.*?\)", "", r["stressed word"]).strip(" *\"'"), "person": "cut out" in r["speaker"].lower() and r["speaker"].lower().startswith("full"), "on": ground(r), "comes": comes(r["comes and goes"]) if k else "cut", "crop": bars(d, (r["a"] + r["b"]) / 2)} for k, r in enumerate(R)]
    for a, b in zip(P, P[1:]): a["b"] = b["a"]
    safe.write_text(os.path.join(p, "data.js"), "const PLAN = " + json.dumps(P) + ";\nconst THINGS = " + json.dumps(T) + ";\n")
    safe.write_text(os.path.join(p, "index.html"), f'<!doctype html><html><head><meta charset="utf-8"><meta name="camera" content="gpu"><style>html,body{{margin:0;background:#000;width:{S["w"]}px;height:{S["h"]}px;overflow:hidden}}</style></head><body>\n' + "".join(f'<script src="{f}"></script>' for f in ("talk.js", "data.js", "lib.js", "stage.js", "film.js")) + "</body></html>")
    f = os.path.join(p, "film.js")
    if not os.path.isfile(f): safe.write_text(f, "\n".join(f"row({x['n']},{{on:'{x['on']}',comes:'{x['comes']}'{',person:true' if x['person'] else ''}}});" for x in P))
    return P
def make(job, maker):
    import flow_work as FW
    d, plan = TW.data(job, "home"), TW.data(job, "plan"); TW.bench_of(job, d, {}); mark = os.path.join(d, "planned.json"); same = safe.read_json(mark) == plan; f = os.path.join(d, "page", "film.js"); K.talk_js(d)
    if not same and os.path.isfile(f): os.replace(f, f[:-3] + " of the plan before.txt")
    P = lay_stage(job, d, plan); safe.write_json(mark, plan); text = FW.own_things(job.agent) + [FW.told(job.run.Q[x], job.read(x)) for x in job.used]; again = bool(job.notes or job.problems)
    if again and job.agent.get("mender"): job.agent = {**job.agent, "model": job.agent["mender"]}      # its skill names a cheaper model for corrections: a named fault in one file is small work
    text += [f"The picture is {K.setup(d)['w']} x {K.setup(d)['h']} points, {'upright: things stand below or above the face, giant words are at most 92 wide' if K.setup(d)['h'] > K.setup(d)['w'] else 'lying: there is room beside the face'}.", "THE THINGS OF THE STORE\n" + "\n".join(f"{n}: {t['about']}, {t['w']} x {t['h']}" + (f", {t['frames']} frames" if t.get("frames") else "") for n, t in safe.read_json(os.path.join(d, "page", "things", "things.json"), {}).items()),
             ("film.js AS IT STANDS\n" if again else "film.js AS CODE LAID IT (it only says which ground and which passage it understood from the plan)\n") + text_of(f)] + asked(job)
    text.append("YOUR JOB NOW: " + ("correct what is named, in one `change`, look at those rows, and correct once more if it is still wrong. Nothing else changes." if again else "write film.js.")); w, over = W.hands(job, maker, d, ["footage", "read", "write", "change", "cutout", "look"], 60)
    try:
        said = maker.talk(job, w, "\n\n".join(text))
        for _ in range(2):
            if len(re.findall(r"^\s*row\(", text_of(f), re.M)) >= len(P) and (again or "draw" in text_of(f)): break
            said = maker.talk(job, w, "film.js does not hold every row of the plan yet. Write the whole of it.")
    finally: over.set(); w.close()
    return {**{g: content(f"{said}\n\nThe page lies in {os.path.relpath(d, os.path.dirname(HERE))}, state {B.state(d)}", [], {"home": d, "state": B.state(d)}) for g in job.gives}, "said": said}

def stills(job, maker):
    d, plan = TW.data(job, "home"), TW.data(job, "plan"); S = K.setup(d); up = S["h"] > S["w"]; n = int(round(S["seconds"] * FPS)); R = TW.rows(plan); L, seen, P = [], [], {}
    for r in R:
        a, b = r["a"], min(r["b"], S["seconds"]); s = b - a; L.append((r["n"], [min(n - 1, max(0, round(x * FPS))) for x in ((a + .3 * s, a + .6 * s, b - .16) if s < 1.3 else (a + .12, a + .3 * s, a + .5 * s, a + .75 * s, b - .16))]))
    with safe.heavy("stills of a page", sort="stills"):
        for k in range(0, len(L), 5):
            job.check(); job.tell("Stills of every row", k / len(L)); p, said, _, _ = B.mine(d, [f for _, F in L[k:k + 5] for f in F]); P.update(p); seen += [x for x in said if x not in seen]
    cols, w, per = (5, 300, 3) if up else (5, 384, 7); out = os.path.join(d, "stills"); shutil.rmtree(out, ignore_errors=True); os.makedirs(out); sheets = []; mark = B.state(d)
    for k in range(0, len(L), per):
        f = os.path.join(out, f"stills {mark}, part {k // per + 1}.jpg"); B.board([[(P[x], f"row {r}, {x / FPS:.1f} s") for x in F] for r, F in L[k:k + per]], cols, w).save(f, quality=86); sheets.append(f)
    text = "What the stage saw (check it on the still):\n" + ("\n".join("- " + re.sub(r"^(log|error|warning): ", "", x) for x in seen) or "- nothing"); return {**{g: content("Five stills of every row.", sheets) if job.run.Q[g]["kind"] == "list" else content(text) for g in job.gives}, "said": f"{len(P)} stills, code named {len(seen)} things"}
