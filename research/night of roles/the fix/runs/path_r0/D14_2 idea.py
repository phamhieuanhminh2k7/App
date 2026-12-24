import math
def draw(k, s, t, c):
    s = max(0.0, min(1.0, s))
    d = 28.0
    spots = []
    for row in range(-20, 21):
        y = row * d * 0.866
        for col in range(-20, 21):
            x = col * d + (d / 2 if row % 2 else 0)
            r = math.hypot(x, y)
            if r <= 462:
                wobble = 9 * math.sin(3 * math.atan2(y, x) + 1) + 6 * math.sin(col * 7.1 + row * 3.7)
                spots.append((r + wobble, x, y))
    spots.sort()
    total = len(spots)

    # bank and water
    k.circle(0, 0, 497, "ink", 1)
    k.circle(0, 0, 482, "second", 1)

    # ripples on the open water
    for i in range(3):
        phase = (t * 0.12 + i / 3.0) % 1.0
        r = 60 + 400 * phase
        k.ring(0, 0, r, r, 3, "paper")

    gens = math.log(total, 2)
    g = s * gens
    n = int(g)
    f = g - n
    f = f * f * (3 - 2 * f)
    old = min(total, 2 ** n)
    shown = min(total, 2 ** (n + 1)) if f > 0 else old

    for i in range(shown):
        _, x, y = spots[i]
        size = 17.5
        if i >= old:
            _, px, py = spots[i - old]
            x = px + (x - px) * f
            y = py + (y - py) * f
            size = 17.5 * (0.5 + 0.5 * f)
        x += 1.5 * math.sin(t * 1.3 + i)
        y += 1.5 * math.cos(t * 1.1 + i * 2)
        k.circle(x, y, size, "third", 1)
        a = i * 2.4
        k.line(x, y, x + size * 0.9 * math.cos(a), y + size * 0.9 * math.sin(a), 3, "second")

    # the first pad carries a flower, which grows as the pond fills
    size = 14 + 66 * s ** 3
    for j in range(8):
        a = j * math.pi / 4 + 0.15 * math.sin(t)
        ca, sa = math.cos(a), math.sin(a)
        k.poly([(0, 0),
                (size * 0.6 * ca - size * 0.25 * sa, size * 0.6 * sa + size * 0.25 * ca),
                (size * ca, size * sa),
                (size * 0.6 * ca + size * 0.25 * sa, size * 0.6 * sa - size * 0.25 * ca)],
               "accent", 1)
    k.circle(0, 0, size * 0.3, "paper", 1)