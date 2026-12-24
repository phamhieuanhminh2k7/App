from lab import *
import grid, random
N = 30
items = [{'setting': f'{n} figures, one worker', 'prompt': grid.prompt(grid.instance(n, s)), 'meta': {'n': n, 's': s}} for n in (1, 2, 4, 8, 16) for s in range(N)]
res = run('e1_load', items)
chk = [grid.check(grid.instance(r['meta']['n'], r['meta']['s']), js(r['text'])) for r in res]
table(res, [c[0] for c in chk], 'E1a whole answer right, by load', [('each figure alone right', [c[1] for c in chk])])

# the owner's split: one worker per figure, code joins and looks for two on one cell
items = [{'setting': f'{n} figures, one worker each', 'prompt': grid.prompt(grid.instance(n, s), only=i), 'meta': {'n': n, 's': s, 'i': i}} for n in (4, 8, 16) for s in range(20) for i in range(n)]
res = run('e1_split', items)
for n in (4, 8, 16):
    whole, share, noclash, money, secs = [], [], [], [], []
    for s in range(20):
        inst = grid.instance(n, s); mine = [r for r in res if r['meta']['n'] == n and r['meta']['s'] == s]
        joined = {}
        for r in mine:
            a = js(r['text']); name = f"F{r['meta']['i']+1}"
            if isinstance(a, dict) and a: joined[name] = a.get(name, next(iter(a.values())))
        ok, sh, faults = grid.check(inst, joined)
        whole.append(ok); share.append(sh); money.append(sum(r['dollars'] for r in mine)); secs.append(max(r['seconds'] for r in mine))
    print(f'split n={n}: whole {100*mean(whole):.0f}%, each figure {100*mean(share):.0f}%, ${mean(money):.5f} per set, slowest call {mean(secs):.1f}s')
print(f'split total ${sum(r["dollars"] for r in res):.4f}, {len(res)} calls')

# load of RULES for one figure: a path with k extra conditions that a real path satisfies
def path_and_rules(seed, k):
    inst = grid.instance(1, seed); r = random.Random(seed)
    walls = set(map(tuple, inst['walls'])); (_, a, b) = inst['figs'][0]; a, b = tuple(a), tuple(b)
    while True:   # a random true walk that ends on the goal
        p = [a]
        for _ in range(grid.T):
            x, y = p[-1]
            opts = [c for c in ((x+1,y),(x-1,y),(x,y+1),(x,y-1),(x,y)) if 0<=c[0]<grid.W and 0<=c[1]<grid.H and c not in walls]
            p.append(r.choice(opts))
        if grid.bfs(walls, p[-1], b) == 0: break
        a2 = p[0]; b = p[-1]
        if grid.bfs(walls, a2, b) >= 3: break
    inst['figs'] = [['F1', list(a), list(b)]]
    steps = r.sample(range(1, grid.T), 8)
    free = [(x,y) for x in range(grid.W) for y in range(grid.H) if (x,y) not in walls and (x,y) not in p]
    rules = []
    for j, st in enumerate(steps):
        if j % 2 == 0: rules.append(('at', st, p[st]))
        else: rules.append(('never', None, r.choice(free)))
    return inst, rules[:k]
def words(rules): return ''.join((f'At step {s} the figure F1 is exactly on [{c[0]},{c[1]}].\n' if t == 'at' else f'F1 never goes onto the cell [{c[0]},{c[1]}].\n') for t, s, c in rules)
items = [{'setting': f'{k} extra rules', 'prompt': grid.prompt(path_and_rules(s, k)[0], extra=words(path_and_rules(s, k)[1])), 'meta': {'k': k, 's': s}} for k in (0, 2, 4, 8) for s in range(30)]
res = run('e1_rules', items)
sc = []
for r in res:
    inst, rules = path_and_rules(r['meta']['s'], r['meta']['k']); a = js(r['text']); ok = grid.check(inst, a)[0]
    if ok:
        p = [tuple(c) for c in a['F1']]
        ok = all(p[s] == tuple(c) if t == 'at' else tuple(c) not in p for t, s, c in rules)
    sc.append(ok)
table(res, sc, 'E1c one figure, more conditions')

# easy work, many things: two small sums for each of n bars
def bars(n, s):
    r = random.Random(s*77+n)
    return [(f'b{i+1}', r.randrange(5, 100), r.randrange(1, 400)/10) for i in range(n)]
def bprompt(b): return 'For every bar give "h" = value * 6 (pixels) and "f" = start second * 30, rounded to a whole number (frame).\n' + '\n'.join(f'{n}: value {v}, starts at second {t}' for n, v, t in b) + '\nAnswer with JSON only: {"b1": {"h": .., "f": ..}, ...}'
items = [{'setting': f'{n} bars', 'prompt': bprompt(bars(n, s)), 'meta': {'n': n, 's': s}} for n in (1, 4, 16, 64, 128) for s in range(20)]
res = run('e1_bars', items)
whole, part = [], []
for r in res:
    b = bars(r['meta']['n'], r['meta']['s']); a = js(r['text']) or {}
    g = [isinstance(a.get(n), dict) and a[n].get('h') == v*6 and a[n].get('f') == round(t*30) for n, v, t in b]
    whole.append(all(g)); part.append(mean(g))
table(res, whole, 'E1d easy work, many things', [('single things right', part)])
