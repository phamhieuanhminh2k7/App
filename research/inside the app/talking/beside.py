# The same shots of video 3: lead 1's Animator on the left, the line on the right (four stills each).   python "research/inside the app/talking/beside.py" <film folder> <out.png> <shot> [...]
import sys, os, json, glob
from PIL import Image, ImageDraw, ImageFont
F, out, N = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]; P = "cache/inside the app/user/projects/buckets_are_the_strongest_item/flow"; c = json.load(open(sorted(glob.glob(glob.escape(P) + "/stills/v*.json"))[-1], encoding="utf-8"))["files"]; w, h = 124, 220; f = ImageFont.truetype("arialbd.ttf", 18)
s = Image.new("RGB", (40 + 8 * w + 12, 24 + len(N) * h), "white"); d = ImageDraw.Draw(s); d.text((42, 2), "Sonnet writes everything (lead 1)", font=f, fill="black"); d.text((52 + 4 * w, 2), "the line (small workers)", font=f, fill="black")
for r, n in enumerate(N):
    y = 24 + r * h; d.text((4, y + 90), str(n), font=f, fill="black"); a = Image.open("cache/inside the app/user/projects/" + next(x for x in c if f"Shot {n:02d} " in x).split("/projects/")[1]).convert("RGB"); W = a.width // 4; H = W * 1280 // 720
    for k in range(4): s.paste(a.crop((k * W, 0, k * W + W, min(H, a.height))).resize((w, h), Image.LANCZOS), (40 + k * w, y))
    g = glob.glob(os.path.join("cache/talking/videos", F, "flow", "mc", "drafts", f"Shot {n} *.png"))
    if g:
        b = Image.open(max(g, key=os.path.getmtime)).convert("RGB"); W = b.width // 3; H = W * 1280 // 720
        for j, k in enumerate((0, 2, 3, 5)): s.paste(b.crop((k % 3 * W, k // 3 * H, k % 3 * W + W, k // 3 * H + H)).resize((w, h), Image.LANCZOS), (52 + (4 + j) * w, y))
s.save(out); print(out, s.size)
