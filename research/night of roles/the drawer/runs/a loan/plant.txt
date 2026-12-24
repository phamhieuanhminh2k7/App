def draw(k, s, t, c):
    bob = math.sin(t * 1.6) * 5

    big = (-40, -80 + bob)
    mid = (180, -240 + bob * 1.3)

    def stem(a, b, p, thick):
        if p > 0.001:
            k.line(a[0], a[1], lerp(a[0], b[0], p), lerp(a[1], b[1], p), thick, "second")

    def coin(pos, r, p):
        if p <= 0.001:
            return
        r = r * max(0, back(p))
        x, y = pos
        k.circle(x, y, r, "ink")
        k.circle(x, y, r * 0.88, "accent")
        k.ring(x, y, r * 0.63, r * 0.63, r * 0.09, "paper")
        k.rect(x, y, r * 0.18, r * 0.65, "paper", round=r * 0.08)

    # main stem
    stem((0, 250), big, 1, 38)

    # side stem from the large coin
    p1 = clamp(s)
    stem(big, mid, soft(clamp(p1 / 0.6)), 32)

    # five small coins: parent, position, delay
    small = [
        (big, (-340, -100 + bob * 0.7), 0.00),
        (big, (-250, -320 + bob * 1.1), 0.05),
        (mid, (-20, -400 + bob * 1.4), 0.10),
        (mid, (270, -420 + bob * 1.2), 0.15),
        (mid, (385, -120 + bob * 0.8), 0.20),
    ]
    growth = []
    for parent, pos, delay in small:
        p = clamp((s - 1 - delay) / 0.8)
        growth.append(p)
        stem(parent, pos, soft(clamp(p / 0.6)), 24)

    # pot
    k.poly([(-170, 270), (170, 270), (120, 450), (-120, 450)], "third")
    k.rect(0, 250, 390, 70, "third", round=20)
    k.rect(0, 285, 340, 14, "ink", alpha=0.25)

    coin(big, 135, 1)
    coin(mid, 92, clamp((p1 - 0.4) / 0.6))
    for (parent, pos, delay), p in zip(small, growth):
        coin(pos, 62, clamp((p - 0.4) / 0.6))