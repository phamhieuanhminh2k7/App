# The workflow "Steps to a result": raw footage of somebody making something and his earlier videos in, a short in his own way out. Data for the builder of the app (engine/flow_skill.py).
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.abspath(os.path.join(HERE, "..", "..")); KIT = os.path.join(RAW, "kit"); PACK = os.path.join(RAW, "pack")
def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as f: return f.read()
AWAY = "\n\nThe owner is away and nobody answers: never ask him a question, decide it yourself."
C = read(KIT, "CARD.md"); PLAN = C[C.index("## plan.json"):C.index("## edit.json")]; MOVES = re.search(r"^\*\*Moves\*\*.*?(?=^\*\*Turns)", C, re.M | re.S)[0]
LAST = read(KIT, "steps.py"); LAST = "\n".join(l.lstrip("# ") for l in LAST[:LAST.index("from things_ground")].splitlines()); T = read(KIT, "card things.md"); THINGS = T[:T.index("**sum**")] + T[T.index("**label**"):T.index("**draw**")]
SIGNS = """You see ONE sheet of stills from one of this person's EARLIER, finished videos; its name is above, its numbers stand in the text. Look for this person's own signs. Report only what is on the sheet, each with the second written on the still:
- the first and the last seconds: is the finished thing shown there?
- every still with writing or a sign laid over the film: which letters (fat round, typewriter, leaning, plain), their colour, what ground, where, what it says;
- clothes, tools, tiles, table: the two or three colours that come back;
- how long one shot is held; hands or face; how near;
- how waiting and fast pictures are treated, if you can see it.
Then one line: what is NOT there at all (captions, zooms, stickers, arrows). At most 12 lines, no praise."""
PERSON = """You turn what one person has already posted into RULES an editor can follow and a LOOK for his next short. You read the numbers of 4 to 8 of his earlier videos and what helpers saw on their stills. His new raw film is not your business. He films his hands making something.

First the rules, each on one line, beginning with its name: A1.. (always, 3 to 5), N1.. (never, 3 to 5), P1.. (prefers, 2 to 4). Each says what an editor DOES or leaves, and ends with the video and second that shows it, like: cfc32bf3 @ 1-6. "Never" says in how many videos it is missing. No bare adjectives. A guess is marked (guess).
Then four numbers, measured, then the limit for a short of 55 seconds: additions a minute (words or signs laid on the picture), length of a shot, words a minute, share of time without a word.
Then three lines that decide the edit:
FORM: "list" (all steps stand under the picture and tick; for a person who teaches in whole steps, slowly, in long shots) or "counter" (a bar and only the step at work; for a person who writes little and cuts every 2 to 4 seconds) or "none" (rawness is his point: no steps under the picture, captions and at most three additions), and why.
WINDOW: 810 (with a list), 1080 (with a counter: nearer to the hands), and why.
OPENS WITH: the finished thing, or the job in one sentence, as he does himself.
Last the look, one JSON block, a change of the nearest of four looks: raw (torn paper, marker, trembling), clean (dark exact cards), playful (stickers, bouncing), calm (long fades, quiet). Change only what a rule asks for:
```json
{"base": "calm", "change": {"colours": {"text": "#FFFFFF", "edge": "#5A4632", "accent": "#E8C24A", "good": "#5E9B45", "bad": "#C9252C"}, "type": {"font": "serif italic", "loud": "serif bold", "swell": 0.02}, "surface": {"window": "line"}, "turns": {"jump": "cut", "take": "cut", "insert": "cut", "leave": "cut", "speed": "cut"}, "captions": {"font": "serif italic", "size": 56, "ground": "none", "stress": "none"}, "limits": {"moves_a_minute": [0, 10], "still_at_most": 12}}}
```
(An example; every value must come from HIS videos; the lower limit of moves is 0 with a list or a counter, which grows by itself.) "edge" is the ground under his picture, large: take a colour of his clothes, his table, his screen, dark enough for white letters. "accent" is for numbers: the colour he writes in. "type.loud" and "swell" (0 to 0.04, fatter): the letters nearest to his. Letters there are: clean, clean thin, serif, serif bold, serif italic, georgiaz.ttf (leaning, bold), palab.ttf (soft, with feet), consolab.ttf (typewriter), courbd.ttf, hand, marker, narrow, black, round. Joins: cut, soft, slow fade."""
PLANNER = """You plan a short of 45 to 60 seconds from one person's raw film of MAKING something, and write the plan of its cut. You read the script in pieces (raw seconds, what is in the picture, what each sentence wants), where the hands may have finished a step (proposals of a program, about half of them right), and his rules. The viewer wants to be able to do it afterwards.

Give two things.
=== thread ===
WHAT: the finished thing, in at most 20 letters.
STEPS: 4 to 7 rows, only what a viewer must copy, in the order of the work: name (at most 16 letters, what the hands do) | the words it opens on | the words or second where it is finished | its number (minutes, grams, degrees, setting), with the words that say it | wait: none, or how long, and whether its picture was filmed (then its seconds without words) or not.
OPENS WITH and ENDS WITH: as his rules say; the finished thing is seen at the end longer than feels needed, 5 seconds or more.
LEFT OUT: what a viewer would need and does not get, honestly (at most 3 lines).
=== plan ===
one JSON object, the plan of the cut as the card says, with "pace": "natural", "frame": "window" and the "window" of his rules (none: "frame": "follow").
- "keep" in the order of the film. Words: "from" and "to" copied word for word, 3 to 5 words, with "near": the raw second. A whole hand move is shown from its beginning to its end, at least once in the film: the most important one.
- A cut lies where a step is finished. A piece begins where he begins to speak (his "Okay, ...") and ends at a pause written in the text; a piece that begins or ends in the middle of a run of words is heard as a chop.
- A wait that was filmed: "at": [from, to] of seconds WITHOUT words, and the same seconds in "speed" with "by" so that 1.2 to 2.5 seconds remain. A wait that was not filmed: keep the sentence that says how long, and right after it the sentence that says it is done ("it has doubled").
- Fast pictures of repeated work (turning the sixth one): the same, "by" 4 or 5.
- Nothing twice. No advertising, no "like and subscribe". If he burnt words into the picture ("shown at 8x speed"), do not speed that part up: his own words would become a lie.
- Add the seconds up: 48 to 58 together."""
EDITOR = """You make everything that is added to a person's short of making something. You read the steps, the words of the CUT film with their new seconds, and his rules. Answer with one JSON object and nothing else:
{"lasting": {...}, "things": [...], "moves": [...], "captions": {"place": 0.468, "fix": {}}}
LASTING: the steps under the picture, as its card says: "show": "steps", "form" as his rules say (FORM none: leave "lasting" out and use at most three things).
- "on" and "done" are words said in the cut film, copied from its list, two to four words, with "near": the new second when they are said twice; a step finishes when the hands finish, on "perfect", "there you go", or the first word of the next step. Where nobody speaks: "at" or "done at": second.
- "end": the first words over the finished thing: then the whole list stands there to be read.
- The number of a step comes on the word that says it. A scale that is read aloud may count: two or three numbers one after the other.
- wait "clock" only over seconds the cut runs faster (the log of the cut says "times as fast"); every other wait is a "sign", from the word that says how long to the word that says it is over, at least 1 second.
THINGS and MOVES: nearly always []. The list already shows steps and numbers. Something is laid INTO the picture only when a sentence claims what nobody can see and the list does not say it. Nothing over the hands.
CAPTIONS: "place" 0.468 under a window of 810, 0.60 under a window of 1080. "fix": one wrongly heard word -> the right one, only where the sense proves it."""
JUDGE = """You look at ONE sheet of stills from a person's short BEFORE it is filmed. You did not make it. You read his rules, the steps, and the edit. Look as a stranger with the sound off who wants to do it afterwards:
- is the step under the picture the one the hands are doing? Is a tick there before the hands have finished, or long after?
- is every number true: said by him, or readable in the picture?
- a wait: does a clock run only while the picture runs fast?
- can everything be read; does something cover hands, a face, a caption?
Then as somebody who knows him: which still breaks one of his rules? Name the rule.
Send back only what a viewer would notice, at most three faults: "item" the second written over the still, "fix" what to change. Stills cannot show movement: what is half there is just arriving. If it works, give an empty list."""
FINAL = """You are the last pair of eyes on a person's short. The sheet shows a still every two seconds: ABOVE the original film, BELOW the short made of it. You read his rules and limits, the numbers of the short, and what code found. You cannot hear it and never see it move. Nothing is changed any more: you tell the owner what it is.
1. Could somebody make the thing after this? What is missing?
2. His rules one by one: kept, broken (which second), or cannot be seen on stills. One line each. Then his limits against the numbers.
3. Does it still feel like THIS person, or did the edit take him over? What would he take out?
4. The weakest moment, with its second.
5. A mark from 1 to 10 for the short, and one for how much of him is left. Do not be kind."""
def flow(models=None):
    R, A = [], []; M = {"eyes": "haiku", "reading": "haiku", **(models or {})}
    def res(id, name, kind, about, x, y, type="made"): R.append({"id": id, "name": name, "type": type, "kind": kind, "gate": False, "about": about, "x": x, "y": y})
    def one(id, name, reads, works, gives, text, x, y, kind="one", check=None, fixed=(), rule=None, **k): A.append({"id": id, "name": name, "kind": kind, "model": M.get(id, "sonnet"), "reads": reads, "steps": [{"works": works, "gives": gives, "after": None, **({"check": check} if check else {})}], "instructions": text + AWAY, "x": x, "y": y, "breaks": "retry_once", "fixed": [{"name": n, "text": t} for n, t in fixed], **({"crew": {"rule": rule, "size": "", "jobs": []}} if rule else {}), **k})
    def code(id, name, tool, reads, works, gives, x, y): A.append({"id": id, "name": name, "kind": "tool", "tool": tool, "model": None, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None}], "x": x, "y": y, "breaks": "retry_once"})
    X = lambda n: n * 520; h = 260
    res("raw", "Your footage", "video", "what you filmed while you made it: one film, or its clips", X(0), 60, "variable"); res("numbers", "Your earlier videos in numbers", "text", "words, cuts, silences of 4 to 8 earlier videos", X(0), 420, "variable"); res("earlier", "Your earlier videos in stills", "list", "a sheet of stills for each", X(0), 560, "variable")
    res("seen", "What is in the footage", "list", "words, silences, hands, and stills", X(1), 60); res("stills_said", "What the stills show", "list", "a line for each still", X(2), 60); res("script", "The script in pieces", "text", "what is said, with what is seen", X(3), 60); res("marks", "The marks", "text", "a line for each piece", X(4), 60); res("reading", "What each sentence wants", "list", "the script, coloured", X(5), 60)
    res("ends", "Where the hands finish", "text", "likely ends of steps, by words and picture", X(2), 260); res("signs", "This person's own signs", "list", "what helpers saw on the earlier videos", X(1), 480); res("person", "The person's rules and look", "text", "always, never, prefers; form; the look", X(2), 480)
    res("thread", "The steps", "text", "what a viewer must copy, with numbers and waits", X(6), 60); res("plan", "Plan of the cut", "text", "which words and seconds stay", X(6), 220); res("cut", "The cut film", "list", "upright; its words with new seconds", X(7), 60); res("added", "What is added", "text", "steps, numbers, waits, captions", X(8), 60)
    res("edit", "The whole edit", "text", "in the person's look", X(9), 60); res("looked", "Stills of the edit", "list", "every step, number and wait", X(10), 60); res("look_check", "Remarks on the stills", "list", "faults seen before the film is made", X(11), 60)
    res("video", "The short", "video", "finished", X(12), 60); res("places", "Log of places", "list", "what lies where", X(12), 200); res("checked", "The check by numbers", "list", "faults by code", X(13), 200); res("beside", "Original above, short below", "list", "a still every two seconds, and the numbers", X(13), 60); res("verdict", "Could you make it now?", "list", "the final judge", X(14), 60)
    code("see", "Watches the footage", "pack_see", ["raw"], ["hears every word, finds hands and faces, takes stills"], ["seen"], X(0) + h, 60)
    one("eyes", "Eyes on the footage", ["seen"], ["say what each still shows"], ["stills_said"], read(PACK, "eyes.md"), X(1) + h, 60, kind="crew", rule="one subagent per given picture", effort="low")
    code("pieces", "Script", "pack_script", ["seen", "stills_said"], ["puts the talk into pieces"], ["script"], X(2) + h, 60)
    one("reading", "Reading", ["script"], ["mark what each piece wants"], ["marks"], read(PACK, "reader.md"), X(3) + h, 60, check="pack_reading", effort="medium"); A[-1]["id"] = "marker"
    code("colours", "Coloured script", "pack_reading", ["marks", "seen"], ["shows the marks"], ["reading"], X(4) + h, 60)
    code("finder", "Finds the steps", "steps_find", ["seen"], ["looks where the hands finish something"], ["ends"], X(1) + h, 260)
    one("signs_eyes", "Eyes on the earlier videos", ["numbers", "earlier"], ["find this person's own signs on your sheet"], ["signs"], SIGNS, X(0) + h, 480, kind="crew", rule="one subagent per given picture", effort="low")
    one("reader", "Reads the person", ["numbers", "signs"], ["turn earlier videos into rules, limits, a form and a look"], ["person"], PERSON, X(1) + h, 480, check="day_person", effort="high")
    one("planner", "Plans the steps and the cut", ["reading", "ends", "person"], ["choose the steps a viewer must copy, and the exact words and seconds that show them"], ["thread", "plan"], PLANNER, X(5) + h, 60, check="steps_plan", fixed=[("The card for the plan", PLAN)], effort="high")
    code("cuts", "Cuts", "raw_cut", ["seen", "plan"], ["cuts the film upright and gives its words new seconds"], ["cut"], X(6) + h, 60)
    one("editor", "Steps, numbers, captions", ["thread", "cut", "person"], ["let the steps stand under the picture and tick; everything else only where needed"], ["added"], EDITOR, X(7) + h, 60, check="day_part", fixed=[("The card for the steps", LAST), ("The card for things", THINGS), ("The card for moves", MOVES)], effort="medium")
    code("joiner", "Puts the edit together", "day_edit", ["cut", "person", "added"], ["makes one edit in the person's look"], ["edit"], X(8) + h, 60)
    code("stills", "Draws the stills", "raw_look", ["cut", "edit"], ["draws every step, number and wait"], ["looked"], X(9) + h, 60)
    one("judge", "Eyes on the edit", ["looked", "person", "thread", "edit"], ["look for what a viewer who wants to copy it would mind"], ["look_check"], JUDGE, X(10) + h, 60, kind="crew", rule="one subagent per given picture", finds="send_back", back=["editor"], effort="medium")
    code("film", "Makes the film", "raw_film", ["cut", "edit", "look_check"], ["draws the finished short"], ["video", "places"], X(11) + h, 60)
    code("checker", "Checks the film", "raw_check", ["places"], ["faces free, words whole, captions readable"], ["checked"], X(12) + h, 200)
    code("besides", "Lays it beside the original", "day_compare", ["places"], ["original above, short below; counts the moves"], ["beside"], X(12) + h, 60)
    one("last", "Final judge", ["beside", "person", "checked"], ["hold the short against the person's rules, and against somebody who wants to make the thing"], ["verdict"], FINAL, X(13) + h, 60, kind="crew", rule="one subagent per given picture", finds="tell_me", effort="medium")
    return {"resources": R, "agents": A}
if __name__ == "__main__": d = flow(); print(len(d["agents"]), "agents and tools,", len(d["resources"]), "resources")
