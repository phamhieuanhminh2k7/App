import math
def draw(k, s, t, c):
    k.rect(0, 0, 960, 960, "third", round=120)
    for row in range(8):
        for col in range(8):
            x = -392 + col * 112
            y = -392 + row * 112
            new = col >= 4
            size = 1.0
            if new:
                delay = ((col - 4) * 8 + row) / 31 * 0.65
                u = max(0.0, min(1.0, (s - delay) / 0.35))
                if u <= 0:
                    k.ring(x, y, 12, 8, 4, "paper")
                    continue
                size = u + 0.25 * math.sin(math.pi * u)
            bob = 4 * math.sin(t * 1.6 + col * 0.9 + row * 0.7)
            r = 50 * size
            colour = "accent" if new else "second"
            k.circle(x, y + bob, r, colour)
            a = -0.9 + 0.35 * math.sin(row * 2.3 + col * 1.7)
            k.poly([(x, y + bob),
                    (x + (r + 3) * math.cos(a - 0.3), y + bob + (r + 3) * math.sin(a - 0.3)),
                    (x + (r + 3) * math.cos(a + 0.3), y + bob + (r + 3) * math.sin(a + 0.3))],
                   "third")
            k.circle(x - r * 0.3, y + bob + r * 0.2, r * 0.13, "paper", 0.8)
    for i in range(15):
        k.line(0, -450 + i * 62, 0, -420 + i * 62, 10, "paper")