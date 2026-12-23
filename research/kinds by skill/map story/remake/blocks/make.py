# writes film.json. run: python make.py (inside this folder). Everything hangs on words; "block" makes a land rise AND drop (the tool can only rise).
import json, math
w = json.load(open('../../tool/world.json', encoding='utf-8'))['countries']; fx = json.load(open('../facts.json'))
EG = w['EG']['polys'][0][0][:-1]; SD = w['SD']['polys'][0][0]; B = 21.996
L = [[a, b] for a, b in fx['line_1902_west_to_coast']]; P = [35.627, 23.146]
nw, ne = [33.1667, B], [34.0799, B]; south = [[33.3598, 21.8625], [33.5529, 21.725], [34.0, 21.7667]]      # west to east
up = L[5:-1] + [P]                                                                                              # from the north-east corner to the coast
coast = EG[5:0:-1] + [EG[0]]                                                                                    # from P down to 22 N
i6 = 6; west = [p for p in EG if p[0] < nw[0] and abs(p[1] - B) < .01]
EGm = [P] + EG[i6:EG.index(west[0])] + west + [nw, ne] + up[:-1]
BT = [nw, ne] + south[::-1]; TRI = [ne] + up + coast
k = SD.index([36.871, 21.997]); rest = SD[:k]; wst = [p for p in SD[k:] if p[0] < nw[0]]
SDp = rest + [SD[k], ne] + south[::-1] + [nw] + wst
SD02 = rest + coast[::-1] + up[::-1] + [ne] + south[::-1] + [nw] + wst
def clip(poly, x, keep):   # keep the part east (1) or west (-1) of a meridian
    o = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        A, C = keep * (a[0] - x) >= 0, keep * (b[0] - x) >= 0
        if A: o.append(a)
        if A != C: u = (x - a[0]) / (b[0] - a[0]); o.append([x, a[1] + u * (b[1] - a[1])])
    return o
ar = lambda p: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2
cuts = [ne[0]]
for n in range(1, 10):
    lo, hi = cuts[-1], 36.9
    for _ in range(50):
        m = (lo + hi) / 2
        if ar(clip(TRI, m, -1)) < ar(TRI) * n / 10: lo = m
        else: hi = m
    cuts.append(lo)
cuts.append(36.9); r4 = lambda p: [[round(a, 4), round(b, 4)] for a, b in p]
shapes = {'Egypt 1899': EG, 'Egypt alone': EGm, 'Sudan without': SDp, 'Sudan 1902': SD02, 'piece': BT, 'triangle': TRI}
for n in range(10): shapes[f'tenth {n+1}'] = clip(clip(TRI, cuts[n], 1), cuts[n + 1], -1)
shapes['Sudan 1899'] = SD[:-1] if SD[0] == SD[-1] else SD
PAPER = '#efe2c4'; PALE = {'yellow': '#efc970', 'blue': '#7fa3b8'}
Y, U, R, O = 'yellow', 'blue', 'red', '#fffaf0'
T = {}                      # layer -> things (raised lands are painted north to south)
def add(layer, **t): T.setdefault(layer, []).append(t)
def tm(t, d=0): return round(t + d, 3) if isinstance(t, (int, float)) else (t if not d else f'{t}{d:+.3f}')
def tt(t): return t if isinstance(t, tuple) else (t, 0)
pop = lambda x: 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2
def block(layer, area, *keys):
    """keys: (when, height or None, colour, seconds of the change). when = "word" or ("word", offset)."""
    h = 0; c = None; out = []; blend = lambda a, b, k: '#' + ''.join(f'{round(int(a[i:i+2], 16) * (1 - k) + int(b[i:i+2], 16) * k):02x}' for i in (1, 3, 5))
    def put(a, ad, z, zd, h, c, hold=False):
        o = dict(do='paint', **({'who': area} if len(area) == 2 else {'area': area}), color=c, at=tm(a, ad - .012) if a != 0 or ad else 0, take=.01, fade=0, alpha=1)
        if z is not None: o['until'] = tm(z, zd - .004)
        if h > .5: o['raise'] = round(h, 2)
        out.append(o)
        if h > .5 and (area in ('piece', 'triangle') or area.startswith('tenth')):   # the tool's walls have holes at sharp corners: two dark slabs inside fill them
            for f in (.67, .34): out.append({**o, 'edge': False, 'color': dark(c), 'raise': max(.6, round(h * f, 2))})
    real = lambda c, h: HEX.get(c, c) if h > .5 else PALE.get(c, HEX.get(c, c)); cur = None
    for i, (when, to, col, dur) in enumerate(keys):
        a, d = tt(when); end = tt(keys[i + 1][0]) if i + 1 < len(keys) else (None, 0); goal = to or 0; c = col or c; aim = real(c, goal); cur = cur or real(c, 0); n = max(1, round(dur * 30)) if dur else 0
        for j in range(n):
            x = (j + 1) / n; e = pop(x) if goal > h and dur < .8 else (x * x if goal < h and dur < .8 else x * x * (3 - 2 * x)); put(a, d + j / 30, a, d + (j + 1) / 30, h + (goal - h) * e, blend(cur, aim, x))
        h, cur = goal, aim if to is not None else None
        if to is not None: put(a, d + n / 30, end[0], end[1], h, cur)
    for o in reversed(out): add(layer, **o)
HEX = {'yellow': '#e3a21a', 'blue': '#2c6694', 'red': '#c8402c'}
def dark(c): c = HEX.get(c, c); return '#' + ''.join(f'{round(int(c[i:i+2], 16) * .58):02x}' for i in (1, 3, 5))
N = lambda w, d=0: (w, d)
exec(open('story.py', encoding='utf-8').read())
order = sorted(T); things = [t for l in order for t in T[l]]
json.dump({'style': 'paper', 'words': '../words.json', 'places': places, 'shapes': {k: r4(v) for k, v in shapes.items()}, 'lines': lines, 'camera': camera, 'things': things}, open('film.json', 'w', encoding='utf-8'), indent=0)
print(len(things), 'things; tenths of', round(ar(TRI) / 10 / ar(BT), 2), 'pieces each')
