"""The split answers collide. Can code's report to ONE role repair the join? Three ways, 20 sets each of 4, 8, 16 figures."""
from lab import *
import grid
res = json.load(open(LAB + '/data/e1_split.json', encoding='utf-8'))
def start(n, s):
    out = {}
    for r in res:
        if r['meta']['n'] == n and r['meta']['s'] == s:
            a = js(r['text']); name = f"F{r['meta']['i']+1}"
            if isinstance(a, dict) and a and good(a.get(name, next(iter(a.values())))): out[name] = a.get(name, next(iter(a.values())))
    return out
def taken(paths):
    return '\n'.join(f'step {k}: ' + ' '.join(f'[{p[k][0]},{p[k][1]}]' for p in paths if len(p) > k) for k in range(1, grid.T + 1))
def fixprompt(inst, i, others):
    return grid.prompt(inst, only=i, extra='The other figures have their paths already. At each step, never be on a cell listed for that step:\n' + taken(others) + '\n')
def clashes(inst, paths):
    """names that must move: for every colliding pair the later one"""
    names = [f[0] for f in inst['figs']]; bad = []
    for j, n in enumerate(names):
        for m in names[:j]:
            if m in bad: continue
            if any(tuple(c) == tuple(d) for c, d in zip(paths.get(n, []), paths.get(m, []))): bad.append(n); break
    return bad
def good(p): return isinstance(p, list) and all(isinstance(c, list) and len(c) == 2 and all(isinstance(v, int) for v in c) for c in p)
def take(r, name):
    a = js(r['text'])
    p = (a.get(name) or next(iter(a.values()))) if isinstance(a, dict) and a else None
    return p if good(p) else None
S = 20
# way 1: rounds; every colliding figure is redone, side by side, seeing all the others
report = []
for n in (4, 8, 16):
    state = {s: start(n, s) for s in range(S)}; money = {s: sum(r['dollars'] for r in res if r['meta']['n'] == n and r['meta']['s'] == s) for s in range(S)}
    calls = {s: n for s in range(S)}
    for rnd in range(1, 5):
        items = []
        for s in range(S):
            inst = grid.instance(n, s)
            for name in clashes(inst, state[s]):
                i = int(name[1:]) - 1
                items.append({'setting': f'{n}', 'prompt': fixprompt(inst, i, [p for k, p in state[s].items() if k != name]), 'meta': {'s': s, 'name': name}})
        if not items: break
        out = run(f'e1f_round_{n}_{rnd}', items)
        for r in out:
            s = r['meta']['s']; money[s] += r['dollars']; calls[s] += 1
            p = take(r, r['meta']['name'])
            if p: state[s][r['meta']['name']] = p
        ok = mean([grid.check(grid.instance(n, s), state[s])[0] for s in range(S)])
        print(f'n={n} after repair round {rnd}: {100*ok:.0f}% of sets right; ${mean(list(money.values())):.5f} a set, {mean(list(calls.values())):.1f} calls')
# way 2: one after another, each sees the cells already taken
for n in (4, 8, 16):
    state = {s: {} for s in range(S)}; money = 0; secs = 0
    for i in range(n):
        items = [{'setting': f'{n}', 'prompt': fixprompt(grid.instance(n, s), i, list(state[s].values())) if i else grid.prompt(grid.instance(n, s), only=0), 'meta': {'s': s}} for s in range(S)]
        out = run(f'e1f_chain_{n}_{i}', items, at_once=20 if False else 12)
        for r in out:
            money += r['dollars']; p = take(r, f'F{i+1}')
            if p: state[r['meta']['s']][f'F{i+1}'] = p
        secs += mean([r['seconds'] for r in out])
    ok = mean([grid.check(grid.instance(n, s), state[s])[0] for s in range(S)])
    print(f'n={n} one after another: {100*ok:.0f}% of sets right; ${money/S:.5f} a set, {secs:.0f} s in a row')
