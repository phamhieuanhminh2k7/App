# Cuts the map's stills out of their sheets and lays all stills on numbered contact sheets for the ones who look: C:/Users/Quan/raw-work/resources/look/sheet NN.jpg + sheets.json
import os, sys, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); W = "C:/Users/Quan/raw-work/resources/"; import items_2d as A, items_more as B
from PIL import Image, ImageDraw, ImageFont
for style in ("paper", "night", "atlas"):
    L = [r for r in B.R if r["kit"] == "map" and r.get("style", "paper") == style]
    for q in range(0, len(L), 12):
        im = Image.open(f"{W}map/{style} {q}.jpg").convert("RGB")
        for n, r in enumerate(L[q:q + 12]): x, y = n % 4 * 480, n // 4 * 879; im.crop((x, y + 26, x + 480, y + 879)).resize((340, 604), Image.LANCZOS).save(f"{W}map/{r['id']}.png")
R = [r for r in A.R + B.R if r["section"] != "none"]; os.makedirs(W + "look", exist_ok=True); F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 20); out = {}
for q in range(0, len(R), 12):
    P = R[q:q + 12]; im = Image.new("RGB", (6 * 350, 2 * 640), "#222"); d = ImageDraw.Draw(im); out[q // 12 + 1] = [{"id": r["id"], "section": r["section"], "name": r["name"], "call": r["call"][:600]} for r in P]
    for n, r in enumerate(P):
        x, y = n % 6 * 350 + 5, n // 6 * 640 + 30; f = f"{W}{r.get('kit', '2d')}/{r['id']}.png"; d.text((x, y - 26), r["id"], font=F, fill="#ffe14d")
        if os.path.isfile(f): im.paste(Image.open(f).convert("RGB"), (x, y))
    im.save(f"{W}look/sheet {q // 12 + 1:02d}.jpg", quality=88)
json.dump(out, open(W + "look/sheets.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(len(out), "sheets", len(R))
