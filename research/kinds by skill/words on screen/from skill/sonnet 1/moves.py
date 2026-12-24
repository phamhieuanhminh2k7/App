import math

COCOA = "#3A1F2B"
CREAM = "#FFF4E0"
CORAL = "#E8553A"
MUSTARD = "#FFC23C"

def _p(f, t0, n=8):
    return max(0.0, min(1.0, (f - t0) / n))

def _eye(k, x, y, r, tx, ty, a):
    a_r = r * (0.6 + 0.4 * a)
    k.circle(x, y, a_r, "#FFFFFF", a)
    dx, dy = tx - x, ty - y
    d = math.hypot(dx, dy) or 1
    k.circle(x + dx / d * a_r * 0.42, y + dy / d * a_r * 0.42, a_r * 0.45, COCOA, a)

def eyes(k, f, s):
    t = s.at("looks")
    spots = [(220, 400), (540, 340), (860, 420), (190, 1330), (540, 1390), (890, 1320)]
    for i, (x, y) in enumerate(spots):
        a = _p(f, t - 12 + i * 3, 6)
        if a <= 0:
            continue
        for off in (-52, 52):
            _eye(k, x + off, y, 48, 540, 860, a)

def peek(k, f, s):
    t = s.at("noticed")
    for i, (x, y) in enumerate([(270, 470), (810, 470), (540, 1300)]):
        a = _p(f, s.t0 + 4 + i * 6, 6)
        if a <= 0:
            continue
        look = (540, 860) if f < t else (540 + 400 * math.sin((f - t) / 6 + i), 860)
        for off in (-60, 60):
            _eye(k, x + off, y, 56, look[0], look[1], a)

def _shirt(k, cx, cy, sc, colour, a=1.0):
    k.rect(cx, cy + 20 * sc, 380 * sc, 500 * sc, colour, alpha=a, round=30 * sc)
    k.rect(cx - 230 * sc, cy - 140 * sc, 210 * sc, 150 * sc, colour, turn=-24, alpha=a, round=26 * sc)
    k.rect(cx + 230 * sc, cy - 140 * sc, 210 * sc, 150 * sc, colour, turn=24, alpha=a, round=26 * sc)
    k.circle(cx, cy - 232 * sc, 70 * sc, k_ground(colour), a)

_GROUND = {"g": CREAM}
def k_ground(c):
    return _GROUND["g"]

def tshirt(k, f, s):
    _GROUND["g"] = "#FFE3A8"
    a = _p(f, s.t0, 8)
    wob = 14 * math.sin((f - s.t0) / 5) * max(0, 1 - (f - s.t0) / 45)
    _shirt(k, 540 + wob, 640, 0.95, CORAL, a)
    if f >= s.at("embarrassing"):
        for dx, dy in [(-90, -20), (70, 40), (-30, 130), (110, -80)]:
            k.circle(540 + wob + dx, 640 + dy, 30, MUSTARD, 1)

def walkers(k, f, s):
    for i in range(12):
        x = 180 + (i % 4) * 240
        y = 370 + (i // 4) * 150
        a = _p(f, s.at("room") + i * 2, 5)
        if a > 0:
            k.circle(x, y, 34, COCOA, a)
            k.rect(x, y + 68, 92, 60, COCOA, alpha=a, round=28)
    t = s.at("walked")
    if f >= t:
        x = -80 + 620 * _p(f, t, 40)
        y = 840 - abs(math.sin((f - t) / 4)) * 16
        k.circle(x, y - 10, 42, CORAL, 1)
        k.rect(x, y + 74, 112, 80, CORAL, alpha=1, round=34)

def _cone(k, x, y, tx, ty, half, colour, a):
    n = 36
    for i in range(n + 1):
        u = i / n * 2 - 1
        k.line(x, y, tx + u * half, ty, max(4, half / n * 2.4), colour, 1) if a >= 1 else None

def _beam(k, x, y, tx, ty, r, colour, a):
    n = 40
    for i in range(n):
        u = (i + 1) / n
        k.circle(x + (tx - x) * u, y + (ty - y) * u, max(6, r * u), colour, a * 0.09)
    k.circle(tx, ty, r, colour, a * 0.55)

def _person(k, x, y, sc, colour):
    k.circle(x, y - 62 * sc, 36 * sc, colour, 1)
    k.rect(x, y + 33 * sc, 96 * sc, 110 * sc, colour, round=40 * sc)

def spot(k, f, s):
    u = _p(f, s.t0, 6)
    for i in range(30):
        v = (i + 1) / 30
        k.circle(540, -40 + 900 * v, 20 + 500 * v, MUSTARD, 0.04 * u)
    k.circle(540, 860, 520 * (0.8 + 0.2 * u), CREAM, 1)
    k.ring(540, 860, 520, 520, 26, MUSTARD)


def mine(k, f, s):
    a = _p(f, s.at("middle") - 6, 8)
    _beam(k, 540, 160, 540, 640, 230, MUSTARD, a)
    _person(k, 540, 640, 1.8, CORAL)

def theirs(k, f, s):
    for i, x in enumerate([200, 880]):
        _person(k, x, 640, 1.2, COCOA)
    _person(k, 540, 640, 1.5, CORAL)
    a = _p(f, s.at("theirs"), 7)
    if a > 0:
        _beam(k, 200, 480, 500, 580, 70, MUSTARD, a)
        _beam(k, 880, 480, 580, 580, 70, MUSTARD, a)

CROWD = [(220, 520), (540, 430), (860, 520), (370, 760), (720, 760)]

def hold(k, f, s):
    for i, (x, y) in enumerate(CROWD):
        a = _p(f, s.at("holding") + i * 2, 6)
        if a > 0:
            sw = math.sin(f / 9 + i * 2) * 120
            _beam(k, x, y, x + sw, y + 190, 80, MUSTARD, a)
        _person(k, x, y, 1.0, CREAM)

def self_(k, f, s):
    u = _p(f, s.at("points"), 20)
    for i, (x, y) in enumerate(CROWD):
        sw = math.sin(f / 9 + i * 2) * 120 * (1 - u)
        lx, ly = x + sw * (1 - u), y + 190 * (1 - u) - 10 * u
        _beam(k, x, y - 250 * u, lx, ly, 80 + 30 * u, MUSTARD, 1)
        _person(k, x, y, 1.0, CREAM)

def stain(k, f, s):
    _GROUND["g"] = "#FFE3A8"
    _shirt(k, 540, 640, 1.0, "#FFFFFF")
    a = _p(f, s.at("stain"), 5)
    if a > 0:
        for dx, dy, r in [(20, 0, 62), (70, 30, 34), (-20, 46, 30), (55, -40, 24), (-55, -10, 16)]:
            k.circle(540 + dx, 650 + dy, r * a, "#7A3B1D", 1)

def hair(k, f, s):
    a = _p(f, s.at("bad"), 6)
    k.circle(540, 700, 210, "#F2B98F", 1)
    k.circle(465, 690, 24, COCOA, 1)
    k.circle(615, 690, 24, COCOA, 1)
    k.line(480, 800, 600, 800, 16, COCOA, 1)
    for i in range(9):
        x = 360 + i * 45
        up = [130, 40, 180, 20, 90, 200, 30, 150, 60][i] * a + 30
        base = 700 - math.sqrt(max(0, 210 ** 2 - (x - 540) ** 2))
        k.line(x, base + 40, x + (i - 4) * 14 * a, base - up, 34, COCOA, 1)

def shut(k, f, s):
    t = s.at("nobody")
    for i, (x, y) in enumerate([(220, 420), (540, 360), (860, 440), (190, 1320), (540, 1380), (890, 1310)]):
        for off in (-52, 52):
            if f < t + i * 2:
                _eye(k, x + off, y, 44, 540, 860, 1)
            else:
                k.line(x + off - 46, y - 8, x + off, y + 14, 18, COCOA, 1)
                k.line(x + off, y + 14, x + off + 46, y - 8, 18, COCOA, 1)

def door(k, f, s):
    a = _p(f, s.at("Walk"), 14)
    k.rect(540, 605, 360, 590, COCOA, round=14)
    k.rect(540, 616, 316, 568, MUSTARD)
    k.rect(382 + 158 * (1 - 0.8 * a), 616, 316 * (1 - 0.8 * a), 568, CORAL)
    k.circle(382 + 316 * (1 - 0.8 * a) - 34 * (1 - 0.5 * a), 630, 15, CREAM, 1)
    if f >= s.at("in"):
        u = _p(f, s.at("in"), 18)
        _person(k, 850 - 290 * u, 800, 1.5, COCOA)
