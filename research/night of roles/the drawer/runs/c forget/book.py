import math

def draw(k, s, t, c):
    X = state(s, [0, 180, 180])
    q = state(s, [1, -1, -1])
    lift = 70 * (1 - q * q)
    E = X + 360 * q
    E2 = X + 384 * q

    # Left half
    k.rect(X - 192, 115, 408, 492, "ink", round=20)
    k.rect(X - 192, 115, 372, 456, "second", round=10)
    k.rect(X - 180, 115, 336, 420, "paper")
    for i in range(6):
        y = -30 + 58 * i
        k.line(X - 300, y, X - 60, y, 20, "ink", alpha=0.35)

    # Right half
    k.poly([(X, -131), (E2, -131 - lift), (E2, 361 + lift), (X, 361)], "ink")
    k.poly([(X, -113), (E2, -113 - lift), (E2, 343 + lift), (X, 343)], "second")
    if q > 0:
        k.poly([(X, -95), (E, -95 - lift), (E, 325 + lift), (X, 325)], "paper")
        for i in range(6):
            y = -30 + 58 * i
            k.line(X + 60 * q, y, X + 300 * q, y, 20, "ink", alpha=0.35 * clamp(q))

    # Spine
    k.line(X, -112, X, 342, 24, "ink")

    # Bulb
    g = state(s, [0, 0, 1])
    bx = X - 180
    by = state(s, [110, 110, -300]) + 6 * math.sin(2 * t) * g
    if g > 0.01:
        k.circle(bx, by, 175 * g, "third", alpha=0.45 * g)
        for i in [0, 1, 2, 3, 5, 6, 7]:
            a = math.radians(-90 + 45 * i)
            k.line(bx + 135 * g * math.cos(a), by + 135 * g * math.sin(a),
                   bx + 180 * g * math.cos(a), by + 180 * g * math.sin(a),
                   24, "accent", alpha=g)
        k.rect(bx, by + 118 * g, 96 * g, 90 * g, "ink", alpha=g, round=18 * g)
        k.circle(bx, by, 112 * g, "ink", alpha=g)
        k.circle(bx, by, 90 * g, "accent", alpha=g)
        k.circle(bx - 32 * g, by - 32 * g, 22 * g, "paper", alpha=g)
        k.line(bx - 32 * g, by + 125 * g, bx + 32 * g, by + 125 * g, 20 * g, "paper", alpha=g)