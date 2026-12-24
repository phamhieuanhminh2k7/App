from lab import *
import random, csv, io
NAMES = ['Ada','Bo','Cyn','Dov','Eli','Fay','Gus','Hal','Ivy','Jon','Kai','Lu','Mia','Ned','Ola','Pim','Quin','Rex','Sol','Tess','Uma','Vic','Wen','Xia','Yul','Zed','Ari','Bex','Cal','Dee','Eno','Fin','Gia','Hux','Ira','Jax','Kit','Lev','Mo','Nix']
COL = ['red','blue','green','yellow','pink','black','white','cyan']
def facts(s, n=40):
    r = random.Random(s)
    return [{'name': NAMES[i], 'x': r.randrange(0, 50), 'y': r.randrange(0, 50), 'colour': r.choice(COL), 'second': r.randrange(0, 60)} for i in range(n)]
def show(f, form):
    if form == 'JSON list': return json.dumps(f)
    if form == 'JSON by name': return json.dumps({a['name']: {k: a[k] for k in ('x','y','colour','second')} for a in f})
    if form == 'markdown table': return '| name | x | y | colour | second |\n|---|---|---|---|---|\n' + '\n'.join('| {name} | {x} | {y} | {colour} | {second} |'.format(**a) for a in f)
    if form == 'CSV': return 'name,x,y,colour,second\n' + '\n'.join('{name},{x},{y},{colour},{second}'.format(**a) for a in f)
    if form == 'short sentences': return '\n'.join('{name} is {colour}. {name} stands at x {x}, y {y}. {name} comes in at second {second}.'.format(**a) for a in f)
def questions(f, s):
    r = random.Random(s + 5000); t = r.sample(f, 4); c = r.choice(COL); lim = r.randrange(20, 45)
    q = {'q1': (f"the colour of {t[0]['name']}", t[0]['colour']),
         'q2': (f"the x of {t[1]['name']}", t[1]['x']),
         'q3': (f"the name of the one at x {t[2]['x']}, y {t[2]['y']}", t[2]['name']),
         'q4': (f"the second {t[3]['name']} comes in", t[3]['second']),
         'q5': (f"how many are {c} (a number)", sum(a['colour'] == c for a in f)),
         'q6': (f"the names of all that are {c} and come in before second {lim} (a list)", sorted(a['name'] for a in f if a['colour'] == c and a['second'] < lim))}
    return q
FORMS = ['JSON list','JSON by name','markdown table','CSV','short sentences']
def p(s, form):
    q = questions(facts(s), s)
    return 'The facts:\n' + show(facts(s), form) + '\n\nAnswer these:\n' + '\n'.join(f'{k}: {v[0]}' for k, v in q.items()) + '\nAnswer with JSON only: {"q1": .., "q2": .., "q3": .., "q4": .., "q5": .., "q6": [..]}'
items = [{'setting': form, 'prompt': p(s, form), 'meta': {'s': s, 'form': form}} for form in FORMS for s in range(40)]
res = run('e2_read', items)
def score(r):
    q = questions(facts(r['meta']['s']), r['meta']['s']); a = js(r['text']); a = a if isinstance(a, dict) else {}
    g = {}
    for k, (_, v) in q.items():
        got = a.get(k)
        if k == 'q6': got = sorted(map(str, got)) if isinstance(got, list) else None
        g[k] = str(got).lower() == str(v).lower()
    return g
sc = [score(r) for r in res]
table(res, [mean(list(g.values())) for g in sc], 'E2a read 40 things x 4 facts: share of questions right',
      [(n, [g[k] for g in sc]) for k, n in (('q1','one colour'),('q3','who is at'),('q5','count'),('q6','filter'))])
print({f: sum(r['tin'] for r in res if r['setting'] == f) / 40 for f in FORMS}, 'tokens in')

# a map: walls on a 14x10 grid
W, H = 14, 10
def walls(s):
    r = random.Random(s + 9); return sorted(r.sample([(x, y) for x in range(W) for y in range(H)], 35))
def smap(s, form):
    w = set(walls(s))
    if form == 'drawn grid of signs': return 'Top row is y=0, left sign is x=0, "#" wall, "." free. Signs are written without spaces.\n' + '\n'.join(''.join('#' if (x, y) in w else '.' for x in range(W)) + f'  y={y}' for y in range(H))
    if form == 'drawn grid, spaced, numbered': return '"#" wall, "." free.\nx:   ' + ' '.join(f'{x:>2}' for x in range(W)) + '\n' + '\n'.join(f'y={y}  ' + ' '.join(' #' if (x, y) in w else ' .' for x in range(W)) for y in range(H))
    if form == 'JSON list of walls': return 'Walls as [x,y]: ' + json.dumps([list(c) for c in walls(s)])
    if form == 'walls row by row': return '\n'.join(f'row y={y}: walls at x = ' + (', '.join(str(x) for x in range(W) if (x, y) in w) or 'none') for y in range(H))
    if form == 'sentences': return ' '.join(f'There is a wall at x {x}, y {y}.' for x, y in walls(s))
MOVES = {'R': (1,0), 'L': (-1,0), 'U': (0,-1), 'D': (0,1)}
def mq(s):
    r = random.Random(s + 31); w = set(walls(s))
    free = [(x, y) for x in range(W) for y in range(H) if (x, y) not in w]
    asked = r.sample(sorted(w), 2) + r.sample(free, 2); r.shuffle(asked)
    walks = []
    for _ in range(2):
        start = r.choice(free); seq = ''.join(r.choice('RRLUDD') for _ in range(6)); c = start; hit = 0
        for i, m in enumerate(seq):
            c = (c[0]+MOVES[m][0], c[1]+MOVES[m][1])
            if c in w or not (0 <= c[0] < W and 0 <= c[1] < H): hit = i+1; break
        walks.append((start, seq, hit))
    return asked, walks, w
def mp(s, form):
    asked, walks, _ = mq(s)
    q = ''.join(f'w{i+1}: is [{x},{y}] a wall? true or false\n' for i, (x, y) in enumerate(asked))
    q += ''.join(f'm{i+1}: start at [{a[0]},{a[1]}] and make the moves {seq} (R x+1, L x-1, U y-1, D y+1). Give the number (1-6) of the first move that goes into a wall or off the map, or 0 if none does.\n' for i, (a, seq, _) in enumerate(walks))
    return f'A map {W} wide (x 0..{W-1}) and {H} high (y 0..{H-1}).\n{smap(s, form)}\n\n{q}Answer with JSON only: {{"w1": .., "w2": .., "w3": .., "w4": .., "m1": .., "m2": ..}}'
MF = ['drawn grid of signs','drawn grid, spaced, numbered','JSON list of walls','walls row by row','sentences']
items = [{'setting': form, 'prompt': mp(s, form), 'meta': {'s': s}} for form in MF for s in range(40)]
res = run('e2_map', items)
cells, mv = [], []
for r in res:
    asked, walks, w = mq(r['meta']['s']); a = js(r['text']); a = a if isinstance(a, dict) else {}
    cells.append(mean([a.get(f'w{i+1}') is (c in w) for i, c in enumerate(asked)]))
    mv.append(mean([a.get(f'm{i+1}') == h for i, (_, _, h) in enumerate(walks)]))
table(res, cells, 'E2b reading a map: "is this cell a wall"', [('walk the moves', mv)])
print({f: sum(r['tin'] for r in res if r['setting'] == f) / 40 for f in MF}, 'tokens in')
