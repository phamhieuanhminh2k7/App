def draw(k, s, t, c):
    # gentle bob (smoothed triangle wave)
    u = abs((t / 3.0) % 2 - 1)
    bob = (u * u * (3 - 2 * u) - 0.5) * 10

    # shadow and body
    k.rect(15, 45 + bob, 760, 760, "ink", 0, 0.15, 60)
    k.rect(0, 30 + bob, 760, 760, "ink", 0, 1, 60)
    k.rect(0, 30 + bob, 730, 730, "paper", 0, 1, 48)

    # header
    k.rect(0, -240 + bob, 730, 190, "accent", 0, 1, 48)
    k.rect(0, -175 + bob, 730, 60, "accent")

    # binder rings
    for x in (-210, 210):
        k.circle(x, -270 + bob, 32, "ink", 1)
        k.rect(x, -340 + bob, 40, 140, "ink", 0, 1, 20)

    # six month cells, filled one after another
    for i in range(6):
        x = -220 + (i % 3) * 220
        y = -30 + (i // 3) * 220 + bob
        k.rect(x, y, 180, 180, "ink", 0, 0.1, 28)
        p = max(0.0, min(1.0, s * 6 - i))
        if p > 0:
            size = 180 * p
            colour = "third" if i == 5 else "second"
            k.rect(x, y, size, size, colour, 0, 1, 28 * p)

    # tick on the sixth month
    q = max(0.0, min(1.0, s * 6 - 5))
    if q > 0:
        x, y = 220, 190 + bob
        a = min(1.0, q * 2)
        b = max(0.0, q * 2 - 1)
        k.line(x - 50, y, x - 50 + 35 * a, y + 35 * a, 26, "ink")
        if b > 0:
            k.line(x - 15, y + 35, x - 15 + 70 * b, y + 35 - 75 * b, 26, "ink")
