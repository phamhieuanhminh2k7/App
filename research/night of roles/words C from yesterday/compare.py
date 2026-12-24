# every decision of yesterday's video as one row, held against what a run decided; writes DETACHED.md and match_<run>.json
#   python compare.py v1
import json, os, sys, re
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "../../../tools"))
from build import W, N, F, plain, state_of, fill_missing
from role_run import call_many
NAME = sys.argv[1]; load = lambda p: json.load(open(os.path.join(H, p), encoding="utf-8"))
Y, M = load("yesterday/decisions.json"), load(NAME + "/decisions.json")
word = lambda i: "nothing" if i is None else f"'{W[i]['w']}' (word {i}, {W[i]['s']:.1f} s)"
rows = []                                                                      # agent, decision, from what, seat, depends on, yesterday, ours, result
def row(agent, what, frm, seat, dep, y, m, res=None, show=None):
    if res is None: res = "same" if y == m else "differ"
    rows.append({"agent": agent, "what": what, "from": frm, "seat": seat, "dep": dep, "y": show[0] if show else y, "m": show[1] if show else m, "res": res})

# ---- director: the plan
yu = "sheet flat measure open folds side beside press fightback row swing compare grow moon dive strike creases collapse double explode shrink tip near lastfold".split(); mu = M["log"]["called"]
row("Director", "which colour set", "taste", "Haiku with choices", "nothing", "blue", M["stage"]["palette"])
for p in yu: row("Director", f"a moment for the piece '{p}'", "the script's meaning", "stronger model", "the object chosen; the piece before", "used", "used" if p in mu else "not used")
ORDER_Y = "sheet flat measure open folds side beside press fightback row swing compare grow moon dive strike creases collapse double explode shrink tip near lastfold".split()
for a, b in zip(ORDER_Y, ORDER_Y[1:]): row("Director", f"'{b}' comes after '{a}' (the handover)", "the script's order; what each piece leaves", "stronger model (code checks the join)", "both pieces", "in order",
                                          "in order" if a in mu and b in mu and mu.index(a) < mu.index(b) else "not so")

# ---- stagers: the word each move happens on
FROM = "word meaning + word seconds"
NAMES = {"beat": ("sheet", "the word the sheet beats on"), "printed": ("sheet", "the word printed on the sheet"), "flat": ("flat", "start of the tip to a hairline"), "flat_until": ("flat", "when it is flat"), "measure": ("measure", "when the arrows come"), "open": ("open", "when it opens again"),
         "side": ("side", "when the block shows its side"), "finger_in": ("beside", "when the object slides in"), "beside_word": ("beside", "which word names it"), "finger_out": ("beside", "when it leaves"), "press": ("press", "when the word falls on the block"),
         "limp": ("press", "when it goes limp"), "crouch": ("fightback", "when the block crouches"), "throw": ("fightback", "when it throws"), "row": ("row", "when the row runs"), "swing1": ("swing", "first swing"), "swing2": ("swing", "second swing"), "swing3": ("swing", "third swing"),
         "tower_show": ("compare", "when the first thing stands beside the column"), "grow1": ("grow", "growing starts (22)"), "grow2": ("grow", "one fold beats the building"), "space": ("grow", "space"), "climb": ("grow", "towards 42"), "arrive": ("grow", "passing the Moon"), "moon_line": ("moon", "the arrow line"),
         "dive": ("dive", "when the camera dives"), "number_off": ("dive", "when the big number leaves"), "crease1": ("creases", "first crease"), "crease2": ("creases", "second"), "crease3": ("creases", "third"), "fall_flat": ("collapse", "when the paper falls flat"),
         "double1": ("double", "first doubling"), "double2": ("double", "second"), "double3": ("double", "third"), "explode": ("explode", "the word of the biggest moment"), "shrink": ("shrink", "when it shrinks"), "tip": ("tip", "when it tips"), "stand": ("tip", "when it stands"), "near": ("near", "camera starts in"), "near_end": ("near", "camera is near"), "last": ("lastfold", "the last fold")}
ya, ma = Y["stage"]["anchors"], M["stage"]["anchors"]
for k, (ag, text) in NAMES.items():
    a, b = ya.get(k), ma.get(k); res = "same" if b is not None and abs(a - b) <= 1 else "worse" if b is None else "differ"
    row(f"Stager: {ag}", text, FROM, "code (the word that names it)" if k in ("printed", "beside_word", "explode") else "Haiku with a rule", "the director's span for this piece", a, b, res, (word(a), word(b)))
yf, mf = ya["folds"], ma.get("folds") or []
for n, a in enumerate(yf):
    near = [b for b in mf if abs(a - b) <= 1]
    row("Stager: folds", f"fold {n + 1} happens on", FROM, "Haiku with a rule", "the other folds", a, near[0] if near else (mf[n] if n < len(mf) else None), "same" if near else "differ" if n < len(mf) else "worse", (word(a), word(near[0] if near else (mf[n] if n < len(mf) else None))))
yl, ml = Y["stage"]["labels"], M["stage"]["labels"]
for k, text, seat in [("print", "what is printed on the sheet", "code (the printed word)"), ("side", "label on the block's side", "Haiku with a rule"), ("beside", "name on the object beside", "Haiku with a rule"), ("block", "label on the block", "code (count the folds)"),
                      ("presser", "the word that presses", "Haiku with a rule"), ("symbol", "the sign of the endless row", "Haiku with a rule"), ("big_number", "number dived into", "code"), ("big", "the two halves of the giant word", "code"), ("column", "word over the column number", "code")]:
    row("Stager: labels", text, "script", seat, "which piece", yl.get(k), ml.get(k))
for t in ["HAND", "YOU", "HOUSE", "TALLEST BUILDING"]: row("Stager: compare", f"'{t}' stands beside the column", "script + taste (steps between hand and building)", "stronger model or a rule of the piece", "grow", "shown", "shown" if t in ml.get("towers", []) else "missing", None if t in ml.get("towers", []) else "worse")
for i in (66, 67): row("Stager: compare", f"{word(i)} is drawn ON the building, not set as text", "taste", "stronger model or a rule of the piece", "the building being shown", "on it", "on it" if i in M["stage"]["tower_words"] else "as text")
for i in Y["stage"]["strikes"]: row("Word actor: strike", f"{word(i)} is struck out", "the word 'Not'", "Haiku with a rule", "the line it stands on", "struck", "struck" if i in M["stage"]["strikes"] else "not")

for i, at in ((82, [690, 600, 210]), (74, [540, 390, 260])):
    got = M["stage"].get("slots", {}).get(str(i))
    row("Picture placer", f"{word(i)} stands big INSIDE the drawing (beside the moon / in the sky), not in the text block", "the word names what is drawn", "Haiku with a rule (the piece offers the place)", "the piece being on", "in the drawing", "in the drawing" if got else "in the text", None if got else "worse")
for r in rows: r["picture"] = r["agent"].split(":")[0] not in ("Screen cutter", "Typesetter")
# ---- screens and type, held screen by screen of yesterday
ys = Y["screens"]; ms = M["screens"]; mstart = [s["start"] for s in ms]; mlines = {ln[0] for s in ms for ln in s["lines"] if ln}; mstress = {i for s in ms for i in s["stress"]}
painted = set(Y["painted"])
for s, nxt in zip(ys, ys[1:] + [{"start": N}]):
    a, b = s["start"], nxt["start"]
    if a: row("Screen cutter", f"a new screen starts at {word(a)}", "punctuation and pauses", "Haiku with a rule", "the screens around it", "cut", "cut" if a in mstart else "no cut")
    text = " ".join(W[i]["w"] for i in range(a, b))
    breaks = lambda starts: [i for i in range(a + 1, b) if i in starts and i not in painted]
    yb = breaks({ln[0] for ln in s["lines"] if ln}); mb = breaks(mlines | set(mstart))
    show = lambda br: " / ".join(" ".join(W[i]["w"] for i in range(x, y) if i not in painted) for x, y in zip([a] + br, br + [b]))
    row("Typesetter", f"lines of the screen at word {a}", "script + taste", "Haiku with a rule", "the screen cuts", yb, mb, "same" if yb == mb else "differ", (show(yb), show(mb)))
    yst = sorted(set(s["stress"]) - painted); mst = sorted(i for i in mstress if a <= i < b and i not in painted)
    row("Typesetter", f"stressed word of the screen at word {a}", "script + taste", "Haiku with a rule", "the lines", yst, mst, "same" if yst == mst else "differ", ([W[i]["w"] for i in yst] or "none", [W[i]["w"] for i in mst] or "none"))
# ---- everything code settles, counted so the list is whole (not measured: the same code decides for both sides or yesterday's hand numbers were replaced by a formula)
CODE = []
for s in ys:
    a = s["start"]
    for what, frm, dep in [("where the words stand", "what the piece leaves free", "the piece"), ("how big each line is", "line length + free box", "lines, stress"), ("ground colour", "which piece is on", "the piece"), ("text colour", "the ground", "ground")]:
        CODE.append({"agent": "Layout (code)", "what": f"{what}, screen at word {a}", "from": frm, "seat": "code", "dep": dep})
for i in sorted(painted): CODE.append({"agent": "Layout (code)", "what": f"{word(i)} is drawn by the piece, not set as text", "from": "the piece's labels", "seat": "code", "dep": "the piece"})
for k in NAMES: CODE.append({"agent": "Timer (code)", "what": f"how many frames before/after its word '{k}' moves", "from": "taste, fixed once in the drawing", "seat": "code", "dep": "word seconds"})
EYES = [("nothing lies on a word; no word outside the picture", "the drawn picture"), ("big moments are clean on the way in and out", "the drawn picture"), ("MOON stands big beside the drawn moon instead of in the text block", "taste"), ("is the lead over the building visible", "true scale vs readability")]

# ---- the differing ones: one Haiku call each says sensible or worse
full = " ".join(f"{i}:{w['w']}" for i, w in enumerate(W))
jobs = []
for n, r in enumerate(rows):
    if r["res"] != "differ": continue
    p = f"""A short "words on screen" video: a narrator speaks, the words appear, and a sheet of paper is folded and grows in the picture. Script as number:word : {full}
One decision was made twice. The decision: {r['what']} ({r['agent']}).
First choice: {r['y']}
Second choice: {r['m']}
Would a viewer find the second choice sensible (works about as well), or clearly worse (too early or late for the words, confusing, weaker)? Think it through, then answer on the last line with one word: SENSIBLE or WORSE."""
    jobs.append({"role": "judge", "model": "haiku", "prompt": p, "out": os.path.join(H, "runs", NAME + "_judge", f"{n}.txt"), "effort": "low"})
todo = [j for j in jobs if not os.path.exists(j["out"])]
if todo: call_many(todo, run=os.path.relpath(os.path.join(H, "runs", NAME + "_judge")))
for j in jobs:
    n = int(os.path.basename(j["out"])[:-4]); t = open(j["out"], encoding="utf-8").read().upper() if os.path.exists(j["out"]) else "WORSE"
    rows[n]["res"] = "sensible" if t.rfind("SENSIBLE") > t.rfind("WORSE") else "worse"
for r in rows:
    if r["res"] == "differ": r["res"] = "worse"
    if r["y"] == "used" and r["m"] != "used": r["res"] = "worse"
for r in rows: r.setdefault("picture", False)
tot = {k: sum(r["res"] == k for r in rows) for k in ("same", "sensible", "worse")}
json.dump({"total": len(rows), **tot, "code_rows": len(CODE), "rows": rows}, open(os.path.join(H, f"match_{NAME}.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

def table(head, L): return "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n" + "\n".join("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in L)
seats = {}
for r in rows + CODE: seats[r["seat"]] = seats.get(r["seat"], 0) + 1
agents = {}
for r in rows + CODE: agents.setdefault(r["agent"].split(":")[0], []).append(r)
PIC = [r for r in rows if r["picture"]]; pt = {k: sum(r["res"] == k for r in PIC) for k in ("same", "sensible", "worse")}
def seat_of(L): 
    c = {}
    for r in L: c[r["seat"]] = c.get(r["seat"], 0) + 1
    return "; ".join(f"{v} x {k}" for k, v in sorted(c.items(), key=lambda x: -x[1]))
GROUPS = [("Picture chooser", "which thing a phrase gets, in what order, what it takes over", [r for r in PIC if r["agent"] == "Director"], "the director (Opus once; see REPORT for a cheaper planner from a rule sheet)"),
          ("Picture drawer", "what the thing looks like and how it moves, with settings in a fixed form", [], "a strong writer ONCE per piece (yesterday's page, cut into pieces); paid once"),
          ("Picture timer", "on which spoken word each move happens", [r for r in PIC if r["agent"].startswith("Stager") and r["agent"] not in ("Stager: labels", "Stager: compare")], "Haiku, one call a piece"),
          ("Picture dresser", "what is written on a thing and which things stand beside it", [r for r in PIC if r["agent"] in ("Stager: labels", "Stager: compare")], "Haiku with a good field wording; code for counted labels"),
          ("Picture placer", "which spoken word goes INTO the drawing (places are declared by the piece, computed by code)", [r for r in PIC if r["agent"].startswith(("Picture placer", "Word actor"))], "Haiku, one call a video")]
pmd = f"""
## The group he means: PICTURES THAT ACT OUT WHAT IS SAID ({len(PIC)} of the {len(rows)} decisions: {pt['same']} same, {pt['sensible']} different but sensible, {pt['worse']} worse in {NAME})
These are not details: they are why the video is liked. A miss here costs far more than a line break.
""" + table(["agent", "decides", "decisions", "seat it truly needs", "as counted"], [[n, d, len(L) if L else "24 pieces, drawn once", s, seat_of(L) if L else "-"] for n, d, L, s in GROUPS]) + "\n"
md = f"""# Yesterday's words-on-screen video, taken apart ("Forty-two folds", research/kinds by skill/words on screen/remake/hero)

{len(rows) + len(CODE)} decisions in all: {len(rows)} that a worker or the director makes (held against yesterday, column "{NAME}"), {len(CODE)} that code settles. Plus {len(EYES)} that only eyes can settle.
Not counted: what is inside the drawing code itself (shapes, eases, physics of the falling letters): drawn once, paid once.
Written by `compare.py` from `yesterday/decisions.json` (read out of yesterday's score and page of code by code, the anchors by the lead by hand).

## Who could decide
{table(["seat", "decisions"], sorted(seats.items(), key=lambda x: -x[1]))}

{pmd}
## The agents and their small tasks
| agent | its Haiku tasks (one call each) | checked by |
|---|---|---|
| Director (Opus, 1 call) | the object, the colours, which agents at which words, checkable lines and what each leaves | code: the handover chain (takes over / leaves) |
| Screen cutter (Haiku, 1 call) | where screens start | code |
| Typesetter (Haiku, 7 screens a call) | lines; the stressed word | code |
| Stagers (Haiku, 1 call per called piece: sheet, flat, measure, open, folds, side, beside, press, fightback, row, swing, compare, grow, moon, dive, creases, collapse, double, explode, shrink, tip, near, lastfold) | on which word each move happens; its label | code, then a Haiku reviewer against the director's lines |
| Word actor: strike (Haiku) | which words are struck | code, reviewer |
| Layout, Timer (code) | places, sizes, grounds, frames, painted words, fold faces | the tool's own checks |

## The few that made the video good (where a cheap worker goes wrong)
1. ONE object lives through everything (sheet, hairline, block, column, ground, hairline, block). Director only.
2. The paper keeps its size and the world shrinks at true scale; the building is still taller at 22 and ONE fold beats it. Director + a fact table. In yesterday's pieces this sits in the drawing.
3. Words become things: HANDS presses and is thrown out, TALLEST BUILDING is the building, MOON stands beside the moon. In v1 Haiku kept the first and lost the other two; v2 has all three (better field wording; a place the piece offers).
4. The still hold before "everything". Director asked for it; the drawing does it.
5. Calling back: the hairline returns on "nothing, nothing, nothing", the fold-seven block returns at the end. Director.

## Only eyes
{table(["decided", "from what"], EYES)}
"""
for name, L in agents.items():
    meas = [r for r in L if "res" in r]
    md += f"\n## {name} ({len(L)} decisions)\n"
    md += table(["decided", "from what", "who could decide", "depends on", "yesterday", NAME, "result"], [[r["what"], r["from"], r["seat"], r["dep"], r["y"], r["m"], r["res"]] for r in meas]) + "\n" if meas else table(["decided", "from what", "who could decide", "depends on"], [[r["what"], r["from"], r["seat"], r["dep"]] for r in L]) + "\n"
open(os.path.join(H, "DETACHED.md"), "w", encoding="utf-8", newline="\n").write(md)
print(len(rows), "measured decisions:", tot, "| code rows", len(CODE), "| all", len(rows) + len(CODE), "| seats", seats)
for r in rows:
    if r["res"] == "worse": print("WORSE:", r["agent"], "|", r["what"], "|", r["y"], "->", r["m"])
