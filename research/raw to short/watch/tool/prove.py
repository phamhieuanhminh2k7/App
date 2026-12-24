# Does the seeing tool see right? Its stretches against marks made by eye on finer stills (watch/truth/<name>.json, made BEFORE its answer was read).
#   python prove.py OUT truth.json
# truth: {"from": a, "to": b, "see": [[second, "word", size or null, x, y], ...] one row for each still looked at, "edges": [[second, "what begins"], ...]}
import sys, json
def load(f):
    with open(f, encoding="utf-8") as h: return json.load(h)
def main(out, tf):
    d, t = load(out + "/watch.json"), load(tf); a, b = t["from"], t["to"]; S = d["stretches"]; at = lambda s: next((x for x in S if x["from"] <= s < x["to"]), None); same = {"going": "move", "coming": "move", "doing": "move", "looking": "look", "touching": "touch", "resting": "still", "holding": "still", "position": "bent", "ready": "bent", "tool": "bent"}
    R = [(r, at(r[0])) for r in t["see"]]; R = [(r, s) for r, s in R if s and r[1] != "unclear"]; there = [(r[1] != "nothing") == (s["do"] != "nothing") for r, s in R]; word = [r[1] == s["do"] for r, s in R]; near = [same.get(r[1], r[1]) == same.get(s["do"], s["do"]) for r, s in R]
    print(f"{len(R)} seconds marked by eye. Subject there or not: {sum(there)} right ({sum(there) / len(R):.0%}); the same word: {sum(word)} ({sum(word) / len(R):.0%}); the same kind (moves, looks, touched, still; for a body: bent over the hands, or upright): {sum(near)} ({sum(near) / len(R):.0%})")
    said = {t_: next(s["do"] for s in S if n in s["stills"]) for n, t_ in enumerate(d["stills"], 1) if any(n in s["stills"] for s in S)}
    W = d["where"]; P = [(r, W[round((r[0] - d["from"]) * d["rate"])]) for r in t["see"] if len(r) > 4 and r[2] and round((r[0] - d["from"]) * d["rate"]) < len(W)]; P = [(r, w) for r, w in P if w]
    if P: import statistics as st; e = [((r[3] - w[0]) ** 2 + (r[4] - w[1]) ** 2) ** .5 for r, w in P]; h = [abs(r[2] - w[2]) for r, w in P]; print(f"where she is, {len(P)} seconds: off by {st.median(e):.2f} of the picture in the middle, {sorted(e)[int(len(e) * .9)]:.2f} at nine of ten; height off by {st.median(h):.2f}")
    E = [e for e in t["edges"] if a <= e[0] <= b]; st_ = [s["from"] for s in S[1:]]; pk = d["peaks"][:max(1, round(len(d["peaks"]) * .5))]
    for name, X in (("edges of the named stretches", st_), ("changes found by code alone (the stronger half)", pk)):
        X = [x for x in X if a <= x <= b]; D = [min((abs(x - e[0]) for x in X), default=99) for e in E]; print(f"{name}: {len(X)} in this part; of {len(E)} moments marked by eye {sum(q <= .5 for q in D)} within half a second, {sum(q <= 1 for q in D)} within one, {sum(q <= 2 for q in D)} within two; missed: " + "; ".join(f"{e[0]} {e[1]}" for e, q in zip(E, D) if q > 2))
main(*sys.argv[1:3])
