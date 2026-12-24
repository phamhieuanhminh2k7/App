# the three late changes on every way.  python ".../fix.py" a|b|c NAME ...
import os, sys, json, re, shutil, time, subprocess
from concurrent.futures import ThreadPoolExecutor
H = os.path.relpath(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/"); sys.path.insert(0, H); sys.path.insert(0, "tools")
from runner import *
NEW12 = "Round and round, the same coolant hauls heat outside, day and night."
WISH = "Make the main part bigger and red."
def newtimes(which):
    d = f"{H}/fixes/{which}"; os.makedirs(d, exist_ok=True)
    if which == "a":
        L = rd(f"{H}/base/script.txt").splitlines(); L[11] = NEW12; wr(f"{d}/script.txt", "\n".join(L) + "\n"); node(f"{KITDIR}/kit/film.mjs", "times", d)
    elif which == "c":                                    # the narrator says lines 6 to 11 a quarter slower
        X = json.loads(rd(f"{H}/base/times.json")); a, b = X["lines"][5]["s"], X["lines"][10]["e"]; K = 1.25
        warp = lambda t: t if t <= a else a + (t - a) * K if t <= b else t + (b - a) * (K - 1)
        for o in X["lines"] + X["words"]: o["s"], o["e"] = round(warp(o["s"]), 3), round(warp(o["e"]), 3)
        X["length"] = round(warp(X["length"]), 2); wr(f"{d}/times.json", json.dumps(X))
    else: shutil.copy(f"{H}/base/times.json", f"{d}/times.json")
    return f"{d}/times.json"
def times_of(which): return f"{H}/fixes/{which}/times.json"
def fix(which, name):
    R, F, times = f"{H}/{name}", f"{H}/fixes/{which}/{name}", times_of(which); way = name[:2]
    shutil.rmtree(F, ignore_errors=True); os.makedirs(F + "/raw"); n0 = nrows(R); t0 = time.time()
    before = json.loads(rd(f"{R}/video.check.json")); out = {"name": name, "fix": which, "looked_again": [], "named_by_code": []}
    X = json.loads(rd(times)); video = f"{F}/video.js"
    if which == "c": shutil.copy(f"{R}/video.js", video)                      # no model: code moves the seconds
    elif way == "W1":
        ch = (f"The narrator's line 12 was changed to: \"{NEW12}\" (was: \"{T['lines'][11]['text']}\"). The new seconds of the lines: " + ", ".join(f"{i+1}: {l['s']:.1f}-{l['e']:.1f}" for i, l in enumerate(X['lines']))) if which == "a" else f"The owner's note: \"{WISH}\" (the main part is the compressor)."
        t = ask(R, f"fix-{which}:alone", "sonnet", f"Here is the JavaScript of a video made from this order.\n\n{ORDER}\n# The drawing kit\n{CARD}\n```js\n{rd(f'{R}/video.js')}```\n{ch}\nChange only what this needs. Answer with ONLY the whole corrected file.", f"{F}/raw/fix.txt")
        wr(video, code_of(t)); out["looked_again"] = ["Sonnet, whole file"]
    elif way == "W3":
        files = {n: rd(f"{R}/roles/{n}.js") for n, _, _ in NINE}; sheet = rd(f"{R}/sheet.js"); job = {n: j for n, _, j in NINE}
        if which == "a": who = sorted({n for n, ids, _ in NINE for i in ids if i in NEEDS12}) + ["labels"]; ch = f"The narrator's line 12 was changed to: \"{NEW12}\" (was: \"{T['lines'][11]['text']}\")."
        else: who = ["compressor"]; ch = f"The owner's note: \"{WISH}\""
        out["named_by_code"] = who
        def one(n):
            t = ask(R, f"fix-{which}:{n}", "haiku", f"YOUR ROLE: {n}. {job[n]}{JOB_END}\n\n// ===== your file as it is now =====\n{files[n]}\n\n{ch}\nIf your file needs no change answer the one word UNCHANGED, else answer with ONLY your whole corrected file.", f"{F}/raw/{n}.txt", system=nine_system(sheet))
            if t and "UNCHANGED" not in t[:40]: files[n] = code_of(t); return n
        with ThreadPoolExecutor(6) as pool: out["looked_again"] = who; out["changed"] = [n for n in pool.map(one, who) if n]
        nine_join(F, files, sheet)
    else:
        kind = "stage" if way == "W5" else "parts"; rows = json.loads(rd(f"{R}/table.json")); shutil.copy(f"{R}/kit.js", f"{F}/kit.js"); tweak = {}; system = f"{WORKER}\n\n{ORDER}"
        if which == "a":
            def one(role):
                text = ROW_SHOW[kind] if role == "show" else ROW_WORD if role == "words" else ROW_SHOW[kind] + "\n" + ROW_WORD
                t = ask(R, f"fix-a:{role}", "haiku", f"YOUR ROLE: {role}. {text}\n\nThe narrator's line 12 was changed from \"{T['lines'][11]['text']}\" to \"{NEW12}\".\nThe rows of lines 11 to 13 now:\n{json.dumps(rows[10:13])}\nAnswer with ONLY the JSON object of row 12 (keep what still fits; you write only your own fields).", f"{F}/raw/{role}.txt", system=system)
                m = re.search(r"\{.*\}", t or "", re.S)
                try: return json.loads(m.group(0))
                except Exception: return None
            who = ["show", "words"] if way != "W4" else ["alone"]; out["named_by_code"] = out["looked_again"] = who
            with ThreadPoolExecutor(2) as pool: got = dict(zip(who, pool.map(one, who)))
            for role, g in got.items():
                if isinstance(g, list): g = next((r for r in g if isinstance(r, dict) and r.get("line") == 12), None)
                if not isinstance(g, dict): continue
                keys = ["word"] if role == "words" else [k for k in g if k not in ("line", "word")] if role == "show" else [k for k in g if k != "line"]
                new = dict(rows[11], **{k: g[k] for k in keys if k in g})
                if not table_faults(rows[:11] + [new] + rows[12:], kind): rows[11] = new
        else:
            t = ask(R, "fix-b:note", "haiku", f"A note of the owner about a video: \"{WISH}\"\nThe parts of the video: {PARTLIST}; the MAIN part is the compressor.\nAnswer with ONLY JSON: {{\"part\": name, \"scale\": how much bigger (1.0 = as now), \"color\": \"#rrggbb\"}}", f"{F}/raw/note.txt", system=WORKER)
            j = jsonin(t) or {}; tweak = {j.get("part", "compressor"): {"scale": float(j.get("scale", 1.3)), "color": j.get("color")}}; out["looked_again"] = ["one note reader"]; out["tweak"] = tweak
        wr(f"{F}/table.json", json.dumps(rows)); compose(F, kind, rows, tweak)
    res = check(video, times)
    rows_ = [json.loads(l) for l in open(f"{R}/ledger.jsonl", encoding="utf-8")][n0:] if os.path.exists(f"{R}/ledger.jsonl") else []
    lost = [f"{i+1}:{p}" for i, (a, b) in enumerate(zip(before["acted"], res["acted"])) for p in a if p not in b]
    out.update(dollars=round(sum(x["dollars"] for x in rows_), 5), model_seconds=round(max(x["start"] + x["seconds"] for x in rows_) - min(x["start"] for x in rows_), 1) if rows_ else 0, calls=len(rows_),
               faults_before=before["n"], faults_after=res["n"], types=sorted({f"{f['type']}:{f['id']}" for f in res["faults"]}), acts_lost=lost)
    if which == "b":
        a, b = before["compressor"], res["compressor"]; out["compressor_area_x"] = round(b.get("area", 0) / max(1, a.get("area", 1)), 2); out["main_colour_after"] = b.get("main", [None])[:2]
        other = [f for f, (x, y) in enumerate(zip(before["sig"], res["sig"])) if any(x.get(k) != y.get(k) for k in IDS if k not in ("compressor", "heat", "coolant"))]; out["seconds_where_other_parts_changed"] = len(other)
    if which == "a":
        la = [X["lines"][11]["s"] - 1, X["lines"][11]["e"] + 1]; other = [i for i, (x, y) in enumerate(zip(before["sig"], res["sig"])) if (i + .4) < T["lines"][11]["s"] - 1 and x != y]; out["seconds_before_line12_changed"] = len(other)
    wr(f"{F}/fix.json", json.dumps(out, indent=1)); print(json.dumps(out), flush=True)
NEEDS12 = ["coolant", "heat"]
if __name__ == "__main__":
    which, names = sys.argv[1], sys.argv[2:]; newtimes(which)
    with ThreadPoolExecutor(4) as pool: list(pool.map(lambda n: fix(which, n), names))
