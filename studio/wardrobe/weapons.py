"""The common things: weapons, shields, guns, tanks, camp, flags, horses. Held: 0,0,0 in the right fist, +z to the point or muzzle, -y the edge or underside; shields: 0,0,0 in the left fist, front +z. Standing: 0,0,0 on the ground, front +z.
Big things are built small and carry a scale."""
import json, os
import numpy as np
from castlib import *
import things as T1, things_medieval as T2, medieval as M
from men import leather, brass
from medieval import steel
from things_medieval import wood
from dress import stuff, metal, GOLD, WHITE, RED, across

IRON, DARK, WALNUT, ASH = '#a9b0b5', '#3c4043', '#5f3f27', '#8a6840'
ALL = {}
def thing(*names):
    def reg(f): [ALL.__setitem__(n, f) for n in names]; return f
    return reg
def bar(t, z0, z1, w, h, p, y=0, x=0, g=0, bone='root'):
    if z1 - z0 > 40: bar(t, z0, z0 + 35, w, h, p, y, x, g, bone); z0 += 35
    t.box(f'b{t.k}', bone, (x - w / 2, y - h / 2, z0), (w, h, z1 - z0), p, g)
def box(t, o, s, p, g=0, bone='root'): t.box(f'b{t.k}', bone, o, s, p, g)
def post(t, y0, y1, w, p, x=0, z=0, g=0, d=None): box(t, (x - w / 2, y0, z - (d or w) / 2), (w, y1 - y0, d or w), p, g)
blade = lambda c='#c3c9cd', r=0: lambda S: (steel(c, r)(S), S.mix(np.isin(S.f, (R, L)) & (S.j == S.fh - 1), '#eef1f2', .6), S.mul(np.isin(S.f, (R, L)) & (S.j == 1), .88))
flat = lambda c, a=.12, m=STEEL: lambda S: (S.base(c, m, amp=a, grain=.06), S.wear(C(c) * 1.5, .35, .3), S.spots(M.MUD2, .25, .34, 3, 71))


# ---------------------------------------------------------------- swords and long weapons
def sword(t, l, w=1.5, grip=3, guard=4, gold='#8d9296', gr='#4a3321', bl='#c3c9cd', curve=0, single=0):
    bar(t, -grip / 2, grip / 2, 1, 1, leather(gr), g=-.02); bar(t, -grip / 2 - 1, -grip / 2, 1, 1.5, metal(gold), g=.05); box(t, (-.5, -guard / 2, grip / 2), (1, guard, .5), metal(gold), .04); n = 4 if curve else 2; z = grip / 2 + .5
    for i in range(n): a = l * (1 - (.14 if not curve else 0)) / n; a = round(a * 2) / 2; bar(t, z, z + a, .5, w if i < n - 1 or curve else w - .5, blade(bl), y=curve * (i / n) ** 2, g=.03 - .006 * i); z += a
    bar(t, z, z + 1.5, .5, .5, blade(bl), y=curve * 1.05 - (.25 if single else 0))
@thing('gladius')
def _(t): sword(t, 10.5, 2, 2.5, 2.5, '#b8935a', '#d8cdb0')
@thing('longsword')
def _(t): sword(t, 17, 1.5, 3.5, 6)
@thing('sword_viking')
def _(t): sword(t, 14.5, 2, 2.5, 3, '#a8803a')
@thing('sword_celtic')
def _(t): sword(t, 15, 2, 2.5, 2.5, '#b8935a')
@thing('dagger')
def _(t): sword(t, 5, 1, 2, 2)
@thing('scimitar')
def _(t): sword(t, 15, 1.5, 2.5, 3.5, GOLD, '#26221f', curve=2.5, single=1)
@thing('katana')
def _(t): sword(t, 15, 1, 5, 2.5, '#3a3230', '#26324a', '#d3d8da', curve=1.5, single=1)
@thing('saber')
def _(t): sword(t, 15.5, 1, 3, 2.5, GOLD, '#26221f', curve=1.5, single=1); box(t, (-.25, -1.75, -1.5), (.5, .5, 3.5), brass)
@thing('spear')
def _(t): bar(t, -15, 21, 1, 1, wood(ASH)); bar(t, 20, 22, 1.5, 1.5, metal('#8d9296')); bar(t, 22, 25, .5, 2, blade()); bar(t, 25, 27, .5, 1, blade()); bar(t, -16, -15, .5, .5, metal('#8d9296'))
@thing('spear_zulu')
def _(t): bar(t, -6, 9, 1, 1, wood('#6b4a2c')); bar(t, 8, 10, 1.5, 1.5, leather('#a08a5a')); bar(t, 10, 17, .5, 2, blade()); bar(t, 17, 18.5, .5, 1, blade())
@thing('pilum')
def _(t): bar(t, -14, 8, 1, 1, wood(ASH)); box(t, (-1, -1, 7), (2, 2, 3), wood('#6b4a2c')); bar(t, 10, 22, .5, .5, metal('#8d9296')); bar(t, 22, 24, 1, 1, metal('#a9b0b5'))
@thing('yari')
def _(t): bar(t, -16, 24, 1, 1, leather('#3a2420', '#7a4a3a')); bar(t, 21, 24, 1.5, 1.5, metal(GOLD)); bar(t, 24, 30, .5, 1, blade('#d3d8da')); bar(t, 30, 31, .5, .5, blade())
@thing('halberd')
def _(t): bar(t, -16, 20, 1, 1, wood('#6b4a2c')); box(t, (-.25, -5, 16), (.5, 4.5, 5), blade()); box(t, (-.25, -5.5, 15), (.5, 1, 7), blade(), .02); box(t, (-.25, .5, 17.5), (.5, 3, 1.5), blade()); bar(t, 20, 25, .5, 1, blade()); bar(t, 25, 27, .5, .5, blade()); bar(t, 14, 20, 1.5, .5, metal('#8d9296'))
@thing('pike')
def _(t): bar(t, -24, 46, 1, 1, wood(ASH)); bar(t, 42, 47, 1.5, .5, metal('#8d9296')); bar(t, 47, 50, .5, 1, blade())
@thing('axe_danish')
def _(t): bar(t, -10, 18, 1, 1, wood('#7a5733')); box(t, (-.75, -1, 14), (1.5, 2, 2), metal('#7e868b')); box(t, (-.25, -4, 13.5), (.5, 3, 3.5), blade()); box(t, (-.25, -5.5, 12), (.5, 2, 6.5), blade(), .03)
@thing('axe_small')
def _(t): bar(t, -3.5, 9, 1, 1, wood('#7a5733')); box(t, (-.75, -1, 6.5), (1.5, 2, 2), metal('#7e868b')); box(t, (-.25, -3.5, 6), (.5, 2.5, 3.5), blade())
@thing('mace')
def _(t): bar(t, -3.5, 9, 1, 1, wood('#6b4a2c')); box(t, (-1.5, -1.5, 9), (3, 3, 3), steel('#8d9296', .2)); box(t, (-2, -.5, 9.5), (4, 1, 2), steel('#8d9296')); box(t, (-.5, -2, 9.5), (1, 4, 2), steel('#8d9296'))
@thing('lance')
def _(t): return T2.lance('lance', 5)
@thing('long_axe')
def _(t): return T2.long_axe('long_axe', 6)
@thing('mallet')
def _(t): return T2.mallet(7)
@thing('longbow')
def _(t): return T2.longbow('longbow', 8)
@thing('mongol_bow')
def _(t):
    t = T2.longbow('mongol_bow', 9, '#7a3f28')
    for n, s in (('up', 1), ('low', -1)): t.box('tip_' + n, n + '_4', (-.5, 14.5 if s > 0 else -16.5, -.5), (1, 2, 2), wood('#d8cdb0'), .02)
    return t
@thing('arrow')
def _(t): return T2.arrow('arrow', 10)
@thing('stake')
def _(t): return T2.stake(11)
@thing('crossbow')
def _(t): bar(t, -7, 11, 1, 1.5, wood(WALNUT)); [box(t, o, s, p) for o, s, p in (((-7, .5, 9), (14, 1, 1), steel('#6d757a')), ((-7, .75, 7.5), (14, .5, .5), flat('#d9d2be', m=CLOTH)), ((-.5, .5, 2), (1, .5, 6), flat('#d9d2be', m=WOOD)))]; box(t, (-.25, -2.5, 0), (.5, 2, 2), metal('#6d757a')); box(t, (-1.5, -.5, 11), (3, .5, 2), metal('#6d757a'))


# ---------------------------------------------------------------- shields: painted on a board, see-through outside the shape
def board(t, w, h, paint, shape, z=1, y=0, back='#7a5733'):
    def p(S): paint(S); S.base(back, WOOD, S.f == B, amp=.15); m = shape(S.x, S.y - y); S.mul((S.f == F) & m & ~(shape(S.x * 1.14, (S.y - y) * 1.14)), .62); S.a = m
    t.box('board', 'root', (-w / 2, y - h / 2, z), (w, h, .5), p); t.box('board_b', 'root', (-w / 2, y - h / 2, z + .5), (w, h, .5), p, 0)
boss = lambda t, z=2, y=0, c='#a9b0b5', s=3: (box(t, (-s / 2, y - s / 2, z), (s, s, .5), steel(c, .2)), box(t, (-s / 2 + .5, y - s / 2 + .5, z + .5), (s - 1, s - 1, .5), steel(c, .2)))
disc = lambda r: lambda x, y: np.hypot(x, y) < r
@thing('round_shield')
def _(t): board(t, 15, 15, lambda S: (S.base('#8c3a2c', WOOD, amp=.14), S.base('#c9a24a', WOOD, (S.x > 0) == (S.y > 0), amp=.14), S.mul((S.i % 5 == 0) & (S.f == F), .8)), disc(7.6)); boss(t)
@thing('hoplite_shield')
def _(t): board(t, 16, 16, lambda S: (S.base('#b5803a', BRASS, amp=.1), S.base('#a3262a', CLOTH, np.hypot(S.x, S.y) < 6, amp=.08), S.base('#e2dac6', CLOTH, (S.f == F) & (np.abs(S.y - 3.2 + np.abs(S.x) * 1.7) < 1.1) & (np.abs(S.x) < 4), amp=.06)), disc(8.1))
@thing('scutum')
def _(t):
    def p(S):
        S.base('#9c2a26', WOOD, amp=.12); a = S.x + (S.bx if hasattr(S, 'bx') else 0); S.base(GOLD, BRASS, (np.abs(np.abs(S.y) - 9) < .6) | (np.abs(S.y) < .5) & (np.abs(S.x) > 2) | (np.abs(np.abs(S.x) - np.abs(S.y) * .55) < .5) & (np.abs(S.y) < 7), amp=.1); S.base('#7a5733', WOOD, S.f == B, amp=.14)
    box(t, (-3, -9.5, 1.5), (6, 19, 1), p); [(t.bone('side_' + n, 'root', (s * 3, 0, 2), (0, s * 28, 0)), box(t, (3 if s > 0 else -7, -9.5, 1.5), (4, 19, 1), p, -.01, 'side_' + n)) for n, s in (('l', 1), ('r', -1))]; boss(t, 2.5, 0, '#c9a24a')
@thing('kite_shield')
def _(t): board(t, 11, 23, lambda S: (S.base('#d8cfba', WOOD, amp=.12), S.base('#27477a', WOOD, (np.abs(S.x) < 1) | (np.abs(S.y - .5) < 1), amp=.1)), lambda x, y: np.where(y > 3, np.hypot(x / 5.6, (y - 3) / 8) < 1, np.abs(x) < 5.6 * np.clip((y + 12) / 15, 0, 1) ** .7), y=-3); boss(t, c='#8d9296')
@thing('zulu_shield')
def _(t): board(t, 12, 24, lambda S: (S.base('#d9d2c2', HAIR, amp=.14), S.base('#2f2622', HAIR, S.n(5, 3) > .52, amp=.14), S.mix((np.abs(np.abs(S.x) - 1.2) < .5) & ((S.y + 40) % 2 < 1), '#f0e9da', .9)), lambda x, y: np.hypot(x / 6.1, y / 12.1) < 1); post(t, -15, 15, 1, wood('#6b4a2c'), z=.5)
@thing('wicker_shield')
def _(t): board(t, 13, 22, lambda S: (S.base('#b09458', WOOD, amp=.12), S.mul((S.i // 2 + S.j // 2) % 2 == 0, .72), S.base('#6d3a78', LEATHER, (np.abs(S.x) > 5.5) | (np.abs(S.y) > 10), amp=.1)), lambda x, y: np.abs(x) < 7)
@thing('buckler')
def _(t): return T2.buckler(12)


# ---------------------------------------------------------------- guns
RIFLES = dict(rifle_mauser=(23, 1, '#6b4426', 0), rifle_enfield=(21, 1, '#6b4a2c', 2), rifle_lebel=(24, 1, '#5f3f27', 0), rifle_mosin=(23.5, 1, '#8a5a33', 1.5), rifle_arisaka=(23.5, 1, '#8a5a33', 0), rifle_garand=(20.5, 0, '#6b4426', 0), rifle_old=(23, 0, '#5f3f27', 0), rifle_m16=(18.5, 0, '#26282a', 3))
def rifle(t, n, knife):
    L_, bolt, w, mag = RIFLES[n]; zb = -6.5; zm = zb + L_; black = n == 'rifle_m16'; p = wood(w) if not black else flat(w); m = flat(DARK, .08)
    box(t, (-.5, -3, zb), (1, 3, 2.5), p); box(t, (-.5, -2, zb + 2.5), (1, 2.5, 2.5), p); box(t, (-.5, -3, zb - .5), (1, 3, .5), m, .02); box(t, (-.5, -.5, -1.5), (1, 1.5, 2), p); box(t, (-.5, -.5, .5), (1, 1.5, 5), p, .1); e = zm - (1.5 if n in ('rifle_enfield',) else 4); bar(t, 5.5, e, 1, 1, p, .5)
    bar(t, .5, zm, 1, 1, m, 1.5, g=-.1); [bar(t, z, z + .5, 1, 2, m, 1, g=.12) for z in (10, e - 1)]; box(t, (-.25, 2, zm - 1.5), (.5, 1, .5), m, -.05); box(t, (-.5, 2, 3.5), (1, .5, 1), m); box(t, (-.25, -1.5, .5), (.5, .5, 2.5), m)
    if bolt: box(t, (-1.5, 1, .5), (1.5, .5, .5), steel('#a9b0b5'))
    if mag: box(t, (-.5, -.5 - mag, 3), (1, mag, 2), m)
    if black: box(t, (-.5, 3, 0), (1, .5, 4), m); box(t, (-.5, 2, 0), (1, 1, .5), m); box(t, (-.5, 2, 3.5), (1, 1, .5), m); box(t, (-.5, -3, -.5), (1, 2.5, 1), p)
    else: box(t, (-.25, -1, 3), (.5, 1, 9), leather('#4a3321'), -.03)
    if knife: thin = n in ('rifle_mosin', 'rifle_lebel'); bar(t, zm - 2.5, zm, .5, 1, wood('#5f3f27') if not thin else m, .25); bar(t, zm - .5, zm, 1, 2, steel('#8d9296'), .75, g=-.02); bar(t, zm, zm + (8 if not black else 5), .5, .5 if thin else 1, blade('#c3c9cd'), .25, g=-.03); thin or bar(t, zm + 8 if not black else zm + 5, zm + (9 if not black else 6), .5, .5, blade(), .25)
    t.muzzle = [0, 1.5, zm]
for k in RIFLES: ALL[k] = lambda t, k=k: rifle(t, k, 0); ALL[k + '_bayonet'] = lambda t, k=k: rifle(t, k, 1)
def musket(t, knife):
    t = T1.musket('musket', 'springfield', 61); zm = -6.5 + 26.5
    if knife: bar(t, zm - 2, zm, 1.5, 1.5, steel('#8d9296'), 1.5, g=.03); bar(t, zm - .5, zm, 1.5, .5, steel('#8d9296'), 1.5, -1); bar(t, zm, zm + 7, .5, 1, blade(), 1.5, -1.5); bar(t, zm + 7, zm + 9, .5, .5, blade(), 1.5, -1.5)
    t.muzzle = [0, 1.5, zm]; return t
ALL['musket'] = lambda t: musket(t, 0); ALL['musket_bayonet'] = lambda t: musket(t, 1)
@thing('smg', 'smg_american')
def _(t): m = flat(DARK, .08); w = wood('#7a4a28'); box(t, (-.5, -3, -7), (1, 2.5, 3), w); box(t, (-.5, -1.5, -4), (1, 1.5, 2.5), w); box(t, (-.5, -2.5, -.5), (1, 2.5, 1), w); box(t, (-.5, 0, -2), (1, 1.5, 7), m, .1); box(t, (-.5, -4, 2.5), (1, 4, 1.5), m); bar(t, 5, 11, 1, 1, m, .75, g=-.1); box(t, (-.5, -1.5, 6), (1, 2, 2.5), w); bar(t, 11, 12, 1, 1, m, .75)
@thing('smg_german')
def _(t): m = flat(DARK, .08); box(t, (-.5, -2.5, -7), (1, 2, .5), m); box(t, (-.25, -1, -6.5), (.5, .5, 5), m); box(t, (-.5, -2.5, -.5), (1, 2.5, 1), flat('#3a2a20')); box(t, (-.5, -.5, -1.5), (1, 2, 7), m, .05); box(t, (-.5, -5, 3), (1, 4.5, 1), m); bar(t, 5.5, 10.5, .5, .5, m, .75, g=.1)
@thing('smg_soviet')
def _(t):
    m = flat(DARK, .08); w = wood('#8a5a33'); box(t, (-.5, -3, -7), (1, 3, 3), w); box(t, (-.5, -1.5, -4), (1, 2, 7), w, .05); bar(t, -1, 12, 1, 1, lambda S: (m(S), S.mul((S.f < 4) & (S.z > 5) & (S.i % 3 == 1), .4)), 1, g=.05)
    def d(S): m(S); S.a = (S.f < 4) | True
    box(t, (-1, -4, 2.5), (2, 3.5, 3.5), d); box(t, (-1, -4.5, 3), (2, 4.5, 2.5), d, -.02)
@thing('smg_british')
def _(t): m = flat('#4a4c48', .08); box(t, (-.5, -2.5, -7), (1, 3, .5), m); box(t, (-.25, -.5, -6.5), (.5, .5, 5), m); bar(t, -1.5, 9, 1, 1, m, .5, g=.1); box(t, (-.25, -2, -.5), (.5, 2, 1), m); box(t, (.5, 0, 3.5), (5, .5, 1.5), m); bar(t, 9, 11, .5, .5, m, .5)
@thing('machine_gun_light')
def _(t): m = flat(DARK, .08); box(t, (-.5, -2.5, -8), (1, 3.5, 4), wood('#6b4426')); box(t, (-.5, -2.5, -1), (1, 2, 1), wood('#6b4426')); box(t, (-.75, -.5, -4), (1.5, 2, 9), m); bar(t, 5, 16, 1, 1, lambda S: (m(S), S.mul((S.f < 4) & (S.i % 3 == 1), .4)), .75, g=.15); bar(t, 16, 18, 1, 1, m, .75); [(t.bone('leg_' + n, 'root', (0, .5, 14), (0, 0, s * 28)), box(t, (-.25, -5.5, 14), (.5, 6, .5), m, 0, 'leg_' + n)) for n, s in (('a', 1), ('b', -1))]; box(t, (-2.5, -1.5, 0), (2, 2.5, 2.5), flat('#4b5249'))
@thing('machine_gun')
def _(t):
    m = flat('#4b5046', .08); y = 13; bar(t, -3, 5, 2.5, 3.5, m, y); bar(t, 5, 16, 3, 3, lambda S: (m(S), S.mul((S.f < 4) & (S.i % 4 == 0), .8)), y + .25); bar(t, 16, 19, 1, 1, flat(DARK), y); box(t, (-1.5, y - .5, -4.5), (3, 1, 1.5), wood(WALNUT)); box(t, (-4.5, y - 3.5, -1), (3, 3, 4), flat('#5b6250')); box(t, (-1.5, y - .5, .5), (3, .5, 1.5), metal(GOLD)); post(t, y - 5, y - 1.5, 2, m, z=2)
    for n, r in (('a', (-52, 0, 0)), ('b', (38, 32, 0)), ('c', (38, -32, 0))): t.bone('leg_' + n, 'root', (0, y - 3, 2), r); box(t, (-.5, y - 3 - (13 if n != 'a' else 15.5), 1.5), (1, 13 if n != 'a' else 15.5, 1), m, 0, 'leg_' + n)
@thing('pistol')
def _(t): m = flat(DARK, .08); box(t, (-.5, -1.5, -1), (1, 2.5, 1.5), wood('#4a3321')); box(t, (-.5, .5, -1), (1, 1, 5.5), m, .05); box(t, (-.25, -.5, .5), (.5, .5, 1.5), m)
@thing('revolver')
def _(t): m = flat('#4b5057', .08); box(t, (-.5, -1.5, -1), (1, 2.5, 1.5), wood('#6b4426')); box(t, (-1, 0, .5), (2, 2, 2), m); bar(t, 2.5, 7, .5, 1, m, 1); box(t, (-.5, .5, -1), (1, 1.5, 2), m, -.05); box(t, (-.25, 1.5, -1), (.5, 1, .5), m)
@thing('pistol_flintlock')
def _(t): w = wood(WALNUT); box(t, (-.5, -1.5, -2), (1, 2, 1.5), w); box(t, (-.5, -.5, -1), (1, 1.5, 6), w); bar(t, 0, 7.5, 1, 1, steel('#8d9296'), 1, g=-.05); box(t, (-1, .5, .5), (.5, 1.5, 1.5), steel('#a9b0b5')); box(t, (-.5, -2, -2.5), (1, 1.5, 1), brass, .1)
@thing('grenade')
def _(t): box(t, (-1, -1, -1), (2, 2, 2.5), lambda S: (flat('#4c5236')(S), S.mul((S.i % 2 == 0) | (S.j % 2 == 0), .75))); box(t, (-.5, -.5, 1.5), (1, 1, 1), flat('#8d9296')); box(t, (-.25, .75, -.5), (.5, .5, 2.5), flat('#8d9296'))
@thing('grenade_stick')
def _(t): bar(t, -3, 5, 1, 1, wood('#a07a4a')); bar(t, 5, 8.5, 2, 2, flat('#4b5249')); bar(t, 7.5, 8, 2, 2, flat('#8d9296'), g=.05)


def wheel(t, x, y, z, r, w, c, spokes=6, solid=False):
    """a wheel in the yz plane, its middle at x y z"""
    n, k = f'wheel_{t.k}', 12; t.bone(n, 'root', (x, y, z)); l = round(2 * r * np.tan(np.pi / k) * 2 + .5) / 2
    for i in range(k): t.bone(f'{n}_{i}', n, (x, y, z), (i * 360 / k, 0, 0)); box(t, (x - w / 2, y + r - 1.5, z - l / 2), (w, 1.5, l), lambda S: (wood(c)(S), S.base('#55595c', STEEL, S.f == TOP)), .004 * (i % 2), f'{n}_{i}')
    for i in range(spokes): t.bone(f'{n}_s{i}', n, (x, y, z), (i * 180 / spokes, 0, 0)); box(t, (x - .25, y - r + 1, z - .5), (.5, 2 * r - 2, 1), wood(c), .002 * i, f'{n}_s{i}')
    box(t, (x - w / 2 - .5, y - 1.5, z - 1.5), (w + 1, 3, 3), wood(c), 0, n)


@thing('cannon')
def _(t):
    t.big = 1.25; w = '#5d6b4a'; g = metal('#a8843f'); [wheel(t, s * 6.5, 9, 0, 9, 1.5, w) for s in (-1, 1)]; box(t, (-6, 8, -1), (12, 2, 2), wood(w)); t.bone('gun', 'root', (0, 12, 0), (-4, 0, 0))
    for z0, z1, d in ((-6, 0, 4), (0, 8, 3.5), (8, 15, 3), (15, 16.5, 4), (-7, -6, 2)): bar(t, z0, z1, d, d, g, 12, bone='gun')
    bar(t, 16, 16.6 - .1, 2, 2, flat('#15130f'), 12, g=.1, bone='gun'); bar(t, -.5, 1.5, 7, 1.5, g, 12, bone='gun'); t.bone('trail', 'root', (0, 9, 0), (-17, 0, 0))
    for s in (-1, 1): box(t, (s * 2.75 - .5, 8, -6), (1, 3, 11), wood(w))
    box(t, (-1.5, 7.5, -25), (3, 2.5, 22), wood(w), 0, 'trail'); box(t, (-2, 7, -26), (4, 3, 2), metal('#55595c'), 0, 'trail')
@thing('artillery_gun')
def _(t):
    t.big = 1.5; c = '#5f6654'; m = flat(c, .1); [wheel(t, s * 6.5, 7, 0, 7, 1, '#6b5f45') for s in (-1, 1)]; box(t, (-6, 6.5, -1), (12, 1.5, 2), m); t.bone('gun', 'root', (0, 9.5, 0), (-8, 0, 0)); bar(t, -6, 4, 2.5, 2.5, m, 10, bone='gun'); bar(t, 4, 20, 1.5, 1.5, m, 10, bone='gun'); bar(t, -3, 9, 1.5, 1, m, 8.5, bone='gun'); bar(t, -7.5, -6, 3, 3, flat(DARK), 10, bone='gun'); bar(t, 19.5, 20.5, 2, 2, m, 10, bone='gun')
    t.bone('shield', 'root', (0, 8, 2), (-12, 0, 0)); [box(t, o, s, m, 0, 'shield') for o, s in (((-5.5, 6, 2), (4.5, 8, .5)), ((1, 6, 2), (4.5, 8, .5)), ((-1, 11.5, 2), (2, 2.5, .5)), ((-1, 5, 2), (2, 2.5, .5)))]; t.bone('trail', 'root', (0, 6, 0), (-13, 0, 0)); [box(t, (x, 5, -20), (1, 2, 19), m, 0, 'trail') for x in (-2.5, 1.5)]; box(t, (-3, 2.5, -21), (6, 4.5, 1), m, 0, 'trail')
@thing('mortar')
def _(t): m = flat('#4b5046'); box(t, (-3.5, 0, -4), (7, 1, 6), m); t.bone('tube', 'root', (0, 1, -1), (-62 + 90, 0, 0)); box(t, (-1, 1, -2), (2, 17, 2), m, 0, 'tube'); [(t.bone('leg_' + n, 'root', (0, 12, 5), (-22, 0, s * 20)), box(t, (-.5, -.5, 4.5), (1, 12.5, 1), m, 0, 'leg_' + n)) for n, s in (('a', 1), ('b', -1))]


# ---------------------------------------------------------------- tanks, built small
def rivets(c, d=.1): return lambda S: (S.base(c, STEEL, amp=d, grain=.06), S.mix((S.edge() == 1) & (S.i % 3 == 1), C(c) * 1.5, .6), S.mul(S.edge() == 0, .78), S.dirt(M.MUD2, 0, 5, .7), S.spots(M.MUD2, .5, .36, 3, 71))
def tread(S): S.base('#3b3833', STEEL, amp=.14); q = np.where(S.f < 4, S.y, S.z); S.mul((q * 2 + 80) % 2 < 1, .6); S.spots(M.MUD, .7, .42, 2, 71)
@thing('tank_ww1')
def _(t):
    t.big = 4; c = '#6b6449'; r = rivets(c); rows = [(-10, 7), (-12, 9), (-13.5, 11), (-14.5, 12.5), (-15.5, 14), (-16, 15), (-15, 16), (-12, 16), (-6, 15), (0, 13)]
    def side(S): tread(S); i = np.clip(np.floor(S.y).astype(int), 0, 9); a, b = np.array(rows)[i].T; S.base(c, STEEL, np.isin(S.f, (R, L)) & (S.z > a + 1) & (S.z < b - 1) & (S.y > 1) & (S.y < 9), amp=.1); S.mul(np.isin(S.f, (R, L)) & ((S.z + 40) % 4 < .5) & (S.y > 1) & (S.y < 9), .85); S.spots(M.MUD2, .6, .4, 3, 71)
    k = len(t.boxes); box(t, (4, 0, -6), (3, 9, 13), side, -.01); box(t, (4, 9, 0), (3, 1, 7), side)
    for i, (a, b) in enumerate(rows): box(t, (4, i, 7), (3, 1, b - 7), side) if b > 7 else None; box(t, (4, i, a), (3, 1, -6 - a), side) if a < -6 else None
    box(t, (6.75, 3, -3), (2.5, 4, 7), r); t.mirror(k)
    for s in (-1, 1): t.bone('side_gun_%d' % s, 'root', (s * 8.5, 5, 3), (0, s * 14, 0)); bar(t, 3, 9, .5, .5, flat(DARK), 5, s * 8.5, .1, 'side_gun_%d' % s)
    box(t, (-4, 2, -11), (8, 6.5, 21), r, -.01); box(t, (-3, 8.5, 4), (6, 2.5, 5), lambda S: (r(S), S.mul((S.f == F) & (np.abs(S.y - 9.8) < .3) & (np.abs(np.abs(S.x) - 1.5) < .8), .15))); box(t, (-2, 8.5, -4), (4, 1, 5), r); bar(t, 9, 11.5, .5, .5, flat(DARK), 9.5)
def tank(t, c, c2, slope, turret, gun, skirt=False, mark=None):
    t.big = 3.5; r = (lambda S: (rivets(c)(S), c2 and S.mix((S.n(4, 9) > .6) & (S.edge() > 0), c2, .85)))
    rows = ((-9, 8), (-10.5, 10), (-11.5, 11.5), (-11.5, 12), (-10.5, 11.5))
    def track(S): tread(S); q = (S.z + 40) % 3.5 - 1.75; d = np.hypot(q, S.y - 1.9); sd = np.isin(S.f, (R, L)) & (S.y < 4) & (np.abs(S.z) < 10.5); S.base(c, STEEL, sd & (d < 1.5), amp=.1); S.mul(sd & (d < .5), .6); S.mul(sd & (d >= 1.5), .6)
    k = len(t.boxes); box(t, (4.5, 0, -9), (3, 5, 17), track); [(box(t, (4.5, i, 8), (3, 1, b - 8), track) if b > 8 else 0, box(t, (4.5, i, a), (3, 1, -9 - a), track) if a < -9 else 0) for i, (a, b) in enumerate(rows)]; box(t, (4.25, 5, -12), (3.5, .5, 24), r); t.mirror(k)
    box(t, (-4.5, 1.5, -11), (9, 3.5, 21.5), r, -.02); z = -11.5
    if slope: [box(t, (-5.5 + .5 * i * slope, 5 + i, z + i * slope * .5), (11 - i * slope, 1, 21 - i * slope * 2), r, -.01 * i) for i in range(3)]
    else: box(t, (-5.5, 5, z), (11, 3, 20), r)
    w, h, d = turret; box(t, (-w / 2, 8, -4), (w, h, d), r); box(t, (-w / 2 + .5, 8.5, -4 + d), (w - 1, h - 1, 1), r); box(t, (-1.5, 8 + h, -2.5), (3, 1, 3), r); bar(t, d - 3, d - 3 + gun, 1, 1, flat(c), 8 + h / 2, g=.02); bar(t, d - 3 + gun, d - 1.5 + gun, 1.5, 1.5, flat(c), 8 + h / 2)
    def mk(S):
        if mark != 'cross': S.base(WHITE if mark == 'star' else '#b3342c', CLOTH, amp=.05); a = np.array([[c == '#' for c in r] for r in ('..##..', '######', '.####.', '.####.', '##..##', '......')]); S.a = a[np.clip(((11 - S.y) * 2).astype(int), 0, 5), np.clip(((S.z + 2) * 2).astype(int), 0, 5)]
        elif mark == 'cross': S.base(WHITE, CLOTH); q = (np.abs(S.z + .5) < .5) | (np.abs(S.y - 9.5) < .5); S.base('#1b1b1b', CLOTH, q); S.a = (np.abs(S.z + .5) < 1) | (np.abs(S.y - 9.5) < 1)
    for s in (-1, 1): box(t, (s * (w / 2 + .05) - .25, 8, -2), (.5, 3, 3), mk, -.1)
ALL['tank_ww2_american'] = lambda t: tank(t, '#5a5f3c', None, 1, (8, 3.5, 8), 9, mark='star'); ALL['tank_ww2_soviet'] = lambda t: tank(t, '#4c5a36', None, 2, (7, 3, 7.5), 11, mark='red'); ALL['tank_ww2_german'] = lambda t: tank(t, '#6c6c5c', '#6b5a3a', 0, (8, 3, 9), 14, mark='cross')


# ---------------------------------------------------------------- camp
@thing('tent')
def _(t):
    t.big = 2; p = lambda S: (stuff('#cfc6ae')(S), S.fold(((S.z + 40) % 6) - 3, S.f < 6, .5), S.dirt(M.MUD2, 0, 4, .5))
    for n, s in (('l', 1), ('r', -1)): t.bone('roof_' + n, 'root', (0, 15, 0), (0, 0, s * 38)); box(t, (-.25, -3.5, -10), (.5, 18.5, 20), p, 0, 'roof_' + n)
    for i in range(7): h = 14 - 2 * i; w = (i + 1) * 1.55; w = round(w * 2) / 2; box(t, (-w, h - .5, -9.5), (2 * w, 2, .5), p); i > 3 and [box(t, (s * w - (2.5 if s > 0 else 0), h - .5, 9), (2.5, 2, .5), p) for s in (-1, 1)]; i <= 3 and box(t, (-w, h - .5, 9), (2 * w, 2, .5), p)
    post(t, 0, 15.5, .5, wood(ASH), z=10.25)
@thing('barrel')
def _(t): w = lambda S: (wood('#7a5733')(S), S.mul((S.f < 4) & (S.i % 4 == 0), .7), S.base('#55595c', STEEL, (S.f < 4) & ((np.abs(S.y - 2.5) < .5) | (np.abs(S.y - 11.5) < .5)))); post(t, 0, 14, 9, w); post(t, 2, 12, 10.5, w, d=9); post(t, 2, 12, 9, w, d=10.5, g=.02); post(t, 4, 10, 10.5, w, g=.05)
def chest(t, w, h, d, c, band, mark=None): p = lambda S: (wood(c)(S), S.mul((S.f < 4) & ((S.y + 40) % 3 < .5), .6), S.mul((S.edge() < 2), .82), mark and S.mix((S.f == F) & (np.abs(S.y - h * .55) < 1) & (np.abs(S.x) < w * .3) & (S.i % 3 > 0), mark, .85)); box(t, (-w / 2, 0, -d / 2), (w, h, d), p); [box(t, (x, 0, -d / 2), (1, h, d), band, .12) for x in (-w / 2 + 1, w / 2 - 2)]
@thing('crate')
def _(t): chest(t, 14, 11, 11, '#94754c', wood('#7a5d3a'))
@thing('ammo_box')
def _(t): chest(t, 11, 6, 6, '#5b6240', flat('#3c4043'), '#d8cf9c')
@thing('drum')
def _(t):
    p = lambda S: (S.base('#27477a', WOOD, amp=.1), S.mix((S.f < 4) & (np.abs(((across(S) + S.y * .5 + 40) % 3) - 1.5) < .3), WHITE, .9), S.base(RED, WOOD, (S.f < 4) & ((S.y < 1) | (S.y > 7)), amp=.1), S.base('#ded5bd', LEATHER, S.f == TOP, amp=.06))
    post(t, 0, 8, 7, p); post(t, 0, 8, 8.5, p, d=5, g=-.01); post(t, 0, 8, 5, p, d=8.5, g=-.02); [box(t, (x, 8, -3), (.5, .5, 7), wood('#a07a4a')) for x in (-1.5, 1)]
@thing('trumpet')
def _(t): g = metal('#d0a548'); bar(t, -6, 7, .5, .5, g, g=.1); bar(t, -4, 5, .5, .5, g, -2, g=.1); box(t, (-.25, -2, -4), (.5, 2, .5), g, .1); box(t, (-.25, -2, 4.5), (.5, 2, .5), g, .1); bar(t, 7, 9, 1.5, 1.5, g); bar(t, 9, 10.5, 2.5, 2.5, g); bar(t, 10.5, 11, 3.5, 3.5, g); bar(t, -7, -6, 1, 1, g)
@thing('campfire')
def _(t):
    for i in range(4): t.bone('log_%d' % i, 'root', (0, 1, 0), (0, 45 * i, 0)); bar(t, -6, 6, 1.5, 1.5, lambda S: (wood('#4a3321')(S), S.mix(np.abs(S.z) < 2.5, '#1d1815', .8)), 1 + .4 * i, bone='log_%d' % i)
    for i in range(8): a = i * .785; box(t, (round(np.cos(a) * 12) / 2 * 1.2 - 1, 0, round(np.sin(a) * 12) / 2 * 1.2 - 1), (2, 1.5, 2), flat('#7d7a72', m=PAPER))
@thing('stretcher')
def _(t): [box(t, (x, 2, -19), (1, 1, 38), wood(ASH)) for x in (-5, 4)]; box(t, (-4, 2, -15), (8, .5, 30), stuff('#8a8468')); [box(t, (x, 0, z), (1, 2, 1), wood(ASH)) for x in (-5, 4) for z in (-13, 12)]
@thing('cart')
def _(t):
    t.big = 1.5; w = wood('#7d6243'); [wheel(t, x, 7, 0, 7, 1, '#5d4730') for x in (-7.5, 7.5)]; box(t, (-7, 6.5, -1), (14, 1, 1.5), wood('#5d4730')); box(t, (-6, 8, -12), (12, 1, 24), w); k = len(t.boxes); [box(t, (5, y, -12), (1, 1, 24), w) for y in (10, 12)]; [box(t, (5, 9, z), (1, 4.5, 1), wood('#5d4730'), .05) for z in (-12, -4, 4, 11)]; box(t, (3, 7.5, 12), (1, 1, 14), w); t.mirror(k); [box(t, (-5, y, -12), (10, 1, 1), w, -.02) for y in (10, 12)]; [box(t, (x, 9, z), (4, 3.5, 4.5), stuff('#8f8061')) for x, z in ((-4.5, -10), (.5, -9), (-2, -4))]
@thing('dead_under_blanket')
def _(t): return T1.blanket_dead('dead_under_blanket', '#77746c', '#2c2a28', 22)
for k, c, d, m_ in (('horse_brown', '#6b432a', '#2a1d16', '#2a1d16'), ('horse_black', '#2b2624', '#1a1716', '#1a1716'), ('horse_grey', '#a3a4a1', None, None), ('horse_white', '#cfcac0', '#b5b0a5', '#a39e94')): ALL[k] = lambda t, k=k, c=c, d=d, m_=m_: T2.horse(31, k, c, d, m_)


# ---------------------------------------------------------------- flags: 60 x 40 points, every strip of cloth a box, so that it waves
FW, FH = 60, 40
def canvas(c): a = np.zeros((FH, FW, 3)); a[:] = C(c); return a
Y, X = np.mgrid[0:FH, 0:FW]
def bands_h(*c): a = canvas(c[0]); [a.__setitem__(Y * len(c) // FH == i, C(q)) for i, q in enumerate(c)]; return a
def bands_v(*c): a = canvas(c[0]); [a.__setitem__(X * len(c) // FW == i, C(q)) for i, q in enumerate(c)]; return a
def paste(a, x, y, art, c, k=1):
    for j, r in enumerate(art):
        for i, q in enumerate(r):
            if q == '#': a[max(0, y + j * k):y + j * k + k, max(0, x + i * k):x + i * k + k] = C(c)
    return a
def union_jack(w=FW, h=FH, patrick=True):
    a = np.zeros((h, w, 3)); a[:] = C('#26335c'); y, x = np.mgrid[0:h, 0:w] + .5; u, v = x / w - .5, y / h - .5; d = np.minimum(np.abs(u - v), np.abs(u + v)); a[d < .1] = C('#e2dccc'); a[d < (.035 if patrick else 0)] = C(RED); cx, cy = np.abs(x - w / 2), np.abs(y - h / 2); a[(cx < h * .17) | (cy < h * .17)] = C('#e2dccc'); a[(cx < h * .1) | (cy < h * .1)] = C(RED); return a
def stars(n_rows, n_cols, ring=False, cw=26, ch=22):
    a = canvas('#e2dccc'); a[(Y * 13 // FH) % 2 == 0] = C(RED); a[(Y < ch) & (X < cw)] = C('#26335c'); w = C('#efe9da')
    if ring: P = [(cw / 2 + 8 * np.sin(i * 2 * np.pi / 13), ch / 2 - 8 * np.cos(i * 2 * np.pi / 13)) for i in range(13)]
    else: P = [((i + .5) * cw / n_cols, (j + .5) * ch / n_rows) for j in range(n_rows) for i in range(n_cols)]
    for x, y in P: a[int(y), int(x)] = w; ring and a.__setitem__((slice(int(y), int(y) + 2), slice(int(x), int(x) + 2)), w)
    return a
EAGLE = ['#.......#...#.......#', '##......#####......##', '###.....##.##.....###', '####...#######...####', '#####.#########.#####', '.###################.', '..#################..', '...###.#######.###...', '....#...#####...#....', '........#####........', '.......##.#.##.......', '......##..#..##......']
RAVEN = ['............##....', '#.........#####...', '###......########.', '.#####.#######....', '..############....', '....#########.....', '......######......', '.....###.##.......', '....##...#........']
HAMMER = ['..####.....', '.####..###.', '.###....###', '..#.#....##', '.....#...##', '......#..##', '..#....####', '.#.######..', '#......##..']
def diag(c, k, e=None):
    a = canvas(c); u, v = X / FW - .5, Y / FH - .5; d = np.minimum(np.abs(u - v), np.abs(u + v)); e and a.__setitem__(d < .125, C(e)); a[d < .09] = C(k); return a
def confederate(): a = diag(RED, '#26335c', '#e2dccc'); [a.__setitem__((slice(int(FH * (.5 + s * u)) - 1, int(FH * (.5 + s * u)) + 1), slice(int(FW * (.5 + q * u)) - 1, int(FW * (.5 + q * u)) + 1)), C('#efe9da')) for u in (0, .14, .28, .4) for s in (-1, 1) for q in (-1, 1)]; return a
def lilies():
    a = canvas('#24419c'); [paste(a, x, y, T2.LILY9, GOLD) for x, y in ((5, 4), (25, 4), (45, 4), (15, 22), (35, 22))]; return a
def cross(c, k, w=4): a = canvas(c); a[(np.abs(X - FW / 2 + .5) < w) | (np.abs(Y - FH / 2 + .5) < w)] = C(k); return a
def sun(c, k, r=11, x=30): a = canvas(c); a[np.hypot(X - x, Y - 19.5) < r] = C(k); return a
def crescent(): a = sun('#a82f2a', '#efe9da', 11, 26); a[np.hypot(X - 30, Y - 19.5) < 9] = C('#a82f2a'); a[np.hypot(X - 41, Y - 19.5) < 3.5] = C('#efe9da'); return a
def war_flag(): a = canvas('#8f2522'); d = np.hypot(X - 29.5, Y - 19.5); a[d < 15] = C('#e2dccc'); cx, cy = np.abs(X - 29.5), np.abs(Y - 19.5); a[((cx < 4) & (cy < 11)) | ((cy < 4) & (cx < 11))] = C('#1b1b1b'); return a
FLAGS = dict(flag_us_1776=lambda: stars(0, 0, True), flag_us_1863=lambda: stars(5, 7), flag_us_1944=lambda: stars(6, 8), flag_confederate_1863=confederate, flag_britain_1776=lambda: union_jack(patrick=False), flag_britain_1815=union_jack, flag_britain_1914=union_jack,
             flag_france_1812=lambda: bands_v('#27375c', '#e2dccc', RED), flag_france_1914=lambda: bands_v('#27375c', '#e2dccc', RED), flag_prussia_1815=lambda: paste(canvas('#ded7c6'), 9, 8, EAGLE, '#26221f', 2), flag_russia_1812=lambda: paste(diag('#3d6b4f', '#e2dccc'), 20, 14, EAGLE, '#26221f'), flag_russia_1914=lambda: bands_h('#e2dccc', '#27477a', RED),
             flag_austria_1812=lambda: paste(canvas('#d9b04c'), 9, 8, EAGLE, '#26221f', 2), flag_germany_1914=lambda: bands_h('#26221f', '#e2dccc', RED), flag_germany_1939=war_flag, flag_soviet_1941=lambda: paste(canvas('#b0282a'), 5, 4, HAMMER, '#e0b84c', 1), flag_japan_1941=lambda: sun('#e2dccc', '#b0222a'), flag_italy_1914=lambda: bands_v('#3d6b4f', '#e2dccc', RED), flag_poland_1939=lambda: bands_h('#e2dccc', RED),
             flag_ottoman_1700=crescent, flag_england_1415=lambda: cross('#ded7c6', RED), flag_france_1415=lilies, flag_crusader_1190=lambda: cross('#ded7c6', RED, 3), flag_saracen_1190=lambda: paste(canvas('#d9b04c'), 19, 13, EAGLE, '#8c3a2c'), flag_mongol_1240=lambda: sun('#e2dccc', '#27477a', 8), flag_viking_900=lambda: paste(canvas('#9c2f2a'), 12, 11, RAVEN, '#1f1b19', 2), flag_norman_1066=lambda: cross('#ded7c6', '#b8863a', 3),
             flag_japan_1600=lambda: sun('#26324a', '#e2dccc', 10), flag_landsknecht_1525=lambda: diag('#d9b04c', RED), flag_persia_500=lambda: paste(canvas('#a8412c'), 9, 8, EAGLE, '#d9b04c', 2), flag_white=lambda: canvas('#ded8c8'), flag_red_cross=lambda: np.where(((np.abs(X - 29.5) < 4) & (np.abs(Y - 19.5) < 12) | (np.abs(Y - 19.5) < 4) & (np.abs(X - 29.5) < 12))[..., None], C(RED), C('#e2dccc')))


def flag(t, n, held):
    a = FLAGS[n](); f = noise(X.ravel() * 1., Y.ravel() * .3, X.ravel() * 0., 5, 3).reshape(FH, FW); a = a * (1 + .22 * (f - .5) + .05 * (np.random.default_rng(4).random((FH, FW)) - .5))[..., None]; y0 = -20 if held else 0; top = y0 + 52; t.bone('pole', 'root', (0, 0, 0), (0, 90, 90) if held else (0, 0, 0))
    box(t, (-.5, y0, -.5), (1, 52, 1), wood(ASH), 0, 'pole'); box(t, (-1, top, -.25), (2, 1, .5), metal(GOLD), 0, 'pole'); box(t, (-.5, top + 1, -.25), (1, 2, .5), metal(GOLD), 0, 'pole'); par = 'pole'
    def p(S): i = np.clip(((S.x - .5) * 2).astype(int), 0, FW - 1); j = np.clip(((top - 1 - S.y) * 2).astype(int), 0, FH - 1); S.col[:] = a[j, i]; S.mat[:] = SILK; S.mul(S.f == F, 1.0)
    for k in range(8): x = .5 + k * 3.75; x = round(x * 2) / 2; x1 = round((.5 + (k + 1) * 3.75) * 2) / 2; par = t.bone('cloth_%d' % k, par, (x, top, 0), (0, [0, 20, 8, -24, -24, 10, 26, 6][k], [-3, -1.5, -1, -1, -1, -1, 0, 0][k])); t.box('cloth_%d' % k, par, (x, top - 21, -.25), (x1 - x, 20, .5), p, .01 * (k % 2))
for k in FLAGS: ALL[k] = lambda t, k=k: flag(t, k, False); ALL[k + '_pole'] = lambda t, k=k: flag(t, k, True)
def eagle(t, held):
    y0 = -20 if held else 0; g = metal('#d9b04c'); t.bone('pole', 'root', (0, 0, 0), (0, 90, 90) if held else (0, 0, 0)); b = lambda o, s, p: box(t, (o[0], o[1] + y0, o[2]), s, p, 0, 'pole'); b((-.5, 0, -.5), (1, 46, 1), wood('#6b4426')); b((-1.5, 46, -1.5), (3, 1, 3), g); b((-1, 47, -1), (2, 3, 2), g); b((-.5, 50, -.5), (1, 1.5, 2), g); b((-5, 48, -.5), (4, 3.5, .5), g); b((1, 48, -.5), (4, 3.5, .5), g); b((-6.5, 44, .5), (13, .5, .5), wood('#6b4426'))
    b((-5.5, 32, .75), (11, 12, .5), lambda S: (S.base('#9c2024', SILK, amp=.14), S.mix((S.f < 4) & ((S.j < 2) | (S.j > S.fh - 4)), GOLD, .9), S.mix((S.f == F) & (np.abs(S.y - y0 - 38) < 1.5) & (np.abs(S.x) < 4) & (S.i % 4 != 0), GOLD, .9))); [b((-1.5, y, -1), (3, 3, 2), g) for y in (28, 24)]
ALL['eagle_roman'] = lambda t: eagle(t, False); ALL['eagle_roman_pole'] = lambda t: eagle(t, True)


def build(n):
    t = Thing(n, 5 + sum(map(ord, n)) % 40); q = ALL[n](t); t = q if isinstance(q, Thing) else t; t.name = n; inf = {k: v for k, v in t.info.items() if k in ('what', 'length_px', 'tags')}; t.sheets(); hi = max(b['frm'][2] + b['size'][2] for b in t.boxes)
    return t, {**inf, 'scale': getattr(t, 'big', 1), 'length_px': inf.get('length_px', hi), **({'muzzle': t.muzzle} if hasattr(t, 'muzzle') else {})}


def write_all(to, only=(), look=None):
    import wardrobe as W; ims = []; names = [n for n in ALL if not only or any(o in n for o in only)]
    for n in names:
        t, info = build(n); W.write(t, f'{to}/things/{n}', info)
        if look:
            P = np.array([b['frm'] for b in t.boxes] + [np.add(b['frm'], b['size']) for b in t.boxes]); lo, hi = P.min(0), P.max(0); up = '_pole' in n
            if up: lo, hi = np.array([-16, -4, -22]), np.array([16, 30, 36])
            s = min(300 / max(hi - lo) * .95, 16); v = View(330, 220, min(s, 200 / (hi[1] - lo[1] + .3 * (hi[2] - lo[2]))), (lo + hi) / 2, -60, 22, bg=(150, 150, 128), ss=1); v.draw(t, show=[b['tag'] for b in t.boxes if b['tag'] != 'reins_led']); ims.append(np.array(v.out()))
    json.dump(dict(bow_draw={str(d): T2.bow_draw(d) for d in (2.77, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13.4)}), open(to + '/poses.json', 'w'))
    if look: W.sheet(ims, look, 6)
    print(len(names), 'things in', to)
