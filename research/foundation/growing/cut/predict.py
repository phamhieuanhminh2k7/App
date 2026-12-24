"""does the measure 'share of the approved cut whose pattern is known' predict anything? and what else would. python predict.py"""
import sys; sys.path.insert(0, "research/foundation/growing/cut"); from table import *
import collections
def corr(x, y):
    n = len(x); mx, my = sum(x) / n, sum(y) / n; a = sum((p - mx) * (q - my) for p, q in zip(x, y)); b = (sum((p - mx) ** 2 for p in x) * sum((q - my) ** 2 for q in y)) ** .5; return round(a / b, 2) if b else None
if __name__ == "__main__":
    cov = load(D + "/coverage.json"); R = lines("curve.jsonl"); pts = sorted({(r["k"], r["held"]) for r in R}); T = []
    for k, h in pts:
        W = [r for r in R if (r["k"], r["held"], r["who"]) == (k, h, "haiku")]; M = [r for r in W if r["part"] == "moment"]; X = [r for r in W if r["part"] == "whole"]; c = cov.get(f"{k}:{h}")
        if not c or not X: continue
        votes = collections.Counter(r["story_index"] for r in M); same = votes.most_common(1)[0][1] / len(M)            # do its own tries agree with each other (needs no approved work)
        rr = [r.get("rows") or [] for r in X]; sets = [{i for a, b, *_ in q for i in range(a, b + 1)} for q in rr]; prs = [(a, b) for i, a in enumerate(sets) for b in sets[i + 1:]]
        self_cut = sum(len(a & b) / max(1, len(a | b)) for a, b in prs) / len(prs) if prs else 0
        st = store(k); w = load(f"{D}/works/{h}.json"); T.append({"k": k, "held": h, "coverage": c["rows"], "spread": max(c["each"]) - min(c["each"]), "story_known": c["story"], "same_story_votes": same, "self_cut": round(self_cut, 2), "rules": len(st["rules"]), "first_notes": len(w["rounds"][0]["notes"]),
            "right_story": m([r["agree"] for r in M]), "vote_right": float(votes.most_common(1)[0][0] == w["story_index"]), "overlap": m([r["agree"] for r in X]), "yes": m([bool(r["approve"]) for r in X])})
    for t in T: print(t)
    for a in ("coverage", "same_story_votes", "self_cut", "rules", "k"):
        print(f"{a:18}", {b: corr([t[a] for t in T], [t[b] for t in T]) for b in ("right_story", "overlap", "yes")}, "| without k=0:", {b: corr([t[a] for t in T if t["k"]], [t[b] for t in T if t["k"]]) for b in ("right_story", "overlap", "yes")})
    save(D + "/predict.json", T)
