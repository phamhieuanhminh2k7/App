"""The 100,000-token edge on real calls, and what caching saves for 8 roles sharing one sheet."""
from lab import *
from e4_sheet_text import filler
import time
def text(words, s): return '\n'.join(filler(words, s))
Q = '\n\nAnswer with the single word ok.'
def one(name, items, at_once=12): return run(name, items, at_once)
cal = one('e11_cal', [{'setting': 'calibrate', 'prompt': text(20000, 1) + Q}])
per = (cal[0]['tin'] - 700) / 20000
print(f'20,000 words of the sheet = {cal[0]["tin"]} tokens; {per:.3f} tokens a word; ${cal[0]["dollars"]:.5f}')
for target in (95000, 106000):
    r = one(f'e11_{target}', [{'setting': str(target), 'prompt': text(int((target - 700) / per), 2) + Q}])[0]
    print(f'aimed {target}: in {r["tin"]} out {r["tout"]} ${r["dollars"]:.5f} -> ${r["dollars"]/r["tin"]*1e6:.3f} per million in, ok={r["ok"]} {r["error"]}')
SHEET = 'You are one worker in a team.\n\n' + text(2000, 7)
def roles(tag, **k): return [dict({'setting': tag, 'prompt': f'You are role number {i}. Answer with one sentence about where the camera stays.', 'system': SHEET + f'\nRun {tag}.'}, **k) for i in range(8)]
for tag, kw, first in (('no cache', {}, False), ('cache, all 8 at once', {'cache': True}, False), ('cache, one first then 7', {'cache': True}, True)):
    tag2 = tag
    it = roles(tag2 + str(int(time.time())) if not RESCORE else tag2, **kw)
    safe = re.sub(r'\W+', '_', tag)
    if first: r = one('e11_' + safe + '_a', it[:1]) + one('e11_' + safe + '_b', it[1:])
    else: r = one('e11_' + safe, it)
    print(f'{tag}: 8 roles ${sum(x["dollars"] for x in r):.5f}; cache written {sum(x["cw"] for x in r)}, read {sum(x["cr"] for x in r)}, tokens in {sum(x["tin"] for x in r)}; per call ' + ', '.join(f'{x["dollars"]:.5f}' for x in r))
