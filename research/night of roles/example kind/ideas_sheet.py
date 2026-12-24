# ideas.png: the same five moments as Opus planned them (left) and as the cheapest acceptable planner did (right)
import os, sys, tempfile, shutil
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from shoot import node
from talk import words, moments
from PIL import Image, ImageDraw, ImageFont
W = words(); M = moments(W); pick = [9, 13, 15, 20, 23]; w, h = 480, 270
ts = [round(M[m - 1]["e"] - .15, 2) for m in pick]
im = Image.new("RGB", (w * 2 + 12, 34 + len(pick) * (h + 30)), (45, 45, 50)); d = ImageDraw.Draw(im); font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
for col, (run, name) in enumerate((("a_opus", "(a) Opus, $0.104 a plan"), ("c_sheet", "(c) Sonnet + the sheet, $0.065"))):
    tmp = tempfile.mkdtemp(prefix="exk-"); node(os.path.join(H, "runs", run, "job.json"), "stills", ",".join(map(str, ts)), tmp)
    d.text((col * (w + 12) + 6, 6), name, font=font, fill=(255, 255, 255))
    for k, m in enumerate(pick):
        y = 34 + k * (h + 30); im.paste(Image.open(os.path.join(tmp, f"s{k:02d}.jpg")).resize((w, h), Image.LANCZOS), (col * (w + 12), y + 26))
        d.text((col * (w + 12) + 4, y + 4), " ".join(W[i]["w"] for i in range(M[m - 1]["from"], M[m - 1]["to"] + 1)), font=font, fill=(255, 220, 60))
    shutil.rmtree(tmp, True)
im.save(os.path.join(H, "ideas.png"))
