# What a user's note changed, read from the two versions of the finished shots:   python "research/inside the app/talking/notes.py" [part of a name ...]
#   note 1 "the camera in shot 3 is too fast": how fast the picture of shot 3 moves before and after | note 2 "in shot 10 the cake should fall later": the picture on which the cake is down
import os, re, sys, json, glob, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import measure as Q, flow_tools, flow_block_mc as X
V = Q.V; S, P = X.shots({"plan": Q.PLAN}), ["yard", "bakery"]
def pace(code, i):
    """how fast the camera is: the way of its eye in metres a second + its turning (20 degrees a second count as one metre) + its zoom; so a camera that circles, one that pushes and one that pans are all seen"""
    r = X.films([{"id": i, "code": code[i]}], [s for s in S if X.sid(s["n"]) == i], P)[i]
    if "error" in r: return "broken"
    F = [(x["cam"], x["fov"]) for x in r["frames"]]; way = [math.dist(a[0][:3], b[0][:3]) + math.hypot(a[0][3] - b[0][3], a[0][4] - b[0][4]) / 20 + abs(a[1] - b[1]) / 20 for a, b in zip(F, F[1:])]; return round(30 * sum(way) / len(way), 2)
def down(code):
    tr = Q.trace({"shot_10": code["shot_10"]})[10]
    if "error" in tr: return "broken"
    Y = [(k, min((x[3] for x in tr[k] if x[0] == "cake"), default=None)) for k in sorted(tr)]; Y = [(k, y) for k, y in Y if y is not None]; low = min(y for _, y in Y) if Y else 0; return next((k for k, y in Y if y < low + .06), None)
if __name__ == "__main__":
    A = sys.argv[1:]; ONLY = A.pop(A.index("--only") + 1) if "--only" in A else ""; A = [a for a in A if a != "--only"]; out = []
    for v in sorted(os.listdir(V)):
        n = len(glob.glob(os.path.join(glob.escape(os.path.join(V, v, "flow", "shots")), "v*.json"))) if v.startswith("shots") else 0
        if n < 2 or A and not any(a in v for a in A): continue
        L, T, F = Q.load(v); N = F["run"]["notes"]; C = [Q.code_at(v, k) for k in range(n)]
        for k in range(1, n):
            if ONLY and ONLY not in (N[k - 1]["text"] if k <= len(N) else ""): continue
            a, b = C[k - 1], C[k]; ch = [i[5:] for i in sorted({*a, *b}) if a.get(i) != b.get(i)]; words = N[k - 1]["text"] if k <= len(N) else "?"; fast = "too fast" in words
            t0, t1 = [x.get("at") for x in ({"at": 0}, {"at": 0})]; say = [x["text"] for x in F["run"]["says"] if "The note went to" in x["text"]]
            out.append({"video": v, "way": re.sub(r"^shots_|(_\d+)+$", "", v), "note": k, "words": words, "changed": ch, "before": pace(a, "shot_03") if fast else down(a), "after": pace(b, "shot_03") if fast else down(b)})
            print(v, "|", words[:46], "| shots changed:", " ".join(ch) or "none", "|", out[-1]["before"], "->", out[-1]["after"], flush=True)
    json.dump(out, open(os.path.join(Q.APP, "cache", "talking", "notes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
