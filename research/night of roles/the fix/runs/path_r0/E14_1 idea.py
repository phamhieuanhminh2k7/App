import math
def draw(k, s, t, c):
    # Night office block: every window goes dark until only one stays lit
    k.rect(0, 0, 1000, 1000, "ink")

    # moon
    k.circle(330, -350, 70, "paper")
    k.circle(362, -372, 62, "ink")

    # building
    k.rect(-20, 90, 660, 820, "second", round=20)
    k.rect(-20, -335, 700, 40, "third", round=12)
    k.rect(150, -385, 90, 70, "third", round=8)
    k.line(-220, -355, -220, -450, 10, "third")
    k.circle(-220, -455, 14, "accent", 0.6 + 0.4 * math.sin(t * 3))

    cols, rows = 4, 5
    hero = (2, 2)
    for i in range(cols):
        for j in range(rows):
            x = -245 + i * 150
            y = -230 + j * 140
            if (i, j) == hero:
                continue
            k.rect(x, y, 100, 96, "ink", round=8)
            order = ((i * 7 + j * 3) % 19) / 19.0
            lit = max(0.0, min(1.0, (order * 0.8 + 0.2 - s) / 0.15))
            if lit > 0:
                k.rect(x, y, 100, 96, "paper", alpha=lit, round=8)

    # the one window still lit
    x = -245 + hero[0] * 150
    y = -230 + hero[1] * 140
    glow = s * (1 + 0.06 * math.sin(t * 2))
    k.circle(x, y, 80 + 60 * glow, "accent", 0.25 * s)
    k.rect(x, y, 100, 96, "accent", round=8)

    # person working, head bobbing gently
    bob = 3 * math.sin(t * 2.5)
    k.circle(x, y + 2 + bob, 18, "ink")
    k.rect(x, y + 34, 54, 30, "ink", round=14)
    k.rect(x, y + 45, 100, 8, "ink")

    # ground
    k.rect(0, 485, 1000, 30, "third")