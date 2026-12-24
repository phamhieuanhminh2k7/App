"""A role that must read 1, 2, 4, 8 other roles' files (40 shots each) before writing its own 8 lines."""
from lab import *
import random
ROLES = [('timing','start_second'),('movement','steps'),('size','height_px'),('light','brightness'),('camera','zoom_percent'),('props','prop_count'),('crowd','extras'),('text','letters')]
def files(s, k):
    r = random.Random(s)
    return [[{'shot': i, field: r.randrange(1, 90), 'mood': r.choice(['calm','tense','funny','sad']), 'note': r.choice(['hold','cut fast','slow in','as before','new angle'])} for i in range(1, 41)] for _, field in ROLES[:k]]
def asked(s): return sorted(random.Random(s+99).sample(range(1, 41), 8))
def prompt(s, k, how, need):
    fs = files(s, k); a = asked(s)
    use = ROLES[:k] if need == 'all' else [ROLES[s % k]]
    if how == 'whole files': body = '\n\n'.join(f'FILE of the {ROLES[i][0]} role:\n' + json.dumps(f) for i, f in enumerate(fs))
    elif how == 'only the needed lines': body = '\n\n'.join(f'FILE of the {ROLES[i][0]} role (only your shots):\n' + json.dumps([{'shot': x['shot'], ROLES[i][1]: x[ROLES[i][1]]} for x in f if x['shot'] in a]) for i, f in enumerate(fs) if ROLES[i] in use)
    else: body = 'One table, joined by code:\n' + json.dumps([{'shot': n, **{ROLES[i][1]: fs[i][n-1][ROLES[i][1]] for i in range(k) if ROLES[i] in use}} for n in a])
    names = ' + '.join(f for _, f in use)
    return f'{body}\n\nYou are the summing role. For each of the shots {a} give total = {names} (values of that shot). Answer with JSON only: {{"<shot>": total, ...}}'
def want(s, k, need):
    fs = files(s, k); use = range(k) if need == 'all' else [s % k]
    return {str(n): sum(fs[i][n-1][ROLES[i][1]] for i in use) for n in asked(s)}
N = 25
items = []
for need in ('all', 'one'):
    for k in (1, 2, 4, 8):
        for how in ('whole files', 'only the needed lines', 'joined by code'):
            if need == 'one' and (k == 1 or how == 'joined by code'): continue
            items += [{'setting': f'needs {need} of {k} files, {how}', 'prompt': prompt(s, k, how, need), 'meta': {'s': s, 'k': k, 'need': need}} for s in range(N)]
res = run('e3_read', items)
whole, line = [], []
for r in res:
    m = r['meta']; w = want(m['s'], m['k'], m['need']); a = js(r['text']); a = a if isinstance(a, dict) else {}
    g = [a.get(n) == v for n, v in w.items()]
    whole.append(all(g)); line.append(mean(g))
table(res, whole, 'E3 reading other roles: all 8 totals right', [('single lines right', line)])
print({s: round(mean([r['tin'] for r in res if r['setting'] == s])) for s in dict.fromkeys(r['setting'] for r in res)})
