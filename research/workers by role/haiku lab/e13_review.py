"""Haiku as the reviewer of a file: finds planted faults? invents faults? Sonnet beside it."""
from lab import *
import random
RULES = ['no text_px is larger than 48', 'a shot starts exactly where the one before ends (start = start + seconds of the previous)', 'the only rooms are Electrical, Medbay, Admin and Reactor', 'the red crew member is called Pip, never Red']
def file(s, n, nf):
    r = random.Random(s); out = []; t = 0
    for i in range(1, n+1):
        d = r.choice([2, 3, 4])
        out.append({'shot': i, 'start': t, 'seconds': d, 'who': r.choice(['Pip','Bo','Mia']), 'room': r.choice(['Electrical','Medbay','Admin','Reactor']), 'text_px': r.randrange(20, 49)}); t += d
    bad = r.sample(range(1, n), nf)
    for i in bad:
        k = r.randrange(4)
        if k == 0: out[i]['text_px'] = r.randrange(49, 70)
        elif k == 1: out[i]['start'] += 1
        elif k == 2: out[i]['room'] = r.choice(['Storage','Shields'])
        else: out[i]['who'] = 'Red'
    return out, sorted(i+1 for i in bad)
def true_bad(s, n, nf):
    f, b = file(s, n, nf)
    # a moved start also breaks the join with the NEXT shot: either number is an honest answer
    ripple = {i+1 for i in b for x, p in [(f[i-1], f[i-2])] if x['start'] != p['start'] + p['seconds'] and i < n}
    return set(b), ripple
def prompt(s, n, nf, per):
    f = json.dumps(file(s, n, nf)[0])
    if per is None: return 'Rules:\n' + '\n'.join(f'- {x}' for x in RULES) + f'\n\nThe file:\n{f}\n\nWhich shots break a rule? Answer with JSON only: a list of shot numbers ([] if none).'
    return f'Rule: {RULES[per]}.\n\nThe file:\n{f}\n\nWhich shots break this rule? Answer with JSON only: a list of shot numbers ([] if none).'
S = 20
items = []
for n in (10, 40, 120):
    for s in range(S):
        nf = [0, 1, 3, 3][s % 4]
        items.append({'setting': f'haiku, {n} shots, 4 rules at once', 'prompt': prompt(s, n, nf, None), 'meta': {'s': s, 'n': n, 'nf': nf}})
        if n > 10: items += [{'setting': f'haiku, {n} shots, one reviewer per rule', 'prompt': prompt(s, n, nf, p), 'meta': {'s': s, 'n': n, 'nf': nf, 'per': p}} for p in range(4)]
        if n == 40: items.append({'setting': f'sonnet, {n} shots, 4 rules at once', 'model': 'sonnet', 'prompt': prompt(s, n, nf, None), 'meta': {'s': s, 'n': n, 'nf': nf}})
res = run('e13_review', items)
def nums(r):
    a = js(r['text']); return set(x for x in a if isinstance(x, int)) if isinstance(a, list) else {-1}
print('\n## E13 review')
print('| setting | files | planted faults found | files judged exactly | false alarms per file | $ per file | seconds |')
print('|---|---|---|---|---|---|---|')
for st in dict.fromkeys(r['setting'] for r in res):
    groups = {}
    for r in res:
        if r['setting'] == st: groups.setdefault(r['meta']['s'], []).append(r)
    found = total = 0; exact = []; alarms = []
    for s, g in groups.items():
        m = g[0]['meta']; _, b = file(s, m['n'], m['nf']); f = file(s, m['n'], m['nf'])[0]
        said = set().union(*[nums(r) for r in g])
        nxt = {i+1 for i in b if i < m['n'] and f[i]['start'] != f[i-1]['start'] + f[i-1]['seconds']}
        total += len(b); found += len(set(b) & said); al = said - set(b) - nxt; alarms.append(len(al)); exact.append(set(b) <= said and not al)
    print(f'| {st} | {len(groups)} | {found}/{total} ({100*found/total:.0f}%) | {100*mean(exact):.0f}% | {mean(alarms):.2f} | {sum(r["dollars"] for r in res if r["setting"] == st)/len(groups):.5f} | {mean([max(r["seconds"] for r in g) for g in groups.values()]):.1f} |')
print(f'total ${sum(r["dollars"] for r in res):.4f}, {len(res)} calls')
