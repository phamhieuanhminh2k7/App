import math
def draw(k, s, t, c):
    # night window with moon and stars
    k.rect(0, -250, 900, 420, "ink", round=40)
    mx = -300 + 560*s
    my = -270 - 90*math.sin(math.pi*s)
    k.circle(mx, my, 70, "paper")
    k.circle(mx+32, my-20, 60, "ink")
    for i, (x, y) in enumerate([(-370,-390), (-180,-190), (-40,-400), (140,-160), (300,-390), (390,-230)]):
        k.circle(x, y, 7 + 4*math.sin(t*2+i), "paper")

    # floor
    k.rect(0, 440, 960, 24, "ink", round=12)

    # washing machine working
    shake = 4*math.sin(t*22)
    k.rect(-150+shake, 190, 440, 470, "second", round=45)
    k.rect(-150+shake, 10, 390, 70, "paper", round=20)
    k.circle(-300+shake, 10, 20, "accent")
    k.circle(-240+shake, 10, 20, "ink")
    k.circle(-150+shake, 230, 160, "ink")
    k.circle(-150+shake, 230, 132, "paper")
    a = t*3 + s*6
    for i, col in enumerate(["accent", "third", "second"]):
        b = a + i*2.094
        k.circle(-150+shake+65*math.cos(b), 230+65*math.sin(b), 52, col)

    # folded pile grows while you sleep
    k.rect(270, 370, 300, 115, "third", round=25)
    for i, col in enumerate(["accent", "paper", "second", "accent"]):
        p = min(1, max(0, s*4 - i))
        if p > 0:
            y = 285 - i*55 - (1-p)*120
            k.rect(270, y, 250, 55, "ink", alpha=p, round=18)
            k.rect(270, y, 234, 41, col, alpha=p, round=14)

    # sleeping z's
    for i in range(3):
        u = (t*0.35 + i/3) % 1
        x = 190 + 150*u
        y = 30 - 120*u
        w = 18 + 24*u
        k.line(x-w, y-w, x+w, y-w, 12, "accent")
        k.line(x+w, y-w, x-w, y+w, 12, "accent")
        k.line(x-w, y+w, x+w, y+w, 12, "accent")
