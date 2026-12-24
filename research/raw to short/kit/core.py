# RAW TO SHORT, the shared ground of the kit: files, words, faces, a LOOK, drawing, the way pieces plug into one film. Nothing here is a tool by itself (see CARD.md).
# Big files and the two libraries (OpenCV, MediaPipe and its small models) lie outside the app: C:\Users\Quan\raw-work\kit (RAW_KIT names another place).
import os, sys, types; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("GLOG_minloglevel", "3"); os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
import json, math, re, subprocess, random, functools
BIG = os.environ.get("RAW_KIT", "C:/Users/Quan/raw-work/kit"); HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.append(os.path.join(BIG, "py")) if os.path.join(BIG, "py") not in sys.path else None
if "matplotlib" not in sys.modules:                                            # MediaPipe asks for it only to draw plots nobody needs
    try: import matplotlib.pyplot                                              # noqa
    except ImportError: _m, _p = types.ModuleType("matplotlib"), types.ModuleType("matplotlib.pyplot"); _m.pyplot = _p; sys.modules.update({"matplotlib": _m, "matplotlib.pyplot": _p})
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SMALL = float(os.environ.get("RAW_SMALL", 1)); W, H, FPS, SR = round(1080 * SMALL / 2) * 2, round(1920 * SMALL / 2) * 2, 30, 48000      # RAW_SMALL=0.5: only for the cut of a preview (cut.py); its base.json still speaks in full-size pixels
SAFE = (70, 230, 1010, 1500)                                                   # what the phone apps leave free of their own buttons and text (x0, y0, x1, y1): words stay inside
QUIET = {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)}
class Wrong(Exception): pass
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

# ---------- files ----------
def load(f):
    with open(f, encoding="utf-8") as h: return json.load(h)
def save(f, d):
    os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True)
    with open(f, "w", encoding="utf-8") as h: json.dump(d, h, ensure_ascii=False, separators=(",", ":"), default=lambda v: v.item() if hasattr(v, "item") else v.tolist() if hasattr(v, "tolist") else str(v))
def probe(f):
    """{w, h, fps, long, sound, hdr, turned}: width and height as one SEES them (a phone writes upright film lying down, with a turn)"""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,avg_frame_rate,r_frame_rate,color_transfer:stream_side_data=rotation", "-of", "json", f], capture_output=True, text=True, encoding="utf-8", **QUIET)
    if r.returncode: raise Wrong(f"this file cannot be read as a film: {f}: {r.stderr[:200]}")
    d = json.loads(r.stdout); v = next((s for s in d["streams"] if s.get("codec_type") == "video" and s.get("width")), None)
    if not v: raise Wrong(f"there is no picture in {f}")
    turn = next((int(x["rotation"]) for x in v.get("side_data_list") or [] if "rotation" in x), 0); w, h = (v["height"], v["width"]) if turn % 180 else (v["width"], v["height"]); n = lambda s: (lambda a, b: a / b if b else 0)(*map(int, s.split("/")))
    return {"w": w, "h": h, "fps": round(n(v["avg_frame_rate"]) or n(v["r_frame_rate"]), 3), "long": round(float(d["format"]["duration"]), 3), "sound": any(s.get("codec_type") == "audio" for s in d["streams"]), "hdr": v.get("color_transfer") in ("arib-std-b67", "smpte2084"), "turned": turn}
def frames(f, w, h, start=0.0, n=None, fps=FPS, crop=None, hdr=False, gray=False):
    """pictures of a film from second `start`, at `fps`, scaled to w x h (BGR). crop: an ffmpeg crop before the scaling"""
    vf = ([] if not hdr else ["zscale=t=linear:npl=203", "tonemap=mobius", "zscale=p=bt709:t=bt709:m=bt709:r=tv", "format=yuv420p"]) + [f"fps={fps}:start_time=0"] + ([crop] if crop else []) + [f"scale={w}:{h}:flags=" + ("area" if w < 700 else "lanczos")]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", *(["-ss", f"{start:.4f}"] if start > 0 else []), "-i", f, "-an", "-vf", ",".join(vf), *(["-frames:v", str(n)] if n else []), "-f", "rawvideo", "-pix_fmt", "gray" if gray else "bgr24", "-"], stdout=subprocess.PIPE, **QUIET); size = w * h * (1 if gray else 3)
    try:
        while len(b := p.stdout.read(size)) == size: yield np.frombuffer(b, np.uint8).reshape((h, w) if gray else (h, w, 3))
    finally: p.kill(); p.stdout.close(); p.wait()
class Film:
    """writes a film picture by picture: with Film("x.mp4", sound="x.wav") as o: o.add(bgr)"""
    def __init__(s, f, w=W, h=H, sound=None, crf=17, preset="veryfast", key=None):
        os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True); s.f, s.n, s.wh = f, 0, (h, w, 3)
        s.p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", *(["-i", sound] if sound else []), "-map", "0:v", *(["-map", "1:a", "-c:a", "aac", "-b:a", "192k"] if sound else []), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-crf", str(crf), "-preset", preset, *(["-g", str(key)] if key else []), "-movflags", "+faststart", f], stdin=subprocess.PIPE, **QUIET)
    def add(s, a):
        if a.shape != s.wh: raise Wrong(f"a picture of {a.shape}, the film wants {s.wh}")
        s.p.stdin.write(a.tobytes() if a.flags["C_CONTIGUOUS"] else np.ascontiguousarray(a).tobytes()); s.n += 1
    def __enter__(s): return s
    def __exit__(s, *e):
        s.p.stdin.close()
        if s.p.wait() and not e[0]: raise Wrong(f"ffmpeg could not write {s.f}")
def sound(f, rate=SR, sides=1):
    """the sound of a film as numbers (-1 to 1); nothing in it = no samples"""
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", f, "-vn", "-f", "f32le", "-ac", str(sides), "-ar", str(rate), "pipe:"], capture_output=True, **QUIET); x = np.frombuffer(r.stdout, np.float32); return x if sides == 1 else x.reshape(-1, sides)
def wav(f, x, rate=SR):
    import wave; os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True); x = np.asarray(x)
    with wave.open(f, "wb") as o: o.setnchannels(1 if x.ndim == 1 else x.shape[1]); o.setsampwidth(2); o.setframerate(rate); o.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
db = lambda v: 20 * math.log10(max(float(v), 1e-6))
def levels(x, rate, hop=.01, win=.02):
    """loudness in dB every `hop` seconds"""
    n, k = int(rate * win), int(rate * hop); c = np.concatenate([[0.], np.cumsum(np.asarray(x, float) ** 2)]); at = np.arange(0, max(1, len(x) - n + 1), k); return 10 * np.log10((c[np.minimum(at + n, len(x))] - c[at]) / n + 1e-12)
def sheet(pics, names, png, across=8, wide=220):
    """pictures (BGR) in a grid with a name on each"""
    T = [cv2.resize(p, (wide, round(p.shape[0] * wide / p.shape[1])), interpolation=cv2.INTER_AREA) for p in pics]; h = max(t.shape[0] for t in T) + 26; rows = math.ceil(len(T) / across); out = np.full((rows * h, min(across, len(T)) * (wide + 6), 3), 24, np.uint8)
    for k, (t, n) in enumerate(zip(T, names)): y, x = k // across * h, k % across * (wide + 6); out[y + 24:y + 24 + t.shape[0], x:x + wide] = t; cv2.putText(out, str(n)[:34], (x + 2, y + 17), cv2.FONT_HERSHEY_SIMPLEX, .45, (255, 255, 255), 1, cv2.LINE_AA)
    os.makedirs(os.path.dirname(os.path.abspath(png)), exist_ok=True); cv2.imencode(".jpg" if png.endswith("jpg") else ".png", out, [cv2.IMWRITE_JPEG_QUALITY, 88] if png.endswith("jpg") else [])[1].tofile(png); return png

# ---------- words ----------
plain = lambda w: re.sub(r"[^\w]", "", str(w).lower().replace("\u2019", "'").replace("'", ""))
def find(T, phrase, near=None, start=0):
    """number of the first word of `phrase` in T (after word `start`; near a second, if given), or None. "really#2" = the second time"""
    m = re.match(r"(.*?)#(\d+)$", str(phrase).strip()); nth = int(m[2]) if m else 1; q = [plain(x) for x in (m[1] if m else str(phrase)).split() if plain(x)]; P = [plain(x["w"]) for x in T]
    if not q: return None
    hit = [i for i in range(start, len(T) - len(q) + 1) if P[i:i + len(q)] == q]
    if not hit: return None
    return min(hit, key=lambda i: abs(T[i]["s"] - near)) if near is not None else hit[nth - 1] if nth <= len(hit) else None
def span(T, it, what="item"):
    """(first word, last word) of an item {"from": "...", "to": "...", "near": seconds}; "to" left out = the words of "from" only"""
    if it.get("words"): a, b = it["words"]; return clampi(a, 0, len(T) - 1), clampi(b, a, len(T) - 1)      # by their numbers: what code names
    a = find(T, it.get("from", ""), it.get("near"))
    if a is None: raise Wrong(f"{what}: the words \"{it.get('from')}\" are not said" + (f" near {it['near']}" if it.get("near") is not None else ""))
    q = len([x for x in re.sub(r"#\d+$", "", str(it["from"])).split() if plain(x)])
    if not it.get("to"): return a, a + q - 1
    b = find(T, it["to"], None, a)
    if b is None: raise Wrong(f"{what}: the words \"{it['to']}\" are not said after \"{it['from']}\"")
    return a, b + len([x for x in re.sub(r"#\d+$", "", str(it["to"])).split() if plain(x)]) - 1

# ---------- a look ----------
def merged(a, b):
    out = dict(a)
    for k, v in (b or {}).items(): out[k] = merged(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
    return out
def look(name, adjust=None):
    """a look by name (looks/<name>.json) or by file, with a person's own changes laid over it. Every key a look leaves out comes from looks/_base.json"""
    f = name if str(name).endswith(".json") else os.path.join(HERE, "looks", f"{name}.json")
    if not os.path.isfile(f): raise Wrong(f"there is no look \"{name}\"; there are: " + ", ".join(sorted(x[:-5] for x in os.listdir(os.path.join(HERE, "looks")) if x[0] != "_")))
    return merged(merged(load(os.path.join(HERE, "looks", "_base.json")), load(f)), adjust or {})
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
def ease(u, how="out"):
    u = clamp(u)
    return {"none": lambda: float(u >= 1), "line": lambda: u, "out": lambda: 1 - (1 - u) ** 3, "in": lambda: u ** 3, "soft": lambda: u * u * (3 - 2 * u), "sine": lambda: .5 - .5 * math.cos(math.pi * u),
            "bounce": lambda: 1 - math.exp(-5.5 * u) * math.cos(11 * u) * (1 - u) if u < 1 else 1., "back": lambda: 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2, "snap": lambda: 1 - (1 - u) ** 6}[how]()
def rgb(c): c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
def colour(L, name): return rgb(L["colours"].get(name, name) if not str(name).startswith("#") else name)
FONTS = {"impact": "impact.ttf", "hand": "segoeprb.ttf", "hand thin": "segoepr.ttf", "ink": "Inkfree.ttf", "marker": "comicbd.ttf", "clean": "segoeuib.ttf", "clean thin": "segoeui.ttf", "narrow": "bahnschrift.ttf", "black": "ariblk.ttf", "arial": "arialbd.ttf", "round": "trebucbd.ttf", "serif": "georgia.ttf", "serif bold": "georgiab.ttf", "serif italic": "georgiai.ttf", "script": "segoescb.ttf"}
@functools.lru_cache(400)
def font(name, size):
    f = "C:/Windows/Fonts/" + FONTS.get(name, name)
    return ImageFont.truetype(f if os.path.isfile(f) else "C:/Windows/Fonts/arialbd.ttf", int(size))
def text_size(t, f, stroke=0): b = ImageDraw.Draw(Image.new("L", (4, 4))).textbbox((0, 0), t, font=f, stroke_width=stroke); return b[2] - b[0], b[3] - b[1]
def tick(L, f):
    """the frame a drawing is shown at: a look with "steps" 12 draws on twos and threes like hand-made animation, 30 = smooth"""
    k = FPS / max(1, L["motion"]["steps"]); return int(int(f / k) * k)
# lines as a hand draws them. pts [(x, y)...]; look["line"]: wobble (how far the hand strays), boil (new line that often a second; 0 = it stands still), rough (dry brush), wide
def hand(pts, L, seed=0, f=0, closed=False, wobble=None):
    """the points of a line drawn by the look's hand -> smooth array of points"""
    ln = L["line"]; wb = ln["wobble"] if wobble is None else wobble; p = np.array(list(pts) + ([pts[0]] if closed else []), float); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    if d[-1] < 1: return p
    n = max(2, int(d[-1] / 9)); s = np.linspace(0, d[-1], n); out = np.stack([np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])], 1)
    if wb:
        r = np.random.default_rng(seed * 977 + (int(f / FPS * ln["boil"]) if ln["boil"] else 0)); k = max(2, int(d[-1] / 60)); g = np.linspace(0, d[-1], k + 1); out += np.stack([np.interp(s, g, r.normal(0, wb, k + 1)) for _ in "xy"], 1); out += np.stack([np.convolve(r.normal(0, wb * .25, n + 4), np.ones(5) / 5, "valid") for _ in "xy"], 1)
    return out
def stroke(img, pts, col, wide, part=1.0, L=None, seed=0, alpha=255):
    """draws points on an RGBA picture (numpy) as one stroke, `part` of its length; a rough look gives a dry, uneven brush"""
    p = np.asarray(pts, float); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); end = d[-1] * clamp(part); k = max(1, int(np.searchsorted(d, end))); q = p[:k + 1].copy()
    if k < len(p) and d[k] > d[k - 1]: q[-1] = p[k - 1] + (p[k] - p[k - 1]) * (end - d[k - 1]) / (d[k] - d[k - 1])
    if part <= 0: return img
    c = (*col[:3], alpha); rough = (L or {}).get("line", {}).get("rough", 0); I = lambda a: np.round(a * 8).astype(np.int32)
    if not rough: cv2.polylines(img, [I(q)], False, c, max(1, int(wide)), cv2.LINE_AA, 3); return img
    r = np.random.default_rng(seed + 5); wd = np.interp(np.arange(len(q)), np.arange(0, len(q) + 8, 8), 1 + r.uniform(-.35, .3, len(range(0, len(q) + 8, 8))) * rough)
    for i in range(len(q) - 1): cv2.line(img, tuple(I(q[i])), tuple(I(q[i + 1])), c, max(1, int(round(wide * wd[i]))), cv2.LINE_AA, 3)
    return img
def paste(frame, layer, x=0, y=0, alpha=1.0, mask=None):
    """lays an RGBA (RGB order) picture on a BGR frame, in place; mask (H x W, 0-1): where it may be seen (behind a person)"""
    a = np.asarray(layer); h, w = a.shape[:2]; x, y = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(0, x), max(0, y), min(frame.shape[1], x + w), min(frame.shape[0], y + h)
    if x1 <= x0 or y1 <= y0 or alpha <= 0: return frame
    s = a[y0 - y:y1 - y, x0 - x:x1 - x]; al = s[..., 3:4].astype(np.float32) * (alpha / 255.)
    if mask is not None: al = al * mask[y0:y1, x0:x1, None]
    r = frame[y0:y1, x0:x1]; r[:] = (r * (1 - al) + s[..., 2::-1].astype(np.float32) * al + .5).astype(np.uint8); return frame
def put(frame, layer, cx, cy, scale=1.0, turn=0.0, alpha=1.0, mask=None):
    """paste with its middle at cx, cy, scaled and turned (degrees)"""
    a = np.asarray(layer)
    if scale <= .01: return frame
    if abs(scale - 1) > .002 or abs(turn) > .05:
        h, w = a.shape[:2]; t = math.radians(turn); nw, nh = int(abs(w * scale * math.cos(t)) + abs(h * scale * math.sin(t))) + 4, int(abs(h * scale * math.cos(t)) + abs(w * scale * math.sin(t))) + 4; M = cv2.getRotationMatrix2D((w / 2, h / 2), -turn, scale); M[:, 2] += (nw / 2 - w / 2, nh / 2 - h / 2)
        p = a.astype(np.float32); p[..., :3] *= p[..., 3:4] / 255.; p = cv2.warpAffine(p, M, (nw, nh), flags=cv2.INTER_LINEAR if scale > .6 else cv2.INTER_AREA); al = np.maximum(p[..., 3:4], 1e-3); p[..., :3] = np.minimum(255, p[..., :3] * 255. / al); a = p.astype(np.uint8)
    return paste(frame, a, cx - a.shape[1] / 2, cy - a.shape[0] / 2, alpha, mask)
def blank(w, h): return np.zeros((int(h), int(w), 4), np.uint8)
def letters(t, L, size, col=None, fnt=None, edge=None, pad=14, thick=None):
    """a line of text as an RGBA picture. edge: colour of an outline (thick: its width)"""
    f = font(fnt or L["type"]["font"], size); t = t.upper() if L["type"]["case"] == "upper" else t.lower() if L["type"]["case"] == "lower" else t; e = 0 if not edge else thick or max(2, int(size * .09)); w, h = text_size(t, f, e); im = Image.new("RGBA", (int(w + 2 * pad), int(size * 1.36 + 2 * pad + e)), (*colour(L, edge or col or "text"), 0)); d = ImageDraw.Draw(im); b = d.textbbox((0, 0), t, font=f, stroke_width=e)
    d.text((pad - b[0], pad + e / 2), t, font=f, fill=(*colour(L, col or "text"), 255), stroke_width=e, stroke_fill=(*colour(L, edge), 255) if edge else None); return np.array(im)

# ---------- boxes ----------
def over(a, b): x, y = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1]); return max(0, x) * max(0, y)
def area(a): return max(0, a[2] - a[0]) * max(0, a[3] - a[1])
def union(B): B = [b for b in B if b]; return [min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B)] if B else None
def grown(b, k): x, y = (b[2] - b[0]) * k, (b[3] - b[1]) * k; return [b[0] - x, b[1] - y, b[2] + x, b[3] + y]
def free_box(taken, w, h, inside=SAFE, like="top", step=20):
    """the place for something w x h that touches none of the boxes `taken`: nearest to where the look likes it ("top", "bottom", "left", "right", "middle", or [x, y]) -> [x0, y0, x1, y1] or None"""
    X, Y = inside[2] - inside[0], inside[3] - inside[1]; want = {"top": (.5, .12), "bottom": (.5, .88), "left": (.15, .4), "right": (.85, .4), "middle": (.5, .5), "top left": (.15, .1), "top right": (.85, .1)}.get(like if isinstance(like, str) else "", None); wx, wy = (inside[0] + want[0] * X, inside[1] + want[1] * Y) if want else like if not isinstance(like, str) else (W / 2, H / 3)
    best = None
    for y in range(int(inside[1]), int(inside[3] - h) + 1, step):
        for x in range(int(inside[0]), int(inside[2] - w) + 1, step):
            b = [x, y, x + w, y + h]
            if any(over(b, t) for t in taken if t): continue
            d = math.hypot((x + w / 2 - wx), (y + h / 2 - wy) * 1.0)
            if best is None or d < best[0]: best = (d, b)
    return best and best[1]

# ---------- the film being made: what every piece gets ----------
class Show:
    """base film (cut and upright) + its facts + a look. Pieces read: .words .look .n .joins, .face(f), .taken(f0, f1); and write into .log what they lay where"""
    def __init__(s, base, L, moves=()):
        if not os.path.isfile(base[:-4] + ".json") or not os.path.isfile(base): raise Wrong(f"{base} is not cut yet, or the cut is still running")
        s.base, s.d, s.look, s.moves, s.log, s.masks = base, load(base[:-4] + ".json"), L, list(moves), [], None; s.words, s.joins, s.n = s.d["words"], s.d["joins"], s.d["n"]; s.faces = s.d["face"]; s.seed = 7
    def at(s, i, end=False): return clampi(round(s.words[i]["e" if end else "s"] * FPS), 0, s.n)
    def times(s, it, what="item"):
        """(first frame, last frame + 1, first word, last word) of an item with from/to; "lead", "hold": seconds before and after"""
        a, b = span(s.words, it, what); return clampi(s.at(a) - round(it.get("lead", 0) * FPS), 0, s.n - 1), clampi(s.at(b, True) + round(it.get("hold", 0) * FPS), 1, s.n), a, b
    def matrix(s, f):
        """how the moves of the footage lay the base picture at frame f: (zoom, x, y of the point that is in the middle)"""
        z, x, y, dx, dy, tr = 1., W / 2, H / 2, 0., 0., 0.
        for m in s.moves:
            if m.f0 <= f < m.f1 and (g := m.zoom(f)): z, x, y = max(z, g[0]) if g[0] >= 1 else g[0], *(g[1:3] if g[0] >= z else (x, y)); dx += g[3] if len(g) > 3 else 0; dy += g[4] if len(g) > 4 else 0; tr += g[5] if len(g) > 5 else 0
        if s.d.get("bars") and z > 1: return z, x + (W / 2 - x) / z, y + (H / 2 - y) / z, dx, dy, tr      # between bars the point stays where it is, so the picture always fills its place
        half = (W / 2 / z, H / 2 / z); return z, clamp(x, half[0], W - half[0]), clamp(y, half[1], H - half[1]), dx, dy, tr
    def seen_at(s, b, f):
        """a box of the base picture as it stands in the finished picture"""
        if not b: return None
        z, x, y, dx, dy, _ = s.matrix(f); return [(b[0] - x) * z + W / 2 + dx, (b[1] - y) * z + H / 2 + dy, (b[2] - x) * z + W / 2 + dx, (b[3] - y) * z + H / 2 + dy]
    def face(s, f):
        """the face (forehead to chin) in the finished picture at frame f, or None"""
        for m in s.moves:
            if m.f0 <= f < m.f1 and hasattr(m, "face"): return m.face(f)
        b = s.seen_at(s.faces[clampi(f, 0, s.n - 1)], f); y = s.d.get("window")
        return [b[0], min(b[1], y - 1), b[2], min(b[3], y)] if b and y else b   # what a window's ground hides is no face
    def taken(s, f0, f1, grow=.08, logged=True):
        """the boxes nobody may cover in f0..f1: the face, and what was laid there already"""
        F = union([s.face(f) for f in range(int(f0), max(int(f0) + 1, int(f1)), 3)]); return ([grown(F, grow)] if F else []) + ([b for r in s.log if logged and r["f0"] < f1 and r["f1"] > f0 and not r.get("open") for b in [r["box"]] if b])
    def note(s, what, kind, f0, f1, box=None, **more): r = {"what": what, "kind": kind, "f0": int(f0), "f1": int(f1), "from": round(f0 / FPS, 2), "to": round(f1 / FPS, 2), "box": [round(v) for v in box] if box else None, **more}; s.log.append(r); return r
    def person(s, f):
        """where the person stands in the BASE picture, 0-1 (made once by make.py for the spans that ask for it), or None"""
        return s.masks(f) if s.masks else None
clampi = lambda v, a, b: int(max(a, min(b, v)))
