# The objects. Each is a function of a few settings; it builds in the scene and may give back named corners (a screen, a field).
import bpy, bmesh, math, random, json, os
from mathutils import Vector, noise, Matrix
import kit
from kit import box, cyl, ball, lathe, tube, prism, words, screen, figure, model, clay, obj, link, APP

# ---------- people ----------
def person(who="man", pose="stand", **_): figure(f"{who}-{pose}")
def group_of_three(who=("woman", "man", "man-casual"), **_):
    spots = [(-.66, .10, -10), (0, -.14, 0), (.68, .10, 10)]
    for name, (x, y, t) in zip(who, spots):
        pose = "stand"; figure(f"{name}-{pose}", (x, y, 0), t)
def crowd(count=34, seed=4, **_):
    rnd = random.Random(seed); names = ["man-stand", "woman-stand", "man-casual-stand", "woman-casual-stand", "man-older-stand", "man-casual-hips"]
    M = [kit.load_figure(n, low=True) for n in names]; spots = []; k = math.sqrt(count / 34)
    tries = 0
    while len(spots) < count and tries < 200000:
        tries += 1; x, y = rnd.uniform(-2.7, 2.7) * k, rnd.uniform(-1.5, 1.5) * k
        if (x / (2.8 * k)) ** 2 + (y / (1.6 * k)) ** 2 < 1 and all((x - a) ** 2 + (y - b) ** 2 > .56 ** 2 for a, b in spots): spots.append((x, y))
    for x, y in spots: figure("p", (x, y, 0), rnd.uniform(-28, 28), rnd.uniform(.95, 1.05), me=rnd.choice(M))
def army(rows=6, cols=8, **_):
    me = kit.load_figure("man-stand", low=True)
    for r in range(rows):
        for c in range(cols): figure("p", ((c - (cols - 1) / 2) * .92, (r - (rows - 1) / 2) * .98, 0), 0, 1, me=me)
def infinity(count=44, **_):
    names = ["man-stand", "woman-stand", "man-casual-stand"]; M = [kit.load_figure(n, low=True) for n in names]
    def at(t): d = 1 + math.sin(t) ** 2; return Vector((3.1 * math.cos(t) / d, 3.1 * 1.55 * math.sin(t) * math.cos(t) / d, 0))
    fine = [at(2 * math.pi * i / 2000) for i in range(2001)]; run = [0]
    for a, b in zip(fine, fine[1:]): run.append(run[-1] + (b - a).length)
    s = .50 * min(1, 44 / count) ** .35; j = 0
    for i in range(count):
        want = run[-1] * i / count
        while run[j] < want: j += 1
        figure("p", fine[j], 0, s, me=M[i % len(M)])

# ---------- buildings ----------
def tower(floors=18, **_):
    w, d, h = 1.0, .78, .19; top = .2 + floors * h
    box((w - .10, d - .10, top - .2), (0, 0, (top + .2) / 2), .40, .008)
    for i in range(floors + 1): box((w, d, .052), (0, 0, .2 + i * h), .80, .012)
    for k in range(7):
        x = -w / 2 + .02 + k * (w - .04) / 6
        for y in (-d / 2 + .02, d / 2 - .02): box((.028, .045, top - .2), (x, y, (top + .2) / 2), .76, .008)
    for k in range(1, 5):
        y = -d / 2 + .02 + k * (d - .04) / 5
        for x in (-w / 2 + .02, w / 2 - .02): box((.045, .028, top - .2), (x, y, (top + .2) / 2), .76, .008)
    box((w + .22, d + .22, .16), (0, 0, .08), .66, .03); box((.34, .07, .035), (0, -d / 2 - .07, .34), .72, .01); box((.24, .03, .18), (0, -d / 2 + .0, .25), .28, .008)
    box((w - .16, d - .16, .16), (0, 0, top + .10), .72, .02); box((.30, .24, .16), (.16, .06, top + .24), .66, .02); cyl(.012, .52, (-.20, -.05, top + .44), .5); ball(.028, (-.20, -.05, top + .71), "blue")
def house(**_):
    w, d, h = 1.7, 1.3, 1.0
    box((w, d, h), (0, 0, h / 2), .80, .03)
    prism([(-w / 2, h), (w / 2, h), (0, h + .66)], d - .02, tone=.78, bevel=.012)
    a = math.atan2(.66, w / 2); L = math.hypot(w / 2, .66) + .17
    for s in (-1, 1):
        cx = s * (w / 4 + .055); cz = h + .33 - .03
        for k in range(7):
            u = (k + .5) / 7 - .5
            box((L / 7 + .03, d + .24, .045), (cx - s * u * L * math.cos(a) * -1 * -1 if False else cx + s * u * L * math.cos(a), 0, cz - u * L * math.sin(a) + .075), .50, .012, rot=(0, s * math.degrees(a) - s * 3, 0))
    cyl(.05, d + .26, (0, 0, h + .76), .46, rot=(90, 0, 0))
    box((.20, .22, .46), (.46, .2, h + .55), .62, .02); box((.26, .28, .07), (.46, .2, h + .80), .50, .02)
    y = -d / 2
    box((.44, .05, .68), (0, y - .005, .34), .74, .012); box((.34, .05, .62), (0, y - .02, .31), .42, .012); ball(.028, (.11, y - .06, .32), .85); box((.56, .2, .06), (0, y - .1, .03), .62, .015)
    def window(x, z, side=False):
        def B(sx, sz, dx, dz, t, out):
            if side: box((.05, sx, sz), (w / 2 + out, x + dx, z + dz), t, .008)
            else: box((sx, .05, sz), (x + dx, y - out, z + dz), t, .008)
        B(.36, .38, 0, 0, .86, 0); B(.29, .31, 0, 0, .36, .012); B(.02, .31, 0, 0, .86, .03); B(.29, .02, 0, 0, .86, .03); B(.42, .045, 0, -.215, .76, .03)
    window(-.52, .56); window(.52, .56); window(-.3, .56, True); window(.3, .56, True)
    cyl(.09, .1, (0, y - .0, h + .26), .86, rot=(90, 0, 0)); cyl(.065, .12, (0, y - .0, h + .26), .34, rot=(90, 0, 0))
def door(open=38, **_):
    W, H = .95, 2.05
    for x in (-W / 2 - .06, W / 2 + .06): box((.12, .20, H + .06), (x, 0, (H + .06) / 2), .76, .015)
    box((W + .30, .22, .14), (0, 0, H + .10), .76, .015); box((W + .5, .55, .07), (0, -.05, .035), .62, .02)
    box((W, .02, H), (0, .09, H / 2 + .05), .24, .002)
    hinge = Vector((-W / 2, -.05, .08)); R = Matrix.Rotation(math.radians(-open), 4, "Z")
    def leaf(size, at, tone, r=.01):
        o = box(size, (0, 0, 0), tone, r); o.location = hinge + R @ Vector(at); o.rotation_euler = (0, 0, math.radians(-open)); return o
    leaf((W - .02, .06, H - .04), (W / 2, 0, H / 2), .68)
    for z, hh in ((1.50, .72), (.55, .72)):
        leaf((W - .28, .03, hh), (W / 2, -.035, z), .58); leaf((W - .40, .025, hh - .12), (W / 2, -.052, z), .68)
    b = ball(.045, (0, 0, 0), .86); b.location = hinge + R @ Vector((W - .12, -.095, 1.02))
    c = cyl(.016, .07, (0, 0, 0), .8, rot=(90, 0, -open)); c.location = hinge + R @ Vector((W - .12, -.055, 1.02))

# ---------- office things ----------
def pile_of_paper(sheets=60, seed=2, **_):
    rnd = random.Random(seed); z = 0
    for i in range(sheets):
        lean = .05 * math.sin(i / sheets * 4.2)
        box((.82, 1.10, .0125), (lean + rnd.uniform(-.022, .022), rnd.uniform(-.022, .022), z + .007), rnd.choice([.86, .80, .74]), .003, rot=(0, 0, rnd.uniform(-4, 4) if i < sheets - 1 else 9)); z += .0142
    a = math.radians(9); lx = .05 * math.sin((sheets - 1) / sheets * 4.2)
    for i in range(9):
        L = .56 - (.16 if i % 3 == 2 else 0); u, v = -(.58 - L) / 2, .36 - i * .09
        box((L, .026, .004), (lx + u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a), z + .003), .46, .001, rot=(0, 0, 9))
    for k in range(3):
        box((.82, 1.10, .006), (.72 + .09 * k, -.35 + .06 * k, .004 + .007 * k), .84, .002, rot=(0, 0, 18 + 11 * k))
def desk_with_computer(picture=None, **_):
    model("metal_office_desk", height=.76, tones=(.55, .82))
    bpy.context.view_layer.update()
    t = .762; y = .06
    cyl(.14, .022, (0, y + .08, t + .012), .55); box((.075, .035, .22), (0, y + .10, t + .12), .55, .012)
    box((.86, .045, .52), (0, y + .06, t + .43), .42, .016)
    q = screen(0, y + .033, t + .43, .81, .47, picture)
    box((.48, .17, .022), (-.03, y - .24, t + .013), .60, .008)
    for r in range(4):
        for c in range(12): box((.032, .030, .012), (-.245 + c * .039 + .0, y - .295 + r * .037, t + .030), .84, .004)
    ball(.035, (.34, y - .24, t + .018), .62, (.9, 1.35, .6))
    lathe([(0, 0), (.052, 0), (.056, .012), (.056, .12), (.049, .122), (.047, .02), (0, .018)], (.52, y - .1, t), .84)
    tube([(.575, y - .1, t + .095), (.615, y - .1, t + .075), (.578, y - .1, t + .035)], .011, .84)
    for i in range(5): box((.21, .30, .006), (-.52, y - .08, t + .005 + i * .007), [.86, .78][i % 2], .002, rot=(0, 0, 6 - 3 * i))
    return {"screen": q}
def phone(picture=None, **_):
    W, H = .78, 1.60; z = .84
    def round_rect(w, h, r, n=12):
        P = []
        for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
            P += [(cx + r * math.cos(math.radians(a0 + i * 90 / n)), cz + r * math.sin(math.radians(a0 + i * 90 / n))) for i in range(n + 1)]
        return P
    prism(round_rect(W, H, .13), .085, (0, 0, z), .46, .022)
    prism(round_rect(W - .045, H - .045, .11), .012, (0, -.040, z), .24, .004)
    q = screen(0, -.0475, z, W - .085, H - .085, picture)
    prism(round_rect(.24, .062, .031), .006, (0, -.050, z + H / 2 - .10), .16, .002)
    box((.02, .035, .22), (W / 2 + .006, 0, z + .28), .42, .008)
    for dz in (.36, .14): box((.02, .035, .15), (-W / 2 - .006, 0, z + dz), .42, .008)
    return {"screen": q}
def name_badge(name="", role="", **_):
    W, H, z = .80, .98, .56
    box((W, .045, H), (0, 0, z), .88, .022)
    f = -.026
    cyl(.095, .02, (0, f, z + .20), .48, rot=(90, 0, 0))
    prism([(.17 * math.cos(math.radians(a)), .15 * math.sin(math.radians(a))) for a in range(0, 181, 9)], .02, (0, f, z - .075), .48, .006)
    box((W - .08, .012, .022), (0, f, z - .125), "blue", .004)
    if name: words(name.upper(), .19, (0, f - .004, z - .26), .24, width=W - .14)
    if role: words(role.upper(), .11, (0, f - .004, z - .40), "blue", width=W - .18)
    if not name and not role:
        for w, dz in ((.46, -.24), (.30, -.34)): box((w, .012, .045), (0, f, z + dz), .66, .006)
    box((.18, .02, .04), (0, f + .004, z + H / 2 - .065), .30, .012)
    box((.13, .05, .13), (0, 0, z + H / 2 + .02), .58, .014)
    tube([(.065 * math.cos(a), 0, z + H / 2 + .13 + .065 * math.sin(a)) for a in [math.radians(i * 30) for i in range(13)]], .014, .56)
    for s in (-1, 1): tube([(s * .025, 0, z + H / 2 + .18), (s * .11, -.01, z + H / 2 + .34), (s * .24, .03, z + H / 2 + .56)], .022, .42)
    q = [(-W / 2 + .06, f - .002, z - .17), (W / 2 - .06, f - .002, z - .17), (W / 2 - .06, f - .002, z - H / 2 + .05), (-W / 2 + .06, f - .002, z - H / 2 + .05)]
    return {"words": q}
def coins(stacks=(4, 9, 6), seed=7, **_):
    rnd = random.Random(seed); R = .30
    pro = [(0, .012), (.215, .012), (.232, .0), (R - .012, 0), (R, .012), (R, .073), (R - .012, .085), (.232, .085), (.215, .070), (0, .070)]
    first = lathe(pro, tone=.72, angle=30)
    emblem = lathe([(.13, .068), (.135, .082), (.152, .082), (.157, .068)], tone=.74); bar = box((.045, .15, .016), (0, 0, .076), .78, .006)
    def coin(at, turn):
        for src in (first, emblem, bar):
            o = link(src.copy()); o.location = Vector(at) + src.location; o.rotation_euler = (0, 0, math.radians(turn))
    n = len(stacks); W = .66
    for k, high in enumerate(stacks):
        x = (k - (n - 1) / 2) * W; y = .14 if k % 2 else -.02
        for i in range(high): coin((x + rnd.uniform(-.018, .018), y + rnd.uniform(-.018, .018), i * .087), rnd.uniform(-40, 40))
    coin((-.28, -.55, 0), 20)
    for o in (first, emblem, bar): bpy.data.objects.remove(o)

# ---------- ideas ----------
def light_bulb(rays=True, **_):
    model("lightbulb_01", height=1.25, tones=(.66, .90), at=(0, 0, .02))
    if rays:
        for a in (90, 48, 132, 8, 172):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); tube([(c * .56, 0, .86 + s * .56), (c * .76, 0, .86 + s * .76)], .030, .58, smooth=False)
def rocket(**_):
    def R(z): return [(0, .0), (.20, .38), (.27, .62), (.31, .95), (.30, 1.30), (.24, 1.62)]
    lathe([(0, .46), (.19, .46), (.25, .56), (.295, .78), (.315, 1.02), (.305, 1.30), (.265, 1.52), (.20, 1.72), (.11, 1.88), (.035, 1.96), (0, 1.975)], tone=.84)
    lathe([(.268, 1.50), (.276, 1.52), (.215, 1.70), (.200, 1.72), (.19, 1.70)], tone="blue")
    lathe([(0, .30), (.17, .30), (.185, .32), (.135, .47), (0, .47)], tone=.46)
    ball(.135, (0, -.285, 1.24), .60, (1, .35, 1)); ball(.092, (0, -.318, 1.24), .30, (1, .35, 1))
    for a in (0, 180, -90):
        o = prism([(.24, .95), (.52, .52), (.56, .22), (.42, .24), (.22, .56)], .06, tone=.62, bevel=.022); o.rotation_euler = (0, 0, math.radians(a))
    for i, (r, z, x, y) in enumerate([(.15, .14, 0, 0), (.13, .09, .19, -.05), (.12, .08, -.18, .03), (.09, .06, .33, .02), (.085, .055, -.32, -.06), (.10, .07, .04, -.17), (.10, .07, -.03, .18)]): ball(r, (x, y, z), .86 if i % 2 else .80)
def trophy(**_):
    box((.66, .66, .13), (0, 0, .065), .52, .02); box((.52, .52, .20), (0, 0, .22), .44, .02); box((.34, .012, .09), (0, -.263, .22), .80, .006)
    lathe([(0, .32), (.20, .32), (.21, .36), (.09, .44), (.055, .54), (.055, .64), (.095, .68), (.06, .72), (.13, .76), (.27, .88), (.35, 1.05), (.38, 1.28), (.395, 1.36), (.375, 1.385), (.355, 1.36), (.33, 1.15), (.25, .95), (0, .86)], tone=.78)
    for s in (-1, 1): tube([(s * .36, 0, 1.30), (s * .55, 0, 1.31), (s * .60, 0, 1.12), (s * .48, 0, .94), (s * .27, 0, .90)], .036, .78)
    star = [((.135 if i % 2 == 0 else .058) * math.sin(math.radians(i * 36)), (.135 if i % 2 == 0 else .058) * math.cos(math.radians(i * 36))) for i in range(10)]
    prism(star, .045, (0, -.355, 1.13), "blue", .008)
def brain(**_):
    for s in (-1, 1):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=7, radius=1)
        for v in bm.verts:
            u = v.co.normalized()
            w = Vector((noise.noise(u * 2.2 + Vector((s * 3.1, 0, 0))), noise.noise(u * 2.2 + Vector((0, 5.2, s))), noise.noise(u * 2.2 + Vector((s, 0, 9.7)))))
            n = noise.noise(u * 3.3 + w * .9 + Vector((s * 7.3, 1.7, 2.9)))
            fold = 1 - math.exp(-(n / .085) ** 2)                      # a groove along every line where the noise crosses zero
            k = .875 + .125 * fold
            x, y, z = u.x * .43 * k, u.y * .74 * k, u.z * .54 * k
            if x * s < 0: x *= .06                                      # the flat inner side of a half
            if z < -.22: z = -.22 + (z + .22) * .45
            v.co = (x + s * .016, y, z + .66)
        obj("half", bm, .74, angle=80)
    ball(.20, (0, .46, .34), .66, (1.55, 1.0, .72))
    for z in (.28, .33, .38): tube([(-.27, .52, z), (0, .65, z), (.27, .52, z)], .014, .50)
    tube([(0, .28, .46), (0, .30, .26), (0, .23, .06)], .095, .68)
def globe(lon=15, lat=18, **_):
    W, H = 2048, 1024
    land = json.load(open(os.path.join(APP, "research", "kinds by skill", "map story", "tool", "world.json"), encoding="utf-8"))["countries"]
    import numpy as np
    px = np.full((H, W), .46, np.float32)
    for c in land.values():
        for poly in c["polys"]:
            rings = poly if isinstance(poly[0][0], (list, tuple)) else [poly]
            xs = []
            ring = rings[0]; P = [((p[0] + 180) / 360 * W, (p[1] + 90) / 180 * H) for p in ring]
            y0, y1 = int(min(p[1] for p in P)), int(max(p[1] for p in P)) + 1
            for y in range(max(0, y0), min(H, y1)):
                cut = sorted(a[0] + (y + .5 - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) for a, b in zip(P, P[1:] + P[:1]) if (a[1] > y + .5) != (b[1] > y + .5))
                for a, b in zip(cut[::2], cut[1::2]): px[y, max(0, int(a)):min(W, int(b + 1))] = .84
    img = bpy.data.images.new("earth", W, H, alpha=True); rgba = np.ones((H, W, 4), np.float32); rgba[..., :3] = px[..., None]; img.pixels.foreach_set(rgba.ravel()); img.pack()
    R = .62; C = Vector((0, 0, 1.0))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=192, v_segments=96, radius=R); uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        mid = f.calc_center_median(); mu = math.atan2(mid.x, -mid.y) / (2 * math.pi) + .5
        for l in f.loops:
            p = l.vert.co; u = math.atan2(p.x, -p.y) / (2 * math.pi) + .5
            if abs(u - mu) > .5: u += 1 if mu > .5 else -1
            if abs(p.x) < 1e-6 and abs(p.y) < 1e-6: u = mu
            l[uv].uv = (u, math.asin(max(-1, min(1, p.z / R))) / math.pi + .5)
    o = obj("globe", bm, .7, angle=80)
    m, b = kit.principled("earth"); t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = img
    cr = m.node_tree.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .46; cr.color_ramp.elements[0].color = (kit.lin(.46), kit.lin(.47), kit.lin(.49), 1)
    cr.color_ramp.elements[1].position = .84; cr.color_ramp.elements[1].color = (kit.lin(.86), kit.lin(.86), kit.lin(.87), 1)
    m.node_tree.links.new(t.outputs["Color"], cr.inputs["Fac"]); m.node_tree.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    img.colorspace_settings.name = "Non-Color"; o.data.materials[0] = m
    o.location = C
    tilt = math.radians(lat); o.rotation_euler = (tilt, 0, math.radians(-lon))
    r = R + .055
    tube([(r * math.sin(math.radians(a)), 0, C.z + r * math.cos(math.radians(a))) for a in range(22, 203, 15)], .024, .62)
    for a in (22, 202): ball(.035, (r * math.sin(math.radians(a)), 0, C.z + r * math.cos(math.radians(a))), .5)
    low = C.z - r
    lathe([(0, 0), (.36, 0), (.37, .03), (.30, .07), (.10, .10), (.045, .14), (.04, low), (0, low)], tone=.56)

# ---------- downloaded things ----------
def magnifying_glass(**_):
    new = model("magnifying_glass_01", tones=(.40, .80), clear=("lense",))
    root = new[0]
    while root.parent: root = root.parent
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    d = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]
    k = 1.3 / max(d); root.scale = [v * k for v in root.scale]; root.location = Vector(root.location) * k
def megaphone(**_): model("Megaphone_01", height=.8, turn=108, tones=(.50, .84))
def alarm_clock(**_): model("alarm_clock_01", height=1.0, tones=(.36, .86), clear=("glass",))
def ladder(**_): model("wooden_ladder", height=2.0, turn=40, tones=(.60, .84))
def books(**_): model("book_encyclopedia_set_01", height=.6, tones=(.40, .80))

THINGS = {
 "man": lambda **k: person("man", **k), "woman": lambda **k: person("woman", **k), "man-casual": lambda **k: person("man-casual", **k), "woman-casual": lambda **k: person("woman-casual", **k), "man-older": lambda **k: person("man-older", **k),
 "group-of-three": group_of_three, "crowd": crowd, "army-in-rows": army, "infinity-of-people": infinity, "office-tower": tower, "house": house, "door": door,
 "pile-of-paper": pile_of_paper, "desk-with-computer": desk_with_computer, "phone": phone, "name-badge": name_badge, "coins": coins, "light-bulb": light_bulb, "rocket": rocket,
 "trophy": trophy, "brain": brain, "globe": globe, "magnifying-glass": magnifying_glass, "megaphone": megaphone, "alarm-clock": alarm_clock, "ladder": ladder, "books": books,
}
def build(name, settings): return THINGS[name](**settings)
