# The same free numbers and the sheet for every one of the nine films. Runs inside the lock: python heavy.py <log> "<what>" -- python measure.py <kind> <way>
import json, os, subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.stdout.reconfigure(encoding="utf-8"); W = "C:/Users/Quan/raw-work/new kind"; k, n = sys.argv[1:3]; d = f"{W}/{k}/way {n}"; out = f"{W}/judged"; os.makedirs(out, exist_ok=True); R = {}
def sh(*a): return subprocess.run(a, capture_output=True)
def sound(f): return np.frombuffer(sh("ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "8000", "-").stdout, np.float32)
S = json.load(open(f"{W}/{k}/given/times.json", encoding="utf-8"))["sentences"]; v = sound(f"{W}/{k}/given/voice.wav"); font = lambda s: ImageFont.truetype("arial.ttf", s)
for name in ("video first", "video"):
    f = f"{d}/{name}.mp4"
    if not os.path.isfile(f): continue
    p = json.loads(sh("ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,avg_frame_rate:format=duration,size", "-of", "json", f).stdout); V = next(s for s in p["streams"] if s["codec_type"] == "video"); L = float(p["format"]["duration"]); a = sound(f); r = {"seconds": round(L, 2), "size": f"{V['width']}x{V['height']}", "fps": V["avg_frame_rate"], "MB": round(int(p["format"]["size"]) / 1e6, 1)}
    if len(a) > 8000:
        m = min(len(a), len(v), 8000 * 20); A, B = np.fft.rfft(a[:m], 2 * m), np.fft.rfft(v[:m], 2 * m); c = np.fft.irfft(A * np.conj(B)); i = int(np.argmax(c)); i = i - 2 * m if i > m else i; r["voice"] = {"like_the_given": round(float(c.max() / (np.linalg.norm(a[:m]) * np.linalg.norm(v[:m]) + 1e-9)), 3), "late_by_s": round(i / 8000, 3)}
    g = np.frombuffer(sh("ffmpeg", "-v", "error", "-i", f, "-vf", "fps=10,scale=108:192,format=gray", "-f", "rawvideo", "-").stdout, np.uint8).reshape(-1, 192, 108).astype(np.int16); e = np.abs(np.diff(g, axis=0)); move = (e > 6).mean((1, 2)); still = move < .001; run = best = 0
    for x in still: run = run + 1 if x else 0; best = max(best, run)
    r.update(still_share=round(float(still.mean()), 2), longest_still_s=round(best / 10, 1), nearly_one_colour_share=round(float((g.std((1, 2)) < 6).mean()), 2)); R[name] = r
    raw = sh("ffmpeg", "-v", "error", "-i", f, "-vf", "fps=30,select=eq(mod(n\\,60)\\,30),scale=324:576", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-").stdout; F = np.frombuffer(raw, np.uint8).reshape(-1, 576, 324, 3); C = 8; rows = -(-len(F) // C); page = Image.new("RGB", (C * 334, rows * 640), "white"); q = ImageDraw.Draw(page)
    for j, x in enumerate(F):
        X, Y = j % C * 334, j // C * 640; page.paste(Image.fromarray(x), (X, Y)); t = j * 2 + 1.0; w = [("[" + y["w"] + "]") if y["s"] <= t < max(y["e"], y["s"] + .3) else y["w"] for s in S for y in s["words"] if t - 1 <= y["s"] < t + 1]; q.text((X + 4, Y + 580), f"{t:.0f} s", font=font(20), fill="red"); q.text((X + 4, Y + 604), " ".join(w)[:44], font=font(17), fill="black")
    page.save(f"{out}/{k} way {n} {name}.jpg", quality=86)
    np.save(f"{out}/{k} way {n} {name}.npy", F)
json.dump(R, open(f"{out}/{k} way {n}.json", "w"), indent=1); print(json.dumps(R, indent=1))
