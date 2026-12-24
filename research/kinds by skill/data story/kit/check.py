"""Holds a story against its own numbers, by code: check(draw, seconds, table) -> a list of faults in plain words. Looks at every 3rd picture's log.
It finds: letters over letters, letters outside the safe place, over the subtitles or too small, a number on the screen that is not in the table,
a number shown too short to be read, two bars whose lengths do not stand to each other as their numbers do, a picture that never changes."""
from kit import *
NUM = re.compile(r"-?\d[\d,]*\.?\d*")
def over(a, b, by=1): return min(a[2], b[2]) - max(a[0], b[0]) > by and min(a[3], b[3]) - max(a[1], b[1]) > by
def near(v, all_, s):
    """is the number written as s one of the table's, rounded as it is written?"""
    d = len(s.split(".")[1]) if "." in s else 0
    return any(abs(x / k - v) <= .5 * 10 ** -d + 1e-9 for x in all_ for k in (1, 1e3, 1e6, 1e9))
def check(draw, seconds, table=None, allow=(), every=3, smallest=34):
    F = {}; allow = {str(a) for a in allow}; allv = [abs(v) for v in table.all()] if table else []; seen = {}
    years = {int(float(k)) for s in (table.d.get("series", {}).values() if table else ()) for k in s["points"] if re.fullmatch(r"\d{4}(\.0)?", str(k))}
    def fault(key, t, words): F.setdefault(key, [t, t, words]); F[key][1] = t
    for i in range(0, round(seconds * FPS), every):
        t = i / FPS; p = Pic(t, dry=True); draw(p, t); T = [x for x in p.log if x["kind"] == "text" and x["a"] > .25]; own = [x for x in T if x.get("role") != "sub"]
        for x in own:
            s, b = x["s"], x["box"]
            if x["size"] < smallest: fault(("small", s), t, f"'{s}' is only {x['size']:.0f} high (at least {smallest})")
            if b[0] < 20 or b[2] > W - 20 or b[1] < 20 or b[3] > H - 20: fault(("cut", s), t, f"'{s}' is cut by the edge of the picture {tuple(round(v) for v in b)}")
            elif not x.get("free") and x.get("role") != "foot" and (b[0] < SAFE[0] - 12 or b[2] > SAFE[2] + 60 or b[1] < SAFE[1] - 40 or b[3] > SAFE[3] + 140): fault(("safe", s), t, f"'{s}' lies where the phone puts its own buttons {tuple(round(v) for v in b)}")
            if any(q["kind"] == "sub" and over(q["box"], b) for q in p.log): fault(("sub", s), t, f"'{s}' lies over the subtitles")
            if not x.get("moving"): seen.setdefault(s, []).append(t)
            if table and not x.get("moving") and x["a"] > .9 and x.get("role") not in ("axis", "scale", "foot", "times"):
                for n in NUM.findall(s):
                    v = abs(float(n.replace(",", "") or 0))
                    if n not in allow and s not in allow and not (v in years or 1700 <= v <= 2100 and "." not in n and "," not in n) and not near(v, allv, n.replace(",", "")): fault(("number", s), t, f"'{s}': {n} is not in the table (say allow=['{s}'] if it is a sum you worked out, and write the sum down)")
        for a in range(len(own)):
            for b in range(a + 1, len(own)):
                if over(own[a]["box"], own[b]["box"]): fault(("over", *sorted((re.sub(r"[\d.,]+", "#", own[a]["s"]), re.sub(r"[\d.,]+", "#", own[b]["s"])))), t, f"'{own[a]['s']}' and '{own[b]['s']}' lie over each other")
        for g in {x.get("group") for x in p.log if x.get("what") == "bar"}:
            B = [x for x in p.log if x.get("what") == "bar" and x.get("group") == g and x.get("value") and x["a"] > .5 and not x.get("moving")]
            size = lambda x: x["box"][2] - x["box"][0] if x.get("lying") else x["box"][3] - x["box"][1]
            if len(B) > 1:
                top = max(B, key=lambda x: x["value"]); k = size(top) / top["value"]
                for x in B:
                    if abs(size(x) - k * x["value"]) > 3: fault(("bar", g, x.get("id")), t, f"the bar {x.get('id')} is {size(x):.0f} long; for {x['value']} beside {top['value']} it should be {k * x['value']:.0f}")
        rows = [0] * 100
        for a, b in p.rows:
            for k in range(max(0, int((a - 300) / 10)), min(100, int((b - 300) / 10) + 1)): rows[k] = 1
        if sum(rows) < (25 if t < .1 else 15): fault(("empty", ""), t, f"the picture is nearly empty ({sum(rows)} of 100 rows between y 300 and 1300 hold something)")
        for x in p.log:
            if x["kind"] == "dot" and "at_y" in x and abs((x["box"][1] + x["box"][3]) / 2 - x["at_y"]) > 3: fault(("dot", x.get("id")), t, f"the dot {x.get('id')} does not lie on its value")
    for s, ts in seen.items():
        if NUM.search(s) and len(s) > 1 and len(ts) * every / FPS < .6 and not re.fullmatch(r"\d{4}", s) and max(ts) < seconds - .7 and not any(abs(min(ts) - max(o)) < .15 or abs(max(ts) - min(o)) < .15 for q, o in seen.items() if q != s): fault(("short", s), min(ts), f"'{s}' stands for only {len(ts) * every / FPS:.1f} s")
    return [f"{a:.1f}-{b:.1f} s: {w}" for a, b, w in sorted(F.values())]
def still_time(video, thresh=.02):
    """how the film moves, by numbers: (share of pictures equal to the one before, the longest stand-still in s, the largest jumps [(s, size)])"""
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", "scale=108:192,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout; X = np.frombuffer(r, np.uint8).reshape(-1, 192, 108).astype(float); D = np.abs(np.diff(X, axis=0)).mean((1, 2)); run = best = at = 0
    for i, d in enumerate(D):
        run = run + 1 if d < thresh else 0
        if run > best: best, at = run, (i + 2 - run) / FPS
    J = sorted(((round(float(d), 2), round((i + 1) / FPS, 2)) for i, d in enumerate(D)), reverse=True)[:8]
    return {"still_share": round(float((D < thresh).mean()), 3), "longest_still_s": round(best / FPS, 2), "it_begins_at": round(at, 2), "largest_changes": [(s, d) for d, s in J]}
