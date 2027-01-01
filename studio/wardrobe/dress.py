"""Dresses a man out of plain words: cloth and armour (PAT), cuts of coats (CUT), legs, hats (HAT), gear. uniforms.py holds the words, wardrobe.py reads the order.
Heads, faces, mud and the 1415 armour come from medieval.py, the 1863 caps from men.py. Everything is painted by its place in space, so patterns go round every edge."""
import numpy as np
from castlib import *
import men, medieval as M
from men import leather, brass
from medieval import steel, mail, across, P_cloth

GOLD, SILVER, WHITE, BLACK, RED = '#cfa13a', '#c3c8ca', '#d6d0c0', '#26231f', '#a3262a'
metal = lambda c: lambda S: (S.base(c, BRASS, amp=.10, grain=.08), S.wear(C(c) * 1.3, .5, .45))
bronze = metal('#b5803a')


# ---------------------------------------------------------------- what things are made of: f(S, colour, second colour)
def drape(S, k=1.0):
    w = S.n(2.4, 60) * 1.6 - .8; fb = np.isin(S.f, (F, B)); up = S.y > 13
    S.fold(S.y - 19.6 + .55 * (4 - np.abs(S.x)) + w, fb & up & (np.abs(S.x) > 1.2), .7 * k); S.fold(S.y - 16.4 - .22 * S.x + w, fb & up, .6 * k); S.fold(((across(S) + 40 + w * .6) % 2.6) - 1.3, (S.f < 4) & ~up, .6 * k)


def cloth_(S, c, d): S.base(c, CLOTH, amp=.13, grain=.07); drape(S); S.wear(C(c) * 1.32, .35, .32, S.f < 4)
def leather_(S, c, d): S.base(c, LEATHER, amp=.16, grain=.08); drape(S, .6); S.wear(C(c) * 1.5, .4, .4)
def mail_(S, c, d): mail(c or '#8f969b', .15)(S); S.mul(S.n(2.5, 61) < .35, .86)
def plate_(S, c, d): steel(c or M.STEEL_C)(S); S.mul((S.f == F) & (np.abs(S.x) < .3), 1.12); S.mul((S.f < 4) & (np.abs(S.y - 15.8) < .3), .62)
def fur_(S, c, d): S.base(c, HAIR, amp=.3, grain=.35, big=1.2); S.mul((S.r(7) < .25), .7)
def linen_(S, c, d):
    S.base(c, CLOTH, amp=.08); t = (S.f < 4); S.mix(t & ((np.abs(S.y - 20.5) < .3) | (np.abs(S.y - 14.5) < .3)), d, .9); S.mix(t & (np.abs(S.y - 17.5) < .5) & (np.floor(across(S) * 2 + 40) % 4 < 2), d, .9); S.mul(t & (S.y < 14) & ((across(S) + 40) % 1.5 < .5), .6)
def quilt_(S, c, d): S.base(c, CLOTH, amp=.12); a = (across(S) + 40.25) % 1.5; S.mul((S.f < 4) & (a < .5), .72); S.mul((S.f < 4) & (a > .5) & (a < 1), 1.08); drape(S, .5)
def lamellar_(S, c, d): S.base(c, LEATHER, amp=.10); q = (S.y + 40) % 1.5; t = S.f < 4; S.mul(t & (S.i % 2 == 0), .84); S.mix(t & (q < .5) & (S.i % 2 == 0), d, .9); S.mul(t & (q > 1), 1.25)
def bands_(S, c, d): S.base(c, LEATHER, amp=.07); q = (S.y + 40) % 2; t = S.f < 4; S.mul(t & (q < .5), .5); S.mul(t & (q > 1.5), 1.45); S.mix(t & (q > .5) & (q < 1) & (S.i % 4 == 0), d, .9)
def scales_(S, c, d): S.base(c, STEEL if d is None else BRASS, amp=.12); r = np.floor((S.y + 40) * 1); S.mul((S.f < 4) & ((S.y + 40) % 1 < .5), .62); S.mul((S.f < 4) & (((across(S) + 40) * 2 + r) % 2 < 1), .82)
def segments_(S, c, d):
    S.base(C(c or '#a9b0b5'), STEEL, amp=.07); t = S.f < 4; S.mul(t & ((S.y + 40) % 1.5 < .5), .55); S.mul(t & ((S.y + 40) % 1.5 > 1), 1.15); fb = np.isin(S.f, (F, B)); S.mul(fb & (np.abs(S.x) < .3), .6); S.mix(fb & (np.abs(np.abs(S.x) - .75) < .26) & ((S.y + 40) % 1.5 > .5), GOLD, .9, BRASS)
def muscle_(S, c, d): S.base(c, BRASS, amp=.10); f = S.f == F; a = np.abs(S.x); S.mul(f & (np.abs(S.y - 19.2 + a * .25) < .3), .62); S.mul(f & (a < .3) & (S.y < 21), .7); S.mul(f & (np.abs(S.y - 17) < .3) & (a < 2), .74); S.mul(f & (np.abs(S.y - 15.2) < .3) & (a < 2), .74); S.mul(f & (S.y > 19.5) & (S.y < 21.5) & (a > .5) & (a < 3), 1.15); S.wear('#e7c27a', .5, .4)
def bare_(S, c, d): S.base(c, SKIN, amp=.06, grain=.04); f = S.f == F; a = np.abs(S.x); S.mul(f & (np.abs(S.y - 19.3 + a * .2) < .3), .76); S.mul(f & (a < .3) & (S.y < 21), .84); S.mul(f & (np.abs(S.y - 16.5) < .26) & (a < 1.5), .85); S.mul(f & (np.abs(a - 1.75) < .26) & (np.abs(S.y - 20) < .26), .62); S.mul((S.f == B) & (a < .3), .8)
def plaid_(S, c, d): cloth_(S, c, d); a = (across(S) + 40) % 2.5; b = (S.y + 40) % 2.5; S.mix((S.f < 4) & (a < .6), d, .6); S.mix((S.f < 4) & (b < .6), d, .6)
def stripes_(S, c, d): cloth_(S, c, d); S.mix((S.f < 4) & ((across(S) + 40) % 2 < 1), d, .92)
def zigzag_(S, c, d): cloth_(S, c, d); S.mix((S.f < 4) & ((S.y + np.abs((across(S) + 40) % 2 - 1) + 40) % 2.5 < .8), d, .9)
def camo_(S, c, d): S.base(c, CLOTH, amp=.1); S.mix(S.n(1.7, 5) > .55, d, .9); S.mix(S.n(1.5, 6) < .33, C(d) * .6, .9); drape(S, .7)
PAT = {k[:-1]: v for k, v in list(globals().items()) if k.endswith('_') and callable(v) and not k.startswith('_')}


def stuff(x, default='#6b5a45'):
    """'#rrggbb' or 'pattern #colour #second' -> painter"""
    if callable(x): return x
    w = (x or default).split(); p = PAT['cloth'] if w[0][0] == '#' else PAT[w.pop(0)]; w += [None, None]; return lambda S: p(S, w[0], w[1])


def colour(x, default='#6b5a45'): return next((w for w in (x or default).split() if w[0] == '#'), default) if isinstance(x or default, str) else default


# ---------------------------------------------------------------- coats. low = height of the hem (12 = at the belt), skirt = depth of the cloth below the belt (5 all round, 2 tails behind)
CUT = dict(jacket=dict(low=12, breast='single'), coatee=dict(low=7, skirt=2, breast='single'), tailcoat=dict(low=5, skirt=3, breast='lapels'), frock=dict(low=7.5, breast='single'), service=dict(low=9, breast='single', pockets=1),
           greatcoat=dict(low=4, breast='double'), robe=dict(low=4, breast='wrap'), tunic=dict(low=8.5, breast='neck'), long_tunic=dict(low=5, breast='neck'), armour=dict(low=9, breast='none'), bare=dict(low=9, breast='none'), smock=dict(low=9, breast='neck'), suit=dict(low=9.5, breast='tie'))


def coat(sp, src=None, lines=True):
    fab = stuff(src or sp['coat']); col = C(colour(src or sp['coat'])); fac = C(colour(sp.get('facing'), colour(sp['coat']))); br = sp.get('breast', 'none') if lines else 'none'; bc = sp.get('button_col', GOLD); low = sp['low']; g = sp.get('gear', {})
    def p(S):
        fab(S); f = S.f == F; fb = np.isin(S.f, (F, B)); a = np.abs(S.x); t = S.f < 4
        def but(x, ys):
            for y in ys: S.mix(f & (np.abs(S.y - y) < .26) & (np.abs(S.x - x) < .26), bc, 1, BRASS); S.mul(f & (np.abs(S.y - y + .5) < .26) & (np.abs(S.x - x) < .26), .66)
        bot = low + 1 if low < 12 and sp.get('skirt', 5) == 5 and sp.get('closed', 1) else 14; ys = np.arange(22.75, bot, -sp.get('button_step', 1.5))
        if sp.get('piping'): S.mix(f & (np.abs(S.x - .25) < .26), sp['piping'], .9)
        if br in ('single', 'laces') and not sp.get('piping'): S.mul(f & (S.x > 0) & (S.x < .5), .62)
        if br == 'laces':
            for y in ys: S.base(sp.get('lace', WHITE), CLOTH, f & (np.abs(S.y - y) < .26) & (a < 2.3), amp=.06)
        if br in ('single', 'laces'): but(-.25, ys)
        if br == 'double': S.mul(f & (np.abs(S.x - 2.25) < .26), .62); but(-1.75, ys[::1]); but(1.75, ys)
        if br == 'plastron': m = f & (S.y > 14) & (a < 1.6 + (S.y - 14) * .16); S.base(fac, CLOTH, m, amp=.07); S.mul(f & ~m & (S.y > 14) & (a < 2.1 + (S.y - 14) * .16), .66); S.mul(m & (a < .3), .8); [but(s * (1.25 + .1 * i), [y]) for s in (-1, 1) for i, y in enumerate(ys[::-1])]
        if br == 'lapels':
            v = .8 + np.clip(18 - S.y, 0, 9) * .22; m = f & (a < v); S.base(sp.get('vest', WHITE), CLOTH, m, amp=.08); S.mul(m & (a < .3), .78); but(.25, ys); q = f & ~m & (a < v + 1.5) & (S.y > 15); S.base(fac, CLOTH, q, amp=.08); S.mul(f & (np.abs(a - v - 1.6) < .26) & (S.y > 15), .62); S.mul(f & (np.abs(a - v - .1) < .26), .74)
            for y in ys: S.mix(q & (np.abs(S.y - y) < .26) & (np.abs(a - v - 1) < .3), bc, 1, BRASS)
        if br == 'wrap': d = S.x - (S.y - 17.5) * .62; S.mix(f & (S.y > 12.5) & (np.abs(d) < .7), fac, .95); S.mul(f & (S.y > 12.5) & (np.abs(d - .95) < .26), .6); S.mul(f & (S.y < 12.5) & (np.abs(S.x + 2.2) < .3), .6); S.base(sp.get('shirt', WHITE), CLOTH, f & (S.y > 22) & (d > .6) & (a < 1.2), amp=.08)
        if br == 'neck': m = f & (S.y > 22.4) & (a < (S.y - 21.8) * .8); S.base(sp.get('shirt', M.LINEN), CLOTH, m, amp=.1); S.mix(t & (S.y > 22.9) & ~m & (S.y < 23.6) | t & (S.y < low + .7), fac, .9 if sp.get('facing') else 0)
        if br == 'tie': m = f & (S.y > 18) & (a < (S.y - 17.4) * .32); S.base(sp.get('shirt', '#cfc7b4'), CLOTH, m, amp=.07); S.base(sp.get('tie', '#3a3430'), CLOTH, m & (a < .5), amp=.1); S.mul(f & ~m & (S.y > 18) & (a < (S.y - 17.4) * .32 + .5), .6); S.mix(f & ~m & (S.y > 19) & (a < (S.y - 17.4) * .32 + 1.4), col * 1.16, .8); but(-.25, (17, 15.5, 14))
        if sp.get('pockets') and lines:
            for y0, x0 in ((19.5, 2.3), (10.5, 2.5)):
                if low > 11 and y0 < 12: continue
                q = f & (np.abs(a - x0) < 1.3) & (S.y < y0 + .6) & (S.y > y0 - 2.1); S.mix(q, col * 1.1, .6); S.mul(f & (np.abs(a - x0) < 1.3) & (np.abs(S.y - y0 + .45) < .26), .6); S.mul(q & (np.abs(np.abs(a - x0) - 1.2) < .2), .75); S.mix(f & (np.abs(a - x0) < .26) & (np.abs(S.y - y0) < .26), bc, .9)
        if sp.get('emblem'): EMBLEM[sp['emblem']](S, sp)
        S.mul(t & (S.y > 13.4) & (S.y < 14) | t & (S.y < 12.4) & (S.y > 11.9), .74); S.mul(f & (S.y > 23.2), .84); S.mul(np.isin(S.f, (R, L)) & (np.abs(S.z + .4) < .26) & (S.y > 12), .8)
        if low < 12: S.mul(t & (S.y < low + .5), .76); S.mul((S.f == B) & (S.y < 12) & (a < .3), .6); S.mul(S.f == BOT, .5)
        if sp.get('turnback') and lines: S.base(sp['turnback'], CLOTH, (S.f == B) & (S.y < 10) & (np.abs(a - 2.2) < (11 - S.y) * .22) | np.isin(S.f, (R, L)) & (S.y < 10) & (S.z > -3 + S.frm[2] + S.size[2] - .5 - (10 - S.y) * .1), amp=.07)
        straps(S, g); S.spots(M.MUD2, .25 * sp.get('dirt', .5), .34, 2.6, 71)
    return p


def straps(S, g):
    def one(x24, k, w, c, mat=LEATHER):
        d = np.abs(S.x - (x24 + (24 - S.y) * k)); fb = np.isin(S.f, (F, B)) & (S.y > 12); m = fb & (d < w) | (S.f == TOP) & (np.abs(S.x - x24) < w * .9) & (S.y > 20); S.mul(fb & (d >= w) & (d < w + .5), .72); S.base(c, mat, m, amp=.08, grain=.06)
    if g.get('strap'): one(-2.6, .56, .6, g['strap'])
    if g.get('strap_l'): one(2.6, -.56, .6, g['strap_l'])
    if g.get('cross'): one(-2.7, .56, .8, g['cross']); one(2.7, -.56, .8, g['cross']); S.base(g.get('plate', GOLD), BRASS, (S.f == F) & (np.abs(S.x) < .8) & (np.abs(S.y - 19.2) < .8), amp=.1)
    if g.get('braces'): c = g['braces']; q = (S.y > 13) & (S.f < 4); S.mul(np.isin(S.f, (F, B)) & q & (np.abs(np.abs(S.x) - 2.5) < .9), .74); S.base(c, LEATHER, np.isin(S.f, (F, B)) & q & (np.abs(np.abs(S.x) - 2.5) < .5) | (S.f == TOP) & (np.abs(np.abs(S.x) - 2.5) < .5) & (S.y > 20), amp=.08)
    if g.get('bandolier'):
        c = C(g['bandolier']); d = S.x - (-2.6 + (24 - S.y) * .56); fb = np.isin(S.f, (F, B)) & (S.y > 12); S.base(c, LEATHER, fb & (np.abs(d) < 1), amp=.1); S.mul(fb & (np.abs(d) < 1) & ((S.y + 40) % 2 < .5), .55)


def cross_(S, c, w, h, t): fb = np.isin(S.f, (F, B)); a = np.abs(S.x); y = np.abs(S.y - 18.5); S.base(c, CLOTH, fb & ((a < t) & (y < h) | (y < t) & (a < w)), amp=.08)
def mon(S, sp): d = np.hypot(S.x, S.y - 19); m = np.isin(S.f, (F, B)); S.mix(m & (d < 1.7), sp.get('mark', WHITE), .95); S.mix(m & (d < .8), colour(sp.get('over') or sp['coat']), .9)
def star(S, sp): S.mix((S.f == F) & (np.hypot(S.x - 2.3, S.y - 19.6) < .6), '#c0392b', 1)
EMBLEM = dict(cross=lambda S, sp: cross_(S, sp.get('mark', RED), 2.6, 3.6, .8), mon=mon, badge=lambda S, sp: S.base(sp.get('mark', '#7e8a92'), CLOTH, (S.f == F) & (np.abs(S.x + 2.3) < 1) & (np.abs(S.y - 20.8) < .3)), disc=lambda S, sp: (S.base(sp.get('mark', WHITE), CLOTH, np.isin(S.f, (F, B)) & (np.hypot(S.x, S.y - 18.5) < 2.6), amp=.08), S.mul(np.isin(S.f, (F, B)) & (np.abs(np.hypot(S.x, S.y - 18.5) - 1.6) < .26), .5)))


def sleeve(sp, side):
    s = -1 if side == 'r' else 1; fab = stuff(sp.get('sleeve') or sp['coat']); tone = C(sp['skin']); cut = {'long': 14, 'short': 18, 'half': 16, 'none': 30}[sp.get('sleeves', 'long')]; hand = C(sp['gloves']) if sp.get('gloves') else tone * .97
    def p(S):
        fab(S); w = S.n(2, 60) * 1.4 - .7; t = S.f < 4; xc = S.x - s * 6
        for y0, k in ((18.2, .8), (19.8, .6), (16.2, .6)): S.fold(S.y - y0 - .25 * S.z + w, t & (S.y > cut), k * (0 if (sp.get('sleeve') or sp['coat']).split()[0] in ('mail', 'plate', 'bare') else 1))
        S.mul(t & (S.y > 23.4), .84); b = S.y < cut; S.base(tone * .97, SKIN, b, amp=.07, grain=.05); S.mul(b & (S.f == (R if s < 0 else L)) & (np.abs(S.y - 18.5) < .3), .88); S.mul(t & b & (S.y > cut - .6), .7)
        if sp.get('chevrons'):
            for n in range(sp['chevrons']): d = S.y * 2 - (35 + n * 3 - np.floor(np.abs(S.z) * 2)); S.mix((S.f == (R if s < 0 else L)) & (d > -.1) & (d < 1.1), sp.get('lace', GOLD), 1)
        if sp.get('armband') and side == 'l': S.base(sp['armband'], CLOTH, t & (np.abs(S.y - 19) < 1), amp=.06)
        h = S.y < 14; S.base(hand, LEATHER if sp.get('gloves') else SKIN, h, amp=.06, grain=.05); S.spots('#5f4c38', .4 * sp.get('dirt', .5), .4, 1.6, 75, h & (not sp.get('gloves'))); S.mul(t & (S.y < 13) & (S.i % 2 == 1) & np.isin(S.f, (R, L)), .8); S.mul(S.f == BOT, .7)
    return p


def leg(sp, side):
    """legs = cloth of the thigh; lower = 'kind #colour height': puttees, gaiters, boots, stockings, wraps, greaves, bare"""
    s = -1 if side == 'r' else 1; fab = stuff(sp['legs']); tone = C(sp['skin']); k, c, h = lower(sp)
    def p(S):
        fab(S); t = S.f < 4; w = S.n(2.2, 60) * 1.6 - .8; xc = S.x - s * 2
        if sp['legs'].split()[0] not in ('mail', 'plate', 'bare'): [S.fold(S.y - y0 - .25 * xc * s + w, t, q) for y0, q in ((7.4, .6), (9.4, .5), (3.2, .7))]
        elif 'bare' in sp['legs']: S.base(tone * .97, SKIN, amp=.07, grain=.05); S.mul((S.f == F) & (np.abs(S.y - 6.3) < .5), 1.07); S.mul((S.f == F) & (np.abs(S.y - 5.4) < .3), .82)
        if sp.get('stripe'): S.mix((S.f == (R if s < 0 else L)) & (np.abs(S.z) < .5), sp['stripe'], .95)
        if k: m = S.y < h; wrap(S, m, k, c, tone, xc)
        S.mul(S.f == (L if s < 0 else R), .86)
    return p


def lower(sp): w = (sp.get('lower') or '').split(); return (w + [None] * 3)[:3] if not w else (w[0], w[1] if len(w) > 1 else BLACK, float(w[2]) if len(w) > 2 else 6.5)


def wrap(S, m, k, c, tone, xc):
    t = m & (S.f < 4); q = S.y + .25 * across(S) + 40
    if k == 'puttees': S.base(c, CLOTH, m, amp=.1); S.mul(t & (q % 1.5 < .5), .62); S.mul(t & (q % 1.5 > 1), 1.12)
    elif k == 'gaiters': S.base(c, CLOTH, m, amp=.08); o = np.isin(S.f, (R, L)) & (np.abs(S.z) < .26); S.mix(t & o & ((S.y + 40) % 1 < .5), GOLD if c[1] < '9' else '#4a4438', .9); S.mul(t & (np.abs(S.y - 6.2) < .3), .7)
    elif k == 'stockings': S.base(c, CLOTH, m, amp=.07)
    elif k == 'boots': S.base(c, LEATHER, m, amp=.14); S.fold(S.y - 2.6 + S.n(2, 61) - .5, t, .8); S.wear('#6b5138', .4, .4, m)
    elif k == 'wraps': S.base(c, CLOTH, m, amp=.12); S.mul(t & ((S.y + .8 * across(S) + 40) % 2 < .5), .55); S.mul(t & ((S.y - .8 * across(S) + 40) % 2 < .5), .7)
    elif k == 'greaves': f = t & (S.f != B); S.base(c, BRASS if c != '#a9b0b5' else STEEL, f, amp=.09); S.mul(f & (np.abs(xc) < .3) & (S.f == F), 1.2); S.mix((S.f == B) & m & (np.abs((S.y + 40) % 2.5 - 1) < .3), '#4a3524', .9)
    elif k == 'splints': S.base(c, CLOTH, m, amp=.1); S.mix(t & (S.i % 3 == 0), '#4b4f54', .95, STEEL); S.mul(t & (np.abs(S.y - 5) < .3), .6)
    elif k == 'sandals': S.mix(t & ((S.y + .7 * across(S) + 40) % 2 < .5), '#5a3b26', .9, LEATHER)


def legs_boxes(t, sp):
    k, c, h = lower(sp); tone = C(sp['skin']); sh = sp.get('shoes', '#3a2c22'); sandal = sh == 'sandals' or sh == 'bare'
    def foot(S):
        if sandal: S.base(tone * .95, SKIN, amp=.07); S.mul((S.f == F) & (S.i % 2 == 1), .7); sh == 'sandals' and (S.mix((S.f < 4) & (S.y < .6), '#4a3020', 1, LEATHER), S.mix((S.f != BOT) & ((S.z + 40) % 1.5 < .5), '#5a3b26', .95, LEATHER))
        else: S.base(sh, LEATHER, amp=.14); S.mul((S.f < 4) & (S.y < .5), .6); S.wear(C(sh) * 1.6, .4, .4)
    for n, x in (('r', -4), ('l', 0)):
        g = .14 if n == 'r' else .13; t.box('shoe_' + n, 'leg_' + n, (x, 0, -2), (4, 1.5 if sandal else 2, 5.5), foot, g)
        if k and k not in ('stockings', 'sandals', 'bare'):
            def p(S, s=-1 if n == 'r' else 1): S.base(c, CLOTH); wrap(S, np.ones(len(S.x), bool), k, c, tone, S.x - s * 2)
            b = 1.5 if k != 'greaves' else 2; t.box('lower_leg_' + n, 'leg_' + n, (x, b, -2), (4, h - b, 4), p, g + .12)
            if k == 'boots' and h > 7: t.box('boot_top_' + n, 'leg_' + n, (x, h - 1, -2), (4, 1.5, 4), leather(c, '#6b5138'), g + .3)
        elif not sandal and not k: t.box('hem_' + n, 'leg_' + n, (x, 1.5, -2), (4, 1.5, 4), stuff(colour(sp['legs'])), g + .12)


# ---------------------------------------------------------------- hats: all on the bone cap with the tag cap
def stack(t, layers, paint, name='hat', bone='cap', g=.10):
    """boxes one above the other: (y, height, width, depth, forward, left)"""
    for n, l in enumerate(layers): y, h, w, d, z, x = (*l, 0, 0)[:6]; t.box(f'{name}_{n}', bone, (x - w / 2, y, z - d / 2), (w, h, d), paint, max(0, g - .01 * n), 'cap')


def put(t, name, frm, size, paint, g=.05, bone='cap'): t.box(name, bone, frm, size, paint, g, 'cap')
def pair(t, name, x, y, z, size, paint, g=.05, bone='cap'): put(t, name + '_r', (-x - size[0], y, z), size, paint, g, bone); put(t, name + '_l', (x, y, z), size, paint, g, bone)
def felt(c): return lambda S: (S.base(c, FELT, amp=.14), S.mul(S.f == BOT, .6), S.wear(C(c) * 1.35, .45, .45), S.spots(M.MUD2, .2, .36, 2.4, 71))
def cl(c): return stuff(c)
def bone(t, n, pv, rest=(0, 0, 0), parent='cap'): t.bone(n, parent, pv, rest)
def neck(t, paint, y=24, sides=1, g=.06):
    put(t, 'neck_cover', (-4.5, y, -4.5), (9, 30 - y, 1.5), paint, g)
    if sides: pair(t, 'cheek_cover', 4, y, -3, (.5, 30 - y, 6), paint, g - .01)
def collar_mail(t, paint): t.bone('cape', 'body', (0, 23, 0)); t.box('mail_collar', 'cape', (-5, 21.5, -3), (10, 2.5, 6), paint, .05, 'cap')
def plume(t, c, x, y, z, h, w=1.5): fur = lambda S: PAT['fur'](S, c, None); put(t, 'plume', (x - w / 2, y, z - w / 2), (w, h, w), fur, .05)
def badge(t, c, y, z, w=2, h=2, x=0): put(t, 'badge', (x - w / 2, y, z), (w, h, .5), lambda S: (metal(c)(S), S.mul((S.f == F) & (S.edge() > 0) & (S.r(3) < .5), .6)), .04)
ST = lambda sp, d='#a9b0b5': steel(sp.get('hat_col', d), sp.get('rust', .1))
HC = lambda sp, d: sp.get('hat_col', d)


def galea(t, sp):
    p = ST(sp); stack(t, [(30, 2, 9, 9), (32, 1.5, 8, 8), (33.5, .5, 6, 6)], p); put(t, 'neck_plate', (-4.5, 25.5, -4.5), (9, 4.5, 1), p); put(t, 'neck_guard', (-5, 25, -6.5), (10, .5, 2.5), p); put(t, 'brow', (-4.5, 30, 4.5), (9, 1, 1), metal(GOLD)); pair(t, 'cheek', 4, 24.5, .5, (.5, 5.5, 3), lambda S: (p(S), S.mix(S.edge() == 0, GOLD, .8, BRASS)), .14)
    c = sp.get('crest', RED); q = lambda S: PAT['fur'](S, c, None)
    if c: put(t, 'crest', *(((-5.5, 33.5, -1), (11, 3, 1.5)) if sp.get('crest_across') else ((-.5, 33.5, -5), (1, 2.5, 9))), q)


def corinthian(t, sp):
    p = metal(HC(sp, '#b5803a')); stack(t, [(29.5, 2.5, 9, 9), (32, 1.5, 8, 8), (33.5, .5, 6, 6)], p); put(t, 'back', (-4.5, 24, -4.5), (9, 5.5, 2), p); pair(t, 'side', 4, 24, -2.5, (.5, 5.5, 6.5), p, .08)
    pair(t, 'cheek', 2.5, 23.5, 4, (2, 4, .5), p, .09); put(t, 'nose', (-.5, 27, 4), (1, 2.5, .5), p, .09); c = sp.get('crest', RED); q = lambda S: (PAT['fur'](S, c, None), S.mix((S.f < 4) & (S.y < 34.8) & (S.y > 33) & (S.z > -5), WHITE, .9))
    if c: put(t, 'crest', (-.5, 34, -5.5), (1, 3, 11), q); put(t, 'crest_back', (-.5, 25.5, -7), (1, 9, 1.5), q)


def cone(t, sp, p, tip=1): stack(t, [(30, 2, 9, 9), (32, 1.5, 8, 8), (33.5, 1.5, 6, 6), (35, 1, 3.5, 3.5)][:3 + tip], p)
def nasal(t, sp):
    p = ST(sp); cone(t, sp, lambda S: (p(S), S.mul((S.f < 4) & (S.y < 30.6), .7))); put(t, 'nose', (-.5, 27, 4.5), (1, 3.5, .5), p, .06)
    if sp.get('coif', 1): m = mail('#8f969b', .2); neck(t, m); put(t, 'chin', (-4.5, 24, 4), (9, .5, .5), m); collar_mail(t, m)


def spangenhelm(t, sp):
    p = ST(sp, '#8f979c'); rib = lambda S: (p(S), S.mix((S.f < 4) & (S.y < 30.8) | (np.abs(S.x) < .6) & np.isin(S.f, (F, B, TOP)) | (np.abs(S.z) < .6) & np.isin(S.f, (R, L, TOP)), '#a8803a', .9, BRASS)); cone(t, sp, rib); put(t, 'nose', (-.5, 27, 4.5), (1, 3.5, .5), metal('#a8803a')); pair(t, 'cheek', 4, 25, 0, (.5, 5, 3), rib)
    if sp.get('coif'): m = mail('#8f969b', .3); neck(t, m); collar_mail(t, m)


def medieval(kind): return lambda t, sp: M.helmet(t, {**sp, 'steel': sp.get('hat_col', '#aab1b6')}, kind)
def turban(t, sp):
    c = HC(sp, '#d3ccba'); w = lambda S: (S.base(c, CLOTH, amp=.1), S.mul((S.f < 4) & ((S.y + .35 * across(S) + 40) % 1.25 < .5), .68), S.mul((S.f < 4) & ((S.y + .35 * across(S) + 40) % 1.25 > 1), 1.08)); stack(t, [(30, 2, 10, 10), (31.5, 2, 11, 10.5), (33.5, .5, 9, 9)], w)
    if sp.get('spike', 1): stack(t, [(34, 1.5, 5, 5), (35.5, 1.5, 2.5, 2.5), (37, 1.5, 1, 1)], ST(sp | {'hat_col': '#a9b0b5'}), 'spike')
    else: stack(t, [(34, 1, 6, 6)], cl(sp.get('hat_col2', RED)), 'top')
    if sp.get('coif'): m = mail('#8f969b', .15); neck(t, m); collar_mail(t, m)


def kabuto(t, sp):
    c, d = HC(sp, '#2a2a30'), sp.get('hat_col2', RED); p = lambda S: (S.base(c, STEEL, amp=.08), S.mul((S.f < 4) & (S.i % 4 == 0), 1.5)); stack(t, [(30, 2.5, 9, 9), (32.5, 1.5, 7.5, 7.5), (34, .5, 4, 4)], p); put(t, 'peak', (-4.5, 29.5, 4.5), (9, 1, 1.5), p)
    for n in range(3): w = 10 + 1.5 * n; y = 28.5 - 1.5 * n; la = lambda S: PAT['lamellar'](S, c, d); put(t, 'neck_%d' % n, (-w / 2, y, -5.5 - .5 * n), (w, 1.5, 1.5), la, .02); pair(t, 'side_%d' % n, w / 2 - 1, y, -4 - .5 * n, (1, 1.5, 6), la, .01)
    for s, n in ((-1, 'r'), (1, 'l')): bone(t, 'brim_' + n, (s * 1.0, 31, 5), (0, 0, -s * 32)); put(t, 'horn_' + n, (s * 1 - .5, 31, 5), (1, 6 if sp.get('horns', 1) else 2.5, .5), metal(GOLD), .05, 'brim_' + n)
    badge(t, GOLD, 30.5, 4.75, 2, 1.5)


def jingasa(t, sp): c = HC(sp, '#2b2623'); p = lambda S: (S.base(c, LEATHER, amp=.12), S.mul(S.f == BOT, .5), S.mix((S.f == TOP) & (S.edge() == 0) & (S.r(3) < .5), C(c) * 1.8, .5)); stack(t, [(30, .5, 15, 15), (30.5, 1, 12, 12), (31.5, 1, 9, 9), (32.5, 1, 6, 6), (33.5, 1, 3, 3)], p); badge(t, GOLD, 30.75, 6, 2, 1)
def fur_hat(t, sp):
    fu = lambda S: PAT['fur'](S, sp.get('hat_col2', '#5b4330'), None); top = cl(HC(sp, '#7a2f2a')) if not sp.get('iron') else ST({'hat_col': '#8d949a'}); stack(t, [(29.5, 2.5, 10.5, 10.5)], fu, 'fur'); stack(t, [(32, 1.5, 8.5, 8.5), (33.5, 1.5, 6, 6), (35, 1, 3, 3), (36, 2, 1, 1)], top); pair(t, 'flap', 4.5, 25, -2.5, (1, 4.5, 3.5), fu); put(t, 'back', (-4.5, 25.5, -5.5), (9, 4, 1), fu)
def ushanka(t, sp): fu = lambda S: PAT['fur'](S, sp.get('hat_col2', '#77705f'), None); stack(t, [(30, 3, 9.5, 9.5), (33, 1, 8, 8)], cl(HC(sp, '#8a8070'))); put(t, 'front', (-4.5, 30, 4.75), (9, 3, 1), fu); pair(t, 'side', 4.75, 29.5, -4.5, (1, 3.5, 8.5), fu); put(t, 'back', (-4.5, 28, -5.5), (9, 4.5, 1), fu); badge(t, '#b3342c', 31, 5.75, 1.5, 1.5)
def papakha(t, sp): stack(t, [(30, 4.5, 9.5, 9.5), (34.5, .5, 8.5, 8.5)], lambda S: PAT['fur'](S, HC(sp, '#6f6a62'), None)); badge(t, GOLD, 31.5, 4.75, 1.5, 1.5)
def bearskin(t, sp): stack(t, [(29.5, 7, 10, 10), (36.5, 1.5, 9, 9), (38, 1, 6.5, 6.5)], lambda S: PAT['fur'](S, HC(sp, '#2a2421'), None)); sp.get('hat_plate', 1) and badge(t, GOLD, 30.5, 5, 5, 3.5); plume(t, sp.get('plume', RED), 5, 31, 0, 6)


def tricorne(t, sp):
    c, l = HC(sp, '#2a2623'), sp.get('hat_col2', WHITE); p = felt(c); e = lambda S: (p(S), S.mix((S.f < 4) & (S.y > 33), l, .9)); stack(t, [(30, 3, 9, 9), (33, .5, 8, 8)], p); put(t, 'brim_a', (-6.5, 30, -6), (13, .5, 6), p, .02); put(t, 'brim_b', (-4.5, 30, 0), (9, .5, 5), p, .01); put(t, 'brim_c', (-1.5, 30, 4.5), (3, .5, 3), p, 0)
    for s, n in ((1, 'r'), (-1, 'l')): bone(t, 'brim_' + n, (0, 30, 8), (0, s * 27, 0)); put(t, 'flap_' + n, (-.25, 30, -7.5), (.5, 3.5, 15.5), e, .03, 'brim_' + n)
    put(t, 'flap_back', (-6.5, 30, -6.5), (13, 3.5, .5), e); put(t, 'cockade', (4.25, 31, -1), (1.5, 2, 2), cl(sp.get('cockade', '#1d1b1a')))


def bicorne(t, sp):
    c, l = HC(sp, '#26231f'), sp.get('hat_col2', GOLD); p = felt(c); stack(t, [(30, 2.5, 9, 9)], p)
    for n, z, u in (('front', 4.5, 0), ('back', -5.5, 1)):
        for i, (w, y, h) in enumerate(((16, 30, 2), (13, 32, 1.5), (9, 33.5, 1.5), (5, 35, 1))): put(t, f'{n}_{i}', (-w / 2, y + u * .5, z - (1, -1)[u] * (0, 1.5, 3, 4)[i]), (w, h, 1), lambda S: (p(S), S.mix((S.f < 4) & (S.i < 1) | (S.f < 4) & (S.i == S.fw - 1), l, .8)), .05)
    put(t, 'cockade', (1.5, 31, 5.5), (2, 2, .5), lambda S: (S.base(RED, CLOTH), S.mix((S.f == F) & (S.edge() > 0), WHITE, 1)))


def shako(t, sp):
    """shako_kind: french (wider above, plate, pompon), british (high front), russian (hollow top, long plume), prussian (oilcloth cover)"""
    k = sp.get('shako', 'french'); c = HC(sp, '#232021'); p = (lambda S: (S.base(c, LEATHER, amp=.14), S.fold(S.y - 33 + .3 * S.x, S.f < 4, .6))) if k == 'prussian' else felt(c); co = sp.get('cords', WHITE)
    def body(S): p(S); k != 'prussian' and S.mix((S.f < 4) & (S.y < 30.8), '#15130f', .8, LEATHER); co and k != 'prussian' and S.base(co, CLOTH, (S.f < 4) & (np.abs(S.y - (34.6 if k != 'british' else 33.5) + 1.6 * np.cos(np.clip(across(S), -4.5, 4.5) * .33)) < .35) & (S.f != B), amp=.06)
    if k == 'british': stack(t, [(30, 4.5, 9, 9)], body); put(t, 'high_front', (-4.5, 30, 4), (9, 7, 1), body, .12)
    else: stack(t, [(30, 2.5, 9, 9), (32.5, 2, 9.5, 9.5), (34.5, 1.5, 10.5, 10.5)], body)
    if k == 'russian': pair(t, 'horn', 3, 36, -4.5, (2.5, 1, 9), p, .08)
    put(t, 'peak', (-4, 30, 4.5), (8, .5, 2), leather('#1b1917')); k != 'prussian' and badge(t, sp.get('badge', GOLD), 31.5, 5.25 if k != 'british' else 5, 2.5, 2.5)
    if k == 'british': plume(t, sp.get('plume', WHITE), 4.5, 32, 3, 6, 1.5)
    elif k == 'russian': plume(t, sp.get('plume', '#1b1a1a'), 0, 35, 4.5, 7, 1.5)
    elif k == 'french': plume(t, sp.get('plume', RED), 0, 35.5, 4.5, 2.5 if not sp.get('tall') else 6, 2)


def kepi(t, sp): men.cap(t, {'cap_flop': 5, **sp, 'cap_col': HC(sp, '#2b3450')})
def slouch(t, sp): men.slouch(t, {**sp, 'hat_col': HC(sp, '#6b5a44')}); sp.get('plume') and plume(t, sp['plume'], 5, 31, -2, 5)
def pith(t, sp): p = cl(HC(sp, '#cdbd96')); stack(t, [(30, .5, 11.5, 13), (30.5, 2.5, 9.5, 10), (33, 1, 7.5, 8), (34, .5, 4, 4)], p); put(t, 'peak', (-4, 29.5, 6), (8, .5, 1.5), p); put(t, 'tail', (-4, 29.5, -8), (8, .5, 2), p); badge(t, GOLD, 31, 5, 2, 2)
def pickelhaube(t, sp):
    c = HC(sp, '#201d1b'); cov = sp.get('cover'); p = cl(cov) if cov else leather(c, '#5b4a3a'); stack(t, [(30, 2, 9, 9), (32, 1.5, 8, 8), (33.5, .5, 6, 6)], p); put(t, 'peak', (-4, 30, 4.5), (8, .5, 1.5), p); put(t, 'neck', (-4, 29, -6), (8, 1.5, 1.5), p); q = p if cov else brass
    stack(t, [(34, .5, 3, 3), (34.5, 1.5, 1.5, 1.5), (36, 1.5, 1, 1), (37.5, 1, .5, .5)], q, 'spike'); not cov and badge(t, GOLD, 30.5, 4.75, 4, 2.5)
def brodie(t, sp): p = ST(sp, '#5f5d40'); stack(t, [(30.5, .5, 14, 15), (31, 1.5, 10, 11), (32.5, .5, 8, 9)], lambda S: (p(S), S.mul(S.f == BOT, .5))); pair(t, 'strap', 4, 25, .5, (.5, 5.5, .5), leather('#6b4a2c'))
def adrian(t, sp): p = ST(sp, '#70839a'); stack(t, [(30, .5, 11, 13), (30.5, 2, 9, 9.5), (32.5, 1, 7.5, 8)], lambda S: (p(S), S.mul(S.f == BOT, .55))); put(t, 'comb', (-.5, 33, -4.5), (1, 1.5, 8), p); badge(t, sp.get('badge', '#93a3b5'), 30.75, 4.75, 2, 2); pair(t, 'strap', 4, 25, .5, (.5, 5, .5), leather('#4a3524'))
def stahlhelm(t, sp): p = ST(sp, '#565c50'); stack(t, [(30, 3, 9.5, 10), (33, 1, 8, 8.5), (34, .5, 5.5, 6)], p); pair(t, 'side', 4.5, 27, -4.5, (1, 3, 7), p, .08); put(t, 'back', (-5.5, 26.5, -6.5), (11, 3, 2), p, .07); put(t, 'back_b', (-5, 29.5, -5.5), (10, 1, 1), p, .06); put(t, 'peak', (-5, 29.5, 4.5), (10, 1, 1.5), p, .06); pair(t, 'lug', 4.75, 31, 1, (.5, 1, 1), p) if sp.get('lugs', 1) else badge(t, '#2a2a2a', 31, 0, 1, 1, 5)
def m1(t, sp): c = HC(sp, '#4f5136'); p = lambda S: (S.base(c, CLOTH, amp=.1), S.mul((S.i + S.j) % 2 == 0, .8 if sp.get('net', 1) else 1), S.mul(S.f == BOT, .5)); stack(t, [(29.5, 2.5, 10, 10.5), (32, 1.5, 9, 9.5), (33.5, .5, 6.5, 7)], p); put(t, 'peak', (-4.5, 29.5, 5), (9, .5, 1), p); pair(t, 'strap', 4, 25, .5, (.5, 4.5, .5), cl('#8a7f5c')); put(t, 'band', (-5, 30, -5.5), (10, .5, 11), cl('#6f6a48'), .14)
def ssh40(t, sp): p = ST(sp, '#4c5638'); stack(t, [(29.5, 1, 10.5, 12), (30.5, 2, 9.5, 10), (32.5, 1, 8, 8.5), (33.5, .5, 5.5, 6)], p); badge(t, '#b3342c', 31, 5, 1.5, 1.5)
def field_helmet(t, sp): p = ST(sp, '#6a6443'); stack(t, [(29.5, .5, 10.5, 11.5), (30, 2.5, 9.5, 9.5), (32.5, 1, 8, 8), (33.5, .5, 5, 5)], lambda S: (p(S), S.mul((S.i + S.j) % 3 == 0, .84))); badge(t, GOLD, 31, 4.75, 1, 1)
def side_cap(t, sp): p = cl(HC(sp, '#5a6150')); bone(t, 'cap_top', (0, 30, 0), (-4, 0, 6)); put(t, 'low', (-4, 30.5, -5), (8, 2, 10), p, .1, 'cap_top'); put(t, 'ridge', (-2, 32.5, -4.5), (4, 1.5, 9), p, .05, 'cap_top'); put(t, 'badge', (-.5, 31.5, 5), (1, 1, .5), metal(sp.get('badge', SILVER)), .05, 'cap_top')
def officer_cap(t, sp):
    c, d = HC(sp, '#5b6250'), sp.get('hat_col2', '#2c2b2a'); stack(t, [(30, 2, 9, 9)], cl(d), 'band'); bone(t, 'cap_top', (0, 32, -4), (-9, 0, 0)); stack(t, [(31.5, 1.5, 11, 11.5), (33, .5, 9.5, 10)], lambda S: (cl(c)(S), sp.get('piping') and S.mix((S.f < 4) & (S.j == S.fh - 1), sp['piping'], .9)), 'crown', 'cap_top'); bone(t, 'cap_visor', (0, 30.5, 4.5), (16, 0, 0)); put(t, 'peak', (-4, 30, 4.5), (8, .5, 2.5), leather(sp.get('peak', '#1b1917')), .03, 'cap_visor'); badge(t, sp.get('badge', GOLD), 30.5, 4.75, 2, 1.5)
def field_cap(t, sp): p = cl(HC(sp, '#8a7c50')); stack(t, [(30, 2.5, 9, 9), (32.5, .5, 7.5, 7.5)], p); put(t, 'peak', (-3.5, 30, 4.5), (7, .5, 2), p); badge(t, '#c9a63a', 31, 4.6, 1, 1); sp.get('flap') and (put(t, 'flap_b', (-4.5, 24.5, -5), (9, 5.5, .5), p), pair(t, 'flap_s', 4.25, 25, -4.5, (.5, 5, 4), p))
def flat_cap(t, sp): p = cl(HC(sp, '#5d5347')); stack(t, [(30.5, 1.5, 10, 10.5), (32, .5, 8.5, 9)], p); put(t, 'peak', (-4, 30, 4.5), (8, .5, 2), p)
def bandana(t, sp): p = cl(HC(sp, RED)); stack(t, [(29.5, 1.5, 9, 9)] + ([] if sp.get('band') else [(31, 1.5, 9, 9), (32.5, .5, 7.5, 7.5)]), p); put(t, 'knot', (-1, 29, -5.5), (2, 1.5, 1), p); put(t, 'end', (-1.5, 26, -5.25), (1.5, 3.5, .5), p)
def tiara(t, sp): p = cl(HC(sp, '#c79a3e')); stack(t, [(29.5, 3, 9, 9), (32.5, 2, 7.5, 7), (34, 1.5, 5, 3, 1.5)], p); neck(t, p, 23.5); put(t, 'chin', (-4.5, 23.5, 3.5), (9, 1, 1), p); put(t, 'band', (-4.5, 29.5, -4.5), (9, 1, 9), cl(sp.get('hat_col2', '#6d3a78')), .16)
def bork(t, sp): p = felt(HC(sp, '#ddd6c6')); stack(t, [(30, 2, 9, 9)], metal(GOLD) if sp.get('gilt') else cl(sp.get('hat_col2', RED)), 'band'); stack(t, [(32, 4, 8.5, 6.5, 1), (36, 1, 8, 7)], p); put(t, 'fall_a', (-4, 33, -5.5), (8, 4, 3), p); put(t, 'fall', (-4, 22, -6.5), (8, 12.5, 1.5), p); badge(t, GOLD, 31, 4.6, 1.5, 4)
def feather_hat(t, sp): p = cl(HC(sp, '#9b2c2c')); stack(t, [(30, 1.5, 9, 9), (31.5, 1, 14, 14), (32.5, .5, 11, 11)], lambda S: (p(S), S.mix((S.f < 4) & (S.i % 6 < 1), sp.get('hat_col2', '#d9a93c'), .9))); [(bone(t, b, (x, 32, -3), (-38, 0, r)), put(t, 'feather_' + b, (x - 1, 32, -3.5), (2, 7, 1), lambda S, c=c: PAT['fur'](S, c, None), .03, b)) for b, x, r, c in (('brim_r', -2, 24, '#d9d2c2'), ('brim_l', 1.5, -14, sp.get('hat_col2', '#d9a93c')))]
def head_ring(t, sp): stack(t, [(31.5, 1, 7.5, 7.5)], leather('#1c1917', '#4a4038'), 'ring'); put(t, 'band', (-4.5, 29.5, -4.5), (9, 1, 9), lambda S: PAT['fur'](S, sp.get('hat_col', '#8a6a3e'), None), .08); sp.get('plume', 1) and plume(t, sp.get('plume', '#cfc8b8'), 2, 30.5, -5, 7, 1)
def celtic(t, sp): p = metal(HC(sp, '#b08a4a')); stack(t, [(30, 2, 9, 9), (32, 1.5, 7.5, 7.5), (33.5, 1, 5, 5), (34.5, 1.5, 1.5, 1.5)], p); put(t, 'neck', (-4, 29.5, -6), (8, .5, 2), p); pair(t, 'cheek', 4, 25, .5, (.5, 5, 2.5), p)
def great_helm(t, sp): p = ST(sp); q = lambda S: (p(S), S.mix((S.f == F) & (np.abs(S.y - 28.2) < .4) & (np.abs(S.x) < 3.6), '#0c0c0d', 1), S.mix((S.f == F) & (np.abs(S.x) < .5) | (S.f == F) & (np.abs(S.y - 29.2) < .3), GOLD, .9, BRASS), S.mix((S.f == F) & (S.y < 27) & (S.i % 2 == 0) & (S.j % 2 == 0) & (np.abs(S.x) > 1), '#141415', 1)); stack(t, [(23.5, 8, 9.5, 9.5), (31.5, 1.5, 9, 9), (33, .5, 7.5, 7.5)], q)
def coif(t, sp): m = mail('#8f969b', .15); stack(t, [(29.5, 2.5, 9, 9), (32, .5, 8, 8)], m); neck(t, m, 24); pair(t, 'edge', 3.5, 24, 4, (1, 6, .5), m, .07); put(t, 'chin', (-4, 23.5, 3.5), (8, 1, 1), m, .08); collar_mail(t, m)
def headscarf(t, sp): p = cl(HC(sp, '#8a4a42')); stack(t, [(30, 2, 9, 9), (32, .5, 8, 8)], p); neck(t, p, 24.5); put(t, 'knot', (-1, 23.5, 3.75), (2, 1.5, 1), p)
def hood(t, sp): M.hood(t, HC(sp, '#5a4a38'))
HAT = dict(galea=galea, corinthian=corinthian, nasal=nasal, spangenhelm=spangenhelm, kettle=medieval('kettle'), bascinet=medieval('open'), visor_bascinet=medieval('klapp'), hounskull=medieval('hounskull'), great_helm=great_helm, coif=coif, celtic=celtic, hood=hood, turban=turban, kabuto=kabuto, jingasa=jingasa, tiara=tiara, bork=bork, feather_hat=feather_hat, head_ring=head_ring,
           fur_hat=fur_hat, papakha=papakha, ushanka=ushanka, bearskin=bearskin, tricorne=tricorne, bicorne=bicorne, shako=shako, kepi=kepi, slouch=slouch, pith=pith, pickelhaube=pickelhaube, brodie=brodie, adrian=adrian, stahlhelm=stahlhelm, m1=m1, ssh40=ssh40, field_helmet=field_helmet, field_cap=field_cap, side_cap=side_cap, officer=officer_cap, flat_cap=flat_cap, bandana=bandana, headscarf=headscarf)
SHUT = {'corinthian', 'coif', 'hood', 'tiara', 'bascinet', 'visor_bascinet', 'hounskull', 'great_helm', 'headscarf', 'bork'}          # nothing of the hair is seen behind
def shut(sp): return sp.get('hat') in SHUT or sp.get('hat') in ('nasal', 'kettle') and sp.get('coif', 1) and sp.get('coif_mail', 1) or sp.get('hat') in ('turban', 'spangenhelm') and sp.get('coif') or sp.get('hat') == 'field_cap' and sp.get('flap')


# ---------------------------------------------------------------- gear
def gear(t, sp):
    g = sp.get('gear', {}); bx = lambda n, o, s, p, e=.05, b='body': t.box(n, b, o, s, p, e); le = lambda c: leather(c, C(c) * 1.6)
    if g.get('sash'): bx('sash', (-4.5, 12, -2.5), (9, 2.5, 5), lambda S: (S.base(g['sash'], SILK, amp=.1), S.mul((S.f < 4) & ((S.y + .15 * S.x + 40) % 1 < .5), .76)), .09); t.bone('sash_ends', 'body', (4.5, 13, 0), (0, 0, 4)); bx('sash_end', (4.5, 7.5, -1), (.5, 5.5, 1.5), stuff(g['sash']), .05, 'sash_ends')
    if g.get('belt'): bx('belt', (-4.5, 12.5, -2.5), (9, 1.5, 5), le(g['belt']), .11); g.get('buckle', GOLD) and bx('buckle', (-.75, 12.5, 2.5), (1.5, 1.5, .5), metal(g.get('buckle', GOLD)), .08)
    if g.get('pouches'):
        k, c = g['pouches'].split(); n = {'mauser': (-4, -2.75, 1.25, 2.5), 'pair': (-4, 2), 'big': (-4.25, 1.75)}[k]; w, h, d = {'mauser': (1.5, 2, 1), 'pair': (2, 2.5, 1), 'big': (2.5, 4, 1.5)}[k]
        for i, x in enumerate(n): bx('pouch_%d' % i, (x, 11.5 if k != 'big' else 12, 2.5), (w, h, d), lambda S: (stuff(c)(S) if k == 'big' else le(c)(S), S.mul((S.f < 4) & (np.abs(S.y - S.frm[1] - S.size[1] * .6) < .3), .6)), .04)
    if g.get('pack'):
        t.bone('pack', 'body', (0, 18, -2)); c, r = (g['pack'].split() + [None])[:2]; lo = g.get('pack_low', 15); fur = g.get('pack_fur')
        bx('pack', (-4, lo, -5), (8, 23 - lo, 3), (lambda S: PAT['fur'](S, c, None)) if fur else (lambda S: (stuff(c)(S), S.mul((S.f == B) & (np.abs(S.y - 20) < .3), .6), S.mix((S.f == B) & (np.abs(np.abs(S.x) - 2) < .3), '#4a3524', .8))), .02, 'pack')
        if r: bx('pack_roll', (-5, 22.5, -5.5), (10, 2.5, 2.5), lambda S: (stuff(r)(S), S.mix((S.f < 4) & (np.abs(np.abs(S.x) - 2.5) < .3), '#3a2c22', .9), S.mul(np.isin(S.f, (R, L)) & (np.hypot(S.y - 23.75, S.z + 4.25) % 1 < .5), .6)), .04, 'pack')
        if g.get('tin'): bx('mess_tin', (-2, 18, -6.5), (4, 3, 1.5), le(g['tin']), .03, 'pack')
    if g.get('box'): t.bone('cartridge_box', 'body', (-4.5, 12.5, -2.6), (0, 15, 0)); bx('box', (-5.75, 9, -5.1), (4.5, 4, 2), le(g['box']), .04, 'cartridge_box'); g.get('box_plate', GOLD) and bx('box_plate', (-4.25, 10.5, -5.6), (1.5, 1.5, .5), metal(g.get('box_plate', GOLD)), .02, 'cartridge_box')
    if g.get('haversack'): c = g['haversack']; t.bone('haversack', 'body', (5, 13, -1.5), (0, 0, 2)); bx('haversack', (4.5, 7.5, -3.5), (1.5, 5, 4), lambda S: (stuff(c)(S), S.mul((S.f == L) & (np.abs(S.y - 10) < .3), .6)), .03, 'haversack')
    if g.get('canteen'): t.bone('canteen', 'body', (-6 if g.get('canteen_r') else 6, 13, -1.5), (0, 0, 0)); men.canteen_boxes(t, g['canteen'], 'canteen', (-6.5 if g.get('canteen_r') else 5.5, 7.5, -3.5), 'canteen')
    if g.get('scabbard'):                    # 'sword #colour', 'short #colour' (right hip of the Romans: gladius), 'curved #colour', 'bayonet #colour'
        k, c = g['scabbard'].split(); l = {'sword': 13, 'curved': 12.5, 'short': 8.5, 'bayonet': 7.5}[k]; t.bone('scabbard', 'body', (5, 12.5, .5), ({'sword': 28, 'curved': 42, 'short': 10, 'bayonet': 8}[k], 0, 3)); w = 1 if k == 'bayonet' else 1.5
        bx('scabbard', (4.75, 12.5 - l, 0), (.5 if w > 1 else 1, l, w), le(c), .06, 'scabbard'); bx('scabbard_tip', (4.75, 12 - l, 0), (.5 if w > 1 else 1, 1.5, w), metal(g.get('scabbard_metal', GOLD)), .1, 'scabbard')
        if k != 'bayonet': t.box('hilt_guard', 'scabbard', (4.25, 12.5, -.75), (1.5, .5, 3), metal(g.get('hilt', GOLD)), .05, 'sword_in'); t.box('hilt_grip', 'scabbard', (4.75, 13, .25), (.5, 4 if g.get('two_hands') else 2.5, 1), le(g.get('grip', '#3a2a20')), .08, 'sword_in')
    if g.get('holster'): t.bone('holster', 'body', (-4.7, 12.5, -.5), (0, 0, -3)); bx('holster', (-5.5, 8, -1), (1, 5, 2.5), le(g['holster']), .03, 'holster')
    if g.get('quiver'): t.bone('arrow_bag', 'body', (-5, 12.5, -1), (20, 0, -4)); bx('quiver', (-6.5, 4, -2.5), (1.5, 9, 3), le(g['quiver']), .03, 'arrow_bag'); t.box('quiver_arrows', 'arrow_bag', (-6.5, 13, -2.5), (1.5, 3, 3), lambda S: (S.base('#cfc8b8', PAPER, amp=.2), S.mul(S.i % 2 == 1, .55)), -.1, 'arrows')
    if g.get('roll'): men.roll(t, g['roll'].split())
    if g.get('cloak'):
        c = g['cloak']; t.bone('cloak', 'body', (0, 23.5, -2), (5, 0, 0)); p = stuff(c); bx('cloak', (-5, g.get('cloak_low', 5), -3.5), (10, 18.5 - g.get('cloak_low', 5) + 5, 1), lambda S: (p(S), S.fold(((across(S) + 40 + S.n(4, 61)) % 2.5) - 1.2, S.f < 4, .9)), .04, 'cloak'); bx('cloak_top', (-5, 22.5, -3), (10, 2, 5.5), p, .06, 'cloak'); bx('cloak_pin', (2, 22.5, 2.5), (1.5, 1.5, .5), metal(GOLD), .05, 'cloak')
    if g.get('tin_case'): bx('mask_tin', (-2, 12.5, -5), (4.5, 2.5, 2.5), steel(g['tin_case'], .2), .04)
    if g.get('mask_bag'): bx('mask_bag', (-2, 17.5, 2.5), (4, 4, 1.5), stuff(g['mask_bag']), .03)
    if g.get('grenades'): [bx('grenade_%d' % i, (x, 13.5, 2.5), (1, 1.5, 1), steel('#4c5236', .1), .05) for i, x in enumerate((-3.5, 2.5))]
    if g.get('apron'): [t.box('apron_%s' % n, 'skirt_' + n, (x, 7.5, 2.5), (1.5, 4.5, .5), lambda S: (S.base('#5a3b26', LEATHER), S.mix((S.f == F) & (S.j % 2 == 0), SILVER, .9, STEEL)), .03) for n, x in (('r', -1.5), ('l', 0))]


# ---------------------------------------------------------------- the whole man
LOWARM = {'bracers': lambda sp: leather('#5a3b26', '#8a6a48'), 'kote': lambda sp: lambda S: (S.base(colour(sp.get('facing'), '#3a3f55'), CLOTH, amp=.1), S.mix((S.f < 4) & (S.i % 3 == 0), '#4b4f54', .9, STEEL)), 'steel': lambda sp: steel('#a9b0b5')}


def man(name, sp, seed, faces):
    sp = {**CUT[sp['cut']], 'dirt': .5, 'sweat': (), **sp}
    if sp.get('plate'): return M.man(name, sp, seed, faces)
    if sp['legs'] == 'bare': sp['legs'] = 'bare ' + sp['skin']
    t = M.Fig(name, seed); t.sp = sp; over = sp.get('over'); low = sp['low']
    for n, p, v in (('body', 'root', (0, 12, 0)), ('head', 'body', (0, 24, 0)), ('arm_r', 'body', (-4, 22, 0)), ('arm_l', 'body', (4, 22, 0)), ('leg_r', 'root', (-2, 12, 0)), ('leg_l', 'root', (2, 12, 0))): t.bone(n, p, v)
    top = coat(sp, over, lines=not over or bool(sp.get('over_lines'))); sk = coat(sp, sp.get('skirt_of') or (over if sp.get('over_skirt') else None), not over)
    t.box('head', 'head', (-4, 24, -4), (8, 8, 8), lambda S: M.face(S, sp, 'calm'), skin=True); t.box('body', 'body', (-4, 12, -2), (8, 12, 4), top, skin=True)
    for n, x in (('r', -8), ('l', 4)): t.box('arm_' + n, 'arm_' + n, (x, 12, -2), (4, 12, 4), sleeve(sp, n), skin=True)
    for n, x in (('r', -4), ('l', 0)): t.box('leg_' + n, 'leg_' + n, (x, 0, -2), (4, 12, 4), leg(sp, n), skin=True)
    hat = sp.get('hat') if sp.get('hat') not in (None, 'none') else None; M.hair(t, {**sp, 'hat': None if not hat else 'hood' if shut(sp) else 'kettle', 'style': 'short' if hat and sp.get('style') in ('messy', 'shaggy') else sp.get('style', 'short')}); M.beard(t, sp)
    if hat and (shut(sp) or hat in ('galea', 'celtic', 'spangenhelm', 'fur_hat', 'mongol')): t.boxes = [b for b in t.boxes if not b['name'].startswith('beard_cheek')]
    if hat: t.bones.setdefault('cap', dict(parent='head', pivot=[0, 30, 0], rest=[0, 0, 0], note='hat')); HAT[hat](t, sp); sp.get('crown') and M.crown(t)
    if over or sp.get('stout'): t.box('chest', 'body', (-4, 12.5 if over else 13, -2), (8, 11.5 if over else 11, 4), top, .32 if over else .25)
    if low < 12:
        d = sp.get('skirt', 5); z0 = -2.5
        for n, x in (('r', -4.5), ('l', 0)): t.bone('skirt_' + n, 'body', (-2 if n == 'r' else 2, 12.5, 0)); t.box('skirt_' + n, 'skirt_' + n, (x, low, z0), (4.5, 12.5 - low, d), sk, .03 if n == 'r' else .04)
        if sp.get('under'): u = sp['under'].split(); [t.box('under_' + n, 'skirt_' + n, (x, float(u[-1]), -2.5), (4.5, low - float(u[-1]) + .5, 5), stuff(' '.join(u[:-1])), -.08) for n, x in (('r', -4.5), ('l', 0))]
    else: t.box('hem', 'body', (-4, 11.5, -2), (8, 1.5, 4), stuff(sp['coat']), .24)
    co = sp.get('collar', 'stand' if sp['cut'] in ('coatee', 'frock', 'jacket') else 'fold' if sp['cut'] in ('service', 'greatcoat', 'suit', 'tailcoat') else None); fc = sp.get('collar_col') or sp.get('facing') or colour(sp['coat'])
    if co == 'stand': t.box('collar', 'body', (-2.5, 23.5, -2.5), (5, 1.5, 5), stuff(colour(fc)), .02)
    if co == 'fold': t.box('collar', 'body', (-3, 22.5, -2.5), (6, 1.5, 5), lambda S: (stuff(colour(fc))(S), S.mix((S.f == F) & (np.abs(S.x) < .5), sp.get('shirt', colour(sp['coat'])), .8), S.mix((S.f == F) & (np.abs(np.abs(S.x) - 1.75) < .6) & (S.j == 1), sp['tabs'], 1) if sp.get('tabs') else None), .10)
    if sp.get('scarf'): t.box('scarf', 'body', (-3, 22.5, -3), (6, 2, 6), stuff(sp['scarf']), .08)
    if sp.get('sleeves', 'long') == 'long' and not sp.get('lowarm') and sp.get('cuffs', 1):
        cc = sp.get('cuff_col') or sp.get('facing') or colour(sp.get('sleeve') or sp['coat']); h = 2.5 if sp['cut'] == 'tailcoat' else 1.5
        for n, x in (('r', -8), ('l', 4)): t.box('cuff_' + n, 'arm_' + n, (x, 14, -2), (4, h, 4), (lambda S: mail('#8f969b', .15)(S)) if (sp.get('sleeve') or sp['coat']).startswith('mail') else stuff(colour(cc)), .24 if h > 2 else .18)
    for n, x in (('r', -8), ('l', 4)):
        o = x - .5 if n == 'r' else x + 4; sh = sp.get('shoulder')
        if sp.get('lowarm'): t.box('lowarm_' + n, 'arm_' + n, (x, 13.5, -2), (4, 3.5, 4), LOWARM[sp['lowarm']](sp), .2)
        if sh == 'plates': t.box('shoulder_' + n, 'arm_' + n, (x, 21, -2), (4, 3, 4), stuff(over), .34)
        if sh == 'sode': t.box('sode_' + n, 'arm_' + n, (o - .25 if n == 'r' else o, 18, -2.5), (1, 5.5, 5), stuff(over), .05); t.box('sode_top_' + n, 'arm_' + n, (x, 23, -2), (4, 1, 4), stuff(over), .2)
        if sh in ('epaulettes', 'straps', 'wings'):
            c = sp.get('shoulder_col', GOLD); t.box('shoulder_' + n, 'arm_' + n, (x if n == 'r' else x, 24, -1.5), (4, .5, 3), stuff(c) if sh != 'epaulettes' else metal(c), .02)
            if sh != 'straps': t.box('fringe_' + n, 'arm_' + n, (o, 22.5, -2), (.5, 2, 4), lambda S: (S.base(c, CLOTH, amp=.1), S.mul((S.f < 4) & (S.i % 2 == 0), .7)), .1)
        if sh == 'cap': t.box('shoulder_' + n, 'arm_' + n, (x, 21, -2), (4, 3, 4), stuff(over if over and not over.startswith('cloth') else sp['coat']), .24)
    legs_boxes(t, sp); gear(t, sp)
    for e in sp.get('extra', ()): EXTRA[e](t, sp)
    t.sheets(); t.faces = {}; hb = next(b for b in t.boxes if b['name'] == 'head')
    for ex in faces:
        S = Surf(hb['frm'], hb['size'], hb['S'].seed); M.face(S, sp, ex); im, sh = t.img['skin'].copy(), t.img['skin_s']; t.stamp(im, sh.copy(), hb, S); t.faces[ex] = (im, sh)
    return t


def shins_fur(t, sp): [t.box('cow_tail_' + n, 'leg_' + n, (x, 2, -2), (4, 4, 4), lambda S: PAT['fur'](S, '#cfc6b2', None), .35) for n, x in (('r', -4), ('l', 0))]; [t.box('arm_tail_' + n, 'arm_' + n, (x, 18.5, -2), (4, 2.5, 4), lambda S: PAT['fur'](S, '#cfc6b2', None), .3) for n, x in (('r', -8), ('l', 4))]
def pelt(t, sp): t.box('pelt', 'body', (-5, 21, -3), (10, 3.5, 6), lambda S: PAT['fur'](S, sp.get('pelt', '#6b563f'), None), .1)
def torc(t, sp): t.box('torc', 'body', (-2.5, 23, -2.5), (5, 1, 5), metal(GOLD), .12)
def puffs(t, sp): [t.box('puff_' + n, 'arm_' + n, (x, 19, -2), (4, 4.5, 4), stuff(sp['sleeve']), .8) for n, x in (('r', -8), ('l', 4))]; [t.box('puff_leg_' + n, 'leg_' + n, (x, 7.5, -2), (4, 4, 4), stuff(sp['legs']), .6 + .02 * (n == 'r')) for n, x in (('r', -4), ('l', 0))]
EXTRA = dict(shins_fur=shins_fur, pelt=pelt, torc=torc, puffs=puffs)
