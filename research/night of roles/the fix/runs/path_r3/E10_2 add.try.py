import math
def draw(k, s, t, c):
    import math
    bob = math.sin(t * 2) * 5

    # shadow and body
    k.rect(15, 35 + bob, 760, 760, "ink", alpha=0.15, round=60)
    k.rect(0, 20 + bob, 760, 760, "ink", round=60)
    k.rect(0, 20 + bob, 724, 724, "paper", round=44)

    # header
    k.rect(0, -250 + bob, 724, 184, "accent", round=44)
    k.rect(0, -190 + bob, 724, 64, "accent")

    # binding rings
    for x in (-220, 220):
        k.circle(x, -290 + bob, 30, "ink")
        k.rect(x, -360 + bob, 44, 150, "ink", round=22)

    # six month squares fill in one by one
    for i in range(6):
        x = -220 + (i % 3) * 220
        y = -20 + (i // 3) * 220 + bob
        k.rect(x, y, 170, 170, "ink", alpha=0.12, round=28)
        p = max(0, min(1, s * 6 - i))
        if p > 0:
            size = 170 * (p + 0.15 * math.sin(p * math.pi))
            colour = "second" if i == 5 else "third"
            k.rect(x, y, size, size, colour, round=28 * p)

    # ring around month six
    p = max(0, min(1, s * 6 - 5))
    if p > 0:
        pulse = 1 + 0.03 * math.sin(t * 4)
        r = (180 - 60 * p) * pulse
        k.ring(220, 200 + bob, r, r, 20 * p, "accent")