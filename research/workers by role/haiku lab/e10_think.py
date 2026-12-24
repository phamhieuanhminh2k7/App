"""Hidden thinking: how much is billed, what reduces it, what it is worth."""
from lab import *
import grid, e8_code
S = {'thinking off (the tool\'s default)': {}, 'off, effort low': {'effort': 'low'}, 'thinking on, effort low': {'think': True, 'effort': 'low'},
     'thinking on, effort medium': {'think': True, 'effort': 'medium'}, 'thinking on, effort high': {'think': True, 'effort': 'high'}}
N = 20
def tasks():
    out = []
    for s in range(N):
        out.append(('tiny sum', f'What is {s+17} * {s+23}? Answer with the number only.', {'s': s}))
        out.append(('map, 1 figure', grid.prompt(grid.instance(1, s)), {'s': s, 'n': 1}))
        out.append(('map, 4 figures', grid.prompt(grid.instance(4, s)), {'s': s, 'n': 4}))
        F = e8_code.fns(s); k = e8_code.KINDS[s % 5]
        out.append(('code, exact order', e8_code.order(F, [k], 3), {'s': s, 'names': [k]}))
    return out
items = [dict({'setting': f'{t} | {name}', 'prompt': p, 'meta': dict(m, t=t)}, **o) for name, o in S.items() for t, p, m in tasks()]
res = run('e10_think', items)
def right(r):
    m = r['meta']
    if m['t'] == 'tiny sum': return r['text'].strip().replace(',', '') == str((m['s']+17) * (m['s']+23))
    if m['t'].startswith('map'): return grid.check(grid.instance(m['n'], m['s']), js(r['text']))[0]
    return e8_code.check([r])[0][0]
sc = [right(r) for r in res]
table(res, sc, 'E10 thinking', [])
print('\nsigns visible in the answer (mean):', {s: round(mean([len(r['text']) for r in res if r['setting'] == s])) for s in dict.fromkeys(r['setting'] for r in res)})
