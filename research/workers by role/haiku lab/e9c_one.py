"""Follow-up: one or two rules were broken MORE often than twenty. Why, and what cures it?"""
from lab import *
import importlib
e9 = importlib.import_module('e9_rules')
R = {'at most 7 words': 0, 'word "door" in exactly 2': 4, 'one caption of exactly 2 words': 14}
WAYS = {'the rule alone': '', 'the rule + "check every caption against it before you answer"': 'Before you answer, check every caption against every rule, one by one, and repair what breaks a rule.\n'}
items = []
for rn, i in R.items():
    for wn, extra in WAYS.items():
        for s in range(30):
            p = f'Write 8 short captions, in order, for a video about {e9.TOPICS[s % 10]}.\nRules:\n1. {e9.RULES[i][0]}\n{extra}Answer with JSON only: a list of 8 strings.'
            items.append({'setting': f'{rn} | {wn}', 'prompt': p, 'meta': {'i': i}})
res = run('e9c_one', items)
table(res, [e9.kept(e9.got(r), r['meta']['i']) for r in res], 'E9c one rule at a time')
