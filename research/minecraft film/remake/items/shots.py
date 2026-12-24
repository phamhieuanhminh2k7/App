"""All shots of the remake.   python shots.py <look step, 0 = film> <first> [<last>] or names
    ... shots.py 10            every 10th picture of every shot, into the trial folder
    ... shots.py 0 s05 s06     these two for the film"""
import sys; sys.path.insert(0, "research/minecraft film/remake/items")
from kit import *
from things import *
ALL = []
def shot(a, b, at, **kw):
    def w(fn):
        ALL.append((fn.__name__, fn, a, b, at, kw)); return fn
    return w
def drift(f, a, b, e0, e1, t0, t1, how=lambda t: t):
    """The camera goes from e0 to e1, its aim from t0 to t1, evenly."""
    t = how((f - a) / max(1, b - a)); return mix(e0, e1, t), mix(t0, t1, t)
def walk(f, speed=.42, amp=32): return amp * math.sin(f * speed)
UP = (0, 1, 0)

# ================================================= the claim
T1 = (-14, 0, -14)
@shot(1, 41, T1, fov=50)
def s01(s):
    s.block("tab", "crafting_table"); s.fig("p"); s.block("pl", "oak_planks"); s.shade("big")
    def draw(f):
        s.put("tab", add(T1, (0, .5, 0)))
        up = ez(f, 25, 33); w = math.sin(f * .75) * (1 - up)
        s.pose("p", add(T1, (-.95, 0, .1)), yaw=lerp(-90, -70, up), lean=lerp(12, -8, up), head=(lerp(0, 5, up), lerp(28, -48, up)),
               ra=(lerp(62 + 24 * w, 30, up), 5 + 10 * up), la=(lerp(62 - 24 * w, 30, up), 5 + 10 * up))
        s.put("pl", add(T1, (0, 1.17 + .04 * abs(w), 0)), .34, ry(20 * w))
        s.dark("big", add(T1, (0, 1.0 if f < 0 else 0, 0)), 3.0 * ez(f, 18, 41))
    s.draw = draw
    s.cam = lambda f: drift(f, 1, 41, add(T1, (2.9, 1.7, 4.3)), add(T1, (2.0, 1.35, 3.2)), add(T1, (-.35, .75, 0)), add(T1, (-.4, .8, 0)))

@shot(42, 80, T1, fov=60)
def s02(s):
    s.block("tab", "crafting_table"); s.fig("p"); s.item("ax", "stone_axe"); s.shade("big")
    s.bits("w", 26, ["oak_planks", "crafting_table", "oak_planks", "dirt"]); s.bits("d", 14, "white_concrete")
    H = 51
    def draw(f):
        if f < H: s.put("tab", add(T1, (0, .5, 0)))
        else: s.hide("tab")
        y = lerp(9, 0, slow(f, 42, H))
        wob = 3.5 * math.exp(-(f - H) / 7) * math.sin((f - H) * 1.1) if f >= H else 0
        s.spr("ax", add(T1, (0, y - .55, 0)), AXE, qm(ry(24), rz(-135 + wob)), (.22, .42, 0))
        j = seg(f, H, H + 9); fl = fast(f, H, H + 9)
        p = add(T1, (-.95 - .75 * fl, 1.5 * j * (1 - j) * 1.6, .1 + 3.0 * fl))
        s.pose("p", p, yaw=lerp(-70, -150, fl), lean=lerp(-8, -14, fl), sit=ez(f, H + 4, H + 10), head=(0, lerp(-48, -25, fl)),
               ra=(lerp(30, 70, fl), 30 * fl + 8), la=(lerp(30, 70, fl), 30 * fl + 8), red=H <= f < H + 8, ground=0)
        s.dark("big", T1, 3.0)
        s.burst("w", f, H, add(T1, (0, .5, .3)), speed=.22, size=.3, life=28, floor=0)
        s.puff("d", f, H, add(T1, (0, .25, 0)), r=2.2, size=.5, life=13)
    s.draw = draw
    def cam(f):
        e, a = drift(f, 42, 80, add(T1, (2.2, .9, 9.6)), add(T1, (1.2, .9, 9.0)), add(T1, (-.5, 2.3, 0)), add(T1, (-.5, 2.35, 0)))
        k = shake(f, H, .3, 14); return add(e, k), add(a, k)
    s.cam = cam

# ================================================= the button
WALL = -25.0                                          # the face of the house's wall
W1 = (-29.0, 0, -24)
def button(s, tag, pos, k=1.0, turn=0): s.put(tag, pos, k, qm(rx(90), ry(turn)), (.5, 0, .5))
@shot(81, 107, W1, fov=40)
def s03(s):
    s.fig("p"); s.block("bu", "oak_button", 'face:"floor",facing:"north"'); s.measure("m", True)
    B = (-28.6, 1.42, WALL)
    def draw(f):
        push = ez(f, 90, 96) - ez(f, 99, 104)
        button(s, "bu", add(B, (0, 0, -.05 * push)))
        s.pose("p", (-29.55, 0, WALL + .62), yaw=-128, head=(-14, 6), lean=4, la=(80 + 12 * push, -4), ra=(-6, 6))
        s.show_measure("m", add(B, (-.1875, .24, .1)), add(B, (.1875, .24, .1)), "37.5 cm", fast(f, 85, 92), .72, .022, off=.06)
    s.draw = draw
    s.cam = lambda f: drift(f, 81, 107, (-27.5, 1.7, WALL + 4.4), (-28.0, 1.6, WALL + 3.9), (-28.88, 1.12, WALL + .3), (-28.88, 1.15, WALL + .3))

T2 = (-17, 0, -19)
@shot(108, 170, T2, fov=50)
def s04(s):
    s.fig("p"); s.block("tab", "crafting_table"); s.block("pl", "oak_planks"); s.block("bu", "oak_button", 'face:"floor",facing:"north"')
    s.bits("d", 16, "white_concrete"); s.bits("w", 16, "oak_planks"); s.measure("m")
    def draw(f):
        s.put("tab", add(T2, (0, .5, 0)))
        go = seg(f, 108, 143); x = lerp(-3.6, -1.15, go); st = 1 if go < 1 else 0
        th = ez(f, 146, 155)
        bob = .05 * abs(math.sin(f * .42)) * st
        s.pose("p", add(T2, (x, 0, .1)), yaw=-90, lean=lerp(-4, 14, th), ll=walk(f) * st, rl=-walk(f) * st, head=(0, lerp(-4, 25, th)),
               la=(lerp(176, 85, th), 7), ra=(lerp(176, 85, th), 7))
        b0 = add(T2, (x, 2.12 + bob, .1)); b1 = add(T2, (0, 1.5, 0))
        sq = slow(f, 157, 161)
        if f < 161: s.put("pl", add(mix(b0, b1, th), (0, .5 * math.sin(math.pi * th) - .5, 0)), (1 + .25 * sq, 1 - .8 * sq, 1 + .25 * sq), rz(-4 * walk(f) / 32 * st), (.5, 0, .5))
        else: s.hide("pl")
        k = pop(f, 161, 168)
        s.put("bu", add(T2, (0, 1.32 + .1 * math.sin(math.pi * seg(f, 161, 170)), 0)), 1.0 * max(0, k), qm(ry(40 - 5 * (f - 161)), rx(90)), (.5, .0625, .5))
        s.puff("d", f, 160, add(T2, (0, 1.2, 0)), r=1.0, size=.32, life=10); s.burst("w", f, 160, add(T2, (0, 1.2, 0)), speed=.13, size=.16, life=20, floor=0)
        s.show_measure("m", add(b0, (-.5, 1.06, .52)), add(b0, (.5, 1.06, .52)), "1 m", fast(f, 114, 121) * (1 - seg(f, 143, 146)), 1.3)
    s.draw = draw
    s.cam = lambda f: tuple(add(v, shake(f, 161, .07, 7)) for v in drift(f, 108, 170, add(T2, (-.6, 1.7, 7.4)), add(T2, (.7, 1.75, 4.6)), add(T2, (-2.2, 1.6, 0)), add(T2, (-.4, 1.05, 0)), lambda t: t * t * (3 - 2 * t) * .7 + t * .3))

@shot(171, 212, T2, fov=42)
def s05(s):
    s.fig("p"); s.block("bu", "oak_button", 'face:"floor",facing:"north"'); s.block("tab", "crafting_table")
    s.bits("w", 30, "oak_planks")
    A = add(T2, (-1.2, 0, .8))
    def draw(f):
        s.put("tab", add(T2, (-2.6, .5, -.8)))
        up = ez(f, 180, 187); no = math.sin((f - 187) * .62) * 30 * (1 - seg(f, 207, 212)) if f >= 187 else 0
        h = s.pose("p", A, yaw=-6, head=(lerp(-14, 0, up) + no, lerp(34, 2, up)), ra=(74, -14), la=(lerp(10, 30, ez(f, 190, 196)), 8 + 38 * ez(f, 190, 196)))
        s.put("bu", add(h["ra"][0], (0, .11, .02)), .9, qm(ry(8), rx(10)), (.5, 0, .5))
        for i in range(30):                                                # all the wood that is lost lies round it
            a, r = 6.28 * rnd("sc", i), .45 + 1.0 * rnd("sd", i)
            s.put(f"w{i}", add(A, (.35 + r * math.cos(a) * .9, .05, -.35 + r * math.sin(a) * .55)), (.22 * rnd("se", i) + .05, .09, .14), ry(360 * rnd("sf", i)))
    s.draw = draw
    s.cam = lambda f: drift(f, 171, 212, add(A, (.75, 1.55, 3.5)), add(A, (.35, 1.5, 2.75)), add(A, (.1, .98, 0)), add(A, (.05, 1.08, 0)))

# the block cut into buttons: every piece is a real 6 x 2 x 4 button, 84 whole ones fit
def pieces():
    out = []
    for i in range(2):
        for j in range(8):
            for k in range(4): out.append(((3 + 6*i, 1 + 2*j, 2 + 4*k), I))
    for i in range(2):                                                    # the strip that is left, 4 wide: pieces turned
        for j in range(8): out.append(((14, 1 + 2*j, 3 + 6*i), ry(90)))
    for i in range(2):
        for k in range(2): out.append(((13 + 2*i, 3 + 6*k, 14), qm(rz(90))))
    return [(tuple(c / 16 - .5 for c in m), q) for m, q in out]
PIECES = pieces(); assert len(PIECES) == 84
C1 = (-15, 0, -17)
@shot(213, 284, C1, fov=48)
def s06(s):
    s.fig("p"); s.item("ax", "iron_axe"); s.block("pl", "oak_planks"); s.block("st", "stripped_oak_log")
    for i in range(84): s.block(f"b{i}", "oak_button", 'face:"floor",facing:"north"')
    s.bits("w", 14, "oak_planks"); s.bits("z", 14, "oak_planks")
    M = add(C1, (0, .95, 0))
    def draw(f):
        s.put("st", add(C1, (0, .2, 0)), (1.15, .4, 1.15))
        # two blows: 239 "cut" and 253 "planks"
        def blow(h): return ez(f, h - (24 if h == 239 else 11), h - 4) * (1 - slow(f, h - 4, h))
        up = max(blow(239), blow(253))
        done = f >= 253; back = ez(f, 255, 266)
        h = s.pose("p", add(C1, (-1.45 - .6 * back, 0, .25)), yaw=-90 + 0 * back, lean=lerp(16, -10, up) * (1 - back), head=(-10 * back, lerp(12, -8, back)),
                   ra=(lerp(88, 170, up) * (1 - back) + 25 * back, -8 * (1 - back) + 8), la=(lerp(84, 164, up) * (1 - back) + 15 * back, -12 * (1 - back) + 8))
        hold_axe(s, "ax", h["ra"], 1.0)
        if not done:
            q = .06 if f >= 239 else 0
            s.put("pl", M, 1, ry(0)) if f < 239 or f > 241 else s.put("pl", M, (1.06, .92, 1.06))
        else: s.hide("pl")
        e = 1 + 1.25 * pop(f, 253, 268) if done else 1
        sp = 2.0 * max(0, f - 253) * (1 - .3 * seg(f, 253, 284))
        for i, (m, q) in enumerate(PIECES):
            if not done: s.hide(f"b{i}"); continue
            r = ry(sp)
            s.put(f"b{i}", add(M, (0, .55 * ez(f, 253, 268), 0), rot(r, mul(m, e))), .97, qm(r, q), (.5, .0625, .5))
        s.burst("w", f, 239, add(M, (0, .5, 0)), speed=.12, size=.12, life=14); s.burst("z", f, 253, add(M, (0, .5, 0)), speed=.2, size=.14, life=18, floor=0)
    s.draw = draw
    def cam(f):
        e = orbit(add(C1, (-.35, 1.0, 0)), lerp(5.9, 6.5, ez(f, 245, 270)), lerp(.75, 1.2, seg(f, 213, 284)), lerp(12, 34, seg(f, 213, 284)))
        k = add(shake(f, 239, .06, 7), shake(f, 253, .1, 9)); return add(e, k), add(C1, (-.4, 1.05, 0), k)
    s.cam = cam

W2 = (-26, 0, -22)
@shot(285, 336, W2, fov=55)
def s07(s):
    s.fig("p"); s.text("n", "#ffe14d")
    for i in range(84): s.block(f"b{i}", "oak_button", 'face:"floor",facing:"north"')
    def draw(f):
        lit = 0
        for i, (m, q) in enumerate(PIECES):
            r, c = i // 7, i % 7
            to = (-26 + (c - 3) * .6, 4.72 - r * .33, WALL)
            t0 = 284 + 30 * i / 84; t = ez(f, t0, t0 + 7)
            lit += t >= .8
            sp = ry(2.0 * (f - 253)); fr = add((-26, 1.5, -20.6), rot(sp, mul(m, 2.25)))
            p = mix(fr, to, t)
            s.put(f"b{i}", add(p, (0, .7 * math.sin(math.pi * t), 0)), 1 + .25 * math.sin(math.pi * seg(f, t0 + 5, t0 + 11)), qm(rx(90)) if t > .5 else sp, (.5, 0, .5))
        s.pose("p", (-24.3, 0, -23.3), yaw=150, head=(lerp(25, -20, seg(f, 285, 320)), -28), la=(8, 10), ra=(8 + 100 * ez(f, 318, 326), 8))
        k = 1 + .25 * math.sin(math.pi * seg(f, 315, 323))
        s.words("n", f"{lit} buttons", (-26, 5.1, WALL + .9), 2.9 * k * fast(f, 287, 292))
    s.draw = draw
    s.cam = lambda f: drift(f, 285, 336, (-25.0, 2.6, -16.6), (-25.7, 2.9, -15.7), (-26, 2.3, WALL), (-26, 2.5, WALL))

@shot(337, 377, W2, fov=48)
def s08(s):
    s.fig("p"); s.block("bu", "oak_button", 'face:"floor",facing:"north"'); s.block("sm", "oak_button", 'face:"floor",facing:"north"'); s.measure("m", True); s.bits("d", 12, "white_concrete")
    B = (-25.7, 1.75, WALL); G = 358
    def draw(f):
        g = pop(f, G, G + 8)
        k = lerp(1, BUTTON, g); pr = ez(f, 370, 375)
        button(s, "bu", add(B, (0, 0, -.28 * pr)), k)
        s.hide("sm")
        j = fast(f, G, G + 7)
        s.pose("p", (-27.0 + .08 * j, 0, WALL + .75 + .25 * j - .1 * pr), yaw=lerp(-125, -118, j), head=(lerp(-10, 0, j), lerp(8, -14, j)), lean=lerp(3, -9, j * (1 - pr)) + 8 * pr,
               la=(lerp(30, 88, ez(f, 366, 371)) + 30 * j * (1 - ez(f, 366, 371)), 6), ra=(lerp(5, 88, ez(f, 366, 371)), 4 - 20 * ez(f, 366, 371)))
        w = BUTTON * .1875
        s.show_measure("m", add(B, (-w, .78, .62)), add(B, (w, .78, .62)), "1.65 m", fast(f, 364, 371), 1.7)
        s.puff("d", f, G, add(B, (0, 0, .3)), r=1.3, size=.25, life=9)
    s.draw = draw
    s.cam = lambda f: drift(f, 337, 377, (-24.6, 1.5, WALL + 4.9), (-25.0, 1.65, WALL + 6.1), (-26.4, 1.25, WALL), (-26.15, 1.4, WALL), lambda t: t * t * (3 - 2 * t))

# ================================================= the cake
K1 = (21.5, 0, -17.5)
def cake(s, tag, pos, k=1.0, q=I): s.put(tag, pos, k, q, (.5, 0, .5))
@shot(378, 426, K1, fov=42)
def s09(s):
    s.fig("p"); s.block("ck", "cake"); s.measure("m")
    def draw(f):
        cake(s, "ck", K1); c = ez(f, 392, 402); poke = math.sin(math.pi * seg(f, 414, 421))
        s.pose("p", add(K1, (-1.0, 0, -.25)), yaw=-75, crouch=c, head=(0, lerp(26, 22, c)), ra=(20 + 45 * c + 14 * poke, -4), la=(12 + 20 * c, 8))
        s.show_measure("m", add(K1, (-.4375, .6, .44)), add(K1, (.4375, .6, .44)), "87.5 cm", fast(f, 398, 405), .95, .025, off=.06)
    s.draw = draw
    s.cam = lambda f: drift(f, 378, 426, add(K1, (1.9, 1.35, 4.2)), add(K1, (1.0, .95, 3.6)), add(K1, (-.4, .5, 0)), add(K1, (-.33, .4, 0)))

K2 = (31.5, 0, -12.5)
@shot(427, 459, K2, fov=45)
def s10(s):
    s.fig("p"); s.item("bk", "bucket")
    s.setup.append(f'summon cow {OX+K2[0]+.9} {OY} {OZ+K2[2]-.6} {{NoAI:1b,Silent:1b,Invulnerable:1b,Rotation:[60f,0f],Tags:["rm_items","rm_items_cow"]}}')
    def draw(f):
        t = ez(f, 436, 444)
        h = s.pose("p", add(K2, (-.75, 0, .1)), yaw=-25, head=(lerp(6, -38, t), lerp(24, 8, t)), ra=(lerp(72, 60, t), -6), la=(5, 8))
        s.spr("bk", add(h["ra"][0], (.02, -.12, .06)), .62, ry(12), (0, .3, 0))
        nod = 20 * math.sin(math.pi * seg(f, 446, 456))
    s.draw = draw
    s.extra = lambda f: [f"rotate @e[tag=rm_items_cow,limit=1,{ME}] {lerp(60, 35, ez(f, 442, 450)):.1f} {14 * math.sin(f * .2):.1f}"]
    s.cam = lambda f: drift(f, 427, 459, add(K2, (-.9, 1.5, 5.0)), add(K2, (-.4, 1.35, 4.4)), add(K2, (0, .75, 0)), add(K2, (-.12, .7, 0)))

K3 = (22.5, 0, -15)
def tank(s): 
    s.block("mk", "white_concrete"); s.block("po", "white_concrete")
    for i in range(3): s.block(f"g{i}", "glass")
def put_tank(s, at, full, pour=0, k=1.0):
    for i in range(3): s.put(f"g{i}", add(at, (0, (.5 + i) * k, 0)), 1.0 * k)
    if full > 0: s.put("mk", at, (.97 * k, max(.01, 3 * full * k), .97 * k), I, (.5, 0, .5))
    else: s.hide("mk")
    if pour > 0: s.put("po", add(at, (0, 3 * full, 0)), (.3, 6 - 3 * full, .3), I, (.5, 0, .5))
    else: s.hide("po")
@shot(460, 496, K3, fov=55)
def s11(s):
    s.fig("p"); tank(s); s.measure("m")
    def draw(f):
        full = seg(f, 463, 486); put_tank(s, K3, full, 1 if f < 487 else 0)
        s.pose("p", add(K3, (-1.35, 0, .45)), yaw=-85, head=(0, lerp(10, -42, ez(f, 462, 484))), lean=-5 * ez(f, 466, 484), ra=(12, 8 + 20 * ez(f, 480, 488)), la=(12, 8 + 20 * ez(f, 480, 488)))
        s.show_measure("m", add(K3, (.72, 0, .5)), add(K3, (.72, 3, .5)), "3,000 L", fast(f, 468, 476), .1, .05)
        s.words("mt", "3,000 L", add(K3, (0, 3.35, .6)), 2.5 * pop(f, 468, 476))
    s.draw = draw
    s.cam = lambda f: drift(f, 460, 496, add(K3, (.9, 1.0, 6.2)), add(K3, (.3, 1.3, 6.9)), add(K3, (-.35, 1.0, 0)), add(K3, (-.3, 1.55, 0)), lambda t: t * t * (3 - 2 * t))

K4 = (18.6, 0, -18.6)
@shot(497, 535, K4, fov=45)
def s12(s):
    s.fig("p"); s.block("hy", "hay_block"); s.text("t"); s.bits("w", 16, ["hay_block", "yellow_wool"])
    H = 506
    def draw(f):
        hit = fast(f, H, H + 5); r = ez(f, 520, 530); c = hit * (1 - .45 * r)
        w = math.sin(f * 1.0) * .02 * hit
        h = s.pose("p", K4, yaw=-14, crouch=c, lean=4 * w * 50, head=(6 * math.sin(f * .5) * hit, lerp(-40, 14, hit)), ra=(lerp(100, 74, hit), 6), la=(lerp(100, 74, hit), 6))
        top = mul(add(h["ra"][0], h["la"][0]), .5)
        y = lerp(5.0, top[1] + .1, slow(f, 498, H)) if f < H else top[1] + .1 - .1 * math.sin(math.pi * seg(f, H, H + 6))
        s.put("hy", (top[0] + .02, y + w, top[2] + .2), (1, 1 / 3, 1), facing(-14), (.5, 0, .5))
        s.words("t", "50 kg", (top[0], y + .75, top[2] + .3), 1.9 * pop(f, H, H + 7))
        s.burst("w", f, H, (top[0], y + .2, top[2]), speed=.12, size=.09, life=24, floor=0)
    s.draw = draw
    s.cam = lambda f: tuple(add(v, shake(f, H, .07, 7)) for v in drift(f, 497, 535, add(K4, (1.5, 1.3, 5.2)), add(K4, (.9, 1.3, 4.5)), add(K4, (.1, .95, 0)), add(K4, (.08, .85, 0))))

K5 = (23.5, 0, -14.5)
@shot(536, 553, K5, fov=40)
def s13(s):
    s.fig("p"); s.block("tb", "stripped_oak_log"); s.item("a", "sugar"); s.item("b", "sugar")
    def draw(f):
        s.put("tb", add(K5, (0, .5, 0)), (1.6, 1, 1))
        for t, x, f0 in (("a", -.3, 535), ("b", .3, 542)):
            d = seg(f, f0, f0 + 5); y = lerp(1.1, 0, d * d) if d < 1 else .08 * math.sin(math.pi * seg(f, f0 + 5, f0 + 9))
            s.spr(t, add(K5, (x, 1.0 + y, .15)), .5 if f >= f0 else 0, ry(-10 * x), (0, -.32, 0))
        s.pose("p", add(K5, (0, 0, -.95)), yaw=0, lean=10, head=(lerp(-14, 16, ez(f, 541, 546)), 24), ra=(20, 10), la=(20, 10))
    s.draw = draw
    s.cam = lambda f: drift(f, 536, 553, add(K5, (.35, 1.75, 2.75)), add(K5, (.15, 1.65, 2.35)), add(K5, (0, 1.12, 0)), add(K5, (0, 1.15, 0)))
@shot(554, 573, K5, fov=40)
def s14(s):
    s.fig("p"); s.block("tb", "stripped_oak_log"); s.item("e", "egg")
    def draw(f):
        s.put("tb", add(K5, (0, .5, 0)), (1.6, 1, 1)); d = seg(f, 556, 561)
        y = lerp(.9, 0, d * d) if d < 1 else 0; wob = 16 * math.exp(-(f - 561) / 6) * math.sin((f - 561) * .9) if f > 561 else 0
        s.spr("e", add(K5, (.1, 1.0 + y, .42)), .3, rz(wob), (0, -.4, 0))
        i = ez(f, 561, 570)
        s.pose("p", add(K5, (-.1, 0, lerp(-1.05, -.98, i))), yaw=-4, lean=lerp(10, 22, i), head=(-6, lerp(22, 14, i)), ra=(-10, 14), la=(-10, 14))
    s.draw = draw
    s.cam = lambda f: drift(f, 554, 573, add(K5, (.75, 1.3, 1.75)), add(K5, (.55, 1.25, 1.45)), add(K5, (.05, 1.12, 0)), add(K5, (.05, 1.14, 0)))

@shot(574, 595, K3, fov=55)
def s15(s):
    s.fig("p"); tank(s); s.block("hy", "hay_block"); s.block("tab", "crafting_table"); s.item("a", "sugar"); s.item("b", "sugar"); s.item("e", "egg"); s.bits("d", 26, "white_concrete")
    C = add(K3, (0, 1.25, .3))
    def draw(f):
        s.put("tab", add(K3, (0, .5, .3)))
        t = ez(f, 574, 589); k = 1 - .93 * slow(f, 578, 590)
        def go(p, n): 
            a = 5.0 * t * t; d = add(p, mul(C, -1)); r = 1 - t
            return add(C, (r * (d[0] * math.cos(a) - d[2] * math.sin(a)), d[1] * r + .8 * math.sin(math.pi * t), r * (d[0] * math.sin(a) + d[2] * math.cos(a))))
        v = f < 590
        if v:
            q = add(go(add(K3, (.9, 1.5, -1.6)), 0), (0, -1.5 * k, 0)); put_tank(s, q, 1, 0, k)
            s.put("hy", go(add(K3, (-1.0, .6, -1.3)), 1), (k, k / 3, k), ry(300 * t))
            for g, p in (("a", (-1.3, 2.2, .2)), ("b", (-.8, 2.8, .4)), ("e", (1.3, .7, 1.2))): s.spr(g, go(add(K3, p), 2), .6 * k, ry(400 * t))
        else:
            for g in ("g0", "g1", "g2", "mk", "po", "hy", "a", "b", "e"): s.hide(g)
        s.pose("p", add(K3, (-1.5, 0, .9)), yaw=-110, head=(0, -12), lean=-6 * t, la=(20 + 40 * t, 14), ra=(20 + 40 * t, 14))
        s.puff("d", f, 589, C, r=2.1, size=.5, life=11)
    s.draw = draw
    s.cam = lambda f: drift(f, 574, 595, add(K3, (.8, 1.9, 6.6)), add(K3, (.3, 1.7, 5.6)), add(K3, (-.2, 1.2, 0)), add(K3, (-.2, 1.1, 0)))

def big_cake(s, first):
    s.fig("p"); s.block("ck", "cake"); s.measure("m"); s.bits("w", 18, ["white_wool", "red_wool", "brown_wool"]); s.bits("d", 14, "white_concrete")
    G = 640
    def draw(f):
        g = pop(f, G, G + 8); k = lerp(1, CAKE, g); j = fast(f, G, G + 9)
        q = (1 + .08 * math.sin((f - 623) * 1.6) * seg(f, 623, 634)) if f < G else 1
        s.put("ck", K1, (k * (2 - q) ** .5, k * q, k * (2 - q) ** .5), I, (.5, 0, .5))
        hop = max(0, math.sin((f - 650) * .55)) * .28 if f > 650 else 1.2 * seg(f, G, G + 9) * (1 - seg(f, G, G + 9))
        s.pose("p", add(K1, (-.95 - .85 * j, hop, .05 + .25 * j)), yaw=-80 + 30 * j, head=(0 - 10 * j, lerp(26, -6, j)), lean=4 - 4 * j,
               ra=(lerp(14, 150, ez(f, 648, 653)), 10 + 10 * j), la=(lerp(14, 150, ez(f, 648, 653)), 10 + 10 * j), ground=0)
        w = .4375 * CAKE
        s.show_measure("m", add(K1, (-w, .5 * CAKE + .16, w)), add(K1, (w, .5 * CAKE + .16, w)), "1.75 m", fast(f, 647, 654), 1.7)
        s.burst("w", f, G, add(K1, (0, .6, 0)), speed=.17, size=.12, life=20, floor=0); s.puff("d", f, G, add(K1, (0, .5, 0)), r=1.7, size=.3, life=9)
    s.draw = draw
@shot(596, 628, K1, fov=45)
def s16(s):
    big_cake(s, 596)
    s.cam = lambda f: drift(f, 596, 628, add(K1, (-.6, 2.5, 4.6)), add(K1, (.5, 1.9, 4.3)), add(K1, (-.4, .55, 0)), add(K1, (-.4, .5, 0)))
@shot(629, 660, K1, fov=50)
def s17(s):
    big_cake(s, 629)
    def cam(f):
        e, a = drift(f, 629, 660, add(K1, (1.7, .7, 4.3)), add(K1, (.9, .85, 6.2)), add(K1, (-.4, .6, 0)), add(K1, (-.5, .8, 0)), lambda t: t * t * (3 - 2 * t))
        k = shake(f, 640, .08, 8); return add(e, k), add(a, k)
    s.cam = cam

# ================================================= the boat
WL = -.12                                                   # the water's face
D1 = (-26.5, 0, 20)
def bob(f, k=1.0): return .035 * k * math.sin(f * .16), 1.6 * math.sin(f * .13), 1.2 * math.sin(f * .11 + 1)
@shot(661, 709, D1, fov=58)
def s18(s):
    s.fig("p"); boat(s, "b"); s.bits("w", 10, "oak_planks")
    for i in range(5): s.block(f"k{i}", "oak_planks")
    L = [(683, (-27.4, .5, 14.6)), (691, (-26.35, .5, 14.4)), (697, (-25.3, .5, 14.7)), (703, (-26.9, 1.5, 14.5)), (708, (-25.85, 1.5, 14.6))]
    def draw(f):
        y, tp, nd = bob(f); put_boat(s, "b", (-25.6, WL + y, 21.0), 1, -12, tp, nd)
        n = 0
        for i, (h, p) in enumerate(L):
            t = seg(f, h - 8, h); sq = .12 * math.sin(math.pi * seg(f, h, h + 5))
            if f < h - 8: s.hide(f"k{i}"); continue
            s.put(f"k{i}", (p[0], p[1] - .5 + 5 * (1 - t * t), p[2]), (1 + sq, 1 - sq, 1 + sq), ry(6 * (i - 2)), (.5, 0, .5))
        j = max(math.sin(math.pi * seg(f, h, h + 6)) for h, _ in L)
        look = ez(f, 676, 684)
        s.pose("p", (-27.0, .5 + .12 * j, 17.6), yaw=lerp(-20, -172, look), head=(0, lerp(26, -4, look)), la=(6 + 40 * j, 8 + 14 * j), ra=(6 + 40 * j, 8 + 14 * j), ground=.5)
    s.draw = draw
    s.cam = lambda f: drift(f, 661, 709, (-21.4, 1.3, 25.6), (-22.0, 2.5, 26.2), (-26.0, .4, 19.6), (-26.2, .7, 17.4), lambda t: t * t * (3 - 2 * t))

@shot(710, 736, D1, fov=55)
def s19(s):
    s.fig("p"); boat(s, "b"); s.bits("d", 22, "white_concrete")
    for i in range(5): s.block(f"k{i}", "oak_planks")
    C = (-25.6, 1.5, 21)
    L = [(-27.4, .5, 14.6), (-26.35, .5, 14.4), (-25.3, .5, 14.7), (-26.9, 1.5, 14.5), (-25.85, 1.5, 14.6)]
    def draw(f):
        t = ez(f, 710, 727)
        for i, p in enumerate(L):
            if f >= 728: s.hide(f"k{i}"); continue
            a = i * 1.2566 + 7 * t * t; r = 1.7 * (1 - slow(f, 719, 728))
            ring = add(C, (r * math.cos(a), .9 + .3 * math.sin(a * 2), r * math.sin(a)))
            s.put(f"k{i}", mix(p, ring, ez(f, 710 + i, 720 + i)), 1 - .5 * slow(f, 720, 728), qm(ry(260 * t), rx(120 * t)))
        s.puff("d", f, 727, add(C, (0, .5, 0)), r=2.0, size=.42, life=9)
        k = pop(f, 728, 735); y, tp, nd = bob(f)
        put_boat(s, "b", (-25.6, WL + y + 1.2 * (1 - seg(f, 728, 736)), 21), max(0.001, k), -12, tp, nd)
        s.pose("p", (-27.0, .5, 17.6), yaw=-28, head=(-6, -22), la=(150 * ez(f, 727, 733) + 8, 12), ra=(150 * ez(f, 727, 733) + 8, 12), ground=.5)
    s.draw = draw
    s.cam = lambda f: drift(f, 710, 736, (-21.0, 2.0, 25.6), (-22.2, 1.7, 25.0), (-26.0, 1.3, 19.5), (-25.9, .8, 20.0))

D2 = (-25, 0, 26)
@shot(737, 807, D2, fov=50)
def s20(s):
    s.fig("p", shade=False); boat(s, "b"); s.bits("d", 18, "white_concrete"); s.bits("w", 16, ["light_blue_wool", "white_wool"])
    G = 784
    def draw(f):
        g = pop(f, G, G + 12); k = lerp(1, BOAT, g); y, tp, nd = bob(f)
        wb = 1 + .05 * math.sin(f * 1.7) * seg(f, 770, 783) * (f < G)
        at = (D2[0], WL + y - .02 * k, D2[2]); put_boat(s, "b", at, k * wb, -28, tp, nd, 14 * math.sin(f * .18))
        st = seat(at, k * wb, -28, -3, 0, tp, nd)
        look = ez(f, 786, 794); j = math.sin(math.pi * seg(f, G, G + 9))
        s.pose("p", add(st, (0, .3 * j, 0)), yaw=-62, sit=1, head=(lerp(22 * math.sin(f * .07), 35 * math.sin((f - 786) * .3), look), lerp(4, 16, look)), la=(48 + 30 * j, 6 + 20 * j), ra=(48 + 30 * j, 6 + 20 * j))
        s.burst("w", f, G, (D2[0], .1, D2[2]), speed=.24, size=.16, life=22, floor=WL); s.puff("d", f, G, (D2[0], .4, D2[2]), r=2.4, size=.3, life=10)
    s.draw = draw
    s.cam = lambda f: drift(f, 737, 807, orbit((D2[0], .3, D2[2]), 5.4, 1.5, 62), orbit((D2[0], .3, D2[2]), 8.0, 2.6, 34), add(D2, (0, .15, 0)), add(D2, (0, .2, 0)))

@shot(808, 849, D2, fov=50)
def s21(s):
    s.fig("p", shade=False); boat(s, "b"); boat(s, "c"); s.measure("m"); s.measure("n")
    def draw(f):
        y, tp, nd = bob(f); a = (D2[0] - .3, WL + y - .04, D2[2] - 1.5); b = (D2[0] - .3, WL + .7 * y, D2[2] + 1.75)
        put_boat(s, "b", a, BOAT, 0, tp * .6, nd * .6, 72); put_boat(s, "c", b, 1, 0, tp, nd, 72)
        s.pose("p", seat(a, BOAT, 0, -2, 0, tp * .6, nd * .6), yaw=-20, sit=1, head=(4, 24), la=(45, 6), ra=(45, 6))
        s.show_measure("m", (a[0] - BOAT, 1.45, a[2] - BOAT * .62), (a[0] + BOAT, 1.45, a[2] - BOAT * .62), "3.95 m", fast(f, 810, 818), 2.1, .05)
        s.show_measure("n", (b[0] - 1, .5, b[2] - .8), (b[0] + 1, .5, b[2] - .8), "2 m", fast(f, 822, 830), 1.7, .04, off=.06)
    s.draw = draw
    s.cam = lambda f: drift(f, 808, 849, (D2[0] + .9, 6.8, D2[2] + 7.0), (D2[0] - .5, 7.3, D2[2] + 6.4), (D2[0] - .3, 0, D2[2] - .1), (D2[0] - .3, 0, D2[2] - .1))

SEATS = [(9, 4), (9, -4), (3, 4), (3, -4), (-3, 4), (-3, -4), (-9, 4), (-9, -4)]
@shot(850, 884, D2, fov=48)
def s22(s):
    s.fig("p", shade=False); boat(s, "b")
    def draw(f):
        y, tp, nd = bob(f); at = (D2[0], WL + y, D2[2]); q = put_boat(s, "b", at, BOAT, -90, tp * .6, nd * .6, 16 * math.sin(f * .2))
        p = seat(at, BOAT, -90, 9, 4, tp * .6, nd * .6)
        t = seg(f, 850, 884); s.pose("p", p, yaw=0, sit=1, head=(38 * math.sin(6.28 * t), 6), la=(45, 6), ra=(45, 6))
    s.draw = draw
    s.cam = lambda f: drift(f, 850, 884, add(D2, (1.8, 2.9, 6.4)), add(D2, (.6, 2.7, 5.8)), add(D2, (0, .25, .4)), add(D2, (0, .3, .4)))
@shot(885, 939, D2, fov=50)
def s23(s):
    for i in range(8): s.fig(f"p{i}", shade=False)
    boat(s, "b"); s.bits("d", 10, "white_concrete")
    IN = [0, 885, 890, 896, 902, 907, 913, 919]
    def draw(f):
        y, tp, nd = bob(f); dip = sum(.07 * math.sin(math.pi * seg(f, h, h + 8)) for h in IN[1:]) + .012 * sum(f >= h + 3 for h in IN[1:])
        rk = sum((4 if i % 2 else -4) * math.sin(math.pi * seg(f, h, h + 9)) for i, h in enumerate(IN) if i)
        at = (D2[0], WL + y - dip, D2[2]); put_boat(s, "b", at, BOAT, -90, tp * .6 + rk, nd * .6, 16 * math.sin(f * .2))
        turn = ez(f, 926, 932)
        for i, (x, z) in enumerate(SEATS):
            if f < IN[i]: s.nofig(f"p{i}"); continue
            t = 1 if i == 0 else seg(f, IN[i], IN[i] + 6)
            p = add(seat(at, BOAT, -90, x, z, tp * .6 + rk, nd * .6), (0, 2.6 * (1 - t * t), 0))
            up = 1 - t; w = 120 * ez(f, 928, 934) if i in (0, 3, 6) else 0
            s.pose(f"p{i}", p, yaw=0, sit=1, head=((1 - turn) * 30 * math.sin(f * .16 + i * 2) + turn * 8, 4 - 10 * turn), la=(45 + 90 * up + (w if i % 2 else 0), 5), ra=(45 + 90 * up + (0 if i % 2 else w + (12 * math.sin(f * .9) if w else 0)), 5))
        s.puff("d", f, 919, (D2[0], .3, D2[2]), r=2.2, size=.0, life=10)
    s.draw = draw
    s.cam = lambda f: drift(f, 885, 939, add(D2, (.9, 2.6, 5.5)), add(D2, (-1.1, 3.1, 6.9)), add(D2, (0, .3, .3)), add(D2, (0, .15, .2)))

# ================================================= the tools
Q1 = (25, 0, 29)
@shot(940, 966, Q1, fov=50)
def s24(s):
    s.fig("p"); s.item("ax", "stone_axe")
    def draw(f):
        z = lerp(1.6, -1.4, seg(f, 940, 966)); w = walk(f, .5, 36)
        h = s.pose("p", add(Q1, (0, .04 * abs(math.sin(f * .5)), z)), yaw=180, ll=w, rl=-w, la=(-w, 6), ra=(128, 6), head=(0, 2), ground=0)
        hold_axe(s, "ax", h["ra"], .85)
    s.draw = draw
    s.cam = lambda f: drift(f, 940, 966, add(Q1, (-.8, .95, -3.2)), add(Q1, (-.9, .8, -5.0)), add(Q1, (0, .85, 1.6)), add(Q1, (0, .75, -1.4)))
Q2 = (18.2, 0, 36.4)
def small_shield(s, tag, h, sc=1.0): s.spr(tag, add(h[0], (0, 0, 0)), sc, h[1])
@shot(967, 990, Q2, fov=42)
def s25(s):
    s.fig("p"); s.item("ax", "stone_axe"); s.item("sh", "shield")
    def draw(f):
        a, b = pop(f, 967, 974), pop(f, 974, 981)
        h = s.pose("p", Q2, yaw=180, head=(lerp(-28, 28, ez(f, 972, 979)) * (1 - ez(f, 983, 988)), 6), la=(20 + 25 * a, 26 + 22 * a), ra=(20 + 62 * b, 22))
        put_shield(s, "sh", add(h["la"][0], (.1, .02, -.42)), 1.0 * max(a, 0), ry(165))
        hold_axe(s, "ax", h["ra"], .85 * max(b, 0))
    s.draw = draw
    s.cam = lambda f: drift(f, 967, 990, add(Q2, (.8, 1.35, -4.9)), add(Q2, (-.3, 1.25, -4.6)), add(Q2, (-.2, .8, 0)), add(Q2, (-.2, .8, 0)))
Q3 = (29, 0, 30)
FACE = ry(180)                                                  # seen from the north
SHB = [(1005, 0, 0), (1009, -1, 1), (1012, 0, 1), (1016, 1, 1), (1020, -1, 2), (1025, 1, 2)]
@shot(991, 1030, Q3, fov=55)
def s26(s):
    s.fig("p"); s.bits("d", 12, "white_concrete")
    for i in range(6): s.block(f"k{i}", "oak_planks")
    def draw(f):
        for i, (h, x, y) in enumerate(SHB):
            t = seg(f, h - 8, h); sq = .1 * math.sin(math.pi * seg(f, h, h + 5))
            if f < h - 8: s.hide(f"k{i}"); continue
            s.put(f"k{i}", add(Q3, (x, y + 7 * (1 - t * t), 0)), (1 + sq, 1 - sq, 1 + sq), I, (.5, 0, .5))
        j = max(math.sin(math.pi * seg(f, h, h + 6)) for h, _, _ in SHB)
        s.pose("p", add(Q3, (1.95, .1 * j, -1.0)), yaw=130, head=(-12, lerp(0, -24, ez(f, 1003, 1020))), la=(8 + 40 * j, 8 + 14 * j), ra=(8 + 40 * j, 8 + 14 * j), ground=0)
        s.puff("d", f, 1005, add(Q3, (0, .1, 0)), r=1.3, size=.25, life=9)
    s.draw = draw
    def cam(f):
        e, a = drift(f, 991, 1030, add(Q3, (-1.6, 1.0, -8.6)), add(Q3, (-.8, 1.3, -8.0)), add(Q3, (.6, 1.15, 0)), add(Q3, (.6, 1.25, 0)))
        for h, _, _ in SHB: k = shake(f, h, .05, 5); e, a = add(e, k), add(a, k)
        return e, a
    s.cam = cam
@shot(1031, 1060, Q3, fov=42)
def s27(s):
    s.fig("p"); s.item("in", "iron_ingot")
    for i in range(6): s.block(f"k{i}", "oak_planks")
    def draw(f):
        for i, (h, x, y) in enumerate(SHB): s.put(f"k{i}", add(Q3, (x, y, 0)), 1, I, (.5, 0, .5))
        t = ez(f, 1036, 1046); d = ez(f, 1050, 1055)
        h = s.pose("p", add(Q3, (0, 2, .1)), yaw=180, head=(0, lerp(20, -20, t) + 30 * d), ra=(lerp(40, 170, t) * (1 - d) + 60 * d, lerp(-14, 4, t)), la=(lerp(40, 14, t), -10), ground=2)
        s.spr("in", add(h["ra"][0], (0, .12, -.1)), .62, FACE)
    s.draw = draw
    s.cam = lambda f: drift(f, 1031, 1060, add(Q3, (-1.2, 2.6, -5.0)), add(Q3, (-.4, 3.1, -4.0)), add(Q3, (0, 2.65, 0)), add(Q3, (0, 2.75, 0)))
def put_shield(s, tag, pos, sc, q=I):
    """`pos` = the middle of the shield, its painted side to +z before `q`."""
    s.spr(tag, pos, sc / .9, q, SH_MID)
SH_MID = (-.449, -.449, -.353)                  # measured (t_shield.py): the game draws it .9 as big and off its middle
S_H = SHIELD * 22 / 16
@shot(1061, 1084, Q3, fov=62)
def s28(s):
    s.fig("p"); s.item("sh", "shield"); s.bits("d", 26, "white_concrete"); s.measure("m")
    for i in range(6): s.block(f"k{i}", "oak_planks")
    def draw(f):
        t = slow(f, 1061, 1070)
        for i, (h, x, y) in enumerate(SHB):
            if f >= 1070: s.hide(f"k{i}"); continue
            s.put(f"k{i}", add(Q3, mul((x, y - 1, 0), 1 - .8 * t), (0, 1.5, 0)), 1 - .4 * t, ry(90 * t))
        s.puff("d", f, 1069, add(Q3, (0, 1.8, 0)), r=3.0, size=.7, life=11)
        g = pop(f, 1070, 1077)
        if f >= 1070: put_shield(s, "sh", add(Q3, (0, S_H / 2 * max(.05, g), 0)), SHIELD * max(.05, g), FACE)
        else: s.hide("sh")
        j = fast(f, 1070, 1078)
        s.pose("p", add(Q3, (2.05 + .15 * j, 0, -1.2 - .3 * j)), yaw=lerp(130, 120, j), lean=-8 * j, head=(-10, lerp(-20, -42, j)), la=(8 + 30 * j, 8 + 20 * j), ra=(8 + 30 * j, 8 + 20 * j))
        s.show_measure("m", add(Q3, (-1.85, 0, -.3)), add(Q3, (-1.85, S_H, -.3)), "", fast(f, 1074, 1081), 0, .07)
        s.words("mt", "5.79 m", add(Q3, (0, S_H + .15, -.4)), 3.2 * pop(f, 1074, 1081))
    s.draw = draw
    s.cam = lambda f: tuple(add(v, shake(f, 1070, .1, 8)) for v in drift(f, 1061, 1084, add(Q3, (-1.4, .8, -8.2)), add(Q3, (-1.0, .7, -9.4)), add(Q3, (.4, 1.6, 0)), add(Q3, (.4, 2.5, 0)), lambda t: t * t * (3 - 2 * t)))

Q4 = (27, 0, 27)
COB = [(1093, (-.6, 0, .1), 4), (1102, (.55, 0, -.1), -7), (1111, (-.05, 1, 0), 12)]
STICK = (.5 * 4096 / 37) ** (1 / 3)
def cobs(s, f):
    for i, (h, p, a) in enumerate(COB):
        t = seg(f, h - 8, h); sq = .1 * math.sin(math.pi * seg(f, h, h + 5))
        if f < h - 8: s.hide(f"c{i}"); continue
        s.put(f"c{i}", add(Q4, p, (0, 7 * (1 - t * t), 0)), (1 + sq, 1 - sq, 1 + sq), ry(a), (.5, 0, .5))
@shot(1085, 1120, Q4, fov=48)
def s29(s):
    s.fig("p"); s.bits("w", 10, "cobblestone")
    for i in range(3): s.block(f"c{i}", "cobblestone")
    def draw(f):
        cobs(s, f); j = max(math.sin(math.pi * seg(f, h, h + 6)) for h, _, _ in COB)
        s.pose("p", add(Q4, (.4, .13 * j, -1.8)), yaw=-30, head=(0, lerp(-28, 6, ez(f, 1108, 1116))), la=(10 + 50 * j, 8 + 16 * j), ra=(10 + 50 * j, 8 + 16 * j), ground=0)
        s.burst("w", f, 1111, add(Q4, (0, 1, 0)), speed=.12, size=.13, life=18, floor=0)
    s.draw = draw
    def cam(f):
        e, a = drift(f, 1085, 1120, orbit(Q4, 6.6, .9, 82), orbit(Q4, 6.0, 1.3, 66), add(Q4, (0, .85, -.75)), add(Q4, (0, .95, -.7)))
        for h, _, _ in COB: k = shake(f, h, .06, 6); e, a = add(e, k), add(a, k)
        return e, a
    s.cam = cam
@shot(1121, 1151, Q4, fov=52, spin=180)
def s30(s):
    s.fig("p"); s.item("k0", "stick"); s.item("k1", "stick"); s.bits("w", 10, ["dirt", "gravel"])
    for i in range(3): s.block(f"c{i}", "cobblestone")
    def draw(f):
        cobs(s, 1120)
        H = 1140
        for i, (h, x, z, a) in enumerate(((1129, .9, -1.35, 8), (H, -1.9, -.55, -10))):
            t = seg(f, h - 9, h); y = 6 * (1 - t * t)
            if i == 1 and f >= H: y = 0
            r = lerp(70, 0, t); hp = .35 * math.sin(math.pi * seg(f, h, h + 7))
            top = .2 if i == 0 else lerp(1.55, .2, ez(f, H + 1, H + 7))
            # lying: the stick picture's long way is turned level
            if f < h - 9: s.hide(f"k{i}")
            else: s.spr(f"k{i}", add(Q4, (x if i == 0 else 0 + .2, y + top + hp, z)), STICK, qm(ry(a), rz(-45 + r)))
        hit = f >= H; d = ez(f, H, H + 6)
        s.pose("p", add(Q4, (-1.5, 0, -.6)), yaw=-140, tip=0, lean=0, sit=d, head=(lerp(-30, 0, d), lerp(8, 30, d)), la=(10 + 60 * d, 10 + 20 * d), ra=(10 + 60 * d, 10 + 20 * d), red=H <= f < H + 8)
        s.burst("w", f, 1129, add(Q4, (.9, .1, -1.3)), speed=.14, size=.12, life=16, floor=0)
    s.draw = draw
    s.cam = lambda f: tuple(add(v, shake(f, 1129, .08, 6), shake(f, 1140, .1, 7)) for v in drift(f, 1121, 1151, orbit(add(Q4, (-.3, 0, 0)), 6.6, 1.5, 200), orbit(add(Q4, (-.5, 0, 0)), 6.0, 1.3, 190), add(Q4, (-.2, .8, 0)), add(Q4, (-.4, .75, 0))))
AX_GRIP = (.22, .42, 0)
@shot(1152, 1178, Q4, fov=62, spin=180)
def s31(s):
    s.fig("p"); s.item("ax", "stone_axe"); s.bits("w", 24, ["stone", "cobblestone", "gravel"]); s.bits("d", 16, "white_concrete"); s.measure("m"); s.shade("big")
    H = 1164
    def draw(f):
        y = lerp(10, 0, slow(f, 1153, H)); wob = 3 * math.exp(-(f - H) / 6) * math.sin((f - H) * 1.2) if f >= H else 0
        s.spr("ax", add(Q4, (.5, y - .5, 0)), AXE, qm(ry(180), rz(-135 + wob)), AX_GRIP)
        j = seg(f, H, H + 8)
        s.pose("p", add(Q4, (-1.7 - .6 * fast(f, H, H + 8), 2.2 * j * (1 - j), -.9)), yaw=-130, lean=-12 * fast(f, H, H + 8), head=(0, lerp(-50, -30, j)), la=(20 + 90 * j, 10 + 30 * j), ra=(20 + 90 * j, 10 + 30 * j), ground=0)
        s.dark("big", add(Q4, (.5, 0, 0)), 2.6 * ez(f, 1152, H))
        s.burst("w", f, H, add(Q4, (.5, .1, -.3)), speed=.24, size=.28, life=24, floor=0); s.puff("d", f, H, add(Q4, (.5, .2, 0)), r=2.6, size=.5, life=11)
        s.words("mt", "7.48 m", add(Q4, (.3, 7.15, -.6)), 3.4 * pop(f, H + 1, H + 7))
        for x in "lab": s.hide("m" + x)
    s.draw = draw
    s.cam = lambda f: tuple(add(v, shake(f, H, .28, 12)) for v in drift(f, 1152, 1178, add(Q4, (-1.7, .8, -9.0)), add(Q4, (-1.4, .75, -9.6)), add(Q4, (-.2, 3.0, 0)), add(Q4, (-.2, 3.1, 0))))

# both lean behind him; the evening comes
Q5 = (24, 0, 26)
def rest(s):
    s.spr("ax", add(Q5, (-2.7, -.5, 3.6)), AXE, qm(ry(180), rx(4), rz(-143)), AX_GRIP)
    put_shield(s, "sh", add(Q5, (2.1, S_H / 2 - .1, 3.0)), SHIELD, qm(ry(180), rx(-7), rz(5)))
@shot(1179, 1211, Q5, fov=62, spin=180)
def s32(s):
    s.fig("p"); s.item("ax", "stone_axe"); s.item("sh", "shield")
    def draw(f):
        rest(s); t = ez(f, 1181, 1188) - 2 * ez(f, 1195, 1203)
        s.pose("p", Q5, yaw=180, head=(50 * t, -20), la=(6, 8), ra=(6, 8), lean=-3)
    s.draw = draw
    s.cam = lambda f: drift(f, 1179, 1211, add(Q5, (.7, 1.0, -8.0)), add(Q5, (.0, .9, -7.0)), add(Q5, (0, 2.2, 1)), add(Q5, (0, 2.15, 1)))
@shot(1212, 1250, Q5, fov=45, spin=180)
def s33(s):
    s.fig("p"); s.item("ax", "stone_axe"); s.item("sh", "shield")
    def draw(f):
        rest(s); t = ez(f, 1214, 1222); n = 14 * abs(math.sin((f - 1232) * .35)) * (1 if 1232 <= f < 1250 else 0)
        s.pose("p", Q5, yaw=180, head=(-50 * (1 - t), -20 * (1 - t) + 2 + n), la=(6, 8), ra=(6 + 60 * ez(f, 1222, 1230) * 0, 8))
    s.draw = draw
    s.cam = lambda f: drift(f, 1212, 1250, add(Q5, (-.5, 1.45, -3.4)), add(Q5, (-.05, 1.42, -1.75)), add(Q5, (0, 1.2, 0)), add(Q5, (0, 1.27, 0)), lambda t: t ** 1.6)

# ================================================= the end
E1 = (23, 0, 23)
def armed(s, f, pos, yaw, a=1.0, b=1.0, axe=(100, 20), sh=(60, 20), lean=0, fall=0, head=(0, 0), tip=0, legs=(0, 0), wob=0, sf=None, af=None, ax_turn=0):
    """The figure with both: a/b = how far shield and axe have come to its hands (0..1)."""
    h = s.pose("p", pos, yaw=yaw, lean=lean, tip=tip, head=head, la=sh, ra=axe, ll=legs[0], rl=legs[1], ground=0)
    B = facing(yaw)
    ph, qh = h["ra"]
    ta = qm(h["B"], ry(0), rz(wob)); 
    p1 = ph; q1 = qm(ta, rz(45 + ax_turn))
    if af and b < 1: p1 = mix(af[0], ph, b); q1 = qm(ta, rz(45 + ax_turn + (1 - b) * af[1]))
    s.spr("ax", p1, AXE, q1, (-.27, -.33, 0))
    ps = add(h["la"][0], rot(h["B"], (1.35, S_H / 2 - .95, .3)))
    if sf and a < 1: ps = mix(sf, ps, a)
    put_shield(s, "sh", ps, SHIELD, qm(h["B"], ry(-8), rz((1 - a) * 200)))
    return h
@shot(1251, 1285, E1, fov=62, time="noon")
def s34(s):
    s.fig("p"); s.item("ax", "stone_axe"); s.item("sh", "shield"); s.bits("d", 16, "white_concrete"); s.bits("w", 18, ["stone", "gravel", "cobblestone"])
    def draw(f):
        a, b = slow(f, 1254, 1264), slow(f, 1263, 1273)
        r = ez(f, 1251, 1257); k = math.sin(math.pi * seg(f, 1264, 1270)) + math.sin(math.pi * seg(f, 1273, 1279))
        armed(s, f, add(E1, (0, 0, 0)), 0, a, b, axe=(lerp(10, 20, r), lerp(8, 82, r)), sh=(lerp(10, 40, r), lerp(8, 60, r)), lean=-4 * k, head=(lerp(0, -40, ez(f, 1252, 1256)) + 80 * ez(f, 1264, 1268) - 40 * ez(f, 1274, 1279), -8),
              sf=add(E1, (9, 9, -2)), af=(add(E1, (-7, 12, -2)), 300), wob=5 * math.exp(-(f - 1273) / 5) * math.sin((f - 1273)) if f > 1273 else 0)
        s.puff("d", f, 1264, add(E1, (1.5, .2, 0)), r=2.5, size=.35, life=10); s.burst("w", f, 1273, add(E1, (0, .1, 0)), speed=.2, size=.2, life=20, floor=0)
    s.draw = draw
    s.cam = lambda f: tuple(add(v, shake(f, 1264, .12, 7), shake(f, 1273, .22, 9)) for v in drift(f, 1251, 1285, add(E1, (.8, .7, 8.6)), add(E1, (.3, .8, 11.0)), add(E1, (.5, 1.9, 0)), add(E1, (.3, 2.7, 0))))
@shot(1286, 1318, E1, fov=60, time="noon")
def s35(s):
    s.fig("p"); s.item("ax", "stone_axe"); s.item("sh", "shield")
    def draw(f):
        w = math.sin(f * .55); armed(s, f, E1, 0, axe=(30, lerp(82, 96, ez(f, 1286, 1310))), sh=(40, 60), head=(10 * math.sin(f * .2), -6), tip=1.5 * w, wob=1.5 * w)
    s.draw = draw
    s.cam = lambda f: drift(f, 1286, 1318, add(E1, (-1.2, .35, 7.0)), add(E1, (2.0, .35, 8.2)), add(E1, (.75, 2.6, 0)), add(E1, (1.0, 2.9, 0)))
@shot(1319, 1353, E1, fov=64, time="noon")
def s36(s):
    s.fig("p"); s.item("ax", "stone_axe"); s.item("sh", "shield"); s.bits("d", 26, "white_concrete"); s.bits("w", 20, ["stone", "gravel", "cobblestone"])
    F0, F1 = 1332, 1343
    def draw(f):
        up = ez(f, 1319, 1328); fall = slow(f, F0, F1); w = math.sin(f * .7) * up * (1 - fall)
        armed(s, f, E1, 0, axe=(30, lerp(96, 150, up)), sh=(40, lerp(60, 70, up)), head=(0, -10 * up), lean=-3 * w - 84 * fall - 2 * up, tip=2.5 * w, wob=2 * w,
              legs=(lerp(0, 55 + 25 * math.sin(f * 1.1), fall), lerp(0, 55 - 25 * math.sin(f * 1.1), fall)))
        s.puff("d", f, F1, add(E1, (0, .2, -3.5)), r=4.0, size=.45, life=12); s.burst("w", f, F1, add(E1, (0, .1, -3)), speed=.3, size=.3, life=20, floor=0)
    s.draw = draw
    s.cam = lambda f: tuple(add(v, shake(f, F1, .35, 9)) for v in drift(f, 1319, 1353, add(E1, (3.4, 1.3, 10.5)), add(E1, (3.4, 3.7, 9.6)), add(E1, (.4, 2.9, 0)), add(E1, (.5, 1.9, -1.0))))

DROP = dict(s01=.3, s02=.8, s03=.1, s04=.35, s05=.1, s06=.45, s09=.33, s10=.2, s13=.2, s14=.2, s15=.4, s16=.5, s17=.55, s18=.6, s19=.4, s20=.35,
            s21=1.5, s22=.4, s23=.3, s24=-.15, s25=.2, s26=.6, s27=.2, s28=.7, s29=.35, s30=.5, s31=1.0, s32=1.0, s34=1.1, s35=.5, s36=1.1)
def make(row):
    name, fn, a, b, at, kw = row
    s = Shot(name, a, b, at, **kw); fn(s)
    c0, d = s.cam, DROP.get(name, 0)                    # aim lower: the thing stands higher, over the subtitles
    s.cam = lambda f: (lambda e, a: (e, (a[0], a[1] - d, a[2])))(*c0(f))
    return s
if __name__ == "__main__":
    look = int(sys.argv[1]); names = sys.argv[2:]
    assert [r[2] for r in ALL] == [1] + [r[3] + 1 for r in ALL[:-1]] and ALL[-1][3] == 1353, "a hole between two shots"
    todo = [make(r) for r in ALL if not names or r[0] in names]
    if look < 0:                                            # only the sums, no game
        for s in todo:
            for f in range(s.a, s.b + 1): s.draw(f); s.cam(f)
        print(len(todo), "shots, the sums run"); sys.exit()
    from concurrent.futures import ThreadPoolExecutor        # all in the line at once
    import time
    with ThreadPoolExecutor(40) as ex:
        for s in todo: ex.submit(s.film, look); time.sleep(.05)
