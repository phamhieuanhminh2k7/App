"""Is the figure right? Which way do axe, shield, stick lie? Stills only."""
from rm import *
import world
x, y, z = 4000, G, 490
s = Shot("rig", 1, 8, (x, y, z), fov=50)
a = Fig(s); b = Fig(s, dict(head="quartz_slab", body="white_concrete", arm="light_gray_concrete", leg="light_gray_concrete")); c = Fig(s, dict(head="smooth_stone_slab", body="calcite", arm="diorite", leg="calcite"))
axe = s.item("stone_axe"); sh = s.item("shield"); boat = Boat(s); lab = Label(s, "1.80 m"); st = s.item("stick")
for i in s.pictures():
    a.set((x - 2, y, z), 180, armR=70, armL=20, legR=20, legL=-20, nod=10); b.set((x, y, z), 180, armR=i * 20, outL=60); c.set((x + 2, y, z), 180, sit=1)
    axe.put((x - 2, y + 3.4, z), I4, 1.5); sh.put((x, y + 3.4, z), I4, 1.5); st.put((x + 2, y + 3.4, z), yawq(180), 1.5)
    boat.set((x, y + 5.2, z), 0, 1., row=i * .5); lab.set((x - 1.2, y, z), (x - 1.2, y + 1.8, z), 1, off=(-.1, 1, 0), tickdir=(1, 0, 0))
    ang = math.radians(-90 + (i - 1) * 45); s.snap(aim((x + 9 * math.cos(ang), y + 3.5, z + 9 * math.sin(ang)), (x, y + 3, z), 50, .5))
out = s.film(picks=range(1, 9)); sheet(range(1, 9), HERE + "rig.png", DRAFT, 300, 8)
