# The ready-made pieces cut out of an Among Us recording. An agent names the piece and gives the recording, the second and the words;
# code finds it on screen (engine/find.py: Windows text reading and flat panels) and draws it big and sharp, in the owner's accepted look.
#   chat_line  one chat message: the speaker's avatar, name and words, alone, on the game's own light strip. A long message wraps
#              into two or three lines (the words are moved, never re-typed), so it can be drawn large.
#   vote_card  one player's card of the vote screen (words = the name written on the card).
#   vote_grid  the vote result made readable: the cards that got votes, most first, each with its count in a big badge
#              (counts = {"name on the card": votes, "Skipped": n}); the counts come from the agent (the state file says them).
#   banner_line  the meeting banner (Dead body reported / Emergency meeting) at the first second it stands still.
# resolve() finds (kept in cache/find/), make() draws the piece in the recording's own pixels; draw.py enlarges it cleanly.
import os, re, json, math, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import find as F

LOOK = {   # how each piece stands in the Short (filled in when the item does not say otherwise)
    "chat_line": {"edge": [255, 255, 255], "corners": 30, "shadow": True, "drift": [1.0, 1.03], "max_scale": 2.6, "width": 1000, "enter": {"how": "pop", "length": 0.13, "from": 0.86}},
    "vote_card": {"edge": [255, 255, 255], "corners": 22, "shadow": True, "drift": [0.97, 1.02], "width": 1000, "enter": {"how": "pop", "length": 0.12, "from": 0.9}},
    "vote_grid": {"corners": 18, "shadow": True, "drift": [0.98, 1.01], "width": 1010, "enter": {"how": "pop", "length": 0.12, "from": 0.9}},
    "banner_line": {"corners": 2, "shadow": True, "drift": [0.97, 1.0], "width": 1080, "enter": {"how": "pop", "length": 0.12, "from": 0.9}},
}
PIECES = tuple(LOOK)
TARGET = 60          # the height (px of the 1920 frame) a chat line's words should reach; the test asks for 50 at least
GRID = (1914, 1078, 192, 524, 203, 137, 500, 120)     # the vote screen's cards in a 1914 x 1078 recording: left, column step, top, row step, card w, h

# ---------- finding ----------
def _cache(f, *p):
    os.makedirs(F.CACHE, exist_ok=True); return os.path.join(F.CACHE, "piece_" + F._key(f, *p) + ".json")
def resolve(f, piece, t, words="", who="", colour="", counts=None):
    """where the piece is: {"found", "hold", "crop", ...}; kept in cache/find/"""
    c = _cache(f, piece, round(float(t), 2), str(words), str(who), str(colour), json.dumps(counts or {}, sort_keys=True), 6)
    if os.path.exists(c):
        try: return json.load(open(c, encoding="utf-8"))
        except ValueError: pass
    r = {"chat_line": chat, "vote_card": card, "vote_grid": grid, "banner_line": banner}[piece](f, float(t), words=words, who=who, colour=colour, counts=counts or {})
    import safe; safe.write_json(c, r, indent=None); return r

def _score(words, who, colour, c):
    s, wb, L = F.match(words, c)
    if s and (who or colour):                                                 # the speaker's name or colour in the same block settles a tie
        bonus = max([F._sim(F.norm(x), F.norm(c["text"].replace(" / ", " "))[:len(F.norm(x)) + 3]) for x in (who, colour) if x] + [0])
        bonus = max(bonus, max((F._sim(F.norm(x), F.norm(L2["text"])) for x in (who, colour) if x for L2 in c["lines"]), default=0))
        s += 0.1 * bonus
    return s, wb, L
def _best(words, who, colour, cands, at_least=0.72):
    best = (None, 0.0, None, None); typing = [c["box"] for c in cands if "send" in F.norm(c["text"])]     # the box one types in: not a sent message
    for c in cands:
        if any(F._inside(c["box"], b, 4) for b in typing): continue
        s, wb, L = _score(words, who, colour, c)
        if s > best[1]: best = (c, s, wb, L)
    return best if best[1] >= at_least else (None, best[1], None, None)
def _steady(f, t, words, who, colour, tries=(0, 0.3, 0.6, 0.9)):
    """the first of these seconds where the words are on screen and stand still (not sliding in or scrolling)"""
    for k in tries:
        tt = round(t + k, 2); d = F.at(f, tt); c, s, wb, L = _best(words, who, colour, d["cands"])
        if not c: return None
        near = [_best(words, who, colour, F.at(f, round(tt + e, 2))["cands"]) for e in (-0.12, 0.12)]
        if all(x[0] and F.iou(x[0]["box"], c["box"]) > 0.9 for x in near): return tt, d, c, wb, L
    return tt, d, c, wb, L
def _search(f, t, words, who, colour, before=3, after=4):
    """at t; else the nearest second in t-before .. t+after where it reads"""
    r = _steady(f, t, words, who, colour)
    if r: return r
    S = F.stretch(f, max(0.0, t - before), t + after, 0.5)                    # the nearest second where it reads (a message still being typed does not count)
    for fr in sorted(S, key=lambda x: abs(x["t"] - t) + (0.25 if x["t"] < t else 0)):
        if _best(words, who, colour, fr["cands"])[0]:
            r = _steady(f, fr["t"], words, who, colour)
            if r: return r
    return None

def chat_box(c, wb, size, cands=()):
    """a chat message as a card: the speaker's avatar, name and words, the strip's height; never the empty rest of the strip"""
    W, H = size
    if c["kind"] == "panel": return F.chat_card(c, size, cands)
    B = list(c["box"]); h = max(L["h"] for L in c["lines"])                    # a line without a strip (a dead player's grey line): its name above joins it
    for o in cands:
        if o is not c and -h < B[1] - o["box"][3] < 0.8 * h + 10 and o["box"][1] < B[1] and abs(o["box"][0] - B[0]) < 3 * h and o["box"][3] - o["box"][1] < 3 * h: B = F._union([B, o["box"]])
    return [max(0, B[0] - 10), max(0, B[1] - 10), min(W, B[2] + 14), min(H, B[3] + 10)]

def chat(f, t, words="", who="", colour="", **_):
    r = _search(f, t, words, who, colour)
    if not r: return {"found": False, "hold": t}
    tt, d, c, wb, L = r; box = chat_box(c, wb, d["size"], d["cands"])
    lines = [{"text": x["text"], "box": x["box"], "h": x["h"], "words": x["words"]} for x in c["lines"] if F._inside(x["box"], box, 2)]
    msg = max((x for x in lines), key=lambda x: F.match(words, {"text": x["text"], "box": x["box"], "lines": [x]})[0], default=None)
    return {"found": True, "hold": tt, "crop": box, "text": c["text"], "lines": lines, "message": msg["box"] if msg else wb, "message_words": [w["box"] for w in msg["words"]] if msg else [],
            "bg": None, "kind": c["kind"]}

def cells(size):
    W0, H0, x0, dx, y0, dy, w, h = GRID; sx, sy = size[0] / W0, size[1] / H0
    return {(r, k): [int((x0 + dx * k) * sx), int((y0 + dy * r) * sy), int((x0 + dx * k + w) * sx), int((y0 + dy * r + h) * sy)] for r in range(5) for k in range(3)}
def _cell_of(box, size):
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    for rc, b in cells(size).items():
        if b[0] - 6 <= cx <= b[2] + 6 and b[1] - 6 <= cy <= b[3] + 6: return b
    return None
def _name_on(d, name):
    """the card of the vote screen that carries this name -> its box or None"""
    best = (0.0, None); chat = [c["box"] for c in d["cands"] if F.chatlike(c) or "send" in F.norm(c["text"])]
    for c in d["cands"]:
        if F.chatlike(c) or any(F._inside(c["box"], b, 4) for b in chat): continue      # a chat line or the typing box over the cards: not a card
        for L in c["lines"]:
            if len(F.norm(L["text"])) > len(F.norm(name)) + 2 or re.search(r"voted|remaining|impostor\?", L["text"], re.I) and not re.fullmatch(r"\W*impostor\W*", L["text"], re.I): continue
            for w in [L] + [{"text": x["text"], "box": x["box"]} for x in L["words"]]:
                s = F._sim(F.norm(name), F.norm(w["text"]))
                if s > best[0]:
                    b = _cell_of(w["box"], d["size"])
                    if b: best = (s, b)
    return best[1] if best[0] >= 0.7 else None
def card(f, t, words="", **_):
    for k in (0, 0.5, 1.0, -0.5, 1.5, 2.0, -1.0, 3.0, -2.0, 4.0, -3.0):     # the cards show while the chat is closed
        if t + k < 0: continue
        d = F.at(f, round(t + k, 2)); b = _name_on(d, words)
        if b: return {"found": True, "hold": round(t + k, 2), "crop": [max(0, b[0] - 4), max(0, b[1] - 4), min(d["size"][0], b[2] + 4), min(d["size"][1], b[3] + 4)]}
    return {"found": False, "hold": t}
def grid(f, t, counts=None, **_):
    counts = {k: int(v) for k, v in (counts or {}).items() if int(v) > 0}
    for k in (0, 0.5, 1.0, 1.5, -0.5, 2.0):
        tt = round(t + k, 2); d = F.at(f, tt); rows = []
        for name, n in sorted(counts.items(), key=lambda x: -x[1]):
            if name.lower().startswith("skip"):
                W0, H0, x0, dx, y0, dy, w, h = GRID; sx, sy = d["size"][0] / W0, d["size"][1] / H0
                rows.append({"name": name, "n": n, "box": [int(x0 * sx), int((y0 + 5 * dy - 14) * sy), int((x0 + w) * sx), int((y0 + 5 * dy + h - 14) * sy)]}); continue
            b = _name_on(d, name)
            if b: rows.append({"name": name, "n": n, "box": b})
        named = [x for x in counts if not x.lower().startswith("skip")]
        if named and len([r for r in rows if not r["name"].lower().startswith("skip")]) >= max(1, len(named) - 1):
            return {"found": True, "hold": tt, "rows": rows[:5], "crop": F._union([r["box"] for r in rows[:5]])}
    return {"found": False, "hold": t}
def banner(f, t, words="", **_):
    """the first steady second of the white banner strip with red words, from t-1 to t+4"""
    prev = None
    for k in [x / 4 for x in range(-4, 17)]:
        tt = round(t + k, 2)
        if tt < 0: continue
        im = F.frame(f, tt); W, H = im.size; s = _strip(im)
        if s and prev and abs(s[0] - prev[1][0]) < 6 and abs(s[1] - prev[1][1]) < 6:
            hold = prev[0]; sh = s[1] - s[0]; x0, x1 = _red_span(im, s)                # around the words, with the scene below (the body, the button)
            x0, x1 = max(0, x0 - int(0.6 * sh)), min(W, x1 + int(0.6 * sh)); top = max(0, int(s[0] - 0.35 * sh))
            return {"found": True, "hold": hold, "crop": [x0, top, x1, min(H, top + int((x1 - x0) * 0.95))]}
        prev = (tt, s) if s else None
    return {"found": False, "hold": t}
def _red_span(im, s):
    """the left and right end of the banner's red words"""
    a = np.asarray(im.convert("RGB").crop((0, s[0], im.width, s[1]))).astype(int); a = a[(a.min(2) > 225).mean(1) > 0.4]           # only the rows of the white strip
    if not len(a): return 0, im.width
    cols = np.where(((a[..., 0] > 150) & (a[..., 1] < 90)).mean(0) > 0.03)[0]
    return (int(cols[0]), int(cols[-1])) if len(cols) else (0, im.width)
def _strip(im):
    """the banner's white strip across the whole width with red letters in it -> (top, bottom) or None"""
    a = np.asarray(im.convert("RGB").resize((im.width // 4, im.height // 4))).astype(int); W = a.shape[1]
    white = ((a.min(2) > 225).mean(1) > 0.6); red = ((a[..., 0] > 150) & (a[..., 1] < 90)).mean(1) > 0.04
    rows = np.where(white | red)[0]
    if not len(rows): return None
    runs = np.split(rows, np.where(np.diff(rows) > 2)[0] + 1); best = max(runs, key=len)
    if not (0.1 * a.shape[0] < len(best) < 0.3 * a.shape[0]) or red[best].sum() < 3 or white[best].sum() < 3: return None
    return best[0] * 4, (best[-1] + 1) * 4

# ---------- drawing the piece (in the recording's own pixels) ----------
def make(piece, fr, r, it):
    """-> the piece's picture and the area of the recording it stands for"""
    if not r.get("found"):
        W, H = fr.size; box = [int(W * 0.18), int(H * 0.06), int(W * 0.82), int(H * 0.94)]; return fr.crop(tuple(box)), box
    if piece == "chat_line": return chat_pic(fr, r, it)
    if piece == "vote_grid" and r.get("rows"): return grid_pic(fr, r), r["crop"]
    box = [int(v) for v in r["crop"]]; return fr.crop(tuple(box)), box
def chat_pic(fr, r, it):
    """the card; a message too long to be drawn TARGET px tall within the width is wrapped: its words are moved onto two or three
    lines (as the game itself shows a long message), the avatar stays at the top, the strip grows downwards"""
    box = [int(v) for v in r["crop"]]; im = fr.crop(tuple(box)); M = r.get("message"); WB = r.get("message_words") or []
    if not M or len(WB) < 2: return im, box
    W, H = im.size; lh = M[3] - M[1]; most = float(it.get("max_scale", 2.6)); wide = float(it.get("width", 1000))
    k_need = TARGET / max(1.0, lh) * 0.92
    if k_need <= min(most, wide / W): return im, box
    mt, mb = max(0, M[1] - box[1] - 3), min(H, M[3] - box[1] + 3)
    right = (box[2] - M[2]) > (M[0] - box[0])                                  # one's own message: the avatar on the right, the words to its left
    above = [L["box"] for L in r.get("lines", []) if L["box"][3] <= M[1] + 2]
    col0 = max(0, min([M[0]] + [b[0] for b in above]) - box[0] - 4); col1 = min(W, max([M[2]] + [b[2] for b in above]) - box[0] + 4)
    a = np.asarray(im)[mt:mb, col0:col1].reshape(-1, 3); bg = tuple(int(v) for v in np.median(a, 0))
    namew = max([b[2] - b[0] + 8 for b in above] + [0])
    for n in (2, 3):
        groups = _split(WB, n); gws = [g[-1][2] - g[0][0] + 4 for g in groups]; cw = max(max(gws), namew); W2 = col0 + cw + (W - col1)
        if k_need <= min(most, wide / W2): break
    pitch = int(lh * 1.08); extra = pitch * (len(groups) - 1); H2 = H + extra
    out = Image.new("RGB", (W2, H2), bg)
    out.paste(im.crop((0, 0, col0, H)), (0, 0)); out.paste(im.crop((col1, 0, W, H)), (col0 + cw, 0))          # the avatar side and the margin, whole
    e = min(5, H - mb)                                                        # the strip's lower edge moves down; the avatar stays at the top
    for x0, x1, to in ((0, col0, 0), (col1, W, col0 + cw)):
        if x1 > x0: out.paste(Image.new("RGB", (x1 - x0, extra + e), bg), (to, H - e)); out.paste(im.crop((x0, H - e, x1, H)), (to, H2 - e))
    nm = im.crop((col1 - cw, 0, col1, mt) if right else (col0, 0, col0 + cw, mt)); out.paste(nm, (col0, 0))  # the name above the words
    for j, (g, gw) in enumerate(zip(groups, gws)):
        p = im.crop((g[0][0] - box[0] - 2, mt, g[-1][2] - box[0] + 2, mb)); out.paste(p, (col0 + (cw - gw if right else 2) - 2 + 2, mt + j * pitch))
    bot = im.crop((col0, mb, col1, H)).crop((0, 0, cw, H - mb)) if not right else im.crop((col1 - cw, mb, col1, H)); out.paste(bot, (col0, mb + extra))
    return out, box
def _split(WB, n):
    """the words of a line in n groups of about the same width, in reading order"""
    WB = sorted(WB, key=lambda b: b[0]); total = WB[-1][2] - WB[0][0]; out, cur, start = [], [], WB[0][0]
    for b in WB:
        if cur and len(out) < n - 1 and b[2] - start > total / n * 1.08: out.append(cur); cur, start = [], b[0]
        cur.append(b)
    out.append(cur); return [g for g in out if g]
def grid_pic(fr, r):
    """the cards that got votes, one under the other, each with its count in a big badge on its right"""
    rows = r["rows"]; cw = max(b["box"][2] - b["box"][0] for b in rows); ch = max(b["box"][3] - b["box"][1] for b in rows); gap = int(ch * 0.14); badge = int(ch * 1.35)
    W2 = cw + gap + badge; H2 = len(rows) * ch + (len(rows) - 1) * gap; out = Image.new("RGB", (W2, H2), (38, 44, 58)); g = ImageDraw.Draw(out)
    from media import font
    for j, x in enumerate(rows):
        y = j * (ch + gap); c = fr.crop(tuple(x["box"])).resize((cw, ch), Image.LANCZOS) if (x["box"][2] - x["box"][0], x["box"][3] - x["box"][1]) != (cw, ch) else fr.crop(tuple(x["box"]))
        out.paste(c, (0, y)); bx = cw + gap
        g.rounded_rectangle([bx, y, bx + badge - 1, y + ch - 1], radius=int(ch * 0.22), fill=(255, 255, 255))
        n, word = str(x["n"]), "vote" if x["n"] == 1 else "votes"; fb, fs = font("Arial Bold", int(0.6 * ch)), font("Arial Bold", int(0.27 * ch))   # the number big, the word beside it (so it reads as a count)
        wb, ws = g.textlength(n, font=fb), g.textlength(word, font=fs); x0 = bx + (badge - wb - ws - 0.06 * ch) / 2; yb = y + ch * 0.7; col = (200, 20, 30) if j == 0 else (20, 20, 20)
        g.text((x0, yb), n, font=fb, fill=col, anchor="ls"); g.text((x0 + wb + 0.06 * ch, yb), word, font=fs, fill=col, anchor="ls")
    return out
