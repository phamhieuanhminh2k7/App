# THE DRAWER tried several ways on the same drawings:  a Sonnet one call per drawing | b Sonnet all of a video at once |
# c Haiku from an exact order Sonnet wrote | d Haiku composes primitives.   python ways.py a|b|c|d video [video...]
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from common import *

FORM = """THE FIXED FORM. A drawing is one Python file and nothing else:
def draw(k, s, t, c):
- The box is x, y from -500 to 500 around the middle, y goes DOWN. The drawing fills most of it (at least 700 wide or tall) and never leaves it.
- s is where it is in its states: 0.0 = first state, 1.0 = second, 2.0 = third ... code glides s from one to the next, so EVERY number between must draw a sensible in-between: things move, grow, slide, fade; nothing just appears. The same object in every state (same place, same build), never a new picture per state.
- t is seconds, only for a small idle movement (breathing, floating).
- c is a dict of colour names' values; pass the NAME strings to the calls: "paper" (light), "ink" (very dark), "accent" (bright), "second" (contrasting), "third" (soft), "ground" (the background, use it to cut holes). The background is already the ground colour; do not fill it. c["label"] is the short label text (may be empty).
- k only has:
  k.rect(x, y, w, h, colour, turn=0, alpha=1, round=0)      x, y = the middle; turn in degrees
  k.circle(x, y, r, colour, alpha=1)
  k.ring(x, y, rx, ry, thick, colour, part=1, start=-90, turn=0, alpha=1)    an oval line; part 0..1 of it
  k.line(x1, y1, x2, y2, thick, colour, part=1, alpha=1)     round ends
  k.arrow(x1, y1, x2, y2, thick, colour, part=1, alpha=1)
  k.poly([(x, y), ...], colour, alpha=1)                     any filled shape
  k.text(words, x, y, size, colour, turn=0, alpha=1)         only the label or a number
  Later calls lie on top of earlier ones.
- Ready for you (no import needed, `import math` allowed, no other import): math, clamp(v) to 0..1, soft(v), ease_out(v), back(v) (overshoots), lerp(a, b, p), state(s, [v0, v1, v2]) = the value at state s gliding between one value per state.
- A part that exists only in some states: alpha=state(s,[0,1,1]) or its size state(s,[0,80,80]).
- No while loops, no files. Flat, bold, friendly shapes; thick lines (20 or more); few colours; readable in a picture 250 pixels wide."""

def idea(d):
    return f"""DRAWING "{d['name']}": {d['what']}
states, in order (s = 0, 1, 2 ...), each line must be true in the picture:
""" + "\n".join(f"  s={i} {s['name']}: {s['seen']}" for i, s in enumerate(d["states"])) + f"\nwhat moves: {d['moves']}" + (f"\nlabel: {d['label']}" if d["label"] else "")

def keep(path, text):
    src, kind = D.source_of(text)
    path = path + (".json" if kind == "json" else ".py"); open(path, "w", encoding="utf-8", newline="\n").write(src); return path

def checked(run, d, way, model, prompt, system=None, effort=None, first=None):
    """one drawing: the call (or the answer already there), code's checks, at most ONE more try with the faults -> the row"""
    base = os.path.join(run, d["name"]); n = len(d["states"]); rows = []
    text = first if first is not None else ask(run, f"{way} {d['name']}", model, prompt, base + ".txt", system=system, effort=effort)
    path = keep(base, text); bad = D.check(path, n, d["label"])
    if bad:
        p2 = prompt + f"\n\nYour answer was:\n{D.source_of(text)[0]}\n\nThe code that checks it found:\n- " + "\n- ".join(bad) + "\nAnswer with the whole corrected file."
        text2 = ask(run, f"{way} {d['name']} again", model, p2, base + " again.txt", system=system, effort=effort)
        path2 = keep(base + " again", text2); bad2 = D.check(path2, n, d["label"])
        if len(bad2) <= len(bad): return {"name": d["name"], "path": path2, "faults": bad2, "first_faults": bad}
    return {"name": d["name"], "path": path, "faults": bad, "first_faults": bad}

def way_a(run, ds):
    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(lambda d: checked(run, d, "a sonnet", "sonnet", FORM + "\n\n" + idea(d) + "\n\nAnswer with only the Python file."), ds))

def way_b(run, ds):
    p = FORM + "\n\nWrite one file PER drawing below. Before each file write a line `=== name` and nothing else between files.\n\n" + "\n\n".join(idea(d) for d in ds)
    t = ask(run, "b sonnet all", "sonnet", p, os.path.join(run, "all.txt"))
    parts = dict((n.strip().strip('"'), body) for n, body in re.findall(r"^===\s*(.+?)\s*$\n(.*?)(?=^===|\Z)", t, re.M | re.S))
    return [checked(run, d, "b sonnet", "sonnet", FORM + "\n\n" + idea(d) + "\n\nAnswer with only the Python file.", first=parts.get(d["name"], "")) for d in ds]

ORDER = """You write EXACT ORDERS for a weak coder who draws badly on its own but follows exact numbers well. It will write def draw(k, s, t, c) from your order alone.
""" + FORM + """

For each drawing below write an order of at most 30 lines: every part, back to front, with the call, the colour, and its numbers: at state 0, at state 1, at state 2 (write the numbers per state, or the formula with state(s,[...])). Say what is the same in all states. Parts that appear: their alpha or size per state. Loops: give the formula for x and y of item i. Do the geometry yourself: parts that belong together must touch or overlap. No prose, no code.
Before each order write a line `=== name`."""
def way_c(run, ds):
    t = ask(run, "c sonnet orders", "sonnet", ORDER + "\n\n" + "\n\n".join(idea(d) for d in ds), os.path.join(run, "orders.txt"))
    orders = dict((n.strip().strip('"'), body) for n, body in re.findall(r"^===\s*(.+?)\s*$\n(.*?)(?=^===|\Z)", t, re.M | re.S))
    with ThreadPoolExecutor(5) as pool:
        return list(pool.map(lambda d: checked(run, d, "c haiku", "haiku", FORM + "\n\n" + idea(d) + "\n\nTHE EXACT ORDER (follow it number for number):\n" + orders.get(d["name"], "(none)") + "\n\nAnswer with only the Python file."), ds))

PRIM = """You COMPOSE a drawing from ready parts, by settings only. You write no code. Answer with only JSON:
{"parts": [ {"p": "box", "x": 0, "y": 0, "w": 300, "h": 200, "c": "paper", "at": {"1": {"h": 400}, "2": {"alpha": 0}}, "idle": "float"} ]}
The box is x, y from -500 to 500, y DOWN. Draw big: the drawing fills at least 700. Parts listed later lie on top. Never leave the box.
"at" says what changes in a state (state numbers from 1; state 0 is the plain settings). A change stays for later states until changed again. Numbers glide from state to state by themselves. A part that appears later starts with "alpha": 0 (or size 0).
Colours "c": paper (light), ink (very dark), accent (bright), second (contrast), third (soft), ground (background, cuts holes).
"idle" (optional): float, pulse, wobble, spin. All parts take "alpha" and "turn" (degrees).
THE PARTS
box: x,y middle, w, h, round (corner radius)
ball: x,y, r
oval: x,y, rx, ry
ring: x,y, rx, ry, thick, part (0..1 of the circle drawn)
line: x,y -> x2,y2, thick, part
arrow: x,y -> x2,y2, thick, part
poly: x,y offset, pts [[x,y],...] (same number of points in every state)
text: x,y, size, t ("LABEL" or a number)
stack: a pile of n flat slabs from the bottom point x,y upward: w, h (each), gap, n (may be a fraction while growing)
fill: a vessel w x h (middle x,y) filled from below to level 0..1: thick (wall), round, c (wall colour), in (content colour)
dots: n dots in an area w x h (middle x,y), cols, r, lit (how many in colour c, the rest in c2), spread 0..1 (scattered)
curve: a rising line in an area w x h (middle x,y): power (1 straight, 3 steep at the end), part, thick"""
def way_d(run, ds):
    with ThreadPoolExecutor(5) as pool:
        return list(pool.map(lambda d: checked(run, d, "d haiku", "haiku", PRIM + "\n\n" + idea(d) + "\n\nAnswer with only the JSON."), ds))

WAYS = {"a": way_a, "b": way_b, "c": way_c, "d": way_d}
def run_way(w, video):
    P = json.load(open(os.path.join(H, "plans", video + ".json"), encoding="utf-8")); run = os.path.join(H, "runs", f"{w} {video}"); os.makedirs(run, exist_ok=True)
    rows = WAYS[w](run, P["drawings"])
    led = ledger(run); cost = {"dollars": sum(x["dollars"] for x in led), "model_seconds": sum(x["seconds"] for x in led), "calls": len(led), "out_tokens": sum(x["out"] for x in led)}
    per = {r["name"]: round(sum(x["dollars"] for x in led if x["role"].split()[-1] == r["name"] or x["role"].split()[-2:-1] == [r["name"]]), 5) for r in rows}
    json.dump({"rows": [{**r, "path": os.path.relpath(r["path"], H)} for r in rows], "cost": cost, "per": per}, open(os.path.join(run, "result.json"), "w", encoding="utf-8"), indent=1)
    print(w, video, f"${cost['dollars']:.4f}", f"{cost['model_seconds']:.0f} s", cost["calls"], "calls", " | ".join(f"{r['name']}: {len(r['first_faults'])}->{len(r['faults'])}" for r in rows))
if __name__ == "__main__":
    import time
    for v in sys.argv[2:]:
        t = time.time(); run_way(sys.argv[1], v); print("clock", round(time.time() - t), "s")
