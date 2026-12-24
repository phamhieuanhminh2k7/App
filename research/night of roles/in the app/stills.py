# 8 small stills at the same seconds, one row a variant, through the PC's one lock: python stills.py out.png a b c ... (--all v: every screen of one variant)
import os, sys, json
sys.path[:0] = ["engine", "research/kinds by skill/words on screen/tool"]
import safe, kinetic
from PIL import Image, ImageDraw, ImageFont
H = "research/night of roles/in the app"; AT = [2.7, 7.4, 13.8, 18.8, 23.0, 28.0, 33.0, 45.6]
NAMES = {"a": "a  Opus + skill", "b": "b  Opus, short order", "c": "c  Sonnet + skill", "d": "d  Sonnet + skill + sheet", "e": "e  Sonnet plans, Opus checks all", "f": "f  Opus first by the sheet, Sonnet rest", "g": "g  Router with the sheet (3 seats)", "g2": "g2 Router, own judgement", "h": "h  Sonnet passes up, with sheet", "h2": "h2 Sonnet passes up, own judgement"}
def film(v):
    d = open(f"{H}/runs/{v}/build folder.txt", encoding="utf-8").read().strip(); return kinetic.Film(f"{d}/score.json")
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); out, vs = sys.argv[1], sys.argv[2:]; w, h = 216, 384
    with safe.heavy("night: stills of words in the app"):
        if vs[0] == "--all":
            F = film(vs[1]); P = [(F.picture(x.t1 - 1, .3, blur=False), f"{x.n}: {(x.t1 - 1) / 30:.1f}") for x in F.screens]; kinetic.sheet(P, 8, out, 200)
        else:
            f = ImageFont.truetype("arialbd.ttf", 24); im = Image.new("RGB", (len(AT) * (w + 6), len(vs) * (h + 42)), (40, 40, 40)); d = ImageDraw.Draw(im)
            for r, v in enumerate(vs):
                F = film(v); y = r * (h + 42); d.text((8, y + 8), NAMES[v] + "      seconds " + ", ".join(str(a) for a in AT), font=f, fill=(255, 255, 255))
                for i, a in enumerate(AT): im.paste(Image.fromarray(F.picture(min(F.frames - 1, int(a * 30)), .3, blur=False)).resize((w, h), Image.LANCZOS), (i * (w + 6), y + 40))
            im.save(out)
    print("ok", out)
