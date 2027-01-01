"""Workshop of the characters: boxes in pixels, painted by their place in space, written as png + json, and looked at.

Space of a figure (standing straight): unit = 1 pixel of a player (1/16 block); feet y=0, +x = the figure's LEFT, +y up, +z = where it looks.
2 texels on every pixel, on everybody. A box is unfolded like the game does it: row 1: top, bottom; row 2: right, front, left, back.
Turn of a bone [rx,ry,rz] in degrees: first z, then x, then y, round its pivot. A hanging arm goes forward and up with NEGATIVE rx.
"""
import json, os, math
import numpy as np
from PIL import Image

T = 2                                   # texels per pixel
R, F, L, B, TOP, BOT = range(6)         # sides
SKIN, CLOTH, LEATHER, STEEL, BRASS, WOOD, HAIR, FELT, SILK, PAPER, TIN, MOUTH, SWEAT = range(13)
MATNAME = ['skin', 'cloth', 'leather', 'steel', 'brass', 'wood', 'hair', 'felt', 'silk', 'paper', 'tin', 'mouth', 'sweat']
#          smoothness, reflectance (labPBR _s: R, G), B porosity
SHINE = {SKIN: (70, 10, 0), CLOTH: (12, 8, 40), LEATHER: (120, 12, 0), STEEL: (190, 255, 0), BRASS: (180, 255, 0), WOOD: (95, 10, 0), HAIR: (60, 10, 0),
         FELT: (10, 8, 40), SILK: (120, 14, 0), PAPER: (20, 8, 40), TIN: (120, 255, 0), MOUTH: (130, 12, 0), SWEAT: (190, 12, 0)}


def hexc(s):
    s = s.lstrip('#'); return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)


def C(c): return hexc(c) if isinstance(c, str) else np.array(c, float)


# ---------------------------------------------------------------- chance, the same every time
def _h(ix, iy, iz, seed):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 2147483647 + int(seed) * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 16)) * 2246822519) & 0xFFFFFFFF
    return ((h ^ (h >> 15)) & 0xFFFF) / 65535.0


def noise(x, y, z, scale, seed):
    x, y, z = x / scale + 100, y / scale + 100, z / scale + 100
    i, j, k = np.floor(x), np.floor(y), np.floor(z); a, b, c = x - i, y - j, z - k
    a, b, c = a * a * (3 - 2 * a), b * b * (3 - 2 * b), c * c * (3 - 2 * c); r = 0
    for di in (0, 1):
        for dj in (0, 1):
            for dk in (0, 1):
                r = r + _h(i + di, j + dj, k + dk, seed) * (a if di else 1 - a) * (b if dj else 1 - b) * (c if dk else 1 - c)
    return r


class Surf:
    """All texels of one box with their place in space. Paint with masks over x y z, so nothing breaks at an edge."""
    def __init__(s, frm, size, seed=0):
        x0, y0, z0 = frm; w, h, d = size; s.frm, s.size, s.seed = frm, size, seed
        W, H, D = [int(round(v * T)) for v in size]; s.W, s.H, s.D = W, H, D
        lay = {R: (0, D, D, H), F: (D, D, W, H), L: (D + W, D, D, H), B: (2 * D + W, D, W, H), TOP: (D, 0, W, D), BOT: (D + W, 0, W, D)}
        s.uvw, s.uvh = 2 * (W + D), H + D; s.lay = lay
        X, Y, Z, f, I, J, FW, FH, TX, TY = [[] for _ in range(10)]
        for k, (u, v, fw, fh) in lay.items():
            j, i = np.mgrid[0:fh, 0:fw]; i = i.ravel(); j = j.ravel(); c = (i + .5) / T; r = (j + .5) / T; o = np.ones(len(i))
            if k == F: p = (x0 + c, y0 + h - r, o * (z0 + d))
            elif k == B: p = (x0 + w - c, y0 + h - r, o * z0)
            elif k == R: p = (o * x0, y0 + h - r, z0 + c)
            elif k == L: p = (o * (x0 + w), y0 + h - r, z0 + d - c)
            elif k == TOP: p = (x0 + c, o * (y0 + h), z0 + r)
            else: p = (x0 + c, o * y0, z0 + r)
            X.append(p[0]); Y.append(p[1]); Z.append(p[2]); f.append(np.full(len(i), k)); I.append(i); J.append(j)
            FW.append(np.full(len(i), fw)); FH.append(np.full(len(i), fh)); TX.append(u + i); TY.append(v + j)
        s.x, s.y, s.z, s.f, s.i, s.j, s.fw, s.fh, s.tx, s.ty = [np.concatenate(q) for q in (X, Y, Z, f, I, J, FW, FH, TX, TY)]
        n = len(s.x); s.col = np.zeros((n, 3)); s.mat = np.zeros(n, int); s.a = np.ones(n, bool)

    def n(s, scale, k=0): return noise(s.x, s.y, s.z, scale, s.seed * 131 + k)
    def r(s, k=0): return _h(np.floor(s.x * T + 500), np.floor(s.y * T + 500), np.floor(s.z * T + 500), s.seed * 77 + k)
    def corner(s, f): return (s.f == f) & ((s.i == 0) | (s.i == s.fw - 1)) & ((s.j == 0) | (s.j == s.fh - 1))
    def edge(s): return np.minimum(np.minimum(s.i, s.fw - 1 - s.i), np.minimum(s.j, s.fh - 1 - s.j))

    def base(s, col, mat, m=None, amp=.10, grain=.07, big=3.0):
        m = np.ones(len(s.x), bool) if m is None else m
        k = 1 + amp * 2 * (s.n(big, 1) - .5) + amp * (s.n(1.2, 2) - .5) + grain * (s.r(3) - .5)
        k = np.round(k / .035) * .035
        s.col[m] = (C(col)[None, :] * k[:, None])[m]; s.mat[m] = mat; return s

    def mul(s, m, k): s.col[m] = s.col[m] * (k if np.isscalar(k) else k[m][:, None]); return s

    def mix(s, m, col, k=1.0, mat=None):
        kk = np.full(len(s.x), k) if np.isscalar(k) else k
        s.col[m] = s.col[m] * (1 - kk[m][:, None]) + C(col)[None, :] * kk[m][:, None]
        if mat is not None: s.mat[m] = mat
        return s

    def fold(s, d, m=None, k=1.0, w=.5):
        """a fold where d (distance in pixels) is 0: dark line, light ridge beside it"""
        m = np.ones(len(s.x), bool) if m is None else m
        s.mul(m & (np.abs(d) < w * .55), 1 - .26 * k); s.mul(m & (d >= w * .55) & (d < w * 1.6), 1 + .15 * k); s.mul(m & (d <= -w * .55) & (d > -w * 1.6), 1 - .09 * k); return s

    def wear(s, col, k=.5, amount=.6, m=None):
        q = (s.edge() == 0) & (s.r(9) < amount)
        if m is not None: q &= m
        return s.mix(q, col, k)

    def dirt(s, col, y0, y1, k=.7, seed=5):
        """dust from the ground: full at y0, gone at y1"""
        g = np.clip((y1 - s.y) / max(y1 - y0, .01), 0, 1); q = s.n(1.6, seed) * .7 + s.r(seed + 1) * .3
        return s.mix(q < g * 1.05, col, np.round(np.clip(g * k * 1.2, 0, k) * 6) / 6)

    def spots(s, col, k, amount, scale=1.5, seed=21, m=None):
        g = np.clip((amount + .10 - (s.n(scale, seed) * .72 + s.r(seed + 1) * .28)) / .20, 0, 1); g = np.round(g * 3) / 3 * k   # soft rim, no hard blot
        q = g > 0
        if m is not None: q &= m
        return s.mix(q, col, g)


# ---------------------------------------------------------------- a thing made of bones and boxes
SKIN_UV = {'head': (0, 0), 'body': (32, 32), 'arm_r': (80, 32), 'arm_l': (64, 96), 'leg_r': (0, 32), 'leg_l': (32, 96)}


class Thing:
    def __init__(s, name, seed=1):
        s.name, s.seed = name, seed; s.bones = {}; s.boxes = []; s.k = 0; s.info = {}

    def bone(s, name, parent, pivot, rest=(0, 0, 0), note=''):
        s.bones[name] = dict(parent=parent, pivot=list(pivot), rest=list(rest), note=note); return name

    def box(s, name, bone, frm, size, paint, grow=0.0, tag='', skin=False):
        s.k += 1; S = Surf(frm, size, s.seed * 50 + s.k)
        paint(S); s.boxes.append(dict(name=name, bone=bone, frm=[float(v) for v in frm], size=[float(v) for v in size], grow=grow, tag=tag, skin=skin, S=S)); return S

    def mirror(s, k0):
        """every box from number k0 on once more on the other side (x), with the same picture"""
        for b in s.boxes[k0:]: x, y, z = b['frm']; s.boxes.append({**b, 'name': b['name'] + '_m', 'frm': [-x - b['size'][0], y, z], 'same': b})

    # ---- the pictures
    def pack(s):
        todo = sorted([b for b in s.boxes if not b['skin'] and 'same' not in b], key=lambda b: -b['S'].uvh); W = 256; x = y = rowh = 0
        for b in todo:
            S = b['S']
            if x + S.uvw > W: x = 0; y += rowh; rowh = 0
            b['uv'] = [x, y]; x += S.uvw; rowh = max(rowh, S.uvh)
        for b in s.boxes:
            if 'same' in b: b['uv'] = b['same']['uv']
            if b['skin']: b['uv'] = list(SKIN_UV[b['name']])
        s.PH = 64
        while s.PH < y + rowh: s.PH *= 2
        s.PW = W

    def sheets(s):
        s.pack(); out = {}
        for key, w, h, want in (('skin', 128, 128, True), ('parts', s.PW, s.PH, False)):
            bs = [b for b in s.boxes if b['skin'] == want]
            if not bs: continue
            im = np.zeros((h, w, 4), np.uint8); sh = np.zeros((h, w, 4), np.uint8)
            for b in bs: s.stamp(im, sh, b)
            out[key] = im; out[key + '_s'] = sh
        s.img = out; return out

    @staticmethod
    def stamp(im, sh, b, S=None):
        S = S or b['S']; x, y = S.tx + b['uv'][0], S.ty + b['uv'][1]
        im[y, x, :3] = np.clip(np.round(S.col), 0, 255); im[y, x, 3] = S.a * 255
        t = np.array([SHINE[m] for m in range(13)])[S.mat]; sh[y, x, :3] = t; sh[y, x, 3] = 255 * S.a

    def data(s):
        return dict(name=s.name, **s.info, unit='1 = one pixel of a player = 1/16 block', texels_per_pixel=T,
                    space='standing straight: feet y 0, +x the figure\'s left, +y up, +z where it looks', turn='degrees, z first, then x, then y, round the pivot; rest is added before the movement',
                    skin_size=[128, 128], parts_size=[s.PW, s.PH], bones=s.bones,
                    boxes=[dict(name=b['name'], bone=b['bone'], picture='skin' if b['skin'] else 'parts', **{'from': b['frm']}, size=b['size'], uv=b['uv'], grow=b['grow'], tag=b['tag'],
                                material=MATNAME[np.bincount(b['S'].mat).argmax()]) for b in s.boxes])


# ---------------------------------------------------------------- looking at it
def rot(r):
    x, y, z = [math.radians(v) for v in r]
    X = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]]); Y = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Z = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]]); return Y @ X @ Z


def aff(A=None, t=(0, 0, 0)):
    M = np.eye(4); M[:3, 3] = t
    if A is not None: M[:3, :3] = A
    return M


def around(p, r): return aff(t=p) @ aff(rot(r)) @ aff(t=[-v for v in p])


def bone_m(th, pose, name, root):
    if name is None or name == 'root': return root
    b = th.bones[name]; M = bone_m(th, pose, b['parent'], root)
    mv = pose.get(name, (0, 0, 0)); sh = pose.get(name + '.move', (0, 0, 0))
    return M @ aff(t=sh) @ around(b['pivot'], mv) @ around(b['pivot'], b['rest'])


def aim(pivot, target):
    """turn of a hanging arm so that it points at the target"""
    d = np.array(target, float) - np.array(pivot, float); d /= np.linalg.norm(d)
    return (-math.degrees(math.acos(np.clip(-d[1], -1, 1))), math.degrees(math.atan2(d[0], d[2])), 0)


class View:
    """orthographic picture. yaw 0 = from the front, 90 = the figure's left side, 180 = from behind"""
    def __init__(s, w, h, scale, centre=(0, 16, 0), yaw=0, pitch=0, bg=(168, 176, 170), ss=2, light=None):
        s.w, s.h, s.ss = w * ss, h * ss, ss; s.k = scale * ss; s.c = np.array(centre, float)
        a, p = math.radians(yaw), math.radians(pitch)
        back = np.array([math.sin(a) * math.cos(p), math.sin(p), math.cos(a) * math.cos(p)]); right = np.array([math.cos(a), 0, -math.sin(a)]); up = np.cross(back, right)
        s.V = np.stack([right, up, back]); s.im = np.zeros((s.h, s.w, 3)); s.im[:] = bg; s.zb = np.full((s.h, s.w), -1e9); s.light = light

    def draw(s, th, pose=None, root=None, img=None, show=(), hide=()):
        pose = pose or {}; root = np.eye(4) if root is None else root; img = img or th.img; cache = {}
        for b in th.boxes:
            if b['tag'] and b['tag'] not in show: continue
            if b['name'] in hide: continue
            M = cache.get(b['bone'])
            if M is None: M = cache[b['bone']] = bone_m(th, pose, b['bone'], root)
            g = b['grow']; x0, y0, z0 = [v - g for v in b['frm']]; w, h, d = [v + 2 * g for v in b['size']]; tx = img['skin' if b['skin'] else 'parts']; u0, v0 = b['uv']
            for f, (u, v, fw, fh) in b['S'].lay.items():
                if fw == 0 or fh == 0: continue
                o, e1, e2 = {F: ((x0, y0 + h, z0 + d), (w, 0, 0), (0, -h, 0)), B: ((x0 + w, y0 + h, z0), (-w, 0, 0), (0, -h, 0)), R: ((x0, y0 + h, z0), (0, 0, d), (0, -h, 0)),
                             L: ((x0 + w, y0 + h, z0 + d), (0, 0, -d), (0, -h, 0)), TOP: ((x0, y0 + h, z0), (w, 0, 0), (0, 0, d)), BOT: ((x0, y0, z0), (w, 0, 0), (0, 0, d))}[f]
                nn = {F: (0, 0, 1), B: (0, 0, -1), R: (-1, 0, 0), L: (1, 0, 0), TOP: (0, 1, 0), BOT: (0, -1, 0)}[f]; A = s.V @ M[:3, :3]; N = A @ np.array(nn, float)
                if N[2] <= 1e-4: continue
                P = s.V @ (M @ np.array([*o, 1.]))[:3] - s.V @ s.c; a, c = A @ np.array(e1, float), A @ np.array(e2, float)
                px, py = s.w / 2 + P[0] * s.k, s.h / 2 - P[1] * s.k; ax, ay, cx, cy = a[0] * s.k, -a[1] * s.k, c[0] * s.k, -c[1] * s.k; det = ax * cy - ay * cx
                if abs(det) < 1e-6: continue
                xs, ys = [px, px + ax, px + cx, px + ax + cx], [py, py + ay, py + cy, py + ay + cy]
                X0, X1, Y0, Y1 = max(0, int(min(xs))), min(s.w, int(max(xs)) + 2), max(0, int(min(ys))), min(s.h, int(max(ys)) + 2)
                if X0 >= X1 or Y0 >= Y1: continue
                gx = np.arange(X0, X1) + .5 - px; gy = (np.arange(Y0, Y1) + .5 - py)[:, None]; S = (gx * cy - gy * cx) / det; Q = (gy * ax - gx * ay) / det
                m = (S >= 0) & (S < 1) & (Q >= 0) & (Q < 1)
                if not m.any(): continue
                z = P[2] + S * a[2] + Q * c[2]; m &= z > s.zb[Y0:Y1, X0:X1]
                t = tx[np.clip(v0 + v + (Q * fh).astype(int), 0, tx.shape[0] - 1), np.clip(u0 + u + (S * fw).astype(int), 0, tx.shape[1] - 1)]; m &= t[..., 3] > 0
                Wn = M[:3, :3] @ np.array(nn, float)
                if s.light is None: sh = .86 + .16 * Wn[1] + .06 * abs(Wn[2])
                else: sh = s.light[1] + s.light[2] * max(0, float(Wn @ s.light[0]))
                s.im[Y0:Y1, X0:X1][m] = np.clip(t[..., :3][m] * sh, 0, 255); s.zb[Y0:Y1, X0:X1][m] = z[m]
        return s

    def out(s):
        im = Image.fromarray(np.clip(s.im, 0, 255).astype(np.uint8)); return im.resize((s.w // s.ss, s.h // s.ss), Image.BOX) if s.ss > 1 else im


def hold(th, pose, bone, point, turn, root=None):
    """root of a thing in the hand: its 0 lies at the point (figure space, arm hanging) and is turned with the bone"""
    return bone_m(th, pose, bone, np.eye(4) if root is None else root) @ aff(t=point) @ aff(rot(turn))


def save(th, folder):
    os.makedirs(folder, exist_ok=True)
    for k, im in th.img.items(): Image.fromarray(im).save(f'{folder}/{k}.png')
    json.dump(th.data(), open(f'{folder}/figure.json', 'w', encoding='utf8'), indent=1)
