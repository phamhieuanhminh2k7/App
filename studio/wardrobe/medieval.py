"""Men of about 1380-1430: archers, men-at-arms in plate, nobles. A man is a list of words (see agincourt_1415.py).
Same body, same 2 texels per pixel, same bones as men.py; own faces (mood x mouth), mud, armour, helmets, hoods."""
import numpy as np
from castlib import *
from castlib import _h
import men
from men import hairpaint, leather, brass

MUD, MUD2 = '#4b3927', '#6a543b'; GOLD_C = '#dba936'; RED_C = '#b01f22'; BLUE_C = '#24419c'; STEEL_C = '#b3bbc1'; LINEN = '#b9ae96'

# ---------------------------------------------------------------- faces: brows, eyes, mouth
BROW = dict(normal=[5, 5, 5, 5, 5], low=[5, 5, 6, 6, 6], hard=[5, 5, 5, 6, 6], sad=[6, 5, 5, 4, 4], afraid=[5, 5, 4, 4, 4], up=[4, 4, 4, 4, 4], soft=[5, 5, 5, 5, 4])
FACES = dict(calm=('normal', 'open', 'closed'), look_right=('normal', 'right', 'closed'), look_left=('normal', 'left', 'closed'), half=('normal', 'open', 'half'), open=('normal', 'open', 'open'), scream=('low', 'open', 'scream'),
             shout_shut=('low', 'tight', 'scream'), shut=('soft', 'shut', 'closed'), afraid=('afraid', 'wide', 'afraid'), grit=('low', 'open', 'teeth'), amazed=('up', 'wide', 'o'), eyes_down=('normal', 'down', 'closed'), listening=('soft', 'upward', 'closed'))
MORE = dict(firm=('hard', 'open', 'press'), firm_half=('hard', 'open', 'half'), firm_open=('hard', 'open', 'open'), shame=('sad', 'down', 'down'), shame_half=('sad', 'down', 'half'), shame_open=('sad', 'down', 'open'),
            soft=('soft', 'open', 'smile1'), soft_half=('soft', 'open', 'half'), soft_open=('soft', 'open', 'open'), almost_smile=('soft', 'open', 'smile'), sad=('sad', 'tear', 'down'), sad_half=('sad', 'tear', 'half'), sad_open=('sad', 'tear', 'open'),
            sad_scream=('sad', 'tear', 'scream'), bitter=('low', 'narrow', 'down'), bitter_half=('low', 'narrow', 'half'), bitter_open=('low', 'narrow', 'open'), panic=('afraid', 'wide', 'scream'), proud_scream=('normal', 'open', 'scream'),
            exhausted=('sad', 'tired', 'down'), exhausted_half=('sad', 'tired', 'half'), look_right_firm=('hard', 'right', 'press'), look_left_firm=('hard', 'left', 'press'))
JAWS = {k: {'scream': 1.5, 'open': 1.0, 'o': 1.0, 'half': .5}.get(v[2], 0) for k, v in {**FACES, **MORE}.items()}
men.JAW.update({k: v for k, v in JAWS.items() if v and k not in men.JAW})


def face(S, sp, ex):
    bro, ey, mo = {**FACES, **MORE}[ex]; tone, hc = C(sp['skin']), C(sp['hair']); S.base(tone, SKIN, amp=.05, grain=.035)
    Fr = S.f == F; I, J = S.i, S.j; at = np.zeros((16, 16), int); at[J[Fr], I[Fr]] = np.nonzero(Fr)[0]
    def px(r, c, col, k=1.0, mat=None):
        if 0 <= r < 16 and 0 <= c < 16:
            q = at[r, c]; S.col[q] = S.col[q] * (1 - k) + C(col) * k
            if mat is not None: S.mat[q] = mat
    def both(r, c, col, k=1.0, mat=None): px(r, c, col, k, mat); px(r, 15 - c, col, k, mat)
    dark = tone * np.array([.62, .52, .50]); rose = tone * np.array([1.02, .80, .74]); side = (S.f == R) | (S.f == L); st = sp.get('style', 'short')
    S.mul(S.f == BOT, .72); S.mul(Fr & (J == 15), .88); S.mul((side | (S.f == B)) & (S.y < 24.6), .84)
    for r in (9, 10):
        for c in (2, 3): both(r, c, rose, .35)
    if sp.get('gaunt'):
        for r, c in ((10, 1), (11, 2), (11, 1), (12, 2), (12, 3), (13, 3)): both(r, c, dark, .42)
    if sp.get('age', 0) > 0:
        for c in range(4, 12): px(3, c, dark, .30 * sp['age'])
        both(9, 1, dark, .4 * sp['age']); both(8, 1, dark, .3 * sp['age']); both(11, 4, dark, .3 * sp['age'])
    for c in (3, 4, 5): both(9, c, dark, sp.get('tired', .25) + (.2 if ey == 'tired' else 0))
    if sp.get('freckles'):
        for r, c in ((9, 4), (10, 3), (9, 6), (10, 5), (9, 2), (8, 7)): both(r, c, '#a8623c', .45)
    # nose, long on the king and his brother
    for r in (7, 8, 9): px(r, 7, tone * 1.09); px(r, 8, tone * 1.09)
    px(9, 6, tone * .93); px(9, 9, tone * .93)
    if sp.get('long_nose'): px(10, 7, tone * 1.07); px(10, 8, tone * 1.07); both(10, 6, dark, .5); px(6, 6, dark, .25); px(6, 9, dark, .25)
    else:
        for c in (6, 7, 8, 9): px(10, c, dark, .55)
    # hair on the skin
    if st == 'bowl': hm = (S.f == TOP) | ((S.f == B) & (S.y > 27.5)) | side & (S.y > 28.8); S.mix((S.f == B) & (S.y > 25.4) & (S.y <= 27.5) | side & (S.z < -.8) & (S.y > 26.4) & (S.y <= 28.8), hc, .30)
    else:
        neck = 22.0 if sp.get('long') else 25.0; hm = (S.f == TOP) | ((S.f == B) & (S.y > neck)) | (side & (((S.z < -1.2) & (S.y > neck + .4)) | (S.y > 29.6) | ((S.z < 1.0) & (S.y > 28.8)) | ((S.z > .4) & (S.z < 1.6) & (S.y > 27.4))))
    if st == 'bald': hm &= ~((S.f == TOP) | (S.y > 30))
    else: hm |= Fr & (J < 2) | Fr & (J < 3) & ((I < 3) | (I > 12))
    hairpaint(S, hc, hm); ear = side & (S.z > -1.1) & (S.z < .5) & (S.y > 26.4) & (S.y < 28.8); S.col[ear] = tone * .96; S.mat[ear] = SKIN; S.mul(side & (S.z > -.6) & (S.z < 0) & (S.y > 26.9) & (S.y < 28.3), .74)
    b = sp.get('beard', 'none'); low = (Fr | side) & (S.y < 26.8) & (S.z > -.6)
    if b in ('stubble', 'moustache', 'goatee', 'short_moustache'): S.mix(low & (S.r(31) < .72), hc, .32 if b == 'stubble' else .16)
    if b in ('full', 'long', 'chin', 'mutton', 'greybeard', 'short_beard'):
        q = side & (S.z > .4) & (S.y < 28.6) | Fr & (((I < 3) | (I > 12)) & (J > 9))
        if b != 'mutton': q |= Fr & (J > 13 if b == 'short_beard' else J > 12) | S.f == BOT
        if b == 'short_beard': q |= Fr & (J == 10) & (I > 4) & (I < 11)
        hairpaint(S, hc, q)
    # dirt and mud lie under eyes and mouth, so the feeling stays clear
    sk = (Fr | side) & (S.mat == SKIN); S.spots('#6e5a42', .22 * sp.get('dirt', 1), .38, 2.2, 41, sk)
    if sp.get('facemud'): q = side | Fr & ((I < 2) | (I > 13) | (J < 4) | (J > 9) & ((I < 4) | (I > 11))); S.spots(MUD, .8, sp['facemud'] + .12, 1.7, 141, q)
    # eyes
    iris = C(sp['eyes']); white = C('#ded8ca'); lash = hc * .30 + dark * .35; sh = {'right': -1, 'left': 1}.get(ey, 0); lid = tone * .86
    for base in (2, 10):
        out = base if base == 2 else base + 3
        if ey in ('shut', 'tight'):
            for c in range(4): px(7, base + c, lid); px(8, base + c, lash)
            if ey == 'tight': px(9, out, lash, .5); px(6, out, dark, .4)
            continue
        rows = (6, 7, 8) if ey == 'wide' else (8,) if ey in ('down', 'tired', 'narrow') else (7, 8)
        for r in rows:
            for c in range(4): px(r, base + c, white * (.93 if c in (0, 3) else 1))
        for c in (1, 2):
            if ey == 'upward': px(7, base + c, iris * .8)
            elif ey == 'down': px(8, base + c, iris * .6); px(9, base + c, lash, .5)
            elif ey in ('tired', 'narrow'): px(8, base + c, iris * .8)
            else: px(7, base + c + sh, iris * .55); px(8, base + c + sh, iris)
        if ey in ('down', 'tired', 'narrow'):
            for c in range(4): px(7, base + c, lid if ey != 'narrow' else lash, 1 if ey != 'narrow' else .8); px(6, base + c, dark, .35)
        else:
            for c in range(4): px(rows[0] - 1, base + c, lash, .75)
        if ey == 'tear':
            for r in (9, 10, 11): px(r, base + (1 if base == 2 else 2), '#cfe0e6', .72 if r < 11 else .5, SWEAT)
            px(9, base + (2 if base == 2 else 1), '#cfe0e6', .5, SWEAT)
    bw = hc * .72; thick = sp.get('brow', 1)
    for c, r in enumerate(BROW[bro]):
        both(r, 2 + c, bw, .95)
        if thick > 1 and bro not in ('up', 'afraid', 'sad') or bro == 'low' and c > 1: both(r - 1, 2 + c, bw, .7)
    if bro in ('low', 'hard'): px(5, 7, dark, .6); px(5, 8, dark, .6)
    if bro in ('afraid', 'sad'): [px(3, c, dark, .35) for c in range(5, 11)]
    # mouth
    lip = tone * np.array([.80, .58, .54]); hole = C('#2a0f10'); teeth = C('#cfc6ae'); tongue = C('#8e3f3c'); M = MOUTH
    if mo in ('closed', 'down', 'press', 'smile1', 'smile'):
        for c in range(5, 11): px(12, c, dark * .72)
        for c in (6, 7, 8, 9): px(13, c, lip, .30 if mo == 'press' else .6)
        if mo == 'down': both(13, 4, dark * .8, .85); both(12, 5, tone, .5)
        if mo == 'press': both(12, 4, dark * .8, .8); both(11, 4, dark, .3)
        if mo in ('smile1', 'smile'): both(11, 4, dark * .8, .85 if mo == 'smile' else .5); both(12, 5, dark * .72)
        if mo == 'smile': both(10, 3, dark, .35); both(9, 2, rose, .5); both(11, 5, dark, .3)
    elif mo == 'half':
        for c in range(5, 11): px(11, c, lip, .7); px(12, c, hole, 1, M); px(13, c, hole, 1, M); px(14, c, lip, .8)
        for c in (6, 7, 8, 9): px(12, c, teeth, .9, M)
    elif mo == 'open':
        for r in (11, 12, 13, 14):
            for c in range(5, 11): px(r, c, hole, 1, M)
        for c in range(5, 11): px(10, c, lip, .7); px(15, c, lip, .6)
        for c in (6, 7, 8, 9): px(11, c, teeth, .95, M); px(14, c, tongue, .9, M)
    elif mo == 'scream':
        for r in range(10, 16):
            for c in range(4, 12):
                if not (r in (10, 15) and c in (4, 11)): px(r, c, hole, 1, M)
        for c in range(5, 11): px(10, c, lip, .8); px(11, c, teeth, 1, M); px(15, c, teeth * .80 if 5 < c < 10 else lip, 1, M)
        px(11, 7, teeth * .84, 1, M); px(11, 9, teeth * .86, 1, M)
        for c in (6, 7, 8, 9): px(14, c, tongue, 1, M)
        for r in (9, 10, 11, 12, 13): both(r, 3 if r > 9 else 4, dark, .55)
    elif mo == 'afraid':
        for c in range(5, 11): px(12, c, hole, 1, M); px(13, c, hole, 1, M); px(14, c, lip, .8)
        for c in (6, 7, 8, 9): px(12, c, teeth, .85, M)
        both(13, 4, hole, .9, M); both(14, 4, dark, .5)
    elif mo == 'teeth':
        for c in range(4, 12): px(12, c, teeth * (1 if c % 2 else .82), 1, M); px(11, c, hole, .8, M); px(13, c, hole, .8, M)
        both(11, 3, dark, .5); both(12, 3, dark, .5)
    elif mo == 'o':
        for r in (12, 13, 14):
            for c in (6, 7, 8, 9): px(r, c, hole, 1, M)
        for c in (6, 7, 8, 9): px(11, c, lip, .7)
    for r0, r1, c in sp.get('sweat', ((2, 5, 10), (3, 6, 1))):
        for r in range(r0, r1):
            if S.mat[at[r, c]] == SKIN: px(r, c, tone * 1.17, .75, SWEAT)


# ---------------------------------------------------------------- mud on everything he wears
class Fig(Thing):
    def box(s, name, bone, frm, size, paint, grow=0.0, tag='', skin=False):
        def p(S): paint(S); name != 'head' and soil(S, s.sp, name)
        return super().box(name, bone, frm, size, p, grow, tag, skin)


def soil(S, sp, name=''):
    h, k = sp.get('mud', 0), sp.get('splash', 0)
    if h and sp.get('feet') == 'bare' and name.startswith(('foot', 'leg')):      # bare skin stays skin under the mud: toes and shins are seen
        S.spots(MUD2, .75, .30 + .02 * h, 1.7, 171); S.mix((S.f < 4) & (S.y < .6), MUD, .85); S.mix((S.f == TOP) & (S.z < 2.2) & (S.r(175) < .5), MUD, .5)
    elif h and S.frm[1] < h + 2: S.dirt(MUD2, 0, h + 2.5, .6, 171); S.dirt(MUD, 0, h, .95, 172)
    if k: S.spots(MUD2, .75, k + .05, 1.5, 181); S.spots(MUD, .9, k, 1.5, 181)
    if sp.get('knee'): s = -1 if sp['knee'] == 'r' else 1; S.mix((S.f != B) & (S.y < 7.6 + S.n(1, 9)) & (S.y > 3.4 + 1.6 * S.n(1.2, 10)) & (S.x * s > .1), MUD, .85)


def P_cloth(col, mat=CLOTH, amp=.13, wear=1.35):
    def p(S):
        S.base(col, mat, amp=amp); S.fold(S.y * .8 + S.x * .25 + S.z * .2 - np.floor((S.y * .8 + S.x * .25 + S.z * .2) / 2.6) * 2.6 - 1.3 + (S.n(2, 60) - .5) * 1.6, S.f < 4, .6); S.wear(C(col) * wear, .4, .4)
    return p


def steel(col=STEEL_C, rust=0, lames=0):
    """polished plate; lames = distance of the lines across it"""
    def p(S):
        S.base(C(col) * .87, STEEL, amp=.09, grain=.015, big=4.5)
        if lames: S.mul((S.f < 4) & ((S.y + 40) % lames < .5), .66); S.mul((S.f < 4) & ((S.y + 40.5) % lames < .5), 1.10)
        s = S.f < 4; S.mul(s & (S.j == S.fh - 1), .76); S.mix(s & (S.j == 0) & (S.fh > 2), '#e3e8eb', .38); S.mul(s & (S.i == S.fw - 1) & (S.fw > 3), .90); S.mix((S.r(8) < .03), '#6f777c', .5)
        if rust: S.spots('#6b4a32', .55 * min(1, rust * 1.3), .16 + .14 * rust, 2.4, 91); S.mix(s & (S.j >= S.fh - 2) & (S.r(92) < .55 * rust), '#5f3f2a', .55); S.mul(np.ones(len(S.x), bool), 1 - .12 * rust)
    return p


def mail(col='#8f969b', rust=0):
    def p(S):
        S.base(col, STEEL, amp=.08, grain=.06); S.mul((S.i + S.j) % 2 == 0, .62); S.mul((S.j % 4) == 3, .84)
        if rust: S.spots('#6e4527', .6 * rust, .42, 1.3, 91)
    return p


# ---------------------------------------------------------------- arms on cloth
LILY3 = ['.#.', '###', '###', '.#.', '###']
LILY5 = ['..#..', '..#..', '#.#.#', '#####', '..#..', '.###.', '..#..']
LION = ['##.....#', '.######.', '.#.#..#.']


def across(S): return np.select([S.f == F, S.f == B, S.f == R, S.f == L], [S.x, -S.x, S.z, -S.z], 0.0)


def put(S, m, u, v, art, col, mat=SILK, u0=0, v0=0):
    a = np.array([[c == '#' for c in r] for r in art]); q = m & (u >= u0) & (u < u0 + a.shape[1]) & (v >= v0) & (v < v0 + a.shape[0]); i = np.nonzero(q)[0]; i = i[a[v[i] - v0, u[i] - u0]]; S.col[i] = C(col) * (.94 + .12 * S.r(33)[i])[:, None]; S.mat[i] = mat


def royal(border=None, low=7.0):
    """France modern and England in four fields; border = the brother's white edge"""
    def p(S):
        a = across(S); fb = np.isin(S.f, (F, B)); fr = np.select([S.f == F, S.f == B, S.f == R, S.f == L], [S.x < 0, S.x > 0, S.z > 0, S.z < 0], S.x < 0); top = S.y > 14; blue = fr == top
        S.base(BLUE_C, SILK, amp=.12); S.base(RED_C, SILK, ~blue, amp=.12); v = np.floor(np.where(top, 21 - S.y, 13.5 - S.y) * 2).astype(int); u = np.floor(np.where(a < 0, a + 4, a) * 2).astype(int)
        for u0, v0 in ((0, 0), (4, 0), (2, 7)): put(S, blue & fb, u, v, LILY3, GOLD_C, SILK, u0, v0)
        for v0 in (0, 4, 8): put(S, ~blue & fb, u, v, LION, GOLD_C, SILK, 0, v0)
        us = np.floor(np.where(a < 0, a + 2, a) * 2).astype(int); sd = np.isin(S.f, (R, L))
        for v0 in (0, 7): put(S, blue & sd, us, v, LILY3, GOLD_C, SILK, 0, v0)
        for v0 in (1, 7): put(S, ~blue & sd, us, v, ['###', '###', '.##'], GOLD_C, SILK, 0, v0)
        S.fold(((a + S.y * .15 + 40 + S.n(2, 60)) % 2.7) - 1.3, (S.f < 4) & (S.y < 13), .5); S.mul((S.f < 4) & (S.y > 13.4) & (S.y < 14), .84)
        if border: S.base(border, SILK, (S.f < 4) & ((S.y < low + 1) | (S.y > 23) | fb & (np.abs(S.x) > 2.95) | sd & (np.abs(S.z) < .6)), amp=.10)
        else: S.mix((S.f < 4) & (S.y < low + .5), GOLD_C, .9)
        S.wear('#e8dcc0', .25, .3)
    return p


def lilies(col=BLUE_C, low=7.0):
    def p(S):
        S.base(col, SILK, amp=.12); a = across(S); u = np.floor((a + 40) * 2).astype(int); v = np.floor((24.5 - S.y) * 2).astype(int); r = v // 9; uu = (u + 3 + 4 * (r % 2)) % 8; put(S, S.f < 4, uu, v % 9, LILY5, GOLD_C, SILK, 1, 1)
        S.fold(((a + S.y * .15 + 40 + S.n(2, 60)) % 2.7) - 1.3, (S.f < 4) & (S.y < 13), .5); S.mix((S.f < 4) & (S.y < low + .75), GOLD_C, .95); S.wear('#8fa3da', .3, .3)
    return p


def lord(ground, mark, kind, low=7.5):
    """coats of the French mass: bars, bend, roundels, chevrons, hem"""
    def p(S):
        S.base(ground, SILK if kind != 'plain' else CLOTH, amp=.14); a = across(S); s = S.f < 4
        m = {'bars': (S.y + 40.5) % 5 < 1.6, 'bend': np.abs(a * np.where(S.f == B, -1, 1) + (S.y - 16) * .55) < 1.3, 'roundels': np.hypot((a + 40 + 2 * (np.floor((S.y + 40) / 3.5) % 2)) % 4 - 2, (S.y + 40) % 3.5 - 1.75) < 1.15, 'chevrons': (S.y + np.abs(a) * .9 + 40) % 5 < 1.6, 'pale': np.abs(a) < 1.2, 'plain': S.y < 0}[kind]
        S.base(mark, SILK, s & m, amp=.12); S.fold(((a + S.y * .15 + 40 + S.n(2, 60)) % 2.7) - 1.3, s & (S.y < 13), .6); S.mix(s & (S.y < low + .5), mark, .9); S.wear(C(ground) * 1.3, .4, .35); S.mul(s & (S.y > 13.4) & (S.y < 14), .82)
    return p


def st_george(S, y=19.5, big=False):
    fb = np.isin(S.f, (F, B)); a = np.abs(S.x); w, h, t = (3.0, 3.5, .75) if big else (1.5, 1.75, .5)
    S.base('#cfc8b6', CLOTH, fb & (a < w) & (np.abs(S.y - y) < h), amp=.12); S.mul(fb & (np.abs(a - w - .2) < .25) & (np.abs(S.y - y) < h), .7); S.base(RED_C, CLOTH, fb & (a < w) & (np.abs(S.y - y) < h) & ((a < t) | (np.abs(S.y - y - .25) < t)), amp=.10)


# ---------------------------------------------------------------- dress of the archers
def torso(sp):
    col = C(sp['coat_col']); kind = sp.get('coat', 'pourpoint')
    def p(S):
        S.base(col, LEATHER if kind == 'leather' else CLOTH, amp=.14, grain=.08); fb = np.isin(S.f, (F, B)); Fr = S.f == F; a = across(S); w = S.n(2.4, 60) * 1.6 - .8
        if kind in ('pourpoint', 'jack'): q = (a + 40.25) % 1.5; S.mul((S.f < 4) & (q < .5), .74); S.mul((S.f < 4) & (q >= .5) & (q < 1), 1.08)
        if kind == 'jack': S.mul((S.f < 4) & ((S.y + 40) % 2 < .5) & (S.r(6) < .8), .80)
        S.fold(S.y - 19.6 + .55 * (4 - np.abs(S.x)) + w, fb & (np.abs(S.x) > 1.4), .8); S.fold(S.y - 16.4 - .22 * S.x + w, fb, .7)
        if kind in ('tunic', 'leather'): S.fold(((S.x + S.z + 40 + w * .5) % 2.2) - 1.1, (S.y < 16) & (S.f < 4), .55)
        S.mul(np.isin(S.f, (R, L)) & (np.abs(S.z + .4) < .3), .76); S.mul((S.f < 4) & (S.y > 13.4) & (S.y < 14), .72); S.mul(Fr & (S.y > 23), .8)
        if kind != 'tunic':
            S.mul(Fr & (np.abs(S.x) < .3), .6)
            for y in np.arange(22.75, 13, -1.5): S.mix(Fr & (np.abs(S.y - y) < .26) & (S.x > 0) & (S.x < .5), '#a89468' if kind != 'leather' else '#8d7a55', .9)
        m = Fr & (S.y > 22.2) & (np.abs(S.x) < (S.y - 21.8) * .9); S.base(sp.get('shirt', LINEN), CLOTH, m, amp=.1); S.mix(Fr & (S.y > 23.2) & (np.abs(S.x) < .8), sp['skin'], .9, SKIN)
        if sp.get('hole'): m = (S.f < 4) & (np.hypot(a - 1.8, (S.y - 16.4)) < 1.5 * S.n(.8, 66) + .3); S.base(sp.get('shirt', LINEN), CLOTH, m, amp=.14); S.mul((S.f < 4) & ~m & (np.hypot(a - 1.8, S.y - 16.4) < 1.5), .8)
        if sp.get('patch_col'): m = fb & (np.abs(S.x + 2.4) < 1.1) & (np.abs(S.y - 15.6) < 1.2); S.base(sp['patch_col'], CLOTH, m, amp=.14); S.mul(fb & ((np.abs(np.abs(S.x + 2.4) - 1.3) < .26) & (np.abs(S.y - 15.6) < 1.4)) & (S.j % 2 == 0), .55)
        if sp.get('cross', 1): st_george(S, sp.get('cross_y', 18.75))
        S.spots(MUD2, .28 * sp.get('dirt', 1), .36, 2.6, 71); S.wear(col * 1.35, .4, .35, S.f < 4)
    return p


def sleeve(sp, side):
    s = -1 if side == 'r' else 1; col = C(sp.get('sleeve_col', sp['coat_col'])); tone = C(sp['skin']); up = sp.get('sleeves') == 'rolled'; q = sp.get('coat', 'pourpoint') in ('pourpoint', 'jack') and 'sleeve_col' not in sp
    def p(S):
        xc = S.x - s * (4 + sp.get('armw', 4) / 2); S.base(col, LEATHER if sp.get('coat') == 'leather' and 'sleeve_col' not in sp else CLOTH, amp=.14, grain=.08); w = S.n(2.0, 60) * 1.4 - .7; cuff = 18.0 if up else 14.0
        if q: S.mul((S.f < 4) & ((np.where(np.isin(S.f, (F, B)), xc, S.z) + 40.25) % 1.5 < .5), .78)
        for y0, k in ((18.2, .9), (19.6, .7), (16.2, .6), (22.0, .5)): S.fold(S.y - y0 - .25 * S.z + w, S.y > cuff, k)
        S.mul((S.f < 4) & (S.y > 23.4), .82); S.spots(MUD2, .28 * sp.get('dirt', 1), .36, 2.6, 71); S.wear(col * 1.35, .35, .35, (S.f < 4) & (S.y > cuff))
        h = S.y < cuff; S.base(tone * .97, SKIN, h, amp=.07, grain=.05); S.mul(S.f == BOT, .70)
        if up: S.mix(h & (S.y > 14) & (S.r(77) < .22), sp['hair'], .35)
        S.spots('#5f4c38', .5, .42, 1.6, 75, h); S.mul((S.f < 4) & (S.y < 13) & (S.i % 2 == 1) & np.isin(S.f, (R, L)), .80); S.mul((S.f < 4) & h & (S.y > cuff - .6), .72)
    return p


def leg(sp, side):
    s = -1 if side == 'r' else 1; col = C(sp['hose'] if not isinstance(sp['hose'], tuple) else sp['hose'][side == 'l']); tone = C(sp['skin']); roll = sp.get('rolled')
    def p(S):
        w = S.n(2.2, 60) * 1.6 - .8; xc = S.x - s * 2; S.base(col, CLOTH, amp=.13, grain=.08)
        for y0, k in ((6.0, .8), (7.4, .6), (3.2, .8), (2.0, .7), (9.4, .5)): S.fold(S.y - y0 - .25 * xc * s + w, S.f < 4, k)
        S.mul((S.f == (L if s < 0 else R)), .86); S.wear(col * 1.25, .3, .3, S.f < 4)
        if sp.get('torn') == side: m = (S.f == F) & (np.abs(S.y - 7.2 - .3 * xc) < .9 * S.n(.7, 66) + .2) & (np.abs(xc) < 1.4); S.base(tone * .72, SKIN, m, amp=.1)
        if roll: m = S.y < 5.5; S.base(tone * .93, SKIN, m, amp=.08, grain=.05); S.mul(m & (S.f == F) & (np.abs(xc) < .5), 1.06); S.mul(m & (S.y > 4.6), .7); S.mix(m & (S.r(78) < .12), sp['hair'], .3)
    return p


def foot(sp):
    c = C(sp.get('shoes', '#4a3524')); tone = C(sp['skin'])
    def shoe(S): S.base(c, LEATHER, amp=.16, grain=.08); S.mul((S.f < 4) & (S.y < .5), .6); S.mul((S.f == TOP) & (np.abs(np.abs(S.x) - 2) < .3) & (S.z > 0), .7); S.wear(c * 1.4, .4, .4)
    def bare(S): S.base(tone * .95, SKIN, amp=.08); S.mul((S.f == F) & (S.i % 2 == 1), .66); S.mul((S.f == TOP) & (S.z > 2.4) & (S.i % 2 == 1), .74); S.mix((S.f == TOP) & (S.z > 2.9) & (S.i % 2 == 0), '#d9b8a0', .5); S.mul(S.y < .5, .8)
    return bare if sp.get('feet') == 'bare' else shoe


# ---------------------------------------------------------------- armour on the body
def arm_plate(sp, side):
    ru, c = sp.get('rust', 0), sp.get('steel', STEEL_C)
    def p(S):
        if sp.get('mailarms'): mail('#8a9096', ru)(S); S.base('#5b4632', LEATHER, S.y < 14, amp=.14)
        else:
            steel(c, ru)(S); S.mul((S.f < 4) & (np.abs(S.y - 20.3) < .26), .6); S.mul((S.f < 4) & (np.abs(S.y - 16.8) < .26), .6); S.mul((S.f == B) & (np.abs(S.x - np.sign(S.x) * 6) < .3) & (S.y < 16.8), .66); m = S.y < 14; S.mul((S.f < 4) & m & ((S.y + 40) % 1 < .5), .74)
        S.mul((S.f < 4) & (S.y < 13) & (S.i % 2 == 1) & np.isin(S.f, (R, L)), .78); S.mul(S.f == BOT, .7)
    return p


def leg_plate(sp, side):
    ru, c = sp.get('rust', 0), sp.get('steel', STEEL_C); s = -1 if side == 'r' else 1
    def p(S):
        steel(c, ru)(S); xc = S.x - s * 2; S.mul((S.f == F) & (np.abs(xc) < .5), 1.10); S.mul(np.isin(S.f, (R, L)) & (np.abs(S.z + .3) < .3), .66)
        for y in (3.2, 1.8): S.mix((S.f == B) & (np.abs(S.y - y) < .4), '#4a3524', .9, LEATHER)
        S.mix((S.f == B) & (np.abs(S.y - 9.3) < .4), '#4a3524', .9, LEATHER); mm = (S.y > 9.6); q = S.n(1, 5); S.mul(mm & ((S.i + S.j) % 2 == 0), .62); S.mul((S.f == (L if s < 0 else R)), .86)
        if sp.get('hose_legs'): S.base(sp['hose_legs'], CLOTH, (S.f < 6) & (S.y > 7.5), amp=.14)
    return p


# ---------------------------------------------------------------- the head: hair, hood, helmets
def hair(t, sp):
    h = sp['hair']; st = sp.get('style', 'short'); P = lambda S: (hairpaint(S, h), sp.get('wet') and S.mul(np.ones(len(S.x), bool), .74)); hat = sp.get('hat') or sp.get('hat_later'); under = '' if hat in ('kettle', 'wicker', 'leathercap', 'coif', None) and st != 'bowl' else 'bare'
    if st == 'bowl':
        t.box('hair_top', 'head', (-4.5, 30.5, -4.5), (9, 2, 9), P, .03, 'bare'); t.box('hair_crown', 'head', (-4, 32.5, -4), (8, .5, 8), P, 0, 'bare'); t.box('hair_back', 'head', (-4.5, 27.5, -4.5), (9, 3, 2), P, 0, 'bare')
        for n, x in (('r', -4.5), ('l', 4)): t.box('hair_side_' + n, 'head', (x, 28.5, -2.5), (.5, 2, 5.5), P, 0, 'bare')
        return
    if st == 'bald' or st == 'crop':
        t.box('hair_back', 'head', (-4.5, 25.5, -4.5), (9, 4, 1), P, 0, under)
        if st == 'crop': t.box('hair_top', 'head', (-4, 32, -4), (8, .5, 8), P, .02, 'bare')
        return
    lo = 22.5 if st == 'long' or sp.get('long') else 25.0; z1 = 4.0 if st in ('messy', 'shaggy') else 3.5
    t.box('hair_back', 'head', (-4.5, lo, -4.5), (9, 31 - lo, 1.5), P, 0, under)
    for n, x in (('r', -4.5), ('l', 4)): t.box('hair_side_' + n, 'head', (x, 28 if lo > 23 else 25, -3), (.5, 3 if lo > 23 else 6, z1), P, 0, under)
    t.box('hair_top', 'head', (-4.5, 31, -4.5), (9, 2, 9), P, 0, 'bare')
    if st == 'messy':        # tufts in all directions, a lock on the forehead
        t.box('hair_lock', 'head', (-3, 29.5, 4), (2.5, 2, .5), P, .02, 'bare'); t.box('hair_lock_b', 'head', (1, 30, 4), (2, 1.5, .5), P, 0, 'bare'); t.box('hair_tuft_a', 'head', (-3.5, 33, -2), (3, 1, 4), P, 0, 'bare'); t.box('hair_tuft_b', 'head', (.5, 33, -4), (3, .5, 5), P, 0, 'bare'); t.box('hair_tuft_c', 'head', (-2, 28, -5.5), (4, 2.5, 1), P, 0, under); t.box('hair_tuft_d', 'head', (4.5, 29, -2), (.5, 2, 2.5), P, 0, 'bare')
    if st == 'shaggy': t.box('hair_lock', 'head', (.5, 29.5, 4), (3, 2, .5), P, .02, 'bare'); t.box('hair_fly_r', 'head', (-5, 26.5, -3.5), (.5, 3.5, 3), P, 0, 'bare'); t.box('hair_fly_l', 'head', (4.5, 26.5, -3.5), (.5, 3.5, 3), P, 0, 'bare'); t.box('hair_fly_b', 'head', (-3.5, 24, -5), (7, 5, .5), P, 0, 'bare')


def beard(t, sp):
    if sp.get('beard') == 'short_beard':
        h = C(sp['hair']) * .95; P = lambda S: hairpaint(S, h); t.bone('beard', 'head', (0, 25.5, 2), (0, 0, 0), 'chin beard: goes down with the open mouth'); t.box('beard_chin', 'beard', (-3, 23.5, 3.5), (6, 1.5, 1), P)
        for n, x in (('r', -4.25), ('l', 3.75)): t.box('beard_cheek_' + n, 'head', (x, 24, 1.5), (.5, 3.5, 2.5), P)
    else: men.beard(t, sp)


def hood(t, col, tag='cap', head='head', body='body', y0=0.0):
    """hood with cape and hanging tail"""
    c = C(col); p = P_cloth(col); dk = lambda S: (p(S), S.mul(np.isin(S.f, (B, BOT)) & (S.z > 3.5), .5))
    t.bone('cap', head, (0, 30, 0), (0, 0, 0), 'the hood'); t.bone('hood_tail', 'cap', (0, 31, -5), (8, 0, 0), 'tail of the hood, swings rx +-25'); t.bone('cape', body, (0, 23, 0), (0, 0, 0), 'collar of the hood, belongs to the head man')
    def frame(S): p(S); S.mul((S.f == F) & (S.edge() == 0) & (S.r(3) < .5), .78)
    t.box('hood_top', 'cap', (-4.5, 30.5, -4.5), (9, 2.5, 9.5), frame, .14, tag); t.box('hood_ridge', 'cap', (-2.5, 33, -4.5), (5, .5, 7), p, .10, tag); t.box('hood_back', 'cap', (-4.5, 24, -4.5), (9, 6.5, 2), p, .13, tag)
    for n, x in (('r', -4.5), ('l', 4)): t.box('hood_side_' + n, 'cap', (x, 24, -2.5), (.5, 6.5, 7), p, .12, tag); t.box('hood_edge_' + n, 'cap', (-4.5 if n == 'r' else 3.5, 24, 4), (1, 6.5, .5), dk, .15, tag)
    t.box('hood_tail_a', 'hood_tail', (-1.5, 29.5, -6), (3, 3, 1.5), p, 0, tag); t.box('hood_tail_b', 'hood_tail', (-.5, 23, -6), (1, 6.5, 1), p, .05, tag)
    def edge(S): p(S); S.mul((S.f < 4) & (S.y < 21.5), .78); S.mul((S.f < 4) & (S.y < 21) & ((S.i // 2) % 2 == 0), .85)
    t.box('hood_cape', 'cape', (-6, 20.5, -3), (12, 3.5, 6), edge, .05, tag); t.box('hood_cape_neck', 'cape', (-4.5, 23.5, -3.5), (9, 1, 7), p, .02, tag)


def helmet(t, sp, kind):
    ru, c = sp.get('rust', 0), sp.get('steel', STEEL_C); p = steel(c, ru); ml = mail('#8f969b', ru); g = 'cap'
    t.bone('cap', 'head', (0, 30, 0), sp.get('cap_tilt', (0, 0, 0)), 'the whole helmet'); t.bone('cape', 'body', (0, 23, 0), (0, 0, 0), 'mail or plate at the neck, belongs to the head man')
    if kind == 'kettle':
        def crown(S): p(S); S.mul((S.f < 4) & (np.abs(S.y - 31.3) < .3), .7); S.mix((S.f < 4) & (np.abs(S.y - 31.2) < .3) & (S.i % 4 == 1), '#d5d9da', .8); S.mul((np.abs(S.x) < .3), 1.12)
        t.box('hat_crown', 'cap', (-4.5, 30.5, -4.5), (9, 2.5, 9), crown, .12, g); t.box('hat_crown_top', 'cap', (-3.5, 33, -3.5), (7, 1, 7), p, .05, g)
        def brim(S): p(S); S.mul(S.f == BOT, .6)
        t.box('hat_brim', 'cap', (-6.5, 30, -6.5), (13, .5, 13), brim, .04, g)
        if sp.get('coif_mail', 1):
            t.box('mail_back', 'cap', (-4.5, 24, -4.5), (9, 6, 1.5), ml, .06, g)
            for n, x in (('r', -4.5), ('l', 4)): t.box('mail_side_' + n, 'cap', (x, 24, -3), (.5, 6, 6), ml, .05, g)
            t.box('mail_collar', 'cape', (-5, 21.5, -3), (10, 2.5, 6), ml, .05, g)
        return
    def rim(S): p(S); S.mix((S.f < 4) & (S.y < 24.8) & (S.y > 24.2) & (S.i % 2 == 0), '#b08a3c', .8, BRASS)
    def skull(S): p(S); S.mul(np.abs(S.x) < .3, 1.12); S.mul((S.f == F) & (S.y < 30.5), .8)
    t.box('helm_brow', 'cap', (-4.5, 30, -4.5), (9, 2.5, 9), skull, .14, g); t.box('helm_top', 'cap', (-4, 32.5, -4.5), (8, 1.5, 7.5), skull, .10, g); t.box('helm_top_b', 'cap', (-3, 34, -4.5), (6, 1, 5.5), skull, .06, g); t.box('helm_point', 'cap', (-1.5, 35, -4), (3, 1, 3), skull, 0, g)
    t.box('helm_back', 'cap', (-4.5, 24, -4.5), (9, 6, 2), rim, .13, g)
    for n, x in (('r', -4.5), ('l', 4)): t.box('helm_side_' + n, 'cap', (x, 24, -2.5), (.5, 6, 6.5), rim, .12, g); t.box('helm_edge_' + n, 'cap', (-4.5 if n == 'r' else 3.5, 24, 4), (1, 6, .5), rim, .13, g)
    neck = steel(c, ru, 1.5) if kind in ('round', 'king') else ml
    t.box('neck_guard', 'cape', (-5, 21, -3), (10, 2.5, 6), neck, .06, g); t.box('neck_guard_b', 'cape', (-4.5, 23, -3.5), (9, 1, 7), neck, .03, g)
    if kind in ('open', 'king'): return
    t.bone('visor', 'cap', (0, 30.5, 0), (0, 0, 0), 'visor: shut 0, open rx -62; shut it in .15 s')
    def vis(S):
        p(S); ff = S.f == F; S.mix(ff & (S.y > 28.0) & (S.y < 28.6) & (np.abs(S.x) < 3.4) & (np.abs(S.x) > .3), '#0b0b0c', 1, CLOTH); S.mul(ff & (S.y > 28.6) & (S.y < 29.1), 1.15); S.mul(ff & (S.y > 27.4) & (S.y < 28), .8)
        ho = (S.f != TOP) & (S.y < 27.4) & (S.y > 25) & (S.i % 2 == 0) & (S.j % 2 == 0) & (S.x < (-.4 if kind == 'hounskull' else 9)); S.mix(ho, '#17181a', 1, CLOTH)
    if kind == 'hounskull': bs = [((-4, 23.5, 4.5), (8, 6.5, 1)), ((-3, 24.5, 5.5), (6, 3.5, 1)), ((-2, 25, 6.5), (4, 2.5, 1.5)), ((-1, 25.5, 8), (2, 1.5, 1.5)), ((-.5, 25.5, 9.5), (1, 1, .5))]
    elif kind == 'round': bs = [((-4, 23.5, 4.5), (8, 7, 1)), ((-3.5, 24, 5.5), (7, 5.5, 1)), ((-2.5, 25, 6.5), (5, 3, .5))]
    else: bs = [((-3.5, 23.5, 4.5), (7, 7, 1)), ((-2, 24.5, 5.5), (4, 3.5, 1.5))]
    for n, (o, s) in enumerate(bs): t.box('visor_%d' % n, 'visor', o, s, vis, .02 - .004 * n, 'cap')
    for n, x in (('r', -5), ('l', 4.5)): t.box('visor_arm_' + n, 'visor', (x, 29.5, -.5), (.5, 1, 6), lambda S: (p(S), S.mix((S.z < .5) & (S.f < 4), '#b08a3c', .9, BRASS)), .14, 'cap')


def crown(t):
    """gold crown round the helmet: rim, stones, eight lilies; the one at his right front breaks off (tag crown_piece)"""
    t.bone('crown', 'cap', (0, 31, 0), (0, 0, 0), 'the crown'); g = 'crown'
    def ring(S): S.base('#e2ae38', BRASS, amp=.08, grain=.07); S.mix((S.f < 4) & (S.j == 1) & (S.i % 5 == 2), '#a5232c', 1, SWEAT); S.mix((S.f < 4) & (S.j == 1) & (S.i % 10 == 7), '#2f57b0', 1, SWEAT); S.wear('#f7dc85', .7, .5)
    for n, o, s in (('f', (-5, 30.5, 4.5), (10, 1.5, .5)), ('b', (-5, 30.5, -5), (10, 1.5, .5)), ('r', (-5, 30.5, -4.5), (.5, 1.5, 9)), ('l', (4.5, 30.5, -4.5), (.5, 1.5, 9))): t.box('crown_ring_' + n, 'crown', o, s, ring, .18, g)
    def lily(S):
        S.base('#edbd45', BRASS, amp=.08); S.wear('#fbe597', .7, .5); a = np.where(np.isin(S.f, (F, B)), S.x - (S.frm[0] + S.size[0] / 2), S.z - (S.frm[2] + S.size[2] / 2)); r = np.floor((S.frm[1] + S.size[1] - S.y) * 2)
        S.a = (S.f > 3) & (np.abs(np.where(S.size[0] > 1, S.x - S.frm[0] - S.size[0] / 2, S.z - S.frm[2] - S.size[2] / 2)) < .5) | (S.f < 4) & ((np.abs(a) < .5) | (r == 2) | (r == 1) & (np.abs(a) > 1))
    for n, x in enumerate((-3.75, -.25 - .75, 2.25)):
        t.box('crown_lily_front_%d' % n, 'crown', (x - .25, 32, 4.5), (2.5 if n != 1 else 2.5, 2.5, .5), lily, .10, 'crown_piece' if n == 0 else g); t.box('crown_lily_back_%d' % n, 'crown', (x - .25, 32, -5), (2.5, 2.5, .5), lily, .10, g)
    for n, x in (('r', -5), ('l', 4.5)): t.box('crown_lily_side_' + n, 'crown', (x, 32, -1.25), (.5, 2.5, 2.5), lily, .10, g)
    def scar(S): S.base('#7d5a1c', BRASS, amp=.2); S.a = (S.j < 1) | (S.r(3) < .5)
    t.box('crown_break', 'crown', (-4.5, 31.5, 4.5), (2.5, 1, .5), scar, .22, 'crown_broken')
    def dent(S): S.base('#55595c', STEEL, amp=.15); S.a = (np.abs(S.x + 2.6 + (S.y - 32) * .5) < .6) | (S.f != F)
    t.box('helm_dent', 'cap', (-4, 30, 4.5), (3.5, 2.5, .5), dent, -.18, 'crown_broken')


def headgear(t, sp, kind):
    c = sp.get('hat_col', '#5a4a38')
    if kind == 'hood': hood(t, c)
    elif kind in ('kettle', 'open', 'king', 'hounskull', 'round', 'klapp'): helmet(t, sp, kind)
    elif kind == 'coif':
        t.bone('cap', 'head', (0, 30, 0)); p = P_cloth(c)
        t.box('coif_top', 'cap', (-4.5, 30, -4.5), (9, 2.5, 9), p, .08, 'cap'); t.box('coif_back', 'cap', (-4.5, 26, -4.5), (9, 4, 2), p, .07, 'cap')
        for n, x in (('r', -4.5), ('l', 4)): t.box('coif_side_' + n, 'cap', (x, 27.5, -2.5), (.5, 2.5, 5), p, .06, 'cap'); t.box('coif_string_' + n, 'cap', (x, 24, .5), (.5, 3.5, .5), p, .03, 'cap')
    else:                    # huvette: small cap of boiled leather, or of wicker with an iron cross
        t.bone('cap', 'head', (0, 30, 0), sp.get('cap_tilt', (0, 0, 0)))
        def w(S):
            S.base(c, LEATHER if kind == 'leathercap' else WOOD, amp=.16, grain=.1)
            if kind == 'wicker': S.mul((S.i // 2 + S.j) % 2 == 0, .68); S.base('#7d8285', STEEL, (np.abs(S.x) < .5) & ((S.f == TOP) | (S.f == F) | (S.f == B)) | (np.abs(S.z) < .5) & ((S.f == TOP) | (S.f == R) | (S.f == L)), amp=.1); S.base('#7d8285', STEEL, (S.f < 4) & (S.y < 30.6), amp=.1)
            else: S.mul((S.f < 4) & (S.y < 30.6), .66); S.mul(np.abs(S.x) < .3, .7); S.wear(C(c) * 1.5, .5, .5)
        t.box('cap_low', 'cap', (-4.5, 30, -4.5), (9, 2.5, 9), w, .10, 'cap'); t.box('cap_top_box', 'cap', (-3.5, 32.5, -3.5), (7, 1, 7), w, .06, 'cap')


# ---------------------------------------------------------------- things on the belt
def scabbard(t, sp, col, l=13.0, gilt=False, ry=0):
    t.bone('scabbard', 'body', (5.0, 12.5, .5), (28, 0, 3), 'scabbard, lower end behind him; swings with 0.5 of leg_l'); m = brass if gilt else steel('#8d9296')
    t.box('scabbard', 'scabbard', (4.75, 12.5 - l, 0), (.5, l, 1.5), leather(col, '#7a5a3c'), .06); t.box('scabbard_tip', 'scabbard', (4.75, 11.5 - l, 0), (.5, 1.5, 1.5), m, .10); t.box('scabbard_mouth', 'scabbard', (4.75, 11.5, 0), (.5, 1, 1.5), m, .11)
    t.box('hilt_in_cross', 'scabbard', (4.75, 12.5, -1.75), (.5, .5, 5), m, .06, 'sword_in'); t.box('hilt_in_grip', 'scabbard', (4.75, 13, .25), (.5, 3 if gilt else 2, 1), leather('#3a2a20'), .06, 'sword_in'); t.box('hilt_in_pommel', 'scabbard', (4.5, 16 if gilt else 15, 0), (1, 1.5, 1.5), m, .04, 'sword_in')


def archer_gear(t, sp):
    g = sp.get('gear', {}); belt = g.get('belt', '#4a3524')
    t.box('belt', 'body', (-4.5, 12.5, -2.5), (9, 1, 5), leather(belt), .08); t.box('buckle', 'body', (-.75, 12.25, 2.5), (1.5, 1.5, .5), steel('#8d8a80', .4), .05)
    if g.get('bag', 1):      # linen arrow bag on the right hip, mouth up and forward
        lin = g.get('bag_col', '#a99c7f'); t.bone('arrow_bag', 'body', (-5, 12.5, -1), (24, 0, -4), 'arrow bag on the right hip, mouth forward and up; swings rx +-8')
        def bag(S): S.base(lin, CLOTH, amp=.15); S.fold(((S.y + S.z * .3 + 40) % 3) - 1.5 + S.n(2, 60) - .5, S.f < 4, .7); S.mul((S.f < 4) & (np.abs(S.y - 12.8) < .3), .55); S.wear(C(lin) * 1.25, .4, .4)
        t.box('bag_full', 'arrow_bag', (-6.75, 3, -2.75), (2, 11, 3), bag, 0, 'arrows')
        def fl(S): S.base('#cfc8b8', PAPER, amp=.2); S.mul(S.i % 2 == 1, .55); S.mul((S.f == TOP) & ((S.i + S.j) % 2 == 0), .5); S.mix((S.f < 4) & (S.i % 6 == 2), '#7d5a3a', .8)
        t.box('bag_fletchings', 'arrow_bag', (-6.75, 14, -2.75), (2, 2.5, 3), fl, -.12, 'arrows')
        for n, (x, z, h) in enumerate(((-6.5, -2.5, 1.5), (-5.5, -1.5, 1), (-6, -.5, 2))): t.box('bag_arrow_%d' % n, 'arrow_bag', (x, 16.3, z), (.5, h, .5), fl, 0, 'arrows')
        def mouth(S): bag(S); S.base('#1c1712', CLOTH, (S.f == TOP) & (S.edge() > 0), amp=.1)
        t.box('bag_empty', 'arrow_bag', (-6.25, 3, -3), (1, 8, 3.5), bag, 0, 'bag_empty'); t.box('bag_empty_mouth', 'arrow_bag', (-7, 11, -3.25), (2.5, 2, 4), mouth, .02, 'bag_empty')
    if g.get('sword', 0): scabbard(t, sp, g['sword'], 11.5)
    if g.get('axe'):
        t.bone('belt_axe', 'body', (5, 13, .5), (12, 0, 3), 'hatchet in the belt'); t.box('axe_shaft_in', 'belt_axe', (4.75, 5, 0), (1, 10, 1), lambda S: S.base('#74522f', WOOD, amp=.16), 0, 'axe_in'); t.box('axe_head_in', 'belt_axe', (4.75, 13.5, .5), (1, 2, 3), steel('#8a8f92', .5), .02, 'axe_in')
    if g.get('buckler'):
        t.bone('buckler', 'body', (4.9, 10, -1), (0, 0, 4), 'small round shield on the hip; swings')
        def bk(S): S.base('#6b4a2c', WOOD, amp=.15); d = np.hypot(S.y - 9, S.z + 1); S.base('#8d9296', STEEL, (np.abs(d - 2.6) < .4) | (d < 1), amp=.1); S.a = d < 3.1
        t.box('buckler', 'buckler', (5.5, 6, -4), (.5, 6, 6), bk, 0); t.box('buckler_boss', 'buckler', (6, 8, -2), (.5, 2, 2), steel('#8d9296', .3))
    if g.get('knife', 1): t.box('knife_sheath', 'body', (1.75, 8.5, 2.5), (1, 4, .5), leather('#3a2a20')); t.box('knife_grip', 'body', (1.75, 13.5, 2.5), (1, 2, .5), lambda S: S.base('#6b4a2c', WOOD, amp=.15), .02)
    if g.get('pouch'): t.box('pouch', 'body', (-3.5, 9.5, 2.5), (2.5, 3, 1), leather('#5a4029', '#8d6a45'), .02)


def skirt(t, sp, low, paint):
    """dress below the belt: one half round each leg, 0.7 of its swing"""
    for n, x in (('r', -4.5), ('l', 0)): t.bone('skirt_' + n, 'body', (-2 if n == 'r' else 2, 12.5, 0), (0, 0, 0), 'coat below the belt; turns 0.7 of leg_%s' % n); t.box('coat_skirt_' + n, 'skirt_' + n, (x, low, -2.5), (4.5, 12.5 - low, 5), paint, .02 if n == 'r' else .03)


# ---------------------------------------------------------------- a whole man
def man(name, sp, seed, faces=None, far=False):
    t = Fig(name, seed); t.sp = sp; aw = sp.get('armw', 4); plate = sp.get('plate')
    t.bone('body', 'root', (0, 12, 0), note='upper body, turns at the hip'); t.bone('head', 'body', (0, 24, 0)); t.bone('arm_r', 'body', (-4, 22, 0)); t.bone('arm_l', 'body', (4, 22, 0)); t.bone('leg_r', 'root', (-2, 12, 0)); t.bone('leg_l', 'root', (2, 12, 0))
    coat = sp.get('coat_paint'); breast = lambda S: (steel(sp.get('steel', STEEL_C), sp.get('rust', 0))(S), S.mul((S.f == F) & (np.abs(S.x) < .3), 1.12), S.mul((S.f < 4) & (np.abs(S.y - 15.8) < .3), .6), S.mix((S.f == B) & (np.abs(np.abs(S.x) - 1.5) < .4), '#4a3524', .9, LEATHER))
    tp = (coat or breast) if plate else torso(sp)
    if sp.get('tabard'): tp0 = tp; tp = lambda S: (tp0(S), st_george(S, 18.6, True))
    if sp.get('badge'): tp1 = tp; tp = lambda S: (tp1(S), st_george(S, 18.75))
    t.box('head', 'head', (-4, 24, -4), (8, 8, 8), lambda S: face(S, sp, 'calm'), skin=True); t.box('body', 'body', (-4, 12, -2), (8, 12, 4), tp, skin=True)
    for n, x in (('r', -4 - aw), ('l', 4)): t.box('arm_' + n, 'arm_' + n, (x, 12, -2), (aw, 12, 4), arm_plate(sp, n) if plate else sleeve(sp, n), skin=True)
    for n, x in (('r', -4), ('l', 0)): t.box('leg_' + n, 'leg_' + n, (x, 0, -2), (4, 12, 4), leg_plate(sp, n) if plate else leg(sp, n), skin=True)
    if far:
        hat = sp.get('hat'); hc = {'hood': P_cloth(sp.get('hat_col', '#5a4a38')), 'coif': P_cloth(sp.get('hat_col', '#5a4a38'))}.get(hat, steel(sp.get('steel', STEEL_C), sp.get('rust', 0))); t.bone('cap', 'head', (0, 30, 0))
        if hat: t.box('far_hat', 'cap', (-4.5, 30, -4.5), (9, 4, 9), hc, 0, 'cap'); t.box('far_hat_back', 'cap', (-4.5, 24, -4.5), (9, 6, 5), hc, .02, 'cap')
        if hat in ('hounskull', 'round'): t.box('far_visor', 'cap', (-4, 24.5, .5), (8, 5.5, 5.5 if hat == 'round' else 7), lambda S: (hc(S), S.mix((S.f == F) & (np.abs(S.y - 28.3) < .4), '#0b0b0c', 1)), .01, 'cap')
        sk = tp if plate else P_cloth(sp['coat_col'])
        t.box('far_skirt', 'body', (-4.5, 8, -2.5), (9, 4.5, 5), sk)
        wood = lambda S: S.base('#74522f', WOOD, amp=.16); t.bone('far_weapon', 'arm_r', (-6, 13, 0), (0, 0, 0), 'lance or bow in the right hand; turns with the arm, add rx -90 to hold it level')
        if plate: t.box('far_lance', 'far_weapon', (-6.5, -2, 2), (1, 38, 1), wood, 0, 'weapon'); t.box('far_lance_point', 'far_weapon', (-6.5, 36, 2), (1, 3, 1), steel(), .1, 'weapon')
        else: t.box('far_bow', 'far_weapon', (-6.5, -2, 2), (.5, 33, 1), wood, 0, 'weapon')
    else:
        hair(t, sp); beard(t, sp); hat = sp.get('hat') or sp.get('hat_later')
        if hat: headgear(t, sp, hat)
        if sp.get('crown'): crown(t)
        if plate: armour(t, sp, tp)
        else: archer(t, sp)
        if sp.get('extra'): sp['extra'](t, sp)
    t.sheets(); t.faces = {}; hb = next(b for b in t.boxes if b['name'] == 'head')
    for ex in faces or FACES:
        S = Surf(hb['frm'], hb['size'], hb['S'].seed); face(S, sp, ex); im, sh = t.img['skin'].copy(), t.img['skin_s'].copy(); t.stamp(im, sh, hb, S); t.faces[ex] = (im, sh)
    return t


def archer(t, sp):
    aw = sp.get('armw', 4); col = C(sp['coat_col']); kind = sp.get('coat', 'pourpoint'); low = sp.get('low', 9.0); lt = kind == 'leather'
    def sk(S):
        S.base(col, LEATHER if lt else CLOTH, amp=.14); a = across(S)
        if kind in ('pourpoint', 'jack'): S.mul((S.f < 4) & ((a + 40.25) % 1.5 < .5), .74)
        S.fold(((a + 40 + S.n(2.2, 60)) % 2.5) - 1.2, S.f < 4, .6); S.mul((S.f < 4) & (S.y < low + .5), .74); S.mul((S.f == F) & (np.abs(S.x) < .3), .6); S.mul(S.f == BOT, .5); S.wear(col * 1.35, .35, .35, S.f < 4)
    skirt(t, sp, low, sk)
    if sp.get('broad'): t.box('chest', 'body', (-4.5, 14, -2.5), (9, 10, 5), torso(sp), .06)
    t.box('collar', 'body', (-2.5, 23.5, -2.5), (5, 1, 4.5), P_cloth(col * .88, LEATHER if lt else CLOTH), 0)
    for n, x in (('r', -4 - aw), ('l', 4)):
        sc = C(sp.get('sleeve_col', col))
        if sp.get('sleeves') == 'rolled': t.box('cuff_' + n, 'arm_' + n, (x, 17.5, -2), (aw, 1.5, 4), P_cloth(sc * .85), .36)
        else: t.box('cuff_' + n, 'arm_' + n, (x, 14, -2), (aw, 1, 4), P_cloth(sc * .85), .20)
        if sp.get('broad') or lt: t.box('shoulder_' + n, 'arm_' + n, (x, 21, -2), (aw, 3, 4), P_cloth(col * .94, LEATHER if lt else CLOTH), .30)
    if sp.get('bracer', 1): t.box('bracer', 'arm_l', (4, 14.5, -2), (aw, 2.5, 4), lambda S: (leather('#4a3222', '#8a6a48')(S), S.mix((S.f < 4) & np.isin(S.j, (1, 3)), '#2a1d14', .7)), .28)
    for n, x in (('r', -4), ('l', 0)):
        hc = C(sp['hose'] if not isinstance(sp['hose'], tuple) else sp['hose'][n == 'l']); g = .14 if n == 'r' else .13; bare = sp.get('feet') == 'bare'
        t.box('foot_' + n, 'leg_' + n, (x, 0, -2), (4, 1.5 if bare else 2, 5.5), foot(sp), .02 + g * .1 if bare else g)
        if sp.get('rolled'): t.box('hose_roll_' + n, 'leg_' + n, (x, 5, -2), (4, 2, 4), lambda S: (P_cloth(hc)(S), S.mul((S.f < 4) & (S.j == 1), .7)), g + .28)
        elif not bare: t.box('shoe_top_' + n, 'leg_' + n, (x, 1.5, -2), (4, 1.5, 4), leather(sp.get('shoes', '#4a3524'), '#7a5a3c'), g + .1)
    archer_gear(t, sp)


def armour(t, sp, tp):
    c, ru = sp.get('steel', STEEL_C), sp.get('rust', 0); p = steel(c, ru); low = sp.get('low', 7.5); coat = sp.get('coat_paint'); gilt = sp.get('gilt')
    trim = lambda S: (p(S), gilt and S.mix((S.f < 4) & (S.j == S.fh - 1), '#c9a03c', .9, BRASS))
    t.box('breast', 'body', (-4, 16, 2), (8, 7, 1), tp, .02); t.box('breast_round', 'body', (-3, 17, 3), (6, 5, .5), tp, .01)
    if coat: skirt(t, sp, low, lambda S: (tp(S), S.mul((S.f == B) & (np.abs(S.x) < .3), .7), S.mul(S.f == BOT, .5)))
    else:
        skirt(t, sp, 8.5, steel(c, ru, 1.5))
        for n, x in (('r', -4.5), ('l', 0)): t.box('mail_hem_' + n, 'skirt_' + n, (x, 7.5, -2.5), (4.5, 1.5, 5), mail('#858c91', ru), -.06)
    hb = sp.get('belt', '#3a2a20')
    def bl(S):
        leather(hb)(S)
        if gilt: S.mix((S.f < 4) & ((S.i // 2) % 2 == 0), '#cfa33c', 1, BRASS)
        else: S.mix((S.f < 4) & (S.i % 4 == 1), '#a9a59a', .9, STEEL)
    by = sp.get('belt_y', 11.5); t.box('belt', 'body', (-4.5, by, -2.5), (9, 1.5 if by < 13 else 1, 5), bl, .12)
    for n, x in (('r', -8), ('l', 4)):
        s = -1 if n == 'r' else 1
        if sp.get('mailarms'): t.box('shoulder_' + n, 'arm_' + n, (x, 20.5, -2), (4, 3.5, 4), mail('#8a9096', ru), .22)
        else:
            t.box('shoulder_' + n, 'arm_' + n, (x, 21, -2.5), (4, 3, 5), trim, .16); t.box('shoulder_lame_' + n, 'arm_' + n, (x, 19.5, -2), (4, 2, 4), steel(c, ru, 1), .28)
            t.box('elbow_' + n, 'arm_' + n, (x, 17, -2), (4, 2, 4), trim, .34); t.box('elbow_wing_' + n, 'arm_' + n, (x - .5 if s < 0 else x + 4, 17, -1.5), (.5, 2, 3), trim, .30)
        t.box('gauntlet_' + n, 'arm_' + n, (x, 14, -2), (4, 2, 4), trim if not sp.get('mailarms') else leather('#5b4632', '#8d6a45'), .36)
        x2 = -4 if n == 'r' else 0; g = .02 if n == 'r' else .01
        t.box('knee_' + n, 'leg_' + n, (x2, 5, -2), (4, 2.5, 4.5), trim, .24 + g); t.box('knee_wing_' + n, 'leg_' + n, (-4.5 if n == 'r' else 4, 5.5, -1), (.5, 2, 2.5), trim, .18)
        t.box('steel_shoe_' + n, 'leg_' + n, (x2, 0, -2), (4, 2, 5.5), lambda S: (p(S), S.mul((S.f == TOP) & (S.j % 2 == 0), .66)), .13 + g); t.box('steel_shoe_tip_' + n, 'leg_' + n, (x2 + 1, 0, 3.5), (2, 1, 1.5), p, .05)
    if sp.get('scabbard', 1): scabbard(t, sp, sp.get('scabbard_col', '#3a2a20'), 14.5, gilt)
