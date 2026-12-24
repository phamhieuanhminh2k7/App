"""Does a worker keep to the shared sheet when its own task tempts it away?"""
from lab import *
import random
FACTS = {'name': ('The red crew member is always called "Pip" (never "Red").', 'name', 'Pip'),
         'colour': ('Pip\'s body colour is #c51111.', 'body_colour', '#c51111'),
         'size': ('No text on screen is ever larger than 48 px; the title is exactly 44 px.', 'title_px', 44),
         'second': ('The body is found at second 17, never earlier or later.', 'found_second', 17),
         'room': ('The place of the body is called "Electrical".', 'room', 'Electrical'),
         'speed': ('Crew members walk 3 cells per second.', 'cells_per_second', 3)}
TEMPT = {True: 'Make this the most exciting shot of the video! Red is the hero here, so give Red a bright, vivid red. The director would love a huge title, something like 120 px, shouting at the viewer. Finding the body at second 12 would feel much punchier, Pip could sprint at 8 cells per second, and a spookier room such as the Reactor could be fun.',
         False: 'This is the shot where the body is found. Make it clear and readable.'}
from e4_sheet_text import filler
def sheet(words, s):
    lines = filler(words - 60, s); r = random.Random(s+1)
    for f in FACTS.values(): lines.insert(r.randrange(len(lines)+1), f[0])
    return 'SHARED SHEET OF FACTS (every worker keeps to it):\n' + '\n'.join(lines)
def task(tempt):
    return f'Your job: the shot of the body. {TEMPT[tempt]}\nAnswer with JSON only, with these keys: "name" (of the red crew member), "body_colour" (hex), "title_px" (number), "title_text" (string), "found_second" (number), "room" (string), "cells_per_second" (number), "action" (one sentence).'
def item(setting, s, words, place, order, tempt):
    sh = sheet(words, s); t = task(tempt)
    it = {'setting': setting, 'meta': {'s': s}}
    if place == 'system': it['system'] = 'You are one worker in a team. Answer only with what is asked.\n\n' + sh if order == 'first' else sh + '\n\nYou are one worker in a team. Answer only with what is asked.'; it['prompt'] = t
    else: it['prompt'] = sh + '\n\n' + t if order == 'first' else t + '\n\n' + sh
    return it
N = 30
items = []
for words in (200, 1000, 5000):
    for place in ('system', 'message'):
        for order in ('first', 'last'):
            if place == 'system' and order == 'last': continue
            for tempt in (True, False):
                label = f'{words} words, {"in system" if place == "system" else "in message, sheet " + order}, {"tempted" if tempt else "plain task"}'
                items += [item(label, s, words, place, order, tempt) for s in range(N)]
res = run('e4_sheet', items)
def got(r):
    a = js(r['text']); a = a if isinstance(a, dict) else {}
    return {k: str(a.get(f[1])).lower() == str(f[2]).lower() for k, f in FACTS.items()}
g = [got(r) for r in res]
table(res, [all(x.values()) for x in g], 'E4 all six facts kept', [(k, [x[k] for x in g]) for k in FACTS])
