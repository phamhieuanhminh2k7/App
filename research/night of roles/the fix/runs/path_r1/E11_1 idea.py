import math
def draw(k, s, t, c):
    def clamp(v):
        return max(0, min(1, v))

    def box(x, y, a=1):
        k.rect(x, y, 100, 100, "accent", alpha=a, round=12)
        k.rect(x, y, 22, 100, "second", alpha=a)

    # night window that brightens toward morning
    k.rect(0, -285, 920, 370, "ink", alpha=1 - 0.75*s, round=40)
    for i, (x, y) in enumerate([(-370, -400), (-220, -300), (-60, -420), (120, -330), (280, -430), (390, -270)]):
        k.circle(x, y, 7 + 3*math.sin(2*t + i), "paper", 1 - s)

    # moon drifts and fades, sun rises
    mx = -280 + 180*s
    my = -320 + 130*s
    k.circle(mx, my, 70, "paper", 1 - s)
    k.circle(mx + 32, my - 20, 58, "ink", 1 - s)
    sy = -120 - 210*s
    k.circle(250, sy, 75, "third", clamp(s*2))

    # conveyor belt
    k.rect(-220, 210, 500, 70, "ink", round=35)
    for i in range(5):
        x = -425 + 102*i
        a = 3*t + i
        k.circle(x, 210, 24, "paper")
        k.line(x, 210, x + 22*math.cos(a), 210 + 22*math.sin(a), 8, "ink")
    k.rect(-380, 350, 30, 210, "ink")
    k.rect(-60, 350, 30, 210, "ink")

    # boxes riding the belt
    for i in range(3):
        p = (t*0.22 + i/3) % 1
        box(-400 + 370*p, 125, clamp(min(p, 1 - p)*8))

    # machine hood feeding the belt
    k.rect(-405, 80, 130, 210, "second", round=30)
    k.circle(-405, 35, 25, "third" if math.sin(5*t) > 0 else "paper")

    # finished pile grows overnight
    spots = [(120, 400), (240, 400), (360, 400), (180, 295), (300, 295), (240, 190)]
    for i, (x, y) in enumerate(spots):
        p = clamp(s*6.5 - i)
        if p > 0:
            box(x, y - 180*(1 - p)*(1 - p), clamp(p*3))

    k.line(-480, 455, 480, 455, 14, "ink")
