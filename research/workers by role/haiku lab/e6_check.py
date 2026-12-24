"""Four ways to catch a fault: self-check, a second Haiku, code that reports back, thinking."""
from lab import *
import importlib
e9 = importlib.import_module('e9_rules')
N = 80; K = 5
def ids(s): return e9.chosen(s, K)
def rules(s): return '\n'.join(f'- {e9.RULES[i][0]}' for i in ids(s))
def faults(s, r):
    a = e9.got(r)
    if a is None: return ['the answer is not a JSON list of 8 strings']
    out = []
    for i in ids(s):
        if not e9.kept(a, i): out.append(f'broken rule: {e9.RULES[i][0]}')
    return out
def base(setting, extra='', **k): return [dict({'setting': setting, 'prompt': e9.prompt(s, K, extra), 'meta': {'s': s}}, **k) for s in range(N)]
plain = run('e6_plain', base('one call'))
selfc = run('e6_self', base('told to check itself', 'Before you answer, check every caption against every rule, one by one, and repair what breaks a rule.\n'))
think = run('e6_think', base('thinking switched on', think=True))
chk = run('e6_checker', [{'setting': 'a second Haiku checks', 'meta': r['meta'], 'prompt': f'Another worker wrote 8 captions under these rules:\n{rules(r["meta"]["s"])}\n\nThe captions:\n{r["text"]}\n\nCheck every rule. If one is broken, repair only what breaks it. Answer with JSON only: the list of 8 strings (unchanged if nothing is broken).'} for r in plain])
bad = [r for r in plain if faults(r['meta']['s'], r)]
def again(rows, tag, how):
    return run(tag, [{'setting': how, 'meta': r['meta'], 'prompt': e9.prompt(r['meta']['s'], K) + f'\n\nYour answer was:\n{r["text"]}\nCode checked it and found:\n' + '\n'.join(faults(r['meta']['s'], r)) + '\nRepair only that. Answer with the JSON list only.'} for r in rows])
fix1 = again(bad, 'e6_fix1', 'code reports, one retry') if bad else []
bad2 = [r for r in fix1 if faults(r['meta']['s'], r)]
fix2 = again(bad2, 'e6_fix2', 'code reports, second retry') if bad2 else []
def final(first, *later):
    d = {r['meta']['s']: [r] for r in first}
    for rows in later:
        for r in rows: d[r['meta']['s']].append(r)
    return d
print('\n## E6 five rules, 80 tasks: all rules kept at the end')
print('| way | right | $ per task | seconds | a good answer broken by the check |')
print('|---|---|---|---|---|')
def row(name, d, harm=''):
    ok = mean([not faults(s, v[-1]) for s, v in d.items()])
    print(f'| {name} | {100*ok:.0f}% | {mean([sum(x["dollars"] for x in v) for v in d.values()]):.5f} | {mean([sum(x["seconds"] for x in v) for v in d.values()]):.1f} | {harm} |')
row('one call', final(plain))
row('told to check itself', final(selfc))
row('thinking switched on', final(think))
good = {r['meta']['s'] for r in plain if not faults(r['meta']['s'], r)}
harm = sum(bool(faults(r['meta']['s'], r)) for r in chk if r['meta']['s'] in good)
row('a second Haiku checks every answer', final(plain, chk), f'{harm} of {len(good)}')
row('code reports, one retry', final(plain, fix1))
row('code reports, two retries', final(plain, fix1, fix2))
allr = plain + selfc + think + chk + fix1 + fix2
print(f'total ${sum(r["dollars"] for r in allr):.4f}, {len(allr)} calls')
