def draw(k, s, t, c):
    bob = math.sin(t * 1.6) * 6

    bumps = [(-270, -110, 130), (-195, -225, 140), (-55, -270, 150), (105, -260, 148),
             (232, -180, 140), (285, -60, 122), (180, 15, 132), (20, 0, 155),
             (-135, 25, 125), (-270, -5, 105)]
    core = [(-270, -110), (-195, -225), (-55, -270), (105, -260), (232, -180),
            (285, -60), (180, 15), (20, 0), (-135, 25), (-270, -5)]

    # stem and outline
    k.line(95, 70 + bob, 145, 205 + bob, 100, "ink")
    k.circle(235, 80 + bob, 108, "ink")
    for x, y, r in bumps:
        k.circle(x, y + bob, r + 22, "ink")
    k.line(95, 70 + bob, 145, 205 + bob, 60, "paper")
    k.circle(235, 80 + bob, 87, "paper")
    k.ring(235, 80 + bob, 87, 87, 20, "ink", part=0.5, start=-70)
    for x, y, r in bumps:
        k.circle(x, y + bob, r, "paper")
    k.poly([(x, y + bob) for x, y in core], "paper")

    # folds along the rim
    k.ring(-195, -240 + bob, 80, 70, 20, "ink", part=0.3, start=170)
    k.ring(45, -315 + bob, 80, 60, 20, "ink", part=0.3, start=30)
    k.ring(270, -150 + bob, 65, 70, 20, "ink", part=0.3, start=-110)
    k.ring(-300, -40 + bob, 60, 55, 20, "ink", part=0.3, start=60)

    # grey shapes: (start x, start y, end x, end y, kind, turn)
    first = [(-175, 35, -285, 335, 0, 20), (-50, 75, -135, 415, 1, -15),
             (75, 55, 0, 300, 2, 10), (-240, -75, -370, 260, 1, 30),
             (190, -20, 275, 375, 0, -25)]
    second = [(-190, -200, -250, 400, 2, -20), (-55, -285, -110, 320, 0, 35),
              (105, -270, 40, 420, 1, 15), (230, -160, 250, 310, 2, 40),
              (60, -10, 140, 370, 0, 5)]

    def shape(x, y, kind, turn, alpha):
        if alpha <= 0:
            return
        if kind == 0:
            k.rect(x, y, 72, 72, "ink", turn=turn, alpha=alpha, round=14)
        elif kind == 1:
            k.circle(x, y, 42, "ink", alpha=alpha)
        else:
            a = math.radians(turn)
            pts = [(x + 52 * math.sin(a + i * 2 * math.pi / 3),
                    y - 52 * math.cos(a + i * 2 * math.pi / 3)) for i in range(3)]
            k.poly(pts, "ink", alpha=alpha)

    groups = [(first, clamp(s), 1 - clamp((s - 1) * 2)),
              (second, clamp(s - 1), 1 - clamp((s - 1.55) / 0.42))]
    for group, p, fade in groups:
        q = soft(p)
        for i, (x0, y0, x1, y1, kind, turn) in enumerate(group):
            x = lerp(x0, x1, q)
            y = lerp(y0, y1, q * q) + bob * (1 - q) + math.sin(t * 2 + i) * 4
            shape(x, y, kind, turn + 90 * q, 0.45 * fade)

    # star
    r = state(s, [88, 105, 215]) * (1 + 0.03 * math.sin(t * 2.5))
    cx, cy = 5, -125 + bob

    def star(rad, colour):
        pts = []
        for i in range(10):
            a = i * math.pi / 5
            d = rad if i % 2 == 0 else rad * 0.48
            pts.append((cx + d * math.sin(a), cy - d * math.cos(a)))
        k.poly(pts, colour)

    star(r + 22, "ink")
    star(r, "accent")