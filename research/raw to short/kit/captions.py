# CAPTIONS: the spoken words on the film, word by word, in the hand of the look. make.py calls this; nothing here runs by itself.
#   edit.json "captions": true | false | {"place": "bottom" | "top" | "middle" | 0.7 (height of the middle, 0-1), "avoid": [[x0, y0, x1, y1] 0-1 (, from second, to second)] (words that are burnt into the raw film),
#                         "insert": "quiet" | "away" (what they do while a thing is the whole picture), "fix": {"heard": "right"}, and "underline": [numbers of words] (plain letters only), any key of the look's own "captions": size, words, lines, stress, ground ...}
# Four KINDS, chosen by the look's "ground" / "style": tape or marker (whole strip at once, crooked, underlined by hand), card (exact, words light up), none + pop (one or two huge words that bounce), shade (phrases that fade).
from core import *
from see import SMALL, HARD
TURN = set("but so because and or if when which then than let lets while until though although where who before after".split())      # a new thought begins here
HANGS = set("the a an my your his her our their its to of in on at for with from by and but or so because if i i'm im we're were you're youre it's its is are was be very not i'll ill i've ive don't dont that this these those he's she's they're theyre there's theres".replace("'", "").split())      # bad last words of a group
LEAST = 48                                                                     # px: smaller letters are not read on a phone

# ---------- can it be read? (WCAG contrast: 1 = the same, 21 = black on white) ----------
_lin = np.array([v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in np.arange(256) / 255.], np.float32)
def light(a, bgr=False):
    """how light a colour or a picture is, 0-1"""
    a = _lin[np.clip(np.asarray(a), 0, 255).astype(np.uint8)]; return a[..., 0] * (.0722 if bgr else .2126) + a[..., 1] * .7152 + a[..., 2] * (.2126 if bgr else .0722)
ratio = lambda a, b: (max(a, b) + .05) / (min(a, b) + .05)
grey = lambda l: 255 * (12.92 * l if l <= .0031308 else 1.055 * l ** (1 / 2.4) - .055)      # the grey that is as light as l
def mixed(a, b, k): return tuple(int(round(x * (1 - k) + y * k)) for x, y in zip(a, b))
def readable(col, ground, want=4.7, to=None):
    """the colour, moved towards white or black until it can be read on a ground that light"""
    to = to or ((255, 255, 255) if ground < .18 else (0, 0, 0))
    for k in np.linspace(0, 1, 21):
        c = mixed(col, to, k)
        if ratio(float(light(c)), ground) >= want: return c
    return to

# ---------- which words stand together ----------
def ends(w): return bool(re.search(r"[.!?][\"')]*$", w)) and not w.endswith("...")
def grouped(T, ix, joins, words, chars, lines):
    """the words `ix` parted into groups: at the cheapest places (sentence ends, pauses, joins, a new thought), never after "the" or with one small word alone"""
    n = len(ix); best = [0.] + [1e9] * n; frm = [0] * (n + 1); P = [plain(T[i]["w"]) for i in ix]; J = [j["f"] / FPS for j in joins]; small = lambda p: p in SMALL or len(p) < 2
    gap = [T[ix[k + 1]]["s"] - T[ix[k]]["e"] if k + 1 < n else 9. for k in range(n)]; join = [k + 1 < n and any(T[ix[k]]["e"] - .05 <= t <= T[ix[k + 1]]["s"] + .05 for t in J) for k in range(n)]
    glued = [k + 1 < n and T[ix[k + 1]]["w"][0] in ".-'\u2019%" for k in range(n)]
    inside = [(7 if ends(T[ix[k]]["w"]) else 1.2 if T[ix[k]]["w"][-1] in ",;:" else 0) + (4 if join[k] else 0) + (5 * min(gap[k], 1.6) if gap[k] > .25 else 0) + (1.7 if k + 1 < n and P[k + 1] in TURN else .7 if k + 1 < n and P[k + 1] in ("i", "im", "you", "we", "were", "its") and P[k] not in SMALL else 0) + (2.5 if T[ix[k]]["w"].endswith("...") else 0) for k in range(n)]
    after = [0 if k == n - 1 or ends(T[ix[k]]["w"]) or gap[k] > .5 else (9 if glued[k] else 0) + (3.5 if P[k] in HANGS and gap[k] < .3 else 0) - (1 if T[ix[k]]["w"][-1] in ",;:" else 0) - (1. if P[k + 1] in TURN else 0) + .4 for k in range(n)]
    for b in range(1, n + 1):
        cost = 0.
        for a in range(b - 1, max(-1, b - words - 1), -1):
            if a < b - 1: cost += inside[a]
            m = b - a; long = sum(len(T[i]["w"]) + 1 for i in ix[a:b]) - 1
            if m > 1 and long > chars * lines: break
            shown = (T[ix[b]]["s"] if b < n else T[ix[b - 1]]["e"] + .5) - T[ix[a]]["s"]
            c = cost + after[b - 1] + 1.6 * (1 - m / words) + ((8 if small(P[a]) else 1.8 if words > 2 else 0) if m == 1 else 0) + (3 if shown < .4 else 0) + (6 if m > 1 and all(map(small, P[a:b])) and words < 3 and m < 2 else 0)
            if best[a] + c < best[b]: best[b], frm[b] = best[a] + c, a
    out, b = [], n
    while b: out.append(ix[frm[b]:b]); b = frm[b]
    return out[::-1]

class Group: pass
class Captions:
    def __init__(s, show, settings=None, things=()):
        s.show, s.L = show, show.look; s.o = o = merged(s.L["captions"], settings or {}); s.things = list(things or []); s.rows, s.left, s.kept = [], [], {}; T = show.words; g = o["ground"]
        s.kind = g if g in ("tape", "marker", "card", "shade") else "pop" if o["style"] == "pop" else "none"; s.guard = o.get("guard", True); s.fnt = o.get("font") or (s.L["type"]["loud"] if s.kind == "pop" else s.L["type"]["font"]); s.edge = o["edge"] if s.kind in ("pop", "none") else 0
        if s.guard and s.kind in ("pop", "none"): s.edge = max(s.edge, .08)     # letters that lie bare on a film are not read without a rim
        s.C = {k: colour(s.L, k) for k in ("text", "edge", "accent", "second", "paper", "ink")}; s.C.update({k: colour(s.L, v) for k, v in (o.get("colours") or {}).items()}); ix = [i for i, w in enumerate(T) if plain(w["w"]) not in HARD and plain(w["w"])]; s.G = []
        G = grouped(T, ix, show.joins, int(o["words"]), int(o["max_chars"]), int(o["lines"])) if ix else []; lead = 5 if s.kind == "shade" else 0
        for k, a in enumerate(G):
            q = Group(); q.k, q.ix, q.quiet, q.level, q.at = k, a, False, 0., -9; q.f0 = max(0, show.at(a[0]) - lead); nxt = max(0, show.at(G[k + 1][0]) - lead) if k + 1 < len(G) else show.n; q.f1 = min(nxt, show.at(a[-1], True) + 15, show.n); q.next = q.f1 == nxt and k + 1 < len(G)
            if q.f1 > q.f0 and s.wanted(q): s.G.append(q)
        for q in s.G: s.lay(q, 1.)
        s.placed()
        for q in s.G: q.box = [q.x, q.y, q.x + q.w, q.y + q.h]; s.rows.append({"f0": q.f0, "f1": q.f1, "box": [round(v) for v in q.box], "words": q.text, "place": round((q.y + q.h / 2) / H, 3), "size": round(q.size), "read_at": (q.f0 + q.f1) // 2 if s.kind == "shade" else max(q.f0, min(q.f1 - (1 if q.next else 5), max(show.at(q.ix[-1]) + 8, (q.f0 + q.f1) // 2))), "quiet": q.quiet, "ink": [list(c) for c in s.inks()], "word_boxes": [[round(q.x + v) if e % 2 == 0 else round(q.y + v) for e, v in enumerate(w["seen"])] for w in q.W]}); show.note("caption", s.kind, q.f0, q.f1, q.box, words=q.text)
        if s.left: print("captions left out:", "; ".join(s.left))
    def inks(s):
        """the colours letters may have (check.py looks for them in the finished picture)"""
        t, a, e = (s.C[k] for k in ("text", "accent", "edge")); return [s.C["ink"]] if s.kind == "tape" else [t, *(mixed(a, t, k) for k in (0, .35, .65)), *((mixed(t, e, k) for k in (.42, .25)) if s.kind == "card" else ())]
    # ----- what lies there already -----
    def wanted(s, q):
        """False when a thing shows the very same words, or an insert wants the captions away; a group that reaches into such a time is made shorter"""
        for t in s.things:
            m = min(q.f1, t.f1) - max(q.f0, t.f0)
            if m <= 0: continue
            if t.it.get("thing") in ("words", "number") and not s.o.get("keep"):     # "keep": true = a subtitle never gives way to a number that says the same
                said = set(); [said.update(plain(x) for x in str(v).split()) for v in s.strings({k: v for k, v in t.it.items() if k not in ("from", "to", "how", "where", "thing", "near", "on", "note on", "strike on", "stress", "size", "file", "start", "hold", "lead", "captions")})]; said = said or {plain(w["w"]) for w in s.show.words[t.a:t.b + 1]}; mine = [plain(s.show.words[i]["w"]) for i in q.ix]; heavy = [p for p in mine if p not in SMALL] or mine
                if sum(p in said for p in heavy) >= .6 * len(heavy) and m > .4 * (q.f1 - q.f0): s.left.append(f"{q.f0 / FPS:.1f} s \"{' '.join(s.show.words[i]['w'] for i in q.ix)}\" (the thing \"{t.it['thing']}\" shows it)"); return False
            if t.mode == "insert":
                if t.it.get("captions", s.o.get("insert", "quiet")) == "away":
                    if m > .5 * (q.f1 - q.f0): return False
                    if q.f0 < t.f0: q.f1 = t.f0; q.next = False
                    else: q.f0 = t.f1
                else: q.quiet = q.quiet or m > .5 * (q.f1 - q.f0)
        return True
    def strings(s, v): return [v] if isinstance(v, (str, int, float)) and not isinstance(v, bool) else [x for y in (v.values() if isinstance(v, dict) else v if isinstance(v, list) else []) for x in s.strings(y)]
    def blocked(s, q):
        """the boxes this group may not touch in its whole time"""
        S, B = s.show, []; under = lambda f: any(t.mode == "insert" and t.f0 <= f < t.f1 for t in s.things); a, b = q.f0, q.f1
        ja, jb = max([0] + [j["f"] for j in S.joins if j["f"] <= a]), min([S.n] + [j["f"] for j in S.joins if j["f"] >= b]); F = [S.face(f) for f in range(a, b, 2) if not under(f)]; F = [x for x in F if x]
        if not F and not under(a): F = [x for f in list(range(max(ja, a - 24), a, 4)) + list(range(b, min(jb, b + 24), 4)) for x in [S.face(f)] if x]            # the head is turned away for a moment: it is still there
        if F: B.append(grown(union(F), .05))
        B += [t.box for t in s.things if t.mode != "insert" and t.box and t.f0 < b and t.f1 > a]; B += [r["box"] for r in S.log if r["kind"] == "words of a freeze" and r["f0"] < b and r["f1"] > a]
        for v in s.o.get("avoid") or []:
            if len(v) < 6 or v[4] * FPS < b and v[5] * FPS > a: B.append(union([S.seen_at([v[0] * W, v[1] * H, v[2] * W, v[3] * H], f) for f in range(a, b, 3)]))      # they move with the camera
        return B
    def placed(s):
        """one height for as long as possible: every group's cost of every height + the cost of hopping, the cheapest way through the whole film"""
        if not s.G: return
        p = s.o.get("place", "bottom"); like = {"bottom": 1330, "top": 360, "middle": 960}.get(p) if isinstance(p, str) else p * H; Y = np.arange(SAFE[1] + 20, SAFE[3] - 10, 20); like = 1330 if like is None else like
        def unary(q):
            top = Y - q.h / 2; c = np.abs(Y - (1420 if q.quiet else like)) / 100. + np.where((top < SAFE[1]) | (top + q.h > SAFE[3]), 1e4, 0)
            for b in s.blocked(q):
                dx = min(b[2], q.x + q.w) - max(b[0], q.x)
                if dx > 0: dy = np.clip(np.minimum(b[3] + 10, top + q.h) - np.maximum(b[1] - 10, top), 0, None); c += np.where(dy > 0, 60 + 100 * dy * dx / (q.w * q.h), 0)
            return c
        U = [unary(q) for q in s.G]
        for k, q in enumerate(s.G):                                            # no free height at all: smaller letters, before anything else
            for z in (.88, .78):
                if U[k].min() < 60 or q.size * z / q.zoom < LEAST: break
                s.lay(q, z); U[k] = unary(q)
        d = np.abs(Y[:, None] - Y[None]); cost, back = U[0].copy(), []
        for q, r, u in zip(s.G, s.G[1:], U[1:]):
            new = r.f0 - q.f1 > 20 or any(q.f0 < j["f"] <= r.f0 + 3 for j in s.show.joins); hop = np.where(d == 0, 0, (.8 + d / 500) if new else (5 + d / 200)); m = cost[:, None] + hop; b = m.argmin(0); back.append(b); cost = m[b, np.arange(len(Y))] + u
        i = int(cost.argmin()); I = [i]
        for b in back[::-1]: i = int(b[i]); I.append(i)
        keep = []
        for q, u, i in zip(s.G, U, I[::-1]):
            q.y = Y[i] - q.h / 2
            if u[i] < 60: keep.append(q)
            else: s.left.append(f"{q.f0 / FPS:.1f} s \"{q.text}\" (the face or a thing leaves no room)")
        s.G = keep
    # ----- letters -----
    def lay(s, q, zoom):
        """where every word of the group stands -> q.W [{t, i, x, y (its foot), f (font), w, seen (box)}], q.w, q.h, q.x"""
        T, o, r = s.show.words, s.o, random.Random(q.k * 13 + 5); up = s.L["type"]["case"]; q.zoom = zoom; pad = {"tape": (34, 14), "marker": (34, 14), "card": (34, 22), "shade": (30, 20)}.get(s.kind, (16, 12)); room = SAFE[2] - SAFE[0] - 2 * pad[0] - 24; words = []
        for n, i in enumerate(q.ix):
            t = T[i]["w"]; t = re.sub(r"[.,;:]+$", "", t) if s.kind in ("pop", "tape", "marker") and (n == len(q.ix) - 1 or s.kind == "pop") and not t.endswith("...") else t; words.append({"i": i, "t": t.upper() if up == "upper" else t.lower() if up == "lower" else t, "stress": (plain(t) in {plain(x) for x in o["only"]} if o.get("only") is not None else bool(T[i].get("stress")) and plain(t) not in SMALL) and not q.quiet})
        size = max(LEAST, o["size"] * zoom * (.86 if q.quiet else 1)); most = max(1, int(o["lines"])) + (s.kind == "pop")
        def measure(size):
            for w in words:
                big = w["stress"] and o["stress"] == "bigger"; w["f"] = font(s.L["type"]["quiet"] if w["stress"] and o["stress"] == "italic" and "italic" in s.L["type"]["quiet"] else s.fnt, size * (1.3 if big else 1)); w["w"] = w["f"].getlength(w["t"]); w["sp"] = 0 if w["t"][0] in ".-'\u2019%" else font(s.fnt, size).getlength(" ") * (.8 if s.kind == "pop" else 1.)
        wide = lambda L: sum(w["w"] + (w["sp"] if n else 0) for n, w in enumerate(L)); lines = None
        while lines is None:
            measure(size)
            for k in range(1, most + 1):                                       # as few lines as fit, as even as possible, not ending on "the"
                if k > len(words): break
                import itertools
                best = min(([words[a:b] for a, b in zip((0, *c), (*c, len(words)))] for c in itertools.combinations(range(1, len(words)), k - 1)), key=lambda Q: max(map(wide, Q)) + sum(90 for L in Q[:-1] if plain(L[-1]["t"]) in HANGS))
                if max(map(wide, best)) <= room and (k == most or s.kind == "pop" or max(sum(len(w["t"]) + 1 for w in L) - 1 for L in best) <= o["max_chars"]) and not (s.kind == "pop" and k == 1 and len(words) > 1 and wide(best[0]) > 620): lines = best; break
            if lines is None:
                if size <= LEAST: most += 1; size = LEAST; lines = [words] if most > 6 else None
                else: size = max(LEAST, size * .93)
        asc = lambda w: -w["f"].getbbox("H\u00a3d", anchor="ls")[1]; dsc = lambda w: w["f"].getbbox("gp", anchor="ls")[3]; y = pad[1]; q.lines = []; m = max(map(wide, lines)); e = size * s.edge
        for L in lines:
            up_, dn = max(map(asc, L)), max(map(dsc, L)); x = pad[0] + (m - wide(L)) / 2; y0 = y; y += up_ + e
            for n, w in enumerate(L): x += w["sp"] if n else 0; w["x"], w["y"] = x, y; w["seen"] = [x, y - asc(w), x + w["w"], y + dsc(w)]; x += w["w"]
            y += dn + e; q.lines.append([pad[0] + (m - wide(L)) / 2, y0, x, y]); y += size * (.34 if s.kind in ("tape", "marker") else .06 if s.kind == "pop" else .1)
        y -= size * (.34 if s.kind in ("tape", "marker") else .06 if s.kind == "pop" else .1); q.W, q.size, q.w, q.h = words, size, m + 2 * pad[0], y + pad[1]; q.turn = 0. if s.kind in ("card", "shade", "none") else r.choice((-1, 1)) * r.uniform(.35, 1.) * (s.L["motion"]["turned"] * (.38 if s.kind != "pop" else .55)) * (1 if q.w < 700 else .6); q.text = " ".join(T[i]["w"] for i in q.ix)
        if q.turn:                                                             # turned a little: the box grows, the words move with it
            t = math.radians(q.turn); c, z = abs(math.cos(t)), abs(math.sin(t)); q.w0, q.h0 = q.w, q.h; q.w, q.h = q.w * c + q.h * z, q.h * c + q.w0 * z
            for w in words: cx, cy = (w["seen"][0] + w["seen"][2]) / 2 - q.w0 / 2, (w["seen"][1] + w["seen"][3]) / 2 - q.h0 / 2; nx, ny = cx * math.cos(t) - cy * math.sin(t) + q.w / 2, cx * math.sin(t) + cy * math.cos(t) + q.h / 2; hw, hh = (w["seen"][2] - w["seen"][0]) / 2, (w["seen"][3] - w["seen"][1]) / 2 + w["w"] * z / 2; w["mid"] = (nx, ny); w["seen"] = [nx - hw, ny - hh, nx + hw, ny + hh]
        else: q.w0, q.h0 = q.w, q.h
        q.x = W / 2 - q.w / 2; s.kept = {k: v for k, v in s.kept.items() if k[0] != q.k}
    def write(s, im, w, col, edge=None):
        d = ImageDraw.Draw(im); d.text((w["x"], w["y"]), w["t"], font=w["f"], fill=(*col, 255), anchor="ls", stroke_width=int(round(edge or 0)), stroke_fill=(*s.C["edge"], 255) if edge else None)
    def turned(s, q, a):
        if not q.turn: return a
        w, h = int(math.ceil(q.w)), int(math.ceil(q.h)); M = cv2.getRotationMatrix2D((q.w0 / 2, q.h0 / 2), -q.turn, 1); M[:, 2] += (w / 2 - q.w0 / 2, h / 2 - q.h0 / 2); p = a.astype(np.float32); p[..., :3] *= p[..., 3:] / 255; p = cv2.warpAffine(p, M, (w, h), flags=cv2.INTER_CUBIC); p = np.clip(p, 0, 255); p[..., :3] = np.minimum(255, p[..., :3] * 255 / np.maximum(p[..., 3:], 1)); return p.astype(np.uint8)
    def once(s, q, key, make):
        """a picture that is made once; pictures of groups that are over are thrown away -> (1 - alpha, colour x alpha), ready to be laid on a frame"""
        k = (q.k, *key)
        if k not in s.kept:
            if len(s.kept) > 40: s.kept = {a: b for a, b in s.kept.items() if a[0] == q.k}
            a = make().astype(np.float32); al = a[..., 3:] / 255.; s.kept[k] = (cv2.merge([1 - al] * 3), a[..., 2::-1] * al)
        return s.kept[k]
    def stick(s, img, piece, x, y, k=1.):
        """lays a ready picture on the frame"""
        inv, col = piece; h, w = inv.shape[:2]; x, y = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if x1 <= x0 or y1 <= y0 or k <= .01: return
        c = np.s_[y0 - y:y1 - y, x0 - x:x1 - x]; i, a = inv[c], col[c]; r = img[y0:y1, x0:x1]
        if k < 1: i, a = 1 - (1 - i) * k, a * k
        r[:] = cv2.add(cv2.multiply(r, i, dtype=cv2.CV_32F), a, dtype=cv2.CV_8U)
    def fly(s, img, a, cx, cy, scale, turn, k):
        """a word that moves: scaled and turned with its middle at cx, cy (a: BGRA, colour x alpha)"""
        h, w = a.shape[:2]; t = math.radians(turn); nw, nh = int((w * abs(math.cos(t)) + h * abs(math.sin(t))) * scale) + 4, int((h * abs(math.cos(t)) + w * abs(math.sin(t))) * scale) + 4; M = cv2.getRotationMatrix2D((w / 2, h / 2), -turn, scale); x, y = cx - nw / 2, cy - nh / 2; M[:, 2] += (nw / 2 - w / 2 + x - int(x), nh / 2 - h / 2 + y - int(y)); p = cv2.warpAffine(a, M, (nw, nh), flags=cv2.INTER_LINEAR if scale > .6 else cv2.INTER_AREA); B = cv2.split(p); s.stick(img, (1 - cv2.merge([B[3]] * 3).astype(np.float32) / 255, cv2.merge(B[:3]).astype(np.float32)), int(x), int(y), k)
    # ----- how dark must the ground be here? measured on the frame itself -----
    def ground(s, img, q, f, want):
        """how much of the dark ground (0-1) is needed so that the text can be read on what is really under it; it only grows while a group is there"""
        if f != q.at + 1 or f % 3 == 0:
            a = img[max(0, int(q.y)):int(q.y + q.h):7, max(0, int(q.x)):int(q.x + q.w):7]; v = grey(float(np.percentile(light(a, True), 93))) if a.size else 128; q.under = max(getattr(q, "under", 0), v); t = float(light(s.C["text"])); need = next((k for k in ((0., *np.arange(.3, .96, .05)) if s.kind == "shade" else np.arange(.3, .96, .05)) if ratio(t, float(light(mixed((v, v, v), s.C["edge"], k)))) >= want), .95); q.need = max(getattr(q, "need", 0), need)
        q.level = q.need if f != q.at + 1 else min(q.need, q.level + .1); q.at = f; return math.ceil(q.level * 20 - .01) / 20
    # ----- one frame -----
    def draw(s, img, f):
        for q in s.G:
            if q.f0 <= f < q.f1: getattr(s, "draw_" + {"marker": "tape", "none": "pop"}.get(s.kind, s.kind))(img, q, f)
        return img
    def said(s, q, f): return sum(s.show.at(w["i"]) <= f for w in q.W)
    def draw_card(s, img, q, f):
        if s.o.get("solid"): g = 1.; q.under = 0.                                # the box is always whole: nothing shines through
        else: g = s.ground(img, q, f, 9.)
        v = min(255, int(q.under / 16 + 1) * 16); n = s.said(q, f) if s.o["unspoken"] != "full" else len(q.W); hide = s.o["unspoken"] == "none"
        def make():
            z = 2; c = Image.new("L", (int(q.w * z), int(q.h * z)), 0); ImageDraw.Draw(c).rounded_rectangle([0, 0, q.w * z - 1, q.h * z - 1], s.L["surface"]["corner"] * z * .8, fill=int(255 * g)); a = np.zeros((int(q.h), int(q.w), 4), np.uint8); a[..., :3] = s.C["edge"]; a[..., 3] = np.array(c.resize((int(q.w), int(q.h)), Image.LANCZOS)); im = Image.fromarray(a); ImageDraw.Draw(im).rounded_rectangle([0, 0, int(q.w) - 1, int(q.h) - 1], s.L["surface"]["corner"] * .8, outline=(*mixed(s.C["edge"], s.C["text"], .3), 210), width=2); under = float(light(mixed((v, v, v), s.C["edge"], g)))
            for k, w in enumerate(q.W):
                if k >= n and hide: continue
                s.write(im, w, (readable(s.C["accent"], under, 5.2, s.C["text"]) if w["stress"] and s.o["stress"] == "colour" else s.C["text"]) if k < n else readable(mixed(s.C["text"], s.C["edge"], .42), under, 5., s.C["text"]))
            return np.array(im)
        k = min(1., (f - q.f0 + 1) / 4) if q.f0 else 1.; k = min(k, (q.f1 - f) / 4) if not q.next else k; s.stick(img, s.once(q, ("card", g, n, v), make), q.x, q.y + 10 * (1 - ease(k)), ease(k))
    def draw_shade(s, img, q, f):
        g = s.ground(img, q, f, 7.5); m = 130                                   # the shade reaches further than the words and has no edge
        def make():
            w, h = int(q.w + 2 * m), int(q.h + 2 * m); c = np.zeros((h // 4, w // 4), np.float32); cv2.rectangle(c, (m // 4 - 11, m // 4 - 7), (w // 4 - m // 4 + 11, h // 4 - m // 4 + 7), 1., -1); c = cv2.resize(cv2.GaussianBlur(c, (0, 0), 7), (w, h), interpolation=cv2.INTER_CUBIC); a = np.zeros((h, w, 4), np.uint8); a[..., :3] = s.C["edge"]; a[..., 3] = np.clip(c * 255 * min(1, g * 1.04), 0, 255); im = Image.fromarray(a)
            for t in q.W: s.write(im, {**t, "x": t["x"] + m, "y": t["y"] + m}, mixed(s.C["text"], s.C["accent"], .6) if t["stress"] and s.o["stress"] != "underline" else s.C["text"])
            return np.array(im)
        n = q.f1 - q.f0; k = ease((f - q.f0 + 1) / min(9, max(2, n * .3)), "sine") if q.f0 else 1.; k = min(k, ease((q.f1 - f) / min(6 if q.next else 10, max(2, n * .25)), "sine")); s.stick(img, s.once(q, ("shade", g), make), q.x - m, q.y - m, k)
        if s.o["stress"] == "underline":                                        # one line of a pen under the stressed word, drawn while it is said; it stays with the words
            for j, w in enumerate(q.W):
                if w["stress"] and f >= s.show.at(w["i"]):
                    u = clamp((f - s.show.at(w["i"]) + 1) / 9); y = w["y"] + q.size * .2; p = np.zeros((int(q.size), int(w["w"]) + 60, 4), np.uint8); p[..., :3] = s.C["accent"]; stroke(p, hand([(30, q.size * .42), (30 + w["w"] * .55, q.size * .3), (30 + w["w"] + 8, q.size * .36)], s.L, q.k * 5 + j, 0, wobble=2.5), s.C["accent"], max(5, q.size * .1), u, s.L, q.k); paste(img, p, q.x + w["x"] - 30, q.y + y - q.size * .1, k)
    def strip(s, q, b, n):
        """a torn piece of tape, or one broad stroke of a marker, under a line -> mask 0-1, colour"""
        r = np.random.default_rng(q.k * 31 + n * 7 + 1); w, h = int(q.w0), int(q.h0); x0, y0, x1, y1 = b[0] - 28, b[1] - 6, b[2] + 28, b[3] + 6; m = np.zeros((h, w), np.uint8); t = s.L["surface"]["torn"] or 5; dx = r.uniform(-6, 6, 2) if len(q.lines) > 1 else (0, 0); x0, x1 = max(1, x0 + dx[0]), min(w - 2, x1 + dx[1]); y0, y1 = max(1, y0), min(h - 2, y1)
        if s.kind == "marker":
            for k in range(4): y = y0 + (y1 - y0) * (k + .5) / 4; P = hand([(x0 + r.uniform(0, 22), y + r.uniform(-3, 3)), (x1 - r.uniform(0, 22), y + r.uniform(-3, 3))], s.L, q.k + k, wobble=2); cv2.polylines(m, [np.round(P * 8).astype(np.int32)], False, 255, int((y1 - y0) / 4 * 1.45), cv2.LINE_AA, 3)
            return m, np.array(s.C["edge"], np.float32)
        k = max(4, int((y1 - y0) / 7)); L = [(x0 + abs(r.normal(0, t)), y) for y in np.linspace(y1, y0, k)]; R = [(x1 - abs(r.normal(0, t)), y) for y in np.linspace(y0, y1, k)]; e = max(3, int((x1 - x0) / 90)); top = [(x, y0 + r.uniform(0, 2.2)) for x in np.linspace(x0 + t, x1 - t, e)]; low = [(x, y1 - r.uniform(0, 2.2)) for x in np.linspace(x1 - t, x0 + t, e)]
        cv2.fillPoly(m, [np.round(np.array(L + top + R + low) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3); g = r.normal(0, 255 * (s.L["surface"]["grain"] or .03) * .5, (h, w)).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), 1.6, sigmaY=.5) * 2.2; g += np.interp(np.arange(h), np.linspace(0, h, 9), r.uniform(-7, 5, 9))[:, None]; return m, np.array(s.C["paper"], np.float32) + g[..., None]
    def draw_tape(s, img, q, f):
        T = s.show.words; t = tick(s.L, f - q.f0) + q.f0; boil = int((f - q.f0) / FPS * min(10, s.L["line"]["boil"] or 0)) % 4; line = [(k, clamp((max(t, f if t < s.show.at(w["i"]) else t) - s.show.at(w["i"]) + 3) / clamp((T[w["i"]]["e"] - T[w["i"]]["s"]) * FPS, 6, 12)) if f >= s.show.at(w["i"]) else 0.) for k, w in enumerate(q.W) if w["stress"] and s.o["stress"] == "underline"]; key = tuple((k, round(u * 4)) for k, u in line)
        def base():
            a = np.zeros((int(q.h0), int(q.w0), 4), np.uint8); a[..., :3] = s.C["paper"] if s.kind == "tape" else s.C["edge"]
            for n, b in enumerate(q.lines): m, c = s.strip(q, b, n); on = m > 0; a[..., :3][on] = np.clip(np.broadcast_to(c, a[..., :3].shape)[on], 0, 255); a[..., 3] = np.maximum(a[..., 3], m)
            im = Image.fromarray(a); [s.write(im, w, s.C["ink"] if s.kind == "tape" else readable(s.C["accent"], float(light(s.C["edge"]))) if w["stress"] and s.o["stress"] == "colour" else s.C["text"]) for w in q.W]; return np.array(im)
        def make():
            if not hasattr(q, "bare"): q.bare = base()
            a = q.bare.copy()
            for k, u in key:
                w = q.W[k]
                for p in range(s.L["line"]["passes"] if u else 0): v = clamp(u / 4 * s.L["line"]["passes"] - p); y = w["y"] + q.size * (.17 + .07 * p); P = [(w["x"] - 6, y + 3), (w["x"] + w["w"] * .5, y - 2), (w["x"] + w["w"] + 8, y - 3)]; P = P if p % 2 == 0 else P[::-1]; stroke(a, hand(P, s.L, q.k * 5 + k * 3 + p + boil * 17, 0, wobble=min(3, s.L["line"]["wobble"] * .5)), s.C["second"] if s.kind == "tape" else s.C["accent"], max(4, q.size * .09), v, s.L, q.k + p + boil) if v > 0 else None
            return s.turned(q, a)
        s.stick(img, s.once(q, ("tape", key, boil if any(u for _, u in key) else 0), make), q.x, q.y)
    def draw_pop(s, img, q, f):
        o = s.o; e = max(2, q.size * s.edge) if s.edge else 0; rim = float(light(s.C["edge"])); go = ease((q.f1 - f) / 4, "soft") if not q.next else 1.; m = int(e * 2 + 10); n = s.said(q, f) if o["arrive"] == "word" else len(q.W); lone = s.kind == "none"
        def one(k):
            w = q.W[k]; im = Image.new("RGBA", (int(w["w"] + 2 * m), int(w["f"].size * 1.5 + 2 * m)), (*s.C["edge"], 0)); col = (readable(s.C["accent"], rim, 4.7) if s.guard else s.C["accent"]) if w["stress"] and o["stress"] in ("bigger", "colour") else s.C["text"]; mid = (w["seen"][1] + w["seen"][3]) / 2
            b = w["f"].getbbox("H\u00a3dgp", anchor="ls"); s.write(im, {**w, "x": m, "y": im.size[1] / 2 - (b[1] + b[3]) / 2}, col, e); a = np.array(im)
            if not lone: sh = cv2.GaussianBlur(np.roll(a[..., 3], int(q.size * .07), 0), (0, 0), 3) * .45; al = a[..., 3:] / 255.; a[..., 3] = np.maximum(a[..., 3], sh.astype(np.uint8)); a[..., :3] = (a[..., :3] * al + np.array(s.C["edge"]) * (1 - al)).astype(np.uint8)
            a[..., :3] = (a[..., 2::-1] * (a[..., 3:] / 255.)).astype(np.uint8); return a
        for k in range(n):
            w = q.W[k]; i = f - s.show.at(w["i"]); cx, cy = w.get("mid") or ((w["seen"][0] + w["seen"][2]) / 2, (w["seen"][1] + w["seen"][3]) / 2); cx, cy = q.x + cx, q.y + cy; name = ("word", k)
            if (q.k, *name, "a") not in s.kept: s.kept[(q.k, *name, "a")] = one(k)
            a = s.kept[(q.k, *name, "a")]; moving = i < 13 and o["style"] == "pop"; tilt = q.turn + ((4 if k % 2 else -4) * math.exp(-i / 3.) if moving else 0); z = min(1.12, (.45 + .55 * ease((i + 2) / 14, "bounce") if moving else 1.) * (.6 + .4 * go))
            s.fly(img, a, cx, cy, z, tilt, min(1., (i + 2) / 3 if moving else 1.) * go)
            if w["i"] in (o.get("underline") or []) and (i := f - max(q.f0, min(s.show.at(w["i"]), q.f1 - 24))) >= 0:      # ONE word underlined by hand, drawn while it is said, and seen for 0.8 s (sooner, when the subtitle goes sooner) ("underline": [numbers of words])
                b = [q.x + w["seen"][0], q.y + w["seen"][1], q.x + w["seen"][2], q.y + w["seen"][3]]; lay = blank(int(b[2] - b[0]) + 60, 60); n = len(lay[0]); P = [(22, 32), (n * .45, 27), (n - 22, 22)]; stroke(lay, hand(P, s.L, w["i"], 0, wobble=3), s.C["accent"], max(6, q.size * .12), clamp((tick(s.L, i) + 3) / 9), s.L, w["i"]); paste(img, lay, b[0] - 30, b[3] - 24, go)
