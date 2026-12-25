# The finished shorts, every picture and the sound, with the measures of research/inside the app/watched. Free.
#   check.py code <A|B>      every picture by code, the sound in numbers, the film heard again and compared word by word with the talk
#   check.py strip <A|B> <out.jpg> <from s> <to s> <every n-th picture> [cols]      consecutive pictures
import json, os, subprocess, sys
D = os.path.join("research", "inside the app", "watched"); sys.path[:0] = [D, os.path.join("research", "inside the app", "one time"), "engine"]; do, k, *a = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.stdout.reconfigure(encoding="utf-8")
import glob, re, films as F, bench as B, safe
v = os.path.basename(safe.read_json(os.path.join("cache", "talk short", "videos.json"))[k]); d = os.path.join("cache", "talk short", v, "maker"); film = max(glob.glob(os.path.join(glob.escape(d), "films", "film v*.mp4")), key=lambda f: int(re.findall(r"v(\d+)\.mp4", f)[0])); n = "cat" if k == "A" else "z"
W = safe.read_json(os.path.join(d, "words.json")); F.film = lambda _: film; F.voice = lambda _: os.path.join(d, "voice.wav"); F.words = lambda _: [(w, round(b * 30) + 1) for w, b, e in W]
if do == "code":
    import motion, hearing
    m = motion.look(n); s = hearing.numbers(n); h = hearing.said(n); t = h.pop("times"); s["later_or_earlier_than_planned"] = [(w, p, q - p) for w, p, q, e, g in t if abs(q - p) > 3]; r = {"film": film, "movement": m, "sound": s, "heard": h}; o = os.path.join("research", "inside the app", "talk", f"check {v}.json"); safe.write_text(o, json.dumps(r, indent=1, ensure_ascii=False, default=str)); print(json.dumps(r, ensure_ascii=False, default=str))
else:
    out, x, y, step = a[0], float(a[1]), float(a[2]), int(a[3]); up = k == "B"; cols = int(a[4]) if len(a) > 4 else (10 if up else 6); w, h = (216, 384) if up else (480, 270); import numpy as np; from PIL import Image
    p = subprocess.run(["ffmpeg", "-v", "error", "-threads", "4", "-ss", f"{x:.3f}", "-t", f"{y - x + .02:.3f}", "-i", film, "-vf", f"scale={w}:{h}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout; V = np.frombuffer(p, np.uint8).reshape(-1, h, w, 3); C = [(Image.fromarray(V[i]), f"{x + i / 30:.2f}") for i in range(0, len(V), step)]; B.board([C[i:i + cols] for i in range(0, len(C), cols)], cols, w if cols <= (1900 // w) else 1900 // cols).save(out, quality=88); print(len(C))
