from actors import *
import mc_film
P = (4975, G + 30, 490); o = OUT + " trial"; fr = []
s = Shot(9001, 9003, P, None, name="shieldtest")
def d(s, i, t):
    s.cam(((4975, G + 30, 484), (4969, G + 30, 490), (4975, G + 30, 496))[i], P, .5, 40)
    s.item("s", "shield", T(*P)); s.cube("x", "red_concrete", (P[0] + .5, P[1], P[2]), (1, .02, .02), None, 15); s.cube("y", "lime_concrete", (P[0], P[1] + .5, P[2]), (.02, 1, .02), None, 15); s.cube("z", "blue_concrete", (P[0], P[1], P[2] + .5), (.02, .02, 1), None, 15)
s.draw = d; print(mc_film.run(s.compile(), o, size=(720, 1280), name="sets"))
from PIL import Image
im = Image.new("RGB", (1500, 900))
for k in range(3): im.paste(Image.open(f"{o}\\f0900{k+1}.png").convert("RGB").crop((110, 340, 610, 940)).resize((500, 600)), (k * 500, 0))
im.save(o + "\\sh.png")
