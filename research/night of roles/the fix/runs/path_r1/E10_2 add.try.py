import math
def draw(k, s, t, c):
    # shadow and body
    k.rect(15, 35, 800, 760, "ink", 0, 0.15, 50)
    k.rect(0, 20, 800, 760, "ink", 0, 1, 50)
    k.rect(0, 20, 764, 724, "paper", 0, 1, 34)
    # header
    k.rect(0, -250, 764, 184, "accent", 0, 1, 34)
    k.rect(0, -190, 764, 64, "accent")
    # binder rings
    for x in (-220, 220):
        k.circle(x, -270, 34, "ink", 1)
        k.rect(x, -350, 46, 170, "ink", 0, 1, 23)

    # six month cells, ticked off one by one
    p = max(0.0, min(1.0, s)) * 6
    for i in range(6):
        x = -240 + (i % 3) * 240
        y = -20 + (i // 3) * 250
        f = max(0.0, min(1.0, p - i))
        k.rect(x, y, 200, 200, "second", 0, 0.25, 30)
        if f > 0:
            size = 200 * f
            colour = "accent" if i == 5 else "third"
            k.rect(x, y, size, size, colour, 0, 1, 30 * f)
            a = min(1.0, f * 2)
            b = max(0.0, f * 2 - 1)
            k.line(x - 55, y, x - 55 + 40 * a, y + 40 * a, 30 * f, "paper")
            if b > 0:
                k.line(x - 15, y + 40, x - 15 + 75 * b, y + 40 - 85 * b, 30 * f, "paper")

    # gentle pulse around month six
    if p >= 6:
        r = 125 + 8 * math.sin(t * 4)
        k.ring(240, 230, r, r, 16, "ink")
