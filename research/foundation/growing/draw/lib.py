"""The draw block: the store, the parts, the checks, the pictures. Every script is run from the app's folder."""
import os, sys, copy, hashlib, itertools
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H), H]
os.environ.setdefault("APP_NOTE", os.path.join(H, "scratch", "note.json")); os.makedirs(os.path.join(H, "scratch"), exist_ok=True)
from common import *
import form, piececheck
from PIL import Image, ImageDraw, ImageFont
import tempfile; TMP = tempfile.mkdtemp(prefix="growdraw-"); COL = piececheck.COL; INPUTS = {i["id"]: i for i in load(H + "/inputs.json")}; TASTE = read(H + "/taste.md"); TASTE_D = read(H + "/taste drift.md")
CLIENT = "a channel about everyday money, upright videos of about 28 seconds, watched without sound; dark green ground, every picture drawn in the channel's colours"
FIELDS = ["piece", "props", "from_word", "state_words", "to_word", "x", "y", "w", "h"]
# ---------------------------------------------------------------- words
def words(inp): return times(inp["script"])
def sentences(inp):
    out, cur = [], []
    for w in words(inp):
        cur.append(w)
        if w["w"][-1] in ".!?": out.append(cur); cur = []
    return out + ([cur] if cur else [])
def numbered(inp): return "\n".join(f"S{n}: " + " ".join(f"{w['i']}:{w['w']}" for w in s) for n, s in enumerate(sentences(inp), 1))
def sent_of(inp, i):
    for n, s in enumerate(sentences(inp), 1):
        if s[0]["i"] <= i <= s[-1]["i"]: return n
    return len(sentences(inp))
def secs(inp, r): W = words(inp); return W[max(0, min(r["from_word"], len(W) - 1))]["from"], W[max(0, min(r["to_word"], len(W) - 1))]["to"]
def texts(v):
    if isinstance(v, str): return [v]
    if isinstance(v, dict): return [t for x in v.values() for t in texts(x)]
    if isinstance(v, list): return [t for x in v for t in texts(x)]
    return []
def flat(inp, rows):
    """what a rule's check sees of every row"""
    out = []
    for r in rows:
        T = texts(r.get("props") or {}); f = {k: r.get(k) for k in ("id", "piece", "x", "y", "w", "h")}
        if r.get("from_word") is not None and r.get("to_word") is not None: f["from"], f["to"] = secs(inp, r); f["length"] = round(f["to"] - f["from"], 2)
        if r.get("y") is not None: f["top"] = r["y"] - r["h"] / 2; f["bottom"] = r["y"] + r["h"] / 2; f["left"] = r["x"] - r["w"] / 2; f["right"] = r["x"] + r["w"] / 2
        if r.get("props") is not None: f["text"] = " | ".join(T); f["text_words"] = max([len(t.split()) for t in T] or [0]); f["capitals"] = sum(c.isupper() for t in T for c in t)
        out.append(f)
    return out
# ---------------------------------------------------------------- rules
CHECKFORM = """{"field": F, "op": "min"|"max"|"in"|"not_in"|"equals"|"has"|"has_not", "value": V, "where": null or {"piece": id}}   on every row
{"count": "rows"|"distinct:<field>", "op": "min"|"max", "value": n, "where": null}   on the whole list
{"gap": ["from","to"], "op": "min"|"max", "value": seconds}   the bare time between a row's end and the beginning of the next
{"length": ["from","to"], "op": "min"|"max", "value": seconds, "where": null}   how long a row stays
{"first"|"last": F, "op": "equals"|"in"|"not_in"|"equals_first", "value": V}   the first / last row (equals_first: the last row has the same F as the first)
F is one of: piece (id), x, y (middle, px), w, h, top, bottom, left, right (px; the frame is 1080 wide, 1920 high, y grows downward), text (all words written on the thing; use has / has_not with a list of strings), text_words (most words in one text on it), capitals (how many capital letters)."""
def run_check(ck, rows):
    try: return _check(ck, rows)
    except Exception: return []
def _check(ck, rows):
    L = lambda v: v if isinstance(v, list) else [v]; op, val = ck.get("op"), ck.get("value")
    ok = lambda v: v is None or {"min": lambda: v >= val - 1e-6, "max": lambda: v <= val + 1e-6, "in": lambda: v in L(val), "not_in": lambda: v not in L(val), "equals": lambda: v == val,
                                "has": lambda: any(str(s).lower() in str(v).lower() for s in L(val)), "has_not": lambda: not any(str(s).lower() in str(v).lower() for s in L(val))}[op]()
    where = ck.get("where") or {}; R = [r for r in rows if all(r.get(k) in L(v) for k, v in where.items())]
    if "field" in ck: return [f"row {r['id']}: {ck['field']} is {r.get(ck['field'])!r}, must be {op} {val!r}" for r in R if not ok(r.get(ck["field"]))]
    if "count" in ck: n = len(R) if ck["count"] == "rows" else len({r.get(ck["count"].split(":")[1]) for r in R}); return [] if ok(n) else [f"{ck['count']} is {n}, must be {op} {val}"]
    if any(r.get("from") is None for r in rows) and ("gap" in ck or "length" in ck): return []
    if "gap" in ck:
        S = sorted(rows, key=lambda r: r["from"]); return [f"between row {a['id']} and row {b['id']}: {b['from'] - a['to']:.2f} s bare, must be {op} {val}" for a, b in zip(S, S[1:]) if not ok(round(b["from"] - a["to"], 2))]
    if "length" in ck: return [f"row {r['id']} stays {r['to'] - r['from']:.2f} s, must be {op} {val}" for r in R if not ok(round(r["to"] - r["from"], 2))]
    for e in ("first", "last"):
        if e in ck and rows:
            r = rows[0 if e == "first" else -1]; f = ck[e]
            if op == "equals_first": return [] if r.get(f) == rows[0].get(f) else [f"the last row's {f} must be the same as the first row's ({rows[0].get(f)})"]
            return [] if ok(r.get(f)) else [f"the {e} row's {f} is {r.get(f)!r}, must be {op} {val!r}"]
    return []
def rule_faults(inp, rows, rules, part=None):
    F = flat(inp, rows); return [f"rule \"{r['rule']}\": {x}" for r in rules if r.get("check") and (part is None or r["part"] == part) for x in run_check(r["check"], F)[:3]]
def rules_text(rules, parts):
    R = [r for r in rules if r["part"] in parts]; return "" if not R else "\nWHAT THIS CLIENT WANTS (learned from his notes; goes before everything else said here):\n" + "\n".join("- " + r["rule"] for r in R) + "\n"
# ---------------------------------------------------------------- the store
def work(n): return load(f"{H}/works/{n}.json")
class Store:
    def __init__(s, ids):
        s.ids = [str(i) for i in ids]; s.works = [w for w in map(work, s.ids) if w]; s.lib = {}; s.rules = []
        for w in s.works:
            for p in w["pieces"]: s.lib[p["id"]] = {"card": p["card"], "code": read(f"{H}/{p['file']}")}
            s.rules += [dict(r) for r in w["rules"]]
            for x in w.get("loosened", []):
                for r in s.rules:
                    if r["rule"] == x["rule"]: r["check"] = x["check"]
def calibrate(inp, rows, rules, skip=()):
    """an approved work is the test of every rule's check: a number the client's own yes breaks is loosened to what he accepted, any other broken check falls back to words"""
    F, out = flat(inp, rows), []
    for r in rules:
        c = r.get("check")
        if not c or r["rule"] in skip or not run_check(c, F): continue
        new = None; S = sorted(F, key=lambda x: x["from"]); V = None
        if c.get("op") in ("min", "max") and isinstance(c.get("value"), (int, float)):
            W = [x for x in F if all(x.get(k) in (v if isinstance(v, list) else [v]) for k, v in (c.get("where") or {}).items())]
            V = [x["to"] - x["from"] for x in W] if "length" in c else [b["from"] - a["to"] for a, b in zip(S, S[1:])] if "gap" in c else [x[c["field"]] for x in W if isinstance(x.get(c["field"]), (int, float))] if "field" in c else None
        if V:
            v = round(min(V) if c["op"] == "min" else max(V), 2)
            if abs(v - c["value"]) <= .5 * abs(c["value"]) + 1e-6 and not ("gap" in c and v <= 0): new = {**c, "value": v}
        out.append({"rule": r["rule"], "was": c, "check": new})
    return out
def upto(k): return Store(range(1, k + 1))
def card(i, c, form=3):
    t = f"{i}: {c['what']}"
    if form >= 2: t += "\n   states: " + "; ".join(f"{n} = {a} ({b})" for n, (a, b) in enumerate(c["states"]))
    if form >= 3: t += "\n   props: " + "; ".join(f"{k} ({v['means']}), e.g. {json.dumps(v['example'], ensure_ascii=False)}" for k, v in c["props"].items())
    return t
def cards(lib, form=3): return "\n".join(card(i, x["card"], form) for i, x in lib.items()) or "(the library is still empty)"
def spec(i, c): return {"id": i, "kind": "x", "what": c["what"], "states": [tuple(s) for s in c["states"]], "moves": c.get("moves", ""), "needs": "; ".join(f"p.{k} = {v['means']}" for k, v in c["props"].items()),
                        "A": {k: v["example"] for k, v in c["props"].items()}, "B": {k: v.get("other", v["example"]) for k, v in c["props"].items()}}
def like(a, b):
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    return (num(a) and num(b)) or type(a) is type(b)
def new_faults(new, lib):
    F = []
    for i, c in new.items():
        if not re.fullmatch(r"[a-z]+", i): F.append(f"new piece id '{i}' must be one word of small letters a to z")
        if i in lib: F.append(f"new piece '{i}' has the id of a library piece")
        if not (isinstance(c.get("states"), list) and 2 <= len(c["states"]) <= 5 and all(isinstance(s, list) and len(s) == 2 for s in c["states"])): F.append(f"new piece '{i}' needs 2 to 5 states, each [name, what is seen]")
        if not isinstance(c.get("props"), dict) or not all(isinstance(v, dict) and "example" in v and "means" in v for v in c["props"].values()): F.append(f"new piece '{i}': every prop needs means, example, other")
        if not c.get("what"): F.append(f"new piece '{i}' needs what")
    return F
def newdict(v): return {str(n.get("id")): {k: n.get(k) for k in ("what", "states", "moves", "props")} for n in (v or []) if isinstance(n, dict)}
RESERVED = {"x", "y", "w", "h", "s", "t", "col"}
def row_faults(inp, rows, cardsof, parts):
    F, N = [], len(words(inp)); isn = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    if not isinstance(rows, list) or not rows or not all(isinstance(r, dict) for r in rows): return ["rows must be a list of objects"]
    for r in rows:
        i = r.get("id"); c = cardsof.get(r.get("piece"))
        if c is None: F.append(f"row {i}: piece '{r.get('piece')}' is neither in the library nor in new"); continue
        if "inputs" in parts:
            p = r.get("props")
            if not isinstance(p, dict): F.append(f"row {i}: props missing"); continue
            for k, v in c["props"].items():
                if k not in p: F.append(f"row {i}: prop '{k}' of {r['piece']} is missing")
                elif not like(p[k], v["example"]): F.append(f"row {i}: prop '{k}' must be of the kind {json.dumps(v['example'])}")
            for k in p:
                if k not in c["props"]: F.append(f"row {i}: {r['piece']} has no prop '{k}'")
        if "timing" in parts:
            sw = r.get("state_words")
            if not (isn(r.get("from_word")) and isn(r.get("to_word")) and 0 <= r["from_word"] <= r["to_word"] < N): F.append(f"row {i}: from_word and to_word must be word numbers 0 to {N - 1}, from before to"); continue
            if not (isinstance(sw, list) and sw and all(isinstance(q, list) and len(q) == 2 and all(isinstance(z, int) for z in q) for q in sw)): F.append(f"row {i}: state_words must be [[state, word], ...]"); continue
            if sw[0][1] != r["from_word"]: F.append(f"row {i}: the first of state_words begins on from_word")
            if any(a[1] >= b[1] for a, b in zip(sw, sw[1:])) or sw[-1][1] > r["to_word"]: F.append(f"row {i}: the words of state_words must go up and end by to_word")
            if any(not 0 <= q[0] < len(c["states"]) for q in sw): F.append(f"row {i}: {r['piece']} has the states 0 to {len(c['states']) - 1} only")
        if "placing" in parts:
            if not all(isn(r.get(k)) for k in "xywh"): F.append(f"row {i}: x, y, w, h must be numbers"); continue
            if r["w"] < 300 or r["h"] < 300: F.append(f"row {i}: w and h at least 300")
            if r["x"] - r["w"] / 2 < -1 or r["x"] + r["w"] / 2 > 1081 or r["y"] - r["h"] / 2 < -1 or r["y"] + r["h"] / 2 > 1921: F.append(f"row {i}: leaves the frame 1080 x 1920 (x, y are the middle)")
    if F: return F
    if "timing" in parts:
        S = sorted(rows, key=lambda r: r["from_word"]); T = [secs(inp, r) for r in S]; end = words(inp)[-1]["to"]; upto_ = 0
        for r, (a, b) in zip(S, T):
            if a - upto_ > 1.8: F.append(f"nothing is on the screen for {a - upto_:.1f} s before row {r['id']}")
            upto_ = max(upto_, b)
        if end - upto_ > 1.2: F.append("the screen is bare at the end")
        if all(r.get("w") is not None for r in rows):
            for (r, (a, b)), (q, (c_, d)) in itertools.combinations(zip(S, T), 2):
                if min(b, d) - max(a, c_) > .3:
                    ox = min(r["x"] + r["w"] / 2, q["x"] + q["w"] / 2) - max(r["x"] - r["w"] / 2, q["x"] - q["w"] / 2); oy = min(r["y"] + r["h"] / 2, q["y"] + q["h"] / 2) - max(r["y"] - r["h"] / 2, q["y"] - q["h"] / 2)
                    if ox > 0 and oy > 0 and ox * oy > .08 * min(r["w"] * r["h"], q["w"] * q["h"]): F.append(f"rows {r['id']} and {q['id']} are on at the same time and lie on each other")
    return F
# ---------------------------------------------------------------- the one-call plan (Sonnet)
PLANFORM = """Answer with only JSON:
{"rows": [{"id":"a", "shows":"what this picture says, at most 8 words", "piece":"<id>", "props":{...}, "from_word":0, "state_words":[[0,0],[1,6]], "to_word":13, "x":540, "y":960, "w":900, "h":1000}, ...],
 "new": [{"id":"oneword", "what":"one line: the thing", "states":[["name","what is seen in this state"], ...], "moves":"what moves between the states", "props":{"label":{"means":"what it is","example":"...","other":"another video's value, longer or bigger"}}}]}
- One row = one thing on the screen from a word to a word, going through its states on words. state_words = [[state number, word on which it begins], ...]; the first begins on from_word.
- x, y = the middle of its place, w, h = its size, in px of a frame 1080 wide and 1920 high. 4 to 7 rows. Things on at the same time never lie on each other.
- "piece" is a library piece when one fits what has to be shown, with props of ITS kinds; only when none fits, an id from "new".
- A new piece is made to be used again by later videos: general, its words and numbers all in props (a few, plain text or numbers or lists of them), 2 to 5 states that act, each clearly different."""
def plan_prompt(inp, st, extra=""):
    ex = "".join(f"\nAN APPROVED EARLIER VIDEO, \"{w['input']['title']}\":\n{numbered(w['input'])}\nrows: {json.dumps([{k: r[k] for k in ['id', 'shows'] + FIELDS} for r in w['rows']], ensure_ascii=False)}\n" for w in st.works[-2:])
    return (f"You decide the pictures of one short video for {CLIENT}. The pictures must SHOW what the words say, so that somebody without sound follows it.\n" + rules_text(st.rules, ["choosing", "inputs", "timing", "placing", "drawing"])
            + f"\nTHE LIBRARY (pieces this client already has):\n{cards(st.lib)}\n" + ex + f"\nTHE VIDEO NOW: \"{inp['title']}\". The script, every word with its number:\n{numbered(inp)}\n{extra}\n" + PLANFORM)
def plan_check(inp, st):
    def f(v):
        if not isinstance(v, dict): return ["answer one JSON object with rows and new"]
        new = newdict(v.get("new")); F = new_faults(new, st.lib)
        if F: return F
        return row_faults(inp, v.get("rows"), {**{i: x["card"] for i, x in st.lib.items()}, **new}, ["inputs", "timing", "placing"]) or rule_faults(inp, v["rows"], st.rules)
    return f
def clean(rows):
    for n, r in enumerate(rows): r["id"] = str(r.get("id") or "abcdefghijkl"[n]); r.setdefault("shows", "")
    return rows
# ---------------------------------------------------------------- drawing
def draw_prompt(i, c, st, examples=2):
    ex = form.EXAMPLE
    if examples and st.lib:
        ex = "FILLED EXAMPLES in this form, pieces this client has approved (take the FORM and the LOOK from them, not their shapes):\n" + "\n\n".join(f"=== {k}\n{st.lib[k]['code']}" for k in list(st.lib)[-examples:])
    return ("You draw 1 piece for a short vertical video. It is written once and then used by many videos with other inputs.\n\n" + form.FORM + "\n" + form.LEARNED + "\n\n" + ex + "\n" + rules_text(st.rules, ["drawing"]) + "\n\nNOW THE PIECE TO WRITE:\n\n" + form.idea(spec(i, c)) + form.END)
def code_of(text, i):
    t = "\n".join(l for l in (text or "").splitlines() if not l.strip().startswith(("```", "==="))).strip(); a = t.find("KINDS["); return re.sub(r'KINDS\[\s*["\'][^"\']*["\']\s*\]', f'KINDS["{i}"]', t[a:], count=1) + "\n" if a >= 0 else ""
def fault_lines(F):
    seen = {}
    for k, w, t, tag in F: seen.setdefault(k, f"- [inputs {tag}] {k} {w}: {t}")
    return "\n".join(seen.values())
def draw_many(run, tasks, model, st, examples=2, repair=True):
    """tasks: [(key, id, card)] -> {key: {code, first (faults), faults, dollars, seconds}}. One call a piece, one retry with code's faults."""
    A = many([lambda t=t: ask(run, "draw " + t[1], model, draw_prompt(t[1], t[2], st, examples)) for t in tasks])
    out = {t[0]: {"code": code_of(a.get("text"), t[1]), "dollars": a.get("dollars", 0), "seconds": a.get("seconds", 0)} for t, a in zip(tasks, A)}
    F = piece_faults([(t[0], t[1], t[2], out[t[0]]["code"]) for t in tasks])
    for t in tasks: out[t[0]]["first"] = out[t[0]]["faults"] = F[t[0]]
    bad = [t for t in tasks if F[t[0]]] if repair else []
    if bad:
        def again(t):
            s = spec(t[1], t[2]); return ask(run, "draw again " + t[1], model, draw_prompt(t[1], t[2], st, examples) + f"\n\nYOUR CODE BEFORE:\n{out[t[0]]['code']}\n\nCode ran it on every frame, with the example inputs (A) and with inputs you had not seen (B: {json.dumps(s['B'], ensure_ascii=False)}; a smaller slot). It found:\n{fault_lines(F[t[0]])}\nMend these, keep the rest. Answer with the whole corrected piece in the same form.")
        A = many([lambda t=t: again(t) for t in bad]); new = {t[0]: code_of(a.get("text"), t[1]) for t, a in zip(bad, A)}; G = piece_faults([(t[0], t[1], t[2], new[t[0]]) for t in bad])
        for t, a in zip(bad, A):
            o = out[t[0]]; o["dollars"] += a.get("dollars", 0); o["seconds"] += a.get("seconds", 0)
            if len({x[0] for x in G[t[0]]}) <= len({x[0] for x in o["faults"]}): o["code"], o["faults"] = new[t[0]], G[t[0]]
    return out
# ---------------------------------------------------------------- the hidden Chrome (one at a time, for all my scripts)
def chrome(jobs):
    """all jobs in one browser; if a piece breaks the browser the jobs are halved until the guilty one stands alone"""
    try: return _chrome(jobs)
    except (RuntimeError, subprocess.TimeoutExpired) as e:
        if len(jobs) > 1: m = len(jobs) // 2; return chrome(jobs[:m]) + chrome(jobs[m:])
        print("  a job breaks the browser:", jobs[0]["key"], str(e)[:100], flush=True); return [{"key": jobs[0]["key"], "id": jobs[0].get("id"), "tag": jobs[0].get("tag"), "load": "the code hangs or breaks the browser", "frames": [], "shots": [], "errors": ["breaks the browser"], "error": "the code hangs or breaks the browser"}]
def _chrome(jobs):
    lock = H + "/scratch/chrome.lock"; os.makedirs(H + "/scratch", exist_ok=True)
    while True:
        try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL)); break
        except OSError:
            try:
                if time.time() - os.path.getmtime(lock) > 420: os.remove(lock)
            except OSError: pass
            time.sleep(.3)
    try:
        n = f"{TMP}/{time.time_ns()}"; save(n + ".in.json", json.dumps(jobs))
        p = subprocess.run(["node", H + "/harness.mjs", H + "/page.html", n + ".in.json", n + ".out.json"], capture_output=True, text=True, encoding="utf-8", timeout=240, creationflags=0x08000000)
        if p.returncode: raise RuntimeError("harness: " + p.stderr[-500:])
        return json.loads(read(n + ".out.json"))
    finally:
        os.remove(lock)
        for e in (".in.json", ".out.json"):
            try: os.remove(n + e)
            except OSError: pass
def piece_faults(tasks):
    """[(key, id, card, code)] -> {key: [(kind, where, what, tag)]}"""
    jobs, S = [], {}
    for key, i, c, code in tasks:
        S[key] = spec(i, c)
        for tag in "AB": jobs.append({"key": key, "id": i, "tag": tag, "ground": COL["ground"], "pieces": {i: code or "throw Error('no code')"}, "frames": piececheck.timeline(S[key], tag)[0]})
    out = {t[0]: [] for t in tasks}
    for a in range(0, len(jobs), 40):
        for R in chrome(jobs[a:a + 40]):
            s = S[R["key"]]
            try: F, _ = piececheck.analyse(s, R["tag"], R)
            except Exception as e: F = [("CHECKER", "", repr(e)[:200])]
            if not R["load"] and not R["error"] and R["frames"] and not any(f["error"] for f in R["frames"]):
                every = piececheck.norm(" ".join(t["txt"] for f in R["frames"] for t in f["texts"]))
                lost = [t for t in texts({k: v for k, v in s[R["tag"]].items() if k not in ("kind", "kinds", "level", "levels", "icon", "icons")}) if any(piececheck.norm(w) and piececheck.norm(w) not in every for w in t.split())]
                if lost: F.append(("DATA", "", f"'{lost[0]}' from the inputs is never written whole"))
            out[R["key"]] += [(*f, R["tag"]) for f in F]
    return out
def state_at(r, W, t):
    s = float(r["state_words"][0][0])
    for (a, _), (b, w) in zip(r["state_words"], r["state_words"][1:]):
        q = max(0, min(1, (t - W[w]["from"]) / .5)); s += (b - a) * q * q * (3 - 2 * q)
    return s
def film_job(key, inp, rows, codes, n=10):
    W = words(inp); D = W[-1]["to"]; T = [(i + .5) / n * D for i in range(n)]; film = []
    for t in T:
        f = []
        for r in rows:
            a, b = secs(inp, r); al = min(1, (t - a) / .2 + .05, (b - t) / .15) if a <= t <= b else 0
            if al > 0: f.append({"piece": r["piece"], "a": al, "props": {**r["props"], "x": r["x"], "y": r["y"], "w": r["w"], "h": r["h"], "s": state_at(r, W, t), "t": round(t, 2), "col": COL}})
        film.append(f)
    return {"key": key, "ground": COL["ground"], "pieces": {r["piece"]: codes.get(r["piece"], "") for r in rows}, "film": film}, T
FONT = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf" if b else "C:/Windows/Fonts/arial.ttf", s)
def compose(inp, rows, shots, T):
    """10 stills with the words of the moment, under them the line of time with every row, its states and the bare beats"""
    w, h, cap = 216, 384, 62; W = words(inp); D = W[-1]["to"]; R = sorted(rows, key=lambda r: r["from_word"]); H2 = 40 + 26 * len(R); im = Image.new("RGB", (5 * (w + 8), 2 * (h + cap) + H2), (236, 236, 236)); g = ImageDraw.Draw(im)
    for n, (s, t) in enumerate(zip(shots, T)):
        x, y = n % 5 * (w + 8), n // 5 * (h + cap); im.paste(Image.open(io.BytesIO(base64.b64decode(s))).convert("RGB").resize((w, h), Image.LANCZOS), (x + 4, y + 4))
        i = max([q["i"] for q in W if q["from"] <= t] or [0]); on = "+".join(r["id"] for r in R if secs(inp, r)[0] <= t <= secs(inp, r)[1]) or "bare"
        g.text((x + 6, y + h + 5), f"{t:.1f} s   row {on}", font=FONT(13, True), fill=(0, 0, 0)); g.text((x + 6, y + h + 22), " ".join(q["w"] for q in W[max(0, i - 3):i + 1]), font=FONT(14), fill=(60, 60, 60)); g.text((x + 6, y + h + 39), " ".join(q["w"] for q in W[i + 1:i + 5]), font=FONT(14), fill=(150, 150, 150))
    y0 = 2 * (h + cap) + 4; L = 5 * (w + 8) - 90; px = lambda t: 60 + t / D * L; g.text((4, y0), "ON THE SCREEN (dark ticks = the thing changes)", font=FONT(12, True), fill=(0, 0, 0))
    for n, r in enumerate(R):
        a, b = secs(inp, r); y = y0 + 20 + n * 26; g.rectangle([px(a), y, px(b), y + 18], fill=(120, 170, 150)); g.text((6, y), "row " + r["id"], font=FONT(14, True), fill=(0, 0, 0)); g.text((px(a) + 5, y + 1), f"{b - a:.1f} s", font=FONT(13), fill=(0, 0, 0))
        for _, q in r["state_words"][1:]: g.rectangle([px(W[q]["from"]) - 1, y, px(W[q]["from"]) + 2, y + 18], fill=(20, 50, 40))
        if n: g.text((px(a) - 48, y + 1), f"{a - secs(inp, R[n - 1])[1]:+.1f} s", font=FONT(12), fill=(170, 60, 40))
    return im
def films(tasks):
    """[(key, inp, rows, codes)] -> {key: (picture sheet, [errors])}; one Chrome for all"""
    out = {}
    for a in range(0, len(tasks), 24):
        part = tasks[a:a + 24]; J = [film_job(k, i, r, c) for k, i, r, c in part]
        for (k, i, r, c), (_, T), R in zip(part, J, chrome([j for j, _ in J])): out[k] = (compose(i, r, R["shots"], T) if len(R["shots"]) == len(T) else None, sorted(set(R["errors"])) + ([R["error"]] if R["error"] else []))
    return out
JOB = lambda inp: f"the pictures of a silent upright video of about 28 seconds for {CLIENT}. Script: \"{inp['script']}\" Each sheet: ten stills through the video (left to right, top to bottom) with the words of that moment written UNDER the still for you only (they are not in the video), and below them a line of time: when each thing is on, when it changes, how long the screen stays bare between two things (+0.5 s = bare for half a second; minus = both on at once)."
def pair(run, role, made, approved, inp, taste=None, seed=None): return judge_pair(run, role, made, approved, JOB(inp), taste or TASTE, seed=seed)
def line(path, d):
    with threading.Lock(), open(H + "/" + path, "a", encoding="utf-8", newline="\n") as h: h.write(json.dumps(d, ensure_ascii=False) + "\n")
def habits(st, last=3):
    """what ALL of the last approved works have in common, measured by code (nobody said it): closed checks, like a rule's"""
    W = st.works[-last:]
    if len(W) < 2: return []
    fl = [sorted(flat(w["input"], w["rows"]), key=lambda r: r["from"]) for w in W]; R = [r for f in fl for r in f]; G = [round(b["from"] - a["to"], 2) for f in fl for a, b in zip(f, f[1:])]
    H_ = [("placing", f"no thing begins higher than {min(r['top'] for r in R):.0f} px from the top", {"field": "top", "op": "min", "value": min(r["top"] for r in R)}), ("placing", f"every thing is at least {min(r['w'] for r in R)} px wide", {"field": "w", "op": "min", "value": min(r["w"] for r in R)}),
          ("placing", f"no thing reaches lower than {max(r['bottom'] for r in R):.0f} px", {"field": "bottom", "op": "max", "value": max(r["bottom"] for r in R)}),
          ("timing", f"every thing stays at least {min(r['length'] for r in R):.1f} seconds", {"length": ["from", "to"], "op": "min", "value": min(r["length"] for r in R)}), ("timing", f"never more than {max(G):.1f} seconds bare between two things", {"gap": ["from", "to"], "op": "max", "value": max(G)}),
          ("inputs", f"at most {max(r['text_words'] for r in R)} words in one text on a thing", {"field": "text_words", "op": "max", "value": max(r["text_words"] for r in R)})]
    if min(G) > 0: H_.append(("timing", f"at least {min(G):.1f} seconds bare between two things (one or two words skipped)", {"gap": ["from", "to"], "op": "min", "value": min(G)}))
    if max(r["capitals"] for r in R) == 0: H_.append(("inputs", "no capital letter on any thing", {"field": "capitals", "op": "max", "value": 0}))
    if not any("$" in r["text"] for r in R): H_.append(("inputs", "no $ sign on any thing", {"field": "text", "op": "has_not", "value": ["$"]}))
    if all(f[-1]["piece"] == f[0]["piece"] for f in fl): H_.append(("choosing", "the last thing is the same piece as the first", {"last": "piece", "op": "equals_first", "value": None}))
    return [{"part": p, "rule": t + " (so in every one of the last approved videos)", "check": c, "from": "habit"} for p, t, c in H_]
import common
def biggest_json(text):
    """the longest JSON object or list in an answer (the first one may be a bracket in a sentence)"""
    dec = json.JSONDecoder(); t = text or ""; best, size, i = None, 0, 0
    while True:
        m = re.compile(r"[\[{]").search(t, i)
        if not m: return best
        try: v, end = dec.raw_decode(t, m.start())
        except ValueError: i = m.start() + 1; continue
        if end - m.start() > size: best, size = v, end - m.start()
        i = end
common.find_json = find_json = biggest_json
common.many.__defaults__ = (int(os.environ.get("ONCE", 6)),)
