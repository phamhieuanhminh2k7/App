def draw(k, s, t, c):
    m = clamp(s - 2)

    # 1. Sun
    k.circle(270, -300, 100 + 4*math.sin(2*t), "accent", alpha=m)

    # 2. Sun rays
    for i in range(8):
        a = i*math.pi/4
        k.line(270+135*math.cos(a), -300+135*math.sin(a), 270+180*math.cos(a), -300+180*math.sin(a), 24, "accent", alpha=m)

    # 3. Snowy hill
    k.poly([(-500,-220),(500,400),(500,500),(-500,500)], "paper")

    # 4. Green hill
    k.poly([(-500,-220),(500,400),(500,500),(-500,500)], "second", alpha=m)

    # 5. Track end
    ex = state(s, [-390, -40, 150, 150])
    th = state(s, [30, 130, 180, 180])

    # 6. Track
    k.line(-450, -189+th/2, ex, 90+0.62*ex+th/2, th, "third", alpha=1-m)

    # 7-8. Puddle
    pts = []
    for i in range(24):
        a = i*2*math.pi/24
        u = 110*math.cos(a)
        v = 34*math.sin(a)
        pts.append((-320 + 0.85*u - 0.527*v, -90 + 0.527*u + 0.85*v))
    k.poly(pts, "third", alpha=m)

    # 9. Puddle glint
    k.line(-355, -108, -310, -80, 12, "paper", alpha=m)

    # 10-13. Ball parameters
    r = state(s, [45, 170, 400, 0])
    cx = state(s, [-376, 30, 95, 95])
    cy = state(s, [-196, -92, 95, 420]) + 3*math.sin(3*t)
    a = state(s, [1, 1, 1, 0])

    if r >= 2:
        # 14. Outline
        k.circle(cx, cy, min(r+14, 405), "ink", alpha=a)

        # 15. Body
        k.circle(cx, cy, r, "third", alpha=a)

        # 16. Highlight
        k.circle(cx-0.08*r, cy-0.08*r, 0.88*r, "paper", alpha=a)

        # 17. Roll angle
        q = state(s, [0, 3.5, 7, 7])

        # 18-19. Lumps
        for i in range(3):
            b = q + i*2.1
            k.circle(cx+0.55*r*math.cos(b), cy+0.55*r*math.sin(b), 0.13*r, "third", alpha=a)