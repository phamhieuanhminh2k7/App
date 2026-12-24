import math
def draw(k, s, t, c):
    # A bell that swings while ringing, then droops and falls asleep.
    a = (1 - s) * math.sin(t * 9) * 0.3 + s * 0.22
    ca, sa = math.cos(a), math.sin(a)

    def p(x, y):
        y2 = y + 330
        return (x * ca - y2 * sa, x * sa + y2 * ca - 330)

    k.rect(0, -400, 420, 40, "ink", round=20)
    k.line(0, -400, *p(0, -250), 24, "ink")

    # clapper
    b = a + (1 - s) * math.sin(t * 9 - 1.2) * 0.3
    cx, cy = -math.sin(b) * 600, -330 + math.cos(b) * 600
    k.circle(cx, cy, 65, "ink")

    # bell body
    pts = []
    for i in range(21):
        u = math.pi + math.pi * i / 20
        pts.append(p(180 * math.cos(u), -80 + 180 * math.sin(u)))
    pts += [p(200, 120), p(300, 220), p(-300, 220), p(-200, 120)]
    k.poly(pts, "accent")
    k.line(*p(-310, 225), *p(310, 225), 44, "ink")

    # eyes: open, then closing
    for x in (-75, 75):
        h = 34 * (1 - s)
        if h > 8:
            k.circle(*p(x, -50), h, "ink")
        else:
            k.line(*p(x - 38, -50), *p(x + 38, -50), 16, "ink")

    # ringing marks fade out
    if s < 0.98:
        w = 22 * (1 - s)
        for d in (-1, 1):
            k.line(d * 350, -80, d * 440, -130, w, "second")
            k.line(d * 370, 40, d * 475, 40, w, "second")
            k.line(d * 350, 160, d * 440, 210, w, "second")

    # Z letters rise in
    for i in range(3):
        g = max(0, min(1, s * 3 - i))
        if g > 0:
            r = (28 + i * 14) * g
            x = 220 + i * 90
            y = -150 - i * 105 + math.sin(t * 2 + i) * 8
            k.line(x - r, y - r, x + r, y - r, 18 * g, "third")
            k.line(x + r, y - r, x - r, y + r, 18 * g, "third")
            k.line(x - r, y + r, x + r, y + r, 18 * g, "third")
