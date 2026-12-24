import math
def draw(k, s, t, c):
    e = s * s * (3 - 2 * s)

    # sky and rising sun
    k.rect(0, 0, 1000, 1000, "paper")
    sy = 330 - 500 * e
    for i in range(12):
        a = i * math.pi / 6 + t * 0.2
        r1, r2 = 185, 185 + 85 * e
        k.line(200 + r1 * math.cos(a), sy + r1 * math.sin(a),
               200 + r2 * math.cos(a), sy + r2 * math.sin(a), 18, "accent")
    k.circle(200, sy, 155, "accent")

    # hill and fence
    k.poly([(-500, 300), (-250, 240), (50, 290), (300, 230), (500, 280), (500, 500), (-500, 500)], "third")
    for x in (-400, -240, -80):
        k.rect(x, 360, 42, 220, "ink", round=10)
    k.rect(-240, 300, 440, 36, "ink", round=10)

    # legs
    for x in (-270, -180):
        k.line(x, 160, x, 275, 16, "ink")
        k.line(x - 25, 282, x + 35, 282, 16, "ink")

    # tail
    w = 8 * math.sin(t * 2)
    k.poly([(-300, 60), (-470, -130 + w), (-390, -90), (-420, -220 - w), (-280, -40)], "ink")
    k.poly([(-300, 110), (-480, 10 - w), (-390, 20), (-300, 30)], "third")

    # body and puffing chest
    k.circle(-240, 60, 125, "second")
    k.circle(-165 + 20 * e, 30 - 20 * e, 90 + 55 * e, "second")

    # neck and head, lifting proudly
    hx = -130 - 20 * e
    hy = -90 - 110 * e
    k.line(-190, 20, hx, hy, 90, "second")

    # comb, grows into a crown-like crest
    g = 1 + 0.6 * e
    for dx, r in ((-40, 28), (0, 36), (40, 28)):
        k.circle(hx + dx * g, hy - 70 - (r - 28) * 2 * g, r * g, "accent")
    k.circle(hx, hy, 75, "second")

    # beak opens to crow
    o = 30 * e * (0.8 + 0.2 * math.sin(t * 9))
    k.poly([(hx + 60, hy - 25), (hx + 165, hy - 10 - o), (hx + 68, hy + 5)], "accent")
    k.poly([(hx + 65, hy + 8), (hx + 145, hy + 15 + o), (hx + 55, hy + 35)], "accent")
    k.circle(hx + 50, hy + 60, 22, "accent")

    # smug closed eye
    k.line(hx + 5, hy - 18, hx + 30, hy - 30, 10, "ink")
    k.line(hx + 30, hy - 30, hx + 52, hy - 18, 10, "ink")

    # wing
    k.poly([(-330, 40), (-190, 30), (-160, 90), (-240, 140), (-340, 110)], "ink", 0.85)