# code checks: the joined score against the order. No film, no picture is made or looked at. -> list of faults {type, screen, text}
import sys, os, json, math, re, importlib.util, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("kinetic", os.path.join(HERE, "..", "..", "kinds by skill", "words on screen", "tool", "kinetic.py")); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
import numpy as np
KEY = "one two four doubling 512 million full explodes".split()
def fault(t, n, text): return {"type": t, "screen": n, "text": text}
def _n(s):
    m = re.search(r"screen (\d+)", s); return int(m[1]) if m else 0
def box(F, x, t, f, kit):
    z = F.state(t, f, kit)
    if not z or z["alpha"] < .3: return None
    r = math.radians(z["turn"]); k = z["scale"]; w, h = t.w * k * z["sx"], t.h * k * z["sy"]; bw, bh = abs(w * math.cos(r)) + abs(h * math.sin(r)), abs(w * math.sin(r)) + abs(h * math.cos(r)); b = (z["x"] - bw / 2, z["y"] - bh / 2, z["x"] + bw / 2, z["y"] + bh / 2)
    if x.cam:
        C = F.camera(x, f) @ np.array([[b[0], b[2], b[0], b[2]], [b[1], b[1], b[3], b[3]], [1, 1, 1, 1]]); b = (C[0].min(), C[1].min(), C[0].max(), C[1].max())
    return b
def move_of(q):
    if q.get("acts"): return "acts " + "+".join(sorted({str(a.get("do")) for a in q["acts"]}))
    if q.get("marks"): return "marks " + "+".join(sorted({str(a.get("do")) for a in q["marks"]}))
    return "in " + "+".join(sorted({(l.get("in", "pop") if isinstance(l, dict) else "pop") for l in q.get("lines", []) if not (isinstance(l, dict) and "row" in l)}))
def has_row(q): return any(isinstance(l, dict) and "row" in l for l in q.get("lines", []))
def colours(score_file, out):
    """a colour name that nobody declared is a fault of its own; 'accent' stands in for it, so that one wrong name does not hide all other faults"""
    d = json.load(open(score_file, encoding="utf-8")); known = {"paper", "ink", "accent", *(d.get("look", {}).get("colours") or {})}
    def fix(o, k, n, who):
        v = o.get(k)
        if isinstance(v, str) and v not in known and not v.startswith("#"): out.append(fault("unknown colour", n, f"screen {n}: {who} uses the colour '{v}', which is not declared; there is: {', '.join(sorted(known))}")); o[k] = "accent"
    for n, q in enumerate(d.get("screens", []), 1):
        fix(q, "ground", n, "the ground"); fix(q, "text", n, "the text colour")
        for l in q.get("lines", []):
            if isinstance(l, dict): fix(l, "colour", n, "a row" if "row" in l else "a word line")
        for who in ("shapes", "marks", "acts"):
            for m in q.get(who) or []: fix(m, "colour", n, "a " + who[:-1])
    p = score_file[:-5] + "_checked.json"; json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return p
def check(score_file):
    out = []
    try: score_file = colours(score_file, out)
    except Exception as e: return [fault("does not build", 0, f"{type(e).__name__}: {str(e)[:300]}")]
    try: F = K.Film(score_file); bad, tell = F.check()
    except Exception as e: return out + [fault("does not build", _n(str(e)), f"{type(e).__name__}: {str(e)[:300]}")]
    for b in bad:
        if "lie on each other" in b or "outside the picture" in b: continue          # measured below, at every moment
        out.append(fault("timing" if "frames after it is heard" in b else "contrast" if "contrast" in b else "tool", _n(b), b))
    kit = K.Kit(F.look, .1); sc = F.d["screens"]
    try:
        for x in F.screens:
            n = x.n; words = [t for t in x.things if t.kind == "word"]
            for t in words:
                if t.spoken is not None and not t.carried and t.spoken != 0 and not (t.on - 6 <= t.born <= t.on + 3): out.append(fault("word not on its second", n, f"screen {n}: '{t.text0}' appears at frame {t.born}, is spoken at {t.on}"))
            dur = (x.t1 - x.t0) / K.FPS
            if dur < .5 or dur > 4.5: out.append(fault("timing", n, f"screen {n} stands {dur:.1f} s (0.5 to 4.5)"))
            others = [t.h for t in words if K.plain(t.text0) not in KEY]
            for t in words:
                if K.plain(t.text0) not in KEY: continue
                if t.h < 150 or (others and t.h < 1.25 * max(others)): out.append(fault("big word not big", n, f"screen {n}: '{t.text0}' is {t.h:.0f} points tall, the tallest other word on the screen {max(others, default=0):.0f}; it must be at least 1.25 times that and at least 150 (put it alone on its line, stressed)"))
            seen_out, over = set(), {}
            for f in range(x.t0, x.t1, 3):
                B = []
                for t in words:
                    if t.painted or f < t.born + t.over + 1 or any(a["do"] in ("fall", "scatter") and f >= a.get("at", 1e9) for a in t.fx): continue
                    b = box(F, x, t, f, kit)
                    if b: B.append((t, b))
                for m in x.shapes:
                    if not m.m.get("back", True):
                        b = box(F, x, m, f, kit)
                        if b: B.append((m, b))
                for t, b in B:
                    name = t.text0 or t.id
                    if (b[0] < 30 or b[2] > 1050 or b[1] < 200 or b[3] > 1640) and name not in seen_out:
                        seen_out.add(name); out.append(fault("outside the frame", n, f"screen {n}: '{name}' leaves the safe zone (x {b[0]:.0f}..{b[2]:.0f}, y {b[1]:.0f}..{b[3]:.0f}; words stay in x 90-950, y 288-1440)"))
                for i, (t, a) in enumerate(B):
                    for u, b in B[i + 1:]:
                        ox, oy = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
                        if ox > 6 and oy > 6 and ox * oy > .06 * min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])):
                            k = ((t.text0 or t.id), (u.text0 or u.id)); over[k] = over.get(k, 0) + 1
            for (a, b), c in over.items():
                if c >= 2: out.append(fault("words on each other", n, f"screen {n}: '{a}' and '{b}' lie on each other"))
            col = lambda c: str(F.look["colours"].get(c, c)).lower()
            for m in x.shapes:
                if col(m.colour) == col(x.ground): out.append(fault("shape", n, f"screen {n}: a shape has the colour of the ground, nobody sees it"))
                if m.x + m.w / 2 < 0 or m.x - m.w / 2 > 1080 or m.y + m.h / 2 < 0 or m.y - m.h / 2 > 1920: out.append(fault("shape", n, f"screen {n}: a shape lies outside the picture"))
    except Exception as e: out.append(fault("does not build", 0, f"{type(e).__name__}: {str(e)[:300]}"))
    for i in range(1, len(sc)):
        if move_of(sc[i]) == move_of(sc[i - 1]): out.append(fault("same move twice", i + 1, f"screens {i} and {i+1} use the same MOVE ({move_of(sc[i])})"))
    if not 8 <= len(sc) <= 12: out.append(fault("screen count", 0, f"{len(sc)} screens; 8 to 12 wanted"))
    shaped = sum(bool(q.get("shapes") or has_row(q)) for q in sc)
    if not 2 <= shaped <= 5: out.append(fault("shape count", 0, f"{shaped} screens have a shape or row; 2 to 5 wanted"))
    acting = sum(bool(q.get("acts") or q.get("marks") or q.get("shapes") or has_row(q)) for q in sc)
    if acting < 6: out.append(fault("too few screens act", 0, f"only {acting} screens have an act, mark, shape or row; at least 6 wanted"))
    p = subprocess.run(["node", os.path.join(HERE, "step.mjs"), score_file], capture_output=True, text=True, encoding="utf-8")
    try: out += json.loads(p.stdout)
    except ValueError: out.append(fault("does not step in node", 0, (p.stderr or p.stdout)[:300]))
    return out
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); r = check(sys.argv[1]); print(len(r), "faults"); [print(f["type"], "|", f["text"]) for f in r]
