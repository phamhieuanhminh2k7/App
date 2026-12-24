"""For the owner: the table of step 4 as a picture, and a reference above what the built workflow made. No film is opened: the sheets that lie there are cut up.
  python pictures.py table <choices folder> out.png | side <ref folder> <result sheet.jpg> <tile width> <across> <gap> <top> out.jpg "title" """
import json, os, sys, glob
from PIL import Image, ImageDraw, ImageFont
F = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if b else "segoeui.ttf"), s); D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def table(ch, png):
    S = json.load(open(ch + "/scores.json", encoding="utf-8")); N = {w["id"]: w["name"] for w in json.load(open(D + "/catalogue.json", encoding="utf-8"))["workflows"]}; M = ["haiku", "sonnet", "opus", "code"]; V = sorted({(r["from"], r["part"], r["video"]) for r in S["rows"]}); rh = 54; X = [40, 520, 860, 1200, 1540]; im = Image.new("RGB", (1900, 250 + rh * len(V) + 110), "white"); d = ImageDraw.Draw(im)
    d.text((40, 24), "Did it name the workflow the video really came from?", font=F(40, True), fill="#1B1B1F"); d.text((40, 84), "Every video was made on this PC, so the right answer is known. The chooser saw only what the video is made of.", font=F(24), fill="#555"); d.text((40, 116), "Two tries for each model. Red: what it said instead.", font=F(24), fill="#555")
    for x, t in zip(X, ["Really made by", "Haiku", "Sonnet", "Opus", "No model, only code"]): d.text((x, 176), t, font=F(27, True), fill="#1B1B1F")
    for k, (b, p, v) in enumerate(V):
        y = 226 + k * rh; k % 2 == 0 and d.rectangle([20, y - 6, 1880, y + rh - 8], fill="#F5F5F2"); d.text((40, y + 4), N[b] + (" + Words" if p else ""), font=F(25), fill="#1B1B1F")
        for x, m in zip(X[1:], M):
            R = [r for r in S["rows"] if r["video"] == v and r["model"] == m]
            for n, r in enumerate(R):
                ok = r["right"] and r["part right"]; c = "#1F8A4C" if ok else "#C9392B"; d.ellipse([x + n * 34, y + 8, x + 24 + n * 34, y + 32], fill=c)
            bad = [("+ Words, wrongly" if r["right"] else N.get(r["said"], "none")) for r in R if not (r["right"] and r["part right"])]
            if bad: d.text((x + 34 * len(R) + 8, y + 7), bad[0][:22], font=F(20), fill="#C9392B")
    y = 226 + len(V) * rh + 16; d.text((40, y), "Right", font=F(27, True), fill="#1B1B1F")
    for x, m in zip(X[1:], M):
        s = S["sum"].get(m)
        if s: d.text((x, y), f"{s['all right']} of {s['tries']}", font=F(27, True), fill="#1B1B1F"); d.text((x, y + 38), f"{s['credits'] / s['tries']:.0f} credits, {s['seconds'] / s['tries']:.0f} s", font=F(21), fill="#555")
    im.save(png); print(png)
def stills(folder):
    import re
    e = open(folder + "/evidence.txt", encoding="utf-8").read(); n = int(float(re.search(r"LENGTH ([\d.]+)", e)[1])); out = []; tall = "upright" in e
    for f in sorted(glob.glob(folder + "/sheet *.jpg")):
        im = Image.open(f).convert("RGB"); c, r = (7, 4) if tall else (5, 5); w, h = im.width // c, im.height // r; out += [im.crop((i % c * w, i // c * h, i % c * w + w - 3, i // c * h + h - 3)) for i in range(c * r)]
    return out[:n]
def side(ref, sheet, w, across, gap, top, out, title, n=12):
    A = stills(ref); S = Image.open(sheet).convert("RGB"); rows = S.height; h = round(w * 16 / 9); B = []; y = 0
    while y + h + top <= S.height + 4:
        B += [S.crop((i * (w + gap), y + top, i * (w + gap) + w, y + top + h)) for i in range(across)]; y += h + top + (gap if top == 0 else 0)
    B = [b for b in B if max(b.resize((8, 8)).convert("L").getextrema()) > 40]; pick = lambda L: [L[round(i * (len(L) - 1) / (n - 1))] for i in range(n)]; tw, th = 236, 420; im = Image.new("RGB", (n // 2 * (tw + 8) * 2 + 40, 2 * (th + 70) + 90), "white"); d = ImageDraw.Draw(im); d.text((20, 16), title, font=F(34, True), fill="#1B1B1F")
    for r, (L, t) in enumerate(((pick(A), sys.argv[10] if len(sys.argv) > 10 else "The video that was shown"), (pick(B), "Made by the workflow the app built from it, from other footage of the same person"))):
        y = 80 + r * (th + 70); d.text((20, y), t, font=F(26), fill="#444"); [im.paste(p.resize((tw, th), Image.LANCZOS), (20 + k * (tw + 8), y + 42)) for k, p in enumerate(L)]
    im.save(out, quality=88); print(out, len(A), len(B))
if __name__ == "__main__":
    a = sys.argv[1:]; table(a[1], a[2]) if a[0] == "table" else side(a[1], a[2], *map(int, a[3:7]), a[7], a[8])
