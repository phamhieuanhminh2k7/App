import sys, json, re, time, os
sys.path[:0] = [os.path.abspath("tools"), os.path.dirname(os.path.abspath(__file__))]
sys.stdout.reconfigure(encoding="utf-8")
from role_run import call
import board as B
D = "research/workers by role/skill/trials/job01 v1"
SHEET = open(D + "/sheet.txt", encoding="utf-8").read()
TAIL = 'If something you need is not here, write "MISSING: name" in "note". Answer with only the file: one JSON object, no prose, no comments.'
ITEMS = ", ".join(B.ITEMS)

ORDER = {}
ORDER["words"] = f'''YOUR ROLE: words. You own one thing: the five narrator lines, their seconds, and which items each line shows.
FILE FORM (the example values are placeholders, do not use them):
{{"lines":[{{"id":"L1","start":NN,"end":NN,"text":"XXX","shows":["XXX","XXX"]}}],"note":""}}
RULES
- Exactly five lines, ids L1 L2 L3 L4 L5, in order, not overlapping. The last one ends at 19.5 or before.
- At most 2.5 words a second in every line. A 4 second line has at most 10 words.
- No digits in "text": write "three", not "3".
- Every one of these items is in exactly one "shows" list: {ITEMS}
- A thing is shown in the same line or a later line than what it stands on: tri before its labels and squares; a square before its little squares; little squares before its number; eq_numbers after all three numbers.
- The line that shows num_9 says the word "nine". The line that shows num_16 says "sixteen". The line that shows num_25 says "twenty-five" (with the hyphen).
- The lines must explain why: the little squares of the two short sides together are as many as the little squares of the long side.
{TAIL}'''

ORDER["drawing"] = '''YOUR ROLE: drawing. You own one thing: when each item is drawn and how long the drawing takes.
FILE FORM (the example values are placeholders):
{"rows":[{"item":"XXX","line":"LN","word":null,"at":NN,"dur":NN},{"item":"XXX","line":"LN","word":"XXX","at":null,"dur":NN}],"note":""}
RULES
- One row for every item: ''' + ITEMS + '''
- "line" is the line whose "shows" list has the item.
- One hand: rows never overlap. Each row starts at or after the one before has ended (its start + dur).
- A row starts either on a word ("word": copied letter for letter from that line, "at": null) or at a second ("word": null, "at": a number). The seconds of every word are given below.
- num_9 has "word":"nine", num_16 "sixteen", num_25 "twenty-five".
- A row starts inside its line (between the line's start and end). dur is 0.2 to 2.0 (eq_numbers and eq_letters up to 4.0). Everything has ended by 20.0.
- An item starts only after what it stands on is finished: labels and squares after tri; cells after their square; num after its cells; eq_numbers after the three nums.
- So plan backwards from each number's word: the square and its little squares must be finished before that word's second.
''' + TAIL

ORDER["accent"] = '''YOUR ROLE: accent. You own one thing: short highlights that make the viewer look at what the narrator says, above all the "why" (nine and sixteen little squares make twenty-five).
FILE FORM (the example values are placeholders):
{"rows":[{"line":"LN","word":"XXX","item":"XXX","effect":"glow","dur":NN}],"note":""}
RULES
- 3 to 10 rows. "effect" is only glow, fill or pulse. dur is 0.3 to 2.0.
- "item" is one of: ''' + ITEMS + '''
- "word" is copied letter for letter from that line. The highlight starts at that word's second.
- An item may be highlighted only after it is finished drawing (see "finished" below). Nothing is highlighted before.
- Every row ends by 20.0. You cannot draw, move or remove anything.
''' + TAIL

def parse(text):
    a, b = text.find("{"), text.rfind("}")
    try: return json.loads(text[a:b + 1])
    except Exception as e: return {"_bad": str(e)}

def word_list(words):
    return "\n".join(f'{l["id"]} {l["start"]} to {l["end"]} shows {l["shows"]}: ' + " ".join(f"{w}@{t}" for w, t in B.word_times(l)) for l in words["lines"])

def reads(role, files):
    if role == "words": return ""
    s = "\nFILE words.json:\n" + json.dumps(files["words"]) + "\nSECOND OF EVERY WORD (word@second):\n" + word_list(files["words"])
    if role == "accent":
        L = {l["id"]: l for l in files["words"]["lines"]}
        s += "\nWHEN EACH ITEM IS FINISHED:\n" + "\n".join(f'{r["item"]} finished {B.draw_start(r, L)+r["dur"]:.2f}' for r in files["draw" if "draw" in files else "drawing"]["rows"])
    return s

def check(role, d, files):
    if "_bad" in d: return [(role, "the file is not JSON: " + d["_bad"])]
    try:
        if role == "words": return B.check_words(d)
        if role == "drawing": return B.check_draw(d, files["words"])
        return B.check_accent(d, files["words"], files["drawing"])
    except Exception as e: return [(role, f"the file has the wrong form: {type(e).__name__} {e}")]

def ask(role, extra, tag):
    out = f"{D}/{tag}.txt"
    prompt = ORDER[role] + extra
    open(f"{D}/{tag}.prompt.txt", "w", encoding="utf-8").write(prompt)
    r = call(D, role, "haiku", prompt, out, system=SHEET)
    if not r["ok"]: raise SystemExit("call failed " + str(r["error"]))
    return r["text"]

def role(name, files, tag=None, start=None, note=None):
    """one role: first call (or a change), then at most 2 repairs"""
    tag = tag or name
    if start is None: d = parse(ask(name, reads(name, files), tag))
    else: d = parse(ask(name, reads(name, files) + "\nYOUR FILE as it is:\n" + json.dumps(start) + "\n" + note + "\nChange only what this needs, answer with the whole file.", tag))
    hist = [check(name, d, files)]
    n = 0
    while hist[-1] and n < 2:
        n += 1
        msg = "FAULTS in your file:\n" + "\n".join(f for _, f in hist[-1])
        d = parse(ask(name, reads(name, files) + "\nYOUR FILE as it is:\n" + json.dumps(d) + "\n" + msg + "\nChange only what these need, answer with the whole file.", f"{tag}.fix{n}"))
        hist.append(check(name, d, files))
    for k, h in enumerate(hist): print(f"{tag} try {k+1}: {len(h)} faults", [f for _, f in h])
    if d.get("note"): print(tag, "NOTE:", d["note"])
    files[name] = d
    json.dump(d, open(f"{D}/{tag}.json", "w", encoding="utf-8"), indent=1)
    return not hist[-1]

def summary(files):
    w = files["words"]; L = {l["id"]: l for l in w["lines"]}
    ev = [(B.draw_start(r, L), f'draw {r["item"]} ({r["dur"]} s)') for r in files["drawing"]["rows"]]
    ev += [(B.find_word(L[r["line"]], r["word"]), f'{r["effect"]} {r["item"]} ({r["dur"]} s)') for r in files["accent"]["rows"]]
    ev += [(l["start"], f'NARRATOR {l["id"]} until {l["end"]}: "{l["text"]}"') for l in w["lines"]]
    return "\n".join(f"{t:5.2f}  {s}" for t, s in sorted(ev, key=lambda e: e[0]))

def look(files, tag):
    p = ('You check the timeline of a 20 second upright chalk-board lesson: why a squared plus b squared equals c squared, 3-4-5 triangle. '
         'Each thing is drawn by hand, nothing is erased, positions are done by code.\nTIMELINE (second, event):\n' + summary(files) +
         '\nSay no only for what a viewer would notice as wrong. Answer only JSON: {"ok":true} or {"ok":false,"role":"words|drawing|accent","change":"..."}')
    open(f"{D}/{tag}.prompt.txt", "w", encoding="utf-8").write(p)
    r = call(D, tag, "sonnet", p, f"{D}/{tag}.txt", system=SHEET)
    print("LOOK", r["ok"], r["text"]); return parse(r["text"])
