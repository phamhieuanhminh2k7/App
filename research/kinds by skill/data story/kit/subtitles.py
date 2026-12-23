"""The subtitles: the same for every film. Two or three words to a piece... the word that is said now is bright, the others paler."""
from kit import *
def pieces(clock, room=820, size=62):
    """the words in pieces of one line; a piece never runs over the end of a sentence"""
    P = []
    for l in clock.lines:
        cur = []
        for w in l["words"]:
            if cur and (wide(" ".join(x["w"] for x in cur + [w]), size, "bold") > room or len(cur) >= 5 or cur[-1]["w"][-1] in ".?!,:;" and len(cur) >= 2): P.append(cur); cur = []
            cur.append(w)
        if cur: P.append(cur)
    return P
def subtitles(p, t, clock, y=1430, size=62, accent=YELLOW, _c={}):
    P = _c.setdefault(id(clock), pieces(clock, size=size))
    for i, q in enumerate(P):
        end = P[i + 1][0]["s"] if i + 1 < len(P) else clock.end + .4
        if not q[0]["s"] - .05 <= t < min(end - .05, q[-1]["e"] + .9): continue
        s = " ".join(w["w"] for w in q); x = W / 2 - wide(s, size, "bold") / 2; p.log.append({"kind": "sub", "s": s, "box": (x, y - size, W - x, y + size * .3), "a": 1})
        for w in q: on = w["s"] <= t; p.text(x, y, w["w"], size, accent if on and t < w["e"] + .12 else INK, 1 if on else .55, weight="bold", halo=5, role="sub"); x += wide(w["w"] + " ", size, "bold")
