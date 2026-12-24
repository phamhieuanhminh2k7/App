"""A fix: old file + a note. Does Haiku change exactly what the note touches, and nothing else?"""
from lab import *
import random
def file(s, n):
    r = random.Random(s)
    return [{'shot': i, 'start': (i-1)*3, 'seconds': 3, 'who': r.choice(['Pip','Bo','Mia']), 'room': r.choice(['Electrical','Medbay','Admin','Reactor']), 'size_px': r.randrange(40, 90), 'action': r.choice(['walks','waits','looks left','hops','sits'])} for i in range(1, n+1)]
def note(s, n, kind):
    r = random.Random(s+5); f = file(s, n); new = [dict(x) for x in f]
    if kind == 'one value':
        i = r.randrange(n); new[i]['size_px'] = 120
        return f'In shot {i+1} the figure must be 120 px.', new
    if kind == 'all of one kind':
        for x in new:
            if x['room'] == 'Medbay': x['room'] = 'Storage'
        return 'Medbay is now called Storage.', new
    if kind == 'ripple (one shot longer, later starts move)':
        i = r.randrange(n//2); new[i]['seconds'] = 5
        for x in new[i+1:]: x['start'] += 2
        return f'Shot {i+1} must last 5 seconds instead of 3. The shots after it start later, so nothing overlaps and there is no gap.', new
KINDS = ['one value', 'all of one kind', 'ripple (one shot longer, later starts move)']
S = 20
def prompts(how, s, n, kind):
    t, _ = note(s, n, kind); f = json.dumps(file(s, n))
    if how == 'whole file back': return f'Your file:\n{f}\n\nThe note: {t}\nChange only what the note touches. Answer with the whole new file, JSON only.'
    return f'Your file:\n{f}\n\nThe note: {t}\nChange only what the note touches. Answer with JSON only: a list of the changes, each {{"shot": n, "<key>": new value}} with only the keys that change.'
items = [{'setting': f'{n} shots, {kind}, {how}', 'prompt': prompts(how, s, n, kind), 'meta': {'s': s, 'n': n, 'kind': kind, 'how': how}} for n in (10, 40) for kind in KINDS for how in ('whole file back', 'only the changes') for s in range(S)]
res = run('e12_fix', items)
ok, extra = [], []
for r in res:
    m = r['meta']; _, new = note(m['s'], m['n'], m['kind']); old = file(m['s'], m['n']); a = js(r['text'])
    try:
        if m['how'] != 'whole file back':
            out = [dict(x) for x in old]
            for c in a:
                for k, v in c.items():
                    if k != 'shot': out[c['shot']-1][k] = v
            a = out
        ok.append(a == new); extra.append(len(a) == len(old) and all(x == y for x, y, o in zip(a, new, old) if y == o))
    except Exception: ok.append(False); extra.append(False)
table(res, ok, 'E12 a fix', [('untouched lines left alone', extra)])
