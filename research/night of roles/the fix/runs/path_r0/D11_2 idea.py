import math
def draw(k, s, t, c):
    k.rect(0, 0, 940, 940, "second", round=120)

    def pad(x, y, r, colour, a):
        k.circle(x, y, r, colour)
        k.poly([(x, y),
                (x + r*1.15*math.cos(a - 0.3), y + r*1.15*math.sin(a - 0.3)),
                (x + r*1.15*math.cos(a + 0.3), y + r*1.15*math.sin(a + 0.3))], "second")

    def spot(i, j):
        x = -385 + i*110
        y = -385 + j*110 + 4*math.sin(t*1.5 + i + j*2)
        return x, y

    for i in range(4):
        for j in range(8):
            x, y = spot(i, j)
            pad(x, y, 50, "third", (i*2.1 + j*1.3) % 6.28)

    for i in (3, 2, 1, 0):
        for j in range(8):
            start = (3 - i)*0.12 + j*0.01
            p = max(0, min(1, (s - start) / 0.55))
            if p <= 0:
                continue
            p = p*p*(3 - 2*p)
            x0, y0 = spot(i, j)
            x1, y1 = spot(i + 4, j)
            x = x0 + (x1 - x0)*p
            y = y0 + (y1 - y0)*p - 25*math.sin(math.pi*p)
            pad(x, y, 50, "accent", (i*2.1 + j*1.3) % 6.28)

    k.line(0, -450, 0, 450, 10, "paper")