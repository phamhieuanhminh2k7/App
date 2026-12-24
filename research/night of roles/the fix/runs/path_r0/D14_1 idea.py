import math
def draw(k, s, t, c):
    s = max(0.0, min(1.0, s))
    k.circle(0, 0, 495, "ink", 1)
    k.circle(0, 0, 482, "second", 1)

    # hexagonal places for the pads, filled outward from the first one
    step = 28.0
    row_h = step * math.sqrt(3) / 2
    spots = []
    for j in range(-19, 20):
        for i in range(-18, 19):
            x = i * step + (step / 2 if j % 2 else 0)
            y = j * row_h
            if math.hypot(x, y) <= 468:
                h = math.sin(i * 12.9898 + j * 78.233) * 43758.5453
                h -= math.floor(h)
                order = math.hypot(x, y) + (h * 55 if (i or j) else -100)
                spots.append((order, x, y, h))
    spots.sort()
    total = len(spots)

    # the number of pads doubles at an even pace
    n = total ** s

    # quiet ripples on the empty water
    fade = max(0.0, 1 - s * 1.2)
    if fade > 0:
        for m in range(3):
            p = (t * 0.25 + m / 3.0) % 1.0
            r = 35 + p * 250
            k.ring(0, 0, r, r, 5 * (1 - p) * fade + 0.5, "paper")

    for idx, (_, x, y, h) in enumerate(spots):
        g = min(1.0, n - idx)
        if g <= 0:
            break
        bob = math.sin(t * 1.6 + h * 6.28) * 1.2
        r = 19.0 * (0.3 + 0.7 * g)
        colour = "third" if h < 0.3 else "accent"
        k.circle(x, y + bob, r, colour, 1)
        a = h * 6.28
        k.line(x, y + bob, x + math.cos(a) * r, y + bob + math.sin(a) * r, 3, "second")

    # the one flower on the first pad, which opens wide once the pond is full
    bloom = max(0.0, min(1.0, (s - 0.9) / 0.1))
    size = 7 + 75 * bloom * bloom * (3 - 2 * bloom)
    for m in range(8):
        a = m * math.pi / 4 + 0.08 * math.sin(t)
        k.circle(math.cos(a) * size * 0.85, math.sin(a) * size * 0.85, size * 0.52, "paper", 1)
    k.circle(0, 0, size * 0.62, "ink", 1)
    k.circle(0, 0, size * 0.45, "third", 1)