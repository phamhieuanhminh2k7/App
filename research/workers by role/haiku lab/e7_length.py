"""One long answer against short pieces."""
from lab import *
import random
def keys(s, n):
    r = random.Random(s); k = [(0, r.randrange(0, 500), r.randrange(0, 500))]
    while k[-1][0] < n - 1:
        t = min(n - 1, k[-1][0] + r.choice([4, 5, 8, 10]))
        d = t - k[-1][0]
        k.append((t, k[-1][1] + d * r.randrange(-9, 10), k[-1][2] + d * r.randrange(-9, 10)))
    return k
def truth(k, i):
    for (a, x, y), (b, u, v) in zip(k, k[1:]):
        if a <= i <= b: return [x + (u - x) * (i - a) // (b - a), y + (v - y) * (i - a) // (b - a)]
def interp_prompt(s, n, lo, hi):
    return 'A figure moves in a straight line at even speed from each key point to the next.\nKey points (frame: x, y):\n' + '\n'.join(f'frame {t}: {x}, {y}' for t, x, y in keys(s, n)) + f'\nGive its position at every frame from {lo} to {hi}. Answer with JSON only: a list of [frame, x, y].'
def moves(s, n):
    r = random.Random(s+7); return [r.choice(['right','left','up','down']) for _ in range(n)]
D = {'right': (1, 0), 'left': (-1, 0), 'up': (0, -1), 'down': (0, 1)}
def walk(s, n):
    x = y = 100; out = []
    for m in moves(s, n): x += D[m][0]; y += D[m][1]; out.append([x, y])
    return out
def walk_prompt(s, n, lo, hi, start):
    return f'A figure stands at [{start[0]},{start[1]}]. Each move changes one number by 1: right x+1, left x-1, up y-1, down y+1.\nMoves in order: ' + ', '.join(moves(s, n)[lo:hi]) + f'\nGive the position after every single move ({hi-lo} positions). Answer with JSON only: a list of [x,y].'
def rows(r):
    a = js(r['text']); return a if isinstance(a, list) else []
S = 20; SIZES = (10, 25, 50, 100, 200)
items = [{'setting': f'{n} points', 'prompt': interp_prompt(s, n, 0, n-1), 'meta': {'s': s, 'n': n}} for n in SIZES for s in range(S)]
res = run('e7_interp', items)
whole, part = [], []
for r in res:
    n, s = r['meta']['n'], r['meta']['s']; k = keys(s, n)
    got = {a[0]: a[1:] for a in rows(r) if isinstance(a, list) and len(a) == 3}
    g = [i in got and all(isinstance(v, (int, float)) and abs(v - w) <= 1 for v, w in zip(got[i], truth(k, i))) for i in range(n)]
    whole.append(all(g)); part.append(mean(g))
table(res, whole, 'E7a positions between key points (each line on its own): whole answer right', [('single points right', part)])
items = [{'setting': f'{n} moves', 'prompt': walk_prompt(s, n, 0, n, (100, 100)), 'meta': {'s': s, 'n': n}} for n in SIZES + (400,) for s in range(S)]
res = run('e7_walk', items)
whole, part, count = [], [], []
for r in res:
    n, s = r['meta']['n'], r['meta']['s']; t = walk(s, n); a = rows(r)
    g = [i < len(a) and a[i] == t[i] for i in range(n)]
    whole.append(len(a) == n and all(g)); part.append(mean(g)); count.append(len(a) == n)
table(res, whole, 'E7b a running path (each line needs the one before): whole right', [('single positions right', part), ('right number of lines', count)])
# the same 200 asked in pieces of 25; code gives each piece its true starting place (the pieces run side by side)
items = [{'setting': '200 moves in 8 pieces of 25', 'prompt': walk_prompt(s, 200, lo, lo+25, ([100, 100] if lo == 0 else walk(s, 200)[lo-1])), 'meta': {'s': s, 'lo': lo}} for s in range(S) for lo in range(0, 200, 25)]
res = run('e7_pieces', items)
ok = {}
for r in res:
    s, lo = r['meta']['s'], r['meta']['lo']; ok.setdefault(s, []).append(rows(r) == walk(s, 200)[lo:lo+25])
print(f'\npieces: one piece right {100*mean([x for v in ok.values() for x in v]):.0f}%, all 8 right {100*mean([all(v) for v in ok.values()]):.0f}%, ${sum(r["dollars"] for r in res)/S:.5f} per 200 positions, slowest piece ~{mean([r["seconds"] for r in res]):.1f}s')
items = [{'setting': '200 points in 8 pieces of 25', 'prompt': interp_prompt(s, 200, lo, lo+24), 'meta': {'s': s, 'lo': lo}} for s in range(S) for lo in range(0, 200, 25)]
res = run('e7_pieces_i', items)
ok = {}
for r in res:
    s, lo = r['meta']['s'], r['meta']['lo']; k = keys(s, 200)
    got = {a[0]: a[1:] for a in rows(r) if isinstance(a, list) and len(a) == 3}
    ok.setdefault(s, []).append(all(i in got and all(abs(v - w) <= 1 for v, w in zip(got[i], truth(k, i))) for i in range(lo, lo+25)))
print(f'key points pieces: one piece right {100*mean([x for v in ok.values() for x in v]):.0f}%, all 8 right {100*mean([all(v) for v in ok.values()]):.0f}%, ${sum(r["dollars"] for r in res)/S:.5f} per 200 positions, ~{mean([r["seconds"] for r in res]):.1f}s a piece')
