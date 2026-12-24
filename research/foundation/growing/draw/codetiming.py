"""from and to by code alone: a thing comes on the first word of its sentences and leaves so early that the bare beat of the last approved videos fits. No model."""
from parts import *
def beat(st):
    G = []
    for w in st.works[-3:]:
        S = sorted(w["rows"], key=lambda r: r["from_word"]); G += [secs(w["input"], b)[0] - secs(w["input"], a)[1] for a, b in zip(S, S[1:])]
    G = sorted(g for g in G if g > 0); return G[len(G) // 2] if G else 0
def frame(inp, spans, gap):
    """spans: [(id, [sentences])] in order -> {id: (from_word, to_word)}"""
    W, S = words(inp), sentences(inp); out = {}; first = [S[min(s) - 1][0]["i"] for _, s in spans]
    for n, (i, s) in enumerate(spans):
        end = first[n + 1] - 1 if n + 1 < len(spans) else W[-1]["i"]; best = end
        if n + 1 < len(spans) and gap > 0: best = min(range(max(first[n] + 1, end - 4), end + 1), key=lambda t: abs(W[first[n + 1]]["from"] - W[t]["to"] - gap))
        out[i] = (first[n], best)
    return out
if __name__ == "__main__":
    for n in range(2, 11):
        w = work(n)
        if not w: continue
        st = upto(n - 1); g = beat(st); rows = sorted(w["rows"], key=lambda r: r["from_word"]); inp = w["input"]
        sp = []                                                               # the sentences a row covers by most of its words
        for r in rows: sp.append((r["id"], [s for s in span(inp, r) if sum(r["from_word"] <= q["i"] <= r["to_word"] for q in sentences(inp)[s - 1]) * 2 >= len(sentences(inp)[s - 1])] or span(inp, r)[:1]))
        got = frame(inp, sp, g); ok = [abs(got[r["id"]][j] - r[k]) <= 2 for r in rows for j, k in ((0, "from_word"), (1, "to_word"))]
        print(n, "beat", round(g, 2), "agree", f"{sum(ok)}/{len(ok)}", [(got[r["id"]], (r["from_word"], r["to_word"])) for r in rows if abs(got[r["id"]][0] - r["from_word"]) > 2 or abs(got[r["id"]][1] - r["to_word"]) > 2])
