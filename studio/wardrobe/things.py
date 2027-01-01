"""Weapons, flag and things in the hand, 1863. 1 inch = 0.47 pixel (a man of 68 inches is 32 pixels).
Weapons: 0,0,0 is the middle of the right hand; +z = muzzle / point, +y = upper side."""
import numpy as np
from castlib import *
from men import leather, brass, steel, tin, canteen_boxes, DUST, BRASS_C, STEEL_C, TIN_C, cap as cap_boxes

WALNUT = '#5a3b25'


def musket(name, kind, seed):
    """rifle-musket: Springfield 1861 (56 in, bright iron) or Enfield 1853 (55 in, blued, brass ends). Butt -z, muzzle +z"""
    t = Thing(name, seed); bright = kind == 'springfield'; L_ = 26.5 if bright else 26.0; zb = -6.5; zm = zb + L_
    bc = STEEL_C if bright else '#4b5057'; end = steel if bright else brass
    t.bone('hammer', 'root', (0, 1.5, 1.0), note='back rx -35 = cocked, 0 = down'); t.bone('ramrod', 'root', (0, 0, 0), note='.move z = out of its pipe; to load take it out, turn it, push it into the barrel; 19 px long')
    def wood(S): S.base(WALNUT, WOOD, amp=.16, grain=.08); S.mul(np.abs(((S.y * 1.3 + S.n(5, 7) * 3) % 1.0) - .5) < .14, .82); S.wear('#8a6238', .45, .45)
    def barrel(S): S.base(bc, STEEL, amp=.05, grain=.05); S.mul((S.z > zm - 1) & (S.r(3) < .6), .6); S.mix((S.z < 5) & (S.r(4) < .3), '#2c2926', .5)
    t.box('stock_butt', 'root', (-.5, -3, zb), (1, 3, 2.5), wood); t.box('stock_comb', 'root', (-.5, -2, zb + 2.5), (1, 2.5, 2.5), wood); t.box('butt_plate', 'root', (-.5, -3, zb - .5), (1, 3, .5), end, .02)
    t.box('stock_wrist', 'root', (-.5, -.5, zb + 5), (1, 1.5, 2), wood); t.box('stock_lock', 'root', (-.5, -.5, .5), (1, 1.5, 4), wood, .12); t.box('stock_fore', 'root', (-.5, -.0, 4.5), (1, 1, zm - 1.5 - 4.5), wood)
    t.box('barrel', 'root', (-.5, 1, 1.5), (1, 1, zm - 1.5), barrel, -.08)
    t.box('muzzle_hole', 'root', (-.25, 1.25, zm - .08), (.5, .5, .0 + .5), lambda S: S.base('#0c0b0b', STEEL, amp=0), -.12)
    t.box('lock_plate', 'root', (-1, 0, .5), (.5, 1, 3.5), steel); t.box('hammer', 'hammer', (-1, 1, .5), (.5, 1.5, .5), steel); t.box('hammer_nose', 'hammer', (-1, 2, 1), (.5, .5, 1), steel, .02)
    t.box('trigger_guard', 'root', (-.25, -1.5, 0), (.5, .5, 3), end); t.box('trigger_guard_a', 'root', (-.25, -1, 0), (.5, .5, .5), end); t.box('trigger_guard_b', 'root', (-.25, -1, 2.5), (.5, .5, .5), end)
    for n, z in enumerate((7.5, 12.5, 17)): t.box('band_%d' % n, 'root', (-.5, 0, z), (1, 2, .5), steel if bright else (lambda S: S.base('#474a50', STEEL)), .14)
    t.box('nose_cap', 'root', (-.5, 0, zm - 1.5 - .5), (1, 1, .5), end, .05); t.box('sight_front', 'root', (-.25, 2, zm - 1.5), (.5, .5, .5), steel, -.05); t.box('sight_back', 'root', (-.5, 2, 4), (1, .5, .5), steel, -.05)
    t.box('ramrod', 'ramrod', (-.25, -.5, zm - 19), (.5, .5, 19), steel, -.04, 'ramrod')
    t.box('sling', 'root', (-.25, -1.5, 2.5), (.5, .5, 11), leather('#5a4030', '#8a6a48') if not bright else leather(), -.02, 'sling')
    t.info = dict(what=('US rifle-musket Springfield 1861, calibre .58, 56 in' if bright else 'rifle-musket Enfield 1853, calibre .577, 55 in'), length_px=L_, muzzle=[0, 1.5, zm], right_hand=[0, 0, 0], left_hand=[0, .3, 9.5], cone_flash=[-.75, 2, 2.0], bayonet_at=[0, 1.5, zm - 1.5]); t.sheets(); return t


def bayonet(seed):
    """socket bayonet, blade 18 in; 0,0,0 = middle of the barrel where the socket's back edge sits when it is fixed; +z = point"""
    t = Thing('bayonet_socket', seed)
    t.box('socket', 'root', (-.75, -.75, 0), (1.5, 1.5, 2), steel, .02); t.box('ring', 'root', (-.75, -.75, .75), (1.5, 1.5, .5), lambda S: (steel(S), S.mul(S.f < 6, .78)), .10)
    t.box('elbow', 'root', (-1.75, -.25, 1.5), (1.5, .5, .5), steel)
    def bl(S): S.base('#a4aaad', STEEL, amp=.04, grain=.05); S.mul((S.f == R) & (S.j == 0), .78)
    t.box('blade_a', 'root', (-1.75, -.5, 2), (.5, 1, 6.5), bl); t.box('blade_b', 'root', (-1.75, -.25, 8.5), (.5, .5, 2), bl)
    t.info = dict(what='US socket bayonet, triangular blade 18 in, on the right side of the barrel', length_px=10.5, fix='slip it over the muzzle with the blade up (rz -90), push back 1.5 px, turn rz to 0 = locked'); t.sheets(); return t


def sword(seed):
    """Chamberlain's own: staff and field officer's sword 1850, brass openwork guard, slightly curved blade 1 in wide"""
    t = Thing('sword_officer_1850', seed)
    def bl(S): S.base('#b4babc', STEEL, amp=.04, grain=.03); S.mul((np.isin(S.f, (R, L))) & (S.j == 1), .82)
    t.box('grip', 'root', (-.5, -.5, -1.5), (1, 1, 3), lambda S: (S.base('#2a2420', LEATHER, amp=.1), S.mix((S.z * 2).astype(int) % 2 == 0, '#a08446', .55))); t.box('pommel', 'root', (-.5, -.5, -2.5), (1, 1.5, 1), brass, .05)
    def guard(S): S.base('#b8913f', BRASS, amp=.1); S.mix(np.isin(S.f, (F, B)) & (S.edge() > 0) & (S.r(3) < .45), '#3a2c18', .8)
    t.box('guard', 'root', (-1.5, -1.5, 1.5), (3, 3, .5), guard); t.box('knuckle_bow_a', 'root', (-.25, -1.75, -1.5), (.5, .5, 3), brass); t.box('knuckle_bow_b', 'root', (-.25, -1.5, -2.25), (.5, 1, .5), brass)
    for n, (z, l, y) in enumerate(((2, 5.5, 0), (7.5, 5, .12), (12.5, 3, .32))): t.box('blade_%d' % n, 'root', (-.25, -.5 + y, z), (.5, 1, l), bl, .06 - .01 * n)
    t.box('blade_tip', 'root', (-.25, .35, 15.5), (.5, .5, 1), bl, .03)
    t.info = dict(what='sword of a staff and field officer, model 1850 (his own is kept in Bangor): blade about 32 in', length_px=19, edge='down (-y), the blade curves up', right_hand=[0, 0, 0]); t.sheets(); return t


def flag(seed):
    """the national colour of the 20th Maine: silk, 13 stripes, 34 gold stars in two ovals and four corners, gold fringe on three sides"""
    W, H = 73, 65; im = np.zeros((H + 4, W + 3, 4), np.uint8); r = np.random.default_rng(seed); y, x = np.mgrid[0:H, 0:W]
    red, cream, blue, gold = C('#a5323a'), C('#d9cda9'), C('#28325c'), C('#c9a24a'); a = np.where((y // 5 % 2 == 0)[..., None], red, cream)
    can = (y < 35) & (x < 25); a = np.where(can[..., None], blue, a); nn = noise(x.ravel() / 1., y.ravel() / 1., np.zeros(W * H), 5, 3).reshape(H, W); n2 = noise(x.ravel() * 1., y.ravel() * .12, np.zeros(W * H), 1.5, 4).reshape(H, W)
    a = a * (1 + .16 * (nn - .5) + .14 * (n2 - .5) + .05 * (r.random((H, W)) - .5))[..., None]; stars = []
    for cx, cy, rx, ry, n, o in ((12, 17, 9.6, 14.0, 18, .5), (12, 17, 5.4, 8.6, 12, 0)):
        # equal steps along the oval
        th = np.linspace(0, 2 * np.pi, 2001); px, py = cx + rx * np.sin(th), cy - ry * np.cos(th); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(px), np.diff(py)))]); s /= s[-1]
        for k in range(n): q = np.interp(((k + o) / n) % 1, s, th); stars.append((cx + rx * np.sin(q), cy - ry * np.cos(q)))
    stars += [(1.5, 1.5), (22.5, 1.5), (1.5, 32.5), (22.5, 32.5)]
    for sx, sy in stars:
        i, j = int(round(sx)), int(round(sy))
        for dx, dy, k in ((0, 0, 1), (-1, 0, .55), (1, 0, .55), (0, -1, .55)):
            if 0 <= i + dx < 25 and 0 <= j + dy < 35: a[j + dy, i + dx] = a[j + dy, i + dx] * (1 - k) + gold * (1.08 if k == 1 else 1) * k
    al = np.ones((H, W), bool); edge = W - 1 - (np.interp(np.arange(H), [0, 8, 14, 22, 27, 36, 44, 50, 57, 64], [2, 1, 5, 2, 9, 3, 12, 4, 7, 3]) + r.integers(0, 2, H)); al &= x <= edge[:, None]
    for y0, x0, l in ((13, 52, 20), (27, 46, 26), (43, 50, 22), (55, 58, 14)): al[y0, x0:] = False; al[y0 + 1, x0 + 7:] = False
    for hx, hy, q in ((40, 9, 1), (33, 30, 1), (52, 37, 1.4), (18, 47, 1), (62, 20, 1.2), (28, 56, 1), (15, 24, .7)): al &= ~(np.hypot(x - hx, y - hy) < q)
    near = ~al; near = near | np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1); a = np.where((near & al)[..., None], a * .8, a); a = a * .93 + np.array([140, 122, 90]) * .07
    im[2:2 + H, :W, :3] = np.clip(a, 0, 255); im[2:2 + H, :W, 3] = al * 255
    fr = lambda n: (gold[None, :] * (.62 + .5 * r.random(n))[:, None])
    top = W - 6; im[0:2, :top, :3] = np.stack([fr(top)] * 2); im[0:2, :top, 3] = 255; im[H + 2:H + 4, :W - 10, :3] = np.stack([fr(W - 10)] * 2); im[H + 2:H + 4, :W - 10, 3] = (r.random((2, W - 10)) < .9) * 255
    for j in range(H):
        if edge[j] > W - 5: im[2 + j, W - 1:W + 2, :3] = fr(1)[0]; im[2 + j, int(edge[j]) + 1:int(edge[j]) + 3, 3] = 255; im[2 + j, int(edge[j]) + 1:int(edge[j]) + 3, :3] = fr(1)[0]
    # staff 9 ft 10 in = 55.5 px
    t = Thing('flag_staff', seed)
    def ash(S): S.base('#7c5a35', WOOD, amp=.12); S.mul(np.abs((S.y * .4 + S.n(3, 7) * 2) % 1 - .5) < .1, .85); S.spots('#3f2f20', .4, .38, 3, 71)
    t.box('staff', 'root', (-.5, 0, -.5), (1, 52, 1), ash); t.box('ferrule', 'root', (-.5, 0, -.5), (1, 2, 1), brass, .08); t.box('spear_socket', 'root', (-.5, 51, -.5), (1, 1.5, 1), brass, .12)
    t.box('spear_a', 'root', (-1, 52.5, -.25), (2, 1, .5), brass); t.box('spear_b', 'root', (-.5, 53.5, -.25), (1, 2, .5), brass)
    def cord(S): S.base('#d8d6cf', SILK); S.mix((S.y * 2).astype(int) % 2 == 0, '#2f4a86', .9)
    t.box('cord', 'root', (-.5, 47, .5), (.5, 4.5, .5), cord); t.box('tassel_a', 'root', (-.75, 44.5, .5), (1, 2.5, 1), cord); t.box('tassel_b', 'root', (.25, 45.5, .5), (1, 2, 1), cord)
    t.info = dict(what='staff 9 ft 10 in with spear, cord and two tassels of blue and white silk', cloth=dict(size_px=[(W + 3) / 2, (H + 4) / 2], picture='flag_cloth.png', at='upper inner corner at x .5 y 51 (side of the staff); hangs or flies away from the staff', fringe='1 px, gold, on three sides'), hand=[0, 24, 0])
    t.sheets(); t.cloth = im; return t


def canteen(kind, name, seed):
    t = Thing(name, seed); canteen_boxes(t, kind, 'root', (-.75, -1.75, -1.75), '')
    t.box('strap_a', 'root', (-.25, 0, -2.25), (.5, 3, .5), lambda S: S.base('#b9b09a', CLOTH)); t.box('strap_b', 'root', (-.25, 0, 1.75), (.5, 3, .5), lambda S: S.base('#b9b09a', CLOTH))
    t.info = dict(what='0,0,0 = middle of the disc; mouth up (+y); to drink turn it till the mouth points at his lips'); t.sheets(); return t


def cartridge(seed):
    t = Thing('cartridge_paper', seed)
    def p(S): S.base('#d6c8a6', PAPER, amp=.12); S.mul(np.isin(S.f, (TOP, BOT)), .8); S.mul((S.f < 4) & (S.y < -1), .88)
    t.box('paper', 'root', (-.5, -1.5, -.5), (1, 2.5, 1), p); t.box('tail', 'root', (-.5, 1, -.25), (1, .5, .5), p); t.info = dict(what='paper cartridge: he bites off the tail, pours, pushes the ball down with the ramrod'); t.sheets(); return t


def blanket_dead(name, col, stripe, seed, shoes=True):
    """a man under his blanket, on his back, head at -z, feet at +z; 34 px long. Nothing of the body is seen but the soles"""
    t = Thing(name, seed); c = C(col)
    def p(S):
        S.base(c, CLOTH, amp=.16, grain=.10); w = S.n(4, 60) * 4 - 2; S.fold(((S.x + .35 * S.z + w + 40) % 4.2) - 2, S.f < 5, .8); S.fold(((S.z - .5 * np.abs(S.x) + w + 60) % 7.5) - 3.5, S.f == TOP, .7)
        S.mix((S.f < 5) & ((np.abs(S.z - 9.5) < .8) | (np.abs(S.z + 13.0) < .8)), stripe, .85); S.mul((S.f < 4) & (S.y < .6), .7); S.wear(c * 1.3, .4, .4); S.spots(DUST, .45, .42, 3, 71)
    t.box('blanket_low', 'root', (-6, 0, -17), (12, 1, 31), p); t.box('blanket_body', 'root', (-4.5, 1, -8.5), (9, 3, 11), p); t.box('blanket_legs', 'root', (-4, 1, 2.5), (8, 2.5, 10), p); t.box('blanket_head', 'root', (-3.5, 1, -16), (7, 4.5, 7), p); t.box('blanket_feet', 'root', (-3.5, 1, 11), (7, 4, 2.5), p)
    if shoes:
        def so(S): S.base('#3a2f27', LEATHER, amp=.16); S.wear('#7a664c', .5, .5); S.dirt(DUST, 0, 5, .5)
        t.box('sole_r', 'root', (-3.25, 1, 13.5), (2.5, 4, 1), so); t.box('sole_l', 'root', (.75, 1, 13.5), (2.5, 4, 1), so)
    t.info = dict(what='cap lies at 0, 4, -3 (on the breast)'); t.sheets(); return t


def cap_alone(sp, seed):
    """the forage cap for itself (lying in leaves, in the hand, on a blanket): 0,0,0 = middle of its lower edge"""
    t = Thing('forage_cap', seed); t.bone('head', 'root', (0, 0, 0)); cap_boxes(t, sp)
    for b in t.bones.values(): b['pivot'][1] -= 30
    del t.bones['head']; t.bones['cap']['parent'] = 'root'
    for b in t.boxes: b['frm'][1] -= 30; b['tag'] = ''
    def under(S): S.base('#1a1714', CLOTH)
    t.box('cap_inside', 'cap', (-4.5, -.0, -4.5), (9, .5, 9), under, .1); t.info = dict(what='forage cap with the red cross of the First Division, Fifth Corps'); t.sheets(); return t
