import random
def filler(words, s):
    r = random.Random(s)
    subj = ['The narrator','The camera','Each window','The floor','The alarm light','A crate','The vent','The map card','The door','The hum of the ship','A subtitle','The meeting table']
    verb = ['stays','moves','fades','is drawn','appears','is kept','turns','rests','waits','is placed']
    tail = ['with a thin dark outline.','in the lower third when nothing else is there.','slowly, so that the eye can follow.','only in wide shots.','as it did in the shot before.','behind the figures and never in front of them.','with the same soft grey shadow.','after the cut, not before it.']
    out = []; n = 0
    while n < words:
        line = f'{r.choice(subj)} {r.choice(verb)} {r.choice(tail)}'; out.append(line); n += len(line.split())
    return out
