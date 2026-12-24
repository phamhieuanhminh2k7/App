import math

def draw(k, s, t, c):
    def bundle(cx, cy, a):
        k.rect(cx, cy, 436, 130, "ink", round=18, alpha=a)
        k.rect(cx, cy, 412, 108, "second", round=10, alpha=a)
        for j in (-28, 28):
            k.line(cx - 190, cy + j, cx + 190, cy + j, 8, "third", alpha=a)
        k.rect(cx, cy, 110, 108, "paper", alpha=a)
        k.circle(cx, cy, 30, "ink", alpha=a)

    k.line(-440, 414, 440, 414, 26, "paper")

    cx0 = state(s, [0, 0, 0, -70])
    bundle(cx0, 335, 1)

    p = clamp(s)
    y = lerp(-420, 257, p * p) + 3 * math.sin(2 * t) * (1 - p)
    a = clamp(s * 4) * clamp(1 - (s - 2) * 5)
    k.rect(0, y, 436, 30, "ink", round=8, alpha=a)
    k.rect(0, y, 420, 18, "accent", alpha=a)

    q = clamp(s - 1)
    y = lerp(-420, 224, q * q) + 3 * math.sin(2 * t) * (1 - q)
    a = clamp(q * 4) * clamp(1 - (s - 2) * 5)
    k.rect(18, y, 476, 40, "ink", round=8, alpha=a)
    k.rect(18, y, 458, 26, "accent", alpha=a)

    for i in range(1, 6):
        p = clamp((s - 2 - 0.12 * (i - 1)) / 0.45)
        cx = [-55, -35, -8, 28, 70][i - 1]
        cy = lerp(-430, 335 - 130 * i, p * p)
        a = clamp(p * 5)
        bundle(cx, cy, a)