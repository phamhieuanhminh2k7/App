# Draws one moment of a project: Drawer(project file).frame(t) -> the whole picture at second t.
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")                  # else numpy reserves a gigabyte of memory it never uses here
import os, sys, re, math, bisect
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "tools")]
import check
from check import BETWEEN, NUMBER, norm
from media import Media, font
import cutout

EPS = 1e-6
def clamp(u): return min(1.0, max(0.0, u))
def smooth(u): u = clamp(u); return u * u * (3 - 2 * u)
def pop(u): u = clamp(u); c = 1.9; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
def ease_in(u): return clamp(u) ** 3
def ease_out(u): return 1 - (1 - clamp(u)) ** 3
def back(u): u = clamp(u); return 2.70158 * u ** 3 - 1.70158 * u * u
def bounce(u):
    u = clamp(u)
    for edge, at, top in ((1 / 2.75, 0, 0), (2 / 2.75, 1.5 / 2.75, 0.75), (2.5 / 2.75, 2.25 / 2.75, 0.9375), (1.0, 2.625 / 2.75, 0.984375)):
        if u < edge or edge == 1.0: return 7.5625 * (u - at) ** 2 + top
def elastic(u): u = clamp(u); return u if u in (0, 1) else 2 ** (-10 * u) * math.sin((u * 10 - 0.75) * 2 * math.pi / 3) + 1
EASE = {"straight": clamp, "smooth": smooth, "pop": pop, "in": ease_in, "out": ease_out, "back": back, "bounce": bounce, "elastic": elastic}
SIDE = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}       # where the new shot comes from
LOOKS = {"warm": {"saturation": 1.15, "color": (255, 170, 90), "strength": 0.12}, "cold": {"saturation": 0.9, "color": (80, 140, 255), "strength": 0.12},
         "vintage": {"contrast": 0.85, "saturation": 0.7, "brightness": 1.04, "color": (255, 210, 150), "strength": 0.18}, "punchy": {"contrast": 1.25, "saturation": 1.35}, "noir": {"saturation": 0, "contrast": 1.35, "brightness": 0.95}}
def ramped(keys, u):
    """how far through its footage a ramped shot is at share u of its time: the speed goes straight from step to step"""
    def area(x):
        out = 0.0
        for (p, a), (q, b) in zip(keys, keys[1:]):
            if x <= p: break
            r = min(x, q); out += (a + a + (b - a) * (r - p) / (q - p)) / 2 * (r - p)
        return out + keys[-1][1] * max(0.0, x - keys[-1][0])
    return area(clamp(u)) / area(1.0)
def smear(im, dx, dy, n=8):
    """a picture smeared along dx, dy: copies laid one over the other, each lighter (as the preview does)"""
    if abs(dx) < 1 and abs(dy) < 1: return im
    a = np.asarray(im).astype(np.float32); out = a.copy(); H, W = a.shape[:2]
    for j in range(n):
        f = j / (n - 1) - 0.5; ox, oy = int(dx * f), int(dy * f); w = 1 / (j + 1)
        if abs(ox) >= W or abs(oy) >= H: continue
        to = out[max(0, oy):H + min(0, oy), max(0, ox):W + min(0, ox)]; to *= 1 - w; to += a[max(0, -oy):H - max(0, oy), max(0, -ox):W - max(0, ox)] * w
    return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), im.mode)
def zoomblur(im, k, n=8):
    """a picture smeared outwards from its middle: copies up to k larger, laid one over the other, each lighter (as the preview does)"""
    if k < 0.003: return im
    W, H = im.size; out = np.asarray(im).astype(np.float32)
    for j in range(1, n):
        g = 1 + k * j / (n - 1); w, h = W / g, H / g; a = 1 / (j + 1)
        out = out * (1 - a) + np.asarray(im.resize((W, H), Image.BILINEAR, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))).astype(np.float32) * a
    return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), im.mode)
def turned(im, deg):
    """a picture turned around its upright middle line like a card, with a little perspective -> picture (as wide, a little taller), how much taller on each side"""
    g = math.radians(deg); c = math.cos(g); p = 0.18 * math.sin(g); w, h = im.size; n = 24
    if c < 0: im = ImageOps.mirror(im)
    H = int(h * (1 + abs(p))) + 1; out = blank((w, H)); c = abs(c)
    for j in range(n):
        s0, s1 = j * w // n, (j + 1) * w // n
        if s1 <= s0: continue
        x0, x1 = int(w / 2 + (s0 - w / 2) * c), int(w / 2 + (s1 - w / 2) * c); hh = int(h * (1 - 2 * p * ((s0 + s1) / 2 / w - 0.5)))
        if x1 <= x0 or hh < 1: continue
        out.paste(im.crop((s0, 0, s1, h)).resize((x1 - x0, hh), Image.BILINEAR), (x0, (H - hh) // 2))
    return out, (H - h) / 2
def grade(im, e):
    """brightness, contrast and saturation as the browser's filters do them, then a tint"""
    g = {**LOOKS.get(e.get("look"), {}), **{k: v for k, v in e.items() if k in ("brightness", "contrast", "saturation", "color", "strength")}}
    a = np.asarray(im).astype(np.float32) / 255; b, k, s = g.get("brightness", 1), g.get("contrast", 1), g.get("saturation", 1)
    if b != 1: a = np.clip(a * b, 0, 1)
    if k != 1: a = np.clip((a - 0.5) * k + 0.5, 0, 1)
    if s != 1:
        m = np.array([[0.213 + 0.787 * s, 0.715 - 0.715 * s, 0.072 - 0.072 * s], [0.213 - 0.213 * s, 0.715 + 0.285 * s, 0.072 - 0.072 * s], [0.213 - 0.213 * s, 0.715 - 0.715 * s, 0.072 + 0.928 * s]], np.float32)
        a = np.clip(a @ m.T, 0, 1)
    if "color" in g: a = a + (np.array(g["color"], np.float32) / 255 - a) * g.get("strength", 0.15)
    return Image.fromarray((a * 255 + 0.5).astype(np.uint8))
def glitch(im, t, k):
    """the colours split sideways and a few slices jump"""
    a = np.asarray(im).copy(); d = int(k * math.sin(t * 47)); a[..., 0] = np.roll(a[..., 0], d, axis=1); a[..., 2] = np.roll(a[..., 2], -d, axis=1); h = a.shape[0]
    for n in range(4):
        y = int((math.sin(t * 29 + n * 2.3) * 0.5 + 0.5) * (h - 40)); hh = 6 + 10 * n
        a[y:y + hh] = np.roll(a[y:y + hh], int(k * 3 * math.sin(t * 71 + n * 1.7)), axis=1)
    return Image.fromarray(a)
def mix(a, b, k): return [mix(x, y, k) for x, y in zip(a, b)] if isinstance(a, (list, tuple)) else a + (b - a) * k
def fade(im, k):
    if k >= 1: return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * max(0, k)))); return im
def soft_shadow(im, blur, dark):
    """a soft black copy of a picture's outline, with room around it. -> picture, its margin"""
    m = int(blur * 2.5); q = max(1, int(blur // 4))
    a = Image.new("L", (im.width + 2 * m, im.height + 2 * m), 0); a.paste(im.getchannel("A").point(lambda v: int(v * dark)), (m, m))
    s = a.resize((max(1, a.width // q), max(1, a.height // q)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(blur / q)).resize(a.size, Image.BILINEAR)
    out = Image.new("RGBA", a.size, (0, 0, 0, 0)); out.putalpha(s); return out, m
def enlarge(im, w, h):
    """a cut-out to w x h. Made larger, it is sharpened by as much as it was spread (small game letters stay crisp, not blurred)"""
    k = w / max(1, im.width); out = im.resize((w, h), Image.LANCZOS)
    if k > 1.15: out = out.filter(ImageFilter.UnsharpMask(radius=max(1.0, 0.75 * k), percent=int(90 + 45 * (k - 1)), threshold=2))
    return out
def round_box(d, box, r, **kw): d.rounded_rectangle(box, radius=r, **kw)
def blank(size): return Image.new("RGBA", size, (0, 0, 0, 0))

def cannot(proj):
    """what the format allows but this engine does not do yet: said before the work, never skipped in silence"""
    out = []
    for i, it in proj.items.items():
        k = it["kind"]; shot = proj.track[i]["kind"] == "shots" and not proj.parent[i]
        for w in ("enter", "exit"):
            how = it.get(w, {}).get("how")
            if not how: continue
            if shot: ok = ("flash", "fade") + BETWEEN if w == "enter" else ("fade",)
            elif k in ("scene", "fill") or (k == "clip" and "width" not in it): ok = ("fade",)
            else: ok = ("pop", "fade", "slide") if w == "enter" and k in ("image", "text", "cutout") else ("pop", "fade") if w == "enter" else ("shrink", "fade")
            if how not in ok: out.append(f"{i}: {w} '{how}' on a {k}" + (" (it only goes from one shot to the next)" if how in BETWEEN else ""))
        heard = k in ("voice", "music", "sound")
        out += [f"{i}: effect '{e['type']}' on a {k}" for e in it.get("effects", []) if (e["type"] == "muffle") != heard or (k == "cutout" and e["type"] not in ("grey",))]
    return out

class Drawer:
    def __init__(self, project_file, proj=None, known=None):
        """proj: a project already in memory, checked elsewhere. known: what an earlier drawer of the same project worked out"""
        self.known = {} if known is None else known
        self.proj, problems = (proj, []) if proj else check.load(project_file)
        if self.proj: self.total = self.proj.check(); problems = self.proj.problems
        if problems: raise SystemExit("The project file is not valid:\n" + "\n".join(f"  {w}: {t}" for w, t in problems))
        missing = cannot(self.proj)
        if missing: raise SystemExit("The engine cannot do this yet:\n  " + "\n  ".join(missing))
        self.p = self.proj.p; self.it = self.proj.items; self.media = Media(project_file, self.p, self.proj.m)
        c = self.p["canvas"]; self.W, self.H, self.fps = c["width"], c["height"], c["fps"]
        self.zones = {"frame": [0, 0, self.W, self.H], **c["zones"]}; self.count = int(round(self.total * self.fps))
        self.starts = {tr["id"]: [self.span(i["id"])[0] for i in tr["items"]] for tr in self.p["tracks"] if tr["kind"] == "shots"}
        self._ch, self._fx, self._crops, self._sprites, self._bg, self._vig, self._stack, self._rv = {}, {}, {}, {}, {}, {}, {}, {}
        self._res = {}
        for it in self.it.values():                                          # a ready-made piece (cutout.py) brings its own look, unless the item says otherwise
            if it.get("kind") == "cutout" and it.get("piece") in cutout.LOOK:
                for k, v in cutout.LOOK[it["piece"]].items(): it.setdefault(k, v)
                it.pop("trim", None)

    # ---------- times and values ----------
    def span(self, i): return self.proj.span(i)
    def u(self, i, t): a, b = self.span(i); return clamp((t - a) / max(EPS, b - a))
    def cam(self, i, t): return mix(*self.it[i].get("camera_part", (0, 1)), self.u(i, t))          # how far its camera move is: half of a cut shot goes through half of it
    def on(self, i, t): a, b = self.span(i); return a - EPS <= t < b - EPS
    def val(self, i, prop, base, t):
        """a property at second t, after the item's changes"""
        if i not in self._ch:
            b = self.span(i)[1]
            self._ch[i] = sorted(((self.proj.time(c["at"], i), c.get("over", 0), EASE[c.get("ease", "straight")], c["set"], c.get("every"), self.proj.time(c["until"], i) if "until" in c else b)
                                  for c in self.it[i].get("changes", [])), key=lambda c: c[0])
        v = base
        for at, over, ease, to, every, until in self._ch[i]:
            if prop not in to or t < at - EPS: continue
            if every:                           # there and back, every so many seconds, till it stops: then as before
                if t >= until - EPS: continue
                ph = (t - at) % every; v = mix(v, to[prop], ease(min(ph, every - ph) / over) if over else 1.0 if ph < every / 2 else 0.0)
            else: v = mix(v, to[prop], ease((t - at) / over)) if over else to[prop]
        return v
    def effects(self, i, t, kinds):
        if i not in self._fx:
            a, b = self.span(i); self._fx[i] = []
            for e in self.it[i].get("effects", []):
                s = self.proj.time(e["start"], i) if "start" in e else a
                self._fx[i].append((e, s, self.proj.time(e["end"], i) if "end" in e else s + e["length"] if "length" in e else s + check.PUNCH if e["type"] == "punch" else b))
        return [(e, s, f) for e, s, f in self._fx[i] if e["type"] in kinds and s - EPS <= t < f - EPS]
    def size_now(self, i, t):
        """how large against its own size: the way in and out, the drift, the changes"""
        it = self.it[i]; a, b = self.span(i); k = 1.0; e, x, d = it.get("enter", {}), it.get("exit", {}), it.get("drift")
        if e.get("how") == "pop": f = e.get("from", 0); k *= f + (1 - f) * pop((t - a) / e["length"])
        if x.get("how") == "shrink": k *= 1 - smooth((t - (b - x["length"])) / x["length"])
        if d: k *= mix(d[0], d[1], self.u(i, t))
        return k * self.grown(i, t)
    def grown(self, i, t):
        """its own changes of size, and those of the thing it is stuck on: a name grows with its character"""
        on = self.it[i].get("place", {}).get("on"); return self.val(i, "scale", 1.0, t) * (self.grown(on, t) if on else 1.0)
    def faded(self, i, t):
        it = self.it[i]; on = it.get("place", {}).get("on"); base = it.get("opacity", 1.0)
        return self.val(i, "opacity", base, t) * (self.faded(on, t) / (self.it[on].get("opacity", 1.0) or 1) if on else 1.0)
    def clear_now(self, i, t):
        it = self.it[i]; a, b = self.span(i); k = self.faded(i, t)
        if it.get("enter", {}).get("how") == "fade": k *= smooth((t - a) / it["enter"]["length"])
        if it.get("exit", {}).get("how") == "fade": k *= smooth((b - t) / it["exit"]["length"])
        return k
    def second(self, i, t):
        """which second of its footage an item shows at t"""
        if self.it[i].get("piece") in cutout.LOOK and self.it[i].get("kind") == "cutout":
            r = self.resolved(i)
            if r.get("found"): return float(r["hold"])
        a, b = self.span(i); x, y = self.proj.from_to(i); u = clamp((t - a) / max(EPS, b - a)); r = self.it[i].get("ramp")
        return x + (y - x) * (ramped(r, u) if r else u)

    # ---------- the camera and the cut-out pieces ----------
    def fit(self, w, h, cx, cy, zoom, zone):
        """the window around cx, cy of a w x h picture that fills the zone: left, top, width, height"""
        hh = min(h, w * zone[1] / zone[0]) / zoom; ww = hh * zone[0] / zone[1]; hh, ww = min(hh, h), min(ww, w)
        return min(max(cx - ww / 2, 0), w - ww), min(max(cy - hh / 2, 0), h - hh), ww, hh
    def window(self, i, t, zone):
        if self.it[i]["kind"] == "scene": return self.picture_window(i, t, zone)
        it = self.it[i]; m = self.proj.m[it["resource"]]; keys = it.get("view") or [[0, m["width"] / 2, m["height"] / 2, 1.0]]; u = self.cam(i, t)
        c = keys[-1][1:] if u >= keys[-1][0] else keys[0][1:]
        for p, q in zip(keys, keys[1:]):
            if p[0] <= u < q[0]: c = mix(p[1:], q[1:], smooth((u - p[0]) / (q[0] - p[0])))
        return self.fit(m["width"], m["height"], *c, zone)
    def picture_window(self, i, t, zone):
        """a scene's camera on its large background picture (a map): from step to step at one speed, so it can follow a walker"""
        bg = self.it[i]["background"]; m = self.proj.m[bg["picture"]]; keys = bg.get("view") or [[0, m["width"] / 2, m["height"] / 2, 1.0]]; u = self.u(i, t)
        c = keys[-1][1:] if u >= keys[-1][0] else keys[0][1:]
        for p, q in zip(keys, keys[1:]):
            if p[0] <= u < q[0]: c = mix(p[1:], q[1:], (u - p[0]) / (q[0] - p[0]))
        return self.fit(m["width"], m["height"], *c, zone)
    def region(self, rn, crop): return self.p["resources"][rn]["regions"][crop] if isinstance(crop, str) else crop
    def resolved(self, i):
        """where a ready-made piece is in its recording: found by code once (kept in cache/find/)"""
        if i not in self._res:
            it = self.it[i]; src = it.get("source", {}); t = src.get("hold", src.get("from", 0))
            try: self._res[i] = cutout.resolve(self.media.path(it["resource"]), it["piece"], float(t), str(it.get("words", "")), str(it.get("who", "")), str(it.get("colour", it.get("color", ""))), it.get("counts"))
            except Exception as e: print(f"{i}: the piece '{it['piece']}' could not be looked up: {e!r}", flush=True); self._res[i] = {"found": False, "hold": t}
            if not self._res[i].get("found") and it.get("crop") is not None: self._res[i] = {"found": True, "hold": t, "crop": [int(v) for v in self.region(it["resource"], it["crop"])], "given": True}
        return self._res[i]
    def area_of(self, i):
        """the area of the footage a cut-out shows"""
        it = self.it[i]
        if it.get("piece") in cutout.LOOK: return self.piece_size(i, self.span(i)[0])[2]
        return self.region(it["resource"], it["crop"])
    def piece(self, i, t):
        """the cut-out picture of an item, and the area of the footage it is"""
        it = self.it[i]; rn = it["resource"]; s = self.second(i, t); grey = [e.get("strength", 1) for e, _, _ in self.effects(i, t, ("grey",))]
        key = (i, self.media.index(rn, s), *grey)
        if key not in self._crops:
            fr = self.media.frame(rn, s)
            if it.get("piece") in cutout.LOOK: im, box = cutout.make(it["piece"], fr, self.resolved(i), it)
            else: box = [int(v) for v in self.region(rn, it["crop"])]; im = fr.crop(box)
            if it.get("trim") == "words":       # keep only the columns that hold a picture or words
                g = np.asarray(im.convert("L"))[44:-24, 22:-22]; cols = np.where((g < 150).sum(axis=0) > 1)[0]
                if len(cols):
                    l, r = max(0, 22 + int(cols.min()) - 46), min(im.width, 22 + int(cols.max()) + 46)
                    im = im.crop((l, 0, r, im.height)); box = [box[0] + l, box[1], box[0] + r, box[3]]
            for c in it.get("cover", []):
                col = fr.getpixel(tuple(map(int, c["color_from"]))) if "color_from" in c else tuple(c.get("color", (0, 0, 0)))
                a = c["area"]; ImageDraw.Draw(im).rectangle([a[0] - box[0], a[1] - box[1], a[2] - box[0], a[3] - box[1]], fill=col)
            for k in grey: im = Image.blend(im, ImageOps.grayscale(im).convert("RGB"), k)
            if len(self._crops) > 60: self._crops.pop(next(iter(self._crops)))
            self._crops[key] = (im, box)
        return self._crops[key]
    def piece_size(self, i, t):
        """-> width, height, area of a cut-out, without reading the picture again when it is known"""
        it = self.it[i]; rn = it["resource"]; key = ("piece", rn, self.media.mark(rn), self.media.index(rn, self.second(i, t)), str(self.resolved(i) if it.get("piece") in cutout.LOOK else self.region(rn, it["crop"])), it.get("trim"), it.get("piece"), it.get("max_scale"), it.get("width"))
        if key not in self.known: im, area = self.piece(i, t); self.known[key] = (im.width, im.height, area)
        return self.known[key]
    def stack(self, i):
        """a scene's layout: its cut-outs one under the other. -> {id: (x, y, scale)}"""
        if i not in self._stack:
            sc = self.it[i]; lay = sc.get("layout", {}); out = {}
            if lay.get("stack"):
                ids = [c["id"] for c in sc["parts"] if c["kind"] == "cutout" and "place" not in self.it[c["id"]]]
                ims = [self.piece_size(c, self.span(c)[0]) for c in ids]; zw, zh = self.zone_of(i); gap = lay.get("gap", 34)
                k = min([min(self.it[c].get("max_scale", lay.get("max_scale", 2.0)), lay.get("max_width", zw * 0.926) / w) for c, (w, _, _) in zip(ids, ims)] or [1])
                tall = sum(h for _, h, _ in ims) * k + gap * (len(ims) - 1)
                if tall > zh * 0.96: k *= (zh * 0.96 - gap * (len(ims) - 1)) / max(1, tall - gap * (len(ims) - 1))        # never taller than the band
                y = lay.get("center_y", zh / 2) - (sum(h * k for _, h, _ in ims) + gap * (len(ims) - 1)) / 2
                for c, (_, h, _) in zip(ids, ims): out[c] = (zw / 2, y + h * k / 2, k); y += h * k + gap
            self._stack[i] = out
        return self._stack[i]
    def stacked(self, i):
        par = self.proj.parent[i]; return self.stack(par).get(i) if par and self.it[par]["kind"] == "scene" else None
    def zone_of(self, i): return self.zones[self.proj.track[i].get("zone", "frame")][2:]
    def where(self, i, t):
        """x, y of an item in its zone"""
        s = self.stacked(i); pl = self.it[i].get("place"); zw, zh = self.zone_of(i)
        if s: return s[:2]
        if not pl: x, y = zw / 2, zh / 2
        elif "on" in pl: x, y = self.where(pl["on"], t)
        elif "on_footage" in pl:
            l, tp, w, h = self.window(self.proj.parent[i], t, (zw, zh)); fx, fy = self.val(i, "spot_x", pl["on_footage"][0], t), self.val(i, "spot_y", pl["on_footage"][1], t)
            x, y = (fx - l) * zw / w, (fy - tp) * zh / h
        else: x, y = pl["x"], pl["y"]
        if pl: g = self.grown(pl["on"], t) if "on" in pl else 1.0; x, y = x + pl.get("dx", 0) * g, y + pl.get("dy", 0) * g
        ox, oy = self.slid(i, t); return self.val(i, "x", x, t) + ox, self.val(i, "y", y, t) + oy
    def slid(self, i, t):
        """how far a sticker, a text or a cut-out that slides in still is from its place"""
        it = self.it[i]; e = it.get("enter", {})
        if e.get("how") != "slide" or it["kind"] not in ("image", "text", "cutout"): return 0.0, 0.0
        k = 1 - ease_out((t - self.span(i)[0]) / e["length"]); dx, dy = SIDE[e.get("from", "right")]; zw, zh = self.zone_of(i)
        return dx * zw * k, dy * zh * k
    def base_scale(self, i, t):
        """how much larger than in the recording a cut-out is drawn (before its way in and drift): its width, never more than
        max_scale when it has one (the ready-made pieces do): a small piece blown up past that only gets soft"""
        s = self.stacked(i)
        if s: return s[2]
        it = self.it[i]; w, h, _ = self.piece_size(i, t); zw, zh = self.zone_of(i); k = min(it.get("width", zw * 0.95) / w, it.get("max_scale", 1e9))
        return min(k, zh * 0.96 / h) if it.get("piece") else k                 # a ready-made piece also stays inside the band's height
    def cutout_scale(self, i, t): return self.base_scale(i, t) * self.size_now(i, t)

    # ---------- one thing at a time ----------
    def keep(self, key, v):
        if len(self._sprites) > 250: self._sprites.clear()
        self._sprites[key] = v; return v
    def paste(self, band, im, x, y, k=1.0):
        if k <= 0.003: return
        im = fade(im, k); x, y = int(x), int(y)
        if band.mode != "RGBA": band.paste(im, (x, y), im); return
        l, tp = max(0, -x), max(0, -y)                                      # on a layer of its own: the see-through parts stay see-through
        if l < im.width and tp < im.height: band.alpha_composite(im, (x + l, y + tp), (l, tp))
    def put(self, band, i, t, sp, at, k):
        """a thing's picture at its place (at(t) -> left, top). With motion_blur: smeared along the way it came during the last frame"""
        fx = self.effects(i, t, ("motion_blur",))
        if fx:
            dt = min(fx[0][0].get("strength", 1) / self.fps, t - self.span(i)[0]); x, y = at(t); x0, y0 = at(t - dt)      # never from before it was there
            if abs(x - x0) + abs(y - y0) >= 1:
                lay = blank(band.size)
                for j in range(8): self.paste(lay, sp, *at(t - dt * (1 - j / 7)), 1 / (8 - j))      # the oldest first and faintest, the newest last at full strength
                self.paste(band, lay, 0, 0, k); return
        self.paste(band, sp, *at(t), k)
    def turn(self, i, t): d = self.val(i, "turn", 0, t) % 360; return 0 if abs(d) < 0.05 or abs(d - 360) < 0.05 else d
    def cutout(self, band, i, t):
        it = self.it[i]; im, _ = self.piece(i, t); k = self.cutout_scale(i, t); w, h = int(im.width * k), int(im.height * k)
        if w < 2 or h < 2: return
        x, y = self.where(i, t); im = enlarge(im, w, h) if it.get("piece") or it.get("sharpen") else im.resize((w, h), Image.LANCZOS); d = self.turn(i, t)
        if not d: self.card(band, im, int(x - w / 2), int(y - h / 2), int(it.get("corners", 0) * k), it, self.clear_now(i, t)); return
        M = 48; lay = blank((w + 2 * M, h + 2 * M)); self.card(lay, im, M, M, int(it.get("corners", 0) * k), it, 1.0); lay, up = turned(lay, d)
        self.paste(band, lay, int(x - w / 2) - M, int(int(y - h / 2) - M - up), self.clear_now(i, t))
    def card(self, band, im, x, y, r, it, k):
        """a picture with round corners, a thin edge and a soft shadow"""
        w, h = im.size; m = Image.new("L", im.size, 0); round_box(ImageDraw.Draw(m), [0, 0, w - 1, h - 1], r, fill=255)
        im = im.convert("RGBA"); im.putalpha(m); e = int(it.get("edge_width", 3)) if "edge" in it else 0
        if it.get("shadow"):
            key = ("card", w, h, r); sh, mg = self._sprites.get(key) or self.keep(key, soft_shadow(im, 16, 0.67)); self.paste(band, sh, x - mg, y - mg + 6, k)
        if e:
            lay = blank((w + 2 * e, h + 2 * e)); round_box(ImageDraw.Draw(lay), [0, 0, w + 2 * e - 1, h + 2 * e - 1], r + e if r else 0, fill=tuple(it["edge"]) + (255,))
            lay.paste(im, (e, e), m); im, x, y = lay, x - e, y - e
        self.paste(band, im, x, y, k)
    def image(self, band, i, t):
        it = self.it[i]; rn = it["resource"]; n = self.media.animation_frame(rn, self.second(i, t)) if self.p["resources"][rn]["type"] == "animation" else 0
        src = (rn, it.get("recolor"), it.get("faces") == "left", n); im, ax, ay, tall = self.media.picture(*src)
        s = it["height"] * self.size_now(i, t) / tall; w, h = int(im.width * s), int(im.height * s); rot = self.val(i, "rotation", it.get("rotation", 0), t)
        if w < 2 or h < 2: return
        d = self.turn(i, t); key = (*src, w, h, it.get("shadow", False), round(rot, 1), round(d, 1))
        if key not in self._sprites:
            sp = im.resize((w, h), Image.LANCZOS); cx, cy = w / 2 - ax * s, h / 2 - ay * s       # from the standing point to the middle
            if d: sp = turned(sp, d)[0]
            if rot:
                sp = sp.rotate(rot, expand=True, resample=Image.BICUBIC); g = math.radians(-rot)
                cx, cy = cx * math.cos(g) - cy * math.sin(g), cx * math.sin(g) + cy * math.cos(g)
            ox, oy = cx - sp.width / 2, cy - sp.height / 2
            if it.get("shadow"):
                sh, m = soft_shadow(sp, 9, 0.5); lay = blank((sh.width + 6, sh.height + 12)); lay.paste(sh, (6, 12))
                top = blank(lay.size); top.paste(sp, (m, m)); lay.alpha_composite(top); sp, ox, oy = lay, ox - m, oy - m
            self.keep(key, (sp, ox, oy))
        sp, ox, oy = self._sprites[key]
        def at(t): x, y = self.where(i, t); return round(x + ox), round(y + oy)
        self.put(band, i, t, sp, at, self.clear_now(i, t))
    def text(self, band, i, t):
        k = self.size_now(i, t); now = self.shown(i, t)
        if k < 0.02 or not now: return
        sp, ax, ay, half = self._sprites.get(("text", i, now)) or self.keep(("text", i, now), self.words(self.it[i], now))
        if abs(k - 1) > 0.002: sp = sp.resize((max(2, int(sp.width * k)), max(2, int(sp.height * k))), Image.LANCZOS)
        up = 0; d = self.turn(i, t)
        if d: sp, up = turned(sp, d)
        def at(t):
            x, y = self.where(i, t)
            if half and not self.it[i].get("over_edge"):      # a label never leaves the zone (but it may slide in from outside), unless its maker asks for it: then it stands where it was put
                ox, oy = self.slid(i, t); x, y = x - ox, y - oy
                x = min(max(x, half[0] * k + 8), band.width - half[0] * k - 8) + ox; y = min(max(y, half[1] * k + 8), band.height - half[1] * k - 8) + oy
            return round(x - ax * k), round(y - ay * k - up)
        self.put(band, i, t, sp, at, self.clear_now(i, t))
    def shown(self, i, t):
        """the words of a text at t: all, or as far as they have come in"""
        it = self.it[i]; r = it.get("reveal"); s = it["text"]
        if not r: return s
        a = self.span(i)[0]
        if r["how"] == "count":
            m = NUMBER.search(s); num = m.group(); dec = len(num.split(".")[1]) if "." in num else 0; goal = float(num.replace(",", "")); first = r.get("from", 0)
            v = first + (goal - first) * EASE[r.get("ease", "out")]((t - a) / r["length"])
            v = goal if t >= a + r["length"] - EPS else round(v, dec) if dec else math.floor(v) if goal >= first else math.ceil(v)
            return s[:m.start()] + (f"{v:,.{dec}f}" if "," in num else f"{v:.{dec}f}") + s[m.end():]
        if i not in self._rv: self._rv[i] = self.reveal_times(i, a)
        times, ends = self._rv[i]; n = bisect.bisect_right(times, t + EPS); return s[:ends[n - 1]] if n else ""
    def reveal_times(self, i, a):
        """when each letter or word comes, and where it ends in the text"""
        it = self.it[i]; r = it["reveal"]; s = it["text"]
        if r["how"] == "letters": ends = [j + 1 for j in range(len(s))]; return [a + j * r["length"] / len(s) for j in range(len(s))], ends
        ws = [(m.end(), m.group()) for m in re.finditer(r"\S+", s)]; ends = [e for e, _ in ws]
        if "length" in r and "with" not in r: return [a + j * r["length"] / len(ws) for j in range(len(ws))], ends
        L = [r["with"]]                                                      # the line, and the lines that go on with the same recording after it
        for o in L: L += [x for x, y in self.it.items() if y.get("kind") == "voice" and isinstance(y.get("source"), dict) and y["source"].get("continues") == o and x not in L]
        said = []
        for o in L:                                                          # only the words this line itself plays, as the plan's "say" has them
            v = self.it[o]; va, vb = self.span(o); x, _ = self.proj.from_to(o); sp = v.get("source", {}).get("speed", 1); at = lambda w: va + (w["s"] - x) / sp
            said += [(norm(w["w"]), at(w)) for w in self.proj.m[v["resource"]].get("words", []) if va - 0.05 <= at(w) < vb]
        said.sort(key=lambda w: w[1])
        out, k, last = [], 0, a
        for _, w in ws:
            hit = next((j for j in range(k, len(said)) if said[j][0] == norm(w)), None)
            if hit is not None: last = max(last, said[hit][1]); k = hit + 1
            out.append(last)
        return out, ends
    def words(self, it, now=None):
        """a text as a picture: -> picture, the point placed on x y, half the size of its label. now: only these first letters, where they stand in the whole (a count: this number)"""
        if now is not None and it.get("reveal", {}).get("how") == "count": it, now = {**it, "text": now}, None
        size = it["size"]; f = font(it["font"], size); lines = it["text"].split("\n"); step = size * 1.32; col = tuple(it.get("color", (255, 255, 255)))
        part = None if now is None or now == it["text"] and not it.get("reveal") else now.split("\n")
        wide = max(f.getlength(l) for l in lines); tall = step * len(lines); pad = int(size * 0.8) + 30; lb = it.get("label_box"); al = it.get("align", "center")
        bw, bh = (it.get("width", wide + size * 0.82), it.get("height", tall + size * 0.04)) if lb else (wide, tall)
        im = blank((int(max(bw, wide)) + 2 * pad, int(max(bh, tall)) + 2 * pad)); cx, cy = im.width / 2, im.height / 2
        x = {"center": cx, "left": cx - wide / 2, "right": cx + wide / 2}[al]
        if lb:
            box = [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2]; r = lb.get("corners", 0)
            if it.get("shadow"): round_box(ImageDraw.Draw(im), [box[0] + 6, box[1] + 8, box[2] + 6, box[3] + 8], r, fill=(0, 0, 0, 70))
            top = blank(im.size); round_box(ImageDraw.Draw(top), box, r, fill=tuple(lb["color"]) + (int(255 * lb.get("opacity", 1)),)); im.alpha_composite(top)
        def write(dy, **kw):
            lay = blank(im.size); d = ImageDraw.Draw(lay)
            for n, l in enumerate(lines):
                y = cy + (n - (len(lines) - 1) / 2) * step + dy
                if part is None: d.text((x, y), l, font=f, anchor={"center": "mm", "left": "lm", "right": "rm"}[al], **kw)
                elif n < len(part) and part[n]: d.text((x - {"center": f.getlength(l) / 2, "left": 0, "right": f.getlength(l)}[al], y), part[n], font=f, anchor="lm", **kw)
            im.alpha_composite(lay)
        if not lb and it.get("shadow"): write(max(2, size * 0.06), fill=(0, 0, 0, 150), **({"stroke_width": max(2, int(size * 0.07)), "stroke_fill": (0, 0, 0, 110)} if it.get("outline") else {}))
        elif not lb and it.get("outline"): write(0, fill=(0, 0, 0, 255), stroke_width=max(2, int(size * 0.15)), stroke_fill=(0, 0, 0, 255))
        write(0, fill=col + (255,))
        return im, cx if lb else x, cy, (bw / 2, bh / 2) if lb else None
    def box(self, band, i, t):
        it = self.it[i]; on = it.get("on")
        if on:
            a = self.region(self.it[on]["resource"], it["around"]); im, area = self.piece(on, t); kx = ky = self.cutout_scale(on, t); x, y = self.where(on, t)
            x, y = x - im.width * kx / 2 - area[0] * kx, y - im.height * ky / 2 - area[1] * ky
        else:
            par = self.proj.parent[i]; a = self.region(self.it[par]["resource"], it["around"]); l, tp, w, h = self.window(par, t, band.size)
            kx, ky = band.width / w, band.height / h; x, y = -l * kx, -tp * ky
        g = 8 + (16 * (1 - self.size_now(i, t)) if it.get("enter", {}).get("how") == "pop" else 0); lay = blank(band.size)
        round_box(ImageDraw.Draw(lay), [x + a[0] * kx - g, y + a[1] * ky - g, x + a[2] * kx + g, y + a[3] * ky + g], it.get("corners", 14),
                  outline=tuple(it.get("color", (255, 255, 255))) + (255,), width=int(it.get("edge_width", 7)))
        self.paste(band, lay, 0, 0, self.clear_now(i, t))
    def small_clip(self, band, i, t):
        it = self.it[i]; im = self.apply(self.media.frame(it["resource"], self.second(i, t)), i, t, self.UNDER + self.OVER)
        w = int(it["width"] * self.size_now(i, t)); h = int(im.height * w / im.width); x, y = self.where(i, t)
        if w > 2: self.card(band, im.resize((w, h), Image.BICUBIC), int(x - w / 2), int(y - h / 2), int(it.get("corners", 0)), it, self.clear_now(i, t))

    # ---------- backgrounds and effects ----------
    def blur_from(self, i, t):
        """the blurred background of a scene: which footage, which second, its first cut-out"""
        cut = next((c["id"] for c in self.it[i]["parts"] if c["kind"] == "cutout"), None); bg = self.it[i]["background"]
        rn = self.it[cut]["resource"] if cut else next(n for n, r in self.p["resources"].items() if r["type"] == "footage")
        return rn, bg["blur_at"] if "blur_at" in bg else self.second(cut, t), cut
    def background(self, i, t, size):
        it = self.it[i]; bg = it.get("background", {})
        if "blur_at" in bg or "blur" in bg:
            rn, s, cut = self.blur_from(i, t); m = self.proj.m[rn]; cx, cy = m["width"] / 2, m["height"] / 2; k = bg.get("strength", 0.32)
            if cut and "blur" in bg and "blur_at" not in bg and not it.get("layout", {}).get("stack"): a = self.area_of(cut); cx, cy = (a[0] + a[2]) / 2, (a[1] + a[3]) / 2
            l, tp, w, h = self.fit(m["width"], m["height"], cx, cy, 1.2 + 0.1 * self.cam(i, t), size)
            small = self.media.frame(rn, s).resize((size[0] // 8, size[1] // 8), Image.BICUBIC, box=(l, tp, l + w, tp + h)).filter(ImageFilter.GaussianBlur(2))
            return small.resize(size, Image.BICUBIC).point(lambda v: int(v * k))
        if "picture" in bg:                         # a camera on a large still picture
            im = self.media.picture(bg["picture"])[0]; l, tp, w, h = self.picture_window(i, t, size)
            return im.resize(size, Image.BICUBIC, box=(l, tp, l + w, tp + h)).convert("RGB")
        if "glow" in bg:
            g = tuple(round(v) for v in self.val(i, "glow", bg["glow"], t)); k = bg.get("strength", 0.55); key = (g, k, size)
            if key not in self._bg:
                W, H = size; yy, xx = np.mgrid[0:H, 0:W].astype(float); base = 16 + 14 * (1 - yy / H)
                r = np.clip(1 - np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.72) / (H * 0.55)) ** 2), 0, 1) ** 1.6 * k
                self._bg[key] = Image.fromarray(np.clip(np.dstack([base + g[0] * r, base + g[1] * r + 2, base + g[2] * r + 6]), 0, 255).astype(np.uint8))
            return self._bg[key].copy()
        return Image.new("RGB", size, tuple(bg.get("color", (0, 0, 0))))
    def edges(self, band, col, k):
        if band.size not in self._vig:
            W, H = band.size; yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
            self._vig[band.size] = Image.fromarray((np.clip((r - 0.45) / 0.75, 0, 1) ** 1.4 * 255).astype(np.uint8))
        return Image.composite(Image.new("RGB", band.size, tuple(col)), band, self._vig[band.size].point(lambda v: int(v * k)))
    def apply(self, band, i, t, kinds):
        for e, s, f in self.effects(i, t, kinds):
            ty = e["type"]; k = e.get("strength", {"dim": 0.5, "edges": 0.5, "vignette": 0.6, "grey": 1, "flash": 0.8, "shake": 16, "glitch": 14, "motion_blur": 1, "punch": 1.25, "zoom_blur": 0.2}.get(ty)); left = 1 - (t - s) / (f - s)
            if ty == "dim": band = band.point(lambda v: int(v * (1 - k)))
            elif ty == "edges": band = self.edges(band, e.get("color", (0, 0, 0)), k)
            elif ty == "vignette": band = self.edges(band, (0, 0, 0), k)
            elif ty == "grade": band = grade(band, e)
            elif ty == "glitch": band = glitch(band, t, k)
            elif ty == "zoom_blur": band = zoomblur(band, k)
            elif ty == "punch":                 # jumps to k at its start and settles back; a flash with it, gone at half way
                u = clamp((t - s) / (f - s)); z = 1 + (k - 1) * (1 - ease_out(u)); W, H = band.size
                if z > 1.0005: w, h = W / z, H / z; band = band.resize(band.size, Image.BICUBIC, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
                if e.get("flash") and u < 0.5: band = Image.blend(band, Image.new("RGB", band.size, tuple(e.get("color", (255, 255, 255)))), clamp(e["flash"] * (1 - 2 * u)))
            elif ty == "motion_blur" and self.it[i]["kind"] == "clip" and "width" not in self.it[i]:       # the camera's own movement during the last frame
                a = self.span(i)[0]; l, tp, w, h = self.window(i, t, band.size); l2, tp2, w2, h2 = self.window(i, max(a, t - 1 / self.fps), band.size)
                band = smear(band, ((l + w / 2) - (l2 + w2 / 2)) * band.width / w * k, ((tp + h / 2) - (tp2 + h2 / 2)) * band.height / h * k)
            elif ty == "grey": band = Image.blend(band, ImageOps.grayscale(band).convert("RGB"), k)
            elif ty == "flash": band = Image.blend(band, Image.new("RGB", band.size, tuple(e.get("color", (255, 255, 255)))), clamp(k * left))
            elif ty == "drained":
                g = ImageOps.grayscale(band).convert("RGB"); band = self.edges(Image.blend(band, g, 0.4).point(lambda v: int(v * 0.9)), (10, 30, 60), 0.5)
            elif ty == "rewind":
                a = (np.asarray(ImageOps.grayscale(band).convert("RGB")).astype(float) * 0.8 + 30).clip(0, 255)
                for n in range(5):
                    y = int((math.sin(t * 37 + n * 1.9) * 0.5 + 0.5) * (band.height - 40)); hh = 10 + 9 * n
                    a[y:y + hh] = np.roll(a[y:y + hh], int(60 * math.sin(t * 90 + n)), axis=1)
                band = Image.fromarray(a.astype(np.uint8))
            elif ty == "shake": band = ImageChops.offset(band, int(k * left * math.sin(t * 95)), int(k * left * math.cos(t * 81)))
        return band

    # ---------- whole shots, whole frames ----------
    UNDER = ("motion_blur", "dim", "edges", "vignette", "rewind"); OVER = ("grade", "grey", "drained", "glitch", "flash", "shake", "punch", "zoom_blur")
    def parts(self, band, i, t):
        """the things lying on a shot. dim, edges and rewind touch the footage and its cut-outs, not the stickers and words on top"""
        under = False; draw = {"cutout": self.cutout, "image": self.image, "text": self.text, "box": self.box}
        for c in self.it[i].get("parts", []):
            if not under and c["kind"] in ("image", "text"): band = self.apply(band, i, t, self.UNDER); under = True
            if self.on(c["id"], t): draw[c["kind"]](band, c["id"], t)
        if not under: band = self.apply(band, i, t, self.UNDER)
        return self.apply(band, i, t, self.OVER)
    def shot(self, i, t, size):
        """something that fills its zone"""
        it = self.it[i]; a, b = self.span(i); t = min(max(t, a), b - 2 * EPS); e = it.get("enter", {})
        if it["kind"] == "clip" and "width" in it: band = Image.new("RGB", size); self.small_clip(band, i, t)
        elif it["kind"] == "clip":
            l, tp, w, h = self.window(i, t, size); band = self.media.frame(it["resource"], self.second(i, t)).resize(size, Image.BICUBIC, box=(l, tp, l + w, tp + h))
        else: band = self.background(i, t, size)
        band = self.parts(band, i, t)
        if e.get("how") == "flash": band = Image.blend(band, Image.new("RGB", size, tuple(e.get("color", (255, 255, 255)))), clamp(0.9 * (1 - (t - a) / e["length"])))
        return band
    def shots(self, tr, t, size):
        st = self.starts[tr["id"]]; ids = [x["id"] for x in tr["items"]]; n = max(0, bisect.bisect_right(st, t + EPS) - 1)
        for m in (n, n + 1):                    # a way from one shot into the next lies half before and half after the cut
            if 0 < m < len(ids):
                e = self.it[ids[m]].get("enter", {})
                if e.get("how") in BETWEEN and abs(t - st[m]) < e["length"] / 2: return self.between(self.shot(ids[m - 1], t, size), self.shot(ids[m], t, size), e, (t - st[m]) / e["length"] + 0.5, size)
        out = self.shot(ids[n], t, size); k = self.clear_now(ids[n], t)
        return out if k >= 1 else Image.blend(Image.new("RGB", size), out, clamp(k))
    def between(self, old, new, e, u, size):
        """the way from one shot into the next, u of the way through"""
        how = e["how"]; W, H = size; dx, dy = SIDE[e.get("from") if isinstance(e.get("from"), str) else "right"]; k = smooth(u)
        if how == "dissolve": return Image.blend(old, new, k)
        if how == "dip":                        # the old one washes to one colour, the new one comes out of it
            col = Image.new("RGB", size, tuple(e.get("color", (0, 0, 0))))
            return Image.blend(old, col, smooth(2 * u)) if u < 0.5 else Image.blend(new, col, smooth(2 - 2 * u))
        if how in ("push", "slide", "whip"):
            if how == "whip": k = smooth(k)
            out = Image.new("RGB", size); x, y = int(dx * W * (1 - k)), int(dy * H * (1 - k))
            out.paste(old, (0, 0) if how == "slide" else (x - dx * W, y - dy * H)); out.paste(new, (x, y))
            return smear(out, dx * W * 0.3 * math.sin(math.pi * u), dy * H * 0.3 * math.sin(math.pi * u)) if how == "whip" else out
        if how == "zoom":                       # flies into the old one, and the new one comes from far away
            g = 3 ** k; out = old.resize(size, Image.BILINEAR, box=((W - W / g) / 2, (H - H / g) / 2, (W + W / g) / 2, (H + H / g) / 2)); w, h = int(W / 3 ** (1 - k)), int(H / 3 ** (1 - k))
            top = out.copy(); top.paste(new.resize((w, h), Image.BILINEAR), (int((W - w) / 2), int((H - h) / 2))); out = Image.blend(out, top, k)
            return zoomblur(out, e["blur"] * math.sin(math.pi * clamp(u))) if e.get("blur") else out
        m = Image.new("L", size, 0); d = ImageDraw.Draw(m)
        if how == "wipe":
            x, y = int(W * k), int(H * k)
            if x > 0 and y > 0: d.rectangle(([0, 0, x - 1, H] if dx < 0 else [W - x, 0, W, H]) if dx else [0, 0, W, y - 1] if dy < 0 else [0, H - y, W, H], fill=255)
        elif how == "iris": r = k * math.hypot(W, H) / 2; d.ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], fill=255)
        elif how == "mask":
            sh = self.media.picture(e["shape"])[0]; g = u * u * 2.2 * max(W, H) / max(sh.size); w, h = int(sh.width * g), int(sh.height * g)
            if w >= 1 and h >= 1: m.paste(sh.getchannel("A").resize((w, h), Image.BILINEAR), (int((W - w) / 2), int((H - h) / 2)))
        return Image.composite(new, old, m)
    def over(self, band, i, t):
        """something on an overlay track"""
        it = self.it[i]; kind = it["kind"]; small = {"text": self.text, "image": self.image, "cutout": self.cutout}
        if kind in small: small[kind](band, i, t); return band
        if kind == "clip" and "width" in it: self.small_clip(band, i, t); return band
        if kind == "fill": new = Image.new("RGB", band.size, tuple(it["color"]))
        elif kind == "clip": new = self.shot(i, t, band.size)
        else:
            bg = it.get("background", {}); new = band.copy()
            if "box" in bg:
                x, y, w, h = bg["box"]; lay = blank(band.size)
                round_box(ImageDraw.Draw(lay), [x, y, x + w, y + h], bg.get("corners", 0), fill=tuple(bg.get("color", (0, 0, 0))) + (int(255 * bg.get("opacity", 1)),)); new.paste(lay, (0, 0), lay)
            elif bg: new = self.background(i, t, band.size)
            new = self.parts(new, i, t)
        return Image.blend(band, new, clamp(self.clear_now(i, t)))
    def frame(self, t):
        out = self.p["canvas"].get("outside", {"fill": "color"}); full = Image.new("RGB", (self.W, self.H), tuple(out.get("color", (0, 0, 0)))); around = out["fill"] == "blurred_copy"
        for tr in self.p["tracks"]:
            if tr["kind"] not in ("shots", "overlay") or not tr["items"]: continue
            x, y, w, h = map(int, self.zones[tr.get("zone", "frame")])
            if tr["kind"] == "shots":
                pic = self.shots(tr, t, (w, h))
                if around and tr.get("zone", "frame") == out.get("of") and (w, h) != (self.W, self.H):      # around the zone: its own picture, large, soft and darker
                    l, tp, ww, hh = self.fit(w, h, w / 2, h / 2, 1, (self.W, self.H)); k = out.get("brightness", 1.0)
                    soft = pic.resize((self.W // 4, self.H // 4), Image.BILINEAR, box=(l, tp, l + ww, tp + hh)).filter(ImageFilter.GaussianBlur(5 * self.H / hh))
                    full = soft.resize((self.W, self.H), Image.BICUBIC).point(lambda v: int(v * k))
                full.paste(pic, (x, y)); continue
            live = [i["id"] for i in tr["items"] if self.on(i["id"], t)]
            if live:
                band = full.crop((x, y, x + w, y + h))
                for i in live: band = self.over(band, i, t)
                full.paste(band, (x, y))
        return full
    def needs(self, times):
        """every footage frame these moments show"""
        out = {}; times = sorted(times)
        def add(i, t): rn = self.it[i]["resource"]; out.setdefault(rn, set()).add(self.media.index(rn, self.second(i, t)))
        for i, it in self.it.items():
            par = self.proj.parent[i]; a, b = self.span(par or i); seen = times[bisect.bisect_left(times, a - 0.5):bisect.bisect_right(times, b + 0.5)]
            if not seen: continue
            if it["kind"] == "scene" and "blur_at" in it.get("background", {}): rn, s, _ = self.blur_from(i, a); out.setdefault(rn, set()).add(self.media.index(rn, s))
            if it["kind"] in ("clip", "cutout") and it["resource"]:
                a, b = self.span(i)
                for t in [a, b - 2 * EPS] + [x for x in seen if a - 0.5 <= x <= b + 0.5]: add(i, min(max(t, a), b - 2 * EPS))
                if par: [add(i, t) for t in seen]               # a scene's blurred background goes on where its first cut-out stops
        return out
