# The workflow "Find the fault": raw footage of somebody finding a fault, and their earlier videos, in; a short that keeps the suspense out. Data for the builder of the app (engine/flow_skill.py).
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); FAULT = os.path.join(HERE, ".."); RAW = os.path.join(FAULT, ".."); KIT = os.path.join(RAW, "kit")
def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as f: return f.read()
AWAY = "\n\nThe owner is away and nobody answers: never ask a question, decide it yourself."
C = read(KIT, "CARD.md"); PLAN = C[C.index("## plan.json"):C.index("## edit.json")]; T = read(KIT, "card things.md"); LABEL = re.search(r"^\*\*label\*\*.*?(?=^\*\*box)", T, re.M | re.S)[0]; DRAW = re.search(r"^\*\*draw\*\*.*?(?=^\*\*sticker)", T, re.M | re.S)[0]
OWN = read(FAULT, "tool", "film.py"); OWN = "\n".join(l.lstrip("#") for l in OWN[OWN.index("# New rows"):OWN.index("# New looks")].splitlines())
FRAME = """
For this kind:
- `"pace": "breaths"`: their pauses belong to them.
- `"frame": "auto"`. Where the middle of the frame stands in a wide film is found out after you.
- A wait for the machine is kept with `{"at": [from, to]}`: ONE piece that begins at least 3.5 seconds before the answer and goes on over the first words of the answer. Never speed over it. (A stretch given with "at" stays whole, silence and all; of a stretch given with words the pauses over a second are shortened.)
"""
EYES = """You see ONE sheet of numbered stills from one person's raw film: they look for a fault in a machine. Answer one line for each still and nothing else:
number | what is seen: which thing, what the hand does, where in the picture the important small thing is (left, middle, right; high, low), which light or display is on or off; words that can be read
Plain words, at most 25 a line. Only what is seen; what is not clear is "not clear"."""
SIGNS = """You see ONE sheet of stills from one of this person's EARLIER, finished videos; its name is above, its numbers stand in the text. Look for this person's own signs. Report only what is on the sheet, each with the second written on the still:
- the first and the last seconds: what is seen first, how it ends;
- every still with letters: laid over the film by the person, or standing on their own things (labels, cards, a typewriter): which letters, which colours, on what ground, what they say;
- what they do when something is too small: go closer, hold it up, a second picture;
- how long one view is held; colours that come back; whether a face is seen.
Then one line: what is NOT there at all (captions, zooms, arrows, stickers, boxes). At most 14 lines, no praise."""
PERSON = """You turn what one person has already posted into RULES an editor can follow and a LOOK for their next short. You read the numbers of 5 to 8 earlier videos and what helpers saw on their stills. The new raw film is not your business.
First the rules, each on one line, beginning with its name: A1.. (always, 3 to 5), N1.. (never, 3 to 5), P1.. (prefers, 2 to 4). Each says what an editor DOES or leaves, and ends with the video and second that shows it, like: d9d6a1c1 @ 53. "Never" says in how many videos it is missing. No bare adjectives ("authentic"). A guess is marked (guess). How they themselves show something small, and with which letters they write, are the two most useful rules.
Then three numbers, measured and then the limit for a short of 55 seconds: things added a minute, longest stretch without any event, cuts a minute. Somebody who adds nothing gets a limit of 0 to 5 a minute.
Last the look, one JSON block: {"base": "raw", "change": {...}}. TWO kinds of hand are ready; take the nearer one and change only what THEIR videos ask for. Never take a colour of the topic, only colours seen in their own videos.
1. For somebody who adds no letters, but whose things carry labels, cards or typed paper: typed slips for the words, names pressed into tape, the workbench's mat under a wide picture:
```json
{"base": "raw", "change": {"colours": {"text": "#F4F2EA", "edge": "#0E1414", "paper": "#1F5A40", "ink": "#1B1B1B", "good": "#3E9A5F", "bad": "#D8372C", "card": "#E8E5DA", "slip": "#ECE9DF", "mat": "#0B3E48", "lens": "#F1EDE2"}, "type": {"font": "narrow", "loud": "narrow", "quiet": "narrow"}, "line": {"wobble": 2, "boil": 0, "rough": 0.5, "wide": 9, "passes": 1}, "motion": {"steps": 30, "in": "soft", "out": "soft", "in_frames": 8, "out_frames": 6, "turned": 2}, "surface": {"kind": "tape", "strip": "embossed", "window": "mat", "torn": 0, "grain": 0.02}, "camera": {"push": 1.12, "shake": 0}, "turns": {"jump": "cut", "take": "cut", "insert": "cut", "leave": "cut", "speed": "cut", "every": 99}, "captions": {"font": "courbd.ttf", "size": 50, "words": 6, "lines": 1, "stress": "none", "ground": "typed", "edge": 0, "arrive": "word", "unspoken": "none", "max_chars": 27}, "limits": {"moves_a_minute": [0, 5], "still_at_most": 20}}}
```
("paper" is the colour of the label tape, "mat" of the ground under the picture, "slip" of the captions' paper.)
2. For somebody who writes bold bare letters over the film: letters with a glow, no box:
```json
{"base": "raw", "change": {"pace": "natural", "colours": {"text": "#FFFFFF", "edge": "#24103F", "accent": "#6CFF9A", "paper": "#7A35D8", "ink": "#FFFFFF", "good": "#1FA34A", "bad": "#FF5470", "glow": "#7A35D8", "lens": "#FFFFFF"}, "type": {"font": "clean", "loud": "clean", "quiet": "clean"}, "line": {"wobble": 0, "boil": 0, "rough": 0, "wide": 9, "passes": 1}, "motion": {"steps": 30, "in": "snap", "out": "soft", "in_frames": 7, "out_frames": 4, "turned": 0}, "surface": {"kind": "none", "torn": 0, "grain": 0}, "camera": {"push": 1.12, "shake": 0}, "turns": {"jump": "cut", "take": "cut", "insert": "cut", "leave": "cut", "speed": "cut", "every": 99}, "captions": {"font": "clean", "size": 74, "words": 4, "lines": 2, "stress": "none", "ground": "glow", "edge": 0, "arrive": "word", "unspoken": "none", "max_chars": 18}, "limits": {"moves_a_minute": [2, 9], "still_at_most": 12}}}
```
("glow" is the colour round their letters.)"""
CUTTER = """You plan the cut of a short of 45 to 60 seconds from raw footage of somebody finding a fault. You read what was said and seen, the measured silences, and the person's rules.
The story of such a film has one question: what is wrong with it, and will it work? Keep that question open to the end.
1. FIRST PICTURE: the fault itself, in their own words ("I can't press this"), at most 8 seconds. No greeting, no "today".
2. THE WAY: what they tried or looked at, in the order it happened, each with its result. What failed stays in. If they tried several things, keep EVERY attempt with its answer; if they went one way (opened it, found it), keep: open, found, what it looks like, the new part.
3. THE WAIT before each answer is the suspense: from the silences marked WAIT keep the last 3.5 seconds or more, whole, in one piece with the first words of the answer.
4. THE ANSWER late, after 70 % of the film or later, then their own last dry line or lesson. Not a goodbye.
Out: silences marked WORK and DEAD, screws, soldering, tours of parts, other people's channels and names.
Copy "from" and "to" word for word from the sentences, 2 to 5 words each, with "near": the raw second. End a piece at a pause that is written in the text, never inside a run of words. 7 to 14 pieces. Add up the seconds: the check wants 45 to 60 and says what is wrong.
Write first, in at most 12 lines: QUESTION (their words), WHAT KIND (several attempts, or one way to the fault), then for each piece one line: what it does, and what it claims that the picture does NOT show. Then the plan as one JSON block."""
FINDER = """You see ONE sheet of stills from a cut film in which somebody looks for a fault in a machine. Above each still stands its second. The numbers beside it are places: across .1 to .9 of the width, down in steps of .05 of the height of the whole upright picture (1.00 is the bottom).
For each still answer one line and nothing else:
second | the ONE small thing that matters now: what the finger points at or presses, the broken part, the light or display that has to answer | at [left, top, right, bottom], read off the grid, with a little air round it | whole and sharp / partly covered by the hand / blurred / not in the picture
Be exact with the four numbers: look at which lines the thing lies between, then read the numbers. If nothing small matters in a still, write: second | nothing small."""
FRAMER = """You see ONE sheet from one person's raw WIDE film. Each row is one stretch that will be kept (its number stands at the left), with three stills: near its beginning, its middle, its end. The film will be cut to an upright picture that is only as wide as a third of this one (0.32). You say where the middle of that upright picture has to stand so that the thing this stretch is about is inside it all the time: the display, the part the finger points at, the thing held in the hand; not the arm, not the empty bench.
The lines and numbers .1 to .9 are places across the picture, 0 is the left edge, 1 the right.
Answer one line for each row on your sheet and nothing else:
number | middle, like 0.64 | the thing, in a few words
If it moves, take the place where it is when it matters most, usually the end of the stretch. Never under 0.16 or over 0.84."""
LAYER = """You decide what is laid into a short of somebody finding a fault. You cannot see it: helpers looked at a still every two seconds and wrote down where the small thing is ("at") and whether it is whole and sharp. You read the words of the cut film with their seconds, the plan (its lines "what the picture does not show") and the person's rules and limits.
Raw is the point. For every sentence ask: is it chat? (nothing) Is the thing seen well? (nothing) Is it there but too small to see? (a lens) Is it inside, or behind a hand, or never in the picture? (a small drawing, at most one in the film). Nothing else is ever needed.
- **lens**: 1 to 3 in a film, each 2.5 to 8 seconds, on the moment they point at the small thing. "at" and "seen" are taken from ONE line of the helpers, one that says whole and sharp; it is 0.15 to 0.45 wide (make a smaller one larger round its middle). Compare the line before and after: when three lines disagree about the place, the thing is moved: then take a time close to "seen". "say": only when it needs a name, in their words. Is it a display, light or readout: the piece must hold all of it.
- **tries**: only when they tried two or more things and each has an answer they give themselves. "t" is what was changed, at most 20 letters. A cross only when THEY say it did not work; a tick when it did. The first attempt comes when it begins, not at the start of the film. Then this one row runs through the whole film; the lenses must not lie on it.
- **push** ({"do": "push", "from": .., "to": .., "on": [x, y], "by": 1.12}): at most one, on the sentence that carries the film.
- Nothing in the first 2 seconds, nothing on a WAIT except a lens that shows where the answer will appear. Count: lenses, drawings and moves together stay under the person's limit a minute.
- "from", "to", "on" are copied from the words of the CUT film; where nobody speaks: "secs": [from, to].
Answer with one JSON object and nothing else: {"moves": [...], "things": [...]}; both may be empty."""
CAPTIONS = """You look after the captions of a short. You read the words of the cut film as a machine heard them, and what was seen. Correct only what was heard wrongly: names of parts, the person's own name, a word that makes no sense here. Their odd words stay. Answer with one JSON object and nothing else:
{"captions": {"place": 0.74, "fix": {"heard": "right"}}}
"place" is the height of the captions' middle, 0 to 1: 0.74 when the things shown stand high or in the middle, 0.2 when they stand low. "fix": one single heard word -> one word, or "" to leave it out."""
JUDGE = """You look at ONE sheet of stills from a short BEFORE it is filmed. You did not make it. You read the person's rules and the edit.
Look as a stranger with the sound off: do I see what is wrong with the thing? Does each lens really show the small thing it is for, whole and sharp, or a hand, a blur, an empty place? Does something lie on a display, a light, the pointing finger, another thing? Is a cross or tick untrue? Is something told before it is found out?
Then as somebody who knows this person: which still breaks a rule? Name it (N2).
Send back only what a viewer would notice, at most three faults: "agent" who made it (the laid-in things, or the captions), "item" the second written over the still, "fix" what to change, with numbers where a lens is wrong. Stills cannot show movement: what is half there is just arriving. If it works, give an empty list."""
FINAL = """You are the last pair of eyes on a person's short. The sheet shows a still every two seconds: ABOVE the original film, BELOW the short made of it. You read their rules and limits, the numbers of the short and what code found. You cannot hear it and never see it move. Nothing is changed any more: you tell the owner what it is.
1. The rules one by one: kept, broken (second), or cannot be seen on stills. One line each.
2. Suspense: is the fault clear at the start, does the answer come late, are the waits whole?
3. Does it still feel like THIS person, or did the edit take over? What would they take out?
4. The weakest moment, with its second. 5. A mark from 1 to 10 for the short, and one for how much of them is left. Do not be kind."""
def flow():
    R, A = [], []
    def res(id, name, kind, about, x, y, type="made"): R.append({"id": id, "name": name, "type": type, "kind": kind, "gate": False, "about": about, "x": x, "y": y})
    def one(id, name, reads, works, gives, text, x, y, kind="one", check=None, fixed=(), rule=None, **k): A.append({"id": id, "name": name, "kind": kind, "model": k.pop("model", "sonnet"), "reads": reads, "steps": [{"works": works, "gives": gives, "after": None, **({"check": check} if check else {})}], "instructions": text + AWAY, "x": x, "y": y, "breaks": "retry_once", "fixed": [{"name": n, "text": t} for n, t in fixed], **({"crew": {"rule": rule, "size": "", "jobs": []}} if rule else {}), **k})
    def code(id, name, tool, reads, works, gives, x, y): A.append({"id": id, "name": name, "kind": "tool", "tool": tool, "model": None, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None}], "x": x, "y": y, "breaks": "retry_once"})
    S, h = 520, 260; X = lambda n: n * S
    res("raw", "Your clips", "video", "the raw film, or its clips", X(0), 60, "variable"); res("numbers", "Your earlier videos in numbers", "text", "words, cuts, silences of 5 to 8 earlier videos", X(0), 420, "variable"); res("earlier", "Your earlier videos in stills", "list", "a sheet of stills for each", X(0), 560, "variable")
    res("seen", "What is in the clips", "list", "words, silences, hands, camera by second, and sheets of stills", X(1), 60); res("stills_said", "What the stills show", "list", "a line for each still", X(2), 60); res("all_seen", "Everything seen and said", "text", "the clips as a text, second by second", X(3), 60); res("quiet", "The silences", "text", "which are waits, which are work", X(2), 240)
    res("signs", "This person's own signs", "list", "what helpers saw on the earlier videos", X(1), 480); res("person", "The person's rules and look", "text", "always, never, prefers; limits; the look", X(2), 480)
    res("plan", "Plan of the cut", "text", "the story and which words stay", X(4), 60); res("rows", "The kept stretches in stills", "list", "three stills each", X(4), 300); res("middles", "Where the thing stands", "list", "the middle of the upright picture for each stretch", X(5), 760); res("cut", "The cut film", "list", "upright; its words with new seconds", X(5), 60); res("grid", "The cut film in stills", "list", "a still every two seconds with a grid", X(6), 60)
    res("spots", "Where the small things are", "list", "a line for each still", X(6), 460); res("laid", "Laid-in things and moves", "text", "only what the picture lacks", X(7), 60); res("caps", "The captions", "text", "heard words corrected", X(6), 300); res("edit", "The whole edit", "text", "all in the person's look", X(8), 60)
    res("looked", "Stills of the edit", "list", "24 moments", X(9), 60); res("look_check", "Remarks on the stills", "list", "faults seen before the film is made", X(10), 60); res("video", "The short", "video", "finished", X(11), 60); res("places", "Log of places", "list", "what lies where", X(11), 200)
    res("checked", "The check by numbers", "list", "faults by code", X(12), 200); res("beside", "Original above, short below", "list", "a still every two seconds, and the numbers", X(12), 60); res("verdict", "Is it still this person?", "list", "the final judge", X(13), 60)
    code("see", "Watches the clips", "raw_see", ["raw"], ["hears every word, measures silences, hands and camera"], ["seen"], X(0) + h, 60)
    one("eyes", "Eyes on the clips", ["seen"], ["say what each still on your sheet shows"], ["stills_said"], EYES, X(1) + h, 60, kind="crew", rule="one subagent per given picture", effort="low")
    code("said", "Puts words and pictures together", "raw_said", ["seen", "stills_said"], ["writes what was seen beside what was said"], ["all_seen"], X(2) + h, 60)
    code("silences", "Measures the silences", "fault_quiet", ["seen"], ["finds the waits that are suspense"], ["quiet"], X(1) + h, 240)
    one("signs_eyes", "Eyes on the earlier videos", ["numbers", "earlier"], ["find this person's own signs on your sheet"], ["signs"], SIGNS, X(0) + h, 480, kind="crew", rule="one subagent per given picture", effort="low")
    one("reader", "Reads the person", ["numbers", "signs"], ["turn earlier videos into rules, limits and a look"], ["person"], PERSON, X(1) + h, 480, check="fault_person", effort="high")
    one("cutter", "Plans the cut", ["all_seen", "quiet", "person"], ["keep the question open and the waits whole"], ["plan"], CUTTER, X(3) + h, 60, check="fault_plan", fixed=[("The card for the plan", PLAN + FRAME)], effort="high")
    code("rowsheets", "Stills of the kept stretches", "fault_rows", ["seen", "plan"], ["shows each kept stretch"], ["rows"], X(3) + h, 300)
    one("framer", "Eyes for the frame", ["rows"], ["say where the thing stands in each stretch"], ["middles"], FRAMER, X(4) + h, 300, kind="crew", rule="one subagent per given picture", effort="medium")
    code("cuts", "Cuts", "fault_cut", ["seen", "plan", "middles"], ["cuts the film upright and gives its words new seconds"], ["cut"], X(4) + h, 60)
    code("grids", "Stills with a grid", "fault_grid", ["cut"], ["a still every two seconds, so that places can be read off"], ["grid"], X(5) + h, 60)
    one("finder", "Eyes for small things", ["grid"], ["say where the small thing is on each still of your sheet"], ["spots"], FINDER, X(5) + h, 460, kind="crew", rule="one subagent per given picture", effort="medium")
    one("layer", "Laid-in things", ["spots", "cut", "plan", "person"], ["enlarge what is too small, count what was tried"], ["laid"], LAYER, X(6) + h, 60, check="fault_part", fixed=[("The card for lens and tries", OWN), ("The card for a label", LABEL), ("The card for a drawing", DRAW)], effort="high")
    one("captioner", "Captions", ["cut", "all_seen", "person"], ["correct what was heard wrongly"], ["caps"], CAPTIONS, X(5) + h, 300, check="fault_part", effort="low")
    code("joiner", "Puts the edit together", "fault_edit", ["cut", "person", "laid", "caps"], ["makes one edit in the person's look"], ["edit"], X(7) + h, 60)
    code("stills", "Draws the stills", "fault_look", ["cut", "edit"], ["draws 24 moments of it"], ["looked"], X(8) + h, 60)
    one("judge", "Eyes on the edit", ["looked", "person", "edit"], ["look for what a viewer or this person would mind"], ["look_check"], JUDGE, X(9) + h, 60, kind="crew", rule="one subagent per given picture", finds="send_back", back=["layer", "captioner"], effort="medium")
    code("film", "Makes the film", "fault_film", ["cut", "edit", "look_check"], ["draws the finished short"], ["video", "places"], X(10) + h, 60)
    code("checker", "Checks the film", "raw_check", ["places"], ["words whole, captions readable, no dead stretch"], ["checked"], X(11) + h, 200)
    code("besides", "Lays it beside the original", "day_compare", ["places"], ["original above, short below; counts the moves"], ["beside"], X(11) + h, 60)
    one("last", "Final judge", ["beside", "person", "checked"], ["hold the short against the person's rules"], ["verdict"], FINAL, X(12) + h, 60, kind="crew", rule="one subagent per given picture", finds="tell_me", effort="medium")
    return {"resources": R, "agents": A}
if __name__ == "__main__": d = flow(); print(len(d["agents"]), "agents and tools,", len(d["resources"]), "resources")
