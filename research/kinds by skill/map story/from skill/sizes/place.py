# Where the carried shapes lie so that they heap up as little as possible (same turning as film.js "carry").
import json, math, random
import numpy as np
from PIL import Image, ImageDraw
W = json.load(open('../../tool/world.json', encoding='utf-8'))
D = math.pi / 180
def vec(lon, lat): return np.array([math.cos(lat*D)*math.cos(lon*D), math.cos(lat*D)*math.sin(lon*D), math.sin(lat*D)])
def frame(c):
    e = np.cross([0, 0, 1], c); e = e / np.linalg.norm(e); return e, np.cross(c, e), c
def rings(name, part=None):
    c = W['countries'].get(name) or W['disputed'][name]
    R = [np.array([vec(*p) for p in poly[0]]) for poly in c['polys']]
    return R if part is None else [R[i] for i in part]
def centre(R):
    r = max(R, key=len); a = r; b = np.roll(r, -1, axis=0)
    w = np.arccos(np.clip((a*b).sum(1), -1, 1)); c = ((a+b)*w[:, None]).sum(0); return c/np.linalg.norm(c)
C = vec(18, 2); E, N, _ = frame(C)
N_ = 520; KM = 17.0
def px(P):
    z = np.clip(P @ C, -1, 1); x = P @ E; y = P @ N; m = np.hypot(x, y); m[m == 0] = 1
    k = np.arccos(z) / m * 6371 / KM
    return [(float(N_/2 + a), float(N_/2 - b)) for a, b in zip(x*k, y*k)]
def mask(Rs):
    im = Image.new('1', (N_, N_)); d = ImageDraw.Draw(im)
    for r in Rs: d.polygon(px(r), fill=1)
    return np.array(im)
AFR = 'DZ AO BJ BW BF BI CM CV CF TD KM CG CD DJ EG GQ ER SZ ET GA GM GH GN GW CI KE LS LR LY MG MW ML MR MU MA MZ NA NE NG RW SN SL SO ZA SS SD TZ TG TN UG ZM ZW EH'.split() + ['Somaliland', 'W. Sahara']
africa = np.zeros((N_, N_), bool)
for k in AFR: africa |= mask(rings(k))
def moved(R, c0, to, spin):
    A = frame(c0); B = frame(vec(*to)); s = spin*D; out = []
    for r in R:
        x = r @ A[0]; y = r @ A[1]; z = r @ A[2]
        X = x*math.cos(s) - y*math.sin(s); Y = x*math.sin(s) + y*math.cos(s)
        out.append(np.outer(X, B[0]) + np.outer(Y, B[1]) + np.outer(z, B[2]))
    return out
def score(m, taken): return (m & africa & ~taken).sum() - 1.1*(m & taken).sum() - 0.9*(m & ~africa).sum()
def solve(shapes, spins, seed, rounds=5):
    random.seed(seed); n = len(shapes); P = [None]*n; M = [np.zeros((N_, N_), bool)]*n
    def cnt(skip): 
        t = np.zeros((N_, N_), bool)
        for j in range(n):
            if j != skip: t |= M[j]
        return t
    def best(i, cands, taken, cur):
        R, c0 = shapes[i]
        for p in cands:
            m = mask(moved(R, c0, p[:2], p[2])); s = score(m, taken)
            if cur is None or s > cur[0]: cur = (s, p, m)
        return cur
    for i in range(n):
        t = cnt(i); cur = best(i, [(random.uniform(-15, 48), random.uniform(-33, 35), random.uniform(*spins)) for _ in range(500)], t, None)
        P[i], M[i] = cur[1], cur[2]
    for it in range(rounds):
        for i in range(n):
            t = cnt(i); R, c0 = shapes[i]; cur = (score(M[i], t), P[i], M[i])
            for step in (8, 4, 2, 1):
                p = cur[1]
                cur = best(i, [(p[0]+random.gauss(0, step), p[1]+random.gauss(0, step), min(spins[1], max(spins[0], p[2]+random.gauss(0, step*8)))) for _ in range(25)], t, cur)
            if it < rounds-1: cur = best(i, [(random.uniform(-15, 48), random.uniform(-33, 35), random.uniform(*spins)) for _ in range(120)], t, cur)
            P[i], M[i] = cur[1], cur[2]
    u = cnt(-1)
    return (u & africa).sum()/africa.sum(), sum(m.sum() for m in M), (u & ~africa).sum()/africa.sum(), P
def pick(shapes, spins, seeds):
    best = None
    for s in seeds:
        r = solve(shapes, spins, s)
        q = r[0] - r[2]*.5
        print(s, 'covered %.2f outside %.2f' % (r[0], r[2]), flush=True)
        if best is None or q > best[0]: best = (q, r[3])
    return [[round(float(v), 2) for v in p] for p in best[1]]
gl = rings('GL'); G = (gl, centre(gl))
us = rings('US')
# the lower 48 and Alaska, each with its own middle; the small islands are left out
pts = [(i, W['countries']['US']['polys'][i][0]) for i in range(len(us))]
main = max(range(len(us)), key=lambda i: len(us[i])); ak = max((i for i in range(len(us)) if i != main), key=lambda i: len(us[i]))
big = lambda name: (lambda R: ([max(R, key=len)], centre(R)))(rings(name))
three = [([us[main]], centre([us[main]])), big('CN'), big('IN'), ([us[ak]], centre([us[ak]]))]
ru = big('RU')
out = {'gl': pick([G]*14, (-180, 180), range(3)), 'ru': pick([ru], (-180, 180), range(3))[0], 'three': pick(three, (-30, 30), range(4)), 'us_ring': main, 'ak_ring': ak}
json.dump(out, open('places.json', 'w'))
print(out)
