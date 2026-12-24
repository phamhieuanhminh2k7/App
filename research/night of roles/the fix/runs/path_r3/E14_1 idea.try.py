import math
def draw(k, s, t, c):
    k.rect(0, 0, 1000, 1000, "paper")
    # wall calendar: months flip up to month six
    k.rect(0, 40, 660, 760, "ink", round=40)
    k.rect(0, 30, 620, 720, "paper", round=25)
    k.rect(0, -260, 620, 160, "accent", round=25)
    for x in (-180, 180):
        k.ring(x, -350, 28, 55, 18, "ink")

    p = max(0.0, min(1.0, s)) * 5
    month = min(6, int(p + 1.0001))

    # month markers: six squares fill in
    for i in range(6):
        x = -225 + i * 90
        on = i < month
        k.rect(x, -260, 60, 60, "paper" if on else "ink", alpha=1 if on else 0.35, round=12)

    # page grid: two hundred small pages, 20 x 10
    total = int(round(200 * max(0.0, min(1.0, s))))
    for i in range(200):
        col = i % 20
        row = i // 20
        x = -266 + col * 28
        y = -130 + row * 48
        if i < total:
            k.rect(x, y, 22, 34, "second", round=3)
            k.line(x - 6, y - 7, x + 6, y - 7, 3, "paper")
            k.line(x - 6, y + 2, x + 6, y + 2, 3, "paper")
        else:
            k.rect(x, y, 22, 34, "ink", alpha=0.1, round=3)

    # torn page flying off while months change
    f = p - math.floor(p)
    if 0 < p < 5 and f > 0:
        x = 150 + 270 * f
        y = 50 + 330 * f * f
        k.rect(x, y, 180 * (1 - 0.4 * f), 220 * (1 - 0.4 * f), "third", turn=50 * f, alpha=1 - f, round=10)

    # finished: a ring around the last month marker
    if s > 0.95:
        r = 52 + 4 * math.sin(t * 4)
        k.ring(225, -260, r, r, 12, "third")
