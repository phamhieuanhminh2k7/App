"""question.py film.mp4 out.mp4 "line|line" : the last picture stays 1.5 seconds more with a question on it (sound untouched)."""
import subprocess, sys, re
sys.argv, a = ["x", ""], sys.argv[1:]
src = open("research/inside the app/one time/v1/finish.py", encoding="utf-8").read(); from PIL import Image; import os
HERE, S = "research/inside the app/one time/v1", 7
exec(src[src.index("F = Image"):src.index("W = [(")])
im = Image.new("RGBA", (720, 1280), (0, 0, 0, 0))
for i, l in enumerate(a[2].split("|")): g = text(l); im.paste(g, (360 - g.width // 2, 980 + 95 * i), g)
im.save(a[1] + ".png"); n = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration", "-of", "csv=p=0", a[0]], capture_output=True, text=True).stdout.strip().strip(","))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-threads", "6", "-i", a[0], "-i", a[1] + ".png", "-filter_complex", f"[0:v]tpad=stop_mode=clone:stop_duration=1.5[v];[v][1:v]overlay=enable='gte(t,{n - .02})'[o]", "-map", "[o]", "-map", "0:a", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "copy", a[1]], check=True); os.remove(a[1] + ".png")
