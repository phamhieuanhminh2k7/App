# python write_templates.py : the ten layouts out of sets.py as ready score lines -> templates.md
import json, sets
WHEN = {"1": "a rule or a sum-up; every word matters", "2": "the usual one: a quiet lead-in, then one or two words that hit", "3": "a number, or the first picture of the video: the giant word comes FIRST", "4": "too big for the picture; the word has 5 or more letters, only the outer two are cut", "5": "small, nothing, silence; once or twice in a video, after something big", "6": "height, or anything long; the turned word is spoken before the small ones", "7": "fight, trouble, anger; once in a video", "8": "a word said again and again, or something that grows", "9": "a contrast: but, yet; the gap is the pause", "10": "arriving somewhere; the last word stands in a new colour", "12": "a name or a short term that has to be kept"}
out = ["# Templates: one screen each. Change the words, keep sizes and gaps. `2000` = as wide as the zone, without the ceiling of \"fill\"", "Look for all: " + json.dumps(sets.P)]
n = 0
for name, _, s in sets.templates:
    k, t = name.split(" ", 1)
    if k in ("11", "12"): continue  # two sides: weakest; label: a mark, not a layout
    n += 1; out += [f"\n## {n}. {t}\nWhen: {WHEN[k]}.\n```json\n{json.dumps(s, ensure_ascii=False)}\n```"]
open("templates.md", "w", encoding="utf-8").write("\n".join(out) + "\n"); print(n)
