# The objects, each a function that returns a description. This is what a worker asks for: a name and a few settings.
import math, random
from clay import rot, mv

def box(at, size, r=.02, **k): return {"p": "box", "at": at, "size": size, "round": r, **k}
def ball(at, r, **k): return {"p": "ball", "at": at, "r": r, **k}
def egg(at, r, **k): return {"p": "egg", "at": at, "r": r, **k}
def cyl(at, r, h, rd=.01, **k): return {"p": "cyl", "at": at, "r": r, "h": h, "round": rd, **k}
def cone(at, r1, r2, h, rd=0, **k): return {"p": "cone", "at": at, "r1": r1, "r2": r2, "h": h, "round": rd, **k}
def cap(a, b, r, r2=None, **k): return {"p": "cap", "a": a, "b": b, "r": r, "r2": r if r2 is None else r2, **k}
def ring(at, r, tube, **k): return {"p": "ring", "at": at, "r": r, "tube": tube, **k}
def one(forms, **k): return {"models": {"a": forms}, "place": [["a", [0, 0, 0], 0, 1]], **k}

# ---------- people ----------
def man():
    F = [egg([0, 1.585, .005], [.125, .148, .128]),                                   # head
         egg([0, 1.622, -.022], [.141, .128, .146], tone=.46), egg([.014, 1.585, .118], [.128, .094, .085], cut=True),        # hair, face left free
         egg([0, 1.585, .005], [.125, .148, .128]),
         ball([-.126, 1.575, 0], .028), ball([.126, 1.575, 0], .028), egg([0, 1.562, .126], [.018, .028, .020], k=.02),
         cap([0, 1.38, 0], [0, 1.48, .005], .058),
         box([0, 1.21, 0], [.45, .36, .235], .11), cap([-.17, 1.325, 0], [.17, 1.325, 0], .082, k=.07),
         box([0, 1.02, 0], [.35, .26, .205], .09, k=.08),
         box([0, .935, 0], [.352, .05, .209], .022, tone=.44),                        # belt
         box([0, .86, 0], [.345, .16, .205], .075, tone=.50),
         cap([-.092, .85, 0], [-.115, .50, .008], .092, .066, tone=.50, k=.035), cap([-.115, .50, .008], [-.128, .11, 0], .068, .052, tone=.50, k=.02),
         cap([.092, .85, 0], [.115, .50, .008], .092, .066, tone=.50, k=.035), cap([.115, .50, .008], [.128, .11, 0], .068, .052, tone=.50, k=.02),
         box([-.132, .045, .045], [.125, .085, .255], .042, tone=.36, rot=[-10, 0, 0]), box([.132, .045, .045], [.125, .085, .255], .042, tone=.36, rot=[10, 0, 0]),
         cap([-.245, 1.32, 0], [-.305, 1.06, -.012], .072, .050, k=.03), cap([-.305, 1.06, -.012], [-.322, .84, .022], .048, .036, k=.02),
         cap([.245, 1.32, 0], [.305, 1.06, -.012], .072, .050, k=.03), cap([.305, 1.06, -.012], [.322, .84, .022], .048, .036, k=.02),
         egg([-.327, .775, .03], [.038, .068, .045]), egg([.327, .775, .03], [.038, .068, .045]),
         cap([-.008, 1.372, .092], [-.062, 1.405, .07], .020, .012, tone=.72), cap([.008, 1.372, .092], [.062, 1.405, .07], .020, .012, tone=.72),       # collar
         box([0, 1.20, .119], [.014, .30, .008], .003, tone=.45), ball([0, 1.27, .122], .011, tone=.40), ball([0, 1.17, .122], .011, tone=.40), ball([0, 1.07, .112], .011, tone=.40)]
    return F

def woman():
    F = [egg([0, 1.545, .008], [.115, .138, .118]),
         egg([0, 1.572, -.028], [.158, .152, .142], tone=.45), cap([-.096, 1.54, -.035], [-.108, 1.42, -.028], .062, .048, tone=.45, k=.05), cap([.096, 1.54, -.035], [.108, 1.42, -.028], .062, .048, tone=.45, k=.05),
         egg([0, 1.505, .11], [.105, .128, .095], cut=True),
         egg([0, 1.535, .012], [.110, .132, .112]), egg([0, 1.522, .128], [.018, .028, .02], k=.018),
         cap([0, 1.34, 0], [0, 1.44, .005], .046),
         egg([0, 1.245, 0], [.175, .145, .112]), cap([-.13, 1.29, 0], [.13, 1.29, 0], .066, k=.07),
         cone([0, 1.09, 0], .112, .15, .22, .012, k=.07),
         cyl([0, .99, 0], .128, .05, .02, tone=.42),
         cone([0, .755, 0], .232, .108, .44, .022, tone=.55),                          # skirt
         cap([-.078, .60, 0], [-.084, .09, 0], .066, .036), cap([.078, .60, 0], [.084, .09, 0], .066, .036),
         box([-.086, .035, .035], [.092, .068, .205], .033, tone=.36, rot=[-9, 0, 0]), box([.086, .035, .035], [.092, .068, .205], .033, tone=.36, rot=[9, 0, 0]),
         cap([-.185, 1.29, 0], [-.265, 1.04, -.01], .054, .038), cap([-.265, 1.04, -.01], [-.288, .84, .03], .037, .028, k=.018),
         cap([.185, 1.29, 0], [.265, 1.04, -.01], .054, .038), cap([.265, 1.04, -.01], [.288, .84, .03], .037, .028, k=.018),
         egg([-.292, .785, .036], [.030, .058, .036]), egg([.292, .785, .036], [.030, .058, .036])]
    return F

def person():
    """the plain small figure for crowds and shapes: few forms, so hundreds draw fast"""
    return [ball([0, 1.56, 0], .15),
            box([0, 1.11, 0], [.46, .56, .26], .12),
            cap([-.27, 1.28, 0], [-.33, .82, .01], .07, .052), cap([.27, 1.28, 0], [.33, .82, .01], .07, .052),
            cap([-.11, .90, 0], [-.125, .08, 0], .098, .072, tone=.54), cap([.11, .90, 0], [.125, .08, 0], .098, .072, tone=.54)]

def person_w():
    """the plain small woman: a flared skirt and a bob"""
    return [ball([0, 1.52, 0], .14), egg([0, 1.55, -.04], [.175, .165, .14], tone=.47), egg([0, 1.50, .12], [.11, .12, .09], cut=True), ball([0, 1.52, 0], .132),
            cone([0, 1.17, 0], .11, .19, .34, .03), cone([0, .76, 0], .25, .11, .46, .025, tone=.56),
            cap([-.21, 1.28, 0], [-.31, .82, .02], .055, .038), cap([.21, 1.28, 0], [.31, .82, .02], .055, .038),
            cap([-.08, .60, 0], [-.09, .06, 0], .068, .044), cap([.08, .60, 0], [.09, .06, 0], .068, .044)]

def standing_man(): return one(man())
def standing_woman(): return one(woman())
def group_of_three(): return {"models": {"man": man(), "woman": woman()}, "place": [["woman", [-.66, 0, -.12], 12, 1], ["man", [0, 0, .14], 0, 1.02], ["man", [.68, 0, -.1], -14, .97]]}
def crowd(n=26, seed=4):
    rnd = random.Random(seed); P = []; spots = []
    while len(spots) < n:
        x, z = rnd.uniform(-2.3, 2.3), rnd.uniform(-1.35, 1.35)
        if (x / 2.4) ** 2 + (z / 1.45) ** 2 < 1 and all((x - a) ** 2 + (z - b) ** 2 > .56 ** 2 for a, b in spots): spots.append((x, z))
    for x, z in spots: P.append([rnd.choice(["plain", "woman"]), [round(x, 3), 0, round(z, 3)], rnd.uniform(-28, 28), round(rnd.uniform(.92, 1.05), 3)])
    return {"models": {"plain": person(), "woman": person_w()}, "place": P, "sz": 1.6}
def army(rows=6, cols=8):
    P = [["plain", [round((c - (cols - 1) / 2) * .86, 3), 0, round((r - (rows - 1) / 2) * .92, 3)], 0, 1] for r in range(rows) for c in range(cols)]
    return {"models": {"plain": person()}, "place": P, "sz": 1.6}
def infinity_of_people(n=38):
    P = []
    for i in range(n):
        t = 2 * math.pi * i / n; d = 1 + math.sin(t) ** 2; x = 3.1 * math.cos(t) / d; z = 3.1 * math.sin(t) * math.cos(t) / d * 1.55
        P.append(["plain", [round(x, 3), 0, round(z, 3)], 0, .47])
    return {"models": {"plain": person()}, "place": P, "sz": .9}

# ---------- things ----------
def tower(floors=14):
    F = []; w, d, h = .92, .72, .17
    for i in range(floors):
        y = .16 + i * h
        F += [box([0, y + .03, 0], [w - .10, .11, d - .10], .008, tone=.40), box([0, y + .125, 0], [w, .085, d], .014, tone=.66)]
    top = .16 + floors * h
    for x in (-w / 2 + .075, -w / 6, w / 6, w / 2 - .075): F += [box([x, (top + .10) / 2, d / 2 - .03], [.045, top - .10, .05], .012, tone=.68), box([x, (top + .10) / 2, -d / 2 + .03], [.045, top - .10, .05], .012, tone=.68)]
    for z in (-d / 6, d / 6): F += [box([w / 2 - .03, (top + .10) / 2, z], [.05, top - .10, .045], .012, tone=.68), box([-w / 2 + .03, (top + .10) / 2, z], [.05, top - .10, .045], .012, tone=.68)]
    F += [box([0, .07, 0], [w + .16, .14, d + .16], .025, tone=.56), box([0, top + .075, 0], [w - .14, .12, d - .14], .02, tone=.62), box([.14, top + .21, -.08], [.28, .16, .24], .02, tone=.56),
          cyl([-.17, top + .34, .05], .012, .40, .004, tone=.45), box([0, .20, d / 2 + .012], [.20, .19, .03], .008, tone=.30)]
    return one(F, sz=1.2)
def pile_of_paper(sheets=34, seed=2):
    rnd = random.Random(seed); M = {}; P = []; y = 0
    for k in range(3): M[f"s{k}"] = [box([0, .014, 0], [.82, .024, 1.10], .006, tone=.78 - k * .05)]
    for i in range(sheets):
        P.append([f"s{rnd.randrange(3)}", [rnd.uniform(-.028, .028), round(y, 4), rnd.uniform(-.028, .028)], rnd.uniform(-4.5, 4.5) if i < sheets - 1 else 9, 1]); y += .0262
    M["top"] = [box([0, .006, 0], [.82, .012, 1.10], .004, tone=.82)] + [box([-.04 - (.06 if i % 3 == 2 else 0), .012, -.36 + i * .095], [.58 - (.12 if i % 3 == 2 else 0), .006, .026], .002, tone=.45) for i in range(8)]
    P.append(["top", [0, round(y, 4), 0], 9, 1])
    return {"models": M, "place": P, "sz": .7}
def name_badge():
    W, H, y = .80, .98, .56
    F = [box([0, y, 0], [W, H, .05], .022, tone=.84),
         box([0, y + H / 2 - .075, .026], [.20, .045, .03], .014, cut=True),
         ball([0, y + .19, .030], .100, tone=.47), box([0, y - .03, .022], [.34, .20, .05], .095, tone=.47), box([0, y - .085, .022], [.34, .09, .05], .012, tone=.47),
         box([0, y - .14, .022], [W - .03, .022, .014], .004, tone="blue"),
         box([0, y + H / 2 + .025, -.005], [.13, .14, .035], .014, tone=.55), ring([0, y + H / 2 + .14, -.005], .065, .017, rot=[0, 90, 0], tone=.50),
         cap([-.028, y + H / 2 + .19, -.005], [-.26, y + H / 2 + .50, -.04], .024, .024, tone=.40), cap([.028, y + H / 2 + .19, -.005], [.26, y + H / 2 + .50, -.04], .024, .024, tone=.40)]
    q = [[-W / 2 + .06, y - .19, .026], [W / 2 - .06, y - .19, .026], [W / 2 - .06, y - H / 2 + .05, .026], [-W / 2 + .06, y - H / 2 + .05, .026]]
    return one(F, marks={"words": [q[0], q[1], q[2], q[3]]}, sz=.8)
def _screen(cx, cy, z, w, h): return [[cx - w / 2, cy + h / 2, z], [cx + w / 2, cy + h / 2, z], [cx + w / 2, cy - h / 2, z], [cx - w / 2, cy - h / 2, z]]
def phone():
    W, H, y = .78, 1.60, .83
    F = [box([0, y, 0], [W, H, .085], .040, tone=.45), box([0, y, .050], [W - .07, H - .07, .03], .012, cut=True),
         box([0, y, .030], [W - .072, H - .072, .012], .004, tone=.83),
         box([0, y + H / 2 - .085, .040], [.19, .042, .012], .006, tone=.22),
         box([W / 2 + .004, y + .28, 0], [.02, .22, .035], .008, tone=.40), box([-W / 2 - .004, y + .36, 0], [.02, .13, .035], .008, tone=.40), box([-W / 2 - .004, y + .18, 0], [.02, .13, .035], .008, tone=.40)]
    return one(F, marks={"screen": _screen(0, y, .037, W - .09, H - .09)}, sz=.9)
def desk_with_computer():
    t = .74; F = [box([0, t, 0], [1.60, .07, .80], .018, tone=.68)]
    for x in (-.72, .72):
        for z in (-.32, .32): F.append(box([x, t / 2 - .015, z], [.07, t - .03, .07], .018, tone=.50))
    F += [box([-.52, t - .17, 0], [.42, .27, .72], .02, tone=.62), box([-.52, t - .13, .362], [.34, .012, .02], .004, tone=.35), box([-.52, t - .23, .362], [.14, .025, .03], .01, tone=.38)]
    sy = t + .46
    F += [cyl([.05, t + .05, -.18], .17, .03, .012, tone=.45), box([.05, t + .16, -.21], [.085, .24, .045], .018, tone=.45),
          box([.05, sy, -.17], [.90, .56, .05], .020, tone=.36), box([.05, sy, -.140], [.85, .51, .012], .003, tone=.82),
          box([.03, t + .052, .17], [.56, .028, .19], .010, tone=.52)]
    for r in range(4):
        for c in range(12): F.append(box([-.21 + c * .044, t + .071, .11 + r * .042], [.034, .012, .032], .004, tone=.72))
    F += [egg([.45, t + .055, .19], [.042, .030, .062], tone=.55), cyl([.63, t + .085, -.05], .055, .105, .01, tone=.66), cyl([.63, t + .125, -.05], .043, .07, .004, cut=True), ring([.695, t + .09, -.05], .030, .010, rot=[0, 90, 0], tone=.66)]
    # the chair behind would hide the screen: it stands pulled out to the right
    cx, cz = .62, .72
    F += [box([cx, .47, cz], [.46, .075, .44], .03, tone=.46, rot=[-28, 0, 0]), box([cx + .11, .80, cz + .20], [.42, .42, .065], .03, tone=.46, rot=[-28, 0, 0]),
          cap([cx + .09, .50, cz + .17], [cx + .11, .66, cz + .21], .03, tone=.38), cyl([cx, .26, cz], .035, .38, .006, tone=.36)]
    for a in range(5): an = math.radians(a * 72 + 10); e = [cx + .24 * math.cos(an), .055, cz + .24 * math.sin(an)]; F += [cap([cx, .09, cz], e, .028, .022, tone=.36), ball([e[0], .035, e[2]], .035, tone=.28)]
    return one(F, marks={"screen": _screen(.05, sy, -.133, .84, .50)}, sz=.9)
def coin():
    return [cyl([0, .045, 0], .30, .085, .014, tone=.66), cyl([0, .095, 0], .235, .03, .006, cut=True), cyl([0, .075, 0], .235, .012, .004, tone=.62), ring([0, .082, 0], .15, .011, tone=.66), box([0, .082, 0], [.045, .022, .15], .008, tone=.68)]
def coin_stacks(seed=7):
    rnd = random.Random(seed); P = []
    for x, z, n in ((-.66, .02, 4), (0, -.14, 9), (.66, .04, 6)):
        for i in range(n): P.append(["coin", [x + rnd.uniform(-.018, .018), round(i * .092, 3), z + rnd.uniform(-.018, .018)], rnd.uniform(-40, 40), 1])
    P.append(["coin", [-.28, 0, .52], 20, 1])
    return {"models": {"coin": coin()}, "place": P, "sz": .7}
def light_bulb():
    F = [ball([0, 1.12, 0], .42, tone=.70), cone([0, .72, 0], .175, .30, .26, .01, tone=.70, k=.16),
         cyl([0, .50, 0], .185, .20, .03, tone=.50)]
    for i in range(4): F.append(ring([0, .43 + i * .055, 0], .185, .022, rot=[0, 0, 4], tone=.55))
    F += [cone([0, .345, 0], .085, .15, .08, .012, tone=.42), ball([0, .30, 0], .06, tone=.30)]
    for a in (90, 45, 135, 5, 175):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        F.append(cap([c * .56, 1.12 + s * .56, 0], [c * .74, 1.12 + s * .74, 0], .028, tone=.55))
    return one(F, sz=.8)

THINGS = {
  "standing-man": standing_man, "standing-woman": standing_woman, "group-of-three": group_of_three, "crowd": crowd, "army-in-rows": army, "infinity-of-people": infinity_of_people,
  "office-tower": tower, "pile-of-paper": pile_of_paper, "name-badge": name_badge, "phone-blank-screen": phone, "desk-with-computer": desk_with_computer, "coin-stacks": coin_stacks, "light-bulb": light_bulb,
}
# two looks of each: (name of the angle, yaw of the camera, pitch)
ANGLES = [("front", 7, 11), ("turned", -34, 15)]
PITCH = {"army-in-rows": (20, 24), "crowd": (19, 23), "infinity-of-people": (34, 38), "pile-of-paper": (27, 31), "coin-stacks": (19, 23), "desk-with-computer": (18, 22), "office-tower": (10, 13)}
