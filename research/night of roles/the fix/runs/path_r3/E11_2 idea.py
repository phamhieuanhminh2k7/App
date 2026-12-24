import math
def draw(k, s, t, c):
    # night sky room: a washing machine working while the moon crosses the window
    k.rect(0, 0, 1000, 1000, "paper")
    # window
    k.rect(0, -285, 640, 330, "ink", round=30)
    mx = -220 + 440*s
    my = -270 - 80*math.sin(math.pi*s)
    k.circle(mx, my, 55, "second")
    k.circle(mx+24, my-16, 48, "ink")
    for i, (x, y) in enumerate([(-260,-390),(-120,-220),(60,-400),(180,-200),(270,-340),(-40,-310)]):
        k.circle(x, y, 7 + 3*math.sin(t*2+i*1.7), "paper")
    k.rect(0, -285, 16, 330, "paper")
    # floor
    k.rect(0, 440, 1000, 20, "ink")
    # washing machine
    shake = 5*math.sin(t*22)*math.sin(math.pi*min(1, max(0, s)))
    x = -170 + shake
    k.rect(x, 180, 440, 500, "accent", round=45)
    k.rect(x, -20, 380, 60, "paper", round=20)
    k.circle(x-140, -20, 18, "ink")
    k.circle(x-85, -20, 18, "third")
    k.rect(x+90, -20, 130, 26, "ink", round=10)
    k.rect(x+90, -20, 10+110*s, 14, "second", round=6)
    k.circle(x, 220, 165, "ink")
    k.circle(x, 220, 135, "paper")
    a = t*3 + s*12
    for i, col in enumerate(["second", "third", "accent", "second", "third"]):
        b = a + i*2*math.pi/5
        k.circle(x+72*math.cos(b), 220+72*math.sin(b), 48, col)
    k.ring(x, 220, 135, 135, 14, "ink")
    # sleeping cat on a cushion
    br = 8*math.sin(t*1.8)
    k.rect(265, 405, 330, 55, "third", round=27)
    k.circle(290, 320-br/2, 90+br/2, "ink")
    k.circle(190, 340, 62, "ink")
    k.poly([(135,310),(145,240),(190,285)], "ink")
    k.poly([(195,283),(240,245),(245,315)], "ink")
    k.line(150, 342, 180, 350, 8, "paper")
    k.line(205, 350, 232, 340, 8, "paper")
    k.line(350, 370, 230, 390, 34, "ink")
    # floating Z's
    for i in range(3):
        p = (t*0.35 + i/3) % 1
        zx = 230 + 140*p
        zy = 220 - 190*p
        r = 16 + 22*p
        k.line(zx-r, zy-r, zx+r, zy-r, 11, "accent")
        k.line(zx+r, zy-r, zx-r, zy+r, 11, "accent")
        k.line(zx-r, zy+r, zx+r, zy+r, 11, "accent")