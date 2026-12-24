import math

def draw(k, s, t, c):
    b = 3 * math.sin(1.5 * t)

    def star(R, cy):
        pts = []
        for j in range(10):
            ang = math.radians(-90 + 36 * j)
            r = R if j % 2 == 0 else 0.47 * R
            pts.append((r * math.cos(ang), cy + r * math.sin(ang)))
        return pts

    def shape(i, x, y, al):
        if i % 3 == 0:
            k.circle(x, y, 34, "ink", alpha=al)
        elif i % 3 == 1:
            k.rect(x, y, 60, 60, "ink", turn=20 * i, round=8, alpha=al)
        else:
            pts = []
            for m in range(3):
                a = math.radians(-90 + 120 * m)
                pts.append((x + 40 * math.cos(a), y + 40 * math.sin(a)))
            k.poly(pts, "ink", alpha=al)

    # Brain outline and folds (same in all states)
    k.rect(100, 185, 120, 150, "ink", turn=-18, round=40)
    k.rect(100, 185, 76, 106, "paper", turn=-18, round=25)
    k.circle(220, 100, 112, "ink")

    C = [(-230, -60, 130), (-140, -190, 140), (20, -230, 145), (180, -190, 135),
         (260, -60, 125), (170, 40, 120), (0, 20, 170), (-150, 30, 125)]
    for x, y, r in C:
        k.circle(x, y, r + 24, "ink")

    k.circle(220, 100, 88, "paper")
    for x, y, r in C:
        k.circle(x, y, r, "paper")
    k.rect(0, -90, 400, 260, "paper")

    k.ring(220, 100, 88, 88, 20, "ink", part=0.5, start=-20)
    k.ring(-150, -230, 70, 55, 20, "ink", part=0.45, start=-160)
    k.ring(40, -295, 70, 45, 20, "ink", part=0.45, start=20)
    k.ring(215, -235, 60, 50, 20, "ink", part=0.45, start=-60)
    k.ring(-285, -40, 45, 60, 20, "ink", part=0.45, start=180)

    # Grey shapes i=0..4
    A = [(-230, -90), (-170, -190), (-50, -220), (90, -215), (200, -160)]
    for i in range(5):
        x, y0 = A[i]
        y = state(s, [y0, y0, 420])
        al = state(s, [0.45, 0.45, 0])
        shape(i, x, y, al)

    # Grey shapes i=5..9
    B = [(250, -50, 270, 320), (170, 50, 150, 410), (50, 90, 40, 330),
         (-80, 80, -100, 420), (-210, 20, -240, 320)]
    for j in range(5):
        i = j + 5
        x0, y0, x1, y1 = B[j]
        x = state(s, [x0, x1, x1])
        y = state(s, [y0, y1, 465])
        al = state(s, [0.45, 0.45, 0])
        shape(i, x, y, al)

    # Star
    cy = -70 + b
    R = state(s, [80, 80, 175])
    k.poly(star(R + 24, cy), "ink")
    k.poly(star(R, cy), "accent")