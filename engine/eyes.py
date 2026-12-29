# HOW AN AGENT WATCHES A VIDEO (29 December 2026, night). No model hears or sees a film here; code turns it into what a model can read: stills in order with their seconds, and measurements.
#   facts(f)            size, length, cuts, the spoken words with their seconds, loudness, pauses, sudden loud moments. Kept by the film's content, worked out once
#   sheet(f, times)     stills side by side, each with its second. Many close together show how something moves
#   camera(f, a, b)     how the whole picture travels from frame to frame: sideways, up and down, zoom, roll, second by second; where nearer things move faster than far ones (the camera itself travels)
#   compare(...)        two stretches of two videos above each other at the same share of their time, with both cameras: what an agent made against what it is learning from
import os, io, sys, json, hashlib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "tools")]
import numpy as np
import places, safe
KEPT = os.path.join(places.STATE, "watched"); W_, H_ = 384, 216
def _say(t): return f"{t:.2f}"
def info(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,avg_frame_rate:stream_side_data=rotation:format=duration", "-of", "json", f], capture_output=True, text=True, timeout=60); d = json.loads(r.stdout or "{}"); v = next((s for s in d.get("streams") or [] if s.get("codec_type") == "video" and s.get("width")), None)
    if not v: raise ValueError("this file has no moving picture")
    a, b = (v.get("avg_frame_rate") or "25/1").split("/"); w, h = v["width"], v["height"]
    if any(abs(int(x.get("rotation") or 0)) % 180 == 90 for x in v.get("side_data_list") or []): w, h = h, w
    return {"w": w, "h": h, "fps": round(float(a) / float(b or 1), 3) if float(b or 1) else 25.0, "seconds": round(float((d.get("format") or {}).get("duration") or 0), 2), "has_sound": any(s.get("codec_type") == "audio" for s in d["streams"])}
def print_of(f): import footage; return footage.print_of(f)
def facts(f, tell=lambda t: None):
    import watch_reference as W, take_apart as T
    d = os.path.join(KEPT, print_of(f)); k = os.path.join(d, "facts.json"); o = safe.read_json(k)
    if o: return o
    os.makedirs(d, exist_ok=True); i = info(f); fps = min(12.0, i["fps"])
    F = W.small_frames(f, {"width": i["w"], "height": i["h"]}, fps); S = T.scenes(F, fps); hard, _, _ = W.changes(F, fps); del F
    try: s = W.hearing(f, d) if i["has_sound"] else {"silent": True}
    except (OSError, ValueError, RuntimeError) as e: print("eyes:", repr(e), flush=True); s = {"lost": True}
    o = {"info": i, "cuts": (C := near_ones([*(x["at"] for x in S if x["hard"]), *(float(x) / fps for x in hard)])), "soft": [x for x in S if not x["hard"] and not any(x["from"] - .15 <= c <= x["to"] + .15 for c in C)], "words": s.get("words") or [], "sound": T.sound_told(s, S, i["seconds"]) if s.get("words") is not None and not s.get("lost") else ["There is no sound." if s.get("silent") else "The sound could not be measured."]}
    safe.write_json(k, o); return o
def near_ones(T):
    out = []
    for t in sorted(T):
        if not out or t - out[-1] > .2: out.append(round(t, 2))
    return out
def still(f, t, w):
    from PIL import Image
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{max(0, t):.3f}", "-i", f, "-frames:v", "1", "-vf", f"scale={w}:-2", "-f", "image2pipe", "-c:v", "mjpeg", "-q:v", "3", "-threads", "2", "-"], capture_output=True, timeout=60); return Image.open(io.BytesIO(r.stdout)).convert("RGB") if r.stdout else None
def sheet(f, times, wide=1560, labels=None):
    """stills side by side -> a picture. As large as they can be"""
    from PIL import Image, ImageDraw, ImageFont
    from concurrent.futures import ThreadPoolExecutor
    i = info(f); n = len(times); tall = i["h"] > i["w"]; cols = min(n, (2 if n <= 2 else 4 if n <= 8 else 6 if n <= 18 else 8) if tall else (1 if n == 1 else 2 if n <= 4 else 3 if n <= 9 else 4 if n <= 16 else 5)); w = min(720 if n <= 2 else 640, wide // cols)
    with ThreadPoolExecutor(3) as X: P = list(X.map(lambda t: still(f, min(t, max(0, i["seconds"] - .04)), w), times))
    h = max([p.height for p in P if p] or [100]); out = Image.new("RGB", (cols * w, -(-n // cols) * h), (20, 20, 20)); D = ImageDraw.Draw(out)
    try: font = ImageFont.truetype("arialbd.ttf", 20)
    except OSError: font = ImageFont.load_default()
    for k, (t, p) in enumerate(zip(times, P)):
        x, y = k % cols * w, k // cols * h; p and out.paste(p, (x, y)); s = (labels[k] if labels else _say(t) + " s"); D.rectangle([x, y, x + 12 + D.textlength(s, font=font), y + 26], fill=(0, 0, 0)); D.text((x + 6, y + 2), s, fill=(255, 220, 60), font=font)
    return out
def jpg(im, most=2000):
    if max(im.size) > most: im.thumbnail((most, most))
    b = io.BytesIO(); im.save(b, "JPEG", quality=84); return b.getvalue()

# ---------- the camera ----------
def greys(f, a, b, fps):
    i = info(f); w, h = (W_, H_) if i["w"] >= i["h"] else (H_, W_); r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{a:.3f}", "-i", f, "-t", f"{b - a:.3f}", "-vf", f"fps={fps},scale={w}:{h},format=gray", "-f", "rawvideo", "-threads", "4", "-"], capture_output=True, timeout=300); return np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w).astype(np.float32)
def _blocks(w, h, B): return [(x, y) for y in np.linspace(0, h - B, 5).astype(int) for x in np.linspace(0, w - B, 7).astype(int)]
def shifts(p, q, B=64):
    """where each block of one picture went in the next one -> [(x, y, dx, dy, how sure)] in points, by phase correlation, to a tenth of a point"""
    h, w = p.shape; win = np.outer(np.hanning(B), np.hanning(B)).astype(np.float32); out = []; XY = _blocks(w, h, B); P = np.stack([p[y:y + B, x:x + B] for x, y in XY]); Q = np.stack([q[y:y + B, x:x + B] for x, y in XY]); live = P.std((1, 2)) > 2.5
    P = (P - P.mean((1, 2), keepdims=True)) * win; Q = (Q - Q.mean((1, 2), keepdims=True)) * win; C = np.fft.rfft2(Q) * np.conj(np.fft.rfft2(P)); C /= np.abs(C) ** .75 + 1e-3; R = np.fft.irfft2(C, (B, B))
    for k, (x, y) in enumerate(XY):
        if not live[k]: continue
        r = R[k]; j, i = np.unravel_index(int(r.argmax()), r.shape); top = r[j, i]; sub = lambda a, b, c: 0 if a + c - 2 * b == 0 else max(-.5, min(.5, .5 * (a - c) / (a - 2 * b + c)))
        dx, dy = i + sub(r[j, i - 1], top, r[j, (i + 1) % B]), j + sub(r[j - 1, i], top, r[(j + 1) % B, i]); dx -= B * (dx > B / 2); dy -= B * (dy > B / 2)
        if abs(dx) < B * .4 and abs(dy) < B * .4: out.append((x + B / 2, y + B / 2, dx, dy, float(top / (r.std() + 1e-6))))
    return np.array(out, np.float64).reshape(-1, 5)
def fit(V, w, h):
    """one movement of the whole picture that most blocks agree with -> (sideways, up/down in points, zoom factor, roll in degrees, share of blocks that agree, what is left over)"""
    V = V[V[:, 4] > 5] if len(V) else V
    if len(V) < 6: return None
    x, y, dx, dy = V[:, 0] - w / 2, V[:, 1] - h / 2, V[:, 2], V[:, 3]; g = np.ones(len(V)); A = np.zeros((2 * len(V), 4)); A[::2] = np.stack([np.ones_like(x), 0 * x, x, -y], 1); A[1::2] = np.stack([0 * x, np.ones_like(x), y, x], 1); b = np.empty(2 * len(V)); b[::2], b[1::2] = dx, dy; m0 = np.array([np.median(dx), np.median(dy), 0, 0]); m = m0
    for _ in range(12):
        e = (A @ m - b).reshape(-1, 2); e = np.hypot(e[:, 0], e[:, 1]); s = max(.25, 1.5 * np.median(e)); g = 1 / (1 + (e / s) ** 2) ** 2; G = np.repeat(g, 2); m = np.linalg.lstsq(A * G[:, None], b * G, rcond=None)[0]
    e = (A @ m - b).reshape(-1, 2); n = np.hypot(e[:, 0], e[:, 1]); return m[0], m[1], 1 + m[2], np.degrees(m[3]), float((n < max(.6, .15 * np.hypot(m[0], m[1]))).mean()), np.stack([V[:, 0] / w, V[:, 1] / h, -e[:, 0], -e[:, 1]], 1)
def camera(f, a, b, every=None):
    """-> {fps, rows: [{t, x, y, zoom, roll, sure}] (the whole way since a: x, y in percent of the picture's width and height, positive x = the camera turns or goes right, positive y = up; zoom 1.2 = closer by a fifth), still, travels, told}"""
    i = info(f); b = min(b, i["seconds"]); a = max(0, a); most = 12.0; fps = min(30.0, i["fps"], max(6.0, 600 / max(.1, b - a))); F = greys(f, a, b, fps); N, h, w = F.shape
    if N < 3: raise ValueError("this stretch is too short to measure")
    x = y = roll = 0.0; zoom = 1.0; rows = [{"t": round(a, 2), "x": 0, "y": 0, "zoom": 1, "roll": 0, "sure": 1}]; near = []; cuts = []; k = 0
    while k < N - 1:
        n = 1; m = fit(shifts(F[k], F[k + 1]), w, h)
        while m and n < 8 and k + n * 2 < N and np.hypot(m[0], m[1]) + (abs(m[2] - 1) + np.radians(abs(m[3]))) * w / 2 < 3.5:      # a small step is measured too small: over more pictures it is true
            m2 = fit(shifts(F[k], F[k + n * 2]), w, h)
            if not m2 or m2[4] < max(.3, m[4] - .25): break
            n, m = n * 2, m2
        D = np.abs(F[k + n] - F[k]).mean(); t = a + (k + n) / fps
        if m is None or m[4] < .15:
            if D > 28: cuts.append(round(t, 2))
            rows.append({**rows[-1], "t": round(t, 2), "sure": 0.0})
        else:
            x -= 100 * m[0] / w / zoom; y += 100 * m[1] / h / zoom; zoom *= m[2]; roll -= m[3]; rows.append({"t": round(t, 2), "x": round(float(x), 2), "y": round(float(y), 2), "zoom": round(float(zoom), 4), "roll": round(float(roll), 2), "sure": round(m[4], 2)}); v = np.hypot(m[0], m[1])
            if v > .6 or abs(m[2] - 1) > .003: near.append((m[5], m))
        k += n
    o = {"from": a, "to": b, "fps": round(fps, 2), "rows": rows, "cuts": cuts}; o["told"] = told(o, near, every); return o
def ease(T, V):
    """how a way begins and ends, from its speed: thirds of its time"""
    s = np.abs(np.gradient(V, T)); top = s.max()
    if top <= 0: return "even"
    n = len(s); a, b, c = s[:max(1, n // 6)].mean() / top, s[n // 3:max(n // 3 + 1, 2 * n // 3)].mean() / top, s[-max(1, n // 6):].mean() / top; return ("even" if min(a, b, c) > .6 else "starts slowly and ends softly" if a < .5 and c < .5 else "starts slowly, fastest at the end" if a < .5 else "fast at once, ends softly" if c < .5 else "uneven")
def told(o, near, every=None):
    R = o["rows"]; T = np.array([r["t"] for r in R]); span = T[-1] - T[0]; every = every or (.1 if span <= 2 else .25 if span <= 6 else .5 if span <= 20 else 1.0); out = ["second | sideways % | up % | zoom | roll deg | sure"]; t = T[0]
    while t <= T[-1] + 1e-6: r = R[int(np.argmin(np.abs(T - t)))]; out.append(f"{t:.2f} | {r['x']:+.1f} | {r['y']:+.1f} | {r['zoom']:.3f} | {r['roll']:+.1f} | {r['sure']:.1f}"); t += every
    W = [("sideways", "x", 1.5, "%"), ("up and down", "y", 1.5, "%"), ("zoom", "zoom", .015, "x"), ("roll", "roll", 1.0, " degrees")]; S = []
    for name, k, least, unit in W:
        V = np.array([r[k] for r in R], float); moved = V.max() - V.min()
        if moved < least: continue
        d = np.abs(np.gradient(V, np.maximum.accumulate(T + np.arange(len(T)) * 1e-6))); on = np.where(d > .12 * d.max())[0]; p = int(d.argmax()); S.append(f"- {name}: from {V[0]:.3g} to {V[-1]:.3g}{unit} (range {moved:.3g}{unit}), moving from {T[on[0]]:.2f} to {T[on[-1]]:.2f} s, fastest at {T[p]:.2f} s with {d[p]:.3g}{unit} a second; {ease(T[on[0]:on[-1] + 1], V[on[0]:on[-1] + 1]) if len(on) > 5 else 'short'}")
    sure = np.mean([r["sure"] for r in R]); lines = ["THE CAMERA, measured from the whole picture. Positive sideways = the camera turns or goes to the right, positive up = upwards; the way counts from the first second of the stretch."] + (S or ["- It stands still (less than can be measured)."])
    if near:
        X = np.concatenate([m[0] for m in near]); way = np.concatenate([np.repeat([[q[1][0], q[1][1]]], len(q[0]), 0) for q in near]); v = np.hypot(way[:, 0], way[:, 1]); far = ((X[:, 2] * way[:, 0] + X[:, 3] * way[:, 1]) / np.maximum(v, .3) ** 2)[v > .6]; Y = X[v > .6][:, 1]
        if len(far) > 30:
            top, low = np.median(far[Y < .35]) if (Y < .35).any() else 0, np.median(far[Y > .65]) if (Y > .65).any() else 0
            if abs(low - top) > .25: lines.append(f"- The {'lower' if low > top else 'upper'} part of the picture moves about {abs(low - top) * 100:.0f}% faster than the {'upper' if low > top else 'lower'}: what is near passes faster than what is far, so the camera itself travels and does not only turn.")
            elif sure > .6: lines.append("- Everything moves together: the camera turns or zooms, or the picture is a flat one that is pushed; it hardly travels through a space.")
    if o["cuts"]: lines.append("- The picture changes at once near " + ", ".join(_say(c) for c in o["cuts"][:20]) + " s; the way is counted on over it, so measure each picture alone.")
    if sure < .45: lines.append(f"- Only {sure * 100:.0f}% of the picture moves as one: much in it moves by itself (or it is dark or empty), so trust the stills more than these numbers.")
    return "\n".join(lines) + "\n\n" + "\n".join(out)
