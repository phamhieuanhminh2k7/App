# find: code finds the things on screen, an agent chooses among them. Models are poor at pixel boxes and good at choosing among
# numbered options, so this gives every text on a frame (lines and blocks, with their words and boxes, by Windows' own OCR on this PC)
# and the plain panels (chat strips, cards, bubbles) by image processing; over a stretch it follows each text in time (first second it
# is readable, how long it stays, where it is then). One call answers "where and when is message X".
#   python engine/find.py <video|image> [--at s | --from a --to b] [--words "..."] [--every 0.5] [--picture out.jpg]
# Needs the pip package winrt (winrt-runtime + winrt-Windows.Media.Ocr and its few small companions, about 350 KB; no model download).
# Nothing leaves the PC. A stretch is read at `every` seconds (0.5 by default: about 0.2 s a frame); results are kept in cache/find/.
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import places, sys, re, io, json, glob, time, asyncio, hashlib, subprocess, tempfile, shutil, difflib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CACHE = os.path.join(places.STATE, "find")

# ---------- text (Windows.Media.Ocr) ----------
_engine = None
def _ocr_engine():
    global _engine
    if _engine is None:
        from winrt.windows.media.ocr import OcrEngine
        _engine = OcrEngine.try_create_from_user_profile_languages()
        if _engine is None: raise RuntimeError("Windows has no OCR language installed")
    return _engine
async def _recognize(im):
    from winrt.windows.graphics.imaging import SoftwareBitmap, BitmapPixelFormat, BitmapAlphaMode
    from winrt.windows.storage.streams import DataWriter
    im = im.convert("RGBA"); W, H = im.size; w = DataWriter(); w.write_bytes(im.tobytes())
    bmp = SoftwareBitmap.create_copy_from_buffer(w.detach_buffer(), BitmapPixelFormat.RGBA8, W, H, BitmapAlphaMode.PREMULTIPLIED)
    return await _ocr_engine().recognize_async(bmp)
def ocr(im):
    """the text of one picture -> [{"text", "box": [x0, y0, x1, y1], "h": line height, "words": [{"text", "box"}]}], in the picture's pixels.
    Small pictures are read at double size (Windows' OCR wants letters of 20 px and more)."""
    s = 2 if max(im.size) < 1400 else 1
    big = im.resize((im.size[0] * s, im.size[1] * s), Image.LANCZOS) if s > 1 else im
    r = asyncio.run(_recognize(big)); out = []
    for L in r.lines:
        W = [{"text": w.text, "box": [int(w.bounding_rect.x / s), int(w.bounding_rect.y / s), int((w.bounding_rect.x + w.bounding_rect.width) / s), int((w.bounding_rect.y + w.bounding_rect.height) / s)]} for w in L.words]
        if not W: continue
        box = [min(w["box"][0] for w in W), min(w["box"][1] for w in W), max(w["box"][2] for w in W), max(w["box"][3] for w in W)]
        out.append({"text": L.text, "box": box, "h": box[3] - box[1], "words": W})
    return out

def ocr2(im):
    """a small part read at double size"""
    r = ocr(im.resize((im.size[0] * 2, im.size[1] * 2), Image.LANCZOS)) if max(im.size) >= 700 else ocr(im)
    if max(im.size) < 700: return r
    h = lambda b: [b[0] // 2, b[1] // 2, b[2] // 2, b[3] // 2]
    return [{**L, "box": h(L["box"]), "h": L["h"] // 2, "words": [{**w, "box": h(w["box"])} for w in L["words"]]} for L in r]

# ---------- panels (image processing) ----------
def panels(im, min_area=0.004, max_area=0.5):
    """plain flat areas that hold things: light strips (chat lines, cards, bubbles) and dark ones (label boxes) -> [{"box", "tone"}].
    A panel is a connected flat area that fills most of its bounding box; whole-screen backgrounds are left out."""
    a = np.asarray(im.convert("RGB").resize((im.size[0] // 2, im.size[1] // 2)), dtype=np.int16); H, W = a.shape[:2]; out = []
    mx, mn = a.max(2), a.min(2)
    for tone, mask in (("light", (mn > 222) & (mx - mn < 28)), ("dark", (mx < 40) & (mx - mn < 20))):
        mask = ndimage.binary_closing(mask, np.ones((5, 5)))
        lab, n = ndimage.label(mask)
        for k, sl in enumerate(ndimage.find_objects(lab)):
            if sl is None: continue
            y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop; area = (y1 - y0) * (x1 - x0)
            if area < min_area * H * W or area > max_area * H * W or (y1 - y0) < 10 or (x1 - x0) < 30: continue
            fill = (lab[sl] == k + 1).mean()
            if fill < 0.55: continue
            out.append({"box": [x0 * 2, y0 * 2, x1 * 2, y1 * 2], "tone": tone, "fill": round(float(fill), 2)})
    return out

# ---------- blocks: text grouped by panel or by nearness ----------
def _inside(b, P, pad=4): return P[0] - pad <= (b[0] + b[2]) / 2 <= P[2] + pad and P[1] - pad <= (b[1] + b[3]) / 2 <= P[3] + pad
def _union(B): return [min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B)]
def _area(b): return max(0, b[2] - b[0]) * max(0, b[3] - b[1])
def iou(a, b):
    i = _area([max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])]); return i / ((_area(a) + _area(b) - i) or 1)
def _content(im, P, T):
    """inside a panel: the text plus whatever is not the panel's colour beside it (an avatar, an icon), without the empty rest of the strip"""
    a = np.asarray(im.convert("L").crop(tuple(P)), dtype=np.int16); bg = np.median(a); busy = (np.abs(a - bg) > 40).mean(0) > 0.04
    x0, x1 = T[0] - P[0], T[2] - P[0]; gap = 0
    while x0 > 0 and gap < 24: x0 -= 1; gap = 0 if busy[x0] else gap + 1
    x0 += gap; gap = 0
    while x1 < len(busy) - 1 and gap < 24: x1 += 1; gap = 0 if busy[x1] else gap + 1
    x1 -= gap; return [P[0] + max(0, x0), P[1], P[0] + min(len(busy), x1), P[3]]
def blocks(im, lines=None, pans=None):
    """the numbered candidates of one picture: each block of text with its box (the panel it sits in, or its lines with a margin),
    its tight box (text + avatar, not the empty strip), its lines and words"""
    lines = ocr(im) if lines is None else lines; pans = panels(im) if pans is None else pans; W, H = im.size; groups = {}
    for p in pans:                                                              # each light strip read once more alone, larger: short words ("gg") and
        P = p["box"]                                                            # outlined names are missed in the whole frame
        if p["tone"] != "light" or P[3] - P[1] > 240: continue
        for L in ocr2(im.crop(tuple(P))):
            L = {**L, "box": [L["box"][0] + P[0], L["box"][1] + P[1], L["box"][2] + P[0], L["box"][3] + P[1]], "words": [{**w, "box": [w["box"][0] + P[0], w["box"][1] + P[1], w["box"][2] + P[0], w["box"][3] + P[1]]} for w in L["words"]]}
            if L["h"] >= 10 and not any(iou(L["box"], M["box"]) > 0.3 or _inside(L["box"], M["box"], 0) or (norm(L["text"]) == norm(M["text"]) and _inside(M["box"], P)) for M in lines): lines.append(L)
    for L in lines:
        holder = [k for k, p in enumerate(pans) if _inside(L["box"], p["box"])]
        if holder: groups.setdefault(("p", min(holder, key=lambda k: _area(pans[k]["box"]))), []).append(L)
        else: groups.setdefault(("t", len(groups)), []).append(L)
    loose = [g for k, g in groups.items() if k[0] == "t"]; merged = []                # loose lines: join a line to the block just above it when close
    for g in sorted(loose, key=lambda g: g[0]["box"][1]):
        L = g[0]; host = next((m for m in merged if 0 <= L["box"][1] - m[-1]["box"][3] < 0.9 * max(L["h"], m[-1]["h"]) and abs(L["box"][0] - m[-1]["box"][0]) < 2 * L["h"] and abs(L["h"] - m[-1]["h"]) < 0.5 * L["h"]), None)
        (host.append(L) if host else merged.append([L]))
    out = []
    for key, g in [(k, g) for k, g in groups.items() if k[0] == "p"] + [(("t", n), g) for n, g in enumerate(merged)]:
        g = sorted(g, key=lambda L: (L["box"][1], L["box"][0])); T = _union([L["box"] for L in g]); h = max(L["h"] for L in g)
        if key[0] == "p": P = pans[key[1]]["box"]; box, tight, kind = P, _content(im, P, T), "panel"
        else: m = int(0.35 * h) + 4; box = [max(0, T[0] - m), max(0, T[1] - m), min(W, T[2] + m), min(H, T[3] + m)]; tight, kind = box, "text"
        out.append({"kind": kind, "box": box, "tight": tight, "text": " / ".join(L["text"] for L in g), "lines": g})
    out.sort(key=lambda b: (b["box"][1] // 20, b["box"][0])); [b.update(n=k + 1) for k, b in enumerate(out)]
    return out

# ---------- matching words to what is on screen ----------
FIX = str.maketrans({"0": "o", "@": "o", "1": "l", "|": "l", "5": "s", "$": "s"})
def norm(t): return re.sub(r"[^a-z0-9 ]+", "", str(t).lower().translate(FIX).replace("ı", "i")).split()
def _sim(a, b): return difflib.SequenceMatcher(None, " ".join(a), " ".join(b)).ratio()
def match(words, blk):
    """how well the words match this block: (score 0..1, box of the matched words, the matched line). Tries the whole block, each line
    and each run of words (so 'I lit saw coral' inside a longer line gives the box of those words only)"""
    q = norm(words); best = (0.0, None, None)
    if not q: return best
    full = norm(blk["text"].replace(" / ", " "))
    s = _sim(q, full); best = max(best, (s, blk["box"], None), key=lambda x: x[0])
    W = [(norm(w["text"]), w["box"], L) for L in blk["lines"] for w in L["words"]]                # every word of the block in reading order:
    for i in range(len(W)):                                                     # a run may go over two lines (a name and its message)
        for j in range(i + 1, min(len(W), i + len(q) + 3) + 1):
            s = _sim(q, [t for x in W[i:j] for t in x[0]])
            if s > best[0] + 1e-6: best = (s, _union([x[1] for x in W[i:j]]), W[i][2])
    return best
def lookup(words, cands, at_least=0.72):
    """the candidate that holds these words -> (candidate, score, words box) or (None, best score, None)"""
    best = (None, 0.0, None); typing = [c["box"] for c in cands if "send" in norm(c["text"])]     # the box one types in holds no sent message
    for c in cands:
        if any(_inside(c["box"], b, 4) for b in typing): continue
        s, box, L = match(words, c)
        if s > best[1]: best = (c, s, box)
    return best if best[1] >= at_least else (None, best[1], None)

# ---------- a found thing -> the box to cut (the layout rules the formats' flagship videos follow) ----------
def chatlike(c):
    """a chat message's strip: a long, low, light panel (not a vote card, a button or a whole window)"""
    P = c["box"]; w, h = P[2] - P[0], P[3] - P[1]
    return c.get("kind") == "panel" and 40 <= h <= 220 and (w >= 5 * h or (w >= 800 and w >= 3 * h)) and len(c.get("lines") or []) <= 4      # a vote card is about 4.5 times as wide as tall (500 px), a chat row 6-9 times (900+ px)
def chat_card(c, size, cands=()):
    """the box of one chat message: from just before the speaker's avatar to just after the last letter (or the other way round
    for one's own message), the strip's height with the avatar's hat above it; the empty rest of the strip is left out"""
    W, H = size; P, T = c["box"], c["tight"]; h = P[3] - P[1]
    if (T[0] + T[2]) / 2 > (P[0] + P[2]) / 2 and T[0] - P[0] > 2 * h:      # one's own message: the avatar at the right end of the strip
        return [max(0, T[0] - int(0.16 * h)), max(0, P[1] - int(0.11 * h)), min(W, P[2] + 8), min(H, P[3] + 3)]
    col = min([o["box"][0] for o in cands if o is not c and chatlike(o) and abs(o["box"][0] - P[0]) < 2 * h] + [P[0]])     # an avatar hides the strip's left end: the column's edge
    x0 = min(T[0] - int(0.12 * h), max(col - 6, T[0] - int(1.6 * h)))
    return [max(0, x0), max(0, P[1] - int(0.11 * h)), min(W, T[2] + int(0.16 * h), P[2] + 8), min(H, P[3] + 3)]
def card(c, words_box=None, rule="strip", size=(1920, 1080), cands=()):
    """rule "words": only the matched words with a margin; "strip": the whole strip or block; "card": a chat card as the pov_meme
    flagship cut it (avatar + words, at least 520 px wide, from the avatar's side, the strip's height)"""
    W, H = size
    if rule == "words" and words_box: wb = words_box; m = int(0.45 * (wb[3] - wb[1])); return [max(0, wb[0] - m), max(0, wb[1] - m), min(W, wb[2] + m), min(H, wb[3] + m)]
    if rule in ("card", "strip") and c["kind"] == "panel" and chatlike(c):
        return chat_card(c, size, cands)                                    # a chat message: avatar, name and words, never the empty rest of the strip
    if rule == "card" and c["kind"] == "panel":
        P, Tt = c["box"], c["tight"]; right = (Tt[0] + Tt[2]) / 2 > (P[0] + P[2]) / 2 and Tt[0] - P[0] > 200; wdt = max(520, Tt[2] - Tt[0] + 40)
        col = min([o["box"][0] for o in cands if o["kind"] == "panel" and o["box"][2] - o["box"][0] > 0.8 * (P[2] - P[0])] + [P[0], Tt[0]])     # the chat column's left edge (avatars overhang the strip)
        x0, x1 = (Tt[2] + 34 - wdt, Tt[2] + 34) if right else (col - 8, col - 8 + max(wdt, Tt[2] + 40 - col))
        return [max(0, x0), max(0, P[1] - 14), min(W, x1), min(H, P[3] + 8)]
    if rule == "card":                                                          # words without a strip (a dead player's grey line): its name just above joins it
        B = list(c["box"]); h = max(L["h"] for L in c["lines"])
        for o in cands:
            if o is not c and -h < B[1] - o["box"][3] < 0.8 * h + 10 and o["box"][1] < B[1] and abs(o["box"][0] - B[0]) < 3 * h and o["box"][3] - o["box"][1] < 3 * h: B = _union([B, o["box"]])
        col = min([o["box"][0] for o in cands if o["kind"] == "panel" and o["box"][2] - o["box"][0] > 600] + [B[0]])
        return [max(0, col - 8), max(0, B[1] - 10), min(W, max(col - 8 + 520, B[2] + 30)), min(H, B[3] + 14)]
    if c["kind"] == "panel": P = c["box"]; return [max(0, P[0] - 4), max(0, P[1] - 4), min(W, P[2] + 4), min(H, P[3] + 4)]
    return list(c["box"])
def cut(f, words, t, rule="strip", around=(-3, 4), alt=None):
    """the cut-out of a message near second t: {"hold", "crop", "text", "moved"} or None. Keeps t when the words are readable then,
    else the nearest readable second in t+around. alt: other words to try (the line without its speaker's name)"""
    def steady(w, t0):
        """the words at t0, and still in the same place 0.12 s before and after (not sliding in or scrolling) -> (second, frame, block, words box)"""
        for k in range(4):
            tt = round(t0 + 0.3 * k, 2); d = at(f, tt); c, s, wb = lookup(w, d["cands"])
            if not c: return None
            near = [lookup(w, at(f, round(tt + e, 2))["cands"]) for e in (-0.12, 0.12)]
            if all(x[0] and iou(x[0]["box"], c["box"]) > 0.9 for x in near): return tt, d, c, wb
        return tt, d, c, wb
    for w in [x for x in (words, alt) if x]:
        r = steady(w, t)
        if r: tt, d, c, wb = r; return {"hold": tt, "crop": card(c, wb, rule, d["size"], d["cands"]), "text": c["text"], "moved": round(tt - t, 2)}
    for w in [x for x in (words, alt) if x]:
        r = find(f, w, max(0, t + around[0]), t + around[1])
        if r["found"]:
            r = steady(w, r["at"])
            if r: tt, d, c, wb = r; return {"hold": tt, "crop": card(c, wb, rule, d["size"], d["cands"]), "text": c["text"], "moved": round(tt - t, 2)}
    return None

# ---------- frames of a video ----------
def _key(f, *p): st = os.stat(f); return hashlib.md5(f"{os.path.abspath(f)}|{st.st_size}|{int(st.st_mtime)}|{p}".encode()).hexdigest()[:16]
def frame(f, t):
    if f.lower().endswith((".png", ".jpg", ".jpeg", ".bmp", ".webp")): return Image.open(f).convert("RGB")
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{t:.3f}", "-i", f, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True)
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")
def frames(f, a, b, every=0.5):
    """the video from a to b, one frame each `every` seconds -> [(second, Image)] in one ffmpeg run"""
    import safe; d = safe.tmpdir("find_")
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", f, "-vf", f"fps=1/{every}", os.path.join(d, "%04d.png")], check=True)
        return [(round(a + k * every, 2), Image.open(p).convert("RGB")) for k, p in enumerate(sorted(glob.glob(os.path.join(d, "*.png"))))]
    finally: shutil.rmtree(d, ignore_errors=True)
def at(f, t=0.0):
    """the numbered candidates of one frame (kept in cache/find/)"""
    os.makedirs(CACHE, exist_ok=True); c = os.path.join(CACHE, _key(f, round(t, 2)) + ".json")
    import safe; t = max(0.0, t)
    if os.path.exists(c):
        d = safe.read_json(c)                                                 # a broken entry (killed mid-write) is read again from the video
        if isinstance(d, dict) and "cands" in d: return d
    im = frame(f, t); B = blocks(im); d = {"file": f, "t": round(t, 2), "size": list(im.size), "cands": B}
    safe.write_json(c, d, indent=None); return d
def stretch(f, a, b, every=0.5):
    """every frame of a stretch read (kept in cache/find/): [{"t", "size", "cands"}]"""
    os.makedirs(CACHE, exist_ok=True); c = os.path.join(CACHE, _key(f, round(a, 2), round(b, 2), every) + ".json")
    import safe; a = max(0.0, a)
    if os.path.exists(c):
        o = safe.read_json(c)
        if isinstance(o, list): return o
    out = [{"t": t, "size": list(im.size), "cands": blocks(im)} for t, im in frames(f, a, b, every)]
    safe.write_json(c, out, indent=None)
    for t_ in out: safe.write_json(os.path.join(CACHE, _key(f, round(t_["t"], 2)) + ".json"), {"file": f, **t_}, indent=None)
    return out
def texts(f, a, b, every=0.5):
    """over a stretch: each text block with the second it first appears, the last second it is seen and its box then -> [{"text", "first", "last", "box", "tight"}]"""
    seen = []
    for fr in stretch(f, a, b, every):
        for c in fr["cands"]:
            k = " ".join(norm(c["text"]))
            if len(k) < 2: continue
            s = next((x for x in seen if difflib.SequenceMatcher(None, x["key"], k).ratio() > 0.85 and fr["t"] - x["last"] <= 2 * every + 1e-6), None)
            if s: s["last"] = fr["t"]; s["boxes"].append([fr["t"], c["box"]])
            else: seen.append({"key": k, "text": c["text"], "first": fr["t"], "last": fr["t"], "box": c["box"], "tight": c["tight"], "boxes": [[fr["t"], c["box"]]]})
    return [{x: s[x] for x in ("text", "first", "last", "box", "tight")} | {"moves": len({tuple(b) for _, b in s["boxes"]}) > 1} for s in seen]
def find(f, words, a=None, b=None, t=None, every=0.5, settle=0.5, at_least=0.72):
    """where and when are these words: {"found", "first" (first second readable), "last", "at" (a good second to hold: first + settle,
    still on screen), "box" (its panel or block), "tight" (text + avatar), "words_box" (only the matched words), "score", "n" (candidate
    number on that frame), "text" (what is there)}. With t alone: that frame only. With a, b: the whole stretch."""
    if t is not None and a is None: F = [{"t": t, **{k: v for k, v in at(f, t).items() if k != "file"}}]
    else: F = stretch(f, float(a or 0), float(b if b is not None else (a or 0) + 10), every)
    hits = []
    for fr in F:
        c, s, wb = lookup(words, fr["cands"], at_least)
        if c: hits.append((fr["t"], c, s, wb))
    if not hits:
        best = max(((lookup(words, fr["cands"], 0)[1], fr["t"]) for fr in F), default=(0, None))
        return {"found": False, "words": words, "best_score": round(best[0], 2), "best_at": best[1]}
    top = max(h[2] for h in hits); good = [h for h in hits if h[2] >= top - 0.08]               # first second where it reads (nearly) as well as it ever does
    first = good[0][0]; last = hits[-1][0]
    for h in hits:
        if h[0] >= first and h[0] <= last: last2 = h[0]
    still = [h for h, h2 in zip(good, good[1:]) if h[0] >= first + settle - 1e-6 and iou(h[1]["box"], h2[1]["box"]) > 0.9]      # not while it slides in: its box the same half a second later
    pick = (still or [h for h in good if h[0] >= first + settle - 1e-6] or good[-1:])[0] if t is None else good[0]
    tt, c, s, wb = pick
    return {"found": True, "words": words, "text": c["text"], "first": first, "last": last2, "at": tt, "box": c["box"], "tight": c["tight"], "words_box": wb, "score": round(s, 2), "n": c["n"], "kind": c["kind"]}

# ---------- a picture with the numbers drawn on it (for an agent with eyes) ----------
COL = [(255, 40, 40), (40, 200, 255), (255, 200, 0), (60, 220, 60), (255, 80, 255), (255, 140, 0)]
def marked(f, t, cands=None, w=1280, which="box"):
    """the frame with every candidate's box and number drawn on it -> jpeg bytes"""
    im = frame(f, t); cands = cands if cands is not None else at(f, t)["cands"]; s = w / im.size[0]
    im = im.resize((w, int(im.size[1] * s))); g = ImageDraw.Draw(im)
    try: font = ImageFont.truetype("arialbd.ttf", 22)
    except OSError: font = ImageFont.load_default()
    for c in cands:
        b = [int(v * s) for v in c[which]]; col = COL[(c["n"] - 1) % len(COL)]; g.rectangle(b, outline=col, width=3)
        lab = str(c["n"]); tw = g.textlength(lab, font=font) + 8; g.rectangle([b[0], b[1], b[0] + tw, b[1] + 26], fill=col); g.text((b[0] + 4, b[1] + 1), lab, fill=(0, 0, 0), font=font)
    o = io.BytesIO(); im.save(o, "JPEG", quality=85); return o.getvalue()
def listing(cands, size=None):
    """the candidates as plain lines for an agent: number, kind, box, words"""
    return "\n".join(f"{c['n']}. {c['kind']} box {c['box']} tight {c['tight']}: {c['text'][:120]}" for c in cands)

if __name__ == "__main__":
    import argparse; sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(); ap.add_argument("file"); ap.add_argument("--at", type=float); ap.add_argument("--from", dest="a", type=float); ap.add_argument("--to", dest="b", type=float)
    ap.add_argument("--words"); ap.add_argument("--every", type=float, default=0.5); ap.add_argument("--picture"); g = ap.parse_args(); t0 = time.time()
    if g.words: print(json.dumps(find(g.file, g.words, g.a, g.b, g.at, g.every), ensure_ascii=False))
    elif g.a is not None: print(json.dumps(texts(g.file, g.a, g.b if g.b is not None else g.a + 10, g.every), ensure_ascii=False, indent=0))
    else: d = at(g.file, g.at or 0); print(listing(d["cands"]))
    if g.picture: open(g.picture, "wb").write(marked(g.file, g.at or g.a or 0))
    print(f"({time.time() - t0:.1f} s)", file=sys.stderr)
