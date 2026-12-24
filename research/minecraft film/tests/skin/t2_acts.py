"""The proofs, a clip each: python t2_acts.py walk do boat face size arms lie beside"""
import sys; sys.path.insert(0, "research/minecraft film/tests/skin")
from figure import *
import math

step_turn = turn
def turn(a, b, i, i0, n=12): return a + (b - a) * smooth((i - i0) / n)

def t_walk():
    """Walks west past the wall, stops, turns to us, nods, blinks."""
    a = Fig("skin_a", (X + 7, G, .5), 90, hold="iron_pickaxe"); way = walk((X + 7, .5), (X - 6, .5), 98); pics = []
    for i in range(156):
        x, y, z, yaw = way[min(i, 97)]
        yaw = turn(90, 168, i, 98, 14); pitch = 22 * math.sin(math.pi * 2 * smooth((i - 116) / 26)) ** 2 if 116 <= i < 142 else 0
        c = a.at(x, y, z, yaw, pitch)
        if i in (112, 146): c += a.face("blink")
        if i in (116, 150): c += a.face("normal")
        pics.append({"cmd": c, "cam": cam((x - 1.8, G + 1.7, -4.0), (x - .1, G + .85, .5)), "fov": 34})
    shoot("t2_walk", a.summon(), pics, [1, 8, 15, 22, 60, 108, 122, 130, 156])

def t_do():
    """Mines a block (swings a pickaxe four times), crouches, gets up, looks round with wide eyes, holds a diamond."""
    a = Fig("skin_a", (X + .5, G, .5), 90, 12, hold="iron_pickaxe"); pics = []
    for i in range(150):
        c = []
        if i in (4, 16, 28, 40): c += a.swing(9)
        if i == 46: c += [f"particle block{{block_state:\"minecraft:diamond_ore\"}} {X-1} {G+.6} .5 0.2 0.25 0.2 0 40 force", f"setblock {X-1} {G} 0 air"] + a.face("wide")
        if i == 62: c += a.pose("crouching") + a.face("normal")
        if i == 86: c += a.pose("standing") + a.hold("diamond")
        if i == 88: c += a.swing(12)
        yaw = turn(turn(90, 100, i, 60), 160, i, 88) if i >= 60 else 90
        c += a.at(X + .5, G, .5, yaw, turn(turn(12, 30, i, 48), 0, i, 86) if i >= 48 else 25)
        pics.append({"cmd": c, "cam": cam((X - 1.6, G + 1.9, -4.2), (X, G + .85, .5)), "fov": 42})
    shoot("t3_do", a.summon() + [f"setblock {X-1} {G} 0 diamond_ore"], pics, [1, 6, 8, 11, 48, 60, 75, 92, 130])

def t_boat():
    """Sits in a boat that is moved across the water."""
    a = Fig("skin_a", (X + 3, G + 1, -2), 90); pics = []; B = "@e[tag=skin_boat,limit=1]"
    build = [f"fill {X-14} {G-2} -14 {X+14} {G-1} 4 water", f"summon oak_boat {X+3}.000 {G-.4:.3f} -2.000 {{Tags:[\"skin_boat\"],Rotation:[90f,0f],NoGravity:1b,Invulnerable:1b}}"] + a.summon() + a.ride("skin_boat")
    for i in range(120):
        x = X + 3 - 6 * smooth(i / 119); yaw = 90 + 25 * math.sin(i / 119 * math.pi)
        c = [f"tp {B} {x:.4f} {G-.45+.03*math.sin(i/9):.4f} -2 {yaw:.2f} 0", f"rotate {a.me} {yaw + 50 * smooth((i-50)/14):.2f} 5"]
        pics.append({"cmd": c, "cam": cam((x - 2.0, G + 1.7, -5.6), (x - .1, G + .3, -2)), "fov": 40})
    shoot("t4_boat", build, pics)

def t_face():
    """The face, 1.6 blocks away: blink, wide eyes, angry, nod; then the same face from 6 blocks."""
    a = Fig("skin_a", (X + .5, G, .5), 180); pics = []; plan = {20: "blink", 24: "normal", 50: "wide", 74: "blink", 78: "angry", 104: "normal"}
    for i in range(150):
        c = a.face(plan[i]) if i in plan else []
        yaw = 180 + 22 * math.sin(max(0, i - 6) / 20); pitch = 14 * math.sin(max(0, i - 6) / 13)
        c += a.at(X + .5, G, .5, yaw, pitch)
        eye = (X - .3, G + 1.75, -1.7) if i < 120 else (X - .7, G + 1.8, -5.4)
        pics.append({"cmd": c, "cam": cam(eye, (X + .5, G + (1.5 if i < 120 else 1.0), .5)), "fov": 40 if i < 120 else 45})
    shoot("t5_face", a.summon(), pics, [1, 22, 40, 60, 90, 118, 122, 140, 150])

def t_size():
    """Sizes .5, 1, 2, 2, left to right in the end from the right side: the first big one walks 0.144 a picture, the second 0.288;
    then they turn to us and the one of size 1 grows to 3."""
    K = (.5, 1, 2, 2); step = (.072, .144, .144, .288); ends = (X + 3.6, X + 1.6, X - .9, X - 3.6); zs = (-3, -1.5, 1, 4)
    F = [Fig(f"skin_{n}", (e + st * 48, G, z), 90, scale=k) for n, e, st, z, k in zip("abcd", ends, step, zs, K)]; pics = []
    for i in range(130):
        c = []
        for f, e, st in zip(F, ends, step): c += f.at(e + st * max(0, 48 - i), G, f.pos[2], turn(90, 170, i, 52, 14), 0)
        if i >= 80: c += F[1].scale(1 + 2 * smooth((i - 80) / 35))
        pics.append({"cmd": c, "cam": cam((X, G + 2.6, -18), (X, G + 1.9, 0)), "fov": 46})
    shoot("t6_size", sum([f.summon() for f in F], []), pics, [1, 12, 20, 28, 40, 75, 95, 105, 130], wall=None)

def t_arms():
    """Arms out in front (carrying a block that is a display), then lying, swimming; and the mixed way: the box figure for one fall."""
    a = Fig("skin_a", (X + 5, G, .5), 90); a_s = a.summon() + a.arms_out(); way = walk((X + 5, .5), (X - 2, .5), 56); pics = []
    s = .7; blk = (f"summon block_display {X+5}.000 {G}.000 0.500 {{Tags:[\"skin_blk\"],block_state:{{id:\"minecraft:oak_planks\"}},transformation:{{translation:[{-s/2}f,0f,{-s/2}f],"
                   f"scale:[{s}f,{s}f,{s}f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}}}")
    for i in range(132):
        x, y, z, yaw = way[min(i, 55)]; yaw = turn(90, 150, i, 58)
        c = a.at(x, y, z, yaw, 0); r = math.radians(yaw); fx, fz = -math.sin(r), math.cos(r)
        if i < 80: c += [f"tp @e[tag=skin_blk,limit=1] {x + fx * .85:.4f} {G + 1.0:.4f} {z + fz * .85:.4f} {yaw:.2f} 0"]
        if i == 80: c += ["kill @e[tag=skin_blk]"] + a.hold("air")
        if i == 92: c += a.pose("swimming") + a.face("wide")
        if i == 112: c += a.pose("sleeping") + a.face("blink")
        pics.append({"cmd": c, "cam": cam((x - 2.2, G + 2.0, -4.6), (x - .1, G + .8, .5)), "fov": 48})
    shoot("t7_arms", a_s + [blk], pics, [1, 12, 30, 56, 78, 90, 100, 110, 125])

def t_turn():
    """Turning 80 degrees: right in the picture on the spot, left with small steps."""
    a, b = Fig("skin_a", (X + 1.2, G, .8), 90), Fig("skin_b", (X - .8, G, .5), 90); steps = step_turn(a, 170); a.pos, a.yaw = (X + 1.2, G, .8), 90; build = a.summon() + b.summon(); pics = []
    for i in range(70):
        c = steps[i - 10] if 10 <= i < 24 else []
        pics.append({"cmd": c + b.at(X - .8, G, .5, turn(90, 170, i, 9, 14), 0), "cam": cam((X, G + 1.7, -5.6), (X + .1, G + .9, .4)), "fov": 42})
    shoot("t10_turn", build, pics, [1, 14, 18, 22, 26, 40, 70])

def boxes(tag):
    sys.path.insert(0, "research/minecraft film/remake/camera")
    import kit
    kit.TAG = tag; return kit, kit.Scene((X, G, 0))

def t_beside():
    """The new figure beside the old one of boxes: standing, walking on the spot side by side, turning."""
    kit, sc = boxes("skin_box"); a = Fig("skin_a", (X + 4.6, G, .5), 90); got = []
    for i in range(132):
        go = min(i, 60); x = X + 4.6 - .144 * go; yaw = turn(90, 165, i, 64, 14)
        sw = kit.walk(i) if i < 60 else {}
        sc.man("m", (x + 1.7, G, .5), yaw=yaw, hp=15 * math.sin(max(0, i - 84) / 9), **sw)
        got.append(a.at(x, G, .5, yaw, 15 * math.sin(max(0, i - 84) / 9)) + (a.face("blink") if i in (80, 120) else a.face("normal") if i in (84, 124) else []) + sc.take())
    pics = [{"cmd": c, "cam": cam((X + 4.6 - .144 * min(i, 60) - 1.0, G + 1.7, -4.6), (X + 4.6 - .144 * min(i, 60) + .85, G + .95, .5)), "fov": 48} for i, c in enumerate(got)]
    shoot("t8_beside", a.summon() + list(sc.made.values()), pics, [1, 10, 20, 40, 70, 90, 95, 122, 132])

def t_mixed():
    """The mixed way: the mannequin swings his axe; on picture 40 the twin (same skin, any limb angle) takes his place, is thrown
    back, lies, sits up, throws up his arms."""
    a = Fig("skin_a", (X + 1.5, G, .5), 90, hold="iron_axe"); pics = []; o = (X + .5, G + 1, .5)
    b = Twin("skin_t", o, hold="iron_axe"); rest = dict(yaw=90, ra=18)
    lying = dict(tilt=-90, la=150, ra=120, lo=25, ro=35, ll=14, rl=-6, hp=-10); sit = dict(tilt=0, ll=88, rl=80, la=25, ra=30, lo=12, ro=12, hp=8); up = dict(sit, la=172, ra=165, lo=14, ro=14, hp=-16)
    mix = lambda p, q, t: {k: p.get(k, 0) + (q.get(k, 0) - p.get(k, 0)) * t for k in {**p, **q}}
    for i in range(140):
        c = []
        if i < 40:
            c = a.at(X + 1.5, G, .5, 90, 0)
            if i in (6, 20): c += a.swing(10)
            if i == 34: c += a.face("wide")
        else:
            if i == 40: c += a.at(X + 1.5, G - 30, .5) + b.summon((X + 1.5, G, .5), **rest) + b.face("wide")
            t = max(0, min(1, (i - 44) / 18)); x = X + 1.5 + 2.0 * t; h = 2.4 * t * (1 - t)
            if i < 72: p, y = mix(dict(ra=18), lying, smooth(t * 1.1)), G + h - .78 * smooth(t)
            elif i < 100: k = smooth((i - 76) / 14); p, y = mix(lying, sit, k), G - .78 + .20 * k
            else: p, y = mix(sit, up, smooth((i - 100) / 8)), G - .58
            if i == 90: c += b.face("blink")
            if i == 95: c += b.face("normal")
            if i > 40: c += b.at((x, y, .5), yaw=90 + (60 * smooth((i - 76) / 18)), **p)
        pics.append({"cmd": c, "cam": cam((X + 1.4, G + 1.8, -4.8), (X + 2.6, G + .95, .5)), "fov": 58})
    shoot("t9_mixed", a.summon(), pics, [1, 12, 40, 41, 44, 51, 56, 68, 88, 98, 125])

if __name__ == "__main__":
    for n in sys.argv[1:]: globals()["t_" + n]()
