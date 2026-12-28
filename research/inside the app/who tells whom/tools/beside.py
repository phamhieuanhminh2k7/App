# A sheet of a video's filmed pictures beside the reference:  beside.py <video name> <out.jpg>      (stays under cache/: it holds stills of the reference)
import glob, os, sys, tempfile, subprocess
from PIL import Image, ImageDraw
v, out = sys.argv[1:3]; T = [1.2, 2.4, 3.6, 4.6, 5.6, 6.6, 7.6, 8.6, 9.8, 11.4, 13, 14.6, 16.4, 18, 20, 22, 23.4, 24.5]; W, H = 480, 270
P = max(glob.glob(f"cache/level test/{glob.escape(v)}/frames/*/green"), key=lambda p: (len(os.listdir(p)) > 700, os.path.getmtime(p))); S = Image.new("RGB", (W * 4, H * 9)); q = tempfile.mkdtemp()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "cache/night28/ref/piece.mp4", "-vf", "select='" + "+".join(f"eq(n,{round(t * 30)})" for t in T) + f"',scale={W}:{H}", "-fps_mode", "passthrough", "-threads", "4", os.path.join(q, "%d.jpg")], check=True)
for k, t in enumerate(T):
    f = round(t * 30) + 1; c, r = (k % 2) * 2, k // 2; S.paste(Image.open(os.path.join(q, f"{k + 1}.jpg")), (c * W, r * H)); S.paste(Image.open(f"{P}/f{f:05d}.jpg").convert("RGB").resize((W, H)), ((c + 1) * W, r * H)); ImageDraw.Draw(S).text((c * W + 6, r * H + 4), f"reference {t} s | ours", fill=(255, 255, 0))
S.save(out, quality=85); print(P)
