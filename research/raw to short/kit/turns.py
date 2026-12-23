# TURNS: how one picture becomes the next, at a join of two takes and into and out of an insert. Which kind comes where is said by look["turns"], or by the edit's own rows:
#   "turns": "auto" | [{"at": word after the join | second, "do": kind, "frames": how long (left out = the kind's own length)}]   ({"do": "cut"} switches one off)
#   raw      cut | scribble | tape jump | rip | hand | flash frame
#   clean    slide | wipe | fade | grid | match zoom
#   playful  spin | pop | drop | blob | slices
#   calm     slow fade | soft | breath | light leak
#   any      zoom cut: a hard cut after which the camera stands a little closer, then wide again at the next one (camera.jump_zoom)
# look["turns"]: jump, take, insert, leave, speed: one kind or a list that is gone through in turn; "frames": the look's usual length; "every": seconds between two turns one SEES (cut, zoom cut, soft are not counted)
from core import *
QUIET_ONES = ("cut", "zoom cut", "soft")
BIG_GAP = 2.0                                                                  # a jump over more seconds than this, after the end of a sentence, is treated as a new take
SMALL_GAP = .12                                                                # less taken out than this: nobody sees the join, nothing is done

# ---------- small tools: all give a new picture and leave A and B alone ----------
def mix(A, B, m):
    """B where m (H x W, 0-1) is 1, A where it is 0"""
    m = m.astype(np.float32, copy=False); return cv2.blendLinear(A, B, 1 - m, m)
def both(A, B, u): return cv2.addWeighted(A, 1 - u, B, u, 0)
def big(m): return cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
def flat(col): return np.full((H, W, 3), col[::-1], np.uint8)
def laid(a, M, border=cv2.BORDER_REFLECT_101): return cv2.warpAffine(a, np.float32(M), (W, H), flags=cv2.INTER_LINEAR, borderMode=border)
def turned(cx, cy, deg, zx, zy=None, tx=None, ty=None):
    """a matrix: the point cx, cy goes to tx, ty; turned (degrees, clockwise) and scaled"""
    zy = zx if zy is None else zy; t = math.radians(deg); c, s = math.cos(t), math.sin(t); M = np.array([[c * zx, -s * zy, 0], [s * zx, c * zy, 0]]); M[:, 2] = np.array([cx if tx is None else tx, cy if ty is None else ty]) - M[:, :2] @ [cx, cy]; return M
def mean(P):
    """the middle of several pictures (what an open shutter sees)"""
    a = P[0].astype(np.float32)
    for p in P[1:]: cv2.accumulate(p, a)
    return cv2.convertScaleAbs(a, alpha=1 / len(P))
def darker(o, m, k):
    """o made darker by the share k where m is 1 (a shadow)"""
    return cv2.multiply(o, cv2.cvtColor((255 - 255 * k * m).astype(np.uint8), cv2.COLOR_GRAY2BGR), scale=1 / 255.)
def swept(draw, u, step, n=13):
    """what an open shutter sees of a fast movement: draw(moment, w, h) many times, small, laid over each other"""
    P = [draw(clamp(u + (q / (n - 1) - .5) * step), W // 2, H // 2) for q in range(n)]; return cv2.resize(cv2.GaussianBlur(mean(P), (0, 0), 1.6), (W, H), interpolation=cv2.INTER_LINEAR)
def threes(i, k): return i // k * k
def seen_at(T, k, soft=.02): return np.clip((k - T) / soft + .5, 0, 1)         # T: when each point is reached

# ---------- raw: marker, tape, paper, a hand ----------
def scribble(t, A, B, i, u):
    """a marker scrubs over the picture from the top down; where the ink was a moment ago the next take shows"""
    if "T" not in t.mem:
        w, h = W // 2, H // 2; r = t.r; T = np.full((h, w), 1.25, np.float32); n = 7; P = []
        for k in range(n + 1): P.append((-60 + r.uniform(-20, 20) if k % 2 else w + 60 + r.uniform(-20, 20), -40 + (h + 90) * k / n + r.uniform(-22, 22)))
        q = np.concatenate([np.linspace(a, b, 26, endpoint=False) for a, b in zip(P, P[1:])]); q[:, 1] += np.interp(np.arange(len(q)), np.arange(0, len(q) + 13, 13), r.normal(0, 14, len(range(0, len(q) + 13, 13)))); wide = 205; hairs = []
        for z in range(58):                                                    # a brush is many hairs: each has its own paint, some run dry
            o = (z / 57 - .5) * wide; dry = r.random() < .2 + .5 * abs(o / wide) * 2; hairs.append((o + r.uniform(-3, 3), r.uniform(-.012, .012), dry, r.uniform(0, 6.3), int(r.integers(3, 7))))
        for j in range(len(q) - 2, -1, -1):                                    # backwards, so that the first touch stays on top
            for o, late, dry, ph, wd in hairs:
                if dry and math.sin(j * .37 + ph) > .1: continue
                cv2.line(T, (int(q[j][0]), int(q[j][1] + o)), (int(q[j + 1][0]), int(q[j + 1][1] + o)), float(j / len(q) + late), wd)
        t.mem["T"] = cv2.resize(T, (W, H), interpolation=cv2.INTER_LINEAR)
    s = threes(i, 3); k = (s + 3) / (threes(t.n - 1, 3) + 3); T = t.mem["T"]
    if t.mem.get("s") != s: t.mem.update(s=s, ink=seen_at(T, k * 1.62, .03), new=seen_at(T, k * 1.62 - .62 if k < 1 else 2, .03))
    o = mix(A, flat(colour(t.L, "accent")), t.mem["ink"]); return mix(o, B, t.mem["new"])
def tape_jump(t, A, B, i, u):
    """a tape that skips: the picture slips upward, the seam between two pictures runs through, lines tear sideways"""
    r = np.random.default_rng(t.seed + i); up = [.0, .34, .72, .95, 1.][min(4, int(u * 5))]; y = int(H * up); P = np.concatenate([A[y:], B[:y]]) if y else A.copy(); seam = H - y; bar = 46
    if 0 < up < 1: a, b = max(0, seam - bar), min(H, seam + bar); g = cv2.resize(r.integers(60, 165, (max(1, (b - a) // 5), 60), dtype=np.uint8), (W, b - a), interpolation=cv2.INTER_NEAREST); P[a:b] = cv2.addWeighted(P[a:b], .35, cv2.cvtColor(g, cv2.COLOR_GRAY2BGR), .65, 0)
    force = [70, 150, 190, 90, 26][min(4, int(u * 5))]; x = np.zeros(H, np.float32); c = seam if 0 < up < 1 else H * .8
    for _ in range(9): q, n = int(clamp(r.normal(c, H * .16), 0, H - 1)), int(r.integers(8, 90)); x[q:q + n] += r.uniform(-1, 1) * force
    x += np.exp(-np.abs(np.arange(H) - c) / 130) * force * .9; x = np.convolve(np.pad(x, 2, "edge"), np.ones(5) / 5, "valid"); mx = np.arange(W, dtype=np.float32)[None] + x[:, None].astype(np.float32); my = np.repeat(np.arange(H, dtype=np.float32)[:, None], W, 1); P = cv2.remap(P, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    Y = cv2.cvtColor(P, cv2.COLOR_BGR2YCrCb); C = cv2.blur(cv2.resize(Y[..., 1:], (W // 4, H // 4)), (13, 1)); Y[..., 1:] = cv2.resize(C, (W, H)); P = cv2.cvtColor(Y, cv2.COLOR_YCrCb2BGR)      # colour lies unsharp on old tape
    for _ in range(int(16 * force / 190)): y, a, n = int(clamp(r.normal(c, H * .2), 0, H - 4)), int(r.integers(0, W)), int(r.integers(60, 520)); P[y:y + int(r.integers(2, 5)), a:a + n] = 225
    return P
def rip(t, A, B, i, u):
    """the old picture is paper: torn in two from the top, the halves are pulled away"""
    if "x" not in t.mem:
        r = t.r; g = lambda step, a: np.interp(np.arange(H), np.arange(0, H + step, step), r.normal(0, a, len(range(0, H + step, step)))); x = W * r.uniform(.46, .54) + np.linspace(-1, 1, H) * W * r.uniform(-.12, .12) + g(260, 46) + g(60, 13) + g(14, 5) + g(4, 2.2); X = np.arange(W)[None]; e1, e2 = np.abs(26 + g(70, 15) + g(12, 6) + g(4, 2)), np.abs(7 + g(40, 7) + g(6, 2)); f = lambda m: cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)
        t.mem.update(x=x, L=(f(X < x[:, None]), f(X < (x + e1)[:, None])), R=(f(X >= x[:, None]), f(X >= (x - e2)[:, None])), paper=cv2.cvtColor(np.clip(244 + cv2.GaussianBlur(r.normal(0, 60, (H, W)).astype(np.float32), (0, 0), 3), 215, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR))
    s = threes(i, 2); k = (s + 2) / (threes(t.n - 1, 2) + 2.6); o = B; foot = float(t.mem["x"][-1])
    for side, m in ((1, t.mem["R"]), (-1, t.mem["L"])):
        d = side * (1.2 + 33 * k ** 1.9); M = turned(foot, H, d, 1, tx=foot + side * W * .95 * k ** 3.8, ty=H + (150 + 260 * (side > 0)) * k ** 3); pic = mix(t.mem["paper"], A, m[0]); a = cv2.warpAffine(m[1], np.float32(M), (W, H), flags=cv2.INTER_LINEAR)
        sh = big(cv2.GaussianBlur(cv2.resize(a, (W // 8, H // 8)), (0, 0), 4)); o = darker(o, np.roll(sh, 14, 0), .45); o = mix(o, laid(pic, M, cv2.BORDER_REPLICATE), a)
    return o
def over_lens(t, A, B, i, u):
    """something dark and out of focus passes close before the lens, from one side to the other; behind it is the next take"""
    w, h = W // 8, H // 8
    if "m" not in t.mem:
        r = t.r; m = np.zeros((h, w * 5), np.float32); x0, x1 = int(w * 1.75), int(w * 3.25); cv2.fillPoly(m, [np.array([(x0 + 14, -30), (x1 - 12, -30), (x1 + 30, h + 30), (x0 + 38, h + 30)], np.int32)], 1.)
        for k in range(4): c = (x0 + 4 + int(r.uniform(-4, 8)), int(h * (.17 + .205 * k))); cv2.ellipse(m, c, (int(r.uniform(44, 62)), 15), 8 - k * 5, 0, 360, 1., -1)
        t.mem["m"] = cv2.GaussianBlur(m, (0, 0), 4.5)
    v = w * 3.3 / t.n; at = w * (.35 + 3.3 * u) * 1.; m = cv2.blur(t.mem["m"], (int(v * .5) | 1, 3)); a = int(clamp(at, 0, w * 4 - 1)); m = m[:, a:a + w]; m = m if t.way > 0 else m[:, ::-1]
    X = np.linspace(0, 1, w)[None].repeat(h, 0); mid = (w * 2.5 - at) / w; X = X if t.way > 0 else 1 - X; new = big(np.clip((X - mid) * 5 + .5, 0, 1).astype(np.float32)); base = mix(A, B, new); g = cv2.blur(cv2.resize(base, (w, h), interpolation=cv2.INTER_AREA), (61, 25)); g = cv2.resize(g, (W, H)); dark = cv2.addWeighted(g, .26, flat((66, 38, 27)), .66, 0); return mix(base, dark, big(m) * .985)
def flash_frame(t, A, B, i, u):
    """one picture gets far too much light, as when a camera starts"""
    k = [.4, .66, .5, .26, .1][min(4, int(u * 5))]; P = A if i == 0 else B; a = cv2.convertScaleAbs(P, alpha=1 + 1.5 * k, beta=74 * k); g = cv2.GaussianBlur(cv2.resize(a, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 9); return cv2.addWeighted(a, 1, cv2.convertScaleAbs(cv2.resize(g, (W, H)) * np.float32([.82, .95, 1.])), .34 * k, 0)

# ---------- clean: exact, along straight lines ----------
def slide(t, A, B, i, u):
    """both pictures move one width to the side, blurred by exactly the way they go while the shutter is open"""
    p = lambda v: ease(clamp(v), "soft") * .35 + .65 * ease(ease(clamp(v), "soft"), "soft"); k = int(abs(p(u + .5 / t.n) - p(u - .5 / t.n)) * W * .62) | 1; x = int(round(p(u) * W)); L, R = (A, B) if t.way > 0 else (B, A); x = x if t.way > 0 else W - x
    C = np.concatenate([cv2.copyMakeBorder(L, 0, 0, k, 0, cv2.BORDER_REFLECT_101), cv2.copyMakeBorder(R, 0, 0, 0, k, cv2.BORDER_REFLECT_101)], 1)[:, x:x + W + 2 * k]; return (cv2.blur(C, (k, 1)) if k > 1 else C)[:, k:k + W].copy()
def wipe(t, A, B, i, u):
    """a straight edge goes over the picture with a thin line of the accent on it"""
    x = int(round(ease(u, "sine") * (W + 12))) - 6; o = A.copy(); wd = max(8, t.L["line"]["wide"]); P, Q = (o, B) if t.way > 0 else (o[:, ::-1], B[:, ::-1]); P[:, :max(0, x)] = Q[:, :max(0, x)]; n = min(W, x + 70) - max(0, x)
    if n > 0: a = max(0, x); P[:, a:a + n] = (P[:, a:a + n] * (1 - .3 * np.linspace(1, 0, 70, dtype=np.float32)[:n] ** 2)[None, :, None]).astype(np.uint8)
    P[:, max(0, x - wd // 2):max(0, x + wd - wd // 2)] = colour(t.L, "accent")[::-1]; return o
def fade(t, A, B, i, u): return both(A, B, ease(u, "soft"))
def grid(t, A, B, i, u):
    """four equal columns change one after the other, each with the thin line on its edge"""
    o = A.copy(); c = colour(t.L, "accent")[::-1]; n = 4; w = W // n
    for q in range(n):
        k = ease(clamp((u - (q if t.way > 0 else n - 1 - q) * .13) / .58), "soft"); y = int(round(k * (H + 10))) - 5; P, Q = o[:, q * w:q * w + w], B[:, q * w:q * w + w]
        if q % 2: P, Q = P[::-1], Q[::-1]
        if y > 0: P[:y] = Q[:y]
        if 0 < k < 1: P[max(0, y - 4):max(0, y + 4)] = c
    return o
def match_zoom(t, A, B, i, u):
    """goes fast into the face of the old picture and comes to rest on the face of the new one, both equally big and in the same place at the change"""
    (ax, ay, ah), (bx, by, bh) = t.focus; r = clamp(bh / ah, .55, 1.8); za, zb = max(1.1, 1.5 * math.sqrt(r)), max(1.1, 1.5 / math.sqrt(r)); mx, my = (ax + bx) / 2, (ay + by) / 2
    if abs(u - .5) < .36: a, b = (cv2.resize(P, (W // 2, H // 2), interpolation=cv2.INTER_AREA) for P in (A, B))
    def one(P, old, k, h=1): z, cx, cy, q = (za, ax, ay, k) if old else (zb, bx, by, k); s = 1 + (z - 1) * q; px, py = cx + (mx - cx) * q, cy + (my - cy) * q; return cv2.warpAffine(P, np.float32([[s, 0, clamp(px - cx * s, W - W * s, 0) * h], [0, s, clamp(py - cy * s, H - H * s, 0) * h]]), (int(W * h), int(H * h)), borderMode=cv2.BORDER_REPLICATE)
    def at(v): v = clamp(v); return (A, True, (v / .5) ** 2.6) if v < .5 else (B, False, ((1 - v) / .5) ** 2.6)
    if abs(u - .5) < .36: return swept(lambda v, w, h: one(b if at(v)[0] is B else a, *at(v)[1:], .5), u, .85 / t.n)
    return one(*at(u))

# ---------- playful: stickers, bounces ----------
def sticker(t, o, P, M, rim, shade=.3):
    """P as a sticker with round corners and a white rim, laid on o by the matrix M"""
    if "st" not in t.mem or t.mem["st"][0] != rim:
        q = 80; m = lambda g: cv2.GaussianBlur(np.array(_round(W + 2 * q, H + 2 * q, q - g, 58 + g), np.float32) / 255, (0, 0), 1.); t.mem["st"] = (rim, q, m(0), m(rim))
    _, q, inn, out = t.mem["st"]; M = np.array(M, float); N = M.copy(); N[:, 2] -= M[:, :2] @ [q, q]; f = lambda m: cv2.warpAffine(m, np.float32(N), (W, H), flags=cv2.INTER_LINEAR); a, b = f(out), f(inn)
    if shade: s = big(cv2.GaussianBlur(cv2.resize(a, (W // 8, H // 8)), (0, 0), 4)); s = cv2.warpAffine(s, np.float32([[1, 0, 10], [0, 1, 30]]), (W, H)); o = darker(o, s, shade * 1.2)
    return mix(mix(o, flat((255, 255, 255)), a), laid(P, M, cv2.BORDER_REPLICATE), b)
def _round(w, h, off, r): im = Image.new("L", (w, h), 0); ImageDraw.Draw(im).rounded_rectangle((off, off, w - off, h - off), r, fill=255); return im
def spin(t, A, B, i, u):
    """the picture whirls round and the next one comes out of the whirl, a little too far and back"""
    deg = lambda v: t.way * (150 * (clamp(v) / .45) ** 2.3 if v < .45 else -150 * (1 - ease((v - .45) / .55, "back")) ); z = lambda v: 1 + .62 * math.sin(math.pi * clamp(v)) ** 1.2
    if .1 < u < .8: a, b = (cv2.resize(P, (W // 2, H // 2), interpolation=cv2.INTER_AREA) for P in (A, B)); return swept(lambda v, w, h: cv2.warpAffine(a if v < .45 else b, np.float32(turned(w / 2, h / 2, deg(v), z(v))), (w, h), borderMode=cv2.BORDER_REFLECT_101), u, .7 / t.n, 15)
    return laid(A if u < .45 else B, turned(W / 2, H / 2, deg(u), z(u)))
def pop(t, A, B, i, u):
    """the new picture jumps in as a sticker, bounces and grows until it is the whole picture"""
    k = [ease(clamp(u / .42), "back") * .62, .62 + .05 * math.sin((u - .42) * 26) * math.exp(-(u - .42) * 9) + .56 * ease(clamp((u - .56) / .44), "in") ** .72][u >= .42]; k = max(.04, k); q = .1 * math.sin(u * 22) * math.exp(-u * 4); o = cv2.convertScaleAbs(A, alpha=1 - .12 * min(1, u * 3)); return sticker(t, o, B, turned(W / 2, H / 2, t.way * -9 * (1 - clamp(u * 1.15)), k * (1 + q), k * (1 - q), ty=H / 2 + 60 * (1 - u)), 34)
def drop(t, A, B, i, u):
    """the old picture comes loose like a sticker, hangs from one corner, swings and falls out below"""
    a = clamp(u / .5); b = clamp((u - .46) / .54); z = 1 - .13 * ease(a * 2.2, "out"); d = t.way * (15 * math.sin(a * 5.4) * (.35 + .65 * a) * (1 - .3 * a) + 26 * b ** 1.4); hx = W * .12 if t.way > 0 else W * .88; M = turned(hx, H * .06, d, z, tx=hx + (W * .5 - hx) * .13 + t.way * 130 * b, ty=H * .06 + 50 * a + H * 1.42 * b ** 2); return sticker(t, B, A, M, 34)
def blob(t, A, B, i, u):
    """a soft round shape opens and wobbles, with two coloured rings before it"""
    a = np.linspace(0, 2 * math.pi, 120, endpoint=False); cx, cy = W / 2 + (t.focus[1][0] - W / 2) * .45, H / 2 + (t.focus[1][1] - H / 2) * .6; far = max(math.hypot(x - cx, y - cy) for x in (0, W) for y in (0, H)); o = A.copy(); sq = .3 * math.sin(u * 13) * math.exp(-u * 2.6)
    def shape(v):
        v = clamp(v); g = (.34 * ease(v / .4, "back") if v < .4 else .34 - .03 * math.sin((v - .4) * 16) * (v < .6) + .86 * clamp((v - .5) / .5) ** 1.7) * far * 1.06; wv = 1 + .075 * np.sin(3 * a + u * 9 + t.seed) + .045 * np.sin(5 * a - u * 11); return np.stack([cx + np.cos(a) * g * wv * (1 + sq), cy + np.sin(a) * g * wv * (1 - sq)], 1)
    I = lambda p: [np.round(p * 8).astype(np.int32)]; big_ = shape(u); wd = 1 + .5 * (1 - u)
    for c, more in (("second", 96), ("accent", 52)): d = big_ - [cx, cy]; n = np.hypot(*d.T)[:, None]; cv2.fillPoly(o, I(big_ + d / np.maximum(n, 1) * more * wd * min(1, u * 5)), colour(t.L, c)[::-1], cv2.LINE_AA, 3)
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, I(big_), 255, cv2.LINE_AA, 3); return mix(o, B, m.astype(np.float32) / 255)
def slices(t, A, B, i, u):
    """slanted bands of the new picture shoot in from left and right, one after the other, and lock"""
    n, s = 6, .16; o = A.copy(); h = (H + W * s) / n
    for k in [0, 3, 1, 4, 2, 5]:
        v = clamp((u * 1.02 - [0, 3, 1, 4, 2, 5].index(k) * .085) / .56); g = (1 - ease(v, "back")) * W * 1.12 * (1 if k % 2 else -1) * t.way
        if v <= 0: continue
        y0 = k * h - W * s; Q = np.array([(0, y0 + W * s), (W, y0), (W, y0 + h), (0, y0 + W * s + h)]) + [g, -g * s]
        if abs(g) < W * .1: Q[[0, 3]] += [-W * .12, W * .12 * s]; Q[[1, 2]] += [W * .12, -W * .12 * s]
        a, b = max(0, int(Q[:, 1].min()) - 12), min(H, int(Q[:, 1].max()) + 14)
        if b <= a: continue
        m = np.zeros((b - a, W), np.uint8); I = np.round((Q - [0, a]) * 8).astype(np.int32); cv2.fillPoly(m, [I], 255, cv2.LINE_AA, 3); P = cv2.warpAffine(B, np.float32([[1, 0, g], [0, 1, -g * s - a]]), (W, b - a), borderMode=cv2.BORDER_REFLECT_101); mf = m.astype(np.float32) / 255; o[a:b] = cv2.blendLinear(o[a:b], P, 1 - mf, mf); wd = int(round(18 * (1 - clamp((u - .72) / .24))))
        if wd > 0: R = o[a:b].copy(); cv2.polylines(R, [I], True, (255, 255, 255), wd, cv2.LINE_AA, 3); o[a:b] = R
    return o

# ---------- calm: light and time ----------
def slow_fade(t, A, B, i, u): return both(A, B, ease(u, "sine"))
def breath(t, A, B, i, u):
    """goes down to the look's dark tone and up again, the camera breathing with it"""
    k = math.sin(math.pi * u) ** 1.5; q = ease((u - .3) / .4, "sine"); z = 1 + .035 * ease(1 - abs(2 * u - 1), "sine"); P = both(A, B, q) if 0 < q < 1 else A if q <= 0 else B; return cv2.addWeighted(laid(P, turned(W / 2, H * .45, 0, z)), 1 - .66 * k, flat(colour(t.L, "edge")), .66 * k, 0)
def light_leak(t, A, B, i, u):
    """warm light drifts over the picture; under it the old one becomes the new one"""
    w, h = W // 8, H // 8; y, x = np.mgrid[0:1:h * 1j, 0:1:w * 1j]; x = x if t.way > 0 else 1 - x; d = x * .8 + y * .35 + .05 * np.sin(y * 7 + t.seed); at = -.45 + 2.05 * u; new = big(ease_all((at - d) / .75 + .5)); P = mix(A, B, new); L = np.exp(-((d - at) / .42) ** 2) * .62 * math.sin(math.pi * u) ** .6 + .10 * math.sin(math.pi * u); c = np.float32(colour(t.L, "accent")[::-1]) * .55 + np.float32([96, 178, 255]) * .45; V = cv2.resize((L[..., None] * c).astype(np.float32), (W, H)); V = np.clip(V, 0, 255).astype(np.uint8); return cv2.bitwise_not(cv2.multiply(cv2.bitwise_not(P), cv2.bitwise_not(V), scale=1 / 255.))       # as light adds up, never over white
def ease_all(v): v = np.clip(v, 0, 1); return (v * v * (3 - 2 * v)).astype(np.float32)

# kind: (drawing, its look, length as a share of the look's "frames", fewest, most frames, share of it that lies before the cut)
KINDS = {"scribble": (scribble, "raw", 2.5, 12, 18, .45), "tape jump": (tape_jump, "raw", .8, 4, 5, .5), "rip": (rip, "raw", 2.3, 12, 16, .3), "hand": (over_lens, "raw", 1.5, 8, 11, .5), "flash frame": (flash_frame, "raw", .7, 4, 5, .25),
         "slide": (slide, "clean", 1.0, 9, 14, .5), "wipe": (wipe, "clean", 1.0, 9, 14, .5), "fade": (fade, "clean", .5, 5, 10, .5), "grid": (grid, "clean", 1.15, 11, 16, .5), "match zoom": (match_zoom, "clean", 1.0, 10, 14, .5),
         "spin": (spin, "playful", 1.1, 11, 15, .45), "pop": (pop, "playful", 1.25, 13, 17, .5), "drop": (drop, "playful", 1.3, 14, 18, .35), "blob": (blob, "playful", 1.1, 12, 16, .5), "slices": (slices, "playful", 1.15, 12, 16, .5),
         "slow fade": (slow_fade, "calm", 1.2, 18, 24, .5), "soft": (fade, "calm", .4, 6, 8, .5), "breath": (breath, "calm", 1.2, 20, 24, .5), "light leak": (light_leak, "calm", 1.2, 20, 24, .5)}
NAMES = ["cut", "zoom cut", *KINDS]

class Turn:
    def __init__(s, what, kind, f0, f1, cut, join=None, thing=None, L=None, seed=0, focus=None):
        s.what, s.kind, s.f0, s.f1, s.cut, s.join, s.thing, s.L, s.seed = what, kind, int(f0), int(f1), int(cut), join, thing, L, seed; s.n = s.f1 - s.f0; s.mem = {}; s.r = np.random.default_rng(seed); s.way = -1 if what == "leave" or seed % 2 and what == "join" else 1; s.focus = focus or ((W / 2, H * .45, 500.),) * 2
    def draw(s, A, B, f):
        i = clampi(f - s.f0, 0, s.n - 1); a = KINDS[s.kind][0](s, A, B, i, (i + 1) / (s.n + 1))
        if i == s.n - 1: s.mem = {}; s.r = np.random.default_rng(s.seed)       # it is over: nothing is kept
        return a
class Hold(Turn):
    """an insert that ends right before the next one stays until that one is there (else the footage would flash up between them)"""
    def draw(s, A, B, f): return A.copy()
class Closer:
    """the camera stands a little closer between two cuts (make.py asks it like any move)"""
    kind = "zoom cut"; paints = False
    def __init__(s, show, f0, f1, by): s.f0, s.f1, s.by = f0, f1, by; F = [b for b in show.faces[f0:f1:3] if b]; b = np.median(np.array(F), 0) if F else None; s.p = (float(b[0] + b[2]) / 2, float(b[1] * .4 + b[3] * .6)) if F else (W / 2, H * .45)
    def zoom(s, f): return s.by, *s.p

# ---------- which one, where, how long ----------
def stands(show, f0, f1):
    """a move that holds or shares the picture somewhere in f0..f1, or None"""
    return next((m for m in show.moves if m.f0 < f1 and m.f1 > f0 and (hasattr(m, "pick") or getattr(m, "it", {}).get("do") == "split")), None)
def length(show, kind, own=None): _, _, k, lo, hi, _ = KINDS[kind]; return clampi(own, 3, 24) if own else clampi(round(k * show.look["turns"]["frames"]), lo, hi)
def starts(show, f0, cut):
    """a first frame that does not lie inside a stressed word: such a word is let out first"""
    for w in show.words:
        a, b = w["s"] * FPS, w["e"] * FPS
        if w.get("stress") and a + 1 < f0 < b - 1: return min(int(math.ceil(b)) - 1, cut)
    return f0
def focus(show, f, g):
    q = []
    for k in (f, g): b = show.face(clampi(k, 0, show.n - 1)) if k is not None else None; q.append(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, max(120., b[3] - b[1])) if b and b[3] - b[1] > 60 else (W / 2, H * .45, 500.))
    return tuple(q)
def own_cuts(show, k):
    """cuts the maker of the raw film made himself close to join k: (frames before, frames after the cut) that are of one piece on both sides"""
    c = show.joins[k]["f"]; a, b = max(0, c - 13), min(show.n, c + 13); w, h = 54, 96; get = lambda f, s, n: [x.astype(np.float32) for x in frames(f, w, h, start=max(0, s / FPS - .004), n=n, gray=True)]; P = get(show.base, a, b - a); f = show.base[:-4] + ".tails.mp4"; T = get(f, k * 24, 24) if os.path.isfile(f) else []
    def gaps(Q): d = [float(np.abs(x - y).mean()) for x, y in zip(Q, Q[1:])]; m = float(np.median(d)) if d else 0; return [i + 1 for i, v in enumerate(d) if v > 16 and v > 3.5 * m]
    m = c - a; before = min([12] + [m - g for g in gaps(P[:m])] + [12 - g for g in gaps(T[12:])]); after = min([12] + [g for g in gaps(P[m:])] + [g for g in gaps(T[:12])]); return before, after
def join_turn(show, k, kind, own=None):
    j = show.joins[k]; c = j["f"]; n = length(show, kind, own); p, q = own_cuts(show, k); lo, hi = max(1, c - p), min(show.n, c + q); lo = max(lo, show.joins[k - 1]["f"] + 1 if k else 1); hi = min(hi, show.joins[k + 1]["f"] if k + 1 < len(show.joins) else show.n); f0 = starts(show, max(lo, c - round(n * KINDS[kind][5])), c); f1 = min(hi, f0 + n)
    return Turn("join", kind, f0, f1, c, k, None, show.look, 101 + k, focus(show, c - 1, c)) if f1 - f0 >= min(4, n) else None
def plan(show, spec, inserts):
    T = show.look["turns"]; own, out, count = {}, [], {}; J = show.joins; every = T["every"] * FPS
    def next_of(what):
        k = T.get(what, "cut")
        if isinstance(k, list): count[what] = count.get(what, -1) + 1; k = k[count[what] % len(k)] if k else "cut"
        if k not in NAMES: raise Wrong(f"turns: the look asks for \"{k}\", which there is not; there are: {', '.join(NAMES)}")
        return k
    places = [(j["f"], "join", k) for k, j in enumerate(J)] + [(t.f0, "insert", t) for t in inserts] + [(t.f1, "leave", t) for t in inserts]
    for n, it in enumerate(spec if isinstance(spec, list) else [], 1):         # the edit's own rows
        if it.get("do") not in NAMES: raise Wrong(f"turn {n}: there is no \"{it.get('do')}\"; there are: {', '.join(NAMES)}")
        at = it.get("at"); num = isinstance(at, (int, float)) or re.fullmatch(r"\d+(\.\d+)?", str(at)); ats = []
        if num: ats, room = [float(at) * FPS], 1.0 * FPS
        else:
            room = 14; i = find(show.words, at)
            while i is not None: ats.append(show.at(i)); i = None if "#" in str(at) else find(show.words, at, None, i + 1)
            if not ats: raise Wrong(f"turn {n}: \"{at}\" is not said")
        best = min(((abs(p[0] - a), q) for a in ats for q, p in enumerate(places)), default=(1e9, 0))
        if best[0] > room: raise Wrong(f"turn {n}: there is no join and no insert at \"{at}\"; joins are at " + (", ".join(f"{j['f'] / FPS:.2f}" for j in J) or "none") + " s")
        p = places[best[1]]; own[(p[1], p[2] if p[1] == "join" else id(p[2]))] = it
    # into and out of the inserts
    ins = sorted(inserts, key=lambda t: t.f0); spans = []
    for q, t in enumerate(ins):
        after = ins[q + 1] if q + 1 < len(ins) else None; room = t.f1 - t.f0; e = l = None
        a = own.get(("insert", id(t))); kind = a["do"] if a else next_of("insert")
        if kind in KINDS and t.f0 > 2: n = min(length(show, kind, a and a.get("frames")), room // 2); e = Turn("insert", kind, max(1, starts(show, t.f0 - min(6, n // 3), t.f0)), 0, t.f0, None, t, show.look, 301 + q, focus(show, t.f0 - 1, None)); e.f1 = min(e.f0 + n, t.f1 - 2); e.n = e.f1 - e.f0; out.append(e)
        a = own.get(("leave", id(t))); near = after is not None and after.f0 - t.f1 <= 12; kind = a["do"] if a else "cut" if near else next_of("leave")
        if near: t._next = after
        elif kind in KINDS and t.f1 < show.n - 2: n = min(length(show, kind, a and a.get("frames")), room // 2); f1 = min(show.n, t.f1 + min(6, n // 3), after.f0 - 6 if after else show.n); l = Turn("leave", kind, f1 - n, f1, t.f1, None, t, show.look, 401 + q, focus(show, None, t.f1)); out.append(l)
        spans.append((e.f0 if e else t.f0, l.f1 if l else t.f1))
    for t in ins:
        if (b := getattr(t, "_next", None)) is not None: e = next((u for u in out if u.what == "insert" and u.thing is b), None); out.append(Hold("leave", "hold", t.f1 - 1, max(t.f1, e.f1 if e else b.f0), t.f1, None, t, show.look)); del t._next
    # the joins: the edit's own rows first, then new takes, then jumps
    hidden = lambda a, b: any(a < y and b > x for x, y in spans); W_ = show.words; kinds = {}
    for k, j in enumerate(J):
        last = next((w["w"] for w in reversed(W_) if w["s"] * FPS < j["f"] - 1), ""); kinds[k] = "take" if j["kind"] == "take" or j["kind"] == "jump" and abs(j["gone"]) >= BIG_GAP and last[-1:] in ".!?" else j["kind"]
    seen = [(u.f0, u.f1) for u in out if u.kind != "hold"]; order = [k for k in kinds if ("join", k) in own] + [k for k in kinds if ("join", k) not in own and kinds[k] == "take"] + [k for k in kinds if ("join", k) not in own and kinds[k] != "take"]; closer = {}
    for k in order:
        j, it = J[k], own.get(("join", k)); c = j["f"]
        if not it and (kinds[k] == "jump" and abs(j["gone"]) < SMALL_GAP or hidden(c - 1, c + 1)): continue
        far = min([max(a - c, c - b, 0) for a, b in seen] or [1e9])
        if not it and kinds[k] == "take" and far < every: kind = "zoom cut" if "zoom cut" in (T.get("jump"), *(T["jump"] if isinstance(T.get("jump"), list) else [])) else T["jump"] if T.get("jump") in QUIET_ONES else "cut"
        elif not it and T.get(kinds[k]) not in QUIET_ONES and far < every: kind = "cut"
        else: kind = it["do"] if it else next_of(kinds[k])
        if kind == "cut": continue
        if kind == "zoom cut": closer[k] = bool(it); continue
        u = join_turn(show, k, kind, it and it.get("frames"))
        if u is None or (m := stands(show, u.f0, u.f1)) or hidden(u.f0, u.f1):
            if it: raise Wrong(f"turn at {c / FPS:.2f} s ({kind}): " + ("there is no room for it: another cut (one of ours, or one the raw film already had) lies too close" if u is None else "the picture stands still or is shared there" if m else "an insert covers this join") + "; take \"cut\"")
            continue
        out.append(u); seen += [(u.f0, u.f1)] if kind not in QUIET_ONES else []
    # zoom cuts: closer, wide, closer... each until the next join
    near, by, k = False, show.look["camera"]["jump_zoom"], 0; by = by if by > 1.01 else 1.1; shown = {u.join for u in out if u.what == "join"}
    while k < len(J):
        if k not in closer: near = False; k += 1; continue
        near = not near; e = k + 1
        while e < len(J) and e not in closer and e not in shown and kinds[e] == "jump" and abs(J[e]["gone"]) < SMALL_GAP: e += 1      # a join nobody sees: the camera stays as it stands
        if near:
            a, b = J[k]["f"], J[e]["f"] if e < len(J) else show.n; m = Closer(show, a, b, by); clash = any(x.f0 < b and x.f1 > a for x in show.moves if not isinstance(x, Closer))
            F = union([[(v - m.p[q % 2]) * by + m.p[q % 2] for q, v in enumerate(show.faces[f])] for f in range(a, b, 6) if show.faces[f]]); hit = F and any(r["what"] == "thing" and r["box"] and not r.get("open") and r["f0"] < b and r["f1"] > a and over(F, r["box"]) for r in show.log)
            if closer[k] or not clash and not hit: show.moves.append(m); show.note("turn", "zoom cut", a, b)
            else: near = False                                                 # a move of its own is there, or a thing would lie on the face
        k = e
    for u in out:
        if u.kind != "hold": show.note("turn", u.kind, u.f0, u.f1, None, why=u.what)
    return sorted(out, key=lambda u: u.f0)
