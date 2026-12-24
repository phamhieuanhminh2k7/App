"""Words and numbers."""
import sys; sys.path.insert(0, "research/minecraft film/tests/items")
from lib import *
cam = front(8)
dark, clear = argb(200, 0, 0, 0), 0
c = [text("a", "No background", (CX, CY + 3.3, .5), 2.2, "white", clear, ",shadow:1b"),
     text("b", "Dark background", (CX, CY + 2.1, .5), 2.0, "yellow", dark),
     text("c", "Solid colour", (CX, CY + .9, .5), 2.4, "white", argb(255, 200, 30, 30), bold=True),
     text("d", "Hex colour", (CX, CY - .3, .5), 2.4, "#ff7a00", clear, ",shadow:1b", bold=True),
     text("n", "0", (CX, CY - 2.9, .5), 7, "#ffe14d", clear, ",shadow:1b", bold=True),
     text("l", "blocks mined", (CX, CY - 3.6, .5), 2, "white", clear, ",shadow:1b")]
fr = start(c, cam)
for i in range(75):
    v = round(1000 * ease(i / 60))
    s = 7 + (1.2 * math.sin(math.pi * (i - 60) / 10) if 60 <= i <= 70 else 0)
    fr.append({"cmd": [merge("n", f'text:{{text:"{v}",color:"#ffe14d",bold:true}},{tr(s)}')], "cam": cam, "settle": 2, "file": "x"})
shoot("3a words and a number", fr, [1, 15, 25, 35, 50, 66, 75])

c = [text("w", "Fixed on the wall", (CX, CY - 1.6, -2.95), 2.2, "black", clear),
     text("f", "Faces the camera", (CX, CY + 1, .5), 1.8, "yellow", dark, ',billboard:"center"'),
     text("v", "Only turns sideways", (CX, CY - .4, .5), 1.5, "white", dark, ',billboard:"vertical"')]
fr = start(c, cam)
for i in range(75):
    a = math.radians(-55 + 110 * ease(i / 74))
    p = (CX + 8 * math.sin(a), CY + 3 * math.sin(math.pi * i / 74), 8 * math.cos(a))
    fr.append({"cam": mc_film.look(p, (CX, CY, 0)), "settle": 2, "file": "x"})
shoot("3b facing or fixed", fr, [1, 13, 25, 38, 50, 62, 75])
