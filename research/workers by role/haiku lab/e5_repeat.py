"""The same call 30 times, and what 'run three, code picks' is worth."""
from lab import *
import itertools, random, importlib
e9 = importlib.import_module("e9_rules")
items = []
for inst in range(10):
    items += [{'setting': 'captions, 5 rules', 'prompt': e9.prompt(inst*4+1, 5), 'meta': {'i': inst}} for _ in range(12)]
CREATIVE = {'hook line': 'Write the first spoken line (at most 12 words) of a short video about a crew member who guarded a button nobody uses. Answer with the line only.',
            'layout': 'A 1080x1920 screen. Place a title, a figure and a button. Answer with JSON only: {"title": [x,y], "figure": [x,y], "button": [x,y]} (centres).',
            'dance idea': 'Invent one funny 5-second move for a small cartoon crew member. One sentence.',
            'palette': 'Give 4 hex colours for a tense night scene on a space ship. JSON list only.'}
for k, p in CREATIVE.items(): items += [{'setting': k, 'prompt': p, 'meta': {'k': k}} for _ in range(30)]
res = run('e5_repeat', items)
print('\n## E5a creative: how alike are 30 answers to the same call')
print('| task | different answers of 30 | the most common one | share starting with the same 3 words |')
print('|---|---|---|---|')
from collections import Counter
for k in CREATIVE:
    a = [re.sub(r'\s+', ' ', r['text'].strip().lower()) for r in res if r['setting'] == k]
    c = Counter(a); first = Counter(' '.join(x.split()[:3]) for x in a)
    print(f'| {k} | {len(c)} | {c.most_common(1)[0][1]} times: {c.most_common(1)[0][0][:90]!r} | {first.most_common(1)[0][1]} |')
    for t, m in first.most_common(3): print(f'     start "{t}": {m}')
print('\n## E5b strict task (captions with 5 rules), 10 tasks x 12 repeats each')
rows = [r for r in res if r['setting'] == 'captions, 5 rules']
per = []; distinct = []
for i in range(10):
    mine = [r for r in rows if r['meta']['i'] == i]
    ids = e9.chosen(i*4+1, 5)
    per.append([all(e9.kept(e9.got(r), j) for j in ids) for r in mine])
    distinct.append(len(set(r['text'].strip() for r in mine)))
p = mean([mean(x) for x in per])
print(f'one call right {100*p:.0f}%; per task {[round(100*mean(x)) for x in per]}; different answers of 12: {distinct}')
for k in (2, 3, 5):
    anyk = mean([mean([any(c) for c in itertools.combinations(x, k)]) for x in per])
    print(f'at least one of {k} right: measured {100*anyk:.0f}%, if the tries were independent {100*(1-(1-p)**k):.0f}%')
print(f'$ per call {mean([r["dollars"] for r in rows]):.5f}')
print(f'total ${sum(r["dollars"] for r in res):.4f}, {len(res)} calls')
