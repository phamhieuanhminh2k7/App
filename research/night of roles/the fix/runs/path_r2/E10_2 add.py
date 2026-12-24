import math
def draw(k, s, t, c):
    # calendar body with shadow
    k.rect(15, 45, 760, 760, "ink", alpha=0.15, round=60)
    k.rect(0, 25, 760, 760, "ink", round=60)
    k.rect(0, 25, 724, 724, "paper", round=44)
    # header
    k.rect(0, -250, 724, 180, "accent", round=44)
    k.rect(0, -190, 724, 60, "accent")
    # binder rings
    for x in (-220, 220):
        k.circle(x, -270, 34, "ink", 1)
        k.rect(x, -345, 44, 150, "ink", round=22)
    # month cells: six months, filled one by one
    p = max(0, min(1, s))
    for i in range(6):
        x = -220 + (i % 3) * 220
        y = -30 + (i // 3) * 240
        k.rect(x, y, 180, 190, "second", alpha=0.25, round=28)
        f = max(0, min(1, p * 6 - i))
        if f > 0:
            size = f + 0.15 * math.sin(f * math.pi)
            colour = "accent" if i == 5 else "second"
            k.rect(x, y, 180 * size, 190 * size, colour, round=28 * size)
            # tick
            k.line(x - 45 * size, y, x - 12 * size, y + 34 * size, 24 * size, "paper")
            k.line(x - 12 * size, y + 34 * size, x + 50 * size, y - 36 * size, 24 * size, "paper")
    # gentle highlight around month six
    if p >= 1:
        pulse = 4 * math.sin(t * 3)
        k.ring(220, 210, 125 + pulse, 130 + pulse, 16, "third")
