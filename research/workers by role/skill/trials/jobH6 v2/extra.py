# checks added after the look (skill section 8), and the check for the user's wish (section 9)
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import check, parse
def look_checks(text):
    d = parse(text)["drawings"]; f = []
    rungs = sorted(s[4] for s in d["ladder"] if s[1] == "rung")
    ys = [-600] + rungs + [0]
    if len(rungs) < 6 or max(b - a for a, b in zip(ys, ys[1:])) > 120: f.append(("drawing", f"ladder: rungs do not cover the height ({len(rungs)} rungs)"))
    if sum(s[1] == "leg" for s in d["horse"]) < 4: f.append(("drawing", "horse: fewer than 4 legs"))
    thin = [s for s in d["gate_cracked"] if s[1] == "crack" and s[0] == "line" and s[7] < 6]
    if thin: f.append(("drawing", "gate_cracked: crack lines too thin to see"))
    return f
def wish(text):
    rows = parse(text)["actions"]; f = []
    low = [r for r in rows if r["who"] == "bridge" and r["do"] == "lower"]; horse = [r for r in rows if r["who"] == "horse" and r["do"] == "walk"]
    if not low or low[0]["end"] - low[0]["start"] < 3.49: f.append(("action", "the bridge takes less than 3.5 s to come down"))
    if not low or not horse or min(r["start"] for r in horse) < low[0]["end"] - .01: f.append(("action", "the horse starts moving before the bridge is fully down"))
    return f
def diff(a, b):
    a, b = parse(a), parse(b)
    key = lambda d: {(r["who"], r["do"], n): r for n, r in enumerate(d["actions"])} 
    def rows(d):
        seen = {}; out = {}
        for r in d["actions"]:
            k = (r["who"], r["do"]); seen[k] = seen.get(k, 0) + 1; out[k + (seen[k],)] = r
        return out
    x, y = rows(a), rows(b)
    ch = [k for k in set(x) | set(y) if x.get(k) != y.get(k)]
    dr = [k for k in a["drawings"] if a["drawings"][k] != b["drawings"].get(k)]
    sh = [s["line"] for s, t in zip(a["show"], b["show"]) if s != t]
    return ch, dr, sh
