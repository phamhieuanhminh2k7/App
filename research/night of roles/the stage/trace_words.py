# SURFACE HOOK for any words-tool film (words A/B/C, drawer, words D, in-app). No model, no piece is changed:
# the drawing surface itself (Kit) reports every word and shape it lays, and what of it is still visible at the frame's end.
#   trace(score.json, fix=None) -> the trace dict (10 pictures a second). fix(film) may change the loaded film (the repairs).
import os, sys, json, math, hashlib
import numpy as np
APP = os.getcwd()
for p in ("engine", "research/kinds by skill/words on screen/tool", "research/night of roles/the drawer", "research/night of roles/the stage"):
    sys.path.insert(0, os.path.join(APP, p))
import kinetic as K
import pixels
STEP = 3            # every 3rd frame of 30 = 10 a second
SC = .25

CUR = {"words": [], "pic": [], "id": 0, "thing": None, "own": 0, "screen": 0, "names": {}}
def _ids(kit):
    if not hasattr(kit, "ids"): kit.ids = np.zeros((kit.h, kit.w), np.int32)
    return kit.ids

_lay, _rect, _word, _dw, _dm, _ds, _fill = K.Kit._lay, K.Kit.rect, K.Kit.word, K.Film.draw_word, K.Film.draw_mark, K.Film.draw_screen, K.Kit.fill
def _bbox(x0, y0, x1, y1): return [x0 / SC, y0 / SC, x1 / SC, y1 / SC]
def _shape(kit, x0, y0, x1, y1, colour, alpha):
    if alpha * kit.alpha < .08: return
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(kit.w, x1), min(kit.h, y1)
    if x1 - x0 < 1 or y1 - y0 < 1 or (x1 - x0) * (y1 - y0) > .9 * kit.w * kit.h: return
    CUR["pic"].append((CUR["screen"], [int(v) for v in _bbox(x0, y0, x1, y1)], tuple(int(v) for v in kit.colour(colour)), round(float(alpha * kit.alpha), 1)))
def lay(kit, x0, y0, mask, c, alpha):
    CUR["laid"] = True
    wid = CUR["id"]; own = CUR["own"]
    h, w = mask.shape
    if wid or not own:
        on = mask * (alpha * kit.alpha) >= .45
        _ids(kit)[y0:y0 + h, x0:x0 + w][on] = wid
        if wid: CUR["words"][wid - 1]["laid"] += int(on.sum())
        elif on.any(): ys, xs = np.nonzero(on); _shape(kit, x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1, c, alpha)
    _lay(kit, x0, y0, mask, c, alpha)
def rect(kit, x, y, w, h, colour="ink", turn=0, alpha=1.0, round=0, M=None):
    CUR["laid"] = False
    _rect(kit, x, y, w, h, colour, turn, alpha, round, M)
    if not CUR["laid"] and w > 0 and h > 0 and alpha * kit.alpha > .003:       # the fast path wrote the pixels itself
        A = kit.M @ (K.T(x, y) @ K.R(turn) if M is None else M)
        if abs(A[0, 1]) + abs(A[1, 0]) < 1e-6:
            x0, x1, y0, y1 = A[0, 2] - w / 2 * A[0, 0], A[0, 2] + w / 2 * A[0, 0], A[1, 2] - h / 2 * A[1, 1], A[1, 2] + h / 2 * A[1, 1]
            x0, x1, y0, y1 = max(0, int(math.floor(x0))), min(kit.w, int(math.ceil(x1))), max(0, int(math.floor(y0))), min(kit.h, int(math.ceil(y1)))
            if x1 > x0 and y1 > y0 and alpha * kit.alpha >= .45 and (CUR["id"] or not CUR["own"]):
                _ids(kit)[y0:y1, x0:x1] = CUR["id"]
                if not CUR["id"]: _shape(kit, x0, y0, x1, y1, colour, alpha)
def fill(kit, c):
    _fill(kit, c); _ids(kit)[:] = 0
def word(kit, text, size, colour, M, name="black", track=-.01, alpha=1.0):
    a = alpha * kit.alpha
    A = kit.M @ M; px = size * math.sqrt(abs(np.linalg.det(A[:2, :2])))
    if a <= .05 or px < 1 or not text.strip(): return _word(kit, text, size, colour, M, name, track, alpha)
    l, t, r, b = (v * size for v in K.ink(text, name, track))
    P = A @ np.array([[l, r, l, r], [t, t, b, b], [1, 1, 1, 1]]); x0, y0 = P[:2].min(1); x1, y1 = P[:2].max(1)
    th = CUR["thing"]
    CUR["words"].append({"txt": text, "s": CUR["screen"], "i": None if th is None else th.spoken, "tid": None if th is None else id(th),
                         "full": None if th is None else th.text, "src": "type" if th is not None else "label",
                         "b": [int(v) for v in _bbox(x0, y0, x1, y1)], "a": round(float(a), 2), "col": [int(v) for v in kit.colour(colour)], "laid": 0, "kit": kit})
    CUR["id"] = len(CUR["words"])
    try: _word(kit, text, size, colour, M, name, track, alpha)
    finally: CUR["id"] = 0
def draw_word(film, kit, t, f):
    CUR["thing"] = t; CUR["own"] += 1
    try: _dw(film, kit, t, f)
    finally: CUR["thing"] = None; CUR["own"] -= 1
def draw_mark(film, kit, m, f):
    CUR["own"] += 1
    try: _dm(film, kit, m, f)
    finally: CUR["own"] -= 1
def draw_screen(film, kit, x, f, M, alpha=1.0):
    was = CUR["screen"]; CUR["screen"] = x.n
    try: _ds(film, kit, x, f, M, alpha)
    finally: CUR["screen"] = was
K.Kit._lay, K.Kit.rect, K.Kit.word, K.Kit.fill = lay, rect, word, fill
K.Film.draw_word, K.Film.draw_mark, K.Film.draw_screen = draw_word, draw_mark, draw_screen

try:                      # the drawer's films also say WHICH drawing and WHICH state
    import drawer as D
    _load = D.load_drawing
    def load_drawing(path, *a, **k):
        fn = _load(path, *a, **k); fn.drawn_as = os.path.splitext(os.path.basename(path))[0]; return fn
    D.load_drawing = load_drawing
    _put = D.put
    def put(kit, fn, cx, cy, size, s, t, c, style=None, alpha=1.0):
        name = getattr(fn, "drawn_as", "drawing")
        CUR["names"][name] = round(float(s), 2)
        _put(kit, fn, cx, cy, size, s, t, c, style, alpha)
    D.put = put
except ImportError: pass

def one_frame(F, f):
    CUR["words"], CUR["pic"], CUR["names"], CUR["id"], CUR["own"], CUR["screen"] = [], [], {}, 0, 0, 0
    a = F.moment(f, SC)
    img = np.clip(a + .5, 0, 255).astype(np.uint8)
    words = CUR["words"]
    kits = {id(w["kit"]): w["kit"] for w in words}
    for k in kits.values():
        cnt = np.bincount(_ids(k).ravel(), minlength=len(words) + 1)
        for n, w in enumerate(words, 1):
            if w["kit"] is k: w["vis"] = round(float(cnt[n]) / w["laid"], 2) if w["laid"] else 0.0; w["seen"] = int(cnt[n] / SC / SC)
    for w in words: w.pop("kit"); w.pop("laid")
    return img, words, list(CUR["pic"]), dict(CUR["names"])

def pic_item(shapes):
    """all shapes of the frame as one thing: its union box and a fingerprint (to see whether it stands still)"""
    if not shapes: return None
    b = [min(s[1][0] for s in shapes), min(s[1][1] for s in shapes), max(s[1][2] for s in shapes), max(s[1][3] for s in shapes)]
    h = hashlib.md5(repr(sorted((tuple(v // 6 for v in s[1]), s[2], s[3]) for s in shapes)).encode()).hexdigest()[:10]
    hs = hashlib.md5(repr(sorted({tuple(v // 6 for v in s[1]) for s in shapes})).encode()).hexdigest()[:10]      # places only, no colour
    return {"b": b, "h": h, "hs": hs, "n": len(shapes)}

def trace(score, fix=None, keep_images=False, step=STEP):
    F = K.Film(os.path.abspath(score))
    if fix: fix(F)
    frames, prev, images = [], None, []
    ground = None
    for f in range(0, F.frames, step):
        img, words, shapes, names = one_frame(F, f)
        m = pixels.measure(img, prev); prev = img
        fr = {"t": round(f / 30, 3), "words": words, "pic": pic_item(shapes), "shapes": [s[1] for s in shapes][:60], "names": names, **m}
        frames.append(fr)
        if keep_images: images.append(img)
    own = sorted({t.spoken for x in F.screens for t in x.things if t.kind == "word" and t.spoken is not None and getattr(t, "painted", False)})   # words a piece letters itself: not reported
    out = {"painted": own, "w": 1080, "h": 1920, "fps": 30 / step, "kind": "words", "source": score,
           "words": [{"w": w["w"], "s": w["s"], "e": w["e"]} for w in F.words],
           "screens": [{"n": x.n, "t0": x.t0 / 30, "t1": x.t1 / 30} for x in F.screens], "frames": frames}
    return (out, images, F) if keep_images else out
