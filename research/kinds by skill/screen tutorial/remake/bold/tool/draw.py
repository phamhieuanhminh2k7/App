from PIL import ImageFilter
INK, WHITE, AMBER, ICE, BLUE, RED, FROST = (21, 23, 43), (255, 255, 255), (255, 184, 56), (150, 218, 255), (11, 92, 255), (232, 38, 60), (168, 222, 255)
SEAM, HALF, Y1, Y2, CARD = 888, 576, 176, 1110, (20, 770, 1060, 1006)            # the picture in two halves: the seam, a half window's height, their tops, the card of the words
def black(size): return _black(int(size))
@functools.lru_cache(64)
def _black(size): return ImageFont.truetype(FF + "seguibl.ttf", size)
ease = lambda u: jerk(min(1, max(0, u)))
@functools.lru_cache(400)
def rmask(w, h, r):
    k = 4; m = Image.new("L", (w * k, h * k)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * k - 1, h * k - 1), r * k, fill=255); return m.resize((w, h), Image.Resampling.BOX)
@functools.lru_cache(200)
def omask(w, h, r, b):
    m = rmask(w, h, r).copy(); m.paste(0, (b, b), rmask(max(1, w - 2 * b), max(1, h - 2 * b), max(1, r - b))); return m
def fade(m, a): return m if a >= 1 else m.point(lambda v: int(v * a))
def rr(im, box, r, fill, a=1.0, line=0):
    x, y, x2, y2 = (round(v) for v in box); w, h = x2 - x, y2 - y
    if w > 2 and h > 2 and a > 0: im.paste(fill, (x, y), fade(omask(w, h, r, line) if line else rmask(w, h, r), a))
@functools.lru_cache(60)
def dashes(w, h, r):
    """a dashed outline of a box"""
    k = 3; m = Image.new("L", (w * k, h * k)); d = ImageDraw.Draw(m); d.rounded_rectangle((k, k, w * k - k, h * k - k), r * k, outline=255, width=5 * k); on, off = 20 * k, 13 * k
    for x in range(on, w * k, on + off): d.rectangle((x, 0, x + off, 6 * k), fill=0); d.rectangle((x, h * k - 7 * k, x + off, h * k), fill=0)
    for y in range(on, h * k, on + off): d.rectangle((0, y, 6 * k, y + off), fill=0); d.rectangle((w * k - 7 * k, y, w * k, y + off), fill=0)
    return m.resize((w, h), Image.Resampling.BOX)
def tint(im, box, c, a):
    box = tuple(round(v) for v in box); box = (max(0, box[0]), max(0, box[1]), min(im.width, box[2]), min(im.height, box[3]))
    if box[2] <= box[0] or box[3] <= box[1] or a <= 0: return
    p = im.crop(box); im.paste(Image.blend(p, ImageChops.multiply(p, Image.new("RGB", p.size, c)), min(1, a)), box)
def shadow(im, box, r, a=70, blur=22, dy=14):
    lay = Image.new("L", im.size); ImageDraw.Draw(lay).rounded_rectangle((box[0], box[1] + dy, box[2], box[3] + dy), r, fill=a); im.paste(INK, (0, 0), lay.filter(ImageFilter.GaussianBlur(blur)))
def chip(im, x, y, text, on=1.0, solid=True, size=46, ink=INK, paper=WHITE, flake=False):
    """a rounded word; -> its right edge"""
    f = black(size); h = round(size * 1.55); w = round(f.getlength(text)) + 44 + (56 if flake else 0); d = ImageDraw.Draw(im)
    if solid: rr(im, (x, y, x + w, y + h), h // 2, ink, on)
    else: rr(im, (x, y, x + w, y + h), h // 2, ink, on, 5)
    lay = Image.new("L", (w, h)); dl = ImageDraw.Draw(lay); dl.text((w - 22, h / 2 - 2), text, font=f, fill=int(255 * on), anchor="rm")
    if flake:
        cx, cy = 48, h / 2
        for q in range(6): t = q * math.pi / 3; ex, ey = cx + 22 * math.cos(t), cy + 22 * math.sin(t); dl.line((cx, cy, ex, ey), fill=255, width=6); [dl.line((cx + 13 * math.cos(t), cy + 13 * math.sin(t), cx + 21 * math.cos(t + z), cy + 21 * math.sin(t + z)), fill=255, width=5) for z in (.5, -.5)]
    im.paste(paper if solid else ink, (x, y), lay); return x + w
class Draw:
    def __init__(self, P):
        self.P = P; self.hh = P.hh; self.z = WIN / P.SW; self.arrow, self.ak = arrow(None); box = (X0, TOP, X0 + WIN, TOP + self.hh); self.ground = []
        for c in (AMBER, ICE): b = Image.new("RGB", (W, H), c); shadow(b, box, 34); self.ground.append(b)
        b = Image.new("RGB", (W, H), AMBER); b.paste(ICE, (0, SEAM, W, H)); shadow(b, (X0, Y1, X0 + WIN, Y1 + HALF), 30); shadow(b, (X0, Y2, X0 + WIN, Y2 + HALF), 30); self.two = b
        L = P.log; self.nf, self.nu = L[5]["up"], L[10]["up"]             # the press on Freeze panes, on Unfreeze panes: the pictures in which the page changes
    @functools.lru_cache(8)
    def pic(self, f): return Image.open(os.path.join(self.P.d, f)).convert("RGB")
    def wf(self, n, word, nth=1):
        """the picture (counted in the filming) in which this word of step n (from 0) is said"""
        for w in self.P.T[n + 1]["words"]:
            if re.sub(r"[^\w']", "", w["w"]).lower() == word:
                nth -= 1
                if not nth: return self.P.log[n]["from"] + w["s"] * FPS
        raise Wrong(f"step {n + 1} has no word {word}")
    def state(self, i):
        """what is drawn over the page in picture i of the filming"""
        P = self.P; n = next((k for k, e in enumerate(P.log) if i < e["end"]), len(P.log) - 1); e = P.log[n]; s = dict(n=n, q=0, bc=0, br=0, head=0, col=0, lh=0, lv=0, paid=0, open=0, whose=0, ptr=True); up = lambda m, w, k=10: ease((i - self.wf(m, w)) / k + .15)
        if n == 0: s["q"] = up(0, "number"); s["paid"] = up(0, "paid", 6); s["open"] = up(0, "open", 6)
        if n in (1, 2): s["q"] = s["paid"] = s["open"] = 1
        if n == 1: s["whose"] = up(1, "whose", 6)
        if n == 2: s["whose"] = 1
        if n == 3: s["lh"] = up(3, "headers", 14); s["lv"] = up(3, "names", 14)
        if n in (4, 5) and i < self.nf: s["lh"] = s["lv"] = 1; s["pale"] = 1 - ease((i - P.log[4]["from"]) / 14)
        if n == 6: s["head"] = up(6, "above", 14); s["col"] = up(6, "left", 16)
        if n in (7, 8, 9) or n == 10 and i < self.nu: s["head"] = s["col"] = 1
        if n == 7: s["bc"] = up(7, "headers", 12)
        if n in (8, 9): s["bc"] = 1 if n == 8 else ease((e["act"] - i) / 8)
        if n in (8, 9): s["br"] = up(8, "names", 12) if n == 8 else s["bc"]
        return s
    # ---------- the page with what is drawn over it ----------
    def window(self, i, s):
        P, D, z = self.P, self.P.D, self.z; src = self.pic(D["frames"][i]); src = src if src.size == (WIN, self.hh) else src.resize((WIN, self.hh), Image.Resampling.LANCZOS); im = src.copy(); r = D["probes"][i]; e = P.log[s["n"]]
        q = lambda b: [b[0] * z, b[1] * z, (b[0] + b[2]) * z, (b[1] + b[3]) * z]; gy = r["g"][1] * z; rh = r["h"][0][3] * z; nx1, nx2 = 36 * z, 148 * z; d = ImageDraw.Draw(im); sl, st = r["s"]
        # frozen: the headers and the names in ice, with a shadow under them
        if s["head"] > 0:
            tint(im, (0, gy, WIN * s["head"], gy + rh), FROST, 1)
            if st > 2: [tint(im, (0, gy + rh + k * 3, WIN, gy + rh + k * 3 + 3), (150, 160, 185), .5 * (1 - k / 7)) for k in range(7)]
        if s["col"] > 0:
            tint(im, (0, gy + rh, nx2, gy + rh + (self.hh - gy - rh) * s["col"]), FROST, 1)
            if sl > 2: [tint(im, (nx2 + k * 3, gy + rh, nx2 + k * 3 + 3, self.hh), (150, 160, 185), .5 * (1 - k / 7)) for k in range(7)]
        # the two lines from the corner of the chosen cell
        if s["lh"] > 0 or s["lv"] > 0:
            c = q(r["sel"])
            if s["lh"] > 0: x1, x2 = c[0] - c[0] * s["lh"], c[0] + (WIN - c[0]) * s["lh"]; tint(im, (x1, gy, x2, c[1]), FROST, .75 * s.get("pale", 1)); d.rectangle((x1, c[1] - 6, x2, c[1] + 4), fill=BLUE)
            if s["lv"] > 0: y1, y2 = c[1] - (c[1] - gy) * s["lv"], c[1] + (self.hh - c[1]) * s["lv"]; tint(im, (0, max(y1, gy + rh), c[0], y2), FROST, .75 * s.get("pale", 1)); d.rectangle((c[0] - 7, y1, c[0] + 3, y2), fill=BLUE)
        # lost: ghosts where the names and the headers were
        gh = 0 if r["top"] else ease((st - 8) / 70); gn = 0 if r["top"] else ease((sl - 14) / 80); num = q(r["paid"])
        if gn > 0:
            x1, x2 = 8, int(nx2) - 6; y1 = gy + 5; lay = im.crop((0, int(y1), x2, self.hh)); lay = Image.blend(lay, Image.new("RGB", lay.size, WHITE), gn); im.paste(lay, (0, int(y1))); im.paste(RED, (x1, int(y1)), fade(dashes(x2 - x1, self.hh - int(y1) - 8, 16), gn)); y = (num[1] + num[3]) / 2
            for k in range(-9, 10):
                yy = y + k * rh
                if k and y1 + 20 < yy < self.hh - 30: d.text(((x1 + x2) / 2, yy), "?", font=black(44), fill=tuple(int(255 + (c - 255) * .55 * gn) for c in RED), anchor="mm")
            if s["whose"] > 0: rr(im, (x1 + 6, num[1] - 4, x2 - 4, num[3] + 4), 18, RED, gn); d.text(((x1 + x2) / 2, y - 3), "Whose?", font=black(56), fill=WHITE, anchor="mm") if gn > .5 else None
            else: d.text(((x1 + x2) / 2, y), "?", font=black(44), fill=tuple(int(255 + (c - 255) * .55 * gn) for c in RED), anchor="mm")
        if gh > 0:
            for k, b in enumerate(r["h"]):
                x1, x2 = b[0] * z + 4, (b[0] + b[2]) * z - 4
                if k == 0 or x2 < 40 or x1 > WIN - 20 or gn > 0 and k < 4: continue
                x1, x2 = int(x1), int(x2); y1, y2 = int(gy) + 4, int(gy + rh) - 2; big = {4: s["paid"], 5: s["open"]}.get(k, 0); a = gh
                lay = im.crop((x1, y1, x2, y2)); im.paste(Image.blend(lay, Image.new("RGB", lay.size, WHITE), a), (x1, y1))
                if big > .5: g = 3; rr(im, (x1 - g, y1 - g, x2 + g, y2 + g), 16, RED, gh); d.text(((x1 + x2) / 2, (y1 + y2) / 2 - 3), {4: "Paid?", 5: "Open?"}[k], font=black(50), fill=WHITE, anchor="mm") if gh > .5 else None
                else: im.paste(RED, (x1, y1), fade(dashes(x2 - x1, y2 - y1, 14), gh)); d.text(((x1 + x2) / 2, (y1 + y2) / 2 - 2), "?", font=black(48), fill=tuple(int(255 + (c - 255) * gh) for c in RED), anchor="mm")
        if s["q"] > 0 and gh > 0: a = s["q"] * gh; g = 6 + (1 - s["q"]) * 30; rr(im, (num[0] - g, num[1] - g, num[2] + g, num[3] + g), 20, RED, a, 9)
        # found: from the header down, from the name across, to the number
        if s["bc"] > 0:
            b = q(r["h"][4]); y2 = b[3] + (num[1] - b[3]) * s["bc"]; tint(im, (b[0], b[3], b[2], y2), (120, 185, 255), 1); rr(im, (b[0] - 6, gy + 1, b[2] + 6, gy + rh - 1), 14, BLUE, min(1, s["bc"] * 2)); d.text((b[2] - 9 * z, gy + rh / 2 - 2), "Paid", font=black(44), fill=WHITE, anchor="rm") if s["bc"] > .3 else None
        if s["br"] > 0:
            b = q(r["name"]); x2 = b[2] + (num[0] - b[2]) * s["br"]; tint(im, (b[2], b[1], x2, b[3]), (120, 185, 255), 1); rr(im, (b[0] - 10, b[1] - 3, b[2] - 2, b[3] + 1), 14, BLUE, min(1, s["br"] * 2)); d.text((b[0] + 3 * z, (b[1] + b[3]) / 2 - 3), "Harbor Fish", font=black(38), fill=WHITE, anchor="lm") if s["br"] > .3 else None
        if s["bc"] > .6: a = (s["bc"] - .6) / .4; rr(im, (num[0] - 6, num[1] - 6, num[2] + 6, num[3] + 6), 20, BLUE, a, 9)
        if r["menu"]: b = [round(v) for v in q(r["menu"])]; im.paste(src.crop(b), b[:2], rmask(b[2] - b[0], b[3] - b[1], 26))
        # the thing to press grows before the press
        if e.get("target") and e["do"] == "click" and i < e["up"] and s["ptr"]:
            t = q([e["target"][k] for k in "xywh"]); on = ease((i - max(e["from"], e["act"] - 42)) / 12); down = i >= e["act"]; k = 1 + (.05 if down else .16) * on; b = [round(v) for v in t]; w, h = b[2] - b[0], b[3] - b[1]; w2, h2 = round(w * k), round(h * k); x, y = max(6, min(WIN - w2 - 6, b[0] - (w2 - w) // 2)), max(6, b[1] - (h2 - h) // 2)
            if on > .02:
                p = src.crop(b).resize((w2, h2), Image.Resampling.BICUBIC); tint(im, (x - 6, y + 8, x + w2 + 6, y + h2 + 18), (120, 124, 145), .5 * on); im.paste(p, (x, y), rmask(w2, h2, 16)); rr(im, (x - 6, y - 6, x + w2 + 6, y + h2 + 6), 20, INK, on, 9)
        if s["ptr"]:
            x, y = (v * z for v in D["ptr"][i]); act = e.get("act", -99) if e["do"] == "click" else -99; down = act <= i < act + 6
            if act <= i < act + 16: u = (i - act) / 16; R = int(26 + 120 * (1 - (1 - u) ** 3)); rr(im, (x - R, y - R, x + R, y + R), R, INK, 1 - u * u, 12)
            k = .15 * (.84 if down else 1); w, h = int(self.arrow.width * k) + 3, int(self.arrow.height * k) + 3; tip = 3 * 8 * 1.9; ax, ay = x - tip * k, y - tip * k; fx, fy = ax - math.floor(ax), ay - math.floor(ay); a = self.arrow.reduce(4).transform((w, h), Image.Transform.AFFINE, (1 / k / 4, 0, -fx / k / 4, 0, 1 / k / 4, -fy / k / 4), Image.Resampling.BICUBIC); im.paste(a, (math.floor(ax), math.floor(ay)), a)
        return im, (gy, rh, nx2)
    def clamps(self, im, y, s, geo, high):
        """what is frozen is held from outside the window"""
        gy, rh, nx = geo
        if s["head"] > 0: a = s["head"]; rr(im, (X0 - 14, y + gy - 3, X0 + (WIN + 14) * a, y + gy + rh + 3), 14, BLUE)
        if s["col"] >= .9: rr(im, (X0 + 4, y + high - 60, X0 + nx, y + high + 14), 14, BLUE)
    # ---------- the words ----------
    @functools.lru_cache(16)
    def words(self, k, said, wide, high, top, ink, paper):
        C = self.P.cap[k]["words"]; lay = Image.new("RGBA", (wide, high), ink + (0,)); d = ImageDraw.Draw(lay); size = top; ws = [w["w"] for w in C]
        while len(wrap(ws, black(size), wide - 90)) > 2 or size * 2.4 > high: size -= 2
        f = black(size); L = wrap(ws, f, wide - 90); i = 0; y = high / 2 - (len(L) - 1) * size * 1.2 / 2
        for l in L:
            x = wide / 2 - f.getlength(" ".join(l)) / 2; n = 0
            while n < len(l):
                m = n
                if C[i + n]["name"]:
                    while m + 1 < len(l) and C[i + m + 1]["name"]: m += 1
                txt = " ".join(l[n:m + 1]); a = 255 if i + n < said else 70
                if C[i + n]["name"]: core = txt.rstrip(",.:"); w = f.getlength(core); p = Image.new("RGBA", lay.size, ink + (0,)); ImageDraw.Draw(p).rounded_rectangle((x - 12, y - size * .56, x + w + 12, y + size * .58), 20, fill=ink + (a,)); lay = Image.alpha_composite(lay, p); d = ImageDraw.Draw(lay); d.text((x, y), core, font=f, fill=paper + (255 if a == 255 else 200,), anchor="lm"); d.text((x + w + 14, y), txt[len(core):], font=f, fill=ink + (a,), anchor="lm")
                else: d.text((x, y), txt, font=f, fill=ink + (a,), anchor="lm")
                x += f.getlength(txt + " "); n = m + 1
            i += len(l); y += size * 1.2
        return lay
    def caption(self, f, lo=0, hi=1e9):
        P = self.P; t = f / FPS; k = bisect.bisect_right([c["s"] - .1 for c in P.cap], t) - 1; k = max(k, 0)
        return (k, sum(w["s"] - .06 <= t for w in P.cap[k]["words"])) if t < (P.cap[k + 1]["s"] if k + 1 < len(P.cap) else P.cap[k]["e"] + 9) + (9 if k == len(P.cap) - 1 else 0) else None
    # ---------- the two layouts ----------
    def halves(self, i1, s1, i2, s2, cap, last=False):
        im = self.two.copy(); a, g1 = self.window(i1, s1); b, g2 = self.window(i2, s2); m = rmask(WIN, HALF, 30); gy = round(g1[0]); self.clamps(im, Y2 - gy, s2, g2, gy + HALF)
        im.paste(a.crop((0, gy, WIN, gy + HALF)), (X0, Y1), m); im.paste(b.crop((0, gy, WIN, gy + HALF)), (X0, Y2), m)
        x = chip(im, X0, Y1 - 88, "Not frozen"); x2 = chip(im, X0, Y2 - 88, "Frozen", flake=True, ink=BLUE)
        if last: chip(im, x + 16, Y1 - 88, "View > Unfreeze panes", solid=False); chip(im, x2 + 16, Y2 - 88, "View > Freeze panes", solid=False)
        return im
    def card(self, im, cap, dy=0):
        x, y, x2, y2 = CARD; rr(im, (x, y + dy, x2, y2 + dy), 40, INK)
        if cap: l = self.words(*cap, x2 - x, y2 - y - 6, 84, WHITE, INK); im.paste(l, (x, y + dy), l)
    def normal(self, f, i):
        P = self.P; s = self.state(i); n = s["n"]; w, geo = self.window(i, s); a, b, u, at = 0, 0, 1, None
        if i >= self.nf: a = 0; b = 1; u = 1 - (1 - min(1, (i - self.nf + 1) / 20)) ** 2.2; at = P.D["ptr"][self.nf]
        if i >= self.nu: a = 1; b = 0; u = 1 - (1 - min(1, (i - self.nu + 1) / 20)) ** 2.2; at = P.D["ptr"][self.nu]
        im = self.ground[b].copy()
        if u < 1: R = int(2050 * u); x, y = X0 + at[0] * self.z, TOP + at[1] * self.z; m = Image.new("L", (W, H), 255); ImageDraw.Draw(m).ellipse((x - R, y - R, x + R, y + R), fill=0); im.paste(self.ground[a], (0, 0), m)
        self.clamps(im, TOP, s, geo, self.hh); im.paste(w, (X0, TOP), rmask(WIN, self.hh, 34))
        # the row at the top: the state, or the presses one after the other
        rec = [(3, "1 Cell"), (4, "2 View"), (5, "3 Freeze panes")] if n in (3, 4, 5, 6) else [(9, "1 View"), (10, "2 Unfreeze panes")] if n in (9, 10) else None
        if rec:
            wide = sum(black(46).getlength(t) + 44 for _, t in rec) + 16 * (len(rec) - 1); x = round(W / 2 - wide / 2)
            for k, t in rec: done = i >= P.log[k].get("act", 1e9); x = chip(im, x, 82, t, 1 if done or n == k else .35, solid=done, ink=BLUE if done and k in (5,) else INK) + 16
        else:
            fz = P.D["probes"][i]["top"]; t = "Frozen" if fz else "Not frozen"; wide = black(46).getlength(t) + 44 + (56 if fz else 0); chip(im, round(W / 2 - wide / 2), 82, t, flake=fz, ink=BLUE if fz else INK)
        c = self.caption(f)
        if c: l = self.words(*c, W, 262, 96, INK, WHITE); im.paste(l, (0, 168), l)
        return im
    def opening(self, f):
        """both lists scroll at the same time: the trouble above, the cure below"""
        P = self.P; L = P.log; T_ = {re.sub(r"[^\w']", "", w["w"]).lower(): w["s"] * FPS for w in P.T[0]["words"]}; k = f + 14; n1 = L[0]["done"] - L[0]["act"]; go = max(n1 - 14 + 6, T_["names"] - 14); base = dict(q=0, bc=0, br=0, head=0, col=0, lh=0, lv=0, paid=0, open=0, whose=0, ptr=False)
        if f < go: i1, i2 = L[0]["act"] + min(k, n1), L[7]["act"] + min(k, n1)
        else: j = min(f - go, L[1]["done"] - L[1]["act"]); i1, i2 = L[1]["act"] + j, L[8]["act"] + j
        i1, i2 = int(i1), int(i2); on = ease((f - n1 + 12) / 10); hd = ease((f - T_["headers"]) / 12 + .1); nm = ease((f - go - 22) / 10)
        return self.halves(i1, {**base, "n": 0, "q": on, "whose": nm}, i2, {**base, "n": 7, "head": 1, "col": 1, "bc": min(on, hd), "br": nm}, None)
    def frame(self, f):
        P = self.P; f = int(f); end = len(P.D["frames"]) - 1; L = P.log
        if f < P.pre: im = self.opening(f); self.card(im, self.caption(f)); return im
        i = min(f - P.pre, end); open_ = 16; c0 = L[11]["from"] + 3
        if i < open_ or i >= c0:
            if i < open_: u = ease((i + 1) / open_); h = self.opening(P.pre - 1); cap = self.caption(P.pre - 1) if u < .12 else None
            else: u = 1 - ease((i - c0 + 1) / open_); lastb = L[8]["end"] - 1; h = self.halves(L[10]["end"] - 1, {**self.state(L[10]["end"] - 1), "q": 1, "whose": 1, "paid": 0, "ptr": False}, lastb, {**self.state(lastb), "ptr": False}, None, True); cap = self.caption(f) if u < .5 else None
            if u <= 0: self.card(h, cap); return h
            im = self.normal(f, i); a, b = round(u * SEAM), round(u * (H - SEAM)); im.paste(h.crop((0, 0, W, SEAM)), (0, -a)); im.paste(h.crop((0, SEAM, W, H)), (0, SEAM + b)); self.card(im, cap, b); return im
        return self.normal(f, i)
