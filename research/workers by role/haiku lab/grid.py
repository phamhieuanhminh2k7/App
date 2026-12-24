"""The map task used by several experiments: figures walk a small grid with walls, each to its goal in T steps."""
import random
from collections import deque
W, H, T = 10, 8, 10

def bfs(walls, a, b):
    q, seen = deque([(a, 0)]), {a}
    while q:
        (x, y), d = q.popleft()
        if (x, y) == b: return d
        for nx, ny in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in walls and (nx, ny) not in seen:
                seen.add((nx, ny)); q.append(((nx, ny), d+1))
    return 99

def instance(n, seed, nwalls=14):
    r = random.Random(seed * 1000 + n)
    cells = [(x, y) for x in range(W) for y in range(H)]
    while True:
        walls = set(r.sample(cells, nwalls))
        free = [c for c in cells if c not in walls]
        pick = r.sample(free, 2 * n)
        figs = [(f'F{i+1}', pick[2*i], pick[2*i+1]) for i in range(n)]
        if all(3 <= bfs(walls, a, b) <= T for _, a, b in figs): return {'walls': sorted(walls), 'figs': figs}

def drawn(inst):
    w = set(map(tuple, inst['walls']))
    return 'x ->  ' + ' '.join(map(str, range(W))) + '\n' + '\n'.join(f'y={y}   ' + ' '.join('#' if (x, y) in w else '.' for x in range(W)) for y in range(H))

def prompt(inst, only=None, extra=''):
    figs = inst['figs'] if only is None else [inst['figs'][only]]
    lines = '\n'.join(f'{n}: starts at [{a[0]},{a[1]}], must be at [{b[0]},{b[1]}] after step {T}' for n, a, b in figs)
    return f'''A map {W} wide and {H} high. Cell [x,y]: x is the column (0 at the left), y is the row (0 at the top). "#" is a wall.
{drawn(inst)}

Figures:
{lines}

Give every figure a path of exactly {T+1} cells: its cell at step 0 (the start), then at steps 1 to {T}.
Rules: one step moves to a neighbour cell (up, down, left or right, never diagonal) or stays. Never on a wall, never off the map.{"" if len(figs) == 1 else " Two figures are never on the same cell at the same step."}
{extra}Answer with JSON only: {{"F1": [[x,y], ...], ...}} with the names above.'''

def check(inst, ans, only=None):
    """-> (whole answer right, share of figures right alone, list of fault sentences)"""
    figs = inst['figs'] if only is None else [inst['figs'][only]]
    walls = set(map(tuple, inst['walls'])); faults = []; good = 0; paths = {}
    if not isinstance(ans, dict): return False, 0, ['the answer is not the JSON asked for']
    for n, a, b in figs:
        a, b = tuple(a), tuple(b); p = ans.get(n); f = []
        try: p = [(int(c[0]), int(c[1])) for c in p]
        except Exception: faults.append(f'{n}: path missing or not a list of [x,y]'); continue
        if len(p) != T+1: f.append(f'{n}: has {len(p)} cells, needs {T+1}')
        if p and p[0] != a: f.append(f'{n}: does not start at [{a[0]},{a[1]}]')
        if p and p[-1] != b: f.append(f'{n}: ends at [{p[-1][0]},{p[-1][1]}], not at its goal [{b[0]},{b[1]}]')
        for k, c in enumerate(p):
            if c in walls: f.append(f'{n}: step {k} is on a wall at [{c[0]},{c[1]}]')
            if not (0 <= c[0] < W and 0 <= c[1] < H): f.append(f'{n}: step {k} is off the map')
            if k and abs(c[0]-p[k-1][0]) + abs(c[1]-p[k-1][1]) > 1: f.append(f'{n}: from step {k-1} to step {k} is not a neighbour move')
        paths[n] = p; faults += f
        if not f: good += 1
    clash = []
    names = list(paths)
    for i, m in enumerate(names):
        for n in names[i+1:]:
            for k, (c, d) in enumerate(zip(paths[m], paths[n])):
                if c == d: clash.append(f'{m} and {n} are both on [{c[0]},{c[1]}] at step {k}'); break
    return (not faults and not clash), good / len(figs), faults + clash
