"""One, five, ten, twenty rules: which get dropped? And what an example does."""
from lab import *
import random
TOPICS = ['a crew member who guards a button nobody presses','a lost sock in a space ship laundry','a cook who burns the same soup daily','a night guard of an empty museum','a delivery robot stuck at a door',
          'a gardener on the moon','a lighthouse with a broken lamp','a cat that opens the fridge','a clock that runs backwards','a diver who finds a phone']
W = lambda c: re.findall(r"[A-Za-z0-9']+", c)
COLOURS = {'red','blue','green','yellow','black','white','pink','orange','purple','grey','gray','brown','cyan'}
RULES = [
 ('each caption has at most 7 words', lambda a: all(len(W(c)) <= 7 for c in a)),
 ('no exclamation marks anywhere', lambda a: not any('!' in c for c in a)),
 ('the first caption is a question ending in "?"', lambda a: a[0].strip().endswith('?')),
 ('no caption starts with the word "The"', lambda a: not any(W(c)[:1] == ['The'] for c in a)),
 ('the word "door" appears in exactly 2 captions', lambda a: sum('door' in [w.lower() for w in W(c)] for c in a) == 2),
 ('every number is written with digits, never as a word', lambda a: not any(w.lower() in ('one','two','three','four','five','six','seven','eight','nine','ten','twenty','hundred') for c in a for w in W(c))),
 ('the last caption is exactly: Watch again.', lambda a: a[-1].strip() == 'Watch again.'),
 ('no commas', lambda a: not any(',' in c for c in a)),
 ('every caption ends with "." or "?"', lambda a: all(c.strip()[-1:] in '.?' for c in a)),
 ('no two captions start with the same word', lambda a: len({(W(c) or [''])[0].lower() for c in a}) == len(a)),
 ('the hero is called "Pip" in at least 2 captions', lambda a: sum('Pip' in c for c in a) >= 2),
 ('the third caption contains a number in digits', lambda a: bool(re.search(r'\d', a[2]))),
 ('no word ends in "ly"', lambda a: not any(w.lower().endswith('ly') for c in a for w in W(c))),
 ('never use the word "and"', lambda a: not any('and' in [w.lower() for w in W(c)] for c in a)),
 ('at least one caption has exactly 2 words', lambda a: any(len(W(c)) == 2 for c in a)),
 ('no apostrophes or quotation marks', lambda a: not any(ch in c for c in a for ch in '\'"’“”')),
 ('the fifth caption names a colour', lambda a: any(w.lower() in COLOURS for w in W(a[4]))),
 ('never use the word "I"', lambda a: not any(w == 'I' for c in a for w in W(c))),
 ('the second caption starts with "But"', lambda a: a[1].startswith('But')),
 ('no caption is longer than 40 characters', lambda a: all(len(c) <= 40 for c in a))]
def chosen(s, k): return [(s + j) % 20 for j in range(k)] if k < 20 else list(range(20))
def prompt(s, k, extra=''):
    ids = chosen(s, k)
    rules = '\n'.join(f'{n+1}. {RULES[i][0]}' for n, i in enumerate(ids))
    return f'Write 8 short captions, in order, for a video about {TOPICS[s % 10]}.\n' + (f'Rules:\n{rules}\n' if ids else '') + extra + 'Answer with JSON only: a list of 8 strings.'
def got(r):
    a = js(r['text'])
    return a if isinstance(a, list) and len(a) == 8 and all(isinstance(c, str) for c in a) else None
def kept(a, i):
    try: return bool(a) and RULES[i][1](a)
    except Exception: return False
N = 60
def experiment():
    items = [{'setting': f'{k} rules', 'prompt': prompt(s, k), 'meta': {'s': s, 'k': k}} for k in (0, 1, 5, 10, 20) for s in range(N)]
    res = run('e9_rules', items)
    allk, each = [], []
    for r in res:
        a = got(r); ids = chosen(r['meta']['s'], r['meta']['k'])
        v = [kept(a, i) for i in ids]; allk.append(all(v) if ids else a is not None); each.append(mean(v) if ids else (a is not None))
    table(res, allk, 'E9a rules: every given rule kept', [('single rules kept', each)])
    print('\n| rule | by luck (not asked) | as 1 rule | among 5 | among 10 | among 20 |\n|---|---|---|---|---|---|')
    for i, (t, _) in enumerate(RULES):
        line = f'| {t} | {100*mean([kept(got(r), i) for r in res if r["meta"]["k"] == 0]):.0f}% |'
        for k in (1, 5, 10, 20):
            v = [kept(got(r), i) for r in res if r['meta']['k'] == k and i in chosen(r['meta']['s'], k)]
            line += f' {100*mean(v):.0f}% of {len(v)} |'
        print(line)
    EX = 'An example of a good answer (for another topic):\n["Who waters the plastic plant?", "Pip does. 3 times a day.", "Nobody has told Pip.", "Day 41. Still green.", "A red can. A full one.", "Then a leaf falls off.", "Glue. So much glue.", "Watch again."]\n'
    items = [{'setting': s2, 'prompt': prompt(s, 0, ex), 'meta': {'s': s}} for s2, ex in (('no example', ''), ('one example', EX), ('example + "do not copy its shape or words"', EX + 'Do not copy its words or its shape; find your own.\n')) for s in range(60)]
    res = run('e9_example', items)
    ex = json.loads(EX[EX.index('['):].strip())
    def like(r):
        a = got(r) or []
        if not a: return {}
        return {'copies a line': any(c in ex for c in a), 'ends "Watch again."': a[-1] == 'Watch again.', 'starts with a question': a[0].endswith('?'), 'has "Pip"': any('Pip' in c for c in a), 'has "Day N" line': any(c.startswith('Day ') for c in a)}
    ks = ['copies a line','starts with a question','ends "Watch again."','has "Pip"','has "Day N" line']
    L = [like(r) for r in res]
    table(res, [got(r) is not None for r in res], 'E9b the pull of an example (share of answers)', [(k, [x.get(k, False) for x in L]) for k in ks])
if __name__ == '__main__': experiment()
