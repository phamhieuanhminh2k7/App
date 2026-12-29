# WATCH A REFERENCE (25 December 2026): one finished video -> tables a strong model can design a workflow from without seeing a frame.
#   code first (no model):  cuts, movement, where, colours, writing on screen (Windows' own reader), loudness, pauses, the words with their seconds
#   then cheap watchers:    a few stills of one stretch and ONE fixed question from QUESTIONS, answered in a fixed form, many side by side
#   then the joiner:        code puts the rows together, two calls over the whole video say what repeats and what the video is about
# and: closer(...) looks again at one stretch with one free question; alike(a, b) compares the tables of two videos, layer by layer.
#   python engine/watch_reference.py watch <video> <folder> [--code]      python engine/watch_reference.py read <folder>
#   python engine/watch_reference.py sheets <folder of tools/watch.mjs> <folder> [--code]       no file, only the pictures of a public page
#   python engine/watch_reference.py closer <folder> <from s> <to s> "question"      python engine/watch_reference.py alike <folder> <folder>
# <folder> gets stills of the video: other people's video never goes into the app's folder. Nothing is made that is heard; the sound is only measured.
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
import sys, re, io, json, glob, time, math, base64, shutil, threading, subprocess, collections
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import safe
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
STILLS = 10                                                                    # stills kept for each second: a watcher gets the few it needs out of them
LONGEST, SHORTEST = 4.0, 0.45                                                  # seconds of one stretch: a longer one is split where movement begins, a shorter one joins its neighbour
AT_ONCE = 10
_guard = threading.Lock()

# ---------- 1. what code sees ----------
def probe(video):
    d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,avg_frame_rate:format=duration", "-of", "json", video], capture_output=True, check=True, creationflags=NO_WINDOW).stdout)
    v = next(s for s in d["streams"] if s["codec_type"] == "video"); a, b = (v["avg_frame_rate"].split("/") + ["1"])[:2]
    return {"seconds": round(float(d["format"]["duration"]), 2), "width": v["width"], "height": v["height"], "fps": round(float(a) / float(b or 1), 2) if float(b or 1) else 0, "has_sound": any(s["codec_type"] == "audio" for s in d["streams"])}

def small_frames(video, info, fps, long=128):
    """every frame, small -> uint8 [n, h, w, 3]"""
    k = long / max(info["width"], info["height"]); w, h = max(8, int(info["width"] * k) // 2 * 2), max(8, int(info["height"] * k) // 2 * 2)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-threads", "6", "-i", video, "-vf", f"fps={fps},scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:"], capture_output=True, check=True, creationflags=NO_WINDOW).stdout
    return np.frombuffer(raw, np.uint8)[: len(raw) // (w * h * 3) * (w * h * 3)].reshape(-1, h, w, 3)

def keep_stills(video, info, folder):
    d = os.path.join(folder, "stills")
    if glob.glob(os.path.join(d, "*.jpg")): return
    os.makedirs(d, exist_ok=True); k = min(1.0, 960 / max(info["width"], info["height"])); w, h = int(info["width"] * k) // 2 * 2, int(info["height"] * k) // 2 * 2
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-threads", "6", "-i", video, "-vf", f"fps={STILLS},scale={w}:{h}", "-q:v", "3", os.path.join(d, "%05d.jpg")], capture_output=True, check=True, creationflags=NO_WINDOW)

def still(folder, t):
    """the picture at that second, or the nearest one that is kept (once a video is taken apart only a few a second are: small_stills)"""
    n = int(t * STILLS + 0.5) + 1
    for k in range(6):
        N = still.many.get(folder) or still.many.setdefault(folder, sorted((int(m[1]), x) for x in os.listdir(os.path.join(folder, "stills")) if (m := re.match(r"(\d+)\.(?:jpg|webp)$", x))))
        try: return Image.open(os.path.join(folder, "stills", min(N, key=lambda x: abs(x[0] - n))[1])).convert("RGB")
        except (FileNotFoundError, PermissionError):                            # they are being made small at this moment
            still.many.pop(folder, None)
            if k == 5: raise
            time.sleep(.1)
def small_stills(folder, a_second=3, long=800):
    """what is kept of the pictures once everything was found: fewer and smaller, enough to look at a moment again"""
    d, to = os.path.join(folder, "stills"), os.path.join(folder, "stills small"); shutil.rmtree(to, ignore_errors=True); F = {int(os.path.basename(f)[:-4]): f for f in glob.glob(os.path.join(glob.escape(d), "*.jpg"))}
    if not F: return
    os.makedirs(to); want = {int(k * STILLS / a_second + .5) + 1 for k in range(int(max(F) / STILLS * a_second) + 1)} | {max(F)}
    def one(n):
        with Image.open(F[n]) as im: im = im.convert("RGB"); im.thumbnail((long, long)); im.save(os.path.join(to, f"{n:05d}.webp"), quality=72, method=2)
    with ThreadPoolExecutor(4) as X: list(X.map(one, [n for n in F if n in want]))
    old = os.path.join(folder, "stills old"); shutil.rmtree(old, ignore_errors=True); os.rename(d, old); os.rename(to, d); still.many.pop(folder, None); shutil.rmtree(old, ignore_errors=True)
still.many = {}

def changes(F, fps):
    """-> (cuts [frame], share of the picture that changes from frame to frame, mean change)"""
    A = F.astype(np.int16); D = np.abs(np.diff(A, axis=0)); mean = np.concatenate([[0], D.mean((1, 2, 3))]); part = np.concatenate([[0], (D.max(3) > 14).mean((1, 2))])
    cuts = []
    for i in range(1, len(F)):
        near = np.concatenate([mean[max(1, i - 6):i], mean[i + 1:i + 7]]); usual = np.median(near) if len(near) else 0
        if mean[i] > 9 and part[i] > 0.3 and mean[i] > 3.5 * usual + 3 and (not cuts or i - cuts[-1] > 2): cuts.append(i)
    return cuts, part, mean

def bursts(part, fps, cuts):
    """stretches of movement between stillness -> [(from s, to s, how far into the burst half of the change has happened)]"""
    x = np.convolve(part, np.ones(3) / 3, "same"); floor = max(0.0035, float(np.percentile(x, 20)) * 1.8); on = x > floor; for_cut = set(cuts); out = []; i = 0
    while i < len(x):
        if not on[i]: i += 1; continue
        j = i
        while j < len(x) and (on[j] or on[j:j + 4].any()): j += 1
        v = part[i:j].copy()
        for c in for_cut:
            if i <= c + 1 and c - 1 < j: v[max(0, c - 1 - i):c + 2 - i] = 0
        if j - i >= 3 and v.sum() > 0.01: out.append((round(i / fps, 2), round(j / fps, 2), round(float(np.searchsorted(np.cumsum(v), v.sum() / 2) / (j - i)), 2)))
        i = j
    return out

def drawn_at(part, fps):
    """pictures a second a movement is really drawn at: fewer than the video's own = drawn in steps on purpose"""
    on = np.flatnonzero(part > 0.004); g = np.diff(on); g = g[g <= fps / 4]
    return round(float(fps / g.mean()), 1) if len(g) >= 4 else None

def stretches(cuts, moves, fps, length):
    """[from, to, why it begins]: at every cut, and inside a long shot where a movement begins"""
    edges = [(0.0, "start")]
    for c in cuts:
        t = c / fps
        if t - edges[-1][0] < SHORTEST and len(edges) > 1: edges[-1] = (edges[-1][0], "several cuts at once"); continue
        if length - t > 0.25: edges.append((round(t, 2), "cut"))
    full = []
    for (a, why), b in zip(edges, [e[0] for e in edges[1:]] + [length]):
        full.append((a, why)); begins = [m[0] for m in moves if a + 1 < m[0] < b - 0.8]; at = a
        while b - at > LONGEST:
            fit = [m for m in begins if at + 1.2 <= m <= at + LONGEST]; at = round(max(fit) if fit else at + min(LONGEST, max(2.0, (b - at) / math.ceil((b - at) / LONGEST))), 2)
            if b - at < 0.8: break
            full.append((at, "movement begins" if fit else "goes on"))
    return [[a, b, why] for (a, why), b in zip(full, [f[0] for f in full[1:]] + [round(length, 2)])]

def shift(a, b):
    """how far picture b lies from picture a (dx, dy in pixels) and how sure (0..1)"""
    w = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1])); A, B = np.fft.rfft2((a - a.mean()) * w), np.fft.rfft2((b - b.mean()) * w); R = A * np.conj(B); r = np.fft.irfft2(R / (np.abs(R) + 1e-6), a.shape)
    y, x = np.unravel_index(np.argmax(r), r.shape); q = float(r[y, x]); H, W = r.shape
    def part(l, m, h): d = l - 2 * m + h; return 0.0 if abs(d) < 1e-9 else float(np.clip(0.5 * (l - h) / d, -0.5, 0.5))                       # between two pixels
    fx, fy = part(r[y, x - 1], q, r[y, (x + 1) % W]), part(r[y - 1, x], q, r[(y + 1) % H, x]); return -((x if x <= W // 2 else x - W) + fx), -((y if y <= H // 2 else y - H) + fy), q

def camera(G, fps):
    """the whole picture moving together, from its four quarters -> {"move", "speed"} in shares of the picture a second"""
    step = max(1, min(int(fps * 0.6), len(G) // 3)); every = step / fps; H, W = G.shape[1] // 2, G.shape[2] // 2; P = []; Z = []; sure = 0; n = 0
    for i in range(0, len(G) - step, max(1, step // 2)):
        n += 1; q = [shift(G[i][y:y + H, x:x + W], G[i + step][y:y + H, x:x + W]) for y in (0, H) for x in (0, W)]
        if min(k[2] for k in q) < 0.12: continue
        dx, dy = np.array([k[0] for k in q]), np.array([k[1] for k in q]); zx, zy = (dx[1] + dx[3] - dx[0] - dx[2]) / 2 / W, (dy[2] + dy[3] - dy[0] - dy[1]) / 2 / H; z = (zx + zy) / 2
        off = np.concatenate([dx - dx.mean() - z * W / 2 * np.array([-1, 1, -1, 1]), dy - dy.mean() - z * H / 2 * np.array([-1, -1, 1, 1])])
        if np.abs(off).max() > 0.75: continue                                  # the quarters do not agree: things move, not the camera
        sure += 1; P.append((dx.mean() / (2 * W), dy.mean() / (2 * H))); Z.append(z)
    if n == 0 or sure < max(1, 0.4 * n): return {"move": "not clear", "speed": 0}
    p, z = np.median(P, 0) / every, float(np.median(Z)) / every
    if abs(z) > 0.02 and abs(z) >= 0.6 * np.abs(p).max(): return {"move": "closer" if z > 0 else "wider", "speed": round(abs(z), 3)}
    if np.abs(p).max() > 0.02: x, y = p; return {"move": ("picture goes right" if x > 0 else "picture goes left") if abs(x) > abs(y) else ("picture goes down" if y > 0 else "picture goes up"), "speed": round(float(np.abs(p).max()), 3)}
    return {"move": "still", "speed": 0}

def colours(F, many=5, least=0.03):
    P = F[:: max(1, len(F) // 12)].reshape(-1, 3); K = (P >> 5).astype(np.int32); key = K[:, 0] * 64 + K[:, 1] * 8 + K[:, 2]; n = np.bincount(key, minlength=512); out = []
    for k in np.argsort(-n)[:many]:
        if n[k] < least * len(P): break
        out.append(["#%02X%02X%02X" % tuple(int(v) for v in np.median(P[key == k], 0)), round(float(n[k] / len(P)), 2)])
    return out

def grounds(F, fps):
    """the ground behind everything (the picture's edge) and when it changes -> [{at, takes, from, to}]"""
    e = max(1, F.shape[1] // 14); step = max(1, int(fps / 10)); f = F[::step]; E = np.concatenate([f[:, :e].reshape(len(f), -1, 3), f[:, :, :e].reshape(len(f), -1, 3), f[:, :, -e:].reshape(len(f), -1, 3)], 1); c = np.median(E, 1); q = step / fps; out = []; i = 0; far = lambda x, y: float(np.abs(x - y).max())
    k = 3; hexa = lambda v: "#%02X%02X%02X" % tuple(int(x) for x in v)
    while i + 2 * k < len(c):
        if far(c[i], c[i + k]) > 22:
            j = i + 1
            while j + 1 < len(c) and far(c[j], c[j + 1]) > 3 and j - i < 20: j += 1
            a, b = c[i], c[min(len(c) - 1, j + 1)]; moved = [m for m in range(i, j + 1) if far(c[m], c[min(m + 1, len(c) - 1)]) > 6]
            if moved and far(a, b) > 22: out.append({"at": round(moved[0] * q, 2), "takes": round((moved[-1] - moved[0]) * q, 2), "from": hexa(a), "to": hexa(b)})
            i = j + 2
        else: i += 1
    return out

def where(D):
    """which ninths of the picture change most"""
    H, W = D.shape; C = np.array([[D[y * H // 3:(y + 1) * H // 3, x * W // 3:(x + 1) * W // 3].mean() for x in range(3)] for y in range(3)]); s = C.sum()
    if s <= 0: return "nowhere"
    C = C / s
    if C.max() < 0.2: return "all over"
    return " and ".join(f"{('top', 'middle', 'bottom')[k // 3]} {('left', 'centre', 'right')[k % 3]}" for k in np.argsort(-C.ravel())[:2] if C.ravel()[k] > 0.18)

def writing(folder, info, every=0.5):
    """all writing, read by Windows' own reader -> [{text, from, to, h: height of the letters' line as a share of the picture, x, y: its middle}]"""
    try: import find; find._ocr_engine()
    except Exception as e: return None
    def one(t):
        im = still(folder, t); W, H = im.size
        try: return t, [{"text": L["text"], "h": L["h"] / H, "x": (L["box"][0] + L["box"][2]) / 2 / W, "y": (L["box"][1] + L["box"][3]) / 2 / H} for L in find.ocr(im) if len(re.sub(r"\W", "", L["text"])) > 1]
        except Exception: return t, []
    with ThreadPoolExecutor(3) as pool: seen = list(pool.map(one, np.arange(0, info["seconds"] - 0.05, every)))
    out = []; flat = lambda s: re.sub(r"\W", "", s.lower())
    for t, L in seen:
        for l in L:
            old = next((o for o in out if flat(o["text"]) == flat(l["text"]) and t - o["to"] <= every * 2.1 and abs(o["y"] - l["y"]) < 0.25), None)
            if old: old["to"] = float(t); old["h"] = max(old["h"], l["h"])
            else: out.append({"text": l["text"], "from": float(t), "to": float(t), **{k: round(float(l[k]), 3) for k in "hxy"}})
    for o in out: o["h"] = round(float(o["h"]), 3)
    return out

def hearing(video, folder, words=None):
    """the loudness, and the words with their seconds; nothing is made, only measured"""
    import measure
    x = measure.samples(video); R = measure.RATE; n = int(R * 0.05); L = np.sqrt((x[: len(x) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-12); dB = 20 * np.log10(L)
    loud = [round(float(v), 1) for v in dB]; out = {"every": 0.05, "db": loud}
    if np.percentile(dB, 95) < -70: return {**out, "silent": True, "words": []}
    kept = os.path.join(folder, "words.json"); W = words
    if W is None and os.path.exists(kept): W = safe.read_json(kept)
    if W is None:
        from faster_whisper import WhisperModel
        with safe.heavy("hearing the words of a reference"), _guard:
            was = measure._model                                               # the small listener: half the time, the same words on the reference tried (25 December)
            try: measure._model = WhisperModel("small.en", device="cpu", compute_type="int8", local_files_only=True); W = [[w, round(a, 2), round(b, 2)] for w, a, b in measure.hear(x, "")]
            except (OSError, ValueError, RuntimeError): measure._model = was; W = [[w, round(a, 2), round(b, 2)] for w, a, b in measure.hear(x, "")]
            finally: measure._model = was
    safe.write_json(kept, W); talk = np.zeros(len(dB), bool)
    for w, a, b in W: talk[int(a / 0.05):int(b / 0.05) + 1] = True
    gaps = dB[~talk] if (~talk).any() else np.array([-99.0]); up = np.maximum(0, np.diff(dB, prepend=dB[0])); up[dB < -45] = 0; hits = [round(i * 0.05, 2) for i in range(1, len(up)) if up[i] > 9 and up[i] == up[max(0, i - 2):i + 3].max()]
    e = up - up.mean(); ac = np.correlate(e, e, "full")[len(e) - 1:]; lo, hi = 6, 24; k = lo + int(np.argmax(ac[lo:hi])) if len(ac) > hi else 0
    return {**out, "words": W, "voice_db": round(float(np.median(dB[talk])), 1) if talk.any() else None, "between_words_db": round(float(np.median(gaps)), 1), "hits": hits,
            "beat": {"per_minute": round(60 / (k * 0.05)), "strength": round(float(ac[k] / (ac[0] + 1e-9)), 2)} if k else None,
            "pauses": [[round(a, 2), round(b, 2)] for a, b in zip([w[2] for w in W], [w[1] for w in W[1:]]) if b - a > 0.45]}

def near(times, marks, reach):
    """share of the times with a mark within reach, and the share that chance alone would give"""
    if not len(times) or not len(marks): return None
    m = np.array(marks); span = max(max(times), m.max()) + 1e-6; G = np.arange(0, span, 0.05); f = lambda T: float(np.mean([np.abs(m - t).min() <= reach for t in T])); return [round(f(times), 2), round(f(G), 2)]

def by_code(video, folder, words=None):
    """everything no model is needed for -> dict (kept in <folder>/code.json)"""
    os.makedirs(folder, exist_ok=True); info = probe(video); fps = min(30.0, info["fps"] or 25.0); keep_stills(video, info, folder); F = small_frames(video, info, fps); cuts, part, mean = changes(F, fps); moves = bursts(part, fps, cuts)
    G = F.astype(np.float32).mean(3); S = stretches(cuts, moves, fps, min(info["seconds"], len(F) / fps)); text = writing(folder, info); sound = hearing(video, folder, words) if info["has_sound"] else {"silent": True, "words": [], "db": []}
    rows = []
    for n, (a, b, why) in enumerate(S, 1):
        i, j = int(a * fps + 0.5), max(int(a * fps + 0.5) + 2, int(b * fps + 0.5)); f = F[i:j]; own = part[i + 1:j]; D = np.abs(np.diff(f.astype(np.int16), axis=0)).mean((0, 3)) if len(f) > 1 else np.zeros(F.shape[1:3])
        rows.append({"n": n, "from": round(a, 2), "to": round(b, 2), "begins": why, "moving_share": round(float(own.mean()), 3) if len(own) else 0, "still_share": round(float((own < 0.004).mean()), 2) if len(own) else 1, "moves_where": where(D), "camera": camera(G[i:j], fps), "drawn_at": drawn_at(own, fps),
                     "colours": colours(f), "light": round(float(f.mean() / 255), 2), "writing": [t for t in text if t["from"] < b and t["to"] >= a - 0.01] if text is not None else None, "words": " ".join(w[0] for w in sound["words"] if a - 0.05 <= w[1] < b - 0.05)})
    starts = [r["from"] for r in rows[1:]]; C = [c / fps for c in cuts]; W = [w[1] for w in sound["words"]]; say = {}
    if W: say["changes_on_a_word_start"] = near(starts, W, 0.12); say["changes_at_a_sentence_start"] = near(starts, [w[1] for p, w in zip([["."]] + sound["words"], sound["words"]) if p[0][-1:] in ".?!"], 0.3)
    if sound.get("hits"): say["changes_with_a_sound_hit"] = near(starts, sound["hits"], 0.1)
    d = {"video": os.path.abspath(video), "info": info, "cuts": [round(c, 2) for c in C], "stretches": rows, "movements": moves, "colours": colours(F, 8), "palette": colours(F, 24, 0.008), "light": round(float(F.mean() / 255), 2), "grounds": grounds(F, fps), "writing": text, "sound": sound, "together": say,
         "activity": [round(float(v), 4) for v in part[:: max(1, int(fps / 5))]]}
    safe.write_json(os.path.join(folder, "code.json"), d); return d

# ---------- 2. pictures to a model ----------
SYSTEM = "You watch stills of a video for a colleague who will never see it. Say only what is visible in the stills, in plain concrete words; what you cannot see is \"unsure\", never a guess. Answer with only the JSON asked for."
PRICE = {"haiku": (0.10, 0.50), "sonnet": (2.0, 10.0), "opus": (4.0, 20.0)}
def _program():
    found = shutil.which("claude") or ""; exe = os.path.join(os.path.dirname(found), "node_modules", "@anthropic-ai", "claude-code", "bin", "claude.exe"); return exe if os.path.exists(exe) else found
def ask(model, pictures, text, folder, role, system=SYSTEM, timeout=300, think=False, tries=2):
    """pictures (PIL) and a text to a model through the `claude` program, no tools, a line in <folder>/ledger.jsonl -> the answer's text ('' when it failed twice)"""
    stand = os.path.join(folder, "scratch"); os.makedirs(stand, exist_ok=True); content = []
    for im in pictures: b = io.BytesIO(); im.save(b, "JPEG", quality=88); content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}})
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("CLAUDE") or k.upper() in ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_GIT_BASH_PATH")}
    env.update(CLAUDE_CODE_DISABLE_AUTO_MEMORY="1", CLAUDE_CODE_DISABLE_CLAUDE_MDS="1", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_PROMPT_CACHING="1"); think or env.update(MAX_THINKING_TOKENS="0")
    cmd = [_program(), "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--model", model, "--no-session-persistence", "--system-prompt", system, "--tools", "", "--mcp-config", '{"mcpServers":{}}', "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands"]
    for n in range(1, tries + 1):
        start = time.time(); d = {}; err = ""
        p = subprocess.Popen(cmd, cwd=stand, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", creationflags=NO_WINDOW)
        try: out, err = p.communicate(json.dumps({"type": "user", "message": {"role": "user", "content": content + [{"type": "text", "text": text}]}}) + "\n", timeout=timeout)
        except subprocess.TimeoutExpired: p.kill(); out, err = p.communicate(); err = f"timeout after {timeout} s"
        for line in out.splitlines():
            try: x = json.loads(line)
            except ValueError: continue
            if x.get("type") == "result": d = x
        used = d.get("modelUsage") or {}; total = lambda k: sum(u.get(k, 0) for u in used.values()); ok = bool(str(d.get("result") or "").strip()) and not d.get("is_error")
        with _guard, open(os.path.join(folder, "ledger.jsonl"), "a", encoding="utf-8", newline="\n") as h:
            h.write(json.dumps({"role": role, "model": model, "in": total("inputTokens"), "out": total("outputTokens"), "dollars": d.get("total_cost_usd", 0) or 0, "seconds": round(time.time() - start, 2), "start": round(start, 2), "try": n, "ok": ok, "error": "" if ok else (str(d.get("result") or "") or err)[:300]}) + "\n")
        if ok: return d["result"]
    return ""

def json_in(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    try: return json.loads(m.group(0))
    except (AttributeError, ValueError): return None

def sheet(folder, times, across=None, wide=1500, high=1150, names=None):
    """stills side by side, each with its second above it"""
    T = [still(folder, t) for t in times]; w0, h0 = T[0].size; n = len(T); best = None
    for c in ([across] if across else range(1, n + 1)):
        r = math.ceil(n / c); k = min((wide - 6 * (c - 1)) / (c * w0), (high - r * 30) / (r * h0), 1.0)
        if best is None or k > best[0] + 1e-6: best = (k, c, r)
    k, c, r = best; w, h = max(8, int(w0 * k)), max(8, int(h0 * k)); S = Image.new("RGB", (c * w + 6 * (c - 1), r * (h + 30)), (128, 0, 128)); g = ImageDraw.Draw(S)
    try: font = ImageFont.truetype("arialbd.ttf", 20)
    except OSError: font = ImageFont.load_default()
    for i, im in enumerate(T): x, y = i % c * (w + 6), i // c * (h + 30); S.paste(im.resize((w, h), Image.LANCZOS), (x, y + 28)); g.text((x + 4, y + 3), names[i] if names else f"{times[i]:.1f} s", font=font, fill=(255, 255, 255))
    return S

# ---------- 3. the fixed questions ----------
KINDS = ["filmed person", "filmed place or things", "filmed hands", "photo", "drawn flat", "drawn 3D or clay", "game world", "screen of a program", "chart or number", "map", "words", "plain ground", "card or panel", "mark or logo", "effect"]
SHOTS = ["close", "medium", "wide", "whole page or graphic"]
WAYS = ["appears at once", "fades", "grows", "slides", "falls", "writes on", "word by word", "counts", "draws itself", "turns", "walks or acts", "changes shape", "changes colour", "goes along a path", "shakes", "follows the camera", "unsure"]
CAMERA = ["still", "slowly closer", "slowly wider", "fast closer", "fast wider", "moves sideways", "moves up or down", "follows something", "shaky hand", "unsure"]
JOINS = ["hard cut", "flash", "blur or whip", "fade", "wipe or slide", "same scene goes on", "one thing carries over", "zoom through", "unsure"]
ANSWERS = ["shows the named thing", "shows the number", "acts out the verb", "shows a contrast", "stands for it (metaphor)", "only the words themselves", "only the speaker", "shows the step being done", "nothing to do with it", "no words here"]
def _closed(L): return " | ".join(L)
QUESTIONS = {
    "made": {"stills": 3, "text": lambda r, c: f"""These stills are one stretch of a video ({r['from']} to {r['to']} s), in order. WHAT IS THE PICTURE MADE OF? List the layers from the back to the front.
{{"layers":[{{"what":"plain name, at most 8 words","kind":"one of: {_closed(KINDS)}","where":"e.g. whole picture, left third, bottom centre","size":"share of the picture's height, e.g. 0.3","look":"material, surface, pattern, colour, line, light: at most 14 words","there":"filmed there | put in behind the person | laid on top | drawn"}}],"sizes":"which thing is larger than which, if the size tells something, or empty","shot":"one of: {_closed(SHOTS)}","style":"the whole look in at most 12 words","full":"how full the picture is: empty | airy | full | crowded"}}"""},
    "text": {"stills": 4, "text": lambda r, c: f"""These stills are one stretch of a video ({r['from']} to {r['to']} s), in order. WHAT WRITING IS ON SCREEN and how does it look and move? A reading program saw (it makes mistakes): {json.dumps([w['text'] for w in r['writing'] or []][:14], ensure_ascii=False)}. Spoken meanwhile: "{r['words']}"
Each block of writing that belongs together is one entry. Writing that is part of a filmed place or a thing (a sign, a brand on a laptop) is one entry with "job":"in the scene".
{{"writing":[{{"text":"exact words","job":"subtitle | big word | title | label | number | list | in the scene | mark","where":"...","size":"share of the picture's height of one line, e.g. 0.05","look":"letters (bold plain, narrow, serif, slanted, handwritten), colour, box or outline","set":"how its lines are set: one line | lines of the same width | lines of different sizes | left | centred | beside something","stressed":"the word that looks different and how, or empty","comes":"one of: {_closed(WAYS)}","said":"same words as spoken | shorter | other words | not spoken"}}]}}
No writing: {{"writing":[]}}"""},
    "move": {"stills": 8, "text": lambda r, c: f"""These 8 stills come from {r['from']} to {r['to']} s of one shot of a video, in order; the seconds stand above them. WHAT MOVES OR CHANGES between them, and how? Compare each still with the one before. Code measured: {c['moving']}
{{"camera":"one of: {_closed(CAMERA)}","things":[{{"what":"plain name","does":"what happens to it, at most 12 words","way":"one of: {_closed(WAYS)}","from_s":0.0,"to_s":0.0}}],"end_state":"what stands there in the last still, at most 15 words","order":"what comes first, then what, at most 20 words"}}
Only things you see changing. Nothing changes: "things":[]"""},
    "join": {"stills": 4, "text": lambda r, c: f"""The first two stills are just BEFORE second {r['from']} of a video, the last two just AFTER it. WHAT CHANGES AT THIS POINT?
{{"join":"one of: {_closed(JOINS)}","before":"at most 8 words","after":"at most 8 words","stays":"what is still there afterwards, or empty","carried":"one thing that goes over from one picture into the next (same place, same shape), or empty","contrast":"what is suddenly different: light to dark, small to large, person to page ..., at most 10 words"}}"""},
    "act": {"stills": 4, "text": lambda r, c: f"""These stills are one stretch of a video ({r['from']} to {r['to']} s). Spoken in it: "{r['words'] or '(nothing)'}". Spoken before it: "{c['before'][-160:]}". Spoken after it: "{c['after'][:120]}".
HOW DOES THE PICTURE ANSWER THE WORDS?
{{"answer":"one of: {_closed(ANSWERS)}","word":"the spoken word or words it answers, or empty","shows":"what the viewer sees for it, at most 15 words","why":"what the picture adds that the words do not say, at most 15 words, or empty"}}"""},
}
WHOLE = {
    "repeat": lambda c: f"""This is a whole video of {c['seconds']} s, one still (or two) for each numbered stretch, in order. Table of the stretches (number, seconds, what a watcher saw):
{c['list']}
WHAT REPEATS, and what comes only once? Judge by the pictures, use the table to name things.
{{"always":["what is on screen all or nearly all the time"],"sorts":[{{"name":"a general name for one SORT of picture (never its subject)","does":"what such a picture does for the viewer, at most 15 words","stretches":[1,4],"same":"what is the same each time","differs":"what is filled in anew each time"}}],"carried":"one thing or person that goes through the whole video and changes, with its states in order, or empty","comes_back":"what of the beginning returns at the end, or empty","motif":"the same IDEA pictured in several different forms, each with its stretch, or empty","letters_rule":"which sort of word gets which letters, colour, size and place","what_answers_what":"which sort of sentence gets which sort of picture","one_off":[{{"stretch":7,"what":"..."}}],"colour_meanings":[{{"colour":"...","means":"..."}}]}}
Every stretch belongs to exactly one sort or is a one-off.""",
    "point": lambda c: f"""This is a whole video of {c['seconds']} s, one still (or two) for each numbered stretch, in order. The spoken words with their seconds:
{c['words'] or '(nobody speaks)'}
What the pictures do for the words, stretch by stretch:
{c['acts']}
WHAT IS THIS VIDEO ABOUT AND WHAT MAKES IT GOOD?
{{"about":"one sentence","point":"what the viewer knows or feels at the end that he did not before, one sentence","shape":["the parts of the telling in order, each: from-to s, its job (hook, claim, step, turn, proof, joke, answer, ending)"],"first_picture":"what stands there in the very first still, before anything moves","hook":"what is on screen in the first 2 seconds and why one stays","best":[{{"seconds":"a to b","what":"the picture a viewer would tell a friend about","device":"the general trick behind it, without the subject"}}],"rule_of_change":"when does this video change its picture: on what in the words","held":"where it stands still on purpose, or empty","weak":"what it does badly, or empty"}}
Give 4 to 7 "best".""",
}
MODELS = {"made": "haiku", "text": "haiku", "move": "haiku", "join": "haiku", "act": "haiku", "repeat": "sonnet", "point": "sonnet"}

def moments(r, n):
    a, b = r["from"] + 0.08, max(r["from"] + 0.1, r["to"] - 0.12); return [round(a + (b - a) * (i / (n - 1) if n > 1 else 0.5), 2) for i in range(n)]
def told_moves(r, code):
    c = r["camera"]; m = [m for m in code["movements"] if m[0] < r["to"] and m[1] > r["from"]]
    sure = c["move"] != "not clear" and not (c["move"] == "still" and r["moving_share"] > 0.06)
    return (f"the picture as a whole: {c['move'] if sure else 'not measured'}" + (f" (about {c['speed'] * 100:.0f}% a second)" if sure and c["speed"] else "") + f"; most change {r['moves_where']}" + (f"; drawn in steps, about {r['drawn_at']:.0f} new pictures a second (the video has {code['info']['fps']:.0f})" if r.get("drawn_at") and r["drawn_at"] < 0.7 * min(30, code["info"]["fps"]) else "") + "; movement at " + (", ".join(f"{max(a, r['from']):.1f}-{min(b, r['to']):.1f} s" for a, b, _ in m[:5]) or "no moment"))
def around(code, k):
    R = code["stretches"]; return {"before": " ".join(x["words"] for x in R[max(0, k - 2):k]), "after": " ".join(x["words"] for x in R[k + 1:k + 3]), "moving": told_moves(R[k], code)}

def watch(video, folder, models=None, at_once=AT_ONCE, answer=ask, words=None, say=print, questions=None, stills=None):
    """the whole watching -> the tables (kept in <folder>/tables.json and, as the designer reads them, tables.txt)"""
    models = {**MODELS, **(models or {})}; t0 = time.time(); kept = os.path.join(folder, "code.json"); code = safe.read_json(kept) or by_code(video, folder, words); R = code["stretches"]; t1 = time.time(); say(f"code: {len(R)} stretches, {t1 - t0:.0f} s")
    jobs = [(q, k) for q in (questions or QUESTIONS) for k, r in enumerate(R) if not (q == "join" and k == 0) and not (q == "act" and not r["words"])]
    def one(j):
        q, k = j; r = R[k]; n = (stills or {}).get(q, QUESTIONS[q]["stills"]); T = moments(r, n) if q != "join" else [max(0, r["from"] - 0.45), max(0, r["from"] - 0.12), r["from"] + 0.12, min(r["to"], r["from"] + 0.5)]
        for _ in range(2):
            d = json_in(answer(models[q], [sheet(folder, T)], QUESTIONS[q]["text"](r, around(code, k)), folder, q))
            if d is not None: return d
        return None
    with ThreadPoolExecutor(at_once) as pool: got = list(pool.map(one, jobs))
    rows = [{**{k: r[k] for k in ("n", "from", "to", "begins", "words")}} for r in R]
    for (q, k), d in zip(jobs, got): rows[k][q] = d
    t2 = time.time(); say(f"watchers: {len(jobs)} answers, {sum(g is None for g in got)} missing, {t2 - t1:.0f} s"); c = {"seconds": code["info"]["seconds"], "list": "\n".join(short_row(r) for r in rows), "words": spoken_lines(code), "acts": "\n".join(f"{r['n']} ({r['from']}-{r['to']} s): {(r.get('act') or {}).get('answer', '')}; {(r.get('act') or {}).get('shows', '')}" for r in rows)}
    pictures = whole_sheets(folder, R)
    with ThreadPoolExecutor(2) as pool: whole = dict(zip(WHOLE, pool.map(lambda q: json_in(answer(models[q], pictures, WHOLE[q](c), folder, q)), WHOLE)))
    d = {"video": code["video"], "info": code["info"], "rows": rows, "whole": whole, "models": models, "clock": {"code": round(t1 - t0, 1), "watchers": round(t2 - t1, 1), "whole": round(time.time() - t2, 1)}}
    safe.write_json(os.path.join(folder, "tables.json"), d); safe.write_text(os.path.join(folder, "tables.txt"), as_text(d, code)); say(f"whole video: {time.time() - t2:.0f} s"); return d

def whole_sheets(folder, R, each=20):
    P = [(R[0]["n"], 0.0)] + [(r["n"], moments(r, 3)[1] if r["to"] - r["from"] < 3 else t) for r in R for t in ([0] if r["to"] - r["from"] < 3 else [moments(r, 5)[1], moments(r, 5)[4]])]
    return [sheet(folder, [t for _, t in P[i:i + each]], names=[f"{n}: {t:.1f} s" for n, t in P[i:i + each]]) for i in range(0, len(P), each)]
def short_row(r): return f"{r['n']} ({r['from']}-{r['to']} s) " + "; ".join(str(l.get("what", "")) for l in (r.get("made") or {}).get("layers", [])[:5])
def spoken_lines(code):
    out, line = [], []
    for w, a, b in code["sound"]["words"]:
        line.append((w, a, b))
        if w[-1:] in ".?!" or len(line) > 16: out.append(f"{line[0][1]:.1f}-{line[-1][2]:.1f}: " + " ".join(x[0] for x in line)); line = []
    if line: out.append(f"{line[0][1]:.1f}-{line[-1][2]:.1f}: " + " ".join(x[0] for x in line))
    return "\n".join(out)

# ---------- 4. the tables as the designer reads them ----------
def timing(code):
    m = code["movements"]; L = [b - a for a, b, _ in m if b - a < 3]; R = code["stretches"]; d = [r["to"] - r["from"] for r in R]
    return {"movements": len(m), "usual_length_s": round(float(np.median(L)), 2) if L else None, "fast_first": round(float(np.mean([h < 0.42 for a, b, h in m if b - a < 3])), 2) if L else None, "longest_still_s": round(max([b - a for a, b in zip([0] + [x[1] for x in m], [x[0] for x in m] + [code["info"]["seconds"]])] or [0]), 2), "stretch_usual_s": round(float(np.median(d)), 2), "stretch_longest_s": round(max(d), 2)}
def as_text(d, code):
    if code.get("told"):                                                       # by_table: somebody looked and wrote it down; nothing was measured, so nothing is claimed
        i = code["info"]; W = code["sound"]["words"]; L = [r["to"] - r["from"] for r in d["rows"]]
        return "\n".join([f"# THE REFERENCE, written down by somebody who looked at three pictures a second and read the words (nobody heard it, code measured nothing)\nlength {i['seconds']} s, {i['width']}x{i['height']}, {len(d['rows'])} shots, a shot usually lasts {np.median(L):.1f} s, the longest {max(L):.1f} s; {len(W)} words, {len(W) / i['seconds'] * 60:.0f} a minute" + ("; music lies under it" if code["sound"].get("music_told") else ""), "\n## What the one who looked says of the whole", code["told"], "\n## The spoken words\n" + spoken_lines(code), "\n## Stretch by stretch"]
            + [f"\n### {r['n']}: {r['from']}-{r['to']} s said: \"{r['words']}\"\npicture ({r['made']['shot']}): {r['made']['layers'][0]['what']}\nwriting: {r['text']['writing'][0]['text']}" for r in d["rows"]]) + "\n"
    i, s = code["info"], code["sound"]; T = timing(code); g = code["together"]; o = []; J = lambda x: json.dumps(x, ensure_ascii=False)
    o.append(f"# THE REFERENCE, watched by code and cheap watchers (stills only; nobody heard it)\nlength {i['seconds']} s, {i['width']}x{i['height']}, {i['fps']} pictures a second, {len(code['cuts'])} hard cuts, {len(code['stretches'])} stretches, middle light {code['light']}")
    o.append("colours over all: " + ", ".join(f"{c} {int(p * 100)}%" for c, p in code["colours"]))
    o.append(f"timing (code): {T['movements']} movements, one usually lasts {T['usual_length_s']} s, {int((T['fast_first'] or 0) * 100)}% of them start fast and settle slowly; longest stand-still {T['longest_still_s']} s; a stretch usually lasts {T['stretch_usual_s']} s, the longest {T['stretch_longest_s']} s")
    B = code.get("grounds") or []; o.append("the ground behind everything (code): " + ("; ".join(f"at {b['at']} s {b['from']} -> {b['to']} {'at once' if b['takes'] < 0.15 else 'over ' + str(b['takes']) + ' s'}" for b in B[:40]) or "never changes"))
    if s.get("silent"): o.append("sound: none")
    else: o.append(f"sound (measured): {len(s['words'])} words" + (f", {len(s['words']) / i['seconds'] * 60:.0f} a minute" if s["words"] else "") + f"; voice {s['voice_db']} dB, between the words {s['between_words_db']} dB ({'something sounds under the voice' if s['voice_db'] is not None and s['between_words_db'] > -45 else 'quiet between the words'}); pauses {s['pauses'][:12]}; sudden sounds at {s['hits'][:30]}; beat {J(s['beat'])}")
    for k, v in g.items():
        if v: o.append(f"{k.replace('_', ' ')}: {int(v[0] * 100)}% (chance would give {int(v[1] * 100)}%)")
    o.append("\n## The spoken words\n" + (spoken_lines(code) or "nobody speaks"))
    o.append("\n## The whole video\n" + "\n".join(f"{k}: {J(v)}" for q in ("point", "repeat") for k, v in (d["whole"].get(q) or {}).items()))
    o.append("\n## Stretch by stretch")
    for r, c in zip(d["rows"], code["stretches"]):
        m, t, v, j, a = (r.get(k) or {} for k in ("made", "text", "move", "join", "act"))
        o.append(f"\n### {r['n']}: {r['from']}-{r['to']} s ({r['begins']}) said: \"{r['words']}\"")
        if j: o.append(f"comes in by: {j.get('join')}; {j.get('before')} -> {j.get('after')}; stays: {j.get('stays') or '-'}; carried: {j.get('carried') or '-'}; contrast: {j.get('contrast')}")
        if m: o.append(f"picture ({m.get('shot')}, {m.get('full')}; {m.get('style')}): " + " / ".join(f"{l.get('what')} [{l.get('kind')}; {l.get('where')}; {l.get('size')}; {l.get('look')}{'; ' + l['there'] if l.get('there') in ('put in behind the person', 'laid on top') else ''}]" for l in m.get("layers", []) if isinstance(l, dict)) + (f". Sizes: {m['sizes']}" if m.get("sizes") else ""))
        if t.get("writing"): o.append("writing: " + " / ".join(f"\"{w.get('text')}\" [{w.get('job')}; {w.get('where')}; {w.get('size')}; {w.get('look')}; {w.get('set')}; stressed: {w.get('stressed') or '-'}; {w.get('comes')}; {w.get('said')}]" for w in t["writing"] if isinstance(w, dict)))
        if v: o.append(f"moves: camera {v.get('camera')}; " + " / ".join(f"{x.get('what')}: {x.get('does')} ({x.get('way')}, {x.get('from_s')}-{x.get('to_s')} s)" for x in v.get("things", []) if isinstance(x, dict)) + f"; order: {v.get('order')}; ends with: {v.get('end_state')}")
        o.append(f"code: {told_moves(c, code)}; colours {', '.join(x[0] + ' ' + str(int(x[1] * 100)) + '%' for x in c['colours'])}")
        if a: o.append(f"for the words: {a.get('answer')} (\"{a.get('word')}\"): {a.get('shows')}. Adds: {a.get('why') or '-'}")
    for x in d.get("closer", []): o.append(f"\n### Closer look {x['from']}-{x['to']} s: {x['question']}\n{x['answer']}")
    return "\n".join(o) + "\n"

# ---------- 5. a closer look, ordered by the strong model ----------
def closer(folder, a, b, question, model="haiku", many=12, answer=ask):
    """one stretch again, denser and larger, with one free question; kept in the tables"""
    code, d = safe.read_json(os.path.join(folder, "code.json")), safe.read_json(os.path.join(folder, "tables.json")); T = [round(a + (b - a) * i / (many - 1), 2) for i in range(many)]; S = [sheet(folder, T[i:i + 6]) for i in range(0, many, 6)]
    text = answer(model, S, f"These stills run from {a} to {b} s of a video, in order. Spoken there: \"{' '.join(w[0] for w in code['sound']['words'] if a <= w[1] < b)}\". Answer this question of the colleague who designs from your words, in at most 90 words, only from what is visible, with seconds, sizes as shares of the picture and colours where they matter: {question}", folder, "closer", system=SYSTEM.replace("Answer with only the JSON asked for.", "No preamble."))
    d.setdefault("closer", []).append({"from": a, "to": b, "question": question, "answer": text.strip(), "model": model}); safe.write_json(os.path.join(folder, "tables.json"), d); safe.write_text(os.path.join(folder, "tables.txt"), as_text(d, code)); return text.strip()

# ---------- 6. how alike are two videos, from their tables alone ----------
def _share(pairs):
    """[(label, weight)] -> {label: share}"""
    c = collections.Counter()
    for k, v in pairs: c[str(k).strip().lower()] += v
    s = sum(c.values()) or 1; return {k: v / s for k, v in c.items()}
def _apart(p, q): return None if not p and not q else 1.0 if not p or not q else round(0.5 * sum(abs(p.get(k, 0) - q.get(k, 0)) for k in {*p, *q}), 3)
def _ratio(x, y, full=3.0, floor=0.0):
    """0 = the same number, 1 = `full` times as large or more; floor: below it both count as nothing"""
    if x is None or y is None: return None if x is None and y is None else 1.0
    x, y = max(x, floor, 1e-6), max(y, floor, 1e-6); return round(min(1.0, abs(math.log(x / y)) / math.log(full)), 3)
def _spread(x, y, full):
    """two heaps of numbers: how far apart, quantile by quantile"""
    if not len(x) or not len(y): return None if not len(x) and not len(y) else 1.0
    q = np.linspace(0.1, 0.9, 9); return round(float(min(1.0, np.abs(np.quantile(x, q) - np.quantile(y, q)).mean() / full)), 3)
def _lab(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    x = np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]]) @ c / np.array([.9505, 1, 1.089]); f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116); return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])
def _palettes(A, B, full=45.0):
    """how much colour must change into how different a colour to make one palette of the other"""
    a, b = [[_lab(c), p] for c, p in A], [[_lab(c), p] for c, p in B]; sa, sb = sum(p for _, p in a) or 1, sum(p for _, p in b) or 1
    for x in a: x[1] /= sa
    for x in b: x[1] /= sb
    way = 0.0
    for d, i, j in sorted((float(np.linalg.norm(x[0] - y[0])), i, j) for i, x in enumerate(a) for j, y in enumerate(b)):
        m = min(a[i][1], b[j][1]); a[i][1] -= m; b[j][1] -= m; way += m * d
    return round(min(1.0, way / full), 3)
def _mean(L): L = [x for x in L if x is not None]; return round(float(np.mean(L)), 3) if L else None
def features(folder):
    c, d = safe.read_json(os.path.join(folder, "code.json")), safe.read_json(os.path.join(folder, "tables.json")) or {"rows": []}; m = c["info"]["seconds"] / 60; R = c["stretches"]; rows = d["rows"]; L = lambda r: r["to"] - r["from"]; T = timing(c)
    def of(q, key, item=None):
        out = []
        for r in rows:
            v = r.get(q) or {}; I = [i for i in v.get(item, []) if isinstance(i, dict)] if item else [v]; out += [(i.get(key), L(r) / len(I)) for i in I if i.get(key)]
        return _share(out)
    W = c["writing"] or []; S = c["sound"]; written = [w for r in rows for w in (r.get("text") or {}).get("writing", []) if isinstance(w, dict) and w.get("job") not in ("in the scene", "mark")]
    return {"cuts": len(c["cuts"]) / m, "lengths": [math.log(L(r)) for r in R], "movements": T["movements"] / m, "movement_s": T["usual_length_s"], "activity": [math.sqrt(x) for x in c["activity"]], "still": float(np.mean([x < 0.004 for x in c["activity"]])), "drawn": np.median([r["drawn_at"] for r in R if r.get("drawn_at")] or [0]),
            "colours": c["palette"], "light": [r["light"] for r in R], "letters": [w["h"] for w in W], "lines": len(W) / m, "line_y": [w["y"] for w in W], "jobs": of("text", "job", "writing"), "comes": of("text", "comes", "writing"), "said": of("text", "said", "writing"), "words_written": len(written) / m,
            "kinds": of("made", "kind", "layers"), "shot": of("made", "shot"), "full": of("made", "full"), "ways": of("move", "way", "things"), "camera": of("move", "camera"), "joins": of("join", "join"), "answers": of("act", "answer"), "talk": len(S["words"]) / m if S["words"] else 0, "silent": bool(S.get("silent")),
            "under": (S["voice_db"] - S["between_words_db"]) if S.get("voice_db") is not None else None, "shape": c["info"]["width"] / c["info"]["height"]}
LAYERS = {
    "picture": lambda a, b: _mean([_apart(a["kinds"], b["kinds"]), _apart(a["shot"], b["shot"]), _apart(a["full"], b["full"])]),
    "colours": lambda a, b: _mean([_palettes(a["colours"], b["colours"]), _spread(a["light"], b["light"], 0.35)]),
    "writing": lambda a, b: _mean([_apart(a["jobs"], b["jobs"]), _apart(a["comes"], b["comes"]), _spread(a["letters"], b["letters"], 0.05), _spread(a["line_y"], b["line_y"], 0.3), _ratio(a["lines"], b["lines"], 4, 1)]),
    "movement": lambda a, b: _mean([_apart(a["ways"], b["ways"]), _apart(a["camera"], b["camera"]), _spread(a["activity"], b["activity"], 0.2), _ratio(a["drawn"], b["drawn"], 3, 1)]),
    "rhythm": lambda a, b: _mean([_ratio(a["cuts"], b["cuts"], 6, 1), _spread(a["lengths"], b["lengths"], 1.0), _ratio(a["movements"], b["movements"], 4, 6), _apart(a["joins"], b["joins"])]),
    "answers": lambda a, b: _apart(a["answers"], b["answers"]) if a["answers"] and b["answers"] else None,
    "sound": lambda a, b: None if a["silent"] or b["silent"] else _mean([_ratio(a["talk"], b["talk"], 3, 5), _spread([a["under"]] if a["under"] is not None else [], [b["under"]] if b["under"] is not None else [], 20)]),
}
JUDGE = """Two videos, A and B, told in tables by watchers. Subjects differ; that does not matter. Would a viewer say: SAME HAND, same kind, same style? For each aspect give 0 (nothing alike) to 10 (the same): "material" (what the pictures are made of and how they are drawn), "look" (colours, letters, ground), "movement" (how things come, move, join), "telling" (how the pictures answer the words, the shape, the thread), "all" (the whole). Then the three largest differences, as things to change in B so that it comes closer to A.
{"material":0,"look":0,"movement":0,"telling":0,"all":0,"change_in_B":["...","...","..."]}"""
def short_tables(folder):
    """the tables small enough to lay two side by side"""
    c, d = safe.read_json(os.path.join(folder, "code.json")), safe.read_json(os.path.join(folder, "tables.json")); i = c["info"]; g = lambda r, q, k: (r.get(q) or {}).get(k) or "-"; T = timing(c)
    head = f"{i['width']}x{i['height']}, {i['seconds']} s, {len(c['cuts'])} cuts, a stretch lasts {T['stretch_usual_s']} s, {T['movements']} movements of {T['usual_length_s']} s; colours " + ", ".join(f"{a} {int(b * 100)}%" for a, b in c["colours"][:6])
    return head + "\n" + "\n".join(f"{k}: {json.dumps(d['whole'].get('repeat', {}).get(k) if d['whole'].get('repeat') else None, ensure_ascii=False)}" for k in ("always", "sorts", "carried")) + "\n" + "\n".join(f"{r['from']}-{r['to']}: {g(r, 'made', 'style')}; " + ", ".join(str(l.get("what")) for l in (r.get("made") or {}).get("layers", [])[:5] if isinstance(l, dict)) + f"; writing {'; '.join(str(w.get('look')) for w in (r.get('text') or {}).get('writing', [])[:2] if isinstance(w, dict))}; {g(r, 'move', 'order')}; {g(r, 'act', 'answer')}" for r in d["rows"])
def alike(a, b, judge=None, answer=ask):
    """two watched folders (or two dicts of features) -> {layer: distance 0 (the same) .. 1}, "all"; judge: a model's name reads both tables as well"""
    fa, fb = a if isinstance(a, dict) else features(a), b if isinstance(b, dict) else features(b); out = {k: f(fa, fb) for k, f in LAYERS.items()}; out["numbers"] = _mean([out[k] for k in ("picture", "colours", "writing", "movement", "rhythm", "answers")])
    if judge:
        j = json_in(answer(judge, [], JUDGE + "\n\n===== A\n" + short_tables(a) + "\n\n===== B\n" + short_tables(b), a, "alike", system="You compare. Answer with only the JSON asked for.")) or {}; out["read"] = {k: j.get(k) for k in ("material", "look", "movement", "telling", "all", "change_in_B")}
        if isinstance(j.get("all"), (int, float)): out["all"] = round(1 - j["all"] / 10, 3)
    out.setdefault("all", out["numbers"]); return out

# ---------- 7. a reference of which there is no file ----------
def by_sheets(sheets, folder):
    """the sheets tools/watch.mjs pictured of a public page (sheet NN.png, info.json, words.txt) -> stills and code.json, as by_code makes them from a file. The video itself is never fetched"""
    d = safe.read_json(os.path.join(sheets, "info.json")); os.makedirs(os.path.join(folder, "stills"), exist_ok=True); T = d["frames"]; P = [Image.open(f).convert("RGB") for f in sorted(glob.glob(os.path.join(glob.escape(sheets), "sheet *.png")))]; up = d["height"] > d["width"]
    w = next(w for w in ([int(d["wide"])] if d.get("wide") else [120, 270] if up else [200, 270]) if P[0].width % w == 0 and P[0].height % round(w * d["height"] / d["width"]) == 0); h = round(w * d["height"] / d["width"]); F = [im.crop((x, y, x + w, y + h)) for im in P for y in range(0, im.height, h) for x in range(0, im.width, w)][:len(T)]; secs = float(d["seconds"])
    for n in range(1, int(secs * STILLS) + 2): k = min(range(len(T)), key=lambda i: abs(T[i] - (n - 1) / STILLS)); F[k].save(os.path.join(folder, "stills", f"{n:05d}.jpg"), quality=90)
    words, W = os.path.join(sheets, "words.txt"), []
    if os.path.isfile(words):                                                  # the page gives a second for each line of words, not for each word: shared out
        with open(words, encoding="utf-8") as h_: M = re.findall(r"^(\d+):(\d\d)\s*\n?(.+)$", h_.read(), re.M)
        L = [(int(m) * 60 + int(s), t.split()) for m, s, t in M]
        for (a, t), b in zip(L, [x[0] for x in L[1:]] + [secs]): W += [[x, round(a + (b - a) * k / len(t), 2), round(a + (b - a) * (k + 1) / len(t), 2)] for k, x in enumerate(t)]
    small = np.stack([np.asarray(im.resize((72, 128) if up else (128, 72))) for im in F]); return _told_code(folder, d.get("title", ""), {"seconds": secs, "width": d["width"], "height": d["height"], "fps": 0, "has_sound": bool(W)}, d.get("cuts") or [], W, small, T)
def by_table(md, folder, seconds, width=1080, height=1920, title="", music=False, notes=""):
    """a shot table that somebody wrote while looking at the pictures (| Seconds | Words | What is on the screen | View | Laid over |) -> the same tables the watchers leave. No model, no pictures"""
    R = []
    for l in md.splitlines():
        c = [x.strip() for x in l.strip().strip("|").split("|")]; m = re.fullmatch(r"([\d.]+)-([\d.]+)", c[0]) if len(c) >= 5 else None
        if m: R.append((float(m[1]), float(m[2]), c[1], c[2], c[3], c[4]))
    if not R: raise ValueError("there is no shot table in it")
    W = [[w, round(a + (b - a) * k / len(t), 2), round(a + (b - a) * (k + 1) / len(t), 2)] for a, b, s, *_ in R for t in [s.split()] for k, w in enumerate(t)]; os.makedirs(folder, exist_ok=True); code = _told_code(folder, title, {"seconds": seconds, "width": width, "height": height, "fps": 60, "has_sound": True}, [r[0] for r in R[1:]], W, None, None); rows = []; code["sound"]["music_told"] = music; code["told"] = notes or "(nothing more)"; safe.write_json(os.path.join(folder, "code.json"), code)      # music_told: the page names a piece; nobody measured it
    for r, (a, b, s, shows, view, over) in zip(code["stretches"], R): rows.append({**{k: r[k] for k in ("n", "from", "to", "begins", "words")}, "made": {"shot": view, "full": "", "style": "", "layers": [{"what": shows, "kind": "game world", "where": "whole picture", "size": "", "look": ""}]}, "text": {"writing": [{"text": over, "job": "laid over", "where": "", "size": "", "look": "", "set": "", "comes": "", "said": ""}]}, "move": {"camera": view, "things": [], "order": "", "end_state": ""}, "act": {}})
    d = {"video": title, "info": code["info"], "rows": rows, "whole": {}, "models": {}, "clock": {}}; safe.write_json(os.path.join(folder, "tables.json"), d); safe.write_text(os.path.join(folder, "tables.txt"), as_text(d, code)); return d
def _told_code(folder, title, info, cuts, W, F, T):
    """code.json with what is known of a video without its file; what was not measured says so"""
    edges = [0.0] + [round(c, 2) for c in cuts if .2 < c < info["seconds"] - .2] + [round(info["seconds"], 2)]; rows = []
    for n, (a, b) in enumerate(zip(edges, edges[1:]), 1):
        f = F[[i for i, t in enumerate(T) if a <= t < b] or [min(range(len(T)), key=lambda i: abs(T[i] - a))]] if F is not None else None; rows.append({"n": n, "from": a, "to": b, "begins": "start" if n == 1 else "cut", "moving_share": 0, "still_share": 0, "moves_where": "not measured", "camera": {"move": "not clear", "speed": 0}, "drawn_at": None, "colours": colours(f) if f is not None else [], "light": round(float(f.mean() / 255), 2) if f is not None else 0, "writing": [], "words": " ".join(w[0] for w in W if a - .05 <= w[1] < b - .05)})
    d = {"video": title, "info": info, "cuts": edges[1:-1], "stretches": rows, "movements": [], "colours": colours(F, 8) if F is not None else [], "palette": colours(F, 24, .008) if F is not None else [], "light": round(float(F.mean() / 255), 2) if F is not None else 0, "grounds": [], "writing": [], "sound": {"every": .05, "db": [], "words": W, "voice_db": None, "between_words_db": None, "pauses": [], "hits": [], "beat": None, "silent": not W}, "together": {}, "activity": []}
    safe.write_json(os.path.join(folder, "code.json"), d); return d

def main(v):
    sys.stdout.reconfigure(encoding="utf-8")
    if len(v) >= 3 and v[0] == "watch": by_code(v[1], v[2]) if "--code" in v else watch(v[1], v[2]); return 0
    if len(v) >= 3 and v[0] == "sheets": by_sheets(v[1], v[2]); "--code" in v or watch("", v[2]); return 0
    if len(v) == 2 and v[0] == "read": print(open(os.path.join(v[1], "tables.txt"), encoding="utf-8").read()); return 0
    if len(v) == 5 and v[0] == "closer": print(closer(v[1], float(v[2]), float(v[3]), v[4])); return 0
    if len(v) >= 3 and v[0] == "alike": print(json.dumps(alike(v[1], v[2], judge="haiku" if "--read" in v else None), ensure_ascii=False, indent=1)); return 0
    print("\n".join(l[2:].rstrip() for l in open(os.path.abspath(__file__), encoding="utf-8").read().splitlines()[:10])); return 2
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
