import math
def draw(k, s, t, c):
    # shadow and body
    k.rect(15, 40, 760, 760, "ink", alpha=0.15, round=50)
    k.rect(0, 25, 760, 760, "ink", round=50)
    k.rect(0, 25, 728, 728, "paper", round=38)
    # header
    k.rect(0, -250, 728, 180, "accent", round=38)
    k.rect(0, -190, 728, 60, "accent")
    # binding rings
    for x in (-220, 220):
        k.circle(x, -285, 30, "ink")
        k.rect(x, -355, 36, 140, "ink", round=18)
    # month dots: six fill up one by one
    for i in range(6):
        x = -150 + i * 60
        k.circle(x, -220, 18, "paper", 0.35)
        a = max(0.0, min(1.0, s * 6 - i))
        if a > 0:
            k.circle(x, -220, 18 * a, "paper")
    # day grid
    for row in range(4):
        for col in range(5):
            k.rect(-260 + col * 130, -80 + row * 125, 92, 86, "ink", alpha=0.12, round=16)
    # marker moves across the days and lands on the sixth
    p = max(0.0, min(1.0, s)) * 5
    i = min(int(p), 4)
    f = p - i
    f = f * f * (3 - 2 * f)
    x0, y0 = -260 + (i % 5) * 130, -80 + (i // 5) * 125
    j = i + 1
    x1, y1 = -260 + (j % 5) * 130, -80 + (j // 5) * 125
    x = x0 + (x1 - x0) * f
    y = y0 + (y1 - y0) * f
    pulse = 1 + 0.04 * math.sin(t * 4)
    k.rect(x, y, 108 * pulse, 102 * pulse, "second", round=22)
    k.circle(x, y, 20, "paper")
    # page curl
    k.poly([(364, 270), (245, 389), (265, 290)], "third")