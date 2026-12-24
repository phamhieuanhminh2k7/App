import math

def draw(k, s, t, c):
    p = clamp(s)

    def FLOWER(x, y, z, petal, a):
        if z <= 0.02:
            return
        for j in range(8):
            ang = j * math.pi / 4
            k.circle(x + 240 * z * math.cos(ang), y + 240 * z * math.sin(ang), 125 * z, petal, a)
        k.circle(x, y, 170 * z, "accent", a)
        k.circle(x, y, 95 * z, "third" if petal != "third" else "second", a)

    # Small flowers first
    for gx in range(-3, 4):
        for gy in range(-3, 4):
            if gx == 0 and gy == 0:
                continue
            n = (gx + 3) * 7 + (gy + 3)
            x = 138 * gx + ((n * 37) % 21 - 10)
            y = 138 * gy + ((n * 53) % 21 - 10)
            d = max(abs(gx), abs(gy))
            q = clamp(p * 2.2 - (d - 1) * 0.55)
            z = 0.2 * back(q)
            petal = ("paper", "second", "third")[n % 3]
            a = clamp(q * 3)
            y += 3 * math.sin(t * 2 + n) * q
            FLOWER(x, y, z, petal, a)

    # Central flower on top
    z = state(s, [1, 0.22])
    FLOWER(0, 0, z, "paper", 1)

    # Bee last
    g = state(s, [2.2, 0.65])
    cx = 8 * g * math.sin(t * 1.5) * 0.5
    cy = -10 * g + 3 * math.sin(t * 3)
    k.circle(cx + 6 * g, cy - 32 * g, 23 * g, "paper")
    k.circle(cx + 6 * g, cy - 32 * g, 15 * g, "second", alpha=0.3)
    k.line(cx - 10 * g, cy, cx + 16 * g, cy, 58 * g, "ink")
    k.line(cx - 10 * g, cy, cx + 16 * g, cy, 46 * g, "accent")
    k.rect(cx - 2 * g, cy, 10 * g, 46 * g, "ink")
    k.rect(cx + 18 * g, cy, 10 * g, 42 * g, "ink")
    k.circle(cx - 36 * g, cy, 21 * g, "ink")
    k.circle(cx - 42 * g, cy - 6 * g, 5 * g, "paper")