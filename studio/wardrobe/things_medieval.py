"""Weapons, banners, horse, cart, cross and small things of about 1415. 1 inch = 0.47 pixel.
Weapons: 0,0,0 is the middle of the right hand (of the bow: the left hand); +z = point / head / direction of the arrow, +y = upper side."""
import numpy as np
from castlib import *
from men import leather, brass
import medieval as M
from medieval import steel, P_cloth, MUD, MUD2, GOLD_C, RED_C, BLUE_C, LILY5

YEW, YEW2, ASH, OAK = '#b98a4c', '#7a4a28', '#8a6840', '#5f452c'


def wood(c, wear=None):
    def p(S): S.base(c, WOOD, amp=.15, grain=.07); S.mul(np.abs(((S.x * 1.1 + S.y * .5 + S.n(5, 7) * 3) % 1.0) - .5) < .12, .84); S.wear(C(c) * 1.4 if wear is None else wear, .45, .45)
    return p


def done(t, **info): t.info = info; t.sheets(); return t


# ---------------------------------------------------------------- the bow
SEG, NSEG, A0, LS = 4.0, 4, 4.0, 16.0


def bow_tip(a):
    k = np.radians(a) * np.arange(1, NSEG + 1); return .5 + SEG * np.cos(k).sum(), -SEG * np.sin(k).sum()


def bow_draw(d):
    """turns of all bones when the string is drawn to d pixels behind the hand"""
    lo, hi = 0., 40.
    y0, z0 = bow_tip(A0); ls = y0
    for _ in range(50):
        a = (lo + hi) / 2; y, z = bow_tip(a)
        if np.hypot(y, z + d) > ls: lo = a
        else: hi = a
    y, z = bow_tip(a); ph = np.degrees(np.arctan2(z + d, y)); r = {}
    for k in range(1, NSEG + 1): r['up_%d' % k] = (-(a - A0), 0, 0); r['low_%d' % k] = (a - A0, 0, 0)
    r['string_up'] = (ph, 0, 0); r['string_low'] = (-ph, 0, 0); mv = (0, 0, -(d + z0)); r['string_up.move'] = mv; r['string_low.move'] = mv
    return {k: tuple(round(float(q), 2) for q in v) for k, v in r.items()}


BRACE = round(-bow_tip(A0)[1], 2)


def longbow(name, seed, col=YEW):
    t = Thing(name, seed)
    def lb(S): wood(col)(S); S.base(YEW2, WOOD, S.z < S.frm[2] + .26, amp=.12)
    t.box('grip', 'root', (-.5, -1.5, -.5), (1, 3, 1), leather('#4a3222'), .06)
    for s, n in ((1, 'up'), (-1, 'low')):
        for k in range(1, NSEG + 1):
            y = s * (.5 + SEG * (k - 1)); t.bone(f'{n}_{k}', 'root' if k == 1 else f'{n}_{k-1}', (0, y, 0), (-s * A0, 0, 0), 'limb of the bow'); w = 1 if k < 4 else .5
            t.box(f'limb_{n}_{k}', f'{n}_{k}', (-w / 2, min(y, y + s * SEG), -.5), (w, SEG, 1 if k < 4 else .5), lb, -.02 * k)
        t.box(f'nock_{n}', f'{n}_4', (-.5, s * 16.5 - .5, -.5), (1, 1, 1), lambda S: S.base('#d8cdb0', PAPER, amp=.1), -.12)
        t.bone('string_' + n, 'root', (0, 0, -BRACE), (0, 0, 0), 'half of the string'); t.box('string_' + n, 'string_' + n, (-.25, 0 if s > 0 else -LS, -BRACE - .25), (.5, LS, .5), lambda S: S.base('#d9d2be', CLOTH, amp=.08), -.10)
    return done(t, what='longbow of yew, 72 in, as tall as a man; pale back, dark belly, horn nocks', length_px=33, left_hand=[0, 0, 0], states='files as they are = strung and relaxed; drawn: add the turns in poses.json under bow_draw')


def arrow(name, seed, broad=False):
    t = Thing(name, seed); t.box('shaft', 'root', (-.25, -.25, 0), (.5, .5, 13), wood('#b99a6a'), -.03); t.box('head', 'root', (-.25, -.25, 13), (.5, .5, 1.5), steel('#7e8488'), .06)
    fl = lambda S: (S.base('#d6d0c2', PAPER, amp=.14), S.mul(S.i % 2 == 1, .8)); t.box('feather_a', 'root', (-.25, -.75, .75), (.5, 1.5, 3), fl, -.12); t.box('feather_b', 'root', (-.75, -.25, .75), (1.5, .5, 3), fl, -.13)
    return done(t, what='war arrow, 30 in; 0,0,0 = nock on the string', length_px=14.5)


def stake(seed):
    t = Thing('stake', seed); p = wood('#7b5b39'); fresh = wood('#c9a877')
    def bark(S): p(S); S.spots('#4c3826', .6, .42, 2.2, 71)
    t.box('stake', 'root', (-1, 4, -1), (2, 25, 2), bark)
    for n, (y, s) in enumerate(((2, 1.5), (.5, 1), (-.5, .5))):
        t.box('point_low_%d' % n, 'root', (-s / 2, y, -s / 2), (s, 2, s), fresh, .02 * n); t.box('point_up_%d' % n, 'root', (-s / 2, 31 - y, -s / 2), (s, 2, s), fresh, .02 * n)
    return done(t, what='stake 1.8 m, pointed at both ends; 0,0,0 = lower point, +y up. In the ground: 10 px deep, leaning 30 to 40 degrees towards the enemy', length_px=33)


def mallet(seed):
    t = Thing('mallet', seed); t.box('shaft', 'root', (-.5, -.5, -5), (1, 1, 20), wood(ASH))
    def hd(S): wood(OAK)(S); S.mul((S.f < 6) & (np.abs(np.abs(S.y) - 2.5) < .3), .6); S.mix(np.isin(S.f, (TOP, BOT)) & (S.edge() < 2), '#b08f63', .5); S.spots(MUD, .7, .36, 1.6, 71)
    t.box('head', 'root', (-2, -3.5, 14), (4, 7, 4), hd); t.box('band_a', 'root', (-2, 2, 14), (4, .5, 4), steel('#6e7376', .6), .12); t.box('band_b', 'root', (-2, -2.5, 14), (4, .5, 4), steel('#6e7376', .6), .12)
    return done(t, what='heavy wooden mallet, for the stakes; both hands: right 0,0,0, left z 7 (blow: left z -4)', length_px=23, strikes='with -y')


def long_axe(name, seed, gilt=False):
    """pollaxe, about 5 ft 9 in: blade, hammer, spike, steel strips down the shaft"""
    t = Thing(name, seed); t.box('shaft', 'root', (-.5, -.5, -9), (1, 1, 29), wood(OAK)); t.box('langet_r', 'root', (-1, -.5, 10), (.5, 1, 10), steel('#8d9296'), -.12); t.box('langet_l', 'root', (.5, -.5, 10), (.5, 1, 10), steel('#8d9296'), -.12)
    t.box('disc', 'root', (-1.5, -1.5, 5), (3, 3, .5), steel(), 0); t.box('foot_spike', 'root', (-.25, -.25, -11), (.5, .5, 2), steel())
    def bl(S): steel('#c3c9cd')(S); S.mix(np.isin(S.f, (R, L)) & (S.y < -4), '#eef1f2', .7); gilt and S.mix(np.isin(S.f, (R, L)) & (np.abs(S.y + 2) < .3), '#cfa33c', .9, BRASS)
    t.box('blade_a', 'root', (-.5, -3, 17.5), (1, 2.5, 2.5), bl); t.box('blade_b', 'root', (-.25, -5, 16), (.5, 2.5, 5.5), bl); t.box('blade_c', 'root', (-.25, -5.5, 16.5), (.5, .5, 4.5), bl)
    t.box('hammer', 'root', (-1, .5, 18), (2, 2.5, 2), steel('#a2a9ae')); t.box('hammer_face', 'root', (-1, 3, 18), (2, .5, 2), lambda S: (steel('#a2a9ae')(S), S.mul((S.i + S.j) % 2 == 0, .6)), .15); t.box('spike', 'root', (-.5, -.5, 20), (1, 1, 2.5), steel('#c3c9cd')); t.box('spike_tip', 'root', (-.25, -.25, 22.5), (.5, .5, 2), steel('#c3c9cd'))
    return done(t, what='long axe (pollaxe) of a man-at-arms, both hands: right 0,0,0, left z 8', length_px=35, blade='-y', hammer='+y')


def lance(name, seed, pennon=None):
    """cut down for fighting on foot: about 7 ft"""
    t = Thing(name, seed); t.box('shaft', 'root', (-.5, -.5, -10), (1, 1, 32), wood(ASH)); t.box('socket', 'root', (-.5, -.5, 21), (1, 1, 2), steel('#8d9296'), .10); t.box('point', 'root', (-1, -.25, 23), (2, .5, 2.5), steel('#c3c9cd')); t.box('point_tip', 'root', (-.5, -.25, 25.5), (1, .5, 1.5), steel('#c3c9cd'), -.02); t.box('cut_end', 'root', (-.5, -.5, -10.5), (1, 1, .5), wood('#c9a877'), .02)
    if pennon: t.bone('pennon', 'root', (0, 0, 20), (0, 0, 0), 'small pennon, hangs down when the lance stands'); t.box('pennon', 'pennon', (.5, -.25, 13), (5, .5, 7), P_cloth(pennon), -.12)
    return done(t, what='lance shortened for fighting on foot, 7 ft; both hands: right 0,0,0, left z 8', length_px=37)


def sword_king(seed):
    """after the sword kept at Westminster (gilt cross bent down at the ends, disc with a red cross), longer in blade and grip for both hands"""
    t = Thing('sword_king', seed); g = lambda S: (S.base('#d3a43c', BRASS, amp=.10, grain=.08), S.wear('#f0d079', .6, .5))
    t.box('grip', 'root', (-.5, -.5, -3), (1, 1, 4.5), lambda S: (S.base('#6a1f22', LEATHER, amp=.1), S.mul((S.z * 2).astype(int) % 2 == 0, .7)), -.02)
    def pom(S): g(S); S.mix(np.isin(S.f, (R, L)) & ((np.abs(S.y) < .3) | (np.abs(S.z + 4) < .3)) & (S.edge() > 0), RED_C, .95)
    t.box('pommel', 'root', (-.5, -1, -5), (1, 2, 2), pom, .06); t.box('cross', 'root', (-.5, -3, 1.5), (1, 6, 1), g); t.box('cross_end_a', 'root', (-.5, 3, 2), (1, .5, 1.5), g, .02); t.box('cross_end_b', 'root', (-.5, -3.5, 2), (1, .5, 1.5), g, .02)
    def bl(S): steel('#cdd3d7')(S); S.mul(np.isin(S.f, (R, L)) & (np.abs(S.y) < .3), .80); S.mix(np.isin(S.f, (TOP, BOT)), '#f2f5f6', .7)
    t.box('blade_a', 'root', (-.25, -1, 2.5), (.5, 2, 8), bl, .04); t.box('blade_b', 'root', (-.25, -.75, 10.5), (.5, 1.5, 6), bl, .02); t.box('blade_c', 'root', (-.25, -.5, 16.5), (.5, 1, 3), bl, 0); t.box('blade_tip', 'root', (-.25, -.25, 19.5), (.5, .5, 1.5), bl, 0)
    return done(t, what="the king's sword, about 45 in, for one hand or both (left hand z -2.5, or on the blade z 12)", length_px=26, edges='+y and -y')


def sword_short(name, seed, col='#4a3524', bright=0.3):
    t = Thing(name, seed); t.box('grip', 'root', (-.5, -.5, -1.5), (1, 1, 2.5), leather(col), -.02); t.box('pommel', 'root', (-.5, -.75, -2.5), (1, 1.5, 1), steel('#8d9296', .4), .04); t.box('cross', 'root', (-.25, -2, 1), (.5, 4, .5), steel('#8d9296', .4), .06)
    def bl(S): steel('#b4babd', bright)(S); S.mul(np.isin(S.f, (R, L)) & (np.abs(S.y) < .3), .82)
    t.box('blade_a', 'root', (-.25, -.75, 1.5), (.5, 1.5, 9), bl, .02); t.box('blade_b', 'root', (-.25, -.5, 10.5), (.5, 1, 2), bl); t.box('blade_tip', 'root', (-.25, -.25, 12.5), (.5, .5, 1), bl)
    return done(t, what='sword for one hand, blade 26 in', length_px=16)


def axe(name, seed, l, big):
    t = Thing(name, seed); t.box('shaft', 'root', (-.5, -.5, -4), (1, 1, l), wood('#7a5733')); z = l - 6.5
    def bl(S): steel('#8f9598', .5)(S); S.mix(np.isin(S.f, (R, L)) & (S.y < (-4 if big else -2.5)), '#d8dcde', .7)
    t.box('head', 'root', (-1, -1, z), (2, 2, 2), steel('#7e8488', .5)); t.box('blade_a', 'root', (-.5, -3, z), (1, 2, 2), bl); t.box('blade_b', 'root', (-.25, -5 if big else -3.5, z - 1), (.5, 2 if big else 1.5, 4), bl, .03)
    return done(t, what=('broad wood axe for both hands: right 0,0,0, left z -3' if big else 'hatchet for one hand'), length_px=l, blade='-y')


def buckler(seed):
    t = Thing('buckler', seed)
    def bk(S): S.base('#6b4a2c', WOOD, amp=.15); d = np.hypot(S.x, S.y); S.base('#8d9296', STEEL, (np.abs(d - 2.6) < .4), amp=.1); S.a = d < 3.1
    t.box('board', 'root', (-3, -3, .5), (6, 6, .5), bk); t.box('boss', 'root', (-1, -1, 1), (2, 2, 1), steel('#8d9296', .3)); return done(t, what='small shield in the left fist, front = +z', length_px=6)


# ---------------------------------------------------------------- cloth on poles
LILY9 = ['....#....', '...###...', '...###...', '.#.###.#.', '##.###.##', '##.###.##', '.#######.', '...###...', '..#####..', '.##.#.##.', '....#....']
LION20 = ['.###............###.', '#####..........##..#', '.################...', '####.############...', '#..##############...', '..###..##...#####...', '.##...##....##..##..', '###..###...###.###..']


def art(im, a, x, y, col, k=1, r=None):
    for j, row in enumerate(a):
        for i, c in enumerate(row):
            if c == '#':
                y0, x0 = int(y + j * k), int(x + i * k); q = im[max(0, y0):y0 + k, max(0, x0):x0 + k]
                if q.size: q[...] = C(col) * (.94 + .1 * ((i * 7 + j * 3) % 5) / 4)


def banner(name, seed, kind, w, h, pole):
    """cloth w x h pixels on a pole of so many pixels"""
    W, H = int(w * 2), int(h * 2); im = np.zeros((H, W, 3)); y, x = np.mgrid[0:H, 0:W]
    if kind == 'george': im[:] = C('#d2cbb8'); t_ = H // 5; im[(np.abs(y - H / 2 + .5) < t_ / 2) | (np.abs(x - W * .42) < t_ / 2)] = C(RED_C)
    elif kind == 'royal':
        hw, hh = W // 2, H // 2; q = (x < hw) == (y < hh); im[:] = np.where(q[..., None], C(BLUE_C), C(RED_C))
        for ox, oy in ((0, 0), (hw, hh)):
            for lx, ly in ((.25, .27), (.75, .27), (.5, .74)): art(im, LILY9, ox + lx * hw - 4.5, oy + ly * hh - 5.5, GOLD_C)
        for ox, oy in ((hw, 0), (0, hh)):
            for n in range(3): art(im, LION20, ox + (hw - 20) / 2, oy + hh * (n + .5) / 3 - 4, GOLD_C)
    else:                                   # France: three lilies large
        im[:] = C(BLUE_C); k = max(1, int(min(W, H) / 32))
        for lx, ly in ((.26, .28), (.74, .28), (.5, .73)): art(im, LILY9, lx * W - 4.5 * k, ly * H - 5.5 * k, GOLD_C, k)
        im[(y < 2) | (y >= H - 2) | (x >= W - 2)] = C(GOLD_C)
    f = noise(x.ravel() * 1., y.ravel() * 1., np.zeros(W * H), 6, seed).reshape(H, W); g = noise(x.ravel() * 1., y.ravel() * .12, np.zeros(W * H), 1.5, seed + 1).reshape(H, W); r = np.random.default_rng(seed); im *= (1 + .18 * (f - .5) + .12 * (g - .5) + .05 * (r.random((H, W)) - .5))[..., None]
    d = noise(x.ravel() * 1., y.ravel() * 1., np.zeros(W * H), 9, seed + 2).reshape(H, W); im = np.where(((d < .3) & (y > H * .5))[..., None], im * .72 + C(MUD2) * .28, im); al = np.ones((H, W), bool); al[:, -2:] = r.random((H, 2)) < .75; al[-1] = r.random(W) < .8
    out = np.zeros((H, W, 4), np.uint8); out[..., :3] = np.clip(im, 0, 255); out[..., 3] = al * 255
    t = Thing(name, seed); t.box('pole', 'root', (-.5, 0, -.5), (1, pole, 1), wood(ASH)); t.box('pole_point', 'root', (-.5, pole, -.25), (1, 2, .5), steel()); t.box('pole_knob', 'root', (-1, pole - .5, -1), (2, 1, 2), brass)
    if kind != 'george': t.box('banner_arm', 'root', (.5, pole - 1.5, -.25), (w, .5, .5), wood(ASH), -.02)
    t.cloth = out; return done(t, what='banner', length_px=pole + 2, cloth=dict(size_px=[w, h], picture='flag_cloth.png', at='upper inner corner at x .5 y %g (side of the pole)' % (pole - 2), stiff_upper_edge=kind != 'george'), hand=[0, 22, 0])


# ---------------------------------------------------------------- horse, cart, cross
def horse(seed, name='horse_small_grey', col=None, low_col=None, mane_col=None):
    t = Thing(name, seed); g = col or '#a3a4a1'; b = t.bone
    def coat(S): S.base(g, HAIR, amp=.10, grain=.05); q = S.n(2.0, 7); S.mul(q > .62, 1.12); S.mul(q < .30, .84); S.mul(S.f == BOT, .7); S.dirt(MUD2, 0, 14, .6, 72)
    def low(S): S.base(low_col or '#6d6c6a', HAIR, amp=.12); S.dirt(MUD, 0, 7, .9, 72); S.base('#2c2623', LEATHER, S.y < 1.6, amp=.1)
    mane = lambda S: men_hair(S, mane_col or '#5b5957')
    from men import hairpaint as men_hair
    b('body', 'root', (0, 18, 0), note='trunk; with a man on it 1 px up and down in a walk'); b('neck', 'body', (0, 20, 11), (34, 0, 0), 'neck, nods rx +-6'); b('head', 'neck', (0, 33, 12), (4, 0, 0), 'head, turns ry +-25'); b('tail', 'body', (0, 23, -12), (16, 0, 0), 'swings rz +-10')
    t.box('trunk', 'body', (-4.5, 13.5, -12), (9, 10, 24), coat); t.box('chest', 'body', (-4, 14.5, 11.5), (8, 8, 1.5), coat); t.box('croup', 'body', (-4, 15, -13), (8, 8, 1.5), coat)
    t.box('neck', 'neck', (-2.5, 18, 8), (5, 15, 7), coat); t.box('mane', 'neck', (-.5, 19, 6.5), (1, 15, 2), mane)
    def eye(S): coat(S); S.mix(np.isin(S.f, (R, L)) & (np.abs(S.y - 34.2) < .5) & (np.abs(S.z - 15) < .6), '#15110f', 1, SWEAT)
    def nose(S): S.base(low_col or '#7b7976', HAIR, amp=.10); S.base('#4b4746', SKIN, S.z > 21, amp=.1); S.mix((S.f == F) & (np.abs(np.abs(S.x) - 1) < .3) & (np.abs(S.y - 32.5) < .5), '#151110', 1)
    t.box('head', 'head', (-2.5, 30.5, 11), (5, 6, 7), eye); t.box('muzzle', 'head', (-2, 30.5, 18), (4, 4, 5), nose); t.box('ear_r', 'head', (-2.5, 36.5, 12), (1, 2, 1), coat); t.box('ear_l', 'head', (1.5, 36.5, 12), (1, 2, 1), coat); t.box('forelock', 'head', (-1, 34.5, 16.5), (2, 2.5, 2), mane)
    t.box('tail', 'tail', (-1, 9, -14), (2, 14, 2), mane)
    for n, x, z in (('front_r', -2.75, 9), ('front_l', 2.75, 9), ('back_r', -2.75, -9), ('back_l', 2.75, -9)):
        b('leg_' + n, 'root', (x, 15, z), (0, 0, 0), 'leg, swings rx +-22'); b('shin_' + n, 'leg_' + n, (x, 7.5, z), (0, 0, 0), 'below the knee: front bends back rx +60, hind rx +30')
        t.box('leg_' + n, 'leg_' + n, (x - 1.5, 7, z - 2), (3, 8, 4), coat, .01); t.box('shin_' + n, 'shin_' + n, (x - 1, 0, z - 1), (2, 7.5, 2.5), low); t.box('hoof_' + n, 'shin_' + n, (x - 1.5, 0, z - 1.5), (3, 1.5, 3.5), lambda S: S.base('#2c2623', LEATHER, amp=.14))
    lea = leather('#5a3b26', '#93704c')
    t.box('saddle_cloth', 'body', (-5, 17, -5), (10, 7, 11), P_cloth('#6d5f49'), .05); t.box('saddle_seat', 'body', (-3.5, 24, -3.5), (7, 1, 8), lea); t.box('saddle_front', 'body', (-3, 24.5, 4), (6, 3, 1), lea); t.box('saddle_back', 'body', (-3.5, 24.5, -4.5), (7, 3.5, 1), lea); t.box('girth', 'body', (-4.5, 13.5, .5), (9, 10, 1.5), lea, .22)
    for n, x in (('r', -5.5), ('l', 5)): t.box('saddle_flap_' + n, 'body', (x, 17.5, -2), (.5, 7, 5), lea, .06); b('stirrup_' + n, 'body', (x + .25, 20, 1), (0, 0, 0), 'stirrup, hangs; goes with the foot'); t.box('stirrup_strap_' + n, 'stirrup_' + n, (x, 13, .75), (.5, 7, .5), lea, .10); t.box('stirrup_' + n, 'stirrup_' + n, (x - 1 if n == 'r' else x, 12.5, -.5), (1.5, .5, 2.5), steel('#7e8488', .4))
    for n, x in (('r', -2.75), ('l', 2.25)): t.box('bridle_' + n, 'head', (x, 32.5, 12), (.5, .5, 9), lea, .03); t.box('bridle_down_' + n, 'head', (x, 31, 12.5), (.5, 5, .5), lea, .04); t.box('bit_' + n, 'head', (x, 31.5, 20.5), (.5, 1.5, 1), steel('#8d9296'), .10)
    t.box('noseband', 'head', (-2, 30.5, 19.5), (4, 4, .5), lea, .12); t.box('chest_strap', 'body', (-4.5, 18, 3), (9, 1, 10), lea, .30)
    for n, x in (('r', -2.5), ('l', 2.5)): b('rein_' + n, 'head', (x, 32, 20.5), (-9, 14 if n == 'r' else -14, 0), 'rein to the saddle'); t.box('rein_' + n, 'rein_' + n, (x - .25, 31.75, 2), (.5, .5, 18.5), lea, -.05, 'reins_saddle')
    b('rein_led', 'head', (0, 30.5, 21), (-20, 0, 0), 'rein to the hand of the man who leads him; point it at his hand'); t.box('rein_led', 'rein_led', (-.25, 30.25, 21), (.5, .5, 11), lea, .02, 'reins_led')
    return done(t, what='small grey horse, 13 hands, plain saddle; 0,0,0 between the hoofs, looks to +z. Seat of the rider y 25, z 0', tags=dict(reins_saddle='on while ridden or standing', reins_led='on while he is led; then reins_saddle off'))


def cart(seed):
    t = Thing('cart_wooden', seed); p = wood('#7d6243'); dk = wood('#5d4730')
    def floor(S): p(S); S.mul(((S.x + 40) % 3 < .5) & np.isin(S.f, (TOP, BOT)), .55); S.dirt(MUD, 0, 0, 0); S.spots(MUD2, .5, .38, 3, 71)
    t.box('floor', 'root', (-9, 12.5, -18), (18, 1.5, 36), floor); t.box('beam_r', 'root', (-6, 10.5, -17), (2, 2, 34), dk); t.box('beam_l', 'root', (4, 10.5, -17), (2, 2, 34), dk); t.box('axle', 'root', (-11.5, 9, -1), (23, 2, 2), dk)
    for n, x in (('r', -9), ('l', 8)):
        for k, z in enumerate((-17.5, -6, 5.5, 16.5)): t.box(f'post_{n}_{k}', 'root', (x, 14, z), (1, 7, 1), dk, .05)
        for k, y in enumerate((15.5, 18.5)): t.box(f'rail_{n}_{k}', 'root', (x, y, -18), (1, 1.5, 36), p)
        t.bone('wheel_' + n, 'root', (-11 if n == 'r' else 11, 10, 0), (0, 0, 0), 'wheel, turns rx; radius 10'); xw = -12 if n == 'r' else 10.5
        for k in range(8): t.bone(f'rim_{n}_{k}', 'wheel_' + n, (0, 10, 0), (k * 45, 0, 0)); t.box(f'rim_{n}_{k}', f'rim_{n}_{k}', (xw, 0, -4), (1.5, 2, 8), dk, .002 * k)
        for k in range(4): t.bone(f'spoke_{n}_{k}', 'wheel_' + n, (0, 10, 0), (k * 45 + 22.5, 0, 0)); t.box(f'spoke_{n}_{k}', f'spoke_{n}_{k}', (xw + .5, 1.5, -.5), (.5, 17, 1), p, .002 * k)
        t.box('hub_' + n, 'wheel_' + n, (xw - .5, 8.5, -1.5), (2.5, 3, 3), dk)
    for k, y in enumerate((15.5, 18.5)): t.box('back_%d' % k, 'root', (-8, y, -18), (16, 1.5, 1), p, .01)
    for n, x in (('r', -6), ('l', 4.5)): t.box('shaft_' + n, 'root', (x, 11, 17), (1.5, 1.5, 22), p); t.box('prop_' + n, 'root', (x, 0, 34), (1.5, 11, 1.5), dk)
    for k, (x, z) in enumerate(((-6, -14), (1, -15))): t.box('sack_%d' % k, 'root', (x, 14, z), (6, 5, 6), P_cloth('#8f8061'), 0)
    return done(t, what='two-wheeled cart, 18 wide, 36 long, floor at y 14, open in front (+z), shafts on props. The king stands at 0,14,8', length_px=57)


def cross(seed):
    t = Thing('wayside_cross', seed); p = wood('#6d533a', '#a58a66')
    def old(S): p(S); S.fold(((S.y + S.n(6, 9) * 6) % 17) - 8, S.f < 4, .8); S.spots('#7f8a5c', .35, .34, 4, 71); S.dirt('#5c6442', 0, 22, .4, 72)
    def st(S): S.base('#8b8a80', PAPER, amp=.2, grain=.1); S.wear('#b3b1a4', .5, .5); S.spots('#66703f', .5, .4, 3, 71)
    t.box('stone_a', 'root', (-9, 0, -9), (18, 4, 18), st); t.box('stone_b', 'root', (-6, 4, -6), (12, 4, 12), st)
    for k in range(3): t.box('post_%d' % k, 'root', (-2.5, 8 + k * 29.5, -2.5), (5, 29.5, 5), old, .0)
    t.box('arm_beam', 'root', (-17, 72, -2), (34, 5, 4), old, .10); t.box('arm_beam_front', 'root', (-4, 71, 2.5), (8, 7, .5), old); t.box('roof_r', 'root', (-4.5, 96, -3.5), (9, 1, 7), wood('#54402d'));
    return done(t, what='wooden wayside cross, 6 blocks high; the arms along x: turn it so that they lie across the road', length_px=97)


# ---------------------------------------------------------------- small things
def hood_open(seed, col):
    """the hood as if a head were in it: for pulling it off and on. 0,0,0 = middle of the head's lower side"""
    t = Thing('red_hood_open', seed); t.bone('head', 'root', (0, 0, 0)); t.bone('body', 'root', (0, 0, 0)); M.hood(t, col, '')
    for k, q in t.bones.items(): q['pivot'][1] -= 24 if k not in ('head', 'body') else 0
    for q in t.boxes: q['frm'][1] -= 24
    return done(t, what='red hood in the hands, open downwards')


def hood_lying(seed, col):
    t = Thing('red_hood_lying', seed); p = P_cloth(col); t.box('fold_a', 'root', (-3.5, 0, -3), (7, 1.5, 6), p); t.box('fold_b', 'root', (-2.5, 1.5, -2.5), (5, 1, 4), p); t.box('cape_edge', 'root', (-5, 0, -1), (10, 1, 5), p, .03); t.bone('tail', 'root', (3, .5, -2), (0, 35, 0), 'tail of the hood'); t.box('tail', 'tail', (3, 0, -2.5), (7, .5, 1), p, .02)
    return done(t, what='red hood lying in a hand or on the ground, 0,0,0 = middle of its underside')


def only_head(t0, name, seed, sp, crownpiece=False):
    """the king's helmet with the crown for itself: 0,0,0 = middle of its lower edge"""
    t = Thing(name, seed); t.bone('head', 'root', (0, 0, 0)); t.bone('body', 'root', (0, 0, 0)); M.helmet(t, sp, sp['hat'])
    if sp.get('crown'): M.crown(t)
    t.boxes = [b for b in t.boxes if b['bone'] != 'cape' and b['tag'] != 'crown_piece']
    if not sp.get('crown'): pass
    for k, q in t.bones.items(): q['pivot'][1] -= 24 if k not in ('head', 'body') else 0
    for q in t.boxes: q['frm'][1] -= 24; q['tag'] = ''
    return done(t, what='helmet for itself, open below')


def crown_piece(seed):
    t = Thing('crown_piece', seed); t0 = Thing('x', seed); t0.bone('cap', 'root', (0, 0, 0)); M.crown(t0); b = next(b for b in t0.boxes if b['tag'] == 'crown_piece')
    def lily(S):
        S.base('#edbd45', BRASS, amp=.08); S.wear('#fbe597', .7, .5); a = S.x; r = np.floor((2.5 - S.y) * 2); S.a = (S.f > 3) & (np.abs(a) < .5) | (S.f < 4) & ((np.abs(a) < .5) | (r == 2) | (r == 1) & (np.abs(a) > 1))
    t.box('lily', 'root', (-1.25, 0, -.25), (2.5, 2.5, .5), lily, .10); t.box('rim_bit', 'root', (-1.25, -.75, -.25), (2, 1, .5), lambda S: S.base('#e2ae38', BRASS, amp=.1), .10); return done(t, what='the lily struck off the crown; spins when it flies')


def cloak_over(seed, col):
    """brown cloak drawn over a man in armour who lies on his back, head at -z; 0,0,0 = ground under his hip. covers breast to shins; face free"""
    t = Thing('cloak_over_man', seed); c = C(col)
    def p(S): S.base(c, CLOTH, amp=.16, grain=.10); w = S.n(4, 60) * 4 - 2; S.fold(((S.x + .35 * S.z + w + 40) % 4.2) - 2, S.f < 5, .8); S.fold(((S.z - .5 * np.abs(S.x) + w + 60) % 6.5) - 3, S.f == TOP, .7); S.mul((S.f < 4) & (S.y < .6), .7); S.wear(c * 1.35, .4, .4); S.spots(MUD, .7, .36, 3, 71)
    t.box('cloak_low', 'root', (-11, 0, -11), (22, 1.5, 21), p); t.box('cloak_body', 'root', (-9.5, 1.5, -11.5), (19, 6.5, 12), p); t.box('cloak_breast', 'root', (-5, 8, -11), (10, 1.5, 9), p); t.box('cloak_legs', 'root', (-6, 1.5, .5), (12, 5.5, 9), p)
    return done(t, what='grow it from the feet or from the shoulders with scale z over .8 s; while it is drawn use cloth.png as a grid 24 x 30 px')


def cloak_cloth(col, seed):
    W, H = 48, 60; y, x = np.mgrid[0:H, 0:W]; n = lambda s, k, q=1.: noise(x.ravel() * 1., y.ravel() * q, np.zeros(W * H), s, k).reshape(H, W); a = C(col)[None, None] * (1 + .3 * (n(7, seed) - .5) + .22 * (n(2.2, seed + 1, .15) - .5) + .06 * (n(.8, seed + 2) - .5))[..., None]
    d = n(6, seed + 3) + (H - y) / H * .25; a = np.where((d < .42)[..., None], a * .45 + C(MUD) * .55, a); o = np.zeros((H, W, 4), np.uint8); o[..., :3] = np.clip(a, 0, 255); o[..., 3] = 255; return o
