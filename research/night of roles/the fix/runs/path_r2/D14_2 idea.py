import math
def draw(k, s, t, c):
    def clamp(v):
        return max(0.0, min(1.0, v))

    bob = math.sin(t * 1.6) * 5

    # thought bubble: outline first, then fill
    puffs = [(-190, -90, 150), (-150, -290, 140), (40, -340, 150),
             (240, -270, 150), (290, -80, 150), (130, 40, 160),
             (-70, 40, 150), (50, -140, 230)]
    for x, y, r in puffs:
        k.circle(x, y + bob, r + 12, "ink", 1)
    for x, y, r in puffs:
        k.circle(x, y + bob, r, "paper", 1)

    # little bubbles leading to the head
    for x, y, r in [(-190, 180, 34), (-235, 235, 20)]:
        k.circle(x, y + bob * 0.5, r + 8, "ink", 1)
        k.circle(x, y + bob * 0.5, r, "paper", 1)

    # head in profile, facing right
    k.poly([(-420, 500), (-400, 390), (-280, 390), (-260, 500)], "ink", 1)
    k.circle(-350, 345, 105, "ink", 1)
    k.poly([(-260, 310), (-215, 370), (-262, 378)], "ink", 1)
    k.poly([(-300, 380), (-255, 390), (-258, 430), (-320, 445)], "ink", 1)
    # closed, concentrating eye
    k.line(-305, 325, -285, 335, 8, "paper")
    k.line(-285, 335, -265, 326, 8, "paper")

    # moon
    my = -370 + bob
    k.circle(40, my, 58, "third", 1)
    k.circle(18, my - 16, 12, "paper", 0.6)
    k.circle(62, my + 8, 9, "paper", 0.6)
    k.circle(34, my + 28, 7, "paper", 0.6)

    # ground inside the thought
    base = 130 + bob
    k.line(-180, base, 270, base, 10, "ink")

    # tower: each new fold is twice as tall as the one before
    p = 1.5 + 4.5 * clamp(s)
    y = base - 5
    w = 130
    for i in range(6):
        g = clamp(p - i)
        h = 7 * (2 ** i) * g
        if h > 0.1:
            col = "accent" if i % 2 == 0 else "second"
            k.rect(40, y - h / 2, w - i * 10, h, col, 0, 1, 0)
            k.line(40 - (w - i * 10) / 2, y - h, 40 + (w - i * 10) / 2, y - h, 3, "ink")
            y -= h

    # tiny house for scale
    k.rect(-105, base - 28, 56, 46, "ink", 0, 1, 0)
    k.poly([(-143, base - 48), (-105, base - 85), (-67, base - 48)], "accent", 1)

    # sparkles when the tower arrives
    a = clamp((s - 0.85) / 0.15)
    if a > 0:
        for j in range(7):
            ang = math.pi * (0.85 + j * 0.22)
            r1 = 75
            r2 = 75 + 35 * a + 5 * math.sin(t * 5 + j)
            k.line(40 + math.cos(ang) * r1, my + math.sin(ang) * r1,
                   40 + math.cos(ang) * r2, my + math.sin(ang) * r2, 9, "accent")