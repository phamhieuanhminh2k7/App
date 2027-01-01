"""Men of the American Civil War, 1863: heads, faces, dress, gear. A man is a short list of words (see lrt_1863.py)."""
import numpy as np
from castlib import *
from castlib import _h

DUST = '#8a7a5c'; POWDER = '#1d1b1a'; WHITE_COTTON = '#b9b09a'; BLACKLEATHER = '#26221f'; BRASS_C = '#b08a3c'; STEEL_C = '#8d9296'; TIN_C = '#8f9390'
EXPR = ['calm', 'look_right', 'look_left', 'half', 'scream', 'shout_shut', 'shut', 'afraid', 'grit', 'amazed']


# ---------------------------------------------------------------- surfaces
def leather(c=BLACKLEATHER, wear='#6b5138', k=.45):
    def p(S): S.base(c, LEATHER, amp=.12, grain=.06); S.mul(S.f == BOT, .8); S.wear(wear, k, .45)
    return p


def brass(S): S.base(BRASS_C, BRASS, amp=.10, grain=.10); S.mul((S.edge() == 0) & (S.r(8) < .5), .72)
def steel(S): S.base(STEEL_C, STEEL, amp=.06, grain=.06); S.mul((S.edge() == 0) & (S.r(8) < .4), .82)
def tin(S): S.base(TIN_C, TIN, amp=.10, grain=.05); S.wear('#5c5b55', .5, .4)


def cloth(c, wear=None, dirt=None, amp=.10):
    def p(S):
        S.base(c, CLOTH, amp=amp); S.wear(C(c) * 1.28 if wear is None else wear, .45, .5)
        if dirt: S.dirt(DUST, *dirt)
    return p


def hairpaint(S, col, m=None, along='y'):
    m = np.ones(len(S.x), bool) if m is None else m
    a = np.where(np.isin(S.f, (TOP, BOT)), _h(np.floor(S.x * 2 + 90), np.floor(S.x * 0), np.floor(S.z / 3 + 40), S.seed), _h(np.floor(S.x * 2 + 90), np.floor(S.y / 2.5 + 40), np.floor(S.z * 2 + 90), S.seed))
    k = 1 + .42 * (a - .5) + .12 * (S.r(4) - .5); S.col[m] = (C(col)[None, :] * k[:, None])[m]; S.mat[m] = HAIR


# ---------------------------------------------------------------- the face: 16 x 16, column 0 = his right
def face(S, sp, ex):
    tone, hair = C(sp['skin']), C(sp['hair']); S.base(tone, SKIN, amp=.05, grain=.035)
    Fr = S.f == F; I, J = S.i, S.j; at = np.zeros((16, 16), int); at[J[Fr], I[Fr]] = np.nonzero(Fr)[0]
    def px(r, c, col, k=1.0, mat=None):
        if 0 <= r < 16 and 0 <= c < 16:
            q = at[r, c]; S.col[q] = S.col[q] * (1 - k) + C(col) * k
            if mat is not None: S.mat[q] = mat
    def both(r, c, col, k=1.0, mat=None): px(r, c, col, k, mat); px(r, 15 - c, col, k, mat)
    dark = tone * np.array([.62, .52, .50]); rose = tone * np.array([1.02, .80, .74]); side = (S.f == R) | (S.f == L)
    S.mul(S.f == BOT, .72); S.mul(Fr & (J == 15), .88); S.mul((side | (S.f == B)) & (S.y < 24.6), .84)
    # cheeks, cheekbones, eye hollows
    for r in (9, 10):
        for c in (2, 3): both(r, c, rose, .35)
    if sp.get('gaunt'):
        for r, c in ((10, 1), (11, 2), (11, 1), (12, 2), (12, 3), (13, 3)): both(r, c, dark, .42)
    if sp.get('age', 0) > 0:
        for c in range(4, 12): px(3, c, dark, .30 * sp['age'])
        both(9, 1, dark, .4 * sp['age']); both(8, 1, dark, .3 * sp['age'])
    for c in (3, 4, 5): both(9, c, dark, sp.get('tired', .25))
    if sp.get('freckles'):
        for r, c in ((9, 4), (10, 3), (9, 6), (10, 5), (9, 2), (8, 7)): both(r, c, '#a8623c', .45)
    # nose
    for r in (7, 8, 9): px(r, 7, tone * 1.09); px(r, 8, tone * 1.09)
    px(9, 6, tone * .93); px(9, 9, tone * .93)
    for c in (6, 7, 8, 9): px(10, c, dark, .55)
    # hair on the skin of the head
    line = sp.get('hairline', 2); neck = 22.0 if sp.get('long') else 25.0
    hm = (S.f == TOP) | ((S.f == B) & (S.y > neck)) | (side & (((S.z < -1.2) & (S.y > neck + .4)) | (S.y > 29.6) | ((S.z < 1.0) & (S.y > 28.8)) | ((S.z > .4) & (S.z < 1.6) & (S.y > sp.get('burn', 27.4)))))
    hm |= Fr & (J < line) | Fr & (J < line + 1) & ((I < 3) | (I > 12)); hairpaint(S, hair, hm)
    ear = side & (S.z > -1.1) & (S.z < .5) & (S.y > 26.4) & (S.y < 28.8); S.col[ear] = tone * .96; S.mat[ear] = SKIN
    S.mul(side & (S.z > -.6) & (S.z < 0) & (S.y > 26.9) & (S.y < 28.3), .74)
    # stubble / skin below the beard
    b = sp.get('beard', 'none'); low = (Fr | side) & (S.y < 26.8) & (S.z > -.6)
    if b in ('stubble', 'moustache', 'goatee', 'short_moustache'): S.mix(low & (S.r(31) < .72), hair, .30 if b == 'stubble' else .16)
    if b in ('full', 'long', 'chin', 'mutton', 'greybeard'):
        q = side & (S.z > .4) & (S.y < 28.6) | Fr & (((I < 3) | (I > 12)) & (J > 9))
        if b != 'mutton': q |= Fr & (J > 12) | S.f == BOT
        hairpaint(S, hair, q)
    # eyes: 4 wide, 2 high. brows
    iris = C(sp['eyes']); white = C('#d9d2c4'); lash = hair * .35 + dark * .35; sh = {'look_right': -1, 'look_left': 1}.get(ex, 0); wide = ex in ('afraid', 'amazed'); shut = ex in ('shut', 'shout_shut')
    for base in (2, 10):
        if shut:
            for c in range(4): px(7, base + c, tone * .90); px(8, base + c, lash)
            if ex == 'shout_shut': px(9, base + (0 if base == 2 else 3), lash, .5)
            continue
        rows = (6, 7, 8) if wide else (7, 8)
        for r in rows:
            for c in range(4): px(r, base + c, white * (.93 if c in (0, 3) else 1))
        for r in (7, 8):
            for c in (1, 2): px(r, base + c + sh, iris * (.55 if r == 7 else 1.0))
        for c in range(4): px(rows[0] - 1, base + c, lash, .75)
        if ex in ('grit',): [px(7, base + c, lash, .55) for c in (0, 3)]
    bw = hair * .72; low_b = {'scream': 1, 'shout_shut': 1, 'grit': 1, 'half': .5}.get(ex, 0); thick = sp.get('brow', 1)
    for c in range(5):                       # c 0 = outer end, 4 = inner end, his right brow (mirrored)
        if low_b == 1: r = 5 if c < 2 else 6
        elif ex == 'afraid': r = 5 if c < 2 else 4
        elif ex == 'amazed': r = 4
        else: r = 5
        both(r, 2 + c, bw, .95)
        if (thick > 1 and ex not in ('afraid', 'amazed')) or low_b == 1 and c > 1: both(r - 1, 2 + c, bw, .7)
    if low_b == 1: px(5, 7, dark, .6); px(5, 8, dark, .6)
    if ex == 'afraid': [px(3, c, dark, .35) for c in range(5, 11)]
    # mouth
    lip = tone * np.array([.80, .58, .54]); hole = C('#2a0f10'); teeth = C('#cfc6ae'); tongue = C('#8e3f3c'); M = MOUTH
    if ex in ('calm', 'look_right', 'look_left', 'shut'):
        for c in range(5, 11): px(12, c, dark * .78)
        for c in (6, 7, 8, 9): px(13, c, lip, .55)
        if sp.get('frown', 1): both(13, 4, dark, .45)
    elif ex == 'half':
        for c in range(5, 11): px(11, c, lip, .7); px(12, c, hole, 1, M); px(13, c, hole, 1, M); px(14, c, lip, .8)
        for c in (6, 7, 8, 9): px(12, c, teeth, .9, M)
    elif ex in ('scream', 'shout_shut'):
        for r in range(10, 16):
            for c in range(4, 12):
                if r in (10, 15) and c in (4, 11): continue
                px(r, c, hole, 1, M)
        for c in range(5, 11): px(10, c, lip, .8); px(11, c, teeth, 1, M)
        px(11, 7, teeth * .84, 1, M); px(11, 9, teeth * .86, 1, M)
        for c in (6, 7, 8, 9): px(14, c, tongue, 1, M)
        for c in range(5, 11): px(15, c, teeth * .80 if 5 < c < 10 else lip, 1, M)
        for r in (9, 10, 11, 12, 13): both(r, 3 if r > 9 else 4, dark, .55)
        both(14, 3, dark, .4)
    elif ex == 'afraid':
        for c in range(5, 11): px(12, c, hole, 1, M); px(13, c, hole, 1, M)
        for c in (6, 7, 8, 9): px(12, c, teeth, .85, M)
        both(13, 4, hole, .9, M); both(14, 4, dark, .5)
        for c in (5, 6, 7, 8, 9, 10): px(14, c, lip, .8)
    elif ex == 'grit':
        for c in range(4, 12): px(12, c, teeth * (1 if c % 2 else .82), 1, M); px(11, c, hole, .8, M); px(13, c, hole, .8, M)
        both(11, 3, dark, .5); both(12, 3, dark, .5)
    elif ex == 'amazed':
        for r in (12, 13, 14):
            for c in (6, 7, 8, 9): px(r, c, hole, 1, M)
        for c in (6, 7, 8, 9): px(11, c, lip, .7)
    # dust, powder from biting the cartridges, sweat
    sk = (Fr | side) & (S.mat == SKIN); S.spots('#6e5a42', .26 * sp.get('dirt', 1), .38, 2.2, 41, sk)
    pw = sp.get('powder', .6)
    if pw:
        q = Fr & (S.mat == SKIN) & (I > 1) & (I < 10) & (J > 9); d = np.hypot((I - 4.5) / 2.6, (J - 12) / 2.2); S.mix(q & (d + S.r(44) * .6 < 1.0), POWDER, .42 * pw); S.mix(Fr & (S.mat == SKIN) & (J > 10) & (J < 14) & (I > 9) & (I < 12) & (S.r(45) < .5), POWDER, .25 * pw)
        S.mix(sk & (S.n(1.1, 46) < .24), POWDER, .22 * pw)
    for r0, r1, c in sp.get('sweat', ((2, 5, 10), (9, 12, 13), (3, 6, 1))):
        for r in range(r0, r1):
            if S.mat[at[r, c]] == SKIN: px(r, c, tone * 1.17, .75, SWEAT)


# ---------------------------------------------------------------- dress on the body
def shoulder(y0, k, x24, S):              # a strap over a shoulder: distance to its middle line; the same line in front and behind
    return S.x - (x24 + (24 - S.y) * k)


def straps(S, sp):
    g = sp.get('gear', {})
    def strap(x24, k, w, col, mat):
        d = np.abs(shoulder(0, k, x24, S)); fb = np.isin(S.f, (F, B)); m = fb & (d < w) | (S.f == TOP) & (np.abs(S.x - x24) < w * .86)
        far = 4 * np.sign(k); y = 24 - (far - x24) / k; m |= (S.f == (L if k > 0 else R)) & (np.abs(S.y - y) < w * 1.2)
        e = fb & (d >= w) & (d < w + .5) & (S.y > 14); S.mul(e, .74)
        S.base(col, mat, m, amp=.10, grain=.07); S.mix(m & fb & (d > w - .5) & (S.r(50) < .35), C(col) * 1.5, .5)
    if 'haversack' in g: strap(-2.7, .56, .55, g['haversack'], CLOTH)
    if 'canteen' in g: strap(-1.7, .50, .5, g.get('canteen_strap', WHITE_COTTON), CLOTH)
    if g.get('sling'): strap(2.6, -.64, .85, g['sling'], LEATHER)


def torso(sp):
    coat = sp['coat']; col = C(sp['coat_col'])
    def p(S):
        S.base(col, CLOTH, amp=.13, grain=.07); fb = np.isin(S.f, (F, B)); Fr = S.f == F; w = S.n(2.4, 60) * 1.6 - .8
        # folds: from the armpits, over the belly, small ones over the belt
        S.fold(S.y - 19.6 + .55 * (4 - np.abs(S.x)) + w, fb & (np.abs(S.x) > 1.2), .8); S.fold(S.y - 16.6 - .22 * S.x + w, fb, .7); S.fold(S.y - 22.0 + .8 * (4 - np.abs(S.x)) + w, (S.f == B), .6)
        S.fold(((S.x + S.z + 40 + w * .5) % 2.0) - 1, (S.y < 16) & (S.f < 4), .55)
        S.mul(np.isin(S.f, (R, L)) & (np.abs(S.z + .4) < .3), .76)                       # side seam
        S.mul((S.f < 4) & (S.y > 14) & (S.y < 14.6), .74); S.mul((S.f < 4) & (S.y < 12.5), .72)     # shade at the belt
        S.mul(Fr & (S.y > 23), .80)                                                      # shade under the chin
        if coat in ('frock', 'officer'): S.mul((S.f == B) & (np.abs(np.abs(S.x) - (1.0 + (S.y - 12) * .16)) < .26), .74)
        if coat == 'jacket': S.mul((S.f == B) & (np.abs(np.abs(S.x) - (1.4 + (S.y - 12) * .14)) < .26), .78)
        if sp.get('open'):
            v = .9 + (S.y - 12) * .10 + .25 * np.sin(S.y * 1.7); m = Fr & (np.abs(S.x) < v); S.base(sp.get('shirt', '#7d7a72'), CLOTH, m, amp=.10); S.mul(Fr & (np.abs(S.x) >= v) & (np.abs(S.x) < v + .5), .66)
            for y in (22.2, 20.2, 18.2, 16.2): S.mix(Fr & (np.abs(S.y - y) < .26) & (S.x > 0) & (S.x < .5), '#d2c9b4', .9)
            S.mul(Fr & (S.x > -.5) & (S.x < 0) & (S.y < 23), .84)
            for y in sp.get('buttons', ()): S.mix(Fr & (np.abs(S.y - y) < .26) & (S.x > v + .5) & (S.x < v + 1.0), BRASS_C, 1, BRASS)
        elif coat == 'officer':
            for y in np.arange(22.75, 14, -1.5): S.mix(Fr & (np.abs(S.y - y) < .26) & (np.abs(np.abs(S.x) - (1.25 + .06 * (y - 14))) < .26), '#d0a648', 1, BRASS); S.mul(Fr & (np.abs(S.y - y + .5) < .26) & (np.abs(np.abs(S.x) - (1.25 + .06 * (y - 14))) < .26), .70)
            S.mul(Fr & (S.x > 2.3) & (S.x < 2.9), .72); S.mix(Fr & (S.x > 2.9) & (S.x < 3.4), col * 1.35, .5)
            S.mix(Fr & (S.y > 23.5) & (np.abs(S.x) < 1.1), '#d8d2c2', .9)
        else:
            S.mul(Fr & (S.x > 0) & (S.x < .5), .66); S.mix(Fr & (S.x > .5) & (S.x < 1), col * 1.3, .35); lost = sp.get('lost_button', -1)
            for n, y in enumerate(sp['buttons']):
                if n == lost: continue
                S.mix(Fr & (np.abs(S.y - y) < .26) & (S.x > -.5) & (S.x < 0), sp.get('button_col', '#c09a48'), 1, BRASS); S.mul(Fr & (np.abs(S.y - y + .5) < .26) & (S.x > -.5) & (S.x < 0), .66)
            if coat == 'sack' and not sp.get('closed'):
                m = Fr & (S.y > 22.4) & (np.abs(S.x) < (S.y - 22.2) * 1.1); S.base(sp.get('shirt', '#8b867a'), CLOTH, m, amp=.08); S.mul(m & (S.y > 23), .8)
        if coat == 'sack': S.mul(Fr & (np.abs(np.abs(S.x) - (3.2 - (24 - S.y) * .9)) < .3) & (S.y > 21.6), .62)
        if sp.get('kerchief'):
            m = (S.f < 4) & (S.y > 22.9) | (S.f == TOP); S.base(sp['kerchief'], CLOTH, m, amp=.12); S.mul(Fr & (S.y < 23.4) & (S.y > 22.9) & (S.r(2) < .5), .8)
            S.base(sp['kerchief'], CLOTH, Fr & (np.abs(S.x) < .8) & (S.y > 21.6), amp=.12)
        S.spots(DUST, .24 * sp.get('dirt', 1), .34, 2.6, 71); S.wear(col * 1.35, .35, .30, S.f < 4); straps(S, sp)
    return p


def sleeve(sp, side):
    s = -1 if side == 'r' else 1; col = C(sp['coat_col']); tone = C(sp['skin']); up = sp.get('sleeves') == 'rolled'; pw = sp.get('powder', .6)
    def p(S):
        out = S.f == (R if s < 0 else L); xc = S.x - s * (4 + sp.get('armw', 4) / 2)
        S.base(col, CLOTH, amp=.13, grain=.07); w = S.n(2.0, 60) * 1.4 - .7; cuff = 17.5 if up else 14.0
        S.fold(S.y - 18.2 - .30 * S.z + w, S.y > cuff, .9); S.fold(S.y - 19.6 + .35 * S.z + w, (S.y > cuff) & (S.z > -1.4), .7); S.fold(S.y - 16.2 + .2 * xc + w, S.y > cuff, .6); S.fold(S.y - 22.2 - .4 * S.z + w, S.y > cuff, .5)
        S.mul((S.f < 4) & (S.y > 23.4), .82); S.mul((S.f == B) & (np.abs(xc - s * .8) < .3), .80)
        if not up:
            S.mul((S.f < 4) & (S.y < 14.6) & (S.y > cuff), .74)
            if sp['coat'] == 'frock': S.mix((S.f < 4) & (np.abs(S.y - 15.75) < .26), '#7f9fc4', .8)
            if sp['coat'] == 'officer':
                for y in (14.8, 15.8): S.mix((S.f == B) & (np.abs(S.y - y) < .26) & (np.abs(xc - s * 1.2) < .3), '#d0a648', 1, BRASS)
        if sp.get('chevrons') and True:                                                   # sergeant: three, point down, both sleeves above the elbow
            a = np.floor(np.abs(S.z) * 2)
            for k in range(sp['chevrons']):
                d = S.y * 2 - (33.5 + k * 4 + a); S.mix(out & (d > -.1) & (d < 1.9), '#86a6c9', 1)
        if sp.get('elbow'): m = (S.f == B) & (np.hypot(xc, (S.y - 18.3)) < 1.2 + .5 * S.n(.8, 66)); S.base(sp['elbow'], CLOTH, m, amp=.12); S.mul((S.f == B) & (np.abs(np.hypot(xc, S.y - 18.3) - 1.6) < .3), .68)
        S.spots(DUST, .24 * sp.get('dirt', 1), .34, 2.6, 71); S.dirt(DUST, 14, 18, .22, 72); S.wear(col * 1.35, .35, .35, (S.f < 4) & (S.y > cuff))
        # hand
        h = S.y < cuff; S.base(tone * .97, SKIN, h, amp=.06, grain=.05); S.mul((S.f == BOT), .70)
        if up: S.spots('#5f4c38', .4, .42, 1.6, 75, h); S.mix(h & (S.y > 14) & (np.abs(S.n(1.2, 77) - .5) < .05), tone * .8, .6)
        fing = (S.f < 4) & (S.y < 13.0); across = np.where(np.isin(S.f, (F, B)), S.x, S.z); S.mul(fing & (S.i % 2 == 1) & np.isin(S.f, (R, L)), .80); S.mul((S.f < 4) & h & (S.y > cuff - .6), .72)
        S.mix((S.f == F) & (S.y < 13.6) & h, tone * 1.06, .5)
        S.mix(h & (S.y < 13.6) & (S.z > -.6) & (S.r(80) < .75 * pw + .1), POWDER, .55 * pw + .1); S.spots(POWDER, .4 * pw, .4, 1.2, 82, h)
        if sp.get('tozier') and side == 'l': S.base('#3b2a24', SKIN, (S.f == L) & (S.y < 13.0) & (S.z > 0) & (S.z < .5) & (S.y < 12.6), amp=0); S.mix((S.f == L) & (S.y > 12.4) & (S.y < 13) & (S.z > 0) & (S.z < .5), '#8d5a4c', .7)
        if sp.get('tozier') and side == 'r': S.mix((S.f == R) & (np.abs(S.y - 13.4) < .3) & (np.abs(S.z - .75) < .3), '#27405e', .8)
        if sp.get('bandage') == 'hand' and side == 'l': S.base('#b5aa92', CLOTH, h & (S.y > 12.6), amp=.16); S.mul(h & (np.abs((S.y * 1.0 + S.z * .4) % 1.0 - .5) < .2) & (S.y > 12.6), .80); S.spots('#7b6a4e', .5, .4, 1.2, 84, h & (S.y > 12.6))
    return p


def trouser(sp, side):
    s = -1 if side == 'r' else 1; col = C(sp['trousers'])
    def p(S):
        out = S.f == (R if s < 0 else L); w = S.n(2.2, 60) * 1.6 - .8; xc = S.x - s * 2; top = sp.get('boots', 0)
        S.base(col, CLOTH, amp=.12, grain=.08); S.fold(S.y - 6.0 - .30 * S.z + w, S.f < 4, .8); S.fold(S.y - 7.4 + .25 * xc + w, S.f < 4, .6); S.fold(S.y - 3.2 + .2 * xc + w, S.f < 4, .9); S.fold(S.y - 2.0 - .25 * xc + w * .6, S.f < 4, .8)
        S.fold(S.y - 11 + .8 * np.abs(S.x) - .5 + w * .5, (S.f == F), .6); S.mul(out & (np.abs(S.z) < .3), .74)
        if sp.get('stripe'): S.mix(out & (np.abs(S.z) < sp['stripe']), '#27304c', .95)
        S.mul((S.f == (L if s < 0 else R)), .86)
        if sp.get('patch') == side: m = (S.f == F) & (np.abs(xc + .2) < 1.3) & (S.y > 5) & (S.y < 7.6); S.base(sp.get('patch_col', col * .7), CLOTH, m, amp=.12); S.mul((S.f == F) & (np.abs(xc + .2) < 1.3) & ((np.abs(S.y - 5.2) < .26) | (np.abs(S.y - 7.3) < .26)) & (S.i % 2 == 0), .6)
        if sp.get('torn') == side: m = (S.f == F) & (np.abs(S.y - 6.2 - .3 * xc) < .8 * S.n(.7, 66) + .15) & (np.abs(xc) < 1.4); S.base(C(sp['skin']) * [.62, .60, .60], SKIN, m, amp=.10); S.mix((S.f == F) & ~m & (np.hypot(xc * .8, S.y - 6.2) < 1.7) & (S.r(68) < .5), col * 1.3, .6)
        m = (S.f == F) & (np.hypot(xc, S.y - 6.2) < 1.9); S.mix(m & (S.r(69) < .6), '#6d5d43', .45 * sp.get('dirt', 1))
        S.dirt(DUST, 0, 7.5, .55 * sp.get('dirt', 1), 72); S.wear(col * 1.25, .3, .3, S.f < 4)
        if top: S.base('#211d1b', LEATHER, S.y < top, amp=.14); S.mul((S.f == BOT), .7); S.fold(S.y - 2.6 + w * .5, S.y < top, .8); S.fold(S.y - 4.0 - .2 * S.z + w * .5, S.y < top, .6); S.dirt('#7a6b50', 0, 4.5, .5, 73); S.mix((S.f < 4) & (S.y < top) & (S.r(74) < .12), '#5b4a3a', .6)
    return p


def shoe(sp):
    c = C(sp.get('shoes', '#2b2521'))
    def p(S):
        S.base(c, LEATHER, amp=.14, grain=.07); S.mul((S.f < 4) & (S.y < .5), .60); S.dirt(DUST, 0, 3.2, (.35 if sp.get('boots') else .6) * sp.get('dirt', 1), 72)
        S.mix((S.f == TOP) & (np.abs(S.x - np.sign(S.x) * 2) < .5) & (S.j % 2 == 0) & (S.z > 1.8), '#857558', .6); S.wear('#6b563e', .45, .4)
    return p


# ---------------------------------------------------------------- parts
def cap(t, sp):
    c = C(sp.get('cap_col', '#2b3450')); vis = sp.get('visor', '#1f1b19'); tl = sp.get('cap_tilt', (0, 0, 0))
    t.bone('cap', 'head', (0, 30, 0), tl, 'the whole cap; take it off by hiding tag "cap" and showing tag "bare"'); t.bone('cap_top', 'cap', (0, 32, 4), (sp.get('cap_flop', 20), 0, 0), 'soft crown, may nod 3 to 6 degrees at a jolt'); t.bone('cap_visor', 'cap', (0, 30.4, 4.5), (14, 0, 0))
    def band(S):
        S.base(c, CLOTH, amp=.12); S.mul((S.f < 4) & (S.y < 30.5), .72)
        S.base('#241f1c', LEATHER, (S.f == F) & (S.y < 31) & (S.y > 30), amp=.1); S.mix((np.isin(S.f, (R, L))) & (S.z > 3.5) & (S.y < 31) & (S.y > 30.4), '#c09a48', 1, BRASS); S.wear(c * 1.35, .4, .4); S.spots(DUST, .24, .38, 2, 71)
    def top(S): S.base(c, CLOTH, amp=.13); S.fold(S.y - 32.2 + (S.n(2, 60) - .5) * 1.6, S.f < 4, .8); S.wear(c * 1.35, .4, .4); S.spots(DUST, .24, .38, 2, 71)
    def disc(S): S.base(c * 1.04, CLOTH, amp=.10); S.mul((S.edge() == 0) & (S.f == TOP), 1.22); S.spots(DUST, .24, .38, 2, 71)
    t.box('cap_band', 'cap', (-4.5, 30, -4.5), (9, 2, 9), band, .16, 'cap'); t.box('cap_fill', 'cap', (-4, 31.5, -4), (8, 1.5, 4), cloth(c * .7), .02, 'cap'); t.box('cap_crown', 'cap_top', (-4, 30, -4), (8, 3.5, 8), top, .1, 'cap'); t.box('cap_disc', 'cap_top', (-4, 33.5, -3.5), (8, .5, 8), disc, .06, 'cap'); t.box('cap_visor', 'cap_visor', (-3.5, 30, 4.5), (7, .5, 2), leather(vis), .02, 'cap')
    if sp.get('badge'):
        def cross(S):
            S.base('#b32a28', FELT, amp=.10); a, b = np.abs(S.x), np.abs(S.z - .5); S.a = np.isin(S.f, (TOP, BOT)) & ((a < .3) | (b < .3) | (a > .8) & (b < .8) | (b > .8) & (a < .8)) | (S.f < 4) & (np.where(np.isin(S.f, (F, B)), a, b) < .8)
        t.box('badge_maltese_cross', 'cap_top', (-1.75, 34, -1.25), (3.5, .5, 3.5), cross, 0, 'cap'); t.boxes[-1]['frm'][1] = 33.75


def slouch(t, sp):
    c = C(sp['hat_col']); t.bone('cap', 'head', (0, 30, 0), sp.get('cap_tilt', (0, 0, 0)), 'the whole hat'); f = sp.get('brim', 'flat')
    def brim(S): S.base(c, FELT, amp=.14); S.mul(S.f == BOT, .66); S.mul(np.isin(S.f, (TOP,)) & (np.maximum(np.abs(S.x), np.abs(S.z)) < 5), .68); S.wear(c * 1.35, .5, .5); S.spots(DUST, .28, .40, 2.4, 71)
    def crown(S): S.base(c, FELT, amp=.14); S.base(c * .55, SILK, (S.f < 4) & (S.y < 31.5) & (S.y > 30.4), amp=.1); S.mix((S.f < 4) & (S.y < 32) & (S.y > 31.5) & (S.r(5) < .5), '#a8967a', .30); S.fold(S.y - 32.8 + (S.n(2, 60) - .5) * 1.8, S.f < 4, .8); S.wear(c * 1.35, .4, .4); S.spots(DUST, .28, .40, 2.4, 71)
    t.box('hat_brim', 'cap', (-5.5, 30, -6.5), (11, .5, 13), brim, .03, 'cap')
    for sd, x in (('r', -5.5), ('l', 5.5)):
        a = {'flat': 8, 'up': 38, 'down': -16, 'one': 42 if sd == 'l' else -8}[f]; t.bone('brim_' + sd, 'cap', (x, 30, 0), (0, 0, a if sd == 'l' else -a)); t.box('hat_brim_' + sd, 'brim_' + sd, (x - 1.5 if sd == 'r' else x, 30, -5.5), (1.5, .5, 11), brim, .02, 'cap')
    t.box('hat_crown', 'cap', (-4.5, 30.5, -4.5), (9, 3, 9), crown, .12, 'cap'); t.box('hat_crown_r', 'cap', (-4.5, 33.5, -4), (4, .5, 8), crown, .05, 'cap'); t.box('hat_crown_l', 'cap', (.5, 33.5, -4), (4, .5, 8), crown, .05, 'cap')


def hair(t, sp):
    h = sp['hair']; st = sp.get('style', 'short'); P = lambda S: hairpaint(S, h)
    lo = 22.5 if sp.get('long') else 25.0
    t.box('hair_back', 'head', (-4.5, lo, -4.5), (9, 31 - lo, 1.5), P); t.box('hair_side_r', 'head', (-4.5, 28.5 if not sp.get('long') else 25, -3), (.5, 2.5 if not sp.get('long') else 6, 3.5 if not sp.get('long') else 2.5), P); t.box('hair_side_l', 'head', (4, 28.5 if not sp.get('long') else 25, -3), (.5, 2.5 if not sp.get('long') else 6, 3.5 if not sp.get('long') else 2.5), P)
    if st == 'bald': return
    if st == 'swept':        # Chamberlain: high forehead, parted, combed back in waves over the ears
        t.box('hair_top', 'head', (-4.5, 31.5, -4.5), (9, 1.5, 8), P, 0, 'bare'); t.box('hair_wave', 'head', (-3.0, 33, -3.5), (6.5, .5, 6.5), P, 0, 'bare'); t.box('hair_front', 'head', (-1.5, 31.5, 3.5), (5.5, 1.5, 1), P, 0, 'bare')
        for n, x in (('r', -5), ('l', 4)): t.box('hair_wave_' + n, 'head', (x + (.5 if n == 'r' else 0), 28, -4), (.5, 3.5, 4.5), P, .05, 'bare'); t.box('hair_curl_' + n, 'head', (x + (.25 if n == 'r' else -.25), 27, -4), (1, 2, 2.5), P, 0, 'bare')
        return
    up = {'short': 1.0, 'shock': 1.5, 'flat': .5}.get(st, 1)
    t.box('hair_top', 'head', (-4.5, 31, -4.5), (9, 1 + up, 9), P, 0, 'bare')
    if st == 'shock': t.box('hair_shock', 'head', (-2.5, 30, 4), (4.5, 2, 1), P, 0, 'bare'); t.box('hair_tuft', 'head', (-1.5, 33.5, -2), (4, .5, 4), P, 0, 'bare')


def beard(t, sp):
    b = sp.get('beard', 'none'); h = C(sp['hair']) * sp.get('beard_k', .92); P = lambda S: hairpaint(S, h)
    if b in ('none', 'stubble'): return
    t.bone('beard', 'head', (0, 25.5, 2), (0, 0, 0), 'chin beard: .move down 1.5 px in scream/shout_shut, .5 in half, 1 in amazed, else 0')
    if b in ('moustache', 'full', 'long', 'greybeard', 'goatee'): t.box('moustache', 'head', (-2.5, 26.5, 4), (5, 1, .5), P)
    if b == 'moustache': t.box('moustache_r', 'head', (-3, 25.5, 4), (1, 1.5, .5), P); t.box('moustache_l', 'head', (2, 25.5, 4), (1, 1.5, .5), P)
    if b == 'short_moustache': t.box('moustache', 'head', (-2, 26.5, 4), (4, 1, .5), P)
    if b == 'droop':         # Chamberlain: thick, drooping past the mouth
        t.box('moustache', 'head', (-2.5, 26.5, 4), (5, 1, 1), P)
        t.box('moustache_r', 'head', (-3, 24.5, 4), (1, 2.5, .5), P, .1); t.box('moustache_l', 'head', (2, 24.5, 4), (1, 2.5, .5), P, .1)
    if b in ('full', 'greybeard', 'long', 'chin'):
        lo = {'full': 22.5, 'greybeard': 22, 'long': 19.5, 'chin': 22.5}[b]
        t.box('beard_chin', 'beard', (-3.5, lo, 3), (7, 25.5 - lo, 2), P)
        for n, x in (('r', -4.5), ('l', 3.5)): t.box('beard_cheek_' + n, 'head', (x, 23.5, 1), (1, 4, 3.5), P)
    if b == 'long': t.box('beard_tip', 'beard', (-2.5, 18, 3), (5, 1.5, 1.5), P)
    if b == 'goatee': t.box('beard_chin', 'beard', (-1.5, 22.5, 3.5), (3, 3, 1), P)
    if b == 'mutton':
        for n, x in (('r', -4.5), ('l', 3.5)): t.box('beard_cheek_' + n, 'head', (x, 24, .5), (1, 4.5, 4), P)


def skirt(t, sp, low):
    """coat below the belt: one half round each leg, goes with 0.7 of the leg's swing"""
    col = C(sp['coat_col'])
    for n, x in (('r', -4.5), ('l', 0)):
        s = -1 if n == 'r' else 1; t.bone('skirt_' + n, 'body', (s * 2, 12.5, 0), (0, 0, 0), 'coat skirt; turns 0.7 of leg_%s' % n)
        def p(S, s=s):
            w = S.n(2.2, 60) * 1.4 - .7; S.base(col, CLOTH, amp=.13); S.fold(((np.where(np.isin(S.f, (F, B)), S.x, S.z) + 40 + w) % 2.5) - 1.2, S.f < 4, .7); S.mul((S.f < 4) & (S.y < low + .5), .76); S.mul((S.f < 4) & (np.abs(S.y - low - .75) < .26), 1.14)
            S.mul((S.f == F) & (np.abs(S.x - .25) < .3), .66); S.mul((S.f == B) & (np.abs(S.x) < .5) & (sp['coat'] != 'sack'), .66); S.mul(S.f == BOT, .5); S.dirt(DUST, low, low + 4, .28 * sp.get('dirt', 1), 72); S.wear(col * 1.35, .35, .35, S.f < 4)
            if sp['coat'] in ('frock', 'officer'):
                for x0 in (1.0,): S.mix((S.f == B) & (np.abs(np.abs(S.x) - x0) < .26) & (S.y > 12), '#c09a48', 1, BRASS)
        t.box('coat_skirt_' + n, 'skirt_' + n, (x, low, -2.5), (4.5, 12.5 - low, 5), p, .02)


def gear(t, sp):
    g = sp.get('gear', {}); lc = g.get('belt', BLACKLEATHER)
    if not g: return
    t.box('belt', 'body', (-4.5, 12.5, -2.5), (9, 1.5, 5), leather(lc), .08)
    if g.get('buckle') == 'us':
        def us(S):
            S.base('#b8913f', BRASS, amp=.08, grain=.06); S.a = ~S.corner(F)
            S.mul((S.f == F) & (S.j == 1) & np.isin(S.i, (1, 3)) | (S.f == F) & (S.j == 2) & np.isin(S.i, (1, 3)), .55)
        t.box('buckle_us', 'body', (-1.25, 12.25, 2.5), (2.5, 2, .5), us, .06)
    elif g.get('buckle') == 'nco':
        def eagle(S): S.base('#b8913f', BRASS, amp=.08); S.mix((S.f == F) & (S.edge() > 0), '#c9c6ba', .8, STEEL); S.mul((S.f == F) & (S.edge() > 0) & (S.r(3) < .35), .6)
        t.box('buckle_eagle', 'body', (-1.25, 12.25, 2.5), (2.5, 2, .5), eagle, .06)
    elif g.get('buckle') == 'frame':
        def fr(S): S.base('#a8853f', BRASS, amp=.1); S.mix((S.f == F) & (S.edge() > 0), lc, 1, LEATHER)
        t.box('buckle_frame', 'body', (-1, 12.5, 2.5), (2, 1.5, .5), fr, .06)
    if g.get('plate'):
        def ep(S): S.base('#b8913f', BRASS, amp=.10); S.a = ~S.corner(F); S.mul((S.f == F) & (S.edge() > 0) & (S.r(3) < .5), .62)
        t.box('sling_plate_eagle', 'body', (-.75, 18.75, 2), (2, 2, .5), ep)
    if g.get('box'):
        bc = g['box']; t.bone('cartridge_box', 'body', (-4.5, 12.5, -2.6), (0, 15, 0), 'on the right hip, a little behind; swings: rx -4 to 14, rz +-6 when he runs'); t.bone('box_flap', 'cartridge_box', (-3, 12.75, -2.6), (0, 0, 0), 'the lid. closed 0, open rx +105'); t.bone('box_flap_front', 'box_flap', (-3, 13, -5.35), (0, 0, 0), 'the hanging part of the lid. closed 0, open rx +50')
        def wall(S): S.base(bc, LEATHER, amp=.12); S.wear('#6b5138', .4, .4)
        def inner(face_in):
            def p(S): wall(S); m = np.isin(S.f, face_in); S.base('#a3a69f', TIN, m, amp=.14, grain=.08); S.mix(m & (S.y > 12), '#c3c7c0', .7); S.mul(m & (S.y < 12), .66); S.mul(m & (S.y < 11.5), .72); S.mul(m & (S.y < 11), .66); S.mul(m & (S.y < 10.2), .60); S.mix(m & (S.r(8) < .12), '#54483c', .6)
            return p
        x0, z0 = -5.75, -5.1
        t.box('box_back', 'cartridge_box', (x0, 9, z0 + 2), (4.5, 3.5, .5), inner((B,))); t.box('box_front', 'cartridge_box', (x0, 9, z0), (4.5, 3.5, .5), inner((F,))); t.box('box_side_r', 'cartridge_box', (x0, 9, z0 + .5), (.5, 3.5, 1.5), inner((L,))); t.box('box_side_l', 'cartridge_box', (x0 + 4, 9, z0 + .5), (.5, 3.5, 1.5), inner((R,)))
        def bottom(S): S.base('#2b2a28', TIN, amp=.25); S.mix((S.f == TOP) & (S.r(8) < .14), '#a99d7e', .8, PAPER)
        t.box('box_bottom', 'cartridge_box', (x0 + .5, 9, z0 + .5), (3.5, .5, 1.5), bottom); t.box('box_tin_middle', 'cartridge_box', (x0 + 2, 9.5, z0 + .5), (.5, 2.5, 1.5), lambda S: (tin(S), S.mul((S.f < 4) & (S.y < 11.5), .55), S.mul((S.f < 4) & (S.y < 10.5), .6)))
        def paper(S): S.base('#cdbf9d', PAPER, amp=.12); S.mul((S.f == TOP) & (S.edge() == 0), .8)
        for n, (cx, cz) in enumerate(((.5, .5), (1.25, 1.0), (2.75, .5), (3.5, 1.0))): t.box('cartridge_%d' % n, 'cartridge_box', (x0 + cx, 10, z0 + cz), (.5, 2, .5), paper, 0, 'cartridges')
        t.box('box_lid_top', 'box_flap', (x0, 12.5, z0 - .5), (4.5, .5, 3), leather(bc), .05)
        def lid(S): leather(bc)(S); S.mul((S.f == B) & (S.y < 10.5), .85)
        t.box('box_lid_front', 'box_flap_front', (x0, 9.5, z0 - .5), (4.5, 3, .5), lid, .05)
        if g.get('box_plate'):
            def us(S): S.base('#b8913f', BRASS, amp=.08); S.a = ~S.corner(B); S.mul((S.f == B) & (S.j > 0) & (S.j < S.fh - 1) & np.isin(S.i, (1, 3)), .55)
            t.box('box_plate_us', 'box_flap_front', (x0 + 1, 10.25, z0 - 1), (2.5, 2, .5), us)
    if g.get('capbox'): t.box('cap_box', 'body', (-3.75, 11.5, 2.5), (2, 2, 1), leather(lc)); t.box('cap_box_lid', 'body', (-3.75, 12.5, 2.5), (2, 1, 1), leather(lc), .10)
    if g.get('scabbard'):
        t.bone('scabbard', 'body', (4.9, 13, 1.4), (6, 0, 3), 'bayonet scabbard on the left hip; swings with 0.5 of leg_l'); t.box('scabbard', 'scabbard', (4.5, 4, 1), (1, 8.5, 1), leather(lc), .03); t.box('scabbard_tip', 'scabbard', (4.5, 3, 1), (1, 1.5, 1), brass, .08); t.box('scabbard_frog', 'scabbard', (4.5, 11, .75), (1, 2, 1.5), leather(lc), .10)
        t.box('bayonet_socket_in', 'scabbard', (4.5, 12.5, 1), (1, 2, 1), steel, 0, 'bayonet_in')
    if 'haversack' in g:
        hc = C(g['haversack']); t.bone('haversack', 'body', (5, 13, -1.5), (0, 0, 2), 'on the left hip; swings rx +-8, rz 0 to 10')
        def hv(S): S.base(hc, CLOTH, amp=.14); S.fold(S.y - 9 + (S.n(2, 60) - .5) * 2, S.f < 4, .8); S.mul((S.f == L) & (np.abs(S.y - 9.3 + .12 * np.abs(S.z + 1.5)) < .3), .66); S.wear(hc * 1.5, .4, .4); S.dirt(DUST, 7, 11, .4, 72)
        t.box('haversack', 'haversack', (4.5, 7, -3.5), (1.5, 5, 4), hv)
    if 'canteen' in g:
        t.bone('canteen', 'body', (6, 13, -1.5), (-6, 0, 2), 'over the haversack; swings rx +-12'); canteen_boxes(t, g['canteen'], 'canteen', (6.0, 7.75, -3.0), 'canteen')
    if 'roll' in g: roll(t, g['roll'])


def canteen_boxes(t, kind, bone, o, tag):
    """disc standing in the yz plane, thickness along x"""
    x, y, z = o
    def wool(c):
        def p(S): S.base(c, CLOTH, amp=.14); d = np.hypot(S.y - (y + 1.75), S.z - (z + 1.75)); S.mul(np.isin(S.f, (R, L)) & (np.abs(d - 1.1) < .3), .78); S.wear(C(c) * 1.4, .4, .4); S.mul(S.f < 4, 1)
        return p
    def tn(S): tin(S); d = np.hypot(S.y - (y + 1.75), S.z - (z + 1.75)); S.mul(np.isin(S.f, (R, L)) & (np.abs(d - 1.0) < .3), .74); S.mix(S.r(12) < .10, '#6a4a30', .5)
    p = tn if kind == 'tin' else wool(kind); w = 1.5
    t.box('canteen_a', bone, (x, y, z + .75), (w, 3.5, 2), p, 0, tag); t.box('canteen_b', bone, (x, y + .75, z), (w, 2, 3.5), p, .01, tag); t.box('canteen_c', bone, (x, y + .5, z + .5), (w, 2.5, 2.5), p, .02, tag)
    t.box('canteen_neck', bone, (x + .5, y + 3.5, z + 1.5), (.5, .5, .5), tin, 0, tag); t.box('canteen_cork', bone, (x + .5, y + 4, z + 1.5), (.5, .5, .5), lambda S: S.base('#8a6a44', WOOD), 0, tag)


def roll(t, cols):
    """rolled blanket from the left shoulder to the right hip, the ends tied"""
    c, stripe = C(cols[0]), C(cols[1]); a = 31
    def p(S):
        S.base(c, CLOTH, amp=.15, grain=.10); S.fold(((S.y + S.x * .35 + 40) % 3.0) - 1.4 + (S.n(1.5, 60) - .5), S.f < 6, .6); S.mix((S.f < 6) & (np.abs((S.y % 5.5) - 1) < .4), stripe, .65); S.wear(c * 1.3, .4, .4); S.spots(DUST, .4, .42, 2, 71)
    t.bone('roll_front', 'body', (0, 18.5, 3), (0, 0, -a), ''); t.bone('roll_back', 'body', (0, 18.5, -3), (0, 0, -a), '')
    t.box('roll_front', 'roll_front', (-1.5, 11.75, 2.0), (3, 13.5, 2.0), p); t.box('roll_back', 'roll_back', (-1.5, 11.75, -4.0), (3, 13.5, 2.0), p)
    t.box('roll_shoulder', 'body', (3.5, 23.5, -4), (3, 2, 8), p); t.box('roll_hip', 'body', (-6, 11.5, -3.5), (2.5, 2.5, 7), p, .05)
    t.box('roll_string', 'body', (-6, 11.5, -1), (2.5, 2.5, 1), lambda S: S.base('#c0b48f', CLOTH), .14)


# ---------------------------------------------------------------- a whole man
def man(name, sp, seed):
    if sp['coat'] in ('sack', 'frock'): c = C(sp['coat_col']); sp = {**sp, 'coat_col': c * .84 + c.mean() * .16 * np.array([.96, 1, 1.06])}
    t = Thing(name, seed); aw = sp.get('armw', 4)
    t.bone('body', 'root', (0, 12, 0), note='upper body, turns at the hip'); t.bone('head', 'body', (0, 24, 0)); t.bone('arm_r', 'body', (-4, 22, 0)); t.bone('arm_l', 'body', (4, 22, 0)); t.bone('leg_r', 'root', (-2, 12, 0)); t.bone('leg_l', 'root', (2, 12, 0))
    t.head = t.box('head', 'head', (-4, 24, -4), (8, 8, 8), lambda S: face(S, sp, 'calm'), skin=True)
    t.box('body', 'body', (-4, 12, -2), (8, 12, 4), torso(sp), skin=True)
    t.box('arm_r', 'arm_r', (-4 - aw, 12, -2), (aw, 12, 4), sleeve(sp, 'r'), skin=True); t.box('arm_l', 'arm_l', (4, 12, -2), (aw, 12, 4), sleeve(sp, 'l'), skin=True)
    t.box('leg_r', 'leg_r', (-4, 0, -2), (4, 12, 4), trouser(sp, 'r'), skin=True); t.box('leg_l', 'leg_l', (0, 0, -2), (4, 12, 4), trouser(sp, 'l'), skin=True)
    hair(t, sp); beard(t, sp)
    if sp.get('hat') == 'cap': cap(t, sp)
    if sp.get('hat') == 'slouch': slouch(t, sp)
    if sp.get('bandage') == 'head':
        def bd(S): S.base('#b8ad95', CLOTH, amp=.14); S.mul(np.abs((S.y + S.x * .12) % 1.0 - .5) < .2, .82); S.spots('#77664a', .55, .42, 1.6, 71)
        t.box('bandage', 'head', (-4.5, 29, -4.5), (9, 2, 9), bd, .10); t.box('bandage_end', 'head', (2.5, 26.5, -5), (1, 3, .5), bd)
    col = C(sp['coat_col'])
    if sp['coat'] == 'sack': skirt(t, sp, 8.5)
    if sp['coat'] == 'frock': skirt(t, sp, 7.0)
    if sp['coat'] == 'officer': skirt(t, sp, 7.5)
    if sp['coat'] == 'jacket': t.box('jacket_hem', 'body', (-4.5, 11.5, -2.5), (9, 1, 5), cloth(col * .9), .0)
    if sp['coat'] in ('frock', 'officer', 'jacket'):
        def col_(S):
            S.base(col * .92, CLOTH, amp=.10); S.wear(col * 1.35, .4, .5)
            if sp['coat'] == 'frock': S.mix((S.f < 4) & (S.y > 24.4), '#7f9fc4', .9)
        t.box('collar', 'body', (-2.5, 23.5, -2.5), (5, 1.5, 5), col_)
    # the broken line of the sleeve: a cuff of its own
    if sp.get('sleeves') == 'rolled':
        for n, x in (('r', -4 - aw), ('l', 4)): t.box('cuff_' + n, 'arm_' + n, (x, 17, -2), (aw, 1.5, 4), lambda S: (S.base(col * .78, CLOTH, amp=.14), S.wear(col * 1.35, .4, .5)), .35)
    elif sp['coat'] != 'officer' or True:
        k = .8 if sp['coat'] != 'officer' else .9
        for n, x in (('r', -4 - aw), ('l', 4)):
            def cf(S): S.base(col * k, CLOTH, amp=.13); S.mul((S.f < 4) & (S.y < 14.5), .8); S.wear(col * 1.3, .4, .5); S.dirt(DUST, 14, 16, .4, 72)
            t.box('cuff_' + n, 'arm_' + n, (x, 14, -2), (aw, 1.5, 4), cf, .20)
    if sp.get('broad'):
        for n, x in (('r', -4), ('l', 2.0)):
            def pan(S): S.base(col, CLOTH, amp=.13); S.fold(S.y - 17 - .5 * S.x + (S.n(2, 60) - .5) * 2, S.f < 4, .8); S.wear(col * 1.35, .4, .4); S.spots(DUST, .3, .36, 2.6, 71)
            t.box('coat_front_' + n, 'body', (x, 14, 2), (2, 10, .5), pan)
    for n, x in (('r', -4), ('l', 0)):
        if sp.get('boots'):
            def bt(S): S.base('#1f1b19', LEATHER, amp=.14); S.wear('#5b4a3a', .5, .5); S.mul(S.f == TOP, .5); S.fold(S.y - 5 + (S.n(2, 60) - .5) * 1.5, S.f < 4, .7)
            t.box('boot_top_' + n, 'leg_' + n, (x, 4, -2), (4, 2.5, 4), bt, .34)
        t.box('shoe_' + n, 'leg_' + n, (x, 0, -2), (4, 2, 5.5), shoe(sp), .14 if n == 'r' else .13)
        if not sp.get('boots'): t.box('trouser_hem_' + n, 'leg_' + n, (x, 1.5, -2), (4, 1.5, 4), (lambda S: (S.base(C(sp['trousers']) * .86, CLOTH, amp=.14), S.dirt(DUST, 1, 4, .7 * sp.get('dirt', 1), 72), S.wear(C(sp['trousers']) * 1.2, .4, .4))), .26 if n == 'r' else .25)
    gear(t, sp)
    if sp.get('extra'): sp['extra'](t, sp)
    t.sheets(); t.sp = sp; t.faces = {}
    hb = next(b for b in t.boxes if b['name'] == 'head')
    for ex in EXPR:
        S = Surf(hb['frm'], hb['size'], hb['S'].seed); face(S, sp, ex); im, sh = t.img['skin'].copy(), t.img['skin_s'].copy(); t.stamp(im, sh, hb, S); t.faces[ex] = (im, sh)
    return t


def with_face(t, ex):
    im, sh = t.faces[ex]; return {**t.img, 'skin': im}


JAW = {'scream': 1.5, 'shout_shut': 1.5, 'half': .5, 'amazed': 1.0}


def jaw(ex, pose=None):
    p = dict(pose or {}); p['beard.move'] = (0, -JAW.get(ex, 0), 0); return p
