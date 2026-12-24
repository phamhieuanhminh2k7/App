import math
def draw(k, s, t, c):
    import math
    bob = math.sin(t * 2) * 6

    # shadow and body
    k.rect(15, 45 + bob, 760, 740, "ink", alpha=0.15, round=60)
    k.rect(0, 30 + bob, 760, 740, "ink", round=60)
    k.rect(0, 30 + bob, 724, 704, "paper", round=44)

    # header
    k.rect(0, -230 + bob, 724, 184, "accent", round=44)
    k.rect(0, -170 + bob, 724, 64, "accent")

    # binder rings
    for x in (-220, 220):
        k.circle(x, -270 + bob, 30, "ink")
        k.rect(x, -340 + bob, 44, 150, "ink", round=22)

    # header month dots: six months
    for i in range(6):
        k.circle(-150 + i * 60, -190 + bob, 14, "paper")

    # six month boxes, filled one by one
    for i in range(6):
        x = -220 + (i % 3) * 220
        y = -30 + (i // 3) * 220 + bob
        k.rect(x, y, 180, 180, "ink", alpha=0.1, round=30)
        p = max(0, min(1, s * 6 - i))
        if p > 0:
            size = 180 * p
            colour = "third" if i == 5 else "second"
            k.rect(x, y, size, size, colour, round=30 * p)
        if p > 0.6:
            q = (p - 0.6) / 0.4
            k.line(x - 45, y, x - 45 + 30 * q, y + 30 * q, 24, "paper")
            if q > 0.4:
                r = (q - 0.4) / 0.6
                k.line(x - 15, y + 30, x - 15 + 65 * r, y + 30 - 65 * r, 24, "paper")

    # highlight ring on month six
    a = max(0, min(1, (s - 0.85) / 0.15))
    if a > 0:
        pulse = 1 + 0.03 * math.sin(t * 5)
        k.ring(220, 190 + bob, 125 * a * pulse, 125 * a * pulse, 18, "accent")