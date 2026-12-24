# the primitives a cheap worker composes a drawing from, by settings only. Written once.
import math
NUM = "x y w h r rx ry x2 y2 thick part alpha turn size round n cols lit level gap power spread".split()
def _at(part, s):
    """the part's settings at state s: base, then each state's changes, carried forward; numbers glide"""
    ch = {int(k): v for k, v in (part.get("at") or {}).items()}
    def upto(i):
        d = {k: v for k, v in part.items() if k != "at"}
        for j in range(i + 1): d.update(ch.get(j, {}))
        return d
    i = int(math.floor(max(0, s))); p = max(0, s) - i; a = upto(i)
    if p <= 0: return a
    b = upto(i + 1); p = p * p * (3 - 2 * p); out = dict(a)
    for k in set(a) | set(b):
        u, v = a.get(k, b.get(k)), b.get(k, a.get(k))
        if k == "pts" and isinstance(u, list) and isinstance(v, list) and len(u) == len(v): out[k] = [[m[0] + (n[0] - m[0]) * p, m[1] + (n[1] - m[1]) * p] for m, n in zip(u, v)]
        elif isinstance(u, (int, float)) and isinstance(v, (int, float)): out[k] = u + (v - u) * p
        else: out[k] = v if p >= .5 else u
    return out
def draw(spec, k, s, t, c):
    for n, part in enumerate(spec.get("parts", [])):
        q = _at(part, s); g = lambda key, d=0.0: float(q.get(key, d)); col = q.get("c", "paper"); col = col if col in c else "paper"; a = max(0, min(1, g("alpha", 1)))
        if a <= .01: continue
        x, y, turn = g("x"), g("y"), g("turn"); idle = q.get("idle"); grow = 1.0
        if idle == "float": y += 14 * math.sin(t * 2.2 + n)
        elif idle == "pulse": grow = 1 + .05 * math.sin(t * 4 + n)
        elif idle == "wobble": turn += 5 * math.sin(t * 3 + n)
        elif idle == "spin": turn += t * 60
        kind = q.get("p")
        if kind == "box": k.rect(x, y, g("w", 200) * grow, g("h", 200) * grow, col, turn=turn, alpha=a, round=g("round"))
        elif kind == "ball": k.circle(x, y, g("r", 100) * grow, col, a)
        elif kind == "oval":
            rx, ry = g("rx", 120) * grow, g("ry", 80) * grow; ca, sa = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            k.poly([(x + rx * math.cos(u) * ca - ry * math.sin(u) * sa, y + rx * math.cos(u) * sa + ry * math.sin(u) * ca) for u in (i / 40 * 6.283 for i in range(40))], col, a)
        elif kind == "ring": k.ring(x, y, g("rx", g("r", 100)) * grow, g("ry", g("r", 100)) * grow, g("thick", 24), col, part=g("part", 1), turn=turn, alpha=a)
        elif kind in ("line", "arrow"): (k.line if kind == "line" else k.arrow)(x, y, g("x2"), g("y2"), g("thick", 24), col, part=g("part", 1), alpha=a)
        elif kind == "poly": k.poly([(x + px * grow, y + py * grow) for px, py in q.get("pts", [])], col, a)
        elif kind == "text": k.text(c["label"] if q.get("t") == "LABEL" else q.get("t", ""), x, y, g("size", 120) * grow, col, turn=turn, alpha=a)
        elif kind == "stack":                                   # n things piled up from the bottom point x,y
            w, h, gap, m = g("w", 240), g("h", 50), g("gap", 8), max(0.0, min(40.0, g("n", 1)))
            for i in range(int(math.ceil(m))):
                f = min(1.0, m - i); k.rect(x, y - h / 2 - i * (h + gap) - (1 - f) * 120, w, h, col, alpha=a * f, round=g("round", h / 2))
        elif kind == "fill":                                    # a vessel w x h filled from below to level 0..1
            w, h, lv, th = g("w", 400), g("h", 500), max(0, min(1, g("level"))), g("thick", 24); r = g("round", 40)
            k.rect(x, y, w + 2 * th, h + 2 * th, col, alpha=a, round=r + th); k.rect(x, y, w, h, q.get("back", "ground"), alpha=a, round=r)
            if lv > .005: k.rect(x, y + h / 2 - h * lv / 2, w, h * lv, q.get("in", "accent"), alpha=a, round=min(r, h * lv / 2))
        elif kind == "dots":                                    # n dots in an area w x h, the first `lit` of them in colour c, the rest in c2; spread 0..1 scatters them
            m = int(round(max(0, min(200, g("n", 12))))); cols = max(1, int(g("cols", 6))); rows = max(1, math.ceil(m / cols)); w, h, r, sp = g("w", 700), g("h", 400), g("r", 30), g("spread")
            for i in range(m):
                dx = x - w / 2 + w * ((i % cols) + .5) / cols; dy = y - h / 2 + h * ((i // cols) + .5) / rows
                dx += sp * 130 * math.sin(i * 7.3 + t * 1.3); dy += sp * 130 * math.cos(i * 4.1 + t * 1.7)
                k.circle(dx, dy, r, col if i < g("lit", m) else q.get("c2", "third"), a)
        elif kind == "curve":                                   # a rising line in the area w x h; power 1 = straight, 3 = steeper later
            w, h, pw, part_ = g("w", 700), g("h", 500), g("power", 2), max(0, min(1, g("part", 1)))
            pts = [(x - w / 2 + w * i / 30 * part_, y + h / 2 - h * (i / 30 * part_) ** pw) for i in range(31)]
            for p0, p1 in zip(pts, pts[1:]): k.line(p0[0], p0[1], p1[0], p1[1], g("thick", 28), col, alpha=a)
