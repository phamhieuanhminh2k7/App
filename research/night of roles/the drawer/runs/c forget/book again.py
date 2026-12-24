import math

def draw(k, s, t, c):
    S = 1.25
    D = state(s, [0, 0, 180])
    X = state(s, [0, 180, 180])
    q = state(s, [1, -1, -1])
    lift = 70 * (1 - q * q)
    E = X + 360 * q
    E2 = X + 384 * q

    def PX(x):
        return S * (x + 12)

    def PY(y):
        return S * (y - 115) + D

    def L(v):
        return S * v

    def P(x, y):
        return (PX(x), PY(y))

    # Left half
    k.rect(PX(X - 192), PY(115), L(408), L(492), "ink", round=L(20))
    k.rect(PX(X - 192), PY(115), L(372), L(456), "second", round=L(10))
    k.rect(PX(X - 180), PY(115), L(336), L(420), "paper")
    for i in range(6):
        y = -30 + 58 * i
        k.line(PX(X - 300), PY(y), PX(X - 60), PY(y), L(20), "ink", alpha=0.35)

    # Right half
    k.poly([P(X, -131), P(E2, -131 - lift), P(E2, 361 + lift), P(X, 361)], "ink")
    k.poly([P(X, -113), P(E2, -113 - lift), P(E2, 343 + lift), P(X, 343)], "second")
    if q > 0:
        k.poly([P(X, -95), P(E, -95 - lift), P(E, 325 + lift), P(X, 325)], "paper")
        for i in range(6):
            y = -30 + 58 * i
            k.line(PX(X + 60 * q), PY(y), PX(X + 300 * q), PY(y), L(20), "ink", alpha=0.35 * clamp(q))

    # Spine
    k.line(PX(X), PY(-112), PX(X), PY(342), L(24), "ink")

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