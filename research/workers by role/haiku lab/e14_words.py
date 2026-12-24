"""Where Haiku answers without working it out (short answers) - which sentence cures it?"""
from lab import *
import importlib, random
e9 = importlib.import_module('e9_rules')
WAYS = {'plain': '', '"Work it out step by step before you answer; then give the answer on the last line."': 'Work it out step by step before you answer; then give the answer alone on the last line.',
        '"Check your answer before you give it."': 'Check your answer before you give it.'}
items = []
for w, t in WAYS.items():
    for s in range(60):
        items.append({'setting': f'sum | {w}', 'prompt': f'What is {s+17} * {s+123}? Answer with the number only.' + (' ' + t if t else ''), 'meta': {'k': 'sum', 's': s}})
    for s in range(40):
        items.append({'setting': f'door rule | {w}', 'prompt': f'Write 8 short captions, in order, for a video about {e9.TOPICS[s % 10]}.\nRules:\n1. {e9.RULES[4][0]}\n{t}\nAnswer with JSON only: a list of 8 strings.', 'meta': {'k': 'door', 's': s}})
res = run('e14_words', items)
def right(r):
    if r['meta']['k'] == 'sum':
        l = r['text'].strip().split('\n')[-1]
        return re.sub(r'[^0-9]', '', l.split('=')[-1]) == str((r['meta']['s']+17) * (r['meta']['s']+123))
    t = r['text']; i = t.rfind('['); a = js(t[i:]) if i >= 0 else None
    return isinstance(a, list) and len(a) == 8 and e9.kept(a, 4)
table(res, [right(r) for r in res], 'E14 one sentence that makes it work the answer out')
