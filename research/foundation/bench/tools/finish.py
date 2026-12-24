"""facts.json and the sheets of stills of a set. python finish.py "set 03 train journey" """
import json, math, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
S = os.path.join(r"C:\Users\Quan\raw-work\bench", sys.argv[1]); out = []; os.makedirs(os.path.join(S, "sheets"), exist_ok=True)
run = lambda c: subprocess.run(c, capture_output=True, text=True, encoding="utf-8", errors="replace")
old = {f["file"]: f for f in json.load(open(os.path.join(S, "facts.json"), encoding="utf-8"))["files"]} if os.path.exists(os.path.join(S, "facts.json")) else {}
src = {}
for l in open(os.path.join(S, "sources.jsonl"), encoding="utf-8"): r = json.loads(l); src[r["file"]] = r
for f, r in src.items():
    p = os.path.join(S, f)
    if not os.path.exists(p): continue
    i = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,codec_name,width,height,avg_frame_rate", "-of", "json", p]).stdout)
    v = next(s for s in i["streams"] if s["codec_type"] == "video"); a, b = map(int, v["avg_frame_rate"].split("/")); L = float(i["format"]["duration"]); snd = any(s["codec_type"] == "audio" for s in i["streams"])
    vol = [l.split("mean_volume:")[1].strip() for l in run(["ffmpeg", "-nostdin", "-threads", "6", "-i", p, "-vn", "-af", "volumedetect", "-f", "null", "-"]).stderr.splitlines() if "mean_volume:" in l] if snd else []
    n = 24 if L > 20 else 8; cols = 6 if n == 24 else 4; w, h = (320, 180) if v["width"] >= v["height"] else (180, 320); sheet = os.path.join(S, "sheets", f.replace("/", " - ").rsplit(".", 1)[0] + ".jpg")
    if not os.path.exists(sheet):
        t = os.path.join(S, "sheets", "t"); os.makedirs(t, exist_ok=True)
        for k in range(n): run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-threads", "6", "-ss", str(L * (k + .5) / n), "-i", p, "-frames:v", "1", "-vf", f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:-1:-1", os.path.join(t, f"{k:02d}.jpg")])
        run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(t, "%02d.jpg"), "-frames:v", "1", "-vf", f"tile={cols}x{n // cols}", sheet])
        for x in os.listdir(t): os.remove(os.path.join(t, x))
        os.rmdir(t)
    out.append({**r, "length": round(L, 2), "width": v["width"], "height": v["height"], "fps": round(a / b, 3) if b else None, "size_mb": round(int(i["format"]["size"]) / 1e6, 1), "sound_track": snd, "mean_volume": vol[0] if vol else None, "speech": old.get(f, {}).get("speech"), "sheet": os.path.relpath(sheet, S)})
json.dump({"set": sys.argv[1], "files": out}, open(os.path.join(S, "facts.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for o in out: print(o["file"], o["length"], "s", f"{o['width']}x{o['height']}", o["fps"], "sound", o["mean_volume"], "|", o["licence"])
