import math

def draw(k, s, t, c):
    w = 4 * math.sin(1.5 * t)

    def coin(x, y, r):
        if r > 1:
            k.circle(x, y, r + 14, "ink")
            k.circle(x, y, r, "accent")
            k.ring(x, y, r * 0.7, r * 0.7, max(4, r * 0.12), "paper")
            k.rect(x, y, r * 0.22, r * 0.8, "ink", round=6)

    # 1. Main stem
    k.line(0, 260, w, -90, 34, "second")

    # 2. Side stem from large coin to medium coin, growing smoothly with s
    p = clamp(s / 0.6)
    k.line(w, -90, 220 + w, -250, 28, "second", part=p)

    # 3-8. Small coin data: (parent x, parent y, child x, child y)
    small = [
        (0, -90, -300, -80),     # A
        (0, -90, -230, -310),    # B
        (220, -250, 20, -390),   # C
        (220, -250, 320, -410),  # D
        (220, -250, 370, -90),   # E
    ]

    # 9-11. Stems growing out of coins to small coins (drawn before coins)
    for i, (px, py, x, y) in enumerate(small):
        u = clamp((s - 1 - 0.06 * i) / 0.5)
        k.line(px + w, py, x + w, y, 22, "second", part=u)

    # 12. Large coin
    coin(w, -90, 120)

    # 13. Medium coin: grows from nothing once the side stem reaches it
    r = 80 * back(clamp((s - 0.6) / 0.4))
    coin(220 + w, -250, r)

    # 14. Small coins: pop open at the tips of their stems
    for i, (px, py, x, y) in enumerate(small):
        v = clamp((s - 1.4 - 0.06 * i) / 0.34)
        coin(x + w, y, 52 * back(v))

    # 15-18. Pot
    k.poly([(-160, 240), (160, 240), (110, 440), (-110, 440)], "ink")
    k.poly([(-140, 250), (140, 250), (96, 424), (-96, 424)], "third")
    k.rect(0, 245, 350, 64, "ink", round=16)
    k.rect(0, 245, 322, 38, "third", round=10)

    # 19. Ground
    k.line(-300, 455, 300, 455, 24, "paper")