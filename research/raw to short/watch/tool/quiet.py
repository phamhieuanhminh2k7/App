# MAKING A SHORT OF WATCHING: few long pictures of the raw film in an order, the place's own sound, and only what was decided to stand on it. EVERY SECOND HERE IS A SECOND OF THE RAW FILM.
#   python quiet.py check edit.json              WRONG lines or the list of pieces with their place in the short; nothing is drawn
#   python quiet.py look edit.json out.jpg       stills of the first and last picture of every piece and the middle of everything laid on it; --quick: from the small pictures of eyes.py, no waiting
#   python quiet.py film edit.json out.mp4       the short, out.places.txt (what lies where), out.sheet.jpg (a still a second), out.check.txt
# edit.json
#  "raw": film; "seen": folder of eyes.py (where the subject is; may be left out); "skin": a file; "long": [30, 45]
#  "frame": "full" the picture fills the phone (upright films; a wide one is cropped and follows the subject) | "whole" the whole wide picture on a quiet ground | "two" two whole wide pictures, one above the other
#  "cuts": [{"at": [a, b], "why": "going", "join": "cut" | "soft" | "slow", "closer": 1.2, "below": {"at": [c, d], "say": "on blocks"}, "say": "from the floor", "frame": "whole"}]     join: how this piece comes in. closer: nearer to the subject (full only). below, say: for "two"; frame "whole": this piece alone, in the middle
#  "lines": [{"at": 71.2, "to": 74, "say": "immediately yes", "place": "low" | "high" | "auto"}]      written words that nobody says: each is told in places.txt as THE EDITOR'S WORDS
#  "title": {"at":, "to":, "say": ["...", "..."], "side": "left"}   "stamp": [{"at":, "to":, "say": ["5:39 PM", "Jun 7, 2026"]}]   "tag": [{"at":, "to":, "say": "...", "small": "...", "sign": "pin" | "dot"}]
#  "count": {"name": "Check ins", "at": [54.2, 66], "final": "Final count"}      goes up at these seconds; the final card stands over the last 2.5 s
#  "timer": [{"at": [a, b], "say": "hold"}]     a thin ring that fills while a position is held      "trace": [{"at": [a, b], "points": {"wrist": [[t, x, y]], "shoulder": [[t, x, y]]}, "draw": "upright line"}]     places 0-1 of the raw picture
#  "words": file with the spoken words, "fix": {"pack": "tuck"}: small captions of what IS said       "sound": {"lift": dB, "mute": false}
import os, sys, re, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "kit"))
from core import *
import core
JOIN = {"cut": 0, "soft": 12, "slow": 27}
SKIN = {"name": "plain", "colours": {"text": "#FFFFFF", "edge": "#101010", "box": "#101010", "ink": "#101010", "accent": "#FFFFFF", "ground": "#0C0D0D"}, "font": "clean", "case": "as said", "line": "plain", "line_size": 54, "box_alpha": .8, "frame_line": 0,
        "limits": {"lines_a_minute": 8, "closest": 1.35, "shortest_piece": 3.0, "events_a_minute": 14}, "never": []}
core.FONTS.update({"courier": "courbd.ttf", "narrow bold": "bahnschrift.ttf"})
import functools
@functools.lru_cache(200)
def face(name, size):
    f = font(name, size)
    if name == "narrow bold": f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", int(size)); f.set_variation_by_name("Bold Condensed")
    return f
def wrap(t, f, most):
    """as few rows as fit, and those about equally long: no single word alone"""
    n = len(filled(t, f, most)); w = most
    while w > 120 and len(filled(t, f, w - 20)) == n: w -= 20
    return filled(t, f, w)
def filled(t, f, most):
    out = [""]
    for w in t.split():
        if text_size((out[-1] + " " + w).strip(), f)[0] > most and out[-1]: out.append("")
        out[-1] = (out[-1] + " " + w).strip()
    return out
def block(rows, S, size, col="text", fnt=None, edge=None, thick=0, ground=None, alpha=.8, pad=(26, 16), round_=0, align="center", gap=1.22):
    """lines of text, with an outline or a box -> RGBA picture"""
    f = face(fnt or S["font"], size); C = lambda c: rgb(S["colours"].get(c, c)); rows = [r.upper() if S["case"] == "upper" else r for r in rows]; asc, desc = f.getmetrics(); lh = int(size * gap); w = max(text_size(r, f, thick)[0] for r in rows) + 2 * pad[0] + 2 * thick; h = lh * len(rows) + 2 * pad[1]
    im = Image.new("RGBA", (int(w), int(h)), (*C(edge or col), 0)); d = ImageDraw.Draw(im)
    if ground: d.rounded_rectangle([0, 0, w - 1, h - 1], round_, fill=(*C(ground), int(255 * alpha)))
    for k, r in enumerate(rows):
        x = {"center": w / 2, "left": pad[0] + thick, "right": w - pad[0] - thick}[align]
        d.text((x, pad[1] + lh * (k + .5)), r, font=f, anchor={"center": "mm", "left": "lm", "right": "rm"}[align], fill=(*C(col), 255), stroke_width=thick, stroke_fill=(*C(edge), 255) if edge else None)
    return np.array(im)
def shade(a, blur=7, dy=4, dark=150):
    """a soft shadow under letters, so that they can be read on any ground"""
    p = blur * 3; A = np.zeros((a.shape[0] + 2 * p, a.shape[1] + 2 * p, 4), np.uint8); s = np.zeros(A.shape[:2], np.uint8); s[p + dy:p + dy + a.shape[0], p:p + a.shape[1]] = a[..., 3]; s = np.clip(cv2.GaussianBlur(s, (0, 0), blur).astype(float) * 1.6, 0, dark); A[..., 3] = s.astype(np.uint8)
    al = a[..., 3:4] / 255.; r = A[p:p + a.shape[0], p:p + a.shape[1]]; r[..., :3] = a[..., :3]; r[..., 3] = np.maximum(r[..., 3], a[..., 3]); return A

class Plan:
    def __init__(s, e, where="."):
        s.small = None; s.e, s.bad = e, []; s.raw = e.get("raw") or ""; W_ = s.bad.append
        if not os.path.isfile(s.raw): raise Wrong(f"the raw film is not there: {s.raw}")
        s.p = probe(s.raw); sk = e.get("skin"); s.S = merged(merged(SKIN, load(sk) if isinstance(sk, str) and os.path.isfile(sk) else sk if isinstance(sk, dict) else {}), {"limits": e.get("limits") or {}})
        if isinstance(sk, str) and not os.path.isfile(sk): W_(f"there is no skin file {sk}")
        s.seen = load(os.path.join(e["seen"], "watch.json")) if e.get("seen") and os.path.isfile(os.path.join(e["seen"], "watch.json")) else None; s.frame = e.get("frame") or ("full" if s.p["h"] > s.p["w"] else "whole")
        if s.frame not in ("full", "whole", "two"): W_(f"frame is full, whole or two, not {s.frame}"); s.frame = "whole"
        s.cuts, f = [], 0; lim = s.S["limits"]
        if not e.get("cuts"): raise Wrong("there are no cuts")
        for k, c in enumerate(e["cuts"], 1):
            a, b = c["at"]; j = c.get("join", "cut")
            if j not in JOIN: W_(f"cut {k}: join is cut, soft or slow, not {j}"); j = "cut"
            if not 0 <= a < b <= s.p["long"] + .05: W_(f"cut {k}: {a} to {b} is not inside the raw film (0 to {s.p['long']:.1f})"); continue
            if b - a < lim["shortest_piece"] - .01: W_(f"cut {k}: {b - a:.1f} s is shorter than this person's shortest picture ({lim['shortest_piece']} s)")
            if c.get("closer", 1) > lim["closest"]: W_(f"cut {k}: closer {c['closer']} is more than {lim['closest']}")
            n = round((b - a) * FPS); o = min(JOIN[j], n // 3) if s.cuts else 0; f0 = f - o; s.cuts.append({**c, "k": k, "a": a, "b": b, "f0": f0, "n": n, "mix": o}); f = f0 + n
            if s.frame == "two" and not c.get("below") and c.get("frame") != "whole": W_(f"cut {k}: the frame \"two\" wants \"below\": {{\"at\": [from, to]}}, or \"frame\": \"whole\" for this piece alone")
        s.n = f; lo, hi = e.get("long") or (30, 45)
        if not lo - .5 <= s.n / FPS <= hi + .5: W_(f"the short gets {s.n / FPS:.1f} s long, wanted are {lo} to {hi}")
        s.wide = s.p["w"] > s.p["h"]; s.box = {"full": [0, 0, W, H], "whole": [0, 0, W, round(W * s.p["h"] / s.p["w"] / 2) * 2], "two": [0, 0, W, round(W * s.p["h"] / s.p["w"] / 2) * 2]}[s.frame]; h = s.box[3]; top = {"full": 0, "whole": 560, "two": 270}[s.frame] if s.wide or s.frame == "full" else 0; s.box = [0, top, W, top + h]; s.box2 = [0, top + h + 112, W, top + 2 * h + 112]
        s.where = s.smooth_where(); s.track = {}; s.things = []; s.lay()
    # ---- raw second -> frame of the short
    def fr(s, t, end=False):
        for c in s.cuts:
            if c["a"] - .001 <= t <= c["b"] + (.001 if end else -.001): return c["f0"] + round((t - c["a"]) * FPS), c
        return None, None
    def smooth_where(s):
        if not s.seen: return None
        w0 = s.seen["where"]; r = s.seen["rate"]; t0 = s.seen["from"]; V = np.array([[w[0], w[1], w[2]] if w else [np.nan] * 3 for w in w0], float)
        for k in range(3):
            v = V[:, k]; ok = ~np.isnan(v)
            if ok.sum() < 2: return None
            v = np.interp(np.arange(len(v)), np.nonzero(ok)[0], v[ok]); g = np.exp(-np.arange(-8, 9) ** 2 / 18.); V[:, k] = np.convolve(np.pad(v, 8, "edge"), g / g.sum(), "valid")
        return lambda t: (V[clampi((t - t0) * r, 0, len(V) - 1)], bool(w0[clampi((t - t0) * r, 0, len(w0) - 1)]))
    def view(s, c, t):
        """what of the raw picture is shown at raw second t: (x0, y0, x1, y1), 0-1"""
        if s.frame != "full": return 0., 0., 1., 1.
        ar = W / H * s.p["h"] / s.p["w"]; w, h = (ar, 1.) if ar < 1 else (1., 1 / ar); z = float(c.get("closer", 1)); z = 1 + (z - 1) * ease((t - c["a"]) / 2.2, "sine") if c.get("slowly", True) and z > 1 and not c.get("k") == 0 else z; w, h = w / z, h / z; x, y = .5, .5
        if s.where and (z > 1.001 or ar < .99): q, seen = s.where(t); x, y = q[0], q[1]
        if c.get("look"): x, y = c["look"]
        x, y = clamp(x, w / 2, 1 - w / 2), clamp(y, h / 2, 1 - h / 2); return x - w / 2, y - h / 2, x + w / 2, y + h / 2
    def at(s, c): h = s.box[3] - s.box[1]; m = (s.box[1] + s.box2[3] - h) // 2; return [0, m, W, m + h] if s.frame == "two" and not c.get("below") else s.box
    def place(s, c, t, x, y, second=False):
        """a spot of the raw picture (0-1) in the finished picture"""
        v = s.view(c, t); b = s.box2 if second else s.at(c); return b[0] + (x - v[0]) / (v[2] - v[0]) * (b[2] - b[0]), b[1] + (y - v[1]) / (v[3] - v[1]) * (b[3] - b[1])
    def subject(s, f0, f1):
        """the box the subject takes in the finished picture between two frames, or None"""
        if not s.where: return None
        B = []
        for c in s.cuts:
            for f in range(max(f0, c["f0"]), min(f1, c["f0"] + c["n"]), 6):
                t = c["a"] + (f - c["f0"]) / FPS; q, seen = s.where(t)
                if seen: x, y = s.place(c, t, q[0], q[1]); v = s.view(c, t); r = q[2] / (v[3] - v[1]) * (s.box[3] - s.box[1]) / 2; B.append([x - r * .7, y - r, x + r * .7, y + r])
        return union(B)
    # ---- what is laid on it
    def add(s, what, a, b, img, cx, cy, said="", how="fade", keep=False, **m): r = {"what": what, "f0": int(a), "f1": int(b), "img": img, "cx": cx, "cy": cy, "say": said, "how": how, **m}; s.things.append(r); h, w = img.shape[:2] if img is not None else (0, 0); r["box"] = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2] if img is not None else None; return r
    def span(s, it, what, least=1.):
        a, c = s.fr(it["at"]); b, c2 = s.fr(it.get("to", it["at"] + 3), True)
        if a is None: s.bad.append(f"{what}: second {it['at']} is in none of the cuts"); return None
        end = c["f0"] + c["n"]
        nx = next((q for q in s.cuts if q["k"] == c["k"] + 1), None)
        if b is None or c2 is not c: s.bad.append(f"{what}: it ends at {it.get('to', it['at'] + 3)}, outside its own cut ({c['a']} to {c['b']}): words do not run over a join"); return None
        if nx: b = min(b, nx["f0"] + nx["mix"] // 2)
        if (b - a) / FPS < least: s.bad.append(f"{what}: {(b - a) / FPS:.1f} s is too short to read; at least {least:.1f} s"); return None
        return a, b, c
    def written(s, t, size=None):
        S = s.S; size = size or S["line_size"]; f = face(S["font"], size); rows = wrap(t.upper() if S["case"] == "upper" else t, f, 820); k = S["line"]
        if k == "box": return block(rows, S, size, "ink", ground="box", alpha=S["box_alpha"], round_=12)
        if k == "sage": return block(rows, S, size, "text", ground="box", alpha=S["box_alpha"], round_=6, pad=(30, 14))
        if k == "tag": return s.tagged(rows)
        return shade(block(rows, S, size, S.get("line_colour", "text"), edge="edge", thick=max(3, round(size * S.get("edge", .07)))))
    def tagged(s, rows, small=None, sign="dot"):
        """a small white rounded tag with a dark square and a sign in it"""
        S = s.S; f = face(S["font"], 40); w = max(text_size(r, f)[0] for r in rows); w = max(w, text_size(small, face(S["font"], 30))[0] if small else 0); h = 52 * len(rows) + (40 if small else 0) + 36; sq = 64; im = Image.new("RGBA", (w + sq + 66, max(h, sq + 28)), (255, 255, 255, 0)); d = ImageDraw.Draw(im); H_ = im.height; d.rounded_rectangle([0, 0, im.width - 1, H_ - 1], 14, fill=(*rgb(S["colours"].get("paper", "#FFFFFF")), 246)); y = H_ / 2; d.rounded_rectangle([16, y - sq / 2, 16 + sq, y + sq / 2], 10, fill=(*rgb(S["colours"]["ink"]), 255)); c = 16 + sq / 2; col = (*rgb(S["colours"]["accent"]), 255)
        if sign == "pin": d.ellipse([c - 14, y - 20, c + 14, y + 8], fill=col); d.polygon([(c - 12, y), (c + 12, y), (c, y + 22)], fill=col); d.ellipse([c - 5, y - 11, c + 5, y - 1], fill=(255, 255, 255, 255))
        elif sign == "sound": [d.arc([c - r - 6, y - r, c + r - 6, y + r], -50, 50, fill=col, width=5) for r in (10, 18, 26)]
        else: d.ellipse([c - 12, y - 12, c + 12, y + 12], outline=col, width=5)
        yy = (H_ - (52 * len(rows) + (36 if small else 0))) / 2
        for r in rows: d.text((sq + 40, yy + 26), r, font=f, anchor="lm", fill=(*rgb(S["colours"]["ink"]), 255)); yy += 52
        if small: d.text((sq + 40, yy + 14), small, font=face(S["font"], 30), anchor="lm", fill=(*rgb(S["colours"].get("second", "#A8433F")), 255))
        return np.array(im)
    def lay(s):
        e, S, W_ = s.e, s.S, s.bad.append; full = s.frame == "full"; bot = s.box2[3] if s.frame == "two" else s.box[3]; low, high = (1290, 420) if full else (bot + 120, s.box[1] - 110); minutes = s.n / FPS / 60
        for k, l in enumerate(e.get("lines") or [], 1):
            t = str(l.get("say", "")).strip(); need = max(1.6, .7 + .055 * len(t))
            if not t or len(t) > 60: W_(f"line {k}: {len(t)} letters; 1 to 60"); continue
            for n in S["never"]:
                if re.search(n, t, re.I): W_(f"line {k}: \"{t}\" has something this person never writes ({n})")
            q = s.span(l, f"line {k} \"{t}\"", need)
            if not q: continue
            im = s.written(t); hh = im.shape[0]; box = s.subject(q[0], q[1]) if full else None; want = l.get("place", "auto"); P = [low, high, 1000] if want in ("auto", "low") else [high, low, 1000] if want == "high" else [float(want) * H]
            free = [y for y in P if not box or not over([W / 2 - im.shape[1] / 2, y - hh / 2, W / 2 + im.shape[1] / 2, y + hh / 2], box)]
            if not free: free = [P[0]]; s.things_note = f"line {k} lies on the subject"; (W_ if want == "auto" else lambda x: None)(f"line {k} \"{t}\": at {l['at']} the subject takes every place for words; another second, or say \"place\": \"low\" if it may lie on it")
            clash = [r for r in s.things if r["what"] == "line" and r["f0"] < q[1] and r["f1"] > q[0]]
            if clash: W_(f"line {k}: it stands at the same time as \"{clash[0]['say']}\"")
            s.add("line", q[0], q[1], im, W / 2, free[0], t, S.get("arrive", "fade"))
        N = len(e.get("lines") or [])
        if minutes and N / minutes > S["limits"]["lines_a_minute"]: W_(f"{N} written lines in {s.n / FPS:.0f} s are more than this person's {S['limits']['lines_a_minute']} a minute")
        if e.get("title"):
            l = e["title"]; q = s.span(l, "title", 1.6)
            if q:
                T = l["say"] if isinstance(l["say"], list) else [l["say"]]; a = S.get("title", {}); im = shade(block(T[:1], S, a.get("size", 104), a.get("colour", "text"), a.get("font"), "edge", a.get("thick", 6), pad=(20, 4))) if S["line"] not in ("sage", "tag") else s.written(T[0], a.get("size", 84)); y = 420 if full else s.box[1] - (150 if s.frame == "whole" else 72); T = T if s.frame != "two" else T[:1]; s.add("title", q[0], q[1], im, W / 2 if l.get("side") != "left" else 70 + im.shape[1] / 2, y, " / ".join(T), "fade")
                if len(T) > 1: im2 = shade(block(T[1:2], S, a.get("size", 104) * .52, "text", a.get("font"), "edge", 4, pad=(20, 4))) if S["line"] not in ("sage", "tag") else block(T[1:2], S, 52, "text", "clean thin"); s.add("title", q[0], q[1], im2, W / 2 if l.get("side") != "left" else 70 + im2.shape[1] / 2, y + im.shape[0] / 2 + (14 if S["line"] not in ("sage", "tag") else 40), T[1], "fade", more=True)
        for k, l in enumerate(e.get("stamp") or [], 1):
            q = s.span(l, f"stamp {k}", 2)
            if q: im = block(l["say"], S, 40, "text", S.get("stamp_font", "courier"), ground="ink", alpha=.45, align="left", pad=(24, 14), gap=1.15); s.add("stamp", q[0], q[1], im, 40 + im.shape[1] / 2, s.box[3] - 30 - im.shape[0] / 2 if not full else 1360, " ".join(l["say"]), "fade")
        for k, l in enumerate(e.get("tag") or [], 1):
            q = s.span(l, f"tag {k}", 2)
            if q: im = s.tagged(wrap(l["say"], face(S["font"], 40), 700), l.get("small"), l.get("sign", "dot")); s.add("tag", q[0], q[1], im, 60 + im.shape[1] / 2, s.box[3] + 60 + im.shape[0] / 2 if not full else 1330, l["say"], "slide")
        c = e.get("count")
        if c:
            at = [(t, s.fr(t)[0]) for t in c["at"]]; [W_(f"count: second {t} is in none of the cuts") for t, f in at if f is None]; F = sorted(f for t, f in at if f is not None); last = 2.6 if c.get("final") else 0; end = s.n - round(last * FPS); first = min(F[0] - 45 if F else 0, 60); first = max(0, first); edges = [first] + F + [end]
            if F and F[-1] > end - 20: W_(f"count: it goes up at {c['at'][-1]}, too close to the final card (the last {last} s)")
            for k in range(len(edges) - 1):
                if edges[k + 1] <= edges[k]: continue
                im = shade(block([f"{c['name']}  {k + c.get('start', 0)}"], S, 58, "text", None, "edge", 5, align="right", pad=(10, 6)), 5, 3); s.add("count", edges[k], edges[k + 1], im, 1010 - im.shape[1] / 2 + 20, 1440 if full else s.box[3] - 60, f"{c['name']} {k}", "pop" if k else "fade", cut=k < len(edges) - 2)
            if c.get("final"): y = 1230; im = shade(block([c["final"]], S, 88, "text", None, "edge", 9, pad=(20, 4))); s.add("final", end, s.n, im, W / 2, y, c["final"], "pop"); im = shade(block([f"{c['name']}  {len(F) + c.get('start', 0)}"], S, 70, "text", None, "edge", 6, pad=(20, 4))); s.add("final", end + 6, s.n, im, W / 2, y + 112, f"{c['name']} {len(F)}", "pop")
        for k, l in enumerate(e.get("timer") or [], 1):
            q = s.span({"at": l["at"][0], "to": l["at"][1]}, f"timer {k}", 1.2)
            if q: s.add("timer", q[0], q[1], None, W - 120, (s.box[1] + 96), l.get("say", "hold"), "ring", secs=l["at"][1] - l["at"][0]); s.things[-1]["box"] = [W - 180, s.box[1] + 36, W - 60, s.box[1] + 156]
        for k, l in enumerate(e.get("trace") or [], 1):
            q = s.span({"at": l["at"][0], "to": l["at"][1]}, f"trace {k}", 1)
            if q: s.add("trace", q[0], q[1], None, 0, 0, l.get("draw", "upright line"), "trace", cut=q[2], it=l, k=k)
        for c in s.cuts:                                                       # the names of the two ways, on the pictures themselves
            for t, b in ((c.get("say"), s.at(c)), ((c.get("below") or {}).get("say"), s.box2)):
                if t: im = s.written(t, 46); s.add("name", c["f0"] + c["mix"], c["f0"] + c["n"], im, 28 + im.shape[1] / 2, b[1] + 26 + im.shape[0] / 2, t, "fade")
        if e.get("words"): s.captions(e["words"], e.get("fix") or {}, lambda c: 1330 if full else s.at(c)[3] + (56 if s.frame == "two" and c.get("below") else 110))
        n = sum(1 for r in s.things if r["what"] not in ("caption", "final", "name") and not r.get("more")) + sum(1 for c in s.cuts[1:]); s.events = n / minutes if minutes else 0
        if s.events > S["limits"]["events_a_minute"]: W_(f"{s.events:.0f} events a minute (joins and everything laid on it); this person's most is {S['limits']['events_a_minute']}")
        for r in s.things:
            if r["box"] and r["what"] not in ("name", "timer") and (r["box"][0] < 20 or r["box"][2] > W - 20 or r["box"][3] > 1600): W_(f"{r['what']} \"{r['say']}\" does not fit: it reaches from {r['box'][0]:.0f} to {r['box'][2]:.0f} across and down to {r['box'][3]:.0f}")
    def captions(s, words, fix, y):
        d = load(words) if isinstance(words, str) else words; T = [w if isinstance(w, dict) else {"w": w[0], "s": w[1], "e": w[2]} for w in (d if isinstance(d, list) else d["words"])]; fx = {plain(k): v for k, v in fix.items()}; G = []
        for c in s.cuts:
            g = []
            for w in T:
                if w["s"] < c["a"] - .05 or w["e"] > c["b"] + .1: continue
                t = fx.get(plain(w["w"]), w["w"]); tail = re.sub(r"[\w']+", "", w["w"][-1:]) if plain(w["w"]) in fx else ""
                if not t: continue
                if g and (w["s"] - g[-1]["e"] > .5 or len(" ".join(x["t"] for x in g)) + len(t) > 34 or re.search(r"[.?!]$", g[-1]["w"])): G.append((c, g)); g = []
                g.append({**w, "t": t + tail})
            if g: G.append((c, g))
        for i in range(len(G) - 1, 0, -1):                                     # a single word does not stand alone when its neighbour is near
            (c, g), (c0, g0) = G[i], G[i - 1]
            if c is c0 and (len(g) == 1 or len(g0) == 1) and g[0]["s"] - g0[-1]["e"] < 1.3 and len(" ".join(x["t"] for x in g0 + g)) <= 42 and not re.search(r"[.?!]$", g0[-1]["w"]): G[i - 1] = (c, g0 + g); del G[i]
        for i, (c, g) in enumerate(G):
            a = c["f0"] + round((g[0]["s"] - c["a"]) * FPS) - 2; b = c["f0"] + round((g[-1]["e"] - c["a"]) * FPS) + 14; nx = G[i + 1] if i + 1 < len(G) else None
            if nx: b = min(b, nx[0]["f0"] + round((nx[1][0]["s"] - nx[0]["a"]) * FPS) - 2)
            t = " ".join(x["t"] for x in g).strip(" ,"); im = block([t], {**s.S, "case": "as said"}, s.S.get("caption_size", 50), "text", s.S.get("caption_font", "clean"), pad=(16, 8)); s.add("caption", max(0, a), min(s.n, b), im, W / 2, y(c), t, "fade", quick=True)
    # ---- a spot followed through the pictures
    def follow(s, it, k):
        """each named spot, followed with optical flow from every second at which eyes named it, forward and back; where two agree it is sure -> {name: (points per frame, sure per frame)}"""
        if k in s.track: return s.track[k]
        if s.small is not None:                                                # quick stills: straight between the named seconds, not followed
            n = round((it["at"][1] - it["at"][0]) * FPS) + 1; T = it["at"][0] + np.arange(n) / FPS; s.track[k] = {m: (np.stack([np.interp(T, [q[0] for q in v], [q[j] for q in v]) for j in (1, 2)], 1), np.full(n, np.nan), []) for m, v in it["points"].items()}; return s.track[k]
        a, b = it["at"]; w, h = s.p["w"], s.p["h"]; n = round((b - a) * FPS) + 1; P = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in frames(s.raw, w, h, a, n)]; out = {}; n = len(P)
        for name, seeds in it["points"].items():
            seeds = [seeds] if not isinstance(seeds[0], (list, tuple)) else seeds; runs = []
            for t, x, y in seeds:
                i0 = clampi((t - a) * FPS, 0, n - 1); r = np.full((n, 3), np.nan); r[i0] = x * w, y * h, 0
                for step in (1, -1):
                    g = np.array([[x * w + dx, y * h + dy] for dx in (-7, 0, 7) for dy in (-7, 0, 7)], np.float32)[:, None]; base = np.array([x * w, y * h]); err = 0.; i = i0
                    while 0 <= i + step < n:
                        q, ok, _ = cv2.calcOpticalFlowPyrLK(P[i], P[i + step], g, None, winSize=(31, 31), maxLevel=3); back, ok2, _ = cv2.calcOpticalFlowPyrLK(P[i + step], P[i], q, None, winSize=(31, 31), maxLevel=3); e_ = np.hypot(*(back - g)[:, 0].T); good = (ok[:, 0] == 1) & (e_ < 1.5); mv = np.median((q - g)[:, 0][good] if good.sum() > 2 else (q - g)[:, 0], 0); err += 0. if good.sum() > 4 else 1.; base = base + mv; g = (g + mv).astype(np.float32); i += step; r[i] = base[0], base[1], err + abs(i - i0) * .02
                runs.append((i0, r))
            pts, sure = np.zeros((n, 2)), np.zeros(n)
            for i in range(n):
                q = [(abs(i - i0) + 1, r[i]) for i0, r in runs if not np.isnan(r[i][0])]; lo = max((x for x in runs if x[0] <= i), key=lambda x: x[0], default=None); hi = min((x for x in runs if x[0] >= i), key=lambda x: x[0], default=None)
                if lo and hi and lo[0] != hi[0]: u = (i - lo[0]) / (hi[0] - lo[0]); A, B = lo[1][i], hi[1][i]; pts[i] = A[:2] * (1 - u) + B[:2] * u; sure[i] = np.hypot(*(A[:2] - B[:2]))
                else: A = (lo or hi)[1][i]; pts[i] = A[:2]; sure[i] = np.nan
            for j in (0, 1): pts[:, j] = np.convolve(np.pad(pts[:, j], 3, "edge"), np.ones(7) / 7, "valid")
            out[name] = (pts / (w, h), sure, [(i0, r) for i0, r in runs])
        s.track[k] = out; return out
    def draw_trace(s, img, r, f):
        it, c = r["it"], r["cut"]; T = s.follow(it, r["k"]); i = min(f - r["f0"], len(next(iter(T.values()))[0]) - 1); t = it["at"][0] + i / FPS; u = ease((f - r["f0"]) / 18, "soft") * ease((r["f1"] - f) / 10, "soft"); L = np.zeros((*img.shape[:2], 4), np.uint8); col = (*rgb(s.S["colours"].get("trace", s.S["colours"]["accent"])), 255); dim = (*rgb(s.S["colours"].get("trace soft", s.S["colours"]["accent"])), 190); I = lambda p: (int(round(p[0] * 8)), int(round(p[1] * 8)))
        at = {n: s.place(c, t, *T[n][0][i]) for n in T}
        if "wrist" in at and "shoulder" in at:
            x, y = at["wrist"]; sx, sy = at["shoulder"]; top = min(sy, y) - 70; top = y + (top - y) * ease((f - r["f0"]) / 24, "soft"); yy = y
            while yy > top: cv2.line(L, I((x, yy)), I((x, max(top, yy - 13))), col, 3, cv2.LINE_AA, 3); yy -= 21
            cv2.line(L, I((x, sy)), I((sx, sy)), col, 3, cv2.LINE_AA, 3); path = [s.place(c, it["at"][0] + j / FPS, *T["shoulder"][0][j]) for j in range(0, i + 1, 2)]
            if len(path) > 1: cv2.polylines(L, [np.array([I(p) for p in path], np.int32)], False, dim, 2, cv2.LINE_AA, 3)
        for n, p in at.items(): cv2.circle(L, I(p), 11 * 8, col, 3, cv2.LINE_AA, 3); cv2.circle(L, I(p), 3 * 8, col, -1, cv2.LINE_AA, 3)
        paste(img, L, 0, 0, u)
    # ---- the picture
    def ground(s):
        g = np.full((H, W, 3), rgb(s.S["colours"]["ground"])[::-1], np.uint8); return g
    def on(s, img, f):
        for r in s.things:
            if not r["f0"] <= f < r["f1"]: continue
            k, m = f - r["f0"], r["f1"] - f; how = r["how"]
            if how == "trace": s.draw_trace(img, r, f); continue
            if how == "ring":
                R = 50; L = np.zeros((*img.shape[:2], 4), np.uint8); col = (*rgb(s.S["colours"].get("trace", s.S["colours"]["text"])), 255); cx, cy = int(r["cx"]), int(r["cy"]); cv2.circle(L, (cx, cy), R + 8, (12, 16, 14, 150), -1, cv2.LINE_AA); cv2.circle(L, (cx, cy), R, (*col[:3], 90), 3, cv2.LINE_AA); part = k / max(1, r["f1"] - r["f0"] - 1); cv2.ellipse(L, (cx, cy), (R, R), -90, 0, 360 * part, col, 5, cv2.LINE_AA); paste(img, L, 0, 0, ease(k / 8) * ease(m / 8)); put(img, block([str(int(k / FPS + .001))], s.S, 50, "text", pad=(4, 0)), cx, cy, alpha=ease(k / 8) * ease(m / 8)); continue
            al = 1. if r.get("cut") and m <= 8 else ease(m / (4 if r.get("quick") else 8), "soft"); al *= ease((k + 1) / (4 if r.get("quick") else 9), "soft") if how != "pop" else 1.; z, dx = 1., 0.
            if how == "pop": z = .7 + .3 * ease(k / 9, "back")
            if how == "slide": dx = -(1 - ease(k / 16, "soft")) * 120 - (1 - ease(m / 14, "soft")) * 120
            put(img, r["img"], r["cx"] + dx, r["cy"], z, 0, al)
        return img
    def stills_of(s, c, a, n):
        """the pictures of a cut from its frame a on, laid out"""
        def src(t0, second):
            b = s.box2 if second else s.box; ow, oh = b[2] - b[0], b[3] - b[1]
            if s.small is not None:
                for i in range(n): t = t0 + (a + i) / FPS; q = s.small[str(clampi((t - s.seen["from"]) * s.seen["rate"], 0, len(s.seen["db"]) - 1))]; im = cv2.imdecode(q, 1); v = s.view(c, t); hh, ww = im.shape[:2]; yield cv2.resize(im[int(v[1] * hh):max(int(v[1] * hh) + 2, int(v[3] * hh)), int(v[0] * ww):max(int(v[0] * ww) + 2, int(v[2] * ww))], (ow, oh), interpolation=cv2.INTER_CUBIC)
                return
            if s.frame != "full" or (not s.where and c.get("closer", 1) == 1 and abs(s.p["w"] / s.p["h"] - W / H) < .01) or (c.get("closer", 1) == 1 and abs(s.p["w"] / s.p["h"] - W / H) < .01): yield from frames(s.raw, ow, oh, t0 + a / FPS, n, hdr=s.p["hdr"]); return
            for i, im in enumerate(frames(s.raw, s.p["w"], s.p["h"], t0 + a / FPS, n, hdr=s.p["hdr"])):
                v = s.view(c, t0 + (a + i) / FPS); M = np.float64([[ow / ((v[2] - v[0]) * s.p["w"]), 0, -v[0] * s.p["w"] * ow / ((v[2] - v[0]) * s.p["w"])], [0, oh / ((v[3] - v[1]) * s.p["h"]), -v[1] * s.p["h"] * oh / ((v[3] - v[1]) * s.p["h"])]]); yield cv2.warpAffine(im, M, (ow, oh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        A = src(c["a"], False); B = src(c["below"]["at"][0], True) if s.frame == "two" and c.get("below") else None; hold = None; blen = round((c["below"]["at"][1] - c["below"]["at"][0]) * FPS) if B else 0
        for i in range(n):
            im = next(A, None)
            if im is None: return
            if s.frame == "full": yield im.copy(); continue
            g = s.ground(); b = s.at(c); fl = s.S["frame_line"]; g[b[1]:b[3], b[0]:b[2]] = im
            if fl: cv2.rectangle(g, (fl // 2, b[1]), (W - fl // 2 - 1, b[3] - 1), rgb(s.S["colours"]["text"])[::-1], fl)
            if B:
                q = next(B, None) if a + i < blen else None; hold = q if q is not None else hold       # the shorter one stands on its last picture
                if hold is not None: b = s.box2; g[b[1]:b[3], b[0]:b[2]] = hold
            yield g
    def picture(s, f):
        """one finished picture"""
        L = [c for c in s.cuts if c["f0"] <= f < c["f0"] + c["n"]]; im = None
        for c in L: q = next(s.stills_of(c, f - c["f0"], 1), None); im = q if im is None else im if q is None else cv2.addWeighted(q, u, im, 1 - u, 0) if (u := ease((f - c["f0"] + 1) / (c["mix"] + 1), "sine")) < 1 else q
        return s.on(s.close_down(im if im is not None else s.ground(), f), f)
    def close_down(s, im, f):
        end = s.S.get("end", "cut"); k = s.n - f
        if end == "dark" and k < 30: im = (im * (k / 30)).astype(np.uint8)
        if s.S.get("begin") == "dark" and f < 20: im = (im * ((f + 1) / 20)).astype(np.uint8)
        return im
    def sounds(s):
        x = sound(s.raw, SR, 2); out = np.zeros((round(s.n / FPS * SR) + SR, 2), np.float32); o = s.e.get("sound") or {}
        if not len(x) or o.get("mute"): return None
        for i, c in enumerate(s.cuts):
            q = JOIN["soft"] if c["mix"] < 4 else c["mix"]; ov = max(c["mix"], 4) / FPS; nx = s.cuts[i + 1] if i + 1 < len(s.cuts) else None; ovn = max(nx["mix"], 4) / FPS if nx else .15; extra = (4 / FPS if nx and nx["mix"] < 4 else 0); a, n = round(c["a"] * SR), round((c["n"] / FPS + extra) * SR); p = x[a:a + n].copy(); k = round(ov * SR); m = round(ovn * SR)
            if len(p) <= k + m: continue
            r = np.sin(np.linspace(0, np.pi / 2, k))[:, None]; p[:k] *= r if i else np.linspace(0, 1, k)[:, None]; r2 = np.cos(np.linspace(0, np.pi / 2, m))[:, None]; p[-m:] *= r2; t = round(c["f0"] / FPS * SR); out[t:t + len(p)] += p[:max(0, len(out) - t)]
        out = out[:round(s.n / FPS * SR)]; g = 10 ** (float(o.get("lift", 0)) / 20); pk = float(np.abs(out).max()) * g; s.gain = 20 * math.log10(g * (min(1, .84 / pk) if pk > 0 else 1)); out *= 10 ** (s.gain / 20); k = round(.5 * SR)
        if s.S.get("end") == "dark": out[-round(SR):] *= np.linspace(1, 0, round(SR))[:, None]
        return out
    def told(s):
        T = [f"{s.n / FPS:.1f} s, {len(s.cuts)} pictures, {s.events:.1f} events a minute, frame {s.frame}, skin {s.S['name']}", "PICTURES: in the short | raw seconds | how it comes in | why"]
        for c in s.cuts: T.append(f"{c['f0'] / FPS:5.1f} - {(c['f0'] + c['n']) / FPS:5.1f} | {c['a']:g} - {c['b']:g} | {c.get('join', 'cut') if c['k'] > 1 else 'begins'} | {c.get('why', '')}" + (f" | closer {c['closer']}" if c.get("closer") else "") + (f" | below: {c['below']['at']}" if c.get("below") else ""))
        o = [r for r in s.things if r["what"] != "caption" and not r.get("more")]
        if o: T += ["LAID ON IT"] + [f"{r['f0'] / FPS:5.1f} - {r['f1'] / FPS:5.1f} | {r['what']} | {r['say']}" for r in sorted(o, key=lambda r: r["f0"])]
        w = [r["say"] for r in s.things if r["what"] in ("line", "title", "tag") and not r.get("more")]
        if w: T += ["THE EDITOR'S WORDS, put into this person's mouth; nobody said or wrote them. To be approved:"] + [f"- {x}" for x in w]
        for k, t in s.track.items():
            for n, (p, q, _) in t.items(): m = q[~np.isnan(q)]; T.append(f"FOLLOWED {n}: " + (f"followed from both sides it differs by {np.median(m) / s.p['w'] * 100:.1f}% of the picture's width in the middle, {m.max() / s.p['w'] * 100:.1f}% at most" + (" - NOT STEADY" if m.max() / s.p["w"] > .03 else "") if len(m) else "only named at one second: not checked"))
        return "\n".join(T)

def film(e, to):
    s = Plan(e)
    if s.bad: raise Wrong("\nWRONG: ".join(s.bad))
    for x in (to, to[:-4] + ".places.txt", to[:-4] + ".sheet.jpg", to[:-4] + ".check.txt"): os.path.isfile(x) and os.remove(x)
    for r in s.things: r["what"] == "trace" and s.follow(r["it"], r["k"])
    x = s.sounds(); wv = to[:-4] + ".wav"; x is not None and wav(wv, x); G = {}; small = []; tmp = to[:-4] + ".part.mp4"
    with Film(tmp, sound=wv if x is not None else None) as o:
        for f in range(s.n):
            im = None
            for i, c in enumerate(s.cuts):
                if not c["f0"] <= f < c["f0"] + c["n"]: continue
                if i not in G: G[i] = s.stills_of(c, f - c["f0"], c["n"] - (f - c["f0"]))
                q = next(G[i], None); q = q if q is not None else c.get("_last"); c["_last"] = q
                if q is None: continue
                u = ease((f - c["f0"] + 1) / (c["mix"] + 1), "sine") if c["mix"] else 1.; im = q if im is None or u >= 1 else cv2.addWeighted(q, u, im, 1 - u, 0)
            im = s.on(s.close_down(im if im is not None else s.ground(), f), f); o.add(im)
            if f % FPS == 15: small.append((f, cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA)))
    os.path.isfile(wv) and os.remove(wv); most = float(e.get("mb", 24)); mb = os.path.getsize(tmp) / 1e6
    if mb > most:                                                              # grass, chips and water make huge files: written once more, to fit a phone
        t2 = to[:-4] + ".part2.mp4"; kb = int(most * .92 * 8000 / (s.n / FPS)) - 160; r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", tmp, "-c:v", "libx264", "-preset", "medium", "-threads", "6", "-b:v", f"{kb}k", "-maxrate", f"{int(kb * 1.25)}k", "-bufsize", f"{kb * 2}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", t2], capture_output=True, text=True, **QUIET)
        if r.returncode: raise Wrong("the film could not be made smaller: " + r.stderr[:200])
        os.replace(t2, tmp)
    os.replace(tmp, to); q = probe(to); t = s.told()
    with open(to[:-4] + ".places.txt", "w", encoding="utf-8") as h: h.write(t + "\n")
    sheet([p for _, p in small], [f"{f / FPS:.1f} s" for f, _ in small], to[:-4] + ".sheet.jpg", 10, 190); c = after(s, to, [p for _, p in small])
    with open(to[:-4] + ".check.txt", "w", encoding="utf-8") as h: h.write(c + "\n")
    print(t); print(c); print(f"DONE {to}: {q['long']:.1f} s, {q['w']}x{q['h']}, {os.path.getsize(to) / 1e6:.1f} MB, sound {'yes, changed by %+.0f dB' % s.gain if x is not None else 'none'}")
def after(s, to, small):
    """the finished film by numbers. It does not see whether it is good, nor whether a written line is true"""
    T, q = [], probe(to); add = lambda ok, a: T.append(("ok    " if ok else "FAULT ") + a); add(abs(q["long"] - s.n / FPS) < .15, f"length {q['long']:.1f} s, planned {s.n / FPS:.1f}"); dark = [i for i, p in enumerate(small[1:-1], 1) if p[60:400].mean() < 12]; add(not dark, "no black stretch" if not dark else f"black at {dark} s")
    if q["sound"]: L = levels(sound(to, 16000), 16000, .1, .1); m = float(np.median(L)); add(L.max() < -.3, f"loudest {L.max():.0f} dB, middle {m:.0f} dB"); m < -50 and T.append(f"LOOK  the film is nearly silent ({m:.0f} dB): on a phone nothing is heard")
    J = [c for c in s.cuts[1:]]
    if q["sound"] and J: j = [float(abs(L[clampi((c["f0"] / FPS + .5) * 10, 0, len(L) - 1)] - L[clampi((c["f0"] / FPS - .4) * 10, 0, len(L) - 1)])) for c in J]; T.append(f"{'LOOK ' if max(j) > 14 else 'ok   '} the place's sound changes by at most {max(j):.0f} dB at a join")
    for c in s.cuts:
        g = [k for k in range(int(c["f0"] / FPS) + 1, int((c["f0"] + c["n"]) / FPS) - 1) if k + 1 < len(small)]; mv = [float(cv2.absdiff(small[k], small[k + 1]).mean()) for k in g]
        if mv and max(mv) < .8 and len(g) > 4: T.append(f"LOOK  picture {c['k']}: nearly nothing moves in it for {len(g)} s")
    if s.frame == "full" and s.where:
        for r in s.things:
            if r["what"] in ("line", "title", "count", "final") and (b := s.subject(r["f0"], r["f1"])) and r["box"] and over(b, r["box"]) > .12 * area(r["box"]): T.append(f"LOOK  {r['what']} \"{r['say']}\" lies partly on the subject at {r['f0'] / FPS:.1f} s")
    T.append("Not looked at by code: whether a written line is true or funny, whether the move is whole, how the sound is."); return "\n".join(T)
def look(e, to):
    s = Plan(e)
    if s.bad: raise Wrong("\nWRONG: ".join(s.bad))
    if "--quick" in sys.argv:
        if not s.seen: raise Wrong("quick stills want \"seen\", the folder of eyes.py")
        s.small = np.load(os.path.join(e["seen"], "pics.npz"))
    F = {}
    for c in s.cuts: F[c["f0"] + c["mix"] + 3] = f"in {c['a']:g}"; F[c["f0"] + c["n"] - 8 - (next((q["mix"] for q in s.cuts if q["k"] == c["k"] + 1), 0))] = f"out {c['b']:g}"
    for r in s.things: F[(r["f0"] + r["f1"]) // 2] = f"{r['what']}: {r['say'][:18]}"
    K = sorted(F)[:40]; sheet([s.picture(f) for f in K], [f"{f / FPS:.1f} {F[f]}" for f in K], to, 8, 230); print(s.told()); print(f"DONE {len(K)} stills -> {to}")
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); v = sys.argv[1:]
    try:
        e = load(v[1])
        if v[0] == "check":
            s = Plan(e)
            if s.bad: raise Wrong("\nWRONG: ".join(s.bad))
            print(s.told())
        elif v[0] == "look": look(e, v[2])
        elif v[0] == "film": film(e, v[2])
        else: raise Wrong("check, look or film")
    except (Wrong, IndexError, KeyError, OSError, ValueError, TypeError) as x: print("WRONG:", f"{x}" if isinstance(x, Wrong) else f"{type(x).__name__}: {x}"); sys.exit(1)
