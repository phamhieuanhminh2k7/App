"""Which form does Haiku write so that code (and another Haiku) can read it?"""
from lab import *
import random, csv, io
NAMES = ['Ada','Bo','Cyn','Dov','Eli','Fay','Gus','Hal','Ivy','Jon','Kai','Lu','Mia','Ned','Ola','Pim','Quin','Rex','Sol','Tess']
COL = ['red','blue','green','yellow','pink','black','white','cyan']
def facts(s):
    r = random.Random(s); return [(NAMES[i], r.randrange(0, 50), r.randrange(0, 50), r.choice(COL), r.randrange(0, 60)) for i in range(20)]
def story(f):
    return ' '.join(f'{n} wears {c} and waits at column {x}, row {y}; {n} steps in at second {t}.' for n, x, y, c, t in f)
ASK = {'JSON': 'Write them as JSON only: a list of objects with exactly the keys "name", "x", "y", "colour", "second"; x, y and second are numbers.',
       'markdown table': 'Write them as a markdown table only, with the columns name | x | y | colour | second.',
       'CSV': 'Write them as CSV only, with the header line name,x,y,colour,second.',
       'fixed lines': 'Write one line per person and nothing else, exactly in the form: NAME at X Y colour COLOUR second T\nExample of the form: Zed at 3 41 colour grey second 7',
       'free sentences': 'Write a short description of them for another worker, one sentence each, in your own words.'}
def parse(form, text):
    t = re.sub(r'^```[a-zA-Z]*\s*|\s*```$', '', text.strip()).strip()
    try:
        if form == 'JSON': return [(a['name'], a['x'], a['y'], a['colour'], a['second']) for a in json.loads(t)]
        if form == 'markdown table':
            rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in t.split('\n') if l.strip().startswith('|')]
            return [(a[0], int(a[1]), int(a[2]), a[3], int(a[4])) for a in rows[2:]]
        if form == 'CSV':
            rows = [r for r in csv.reader(io.StringIO(t)) if r]
            if [c.strip() for c in rows[0]] != ['name','x','y','colour','second']: return None
            return [(a[0].strip(), int(a[1]), int(a[2]), a[3].strip(), int(a[4])) for a in rows[1:]]
        if form == 'fixed lines':
            out = []
            for l in t.split('\n'):
                if not l.strip(): continue
                m = re.fullmatch(r'(\w+) at (\d+) (\d+) colour (\w+) second (\d+)', l.strip())
                if not m: return None
                out.append((m[1], int(m[2]), int(m[3]), m[4], int(m[5])))
            return out
    except Exception: return None
    return None
items = [{'setting': k, 'prompt': story(facts(s)) + '\n\n' + v, 'meta': {'s': s, 'form': k}} for k, v in ASK.items() for s in range(30)]
res = run('e2w_write', items)
parsed, exact = [], []
for r in res:
    f = facts(r['meta']['s']); got = parse(r['meta']['form'], r['text'])
    parsed.append(got is not None); exact.append(got == f)
for i, r in enumerate(res):   # JSON with fences or words around counts as readable only if strict parse after fences works
    pass
table(res, exact, 'E2c written by Haiku: code reads all 100 values back exactly', [('code can parse it', parsed)])
print('fenced answers:', {k: sum('```' in r['text'] for r in res if r['setting'] == k) for k in ASK})
# another Haiku reads what the first wrote
def q(s):
    r = random.Random(s+1); f = facts(s); t = r.sample(f, 4)
    return [(f"colour of {t[0][0]}", t[0][3]), (f"x of {t[1][0]}", t[1][1]), (f"name of the one at column {t[2][1]}, row {t[2][2]}", t[2][0]), (f"second {t[3][0]} steps in", t[3][4])]
items = [{'setting': r['setting'], 'prompt': "A file written by another worker:\n" + r['text'] + '\n\n' + '\n'.join(f'q{i+1}: {a}' for i, (a, _) in enumerate(q(r['meta']['s']))) + '\nAnswer with JSON only: {"q1": .., "q2": .., "q3": .., "q4": ..}', 'meta': r['meta']} for r in res]
res2 = run('e2w_reader', items)
sc = []
for r in res2:
    a = js(r['text']); a = a if isinstance(a, dict) else {}
    sc.append(mean([str(a.get(f'q{i+1}')).lower() == str(v).lower() for i, (_, v) in enumerate(q(r['meta']['s']))]))
table(res2, sc, 'E2d a second Haiku reads that file')

# drawing a grid from coordinates, and coordinates from a grid
W, H = 12, 8
def pts(s):
    r = random.Random(s+3); return sorted(r.sample([(x, y) for x in range(W) for y in range(H)], 20))
def pic(s):
    w = set(pts(s)); return '\n'.join(''.join('#' if (x, y) in w else '.' for x in range(W)) for y in range(H))
items = [{'setting': 'writes a grid of signs from coordinates', 'prompt': f'A map {W} wide, {H} high. Walls at [x,y] (y=0 is the top row): {json.dumps([list(c) for c in pts(s)])}\nDraw it: exactly {H} lines of exactly {W} signs, "#" for a wall, "." for free, no spaces, nothing else.', 'meta': {'s': s, 'k': 'g'}} for s in range(30)]
items += [{'setting': 'writes coordinates from a grid of signs', 'prompt': f'"#" is a wall. The first line is y=0, the first sign of a line is x=0.\n{pic(s)}\nList every wall as JSON only: [[x,y], ...]', 'meta': {'s': s, 'k': 'c'}} for s in range(30)]
res = run('e2w_grid', items)
sc = []
for r in res:
    s = r['meta']['s']
    if r['meta']['k'] == 'g': sc.append([l.strip() for l in r['text'].strip().strip('`').strip().split('\n')] == pic(s).split('\n'))
    else:
        a = js(r['text'])
        try: sc.append(sorted(tuple(c) for c in a) == pts(s))
        except Exception: sc.append(False)
table(res, sc, 'E2e between coordinates and a drawn grid: exact')
