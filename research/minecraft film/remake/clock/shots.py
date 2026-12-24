"""Every shot of the remake. Picture numbers are those of the whole video.
    python "research/minecraft film/remake/clock/shots.py" A C          films those shots
    python "research/minecraft film/remake/clock/shots.py" draft A C    only every 9th picture, into the draft folder"""
from rm import *
from world import KIT, VZ, ready_house, box
S = {}
def shot(f): S[f.__name__] = f; return f
def lerp3(a, b, t): return mix(v(*a), v(*b), t)
KX, KZ = KIT                                                        # cottage: door at KX, front wall at KZ (face z = 498.0)
BUT = (6 / 16, 4 / 16, 2 / 16)                                      # the button's own measure
BIGB = (4096 / 48) ** (1 / 3)                                       # 4.40: one whole block made into one button
CAKE = ((3.0 + 50 / 770 + .01) / (14 * 14 * 8 / 4096)) ** (1 / 3)   # 2.00: three thousand litres of milk and the rest
BOAT = (5 / ((28*3*16 + 2*28*6*2 + 2*6*18 + 2*6*16 + 2*(1.6*1.6*17 + 1.2*5.5*7)) / 4096)) ** (1 / 3)
AXE = (4 / (60 / 4096)) ** (1 / 3)                                  # 6.49: three blocks of stone and two sticks of half a block
SHIELD = ((6 + 1 / 9) / ((12 * 22 + 72) / 4096)) ** (1 / 3)         # 4.21: six blocks of wood and a ninth of a block of iron
STICK = (.5 / (37 / 4096)) ** (1 / 3)
def button(s, face="wall", pressed=False):
    p = {"face": face, "facing": "north", "powered": "true" if pressed else "false"}
    return s.block("oak_button", (.5, .5, 15 / 16) if face == "wall" else (.5, 1 / 16, .5), p)

@shot
def A():      # 1-80: the crafting table takes everything in, and breaks
    s = Shot("A", 1, 80, (4000, G, 507), fov=50); T = v(4000.5, G + .5, 507.5)
    t = s.block("crafting_table"); f = Fig(s)
    ids = ["oak_planks", "milk_bucket", "wheat", "iron_ingot", "cobblestone", "sugar", "egg", "stick", "oak_planks", "cobblestone", "iron_ingot", "wheat", "milk_bucket", "stick"]
    it = [s.item(x) for x in ids]; b = Burst(s, ["crafting_table", "oak_planks", "crafting_table", "dirt", "grass_block"], 46, T, .42, .62, (.1, .32), 4, G)
    big = [button(s), s.block("cake", (.5, .25, .5)), s.item("stone_axe")]
    for i in s.pictures():
        for k, x in enumerate(it):
            u = part(i, -14 + k * 4, 7 + k * 4)
            if 0 < u < 1:
                a = v(4000.5 + 3 * math.cos(k * 2.4), G + 3.1 + .5 * math.sin(k * 1.7), 507.5 + 2.2 * math.sin(k * 2.4)); p = mix(a, T + v(0, .6, 0), slow(u) * .8 + u * .2) + v(0, math.sin(u * 3.1) * .5, 0)
                x.put(p, yawq(0 + 15 * math.sin(i * .3 + k)), .85 * (1 - .65 * slow(u)) * min(1, u * 5))
            else: x.hide()
        sw = ease(part(i, 30, 51)); j = v(math.sin(i * 2.7), 0, math.cos(i * 2.1)) * .06 * sw
        if i < 52: t.put(T + j + v(0, .22 * sw, 0), Q((math.sin(i), .3, 1), 6 * sw * math.sin(i * 1.9)), 1 + .45 * sw + .04 * math.sin(i * .9))
        else: t.hide()
        n = i - 52; b.set(n)
        if i == 52: s.do += [f"particle explosion_emitter {T[0]} {T[1]} {T[2]} 0 0 0 0 1 force", f"particle block{{block_state:\"minecraft:crafting_table\"}} {T[0]} {T[1]+.4} {T[2]} .5 .5 .5 .3 90 force"]
        if n < 0:
            f.set((4002.1, G, 508.0), 98, armR=(35 + 25 * math.sin(i * .55)) * (1 - sw) + 70 * sw, armL=(35 - 25 * math.sin(i * .55)) * (1 - sw) + 70 * sw, nod=12, lean=-8 * sw)
        else:
            u = min(1, n / 21); y = 3.1 * 4 * u * (1 - u); f.set((4002.1 - .5 * u, G + y + (.15 if u == 1 else 0), 508.0 - 3.6 * u), 98 + 70 * u, armR=150 * min(1, n / 5), armL=140 * min(1, n / 5), outR=40, outL=40, legR=30 * math.sin(n * .7), legL=-30 * math.sin(n * .7), lean=-90 * quick(u), floor=G + .02)
        for k, (x, sz, ax) in enumerate(zip(big, (BIGB, CAKE, AXE * .8), ((1, 1, 0), (.4, 1, .3), (0, .3, 1)))):
            m = n - 1
            if m < 0: x.hide(); continue
            u = m / 27; a = (-2.4, .5, 2.2)[k]; h = (3.6, 2.2, 5.4)[k]
            x.put(T + v(a * quick(u), h * quick(u * 1.15), (-1.2, -1.6, 2.5)[k] * u), Q(ax, 24 * m * (.5 + .3 * k) + 30), sz * pop(m / 12))
        if i < 41: cam, at = lerp3((3997.4, G + 2.7, 501.3), (3998.3, G + 2.0, 503.2), i / 41), (4001.1, G + 1.25, 507.7); cam = near(cam, at, .80); fo = 50
        else: u = part(i, 41, 80); cam, at = lerp3((3998.6, G + .9, 502.9), (3997.6, G + .8, 500.2), quick(u)) + shake(i, 52, 20, .16), lerp3((4000.8, G + 1.1, 507.6), (4001.1, G + 2.7, 507.6), ease(part(i, 50, 62))); fo = 58
        s.snap(aim(cam, at, fo, .40), fo)
    return s

@shot
def C():      # 81-107: one button
    s = Shot("C", 81, 107, (KX - 1, G, 496), fov=45); f = Fig(s); b, d = button(s), button(s, pressed=True); w = v(KX - .5, G + 1.5, 498 - 1 / 16); l = Label(s, "37.5 cm")
    for i in s.pictures():
        p = ease(part(i, 93, 98)) - ease(part(i, 101, 105)); on = p > .75
        (d if on else b).put(w); (b if on else d).hide()
        pose = dict(yaw=6, armR=74 + 10 * p, outR=2, armL=8, nod=8, look=12); f.set((0, 0, 0), **pose); hand = f.hands["R"][0]
        F = v(KX - .47, G + 1.44, 497.60 + .14 * p - .25 * (1 - ease(part(i, 81, 92)))) - hand; f.set((F[0], G, F[2]), **pose)
        l.set(w + v(-.1875, .2, -.09), w + v(.1875, .2, -.09), part(i, 84, 90), .5, (0, .05, 0), .014, .07)
        u = part(i, 81, 107); s.snap(aim(lerp3((KX - 2.75, G + 2.15, 495.6), (KX - 2.35, G + 2.0, 495.95), u), w + v(.12, .0, -.1), 45, .37, .5))
    return s

YARD = mow(KX - 12, 482, KX + 8, 497)
@shot
def D():      # 108-212: a whole block goes into it, and nearly all of it is wasted
    s = Shot("D", 108, 212, (KX - 2, G, 493), fov=48); f = Fig(s); B = v(KX - 2.4, G + .5, 493.6); b = s.block("oak_planks"); l = Label(s, "1 m"); e = [s.block("white_concrete") for _ in range(12)]; bt = button(s, "floor"); g = s.block("glass")
    F = (KX - .7, G, 494.1); s.build = YARD
    for i in s.pictures():
        h = drop(i, 121, 5.2, 11); c = ease(part(i, 157, 169))
        if h is None or c >= 1: b.hide()
        else: b.put(B + v(0, h, 0), yawq(540 * c), 1 - .93 * c)
        if i in (121, 169): s.do.append(f"particle {'cloud' if i == 121 else 'poof'} {B[0]} {G+.15} {B[2]} .45 .05 .45 .03 6 force")
        l.set(B + v(.62, -.5, -.5), B + v(.62, .5, -.5), part(i, 128, 134) * (1 - part(i, 152, 157)), .95, (.0, -.1, -.0) if 0 else (0, .62, 0), tickdir=(1, 0, 0))
        k = part(i, 171, 182)
        for n, x in enumerate(e):
            ax = n // 4; q = [(n % 4 // 2) - .5, (n % 2) - .5]; o = [0, 0, 0]; o[(ax + 1) % 3], o[(ax + 2) % 3] = q; z_ = [.025] * 3; z_[ax] = 1.02 * quick(k)
            x.put(B + v(*o), I4, z_) if k > 0 else x.hide()
        g.put(B, I4, .99) if k > .5 else g.hide()
        bt.put(v(B[0], G + 1 / 16, B[2]), I4, pop(part(i, 165, 174))) if i > 165 else bt.hide()
        hop = bump(i, 121, 131) * .35; sh = ease(part(i, 190, 197)) * (1 - ease(part(i, 207, 212)) * .4)
        f.set((F[0], G + hop, F[2]), mix(98, 150, sh), nod=mix(8, 30, ease(part(i, 166, 176))) * (1 - sh), lean=16 * ease(part(i, 169, 178)) * (1 - sh), armR=50 * hop / .35 + 40 * sh, armL=50 * hop / .35 + 40 * sh, outR=55 * sh + 30 * hop, outL=55 * sh + 30 * hop, side=5 * sh)
        if i < 171: u = part(i, 108, 170); cam, at, fo = lerp3((KX - 3.6, G + 1.9, 487.9), (KX - 3.0, G + 1.6, 489.3), u) + shake(i, 121, 9, .05), (KX - 1.7, G + .95, 493.8), 48; cam = near(cam, at, mix(.95, .8, u))
        else: u = part(i, 171, 212); cam, at, fo = lerp3((KX - 3.5, G + 1.3, 490.8), (KX - 3.0, G + 1.05, 491.1), u), (KX - 1.85, G + .85, 493.7), 50; cam = near(cam, at, 1.18)
        s.snap(aim(cam, at, fo, .39), fo)
    return s

@shot
def F():      # 213-327: the block is cut, 85 buttons come out
    s = Shot("F", 213, 341, (KX - 2, G, 493), fov=50); f = Fig(s); B = v(KX - 2.4, G + .5, 493.6); N = 85; b = s.block("oak_planks"); bs = [button(s, "floor") for _ in range(N)]; ax = s.item("iron_axe"); w = s.words("85", "#ffe14d"); s.build = YARD
    rnd = np.random.default_rng(2); cells = [(a, c, d) for c in range(8) for a in range(3) for d in range(4)]; cells = [cells[k] for k in sorted(rnd.permutation(96)[:N])]; late = rnd.random(N)
    goal = v(KX - 2.2, G + 4.0, 493.4); wall = v(KX - 2.4, G + 1.9, 497.6)
    for i in s.pictures():
        cut = i >= 239
        for k, (x, (a, c, d)) in enumerate(zip(bs, cells)):
            if not cut: x.hide(); continue
            home = v((a - 1) * 5.33 / 16, (c - 3.5) * 2 / 16, (d - 1.5) * 4 / 16); sp = 1 + 1.0 * quick(part(i, 239, 254)) + .12 * math.sin(i * .2)
            p0 = B + v(0, .5 * quick(part(i, 239, 254)), 0) + home * sp
            row, col = divmod(k, 8); p1 = goal + v((col - 3.5) * .46 if row < 10 else (col - 2) * .46, 1.75 - row * .33, 0)
            u = ease(part(i, 262 + 14 * late[k], 282 + 14 * late[k])); m = 0
            p = mix(p0, p1, u) + v(0, 0, -1.2 * math.sin(3.14 * u)); q = Q((1, 0, 0), -90 * u)
            m = slow(part(i, 327 + 5 * late[k], 336 + 5 * late[k])); p = mix(p, wall, m); q = mul(Q((0, 0, 1), 200 * m), q)
            x.put(p, q, (1 + .12 * bump(i, 301 + row * 1.2, 307 + row * 1.2)) * (1 - .3 * m))
        b.hide() if cut else b.put(B)
        sw = [slow(part(i, a, a + 4)) - ease(part(i, a + 4, a + 11)) for a in (222, 235)]; up = max(ease(part(i, 214, 221)) * (i < 226), ease(part(i, 227, 234)) * (i < 240)); arm = 150 * up - 95 * max(0, max(sw)) if up else 40 * max(0, max(sw)) + 15
        if i > 248: arm = 15
        lk = ease(part(i, 262, 276)); f.set((KX - .75, G, 494.0), mix(98, 130, lk), armR=arm, outR=6, armL=20 + 100 * lk, outL=10 + 12 * lk, nod=mix(12, -28, lk), lean=10 * max(0, max(sw)) - 5 * lk, look=0)
        hp, hq = f.hands["R"]; tool(ax, hp, rot(hq, (0, -.35, 1)), rot(hq, (1, 0, 0)), .85)
        if i in (225, 239): s.do.append(f"particle block{{block_state:\"minecraft:oak_planks\"}} {B[0]} {B[1]+.4} {B[2]} .3 .2 .3 .1 {18 if i < 230 else 60} force")
        n = 85 if i >= 317 else max(0, int(85 * part(i, 296, 317)))
        if 296 <= i < 329: w.say(str(max(1, n))); w.put(goal + v(0, 2.15, -.1), I4, 4.2 * (1 + .18 * bump(i, 316, 323)) * min(1, (i - 295) / 4))
        else: w.hide()
        if i < 262: u = part(i, 213, 262); cam, at, fo = lerp3((KX - 4.4, G + 1.8, 489.7), (KX - 4.0, G + 1.7, 490.2), u) + shake(i, 225, 6, .04) + shake(i, 239, 10, .09), (KX - 1.8, G + 1.0, 493.8), 50
        else: u = ease(part(i, 262, 300)); cam, at, fo = lerp3((KX - 3.6, G + 1.5, 489.4), (KX - 3.0, G + 2.4, 485.6), u) + v(.012, 0, 0) * (i - 262), lerp3((KX - 1.8, G + 1.5, 493.8), (KX - 1.95, G + 3.95, 493.6), u), 56
        s.snap(aim(cam, at, fo, mix(.40, .37, part(i, 262, 300))), fo)
    return s

@shot
def H():      # 342-377: a button this big
    s = Shot("H", 342, 377, (KX - 2, G, 496), fov=50); f = Fig(s); b, d = button(s), button(s, pressed=True); y = G + 1.55; l = Label(s, "1.65 m"); s.build = YARD
    for i in s.pictures():
        z = mix(1, BIGB, pop(part(i, 344, 357))); p = ease(part(i, 364, 367)); on = p > .7; w = v(KX - 2.3, y, 498 - z / 16)
        (d if on else b).put(w, I4, z); (b if on else d).hide()
        run = ease(part(i, 352, 364)); a = mix(20, 82, ease(part(i, 356, 364)))
        f.walk((KX - 1.9 + .1 * run, G, mix(495.6, 496.72 + .1 * p, run)), 8, 1.4 * run, 1 - run + .02, armR=a, armL=a, lean=14 * run, nod=-6)
        l.set(w + v(-.825, .68, -.35), w + v(.825, .68, -.35), part(i, 367, 372), 1.05, (0, .08, 0))
        u = part(i, 342, 377); s.snap(aim(lerp3((KX - 5.3, G + 1.9, 492.2), (KX - 4.7, G + 1.7, 492.8), u) + shake(i, 366, 9, .06), (KX - 2.3, G + 1.35, 497.2), 50, .37))
    return s

def cakebox(s): return s.block("cake", (.5, .25, .5))
CP = v(KX + .1, G, 502.9)
@shot
def I():      # 378-426: a cake is only this large
    s = Shot("I", 378, 426, (KX, G, 502), fov=48); f = Fig(s); c = cakebox(s); t = [s.block("stripped_oak_wood") for _ in range(5)]; l = Label(s, "87.5 cm")
    for i in s.pictures():
        t[0].put(CP + v(0, .8, 0), I4, (1.3, .1, 1.1)); [x.put(CP + v(a * .55, .375, b * .45), I4, (.12, .75, .12)) for x, (a, b) in zip(t[1:], ((1, 1), (1, -1), (-1, 1), (-1, -1)))]
        h = drop(i, 387, 1.6, 9); top = CP + v(0, .85 + .25, 0)
        c.hide() if h is None else c.put(top + v(0, h, 0), I4, (1 + .1 * bump(i, 387, 393), 1 - .18 * bump(i, 387, 393), 1 + .1 * bump(i, 387, 393)))
        r = ease(part(i, 394, 402)); f.set((CP[0] + 1.25, G, CP[2] + .25), 105, armR=20 + 45 * r, armL=20 + 45 * r, outR=-12 * r, outL=-12 * r, nod=20, lean=6 * r)
        l.set(top + v(-.4375, .32, -.44), top + v(.4375, .32, -.44), part(i, 403, 410), .85, (0, .07, 0), .025, .15)
        u = part(i, 378, 426); s.snap(aim(lerp3((KX - 1.7, G + 2.3, 499.35), (KX - 1.2, G + 2.0, 499.9), u), (CP[0] + .4, G + 1.25, CP[2]), 48, .41))
    return s

PAS = v(4013, G, 470)
@shot
def J():      # 427-496: but in reality: three thousand litres
    s = Shot("J", 427, 496, tuple(PAS), fov=50, build=[f"fill 4004 {G} 463 4022 {G+8} 476 air", f"summon cow 4014.3 {G} 473.0 {{Tags:[\"rm_clock\",\"rm_clock_cow\"],NoAI:1b,Rotation:[215f,0f]}}", f"summon cow 4012.0 {G} 474.8 {{Tags:[\"rm_clock\"],NoAI:1b,Rotation:[120f,0f]}}", f"summon cow 4016.6 {G} 475.6 {{Tags:[\"rm_clock\"],NoAI:1b,Rotation:[-60f,0f]}}"])
    f = Fig(s); bk = s.item("milk_bucket"); T = PAS + v(.9, 0, 0); gl = [s.block("glass") for _ in range(3)]; m = s.block("snow_block"); st = s.block("snow_block"); l = Label(s, "0 L"); b = [s.item("milk_bucket") for _ in range(3)]
    for i in s.pictures():
        tank = i >= 459; lk = ease(part(i, 440, 449))
        for k, x in enumerate(gl):
            h = drop(i, 461 + k * 3, 3, 6); x.put(T + v(0, .5 + k + h, 0), I4, 1.0) if tank and h is not None else x.hide()
        lev = 3 * ease(part(i, 468, 487)); m.put(T + v(0, lev / 2 + .01, 0), I4, (.96, lev, .96)) if lev > .01 else m.hide()
        pour = 468 <= i <= 486; st.put(T + v(0, (lev + 5.5) / 2, 0), yawq(i * 20), (.32, 5.5 - lev, .32)) if pour else st.hide()
        for k, x in enumerate(b):
            u = part(i, 463 + 6 * k, 470 + 6 * k); o = part(i, 474 + 6 * k, 478 + 6 * k)
            x.put(T + v(0, 5.6, 0), mul(yawq(0), Q((0, 0, 1), 130 * u)), 1.2 * pop(u * 2) * (1 - o)) if tank and 0 < u and o < 1 else x.hide()
        F = PAS + v(-.75, 0, .1)
        if tank: f.set(F, mix(-90, -110, 0), nod=mix(5, -42, ease(part(i, 462, 474))), lean=-7 * ease(part(i, 464, 474)), armL=30 + 20 * math.sin(i * .2), armR=20, outL=8); bk.hide()
        else:
            f.set(F, mix(70, 172, lk), nod=mix(14, 26, bump(i, 446, 460)) - 6 * lk, armR=mix(35, 78, lk), outR=-8 * lk, armL=15 + 30 * lk, look=0)
            hp, hq = f.hands["R"]; bk.put(hp + v(0, -.14, 0), yawq(-10), .62)
        n = int(round(3000 * lev / 3 / 50) * 50) if i < 487 else 3000; l.t.say(f"{n:,} L" if n < 3000 else "3,000 L")
        l.set(T + v(-.68, .02, -.5), T + v(-.68, 3.0, -.5), part(i, 465, 471) if tank else 0, 1.75 + .35 * bump(i, 487, 494), (.62, 1.72, 0), .05, .25, (1, 0, 0))
        if not tank: u = part(i, 427, 459); cam, at, fo, sy = lerp3((PAS[0] - 1.6, G + 1.8, 466.6), (PAS[0] - 1.3, G + 1.6, 467.2), u), PAS + v(-.45, 1.2, .3), 48, .40
        else: u = part(i, 459, 496); cam, at, fo, sy = lerp3((PAS[0] - .9, G + 1.0, 465.3), (PAS[0] - .5, G + .8, 464.6), u), PAS + v(.25, 1.95, 0), 56, .40
        s.snap(aim(cam, at, fo, sy), fo)
    return s

FC = v(4030, G, 469)
@shot
def L():      # 497-535: over fifty kilos of wheat
    s = Shot("L", 497, 535, tuple(FC), fov=48); f = Fig(s); h = [s.block("hay_block")]; w = [s.item("wheat") for _ in range(9)]; l = Label(s, "50 kg"); B = FC + v(-.55, 0, 0)
    for i in s.pictures():
        d = drop(i, 509, 4.5, 11); sq = bump(i, 509, 516); h[0].hide() if d is None else h[0].put(B + v(0, (.34 * (1 - .2 * sq)) / 2 + d, 0), yawq(14), (1.0 + .1 * sq, .34 * (1 - .2 * sq), 1.0 + .1 * sq))
        for k, x in enumerate(w):
            t = i - 509
            if t < 0: x.hide(); continue
            a = k * .7; r = .5 + .055 * t * (1 if t < 14 else 14 / t); y = max(.1, .35 + .30 * t - .02 * t * t); x.put(B + v(math.cos(a) * r, y, math.sin(a) * r * .8), mul(yawq(0 + 30 * math.sin(k)), Q((0, 0, 1), 22 * min(t, 17) * (-1) ** k)), .55)
        if i == 509: s.do.append(f"particle block{{block_state:\"minecraft:hay_block\"}} {B[0]} {G+.3} {B[2]} .5 .2 .5 .15 60 force")
        j = bump(i, 509, 520); f.set(FC + v(.95 + .35 * ease(part(i, 509, 518)), .4 * j, .25), 98, armR=20 + 110 * j, armL=20 + 110 * j, outR=35 * j, outL=35 * j, nod=-20 * (i < 509) + 16 * ease(part(i, 512, 520)), lean=-10 * j)
        l.set(B + v(-.5, .5, -.55), B + v(.5, .5, -.55), part(i, 512, 518), 1.25, (0, .1, 0))
        u = part(i, 497, 535); s.snap(aim(lerp3((FC[0] - 2.2, G + 1.7, 464.9), (FC[0] - 1.6, G + 1.35, 465.7), u) + shake(i, 509, 9, .06), FC + v(.0, .85, 0), 50, .40))
    return s

@shot
def M():      # 536-573: two sugar and one egg, on the counter
    s = Shot("M", 536, 573, (KX, G, 503), fov=40); f = Fig(s); top = v(KX - .1, G + 1.0, 503.0); t = [s.block("dark_oak_planks"), s.block("stripped_oak_wood")]; a = [s.item("sugar"), s.item("sugar")]; e = s.item("egg")
    for i in s.pictures():
        t[0].put(top - v(0, .06, 0), I4, (1.5, .12, .9)); t[1].put(top - v(0, .56, 0), I4, (1.3, .88, .7))
        for k, x in enumerate(a):
            h = drop(i, 541 + 7 * k, .9, 6); x.hide() if h is None else x.put(top + v(.33 - .31 * k, .12 + h, -.15), yawq(0 + 8 * math.sin(i * .12 + k)), .36)
        h = drop(i, 565, .9, 6); r = 0 if i < 565 else 22 * math.sin((i - 565) * .55) * max(0, 1 - (i - 565) / 16); e.hide() if h is None else e.put(top + v(-.29, .1 + h, -.2), mul(yawq(0), Q((0, 0, 1), r)), .3)
        f.set((top[0] - .02, G, top[2] + 1.0), 180, nod=20 + 5 * math.sin(i * .25), lean=9, look=mix(-14, 14, ease(part(i, 556, 565))), armR=38, armL=38, outR=14, outL=14)
        u = part(i, 536, 573); s.snap(aim(lerp3((top[0] + .55, G + 1.75, 500.3), (top[0] + .2, G + 1.6, 500.6), u), top + v(.02, .24, .1), 42, .42))
    return s

@shot
def N():      # 574-660: everything goes in; the cake there is, and the cake there would be
    s = Shot("N", 574, 660, (KX, G, 503), fov=52); f = Fig(s); C = v(KX - .55, G, 503.2); m = [s.block("snow_block") for _ in range(3)]; h = s.block("hay_block"); it = [s.item(x) for x in ("sugar", "sugar", "egg")]; c = cakebox(s); l = Label(s, "1.75 m")
    for i in s.pictures():
        g = i - 574
        for k, x in enumerate(m + [h] + it):
            u = part(i, 577 + k * 1.2, 592 + k * .6); a = k * .9 + g * .16 + 3 * u * u; r = 1.7 * (1 - slow(u)) ; z = [.62, .62, .62, .5, .5, .5, .45][k] * (1 - .75 * u) * min(1, (g + 1) / 4)
            x.put(C + v(math.cos(a) * r, 1.5 + .5 * math.sin(k * 2) - .9 * u, math.sin(a) * r * .75), yawq(g * 7 + k * 50) if k < 4 else yawq(0), (z, z * .34 * 1.3, z) if k == 3 else z) if u < 1 else x.hide()
        z = pop(part(i, 590, 599)) * mix(1, CAKE, pop(part(i, 636, 650))) if i >= 590 else 0
        if i == 591: s.do.append(f"particle poof {C[0]} {G+.4} {C[2]} .4 .2 .4 .05 9 force")
        if i == 638: s.do.append(f"particle cloud {C[0]} {G+.1} {C[2]} .9 .05 .9 .05 8 force")
        c.put(C + v(0, .25 * z, 0), I4, z) if z > 0 else c.hide()
        k = ease(part(i, 637, 646)); w = ease(part(i, 604, 612)) * (1 - k)
        f.set(C + v(1.0 + .62 * k, .22 * bump(i, 637, 647), .15), 100, nod=mix(22, 6, k) if i > 592 else -4, armR=20 + 40 * w + 75 * k * (1 - .5 * part(i, 650, 660)), armL=20 + 40 * w + 75 * k * (1 - .5 * part(i, 650, 660)), outR=30 * k, outL=30 * k, lean=10 * w - 8 * k, legR=18 * bump(i, 637, 647))
        l.set(C + v(-.875, 1.2, -.88), C + v(.875, 1.2, -.88), part(i, 648, 654), 1.25, (0, .09, 0))
        if i < 596: u = part(i, 574, 596); cam, at, fo = lerp3((KX - 2.9, G + 2.3, 499.1), (KX - 2.5, G + 2.1, 499.3), u), C + v(.35, 1.1, 0), 58
        else: u = part(i, 596, 660); cam, at, fo = lerp3((KX - 2.1, G + 1.9, 499.2), (KX - 1.7, G + 1.55, 499.25), ease(u)) + shake(i, 638, 9, .05), C + v(mix(.45, .36, k), mix(.55, .85, k), 0), 56
        s.snap(aim(cam, at, fo, .41), fo)
    return s

LK = v(3978.5, G, 474.5); W0 = G - .115                             # the water's top is 1/9 below the block
@shot
def P():      # 661-768: a boat, and five whole blocks of wood
    s = Shot("P", 661, 776, (3978, G, 472), fov=50); f = Fig(s, shadow=False); b = Boat(s); bl = [s.block("oak_planks") for _ in range(5)]; J_ = v(3978.0, G + .5, 476.0); land = [684, 690, 697, 703, 709]
    for i in s.pictures():
        t = i * .12; go = part(i, 661, 683)
        if i < 684:
            p = v(mix(3969.5, 3972.4, go), W0 - .06 + .03 * math.sin(t * 2), 467.5); b.set(p, 180, 1, 1.5 * math.sin(t * 2), 2 * math.sin(t * 1.7), i * .32)
            f.set(b.at((3, 3, 0)), -90, q=mul(b.q, yawq(-90)), sit=1, armR=60 + 22 * math.sin(i * .32), armL=60 + 22 * math.sin(i * .32), outR=14, outL=14)
            f.set(b.at((-2, 3, 0)) , -90, sit=1, armR=58 + 22 * math.sin(i * .32), armL=58 + 22 * math.sin(i * .32), outR=14, outL=14, floor=G - 9)
            [x.hide() for x in bl]; cam, at, fo = lerp3((3969.6, G + 1.7, 462.6), (3972.2, G + 1.5, 462.4), go), p + v(0, .55, 0), 46
        else:
            bp = v(3975.0, W0 - .06 + .03 * math.sin(t * 2), 473.6); b.set(bp, 90, 1, 1.5 * math.sin(t * 2), 2 * math.sin(t * 1.7), 1.2)
            for k, x in enumerate(bl):
                h = drop(i, land[k], 4.5, 8); u = part(i, 744 - 0 + (4 - k) * 3, 757 + (4 - k) * 3)
                if h is None or u >= 1: x.hide()
                else: q0 = J_ + v(.04 * math.sin(k * 2.2), .5 + k + h, 0); x.put(mix(q0, bp + v(0, .4, 0), ease(u)) + v(0, 1.4 * math.sin(3.14 * u), 0), Q((1, .4, 0), 240 * u), 1 - .8 * slow(u))
            for q_ in land:
                if i == q_: s.do.append(f"particle cloud {J_[0]} {J_[1]+land.index(q_)+.1} {J_[2]} .4 .03 .4 .02 3 force")
            top = sum(1 for q_ in land if i >= q_); lk = ease(part(i, 744, 752))
            f.set((3980.0, G + .5, 476.3), mix(98, 85, lk), nod=mix(-6 - 5.5 * top, 14, lk), armR=18 + 60 * bump(i, 709, 724), armL=18 + 60 * bump(i, 709, 724), outR=20 * bump(i, 709, 724), outL=20 * bump(i, 709, 724), lean=-1.4 * top * (1 - lk), side=0)
            if i < 737: u = part(i, 684, 737); cam, at, fo = lerp3((3976.2, G + 1.6, 468.4), (3975.6, G + 1.7, 467.4), u) + shake(i, 684, 5, .03) + shake(i, 709, 6, .04), lerp3((3978.8, G + 1.7, 476), (3978.7, G + 2.7, 476), ease(part(i, 684, 712))), 58
            else: u = part(i, 737, 776); cam, at, fo = lerp3((3972.2, G + 2.6, 468.6), (3972.0, G + 2.2, 468.2), u), (3976.8, G + .9, 474.6), 54
        s.snap(aim(cam, at, fo, .40 if i < 737 else .35), fo)
    return s

@shot
def R_():     # 777-849: just a tiny bit bigger
    s = Shot("R_", 777, 849, (3974, G, 468), fov=52); f = Fig(s, shadow=False); b = Boat(s); o = Boat(s); l, l2 = Label(s, f"{2*BOAT:.2f} m"), Label(s, "2 m"); A_, O_ = v(3974.5, 0, 471.4), v(3972.6, 0, 469.6)
    for i in s.pictures():
        t = i * .12; g = pop(part(i, 781, 796)); z = mix(1, BOAT, g); side = i >= 815
        p = v(3975.4 if side else A_[0], W0 - .06 * z + .03 * math.sin(t * 2), 469.6 if side else A_[2]); b.set(p, 90 if side else 0, z, 1.2 * math.sin(t * 2) + 5 * bump(i, 781, 800), 1.6 * math.sin(t * 1.7), 1.2)
        fl_ = b.at((2, 3, 0)); hop = .5 * bump(i, 783, 797); f.set(fl_ + v(0, hop, 0), mix(180, 150, ease(part(i, 797, 806))), nod=18 - 10 * part(i, 797, 806), armR=20 + 110 * hop, armL=20 + 110 * hop, outR=20 + 70 * hop, outL=20 + 70 * hop, floor=G - 9)
        if i in (783, 790): s.do.append(f"particle splash {p[0]} {G} {p[2]} 2 .1 1.2 .1 90 force")
        op = v(O_[0], W0 - .06 + .03 * math.sin(t * 2 + 1), O_[2]); o.set(op, 90, 1. if side else 0, 1.2 * math.sin(t * 2 + 1), 1.6 * math.sin(t * 1.7 + 1), 1.2)
        k1, k2 = part(i, 831, 837), part(i, 820, 826)
        X1, X2 = p[0] - 1.75, op[0] + 1.0; l.set(v(X1, G + 1.3, p[2] - BOAT), v(X1, G + 1.3, p[2] + BOAT), k1, 1.9, (0, .3, 2.2), .06, .35, (1, 0, 0)); l2.set(v(op[0], G + .75, op[2] - 1), v(op[0], G + .75, op[2] + 1), k2, 1.6, (0, .3, 1.2), .05, .28, (1, 0, 0))
        if not side: u = part(i, 777, 814); cam, at, fo = lerp3((3971.6, G + 2.2, 464.7), (3971.0, G + 2.3, 463.6), u), v(3974.5, G + .75, 471.2), 52
        else: u = part(i, 815, 849); cam, at, fo = lerp3((3974.0, G + 7.6, 464.0), (3974.6, G + 7.2, 464.2), u), v(3974.55, G + .3, 469.7), 54
        s.snap(aim(cam, at, fo, .40), fo)
    return s

SK = [("oak_slab", "cyan_concrete", "cyan_concrete", "blue_concrete"), ("sandstone_slab", "red_concrete", "red_concrete", "brown_concrete"), ("birch_slab", "lime_concrete", "lime_concrete", "gray_concrete"), ("cobblestone_slab", "orange_concrete", "orange_concrete", "black_concrete"),
      ("spruce_slab", "yellow_concrete", "yellow_concrete", "blue_concrete"), ("brick_slab", "white_concrete", "white_concrete", "cyan_concrete"), ("cherry_slab", "purple_concrete", "purple_concrete", "gray_concrete")]
@shot
def T_():     # 850-939: slightly more people
    s = Shot("T_", 850, 939, (3974, G, 470), fov=52); ps = [Fig(s, shadow=False)] + [Fig(s, dict(zip(("head", "body", "arm", "leg"), k)), shadow=False) for k in SK]; b = Boat(s)
    pg = s.item("egg"); seats = [(9.5 - 6.4 * (k // 2), 6.5, 3.9 * (1 if k % 2 else -1)) for k in range(8)]; come = [0, 858, 864, 870, 876, 882, 888, 894]
    for i in s.pictures():
        t = i * .12; go = part(i, 897, 939); n = sum(i >= c for c in come); dip = sum(.05 * bump(i, c + 6, c + 14) for c in come)
        p = v(mix(3973.6, 3976.4, go) if i >= 897 else 3974.2, W0 - .12 - .012 * n - dip + .03 * math.sin(t * 2), 469.5); b.set(p, 0, BOAT, 1.3 * math.sin(t * 2), 1.8 * math.sin(t * 1.7), i * .3 if i >= 897 else 1.2)
        for k, x in enumerate(ps):
            u = 1. if k == 0 else part(i, come[k], come[k] + 8)
            if u <= 0: x.set(); continue
            c = b.at(seats[k]); wv = ease(part(i, 903 + k, 910 + k)); r = 30 * math.sin(i * .5 + k * 1.3)
            x.set(c + v(0, 3.2 * (1 - u) ** 2, 0), -90, sit=ease(u * 1.6), armR=mix(30, 165, wv if k % 2 == 0 else wv * .8), outR=(12 + r * .8) * wv, armL=mix(30, 150, wv * (k % 3 == 0)), outL=10 - r * .5 * wv * (k % 3 == 0), look=mix(0, 45, wv), nod=8 * bump(i, come[k] + 6, come[k] + 14), floor=G - 9)
            if k and i == come[k] + 7: s.do.append(f"particle splash {p[0]} {G} {p[2]} 2 .1 1.1 .1 30 force")
        if i < 897: u = part(i, 850, 897); cam, at, fo = lerp3((3971.4, G + 3.9, 464.3), (3972.3, G + 3.5, 464.6), u), v(3974.3, G + .8, 469.5), 50
        else: cam, at, fo = lerp3((3978.6, G + 2.9, 464.0), (3979.3, G + 2.5, 464.9), go), p + v(.2, 1.0, 0), 48
        s.snap(aim(cam, at, fo, .41), fo)
    return s

SM = v(4009.5, G, 512.5)
@shot
def U():      # 940-990: anyways, now for some tools
    s = Shot("U", 940, 990, tuple(SM), fov=46, build=mow(4002, 505, 4013, 515)); f = Fig(s); a, h = s.item("stone_axe"), s.item("shield")
    for i in s.pictures():
        r = ease(part(i, 962, 969)); sp = part(i, 966, 984); tw = 360 * ease(sp); way = 1.6 * part(i, 940, 954)
        f.walk(SM + v(1.5 * (1 - part(i, 940, 954)), 0, 0) + v(-.0, 0, 0), mix(90, 160, ease(part(i, 951, 960))), way, 1 - ease(part(i, 950, 955)) + .01, armR=mix(20, 95, r), armL=mix(35, 70, r), outR=4, outL=mix(0, 14, r), nod=mix(0, 8, r), look=-14 * r)
        hp, hq = f.hands["R"]; D = rot(hq, (0, -.2, 1)); tool(a, hp, D, rot(Q(D, tw), rot(hq, (1, 0, 0))), .8)
        hp, hq = f.hands["L"]; h.put(hp + rot(f.base, (.10, -.02, .16)), mul(f.base, yawq(168)), .94)
        u = part(i, 940, 990); s.snap(aim(lerp3((4006.4, G + 1.9, 507.6), (4007.2, G + 1.6, 508.6), ease(u)), SM + v(-.05, 1.15, 0), 40, .39))
    return s

FD = v(4000.5, G, 486.5)
def dust(p, r=1., n=40): return f"particle poof {p[0]:.2f} {p[1]:.2f} {p[2]:.2f} {r} .1 {r} .06 {n // 3} force"
def shieldat(h, foot, yaw=0, lean=0, size=SHIELD, up=0.): q = mul(yawq(yaw), Q((1, 0, 0), lean)); return h.put(np.array(foot) + rot(q, (0, size * 11 / 16, 0)) + v(0, up, 0), q, size)
@shot
def V():      # 991-1084: six blocks of wood and an iron ingot for a shield
    s = Shot("V", 991, 1084, tuple(FD), fov=54, build=[f"fill 3990 {G} 472 4011 {G+1} 492 air"]); f = Fig(s); bl = [s.block("oak_planks") for _ in range(6)]; ir = s.block("iron_block"); ig = s.item("iron_ingot"); h = s.item("shield"); l = Label(s, f"{22/16*SHIELD:.1f} m"); B = FD + v(-.6, 0, 0); land = [1000, 1005, 1010, 1015, 1020, 1025]
    for i in s.pictures():
        m = ease(part(i, 1062, 1071))
        for k, x in enumerate(bl):
            d = drop(i, land[k], 5, 8); p = B + v((k % 2 - .5) * 1.02, .5 + k // 2, 0)
            if d is None or m >= 1: x.hide()
            else: x.put(mix(p + v(0, d, 0), B + v(0, 2.2, .3), m), yawq(200 * m), 1 - .7 * m)
        d = drop(i, 1052, 3, 9); ir.hide() if d is None or m >= 1 else ir.put(mix(B + v(0, 3.24 + d, 0), B + v(0, 2.2, .3), m), yawq(20 + 200 * m), (1 / 9) ** (1 / 3) * (1 - .6 * m)); u = part(i, 1036, 1044); ig.put(B + v(0, 4.1 + .1 * math.sin(i * .2), 0), yawq(0 + 9 * (i - 1036)), 1.1 * pop(u)) if 0 < u and i < 1045 else ig.hide()
        g = i - 1071; z = SHIELD * pop(part(i, 1069, 1077)); up = max(0, .7 * (1 - part(i, 1072, 1078) ** 2)); shieldat(h, B + v(0, 0, .3), 0, 0, z, up) if i >= 1069 else h.hide()
        if i in land: s.do.append(f"particle cloud {B[0]} {G+.1+land.index(i)//2} {B[2]} .6 .03 .4 .02 3 force")
        if i == 1078: s.do.append(dust(B + v(0, .1, 0), 1.4, 60))
        n = sum(i >= q for q in land); k = ease(part(i, 1069, 1077)); f.set(B + v(1.95 + .5 * k, .3 * bump(i, 1070, 1080), -.3), mix(95, 85, k), nod=mix(-4 * (n + 1) // 2, -40, k), lean=-9 * k, armR=20 + 70 * bump(i, 1070, 1084), armL=20 + 70 * bump(i, 1070, 1084), outR=30 * k, outL=30 * k)
        l.set(B + v(1.78, .02, .1), B + v(1.78, 22 / 16 * SHIELD, .1), part(i, 1076, 1081), 2.4, (0, .02 + 11 / 16 * SHIELD, 0), .06, .35, (1, 0, 0))
        if i < 1061: u = part(i, 991, 1061); cam, at, fo = lerp3((FD[0] - 3.2, G + 1.7, 479.6), (FD[0] - 2.5, G + 2.0, 479.8), u), lerp3(B + v(.7, 1.2, 0), B + v(.6, 2.0, 0), ease(part(i, 1010, 1050))), 54
        else: u = ease(part(i, 1061, 1076)); cam, at, fo = lerp3((FD[0] - 2.0, G + 1.4, 479.6), (FD[0] - 2.4, G + 1.0, 477.7), u) + v(0, 0, -.01) * (i - 1061) + shake(i, 1078, 7, .12), B + v(.6, 2.95, 0), 60
        s.snap(aim(cam, at, fo, .40), fo)
    return s

def giantaxe(a, foot, lean, yaw=0, size=AXE, deep=0.):
    """The axe standing on the end of its handle at foot, tipped by lean degrees (sideways, + to the west), its flat side north."""
    D = rot(yawq(yaw), (math.sin(math.radians(-lean)), math.cos(math.radians(lean)), 0)); return tool(a, np.array(foot) - D * deep, D, rot(yawq(yaw), (0, 0, -1)), size, (-.36, -.43))
@shot
def Y():      # 1085-1178: three stone blocks and two sticks for a stone axe
    s = Shot("Y", 1085, 1178, tuple(FD), fov=54, build=[f"fill 3990 {G} 472 4011 {G+1} 492 air"]); f = Fig(s); bl = [s.block("cobblestone") for _ in range(3)]; st = [s.item("stick") for _ in range(2)]; a = s.item("stone_axe"); l = Label(s, f"{15.6/16*AXE:.1f} m"); B = FD + v(-.6, 0, 0); land = [1094, 1103, 1113]
    for i in s.pictures():
        m = ease(part(i, 1147, 1156))
        for k, x in enumerate(bl):
            d = drop(i, land[k], 5, 8); p = B + v((-.51, .51, 0)[k], (.5, .5, 1.5)[k], 0); x.hide() if d is None or m >= 1 else x.put(mix(p + v(0, d, 0), B + v(0, 2.4, .3), m), yawq((0, 0, 12)[k] + 200 * m), 1 - .7 * m)
        for k, x in enumerate(st):
            u = part(i, 1122 + 11 * k, 1130 + 11 * k)
            if u <= 0 or m >= 1: x.hide(); continue
            t = i - 1130 - 11 * k; wob = 9 * math.sin(t * .9) * max(0, 1 - t / 14) if t > 0 else 0; ft = B + v(-1.25 + 2.45 * k, 0, .9); D = v(.16 - .32 * k + math.sin(math.radians(wob)), 1, 0)
            tool(x, mix(ft + v(0, 6 * (1 - u) ** 1.5, 0), B + v(0, 1, .3), m), D, (0, 0, -1), STICK * (1 - .7 * m), (-.36, -.40))
            if i == 1130 + 11 * k: s.do.append(f"particle block{{block_state:\"minecraft:dirt\"}} {ft[0]} {G+.2} {ft[2]} .3 .1 .3 .1 30 force")
        if i in land: s.do.append(f"particle cloud {B[0]} {G+.1+land.index(i)//2} {B[2]} .6 .03 .4 .02 3 force")
        g = part(i, 1154, 1165); fall = part(i, 1160, 1166)
        if i >= 1154: t = i - 1166; giantaxe(a, B + v(-.4, 1.6 * (1 - fall ** 2), .3), 7 + 4 * math.sin(t * .8) * max(0, 1 - t / 14) * (t > 0) - 300 * (1 - quick(g)), size=AXE * pop(part(i, 1154, 1163)), deep=.35 * fall)
        else: a.hide()
        if i == 1166: s.do += [dust(B + v(-.4, .1, .3), 1.2, 50), f"particle block{{block_state:\"minecraft:grass_block\"}} {B[0]-.4} {G+.2} {B[2]+.3} .6 .2 .6 .2 60 force"]
        k = ease(part(i, 1156, 1166)); n = sum(i >= q for q in land); f.set(B + v(1.95 + .3 * k, .3 * bump(i, 1166, 1175), -.3), 95, nod=mix(-5 * n + 5, -42, k), lean=-9 * k, armR=20 + 60 * bump(i, 1166, 1178), armL=20 + 60 * bump(i, 1166, 1178), outR=30 * k, outL=30 * k)
        L = 15.6 / 16 * AXE; l.set(B + v(1.55, .02, .1), B + v(1.55, L - .35, .1), part(i, 1167, 1172), 2.4, (0, L / 2, 0), .06, .35, (1, 0, 0))
        if i < 1147: u = part(i, 1085, 1147); cam, at, fo = lerp3((FD[0] + 3.0, G + 1.7, 479.6), (FD[0] + 2.4, G + 1.9, 478.6), u), lerp3(B + v(.6, 1.2, 0), B + v(.5, 2.0, 0), ease(part(i, 1115, 1135))), 56
        else: u = ease(part(i, 1147, 1160)); cam, at, fo = lerp3((FD[0] + 1.9, G + 1.4, 479.4), (FD[0] + 2.2, G + 1.0, 477.2), u) + v(0, 0, -.01) * (i - 1147) + shake(i, 1166, 8, .13), B + v(.4, 3.1, 0), 60
        s.snap(aim(cam, at, fo, .40), fo)
    return s

@shot
def Z_():     # 1179-1250: I think you can see where this is going
    s = Shot("Z_", 1179, 1250, tuple(FD), fov=58, build=[f"fill 3990 {G} 472 4011 {G+1} 492 air"], time_=9500); f = Fig(s); a, h = s.item("stone_axe"), s.item("shield"); P0 = FD + v(0, 0, -3.2)
    for i in s.pictures():
        giantaxe(a, FD + v(2.3, 0, 1.2), -4, deep=.35); shieldat(h, FD + v(-1.9, 0, 1.5), 8, -5)
        w = part(i, 1179, 1207); tn = ease(part(i, 1228, 1236)); nd = bump(i, 1239, 1249)
        if i < 1214: f.walk(P0 + v(0, 0, 1.7 * w), 0, 1.7 * w, (1 - ease(part(i, 1200, 1208))) + .01, nod=-34 * ease(part(i, 1186, 1204))); u = part(i, 1179, 1213); cam, at, fo, sy = lerp3((FD[0] + .9, G + .55, 479.0), (FD[0] + .5, G + .7, 480.0), u), FD + v(.1, mix(2.0, 3.1, ease(u)), 0), 66, .44
        else: f.set(P0 + v(0, 0, 1.7), mix(0, 172, tn), look=mix(0, 0, tn), nod=mix(-34, 2, tn) + 16 * nd, armR=mix(8, 58, ease(part(i, 1236, 1243))), armL=mix(8, 58, ease(part(i, 1236, 1243))), outR=28 * ease(part(i, 1236, 1243)), outL=28 * ease(part(i, 1236, 1243))); u = part(i, 1214, 1250); cam, at, fo, sy = lerp3((FD[0] - .9, G + 1.35, 480.3), (FD[0] - .5, G + 1.5, 481.4), ease(u)), FD + v(.05, 1.45, -1.5), 50, .42
        s.snap(aim(cam, at, fo, sy), fo)
    return s

HF = v(3989.3, G, 507.5)                                            # the end: beside the small house at 3978-3985
def house(): return [f"fill 3977 {G} 503 3986 {G+9} 512 air"] + ready_house("small_house_2", 3985, 507, "east")
@shot
def END():    # 1251-1353: the largest set of tools ever
    wedge = [f"fill {a} {G+b} 505 {a} {G+c} 509 air" for a, b, c in ((3985, 3, 9), (3984, 3, 9), (3983, 3, 9), (3982, 2, 9), (3981, 2, 9), (3980, 2, 9))]
    s = Shot("END", 1251, 1353, tuple(HF), fov=58, build=house() + mow(3978, 490, 4000, 514), undo=house(), time_=9500); f = Fig(s); a, h = s.item("stone_axe"), s.item("shield")
    b = Burst(s, ["oak_planks", "oak_stairs", "cobblestone", "oak_log", "glass", "oak_planks"], 60, HF + v(-6.3, 3.6, 0), .36, .5, (.25, .7), 7, G, 1.2); hit = 1336
    for i in s.pictures():
        c = ease(part(i, 1243, 1271)); up = ease(part(i, 1274, 1290)); wob = 2.2 * math.sin(i * .35) * part(i, 1288, 1300); tip = slow(part(i, 1316, hit)) if i < hit else 1; more = quick(part(i, hit, hit + 10)); lean = wob * (1 - tip) + 47 * tip + 27 * more
        k = tip; air = part(i, hit, hit + 14); sag = 6 * math.sin(i * 1.3) * part(i, 1288, 1300) * (1 - tip)
        F = HF + v(-.2 * tip - .7 * more, .5 * math.sin(3.14 * air) + .55 * air, 0)
        f.set(F, 180, armL=mix(mix(75, 95, c), 135, up), armR=mix(80, 95, up), outL=mix(35, 6, c), outR=mix(35, 24, c), lean=mix(-6, 0, c), side=12 * tip + 55 * more + sag * .4, legR=6 + 40 * math.sin(i) * air, legL=-6 - 40 * math.sin(i) * air, nod=-14 * up + 10 * k, floor=G + .02)
        hp, _ = f.hands["L"]; spin = 540 * (1 - c); e = mix(hp + v(-7.5, 4.2, 1.5), hp + v(0, 0, .42), c); D = rot(Q((0, 0, 1), lean + spin), (0, 1, 0)); tool(a, e, D, (0, 0, -1), AXE, (-.30, -.37))
        hl, _ = f.hands["R"]; sc = hl + v(1.75 + .4 * tip, 0, .25); sc[1] = G + 2.95 + .5 * up * (1 - tip) + .1 * sag / 6 - .3 * more; e = mix(hl + v(8.0, 3.5, 1.5), sc, c); h.put(e, Q((0, 0, 1), -420 * (1 - c) - wob * .5 - 16 * tip - 40 * more), SHIELD)
        if i == 1271: s.do += [f"particle crit {hp[0]} {hp[1]+.5} {hp[2]-.3} .5 .5 .3 .4 40 force", dust(HF + v(0, .1, 0), .9, 36)]
        n = i - hit; b.set(n)
        if i == hit: s.do += wedge + [f"particle explosion_emitter {HF[0]-6.5} {G+3.5} {HF[2]} .8 .5 .8 0 2 force", f"particle block{{block_state:\"minecraft:oak_planks\"}} {HF[0]-6} {G+3.5} {HF[2]} 1.5 1 1.5 .3 250 force", dust(HF + v(-5.5, .3, 0), 1.8, 90)]
        if i < 1285: u = part(i, 1251, 1285); cam, at, fo, sy = lerp3((HF[0] - 1.6, G + 1.2, 499.4), (HF[0] - .9, G + 1.0, 500.4), u) + shake(i, 1271, 8, .09), HF + v(.5, 2.5, 0), 62, .42
        elif i < 1318: u = part(i, 1285, 1318); cam, at, fo, sy = lerp3((HF[0] + .9, G + .7, 499.4), (HF[0] + 1.2, G + .8, 496.0), quick(u)), HF + v(.85, 3.5, 0), 66, .42
        else: u = part(i, 1318, 1353); cam, at, fo, sy = lerp3((HF[0] - 2.4, G + 2.0, 494.6), (HF[0] - 2.6, G + 2.4, 493.6), u) + shake(i, hit, 16, .28), HF + v(-1.7, 3.0, 0), 66, .43; cam = near(cam, at, .92)
        s.snap(aim(cam, at, fo, sy), fo)
    return s

if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    a = sys.argv[1:]; draft = "draft" in a; a = [x for x in a if x not in ("draft", "dry")] or list(S)
    made = {k: S[k]() for k in a}                                    # worked out first, so a slip shows before anything is sent
    print("sizes: button %.2f, cake %.2f, boat %.2f, axe %.2f, shield %.2f, stick %.2f" % (BIGB, CAKE, BOAT, AXE, SHIELD, STICK), {k: (x.first, x.last, len(x.things)) for k, x in made.items()}, flush=True)
    if "dry" not in sys.argv:
        with ThreadPoolExecutor(len(made)) as ex:
            for k, x in made.items(): ex.submit(x.film, 9 if draft else 0); time.sleep(.4)
