# python stills.py <name> : draws the stills of the set <name> in sets.py, 270 points wide each (a phone at arm's length), side by side -> "<name> sheet.png"
import sys, os, json, importlib.util, tempfile, shutil
from PIL import Image, ImageDraw, ImageFont
sys.stdout.reconfigure(encoding="utf-8")
sp = importlib.util.spec_from_file_location("kinetic", "../../tool/kinetic.py"); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
import re, sets
SEE = "C:/Users/Quan/kinds-work/words/see/look/"; tmp = tempfile.mkdtemp()
def film(look, screen, i):
    said = " ".join(re.sub(r"[*]", "", l if isinstance(l, str) else l.get("say", "")) for l in screen["lines"]); t = K.estimate(said); json.dump(t, open(f"{tmp}/{i}t.json", "w", encoding="utf-8"))
    json.dump({"title": "", "times": f"{tmp}/{i}t.json", "look": look, "screens": [screen]}, open(f"{tmp}/{i}.json", "w", encoding="utf-8"), ensure_ascii=False); return K.Film(f"{tmp}/{i}.json")
def run(name, cols=6, w=270):
    L = getattr(sets, name); h = w * 16 // 9; rows = -(-len(L) // cols); im = Image.new("RGB", (cols * (w + 8), rows * (h + 34)), (120, 120, 120)); d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 17)
    for i, (n, look, screen) in enumerate(L):
        F = film(look, screen, i); bad, tell = F.check(); kit = K.Kit(F.look, .1); X = F.screens[0]; wo = [t for t in X.things if t.kind == "word"]
        print(f"{n}: smallest capital {min(t.px * K.cap(t.font) for t in wo) / 1080 * w:.0f} px of {w}", *["\n     WRONG " + b for b in bad], *["\n     " + b for b in tell if "times)" not in b]); x, y = i % cols * (w + 8), i // cols * (h + 34)
        im.paste(Image.fromarray(F.picture(F.frames - 1)).resize((w, h), Image.LANCZOS), (x, y + 26)); d.text((x + 3, y + 3), n, font=f, fill=(255, 255, 255))
    im.save(f"{name} sheet.png"); shutil.copy(f"{name} sheet.png", SEE + name + ".png")
for n in sys.argv[1:]: run(n)
shutil.rmtree(tmp)
