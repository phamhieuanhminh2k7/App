# Two workflows for footage in which hardly anybody speaks, as data for the builder of the app (engine/flow_skill.py): "Just watch" (kind 6) and "Do as my body does" (kind 5).
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def read(*p):
    with open(os.path.join(HERE, "..", *p), encoding="utf-8") as f: return f.read()
AWAY = "\n\nThe owner is away and nobody answers: never ask him a question, decide it yourself."
S = read("tool", "eyes.py"); G = {}; exec(S[S.index("WORDS = {"):S.index("def look(")], G)
FORM = lambda kind: G["ASK"].replace("{words}", G["WORDS"][kind]).replace("{subject}", "the one named in \"Who or what it is about\"") + "\nOnly the stills on YOUR sheet, with the numbers that stand on it."
CARD = """All seconds are seconds of the RAW film, as they stand above the stills. You answer with ONE JSON object and nothing else:
{"long": [30, 45], "cuts": [{"at": [58.6, 67.4], "why": "going", "join": "cut"}], "lines": [{"at": NN, "to": NN, "say": "...", "place": "auto"}]}
- "join": how this piece comes in: "cut", "soft" (0.4 s) or "slow" (0.9 s melting). "closer": 1.0 to 1.35 for a small far subject (upright films only; the picture follows it).
- "title": {"at": NN, "to": NN, "say": ["Name", "small second row"]}
- "stamp": [{"at": NN, "to": NN, "say": ["time", "date"]}]   "tag": [{"at": NN, "to": NN, "say": "...", "small": "...", "sign": "pin" or "dot"}]
- "count": {"name": "...", "at": [NN, NN], "final": "Final count"}: goes up at each of these seconds; the final card takes the last 2.6 s, so nothing may be counted there.
- "sound": {"lift": 12} makes a quiet place louder (it stops before it would crack). "captions": true shows small words of what IS spoken.
Everything laid on the picture stands inside ONE cut, at least 1.6 s, longer for longer words. Leave out every key you do not need."""
CHOOSE = """You choose what stays of a film in which hardly anybody speaks. You read it as a list of stretches: seconds, what the subject does, how large it is, the camera, the sound. You choose by what is SEEN.
1. FEW and LONG: 3 to 5 pieces, together 32 to 42 seconds. A piece is one thing that happens, from its beginning to its end, 5 to 15 seconds.
2. An ORDER a stranger understands without words: going, there, resting. In the order of the film, unless there is a strong reason.
3. Take stretches in which the subject is large, or does something that changes: turns round, sits down, finds something, comes to the camera, lies down. Leave out "nothing", "unclear" and a camera that is "wild" with no subject.
4. Words already burnt into the picture belong to the person: a piece may hold one, but it must not be cut in half.
5. If the person has a game with a count, take the pieces in which it really goes up.
Answer with one JSON object and nothing else: {"cuts": [{"at": [from, to], "why": "going: ..."}]}"""
EDGES = """You see ONE sheet of stills, half a second to a second apart, of one planned piece of a short. The planned seconds stand in the text (your sheet is the piece with the same number as its place in the order). The sheet begins two seconds before the plan and ends two seconds after it.
Say, from what you see and with the seconds written above the stills:
IN: the second at which the piece should begin (something is just beginning; the subject is there; not blurred), and why
OUT: the second at which it should end (the thing is over; before the camera swings away or a burnt-in word is cut in half), and why
MOMENTS: up to 4 lines, second | what happens in that very moment | is its face turned to the camera, yes or no or cannot tell
WORDS: words burnt into the picture and from which to which second; or none
PLACE: where the subject is at IN and at OUT (upper, middle, lower part; how large)
Nothing else. What you cannot see, you do not say."""
EDITOR = """You make the edit of a short of 30 to 45 seconds from footage in which hardly anybody speaks. You read the chosen pieces, what the eyes saw on finer stills of each (use THEIR seconds for in and out), the list of the whole film, and the person: rules, written voice, limits, skin.
Order of thinking:
1. The pieces, long and unbroken. The place's own sound stays. The joins are the person's (hard cuts, or melting).
2. Then ask: how much does THIS person add? Their numbers say it. Often: a name at the start and two or three lines, or one stamp and nothing else.
3. A written line is spoken by nobody: you put words into a person's mouth. Copy the FORM of their own lines (length, capitals, whose thought it is), never one of their sentences. It says what the picture means to them, never what everybody sees. No line on a moment that is good by itself. A line that is only nice goes.
4. A count only for something the eyes really saw, at those seconds, by the person's own definition. If the eyes could not tell, it is not counted. No time, date, place or number that is not in the material.
5. Words stand where the subject is not ("place": "auto" finds it; if the check says there is no room, take another second).
6. A piece ends while the subject is still in the picture. If the short gets too short by that, make another piece longer or take a new one from the list; never let a piece run on into nothing.
The check tells you what cannot be done; change that and keep the rest."""
JUDGE = """You look at ONE sheet of stills from a person's short BEFORE it is filmed. You did not make it. Above each still: the second in the short, and what it is ("in" and "out" are the first and last picture of a piece). You read the edit and the person's rules.
Look as a stranger with the sound off: can I follow it; can I read it; does a word lie on a face? Then as this person: would they write this line? Is a count true? Is one rule broken (name it)?
Send back only what a viewer would mind, at most three faults, each with the second and the change to make. The small stills are blurred: that is no fault. If it works, give an empty list."""
FINAL = """You are the last pair of eyes on a short. The sheet shows one still a second. You read what lies where, the numbers, and the person's rules. You cannot hear it and never see it move. Nothing is changed any more.
1. Each rule of the person: kept, broken (which second), cannot be seen. One line each.
2. The words nobody said: list them; which would this person really write, which not?
3. Is the order clear without words? The weakest second.
4. A mark from 1 to 10 for the short, and one for how much of the person is left. Do not be kind."""
B_CHOOSE = """You choose what stays of a film in which somebody shows a move with the body. You read it as stretches (position = the exercise itself; ready = the starting place; tool; apart = talks or rests), and what is spoken.
1. ONE move. Take its best showing from its beginning to its end, UNBROKEN: from the starting place, through the position, until it is left again. 12 to 28 seconds. Nothing is cut inside a move, nothing is faster or slower.
2. Then the easier way to the same thing, if the film has it (on blocks, with a strap, with bent arms): also whole.
3. If the person says honestly what they cannot do yet, that may be the end.
Together 32 to 42 seconds, 2 or 3 pieces. A piece begins and ends where the person pauses in speaking.
Answer with one JSON object and nothing else: {"cuts": [{"at": [from, to], "why": "..."}]}"""
B_EDGES = EDGES.replace("MOMENTS: up to 4 lines, second | what happens in that very moment | is its face turned to the camera, yes or no or cannot tell", "MOMENTS: up to 5 lines, second | the move begins, the feet leave the floor, the hold starts, the hold ends, the move ends (only those you see)\nJOINTS: for 4 stills of the move, spread over it: second | wrist of the hand nearer to the camera x y | shoulder of the same arm x y (in hundredths of the still, read off the scale of tenths at its edges, like 52 84)")
B_EDITOR = """You make the edit of a short of 30 to 45 seconds in which a body shows a move. You read the chosen pieces, what the eyes saw on finer stills (use THEIR seconds), what is spoken, and the person: rules, voice, limits, skin.
1. The WHOLE wide picture stays ("frame": "whole"): a crop loses hands and feet. Nothing is cut inside a move.
2. The move gets its name as the title in the first seconds: "title": {"at", "to", "say": ["name", "second name"]}, the name the person uses.
3. If hard and easy way are both there, they may stand one above the other: "frame": "two", each cut with "say": "from the floor" and "below": {"at": [from, to], "say": "on blocks"}, begun so that both bodies do the same at the same time. A piece alone: "frame": "whole" inside that cut.
4. "timer": [{"at": [from, to]}]: a thin ring, only while the position is really held (3 s or more). "trace": [{"at": [from, to], "points": {"wrist": [[second, 0.52, 0.84], ...], "shoulder": [[second, 0.49, 0.47], ...]}}]: a fine upright line over the wrist and a mark on the shoulder; only if the move is about the shoulder passing the wrist, and with at least 3 seconds named by the eyes for each. If their rules forbid lines on the body, you leave it out.
5. "captions": true when somebody teaches in words. "fix": {"heard": "right"} for single words the machine got wrong.
No line of yours judges a body. The check tells you what cannot be done."""
def flow(kind="watch"):
    body = kind == "body"; R, A = [], []; X = lambda n: n * 520; h = 260
    def res(id, name, k, about, x, y, type="made"): R.append({"id": id, "name": name, "type": type, "kind": k, "gate": False, "about": about, "x": x, "y": y})
    def one(id, name, reads, works, gives, text, x, y, model="sonnet", kind="one", check=None, fixed=(), rule=None, **k): A.append({"id": id, "name": name, "kind": kind, "model": model, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None, **({"check": check} if check else {})}], "instructions": text + AWAY, "x": x, "y": y, "breaks": "retry_once", "fixed": [{"name": n, "text": t} for n, t in fixed], **({"crew": {"rule": rule, "size": "", "jobs": []}} if rule else {}), **k})
    def code(id, name, tool, reads, works, gives, x, y): A.append({"id": id, "name": name, "kind": "tool", "tool": tool, "model": None, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None}], "x": x, "y": y, "breaks": "retry_once"})
    each = "one subagent per given picture"
    res("raw", "Your raw film", "video", "one film, hardly any words", X(0), 60, "variable"); res("about", "Who or what it is about", "text", "one line: the subject, how it looks", X(0), 240, "variable"); res("person", "The person", "text", "rules, written voice, limits, skin; from their earlier videos", X(3), 420, "variable")
    res("stills", "Stills where something changes", "list", "numbered sheets", X(1), 60); res("lines_seen", "What the stills show", "list", "a line for each still", X(2), 60); res("stretches", "The film as stretches", "text", "seconds, what happens, how large, sound", X(3), 60); res("chosen", "The chosen pieces", "text", "few, long, in an order", X(4), 60)
    res("fine", "Finer stills of each piece", "list", "half a second apart", X(5), 60); res("edges", "Seconds in and out", "list", "and the moments in it", X(6), 60); res("edit", "The edit", "text", "pieces, joins, what stands on them", X(7), 60); res("looked", "Stills of the edit", "list", "before the film is made", X(8), 60); res("remarks", "Remarks on the stills", "list", "faults seen before the film", X(9), 60)
    res("video", "The short", "video", "finished", X(10), 60); res("places", "What lies where", "list", "with the words nobody said", X(10), 220); res("verdict", "Is it still this person?", "list", "the last judge", X(11), 60)
    code("see", "Looks at the film", "watch_see", ["raw"], ["measures movement, stillness and sound, picks the stills"], ["stills"], X(0) + h, 60)
    one("eyes", "Eyes", ["stills", "about"], ["name what each still on your sheet shows"], ["lines_seen"], FORM(kind), X(1) + h, 60, model="haiku", kind="crew", rule=each, effort="low")
    code("said", "Names the stretches", "watch_said", ["stills", "lines_seen"], ["turns named stills into stretches with seconds"], ["stretches"], X(2) + h, 60)
    one("chooser", "Chooser", ["stretches", "person", "about"], ["choose the few pieces that stay"], ["chosen"], B_CHOOSE if body else CHOOSE, X(3) + h, 60, check="watch_plan", effort="medium")
    code("closer", "Looks closer", "watch_close", ["stills", "chosen"], ["draws finer stills of each piece"], ["fine"], X(4) + h, 60)
    one("edge_eyes", "Eyes on the edges", ["fine", "about"], ["find the exact second in and out"], ["edges"], B_EDGES if body else EDGES, X(5) + h, 60, kind="crew", rule=each, effort="low")
    one("editor", "Editor", ["chosen", "edges", "stretches", "person"], ["decide the pieces, the joins and the little that stands on them"], ["edit"], B_EDITOR if body else EDITOR, X(6) + h, 60, check="watch_edit", fixed=[("The card of the edit", CARD)], effort="medium")
    code("drawer", "Draws the stills", "watch_look", ["stills", "person", "edit"], ["draws stills of the edit"], ["looked"], X(7) + h, 60)
    one("judge", "Eyes on the edit", ["looked", "edit", "person"], ["look for what a viewer or this person would mind"], ["remarks"], JUDGE, X(8) + h, 60, kind="crew", rule=each, finds="send_back", back=["editor"], effort="low")
    code("film", "Makes the film", "watch_film", ["stills", "person", "edit", "remarks"], ["makes the short"], ["video", "places"], X(9) + h, 60)
    one("last", "Last judge", ["places", "person"], ["hold the short against the person"], ["verdict"], FINAL, X(10) + h, 60, kind="crew", rule=each, finds="tell_me", effort="low")
    return {"resources": R, "agents": A}
if __name__ == "__main__":
    for k in ("watch", "body"): d = flow(k); print(k, len(d["agents"]), "agents and tools,", len(d["resources"]), "resources")
