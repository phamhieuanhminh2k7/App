import math
def draw(k, s, t, c):
    s = max(0, min(1, s))
    e = s * s * (3 - 2 * s)

    # night sky
    k.rect(0, 0, 1000, 1000, "ink", round=60)
    k.circle(300, -310, 95, "paper")
    k.circle(345, -345, 85, "ink")
    for i, (x, y) in enumerate([(-400, -380), (-230, -420), (-60, -330), (110, -430), (430, -160), (-430, -180)]):
        k.circle(x, y, 7 + 3 * math.sin(t * 2 + i * 1.7), "paper")

    # ground
    k.rect(0, 420, 1000, 90, "second")

    # wind-up key on the side of the page
    a = e * 6 * math.pi + t * 1.5 * e
    w = max(0.15, abs(math.cos(a)))
    k.line(-20, 130, -270, 130, 34, "third")
    k.ring(-310, 130 - 58, 42 * w + 8, 45, 26, "third")
    k.ring(-310, 130 + 58, 42 * w + 8, 45, 26, "third")
    k.circle(-270, 130, 28, "third")

    # the page, standing on two little feet
    k.rect(-160, 370, 50, 60, "paper", round=15)
    k.rect(20, 370, 50, 60, "paper", round=15)
    k.rect(-70, 110, 320, 480, "paper", round=28)

    # written lines
    for i in range(4):
        y = -60 + i * 62
        length = 230 - (i % 2) * 55
        k.rect(-185 + length / 2, y + 90, length, 22, "ink", round=11)

    # sleeping face on the page: it works while you sleep
    k.line(-160, -50, -110, -50, 14, "ink")
    k.line(-30, -50, 20, -50, 14, "ink")
    k.ring(-70, 5, 22, 18 + 4 * math.sin(t * 2), 11, "accent")

    # paper planes carrying answers away
    for i in range(3):
        p = (t * 0.28 + i / 3) % 1
        x = 100 + 370 * p
        y = 150 - 320 * p + (i - 1) * 90 * p + 18 * math.sin(p * 9 + i)
        size = (35 + 55 * math.sin(math.pi * p)) * e
        if size > 1:
            k.poly([(x + size, y - size * 0.6), (x - size, y - size * 0.25), (x - size * 0.2, y + size * 0.05)], "accent")
            k.poly([(x + size, y - size * 0.6), (x - size * 0.2, y + size * 0.05), (x - size * 0.05, y + size * 0.65)], "third")
