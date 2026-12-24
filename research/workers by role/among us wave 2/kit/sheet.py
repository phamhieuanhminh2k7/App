# lays stills into one picture: rows = ways, columns = moments. No drawing of the films themselves here.
import sys, json
from PIL import Image, ImageDraw, ImageFont
def font(s, bold=False): return ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if bold else "arial.ttf"), s)
def wrap(d, text, f, room):
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split():
            if line and d.textlength(line + " " + w, font=f) > room: out.append(line); line = w
            else: line = (line + " " + w).strip()
        out.append(line)
    return out
def make(title, seconds, rows, out, tw=340):
    """rows = [(name, small text, [6 files])]; seconds = column heads (or per row list in rows as 4th item)"""
    LW, G, HH = 340, 6, 120
    ims = [[Image.open(f).convert("RGB") for f in r[2]] for r in rows]
    th = round(tw * ims[0][0].height / ims[0][0].width)
    n = len(seconds); W = LW + n * (tw + G); H = HH + len(rows) * (th + G)
    S = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(S)
    d.text((16, 16), title, font=font(46, True), fill=(0, 0, 0))
    for i, s in enumerate(seconds): d.text((LW + i * (tw + G) + tw // 2, HH - 28), str(s), font=font(30, True), fill=(0, 0, 0), anchor="ms")
    for k, r in enumerate(rows):
        y = HH + k * (th + G); d.rectangle([0, y, LW - 8, y + th], fill=(238, 238, 238))
        yy = y + 14
        for l in wrap(d, r[0], font(36, True), LW - 36): d.text((14, yy), l, font=font(36, True), fill=(0, 0, 0)); yy += 42
        yy += 12
        for l in wrap(d, r[1], font(28), LW - 36): d.text((14, yy), l, font=font(28), fill=(40, 40, 40)); yy += 34
        for i, im in enumerate(ims[k]): S.paste(im.resize((tw, th), Image.LANCZOS), (LW + i * (tw + G), y))
    if S.width > 2400: S = S.resize((2400, round(S.height * 2400 / S.width)), Image.LANCZOS)
    S.save(out); print(out, S.size)
