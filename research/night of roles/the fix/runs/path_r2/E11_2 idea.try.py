import math
def draw(k, s, t, c):
    # night window with moon
    k.rect(0, 0, 1000, 1000, "paper")
    k.rect(-260, -290, 360, 300, "ink", round=30)
    k.circle(-300 + 80*s, -310 - 30*s, 60, "accent")
    k.circle(-275 + 80*s, -330 - 30*s, 52, "ink")
    for i, (x, y) in enumerate([(-180, -380), (-130, -250), (-380, -200), (-210, -190)]):
        k.circle(x, y, 8 + 4*math.sin(t*2 + i*2), "paper")
    # floor
    k.rect(0, 440, 1000, 20, "ink")
    # washing machine doing the work
    shake = 4*math.sin(t*25)*s
    x = 150 + shake
    k.rect(x, 140, 520, 580, "second", round=40)
    k.rect(x, -90, 470, 80, "paper", round=20)
    k.circle(x - 170, -90, 24, "ink")
    k.circle(x + 170, -90, 18, "accent", 0.3 + 0.7*s)
    k.circle(x, 190, 200, "ink")
    k.circle(x, 190, 165, "paper")
    spin = t*4*s
    for i, col in enumerate(["accent", "third", "second", "ink"]):
        a = spin + i*math.pi/2
        r = 40 + 50*s
        k.circle(x + r*math.cos(a), 190 + r*math.sin(a), 48, col)
    k.ring(x, 190, 165, 165, 14, "third")
    # sleeping cat on the floor
    b = 8*math.sin(t*1.8)
    k.circle(-290, 370 - b/2, 75 + b/2, "accent")
    k.circle(-370, 385, 55, "accent")
    k.poly([(-420, 360), (-410, 295), (-375, 340)], "accent")
    k.poly([(-360, 335), (-325, 295), (-320, 365)], "accent")
    k.line(-400, 385, -375, 390, 8, "ink")
    k.line(-355, 390, -330, 385, 8, "ink")
    k.line(-230, 420, -150, 415, 30, "accent")
    # floating Zs
    for i in range(3):
        p = (t*0.35 + i/3) % 1
        zx = -340 + 90*p
        zy = 270 - 230*p
        w = 18 + 24*p
        if s > 0.05:
            size = w*s
            k.line(zx - size, zy - size, zx + size, zy - size, 10, "ink")
            k.line(zx + size, zy - size, zx - size, zy + size, 10, "ink")
            k.line(zx - size, zy + size, zx + size, zy + size, 10, "ink")
