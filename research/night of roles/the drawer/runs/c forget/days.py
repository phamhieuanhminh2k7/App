import math

def draw(k, s, t, c):
    places = [(-280, -280), (0, -280), (280, -280), (-280, 0), (0, 0), (280, 0), (-280, 280)]
    S = state(s, [560, 560, 244])
    B = state(s, [34, 34, 22])
    p = 1 + 0.03 * math.sin(2 * t)
    for i in range(6, -1, -1):
        xi, yi = places[i]
        x = state(s, [0, 0, xi])
        y = state(s, [0, 0, yi])
        A = 1 if i == 0 else state(s, [0, 0, 1])
        # tile
        k.rect(x, y, S, S, "ink", alpha=A, round=0.08 * S)
        k.rect(x, y, S - 2 * B, S - 2 * B, "ground", alpha=A, round=0.05 * S)
        k.rect(x, y, S - 2 * B, S - 2 * B, "paper", alpha=A * state(s, [0, 1, 1]), round=0.05 * S)
        # sun
        sy = y + state(s, [180, 0, 0])
        sa = A * state(s, [0, 1, 1])
        for j in range(8):
            ang = math.radians(45 * j)
            k.line(x + 0.27 * S * p * math.cos(ang), sy + 0.27 * S * p * math.sin(ang),
                   x + 0.35 * S * p * math.cos(ang), sy + 0.35 * S * p * math.sin(ang),
                   state(s, [36, 36, 20]), "accent", alpha=sa)
        k.circle(x, sy, 0.21 * S, "ink", alpha=sa)
        k.circle(x, sy, 0.21 * S - state(s, [18, 18, 10]), "accent", alpha=sa)