def draw(k, s, t, c):
    p = soft(clamp(s))
    q = soft(clamp(s - 1))
    r = clamp(s - 2)
    fall = r * r

    # spoon: handle, then a cut-away bowl
    k.line(-50, 135, 430, 75, 44, "second")
    k.circle(430, 75, 36, "second")
    outer = [(-220 + 200 * math.cos(math.pi * i / 30), 100 + 170 * math.sin(math.pi * i / 30)) for i in range(31)]
    k.poly(outer, "second")
    inner = [(-220 + 166 * math.cos(math.pi * i / 30), 100 + 134 * math.sin(math.pi * i / 30)) for i in range(31)]
    k.poly(inner, "ground")
    k.line(-420, 100, -386, 100, 22, "second")
    k.line(-54, 100, -20, 100, 22, "second")

    # honey heap and its drip
    h = 1 - p
    if h > 0.01:
        heap = [(-220 + 166 * h * math.cos(math.pi * i / 30),
                 100 + 134 * h * math.sin(math.pi * i / 30)) for i in range(31)]
        for i in range(31):
            a = math.pi + math.pi * i / 30
            bump = 1 + 0.08 * math.sin(i * math.pi / 5) ** 2
            heap.append((-220 + 176 * h * math.cos(a) * bump,
                         100 + 165 * h * math.sin(a) * bump))
        k.poly(heap, "accent")
        length = (150 + 6 * math.sin(t * 2)) * h
        k.line(-385, 95, -397, 95 + length, 34 * h, "accent")
        k.circle(-397, 95 + length, 34 * h, "accent")
        k.line(-300, 100 - 100 * h, -255, 100 - 125 * h, 22 * h, "paper", alpha=h)
        k.circle(-215, 100 - 128 * h, 11 * h, "paper", alpha=h)

    # the one gold drop
    if q > 0:
        dy = lerp(-20, 205, q * q)
        a = clamp(q * 5)
        k.circle(-103, dy, 21, "accent", alpha=a)
        k.poly([(-122, dy - 8), (-103, dy - 44), (-84, dy - 8)], "accent", alpha=a)
        k.circle(-110, dy - 4, 6, "paper", alpha=a)

    def bee(x, y, z, ang, alpha, dead):
        ca = math.cos(math.radians(ang))
        sa = math.sin(math.radians(ang))

        def pt(u, v):
            return (x + z * (u * ca - v * sa), y + z * (u * sa + v * ca))

        def oval(u, v, rx, ry, col, tilt=0, al=1):
            ct = math.cos(math.radians(tilt))
            st = math.sin(math.radians(tilt))
            pts = []
            for i in range(24):
                a = math.tau * i / 24
                ex = rx * math.cos(a)
                ey = ry * math.sin(a)
                pts.append(pt(u + ex * ct - ey * st, v + ex * st + ey * ct))
            k.poly(pts, col, alpha=alpha * al)

        def seg(a, b, w, col):
            p1 = pt(*a)
            p2 = pt(*b)
            k.line(p1[0], p1[1], p2[0], p2[1], w * z, col, alpha=alpha)

        flap = 7 * math.sin(t * 9) * (1 - dead)
        # legs, curling a little when dead
        for u in (-45, 0, 40):
            knee = (u + 8, 76)
            seg((u, 35), knee, 15, "third")
            seg(knee, (u + 8 + 24 * dead, 100 - 8 * dead), 15, "third")
        # wings
        oval(-35, lerp(-75, -35, dead), 36, 62, "paper", -35 - flap - 40 * dead)
        oval(15, lerp(-80, -30, dead), 33, 57, "paper", 5 + flap - 70 * dead)
        # sting and body
        k.poly([pt(-78, -18), pt(-112, 0), pt(-78, 18)], "ink", alpha=alpha)
        oval(0, 0, 88, 61, "ink")
        oval(0, 0, 78, 51, "accent")
        for u0 in (-48, -4):
            pts = []
            for i in range(6):
                u = u0 + 22 * i / 5
                pts.append(pt(u, -55 * math.sqrt(1 - (u / 84) ** 2)))
            for i in range(5, -1, -1):
                u = u0 + 22 * i / 5
                pts.append(pt(u, 55 * math.sqrt(1 - (u / 84) ** 2)))
            k.poly(pts, "ink", alpha=alpha)
        # head
        oval(83, -5, 43, 43, "ink")
        if dead > 0.5:
            seg((82, -22), (106, 2), 9, "paper")
            seg((106, -22), (82, 2), 9, "paper")
        else:
            oval(95, -14, 13, 13, "paper")
            oval(98, -13, 6, 6, "ink")
        seg((85, -40), (98, -78), 11, "third")
        seg((105, -34), (132, -62), 11, "third")

    if s <= 0:
        return

    seats = []
    for row in range(2):
        for i in range(6):
            x = -375 + 136 * i + 45 * row
            top = 100 if x < -30 else 113 - 60 * (x + 50) / 480
            seats.append((x, top - 58 - 108 * row))

    grow = clamp(p * 1.8)
    hero = 1
    for n, (sx, sy) in enumerate(seats):
        if n == hero:
            continue
        bx = -220 + (n % 6 - 2.5) * 45
        by = 60 + 50 * (n // 6)
        x = lerp(bx, sx, p)
        y = lerp(by, sy, p) - 90 * math.sin(math.pi * p) + 2 * math.sin(t * 3 + n) * p
        x += q * (sx + 120) * 0.9
        y -= q * (250 + 25 * (n % 3))
        al = clamp(p * 3) * (1 - clamp(q * 1.15))
        if al > 0:
            bee(x, y, 0.47 * lerp(0.3, 1, grow), -15 * q, al, 0)
            if p < 1:
                k.circle(x, y, 34 * (1 - grow) + 4, "accent", alpha=clamp(p * 5) * (1 - grow))

    sx, sy = seats[hero]
    x = lerp(lerp(-260, sx, p), -225, q)
    y = lerp(lerp(70, sy, p), -115, q) + 5 * math.sin(t * 3) * p * (1 - r)
    x = lerp(x, -250, r)
    y = lerp(y, 168, fall)
    z = lerp(0.47 * lerp(0.3, 1, grow), 1.0, q)
    bee(x, y, z, 180 * soft(r), clamp(p * 3), soft(r))
    if p < 1:
        k.circle(x, y, 34 * (1 - grow) + 4, "accent", alpha=clamp(p * 5) * (1 - grow))

    if c["label"]:
        k.text(c["label"], 0, 390, 70, "paper")