import math
def draw(k, s, t, c):
    # night sky window
    k.rect(-230, -220, 420, 400, "ink", round=40)
    k.circle(-300 + 140*s, -250 - 60*math.sin(math.pi*s), 65, "paper")
    k.circle(-272 + 140*s, -270 - 60*math.sin(math.pi*s), 58, "ink")
    for i, (x, y) in enumerate([(-370, -360), (-90, -340), (-130, -160), (-360, -100), (-220, -80)]):
        k.circle(x, y, 8 + 4*math.sin(t*2 + i*1.7), "paper")
    k.rect(-230, -220, 16, 400, "paper")
    k.rect(-230, -220, 420, 16, "paper")

    # floor
    k.rect(0, 440, 1000, 30, "ink", round=15)

    # washing machine, doing the work
    j = 4*s*math.sin(t*18)
    x = 170 + j
    k.rect(x, 170, 480, 510, "accent", round=45)
    k.rect(x, -30, 420, 70, "paper", round=25)
    k.circle(x - 150, -30, 22, "second")
    k.circle(x - 85, -30, 22, "third")
    k.rect(x + 100, -30, 160, 28, "ink", round=14)
    k.rect(x + 25 + 75*s, -30, 10 + 150*s, 28, "third", round=14)
    k.circle(x, 220, 180, "paper")
    k.circle(x, 220, 145, "ink")
    a = t*4*s
    for i, col in enumerate(["second", "third", "paper", "second"]):
        b = a + i*math.pi/2
        k.circle(x + 75*math.cos(b)*s + (i - 1.5)*45*(1 - s),
                 220 + 75*math.sin(b)*s + 85*(1 - s), 42, col)
    k.ring(x, 220, 145, 145, 14, "second")

    # sleeping cat on the floor
    br = 7*math.sin(t*1.8)
    k.circle(-270, 360 - br, 85 + br, "second")
    k.rect(-270, 390, 250, 80, "second", round=40)
    k.circle(-360, 365, 62, "second")
    k.poly([(-415, 335), (-405, 270), (-368, 308)], "second")
    k.poly([(-352, 308), (-315, 270), (-305, 335)], "second")
    k.line(-395, 365, -370, 372, 8, "ink")
    k.line(-350, 372, -325, 365, 8, "ink")

    # floating Zs
    for i in range(3):
        p = (t*0.3 + i/3) % 1
        zx = -340 + 120*p
        zy = 240 - 190*p
        w = 16 + 24*p
        k.line(zx - w, zy - w, zx + w, zy - w, 11, "ink" if zy > -10 else "paper")
        k.line(zx + w, zy - w, zx - w, zy + w, 11, "ink" if zy > -10 else "paper")
        k.line(zx - w, zy + w, zx + w, zy + w, 11, "ink" if zy > -10 else "paper")
