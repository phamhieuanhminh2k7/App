import math
def draw(k, s, t, c):
    e = s * s * (3 - 2 * s)
    # shadow and body
    k.rect(15, 40, 760, 740, "ink", alpha=0.15, round=50)
    k.rect(0, 20, 760, 740, "ink", round=50)
    k.rect(0, 20, 724, 704, "paper", round=36)
    # header
    k.rect(0, -240, 724, 184, "accent", round=36)
    k.rect(0, -175, 724, 54, "accent")
    # month marks: six dots fill one by one
    for i in range(6):
        x = -250 + i * 100
        k.circle(x, -215, 27, "paper", 1)
        fill = max(0, min(1, e * 6 - i))
        if fill > 0:
            k.circle(x, -215, 19 * fill, "ink", 1)
    # day grid
    for row in range(4):
        for col in range(5):
            x = -260 + col * 130
            y = -70 + row * 120
            n = row * 5 + col
            k.rect(x, y, 96, 86, "second", alpha=0.3, round=18)
            fill = max(0, min(1, e * 20 - n))
            if fill > 0:
                k.rect(x, y, 96 * fill, 86 * fill, "third" if n == 19 else "second", round=18)
    # rings
    for x in (-220, 220):
        k.rect(x, -350, 54, 150, "ink", round=27)
        k.rect(x, -360, 18, 90, "paper", round=9)
    # flipping page
    if 0 < s < 1:
        p = (e * 6) % 1
        h = 470 * (1 - p)
        if h > 1:
            k.poly([(-362, -148), (362, -148), (362 - 40 * p, -148 + h), (-362 + 40 * p, -148 + h)], "paper", 1 - p)
            k.line(-362 + 40 * p, -148 + h, 362 - 40 * p, -148 + h, 10, "ink")
    # gentle highlight on the last day
    if e >= 1:
        r = 70 + 6 * math.sin(t * 3)
        k.ring(260, 290, r, r, 12, "accent")