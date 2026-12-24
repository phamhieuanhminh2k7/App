# The workflow "A day in pieces": a person's raw day and his earlier videos in, a short in his own way out. Data for the builder of the app (engine/flow_skill.py).
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.abspath(os.path.join(HERE, "..", "..")); KIT = os.path.join(RAW, "kit")
def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as f: return f.read()
AWAY = "\n\nThe owner is away and nobody answers: never ask him a question, decide it yourself."
C = read(KIT, "CARD.md"); PLAN = C[C.index("## plan.json"):C.index("## edit.json")]; MOVES = re.search(r"^\*\*Moves\*\*.*?(?=^\*\*Turns)", C, re.M | re.S)[0]
LAST = read(KIT, "lasting.py"); LAST = "\n".join(l.lstrip("# ") for l in LAST[:LAST.index("from core")].splitlines()); T = read(KIT, "card things.md"); THINGS = T[:T.index("**sum**")] + T[T.index("**list**"):T.index("**draw**")]
WINDOW = '\nFor this kind: `"frame": "window"` and `"window": 608` (the wide picture whole; for a person whose views count) or `810` (a little cut at the sides; the person larger). Under it stands a lower part that grows.\n'
EYES = """You see ONE sheet of numbered stills from one person's raw film of a day. Answer with one line for each still on your sheet and nothing else:
number | what is seen: who, doing what, the place; words that can be read (signs, times, dates burnt into the film)
Plain words, at most 25 a line. Only what is seen; if it is not clear, write "not clear"."""
SIGNS = """You see ONE sheet of stills from one of this person's EARLIER, finished videos; its name is above, its numbers stand in the text. Look for this person's own signs. Report only what is on the sheet, each with the second written on the still:
- the first seconds and the last seconds: how it opens, how it ends;
- every still with writing or a sign laid over the film: which letters (typewriter, plain, small capitals, hand), what ground, which corner, how long, what it says;
- where two pictures melt into each other, stand beside each other, or have a frame;
- how long one view is held; whether he is large or small in the picture;
- colours of his own signs.
Then one line: what is NOT there at all (captions, zooms, stickers, arrows). At most 14 lines, no praise."""
PERSON = """You turn what one person has already posted into RULES an editor can follow and a LOOK for his next short. You read the numbers of 5 to 8 of his earlier videos and what helpers saw on their stills. His new raw film is not your business.

First the rules, each on one line, beginning with its name: A1.. (always, 3 to 5), N1.. (never, 3 to 5), P1.. (prefers, 3 to 5). Each says what an editor DOES or leaves, and ends with the video and second that shows it, like: cfc32bf3 @ 1-6. "Never" says in how many videos it is missing. No bare adjectives ("authentic"). What is only a guess is marked (guess). What he adds himself when the picture lacks something is the most useful rule of all.
Then four numbers, measured and then the limit for a short of 50 seconds: events a minute (changes of place, tags, stamps), longest stretch without an event, words a minute, share of time without a word.
Then one line OURS: what a phone short needs and he never does (an upright picture, small captions, a lower part), and how it is kept small. The lower part and the small captions stand there together all through the film; that is decided, no rule of yours may forbid it: say only how THIS person would write them.
Last the look, one JSON block, a change of the nearest of four looks: raw (torn paper, marker, trembling), clean (dark exact cards), playful (stickers, bouncing), calm (long fades, quiet). Change only what a rule asks for:
```json
{"base": "calm", "change": {"colours": {"accent": "#D9C88A", "good": "#4C653D", "bad": "#A8433F", "season 1": "#485D84", "season 2": "#4C653D", "paper": "#FFFFFF", "edge": "#0B0C0C"}, "type": {"font": "clean", "stamp": "courbd.ttf"}, "surface": {"window": "line"}, "captions": {"font": "clean thin", "size": 50, "ground": "none", "stress": "none"}, "turns": {"take": "slow fade", "every": 5}, "limits": {"moves_a_minute": [2, 8], "still_at_most": 12}}}
```
(That is an example; the values must come from HIS videos.) "season 1" and "season 2" are the colours of sea and land on a map. Letters: clean, clean thin, serif, hand, marker, narrow, ink, courbd.ttf (typewriter). "surface.window": "line" = a thin white line under the picture. Joins: soft, slow fade, breath, cut, scribble, rip, tape jump."""
THREAD = """You plan a short of 45 to 60 seconds from one person's raw day. You read what was said and seen, second by second, and his rules. You choose ONE thread: a question the day itself asks early and answers late, best in his own words ("I do not know yet where I'm sleeping tonight"). Everything that does not move this question goes, however nice.
Write:
QUESTION: at most 24 letters, as a small tag (Where do I sleep tonight?)
BEATS: 6 to 11 rows, in the order of the film: number | raw seconds from - to | first and last words said there (or: no word) | what the beat does for the question | what the picture does NOT show (or: nothing missing)
STEPS: 3 to 5 rows, what grows under the picture: words or beat it comes on | at most 22 letters | time only if he says it or it is burnt in | tick, cross or none | which place, with longitude and latitude if you are sure of them, else "place not sure"
LOWER PART: strip (stills of what is over), route (a real map; only when he really travels between places and you are sure where they are) or list (what he tries and what came of it), and why.
Rules: the length of all beats together is 45 to 60 seconds, counted from the raw seconds: add them up. One beat of 4 seconds or more without a word. His trouble stays in. A beat begins and ends where he pauses: use the pauses written in the text. Leave out other people's names, deaths, and anything he might not want a stranger to see. Nothing is invented: a time, a number, a place is said or seen. A cross only for what he says did not work."""
CUTTER = """You write the plan of the cut for a person's short, as one JSON object and nothing else. The beats are decided in the thread; you find their exact words. Copy "from" and "to" word for word from the sentences, 3 to 5 words each, with "near": the raw second, because he says things twice. End each piece at a pause that is written in the text, never in the middle of a run of words: the log of the check names such places. Stretches without words: "at": [from, to]. If the check says the film is longer than 60 seconds, take a beat out; do not cut sentences in half.
In loud places (sea, wind, a car) not every join can be silent; then end after a whole sentence."""
LOWER = """You make the lower part of a person's short: the one thing that stands under the picture for the whole film and grows. You read the thread (its question and steps), the words of the cut film with their NEW seconds, and his rules. Answer with one JSON object {"lasting": {...}} and nothing else.
- "title": the question. It comes in the first second ("title at": 0.3).
- "on": words that are said in the CUT film, copied from its list; two to four words. Use "near" with the new second when they are said twice.
- strip: a still comes when its scene is OVER (on the first words of the next one) and "shot" names a word or second inside its own scene. In the film's last scene nothing new comes except the answer.
- route: "place" for each step, "via" for bends of the road or coast; first step "at": 0.3 with "shot": false when the way begins before the film. A way that goes up or down a map more than across it: "turned": 90.
- It ALWAYS has 3 to 5 steps, also after a remark: a remark changes words, moments or marks, never the growing.
- The answer of the day gets the tick, on the word that gives it. "?" for what stays open.
- The words of the lower part are his own or plainer, never a joke of yours, never a repeat of the caption of that second."""
THINGS_ = """You decide what is laid INTO the picture of a person's short beside its lower part, and which moves the camera makes. For this kind of person the answer is often: one or two things, or none. You read the words of the cut film with their new seconds, the thread (its column "what the picture does NOT show"), what grows below already, and his rules. For each sentence ask: what does it claim that nobody can see? Only that gets a thing. What the picture shows, or the lower part tells, gets nothing. While he is silent nothing lies on the view. Stay under his limit of events a minute; joins between places and every step below count for the viewer too.
Answer with one JSON object and nothing else: {"moves": [...], "things": [...]}; both may be empty: []. "from", "to", "on" are copied from the words of the cut film. "where" is only a wish. No number, name or place that is not said or seen."""
CAPTIONS = """You look after the captions of a person's short. They are small and quiet. You read the words of the cut film as a machine heard them, and his rules. Correct only what was heard wrongly, looking at the sense and at the names seen in the film. Answer with one JSON object and nothing else:
{"captions": {"place": 0.355, "fix": {"heard": "right"}}}
"place" is the height of their middle from 0 to 1: 0.355 under a window of 608, 0.456 under a window of 810 (the plan says which; the cut's log too). "fix": one single word -> one word or an empty text; leave it {} when nothing is wrong. A person whose rules forbid captions altogether still gets them, small: a phone is often watched without sound."""
EYES2 = """You look at ONE sheet of stills from a person's short BEFORE it is filmed. You did not make it. You read his rules and the edit. Look as a stranger with the sound off: do I understand what the lower part counts; can I read everything; does something cover a face, a caption, another thing; is a still under the picture the wrong scene; is a tick or cross untrue?
Then as somebody who knows this person: which still breaks one of his rules? Name the rule (N2). That there are captions AND a lower part that grows by 3 to 5 steps is decided and no fault: never ask to take steps away, only to change words, moments, marks.
Send back only what a viewer would notice, at most three faults: "agent" who made it (the lower part, the laid-in things, or the captions), "item" the second written over the still, "fix" what to change. Stills cannot show movement: what is half there is just arriving. If it works, give an empty list."""
FINAL = """You are the last pair of eyes on a person's short. The sheet shows a still every two seconds: ABOVE the original film, BELOW the short made of it. You read his rules and limits, the numbers of the short, and what code found. You cannot hear it and never see it move. Nothing is changed any more: you tell the owner what it is.
1. Go through his rules one by one: kept, broken (which second), or cannot be seen on stills. One line each.
2. His limits against the numbers.
3. Does it still feel like THIS person, or did the edit take him over? One honest paragraph: what would he recognise as his, what would he take out?
4. What the edit added that the original lacks, and whether it was worth it. The weakest moment, with its second.
5. A mark from 1 to 10 for the short, and one for how much of him is left. Do not be kind."""
def flow():
    R, A = [], []
    def res(id, name, kind, about, x, y, type="made"): R.append({"id": id, "name": name, "type": type, "kind": kind, "gate": False, "about": about, "x": x, "y": y})
    def one(id, name, reads, works, gives, text, x, y, kind="one", check=None, fixed=(), rule=None, **k): A.append({"id": id, "name": name, "kind": kind, "model": "sonnet", "reads": reads, "steps": [{"works": works, "gives": gives, "after": None, **({"check": check} if check else {})}], "instructions": text + AWAY, "x": x, "y": y, "breaks": "retry_once", "fixed": [{"name": n, "text": t} for n, t in fixed], **({"crew": {"rule": rule, "size": "", "jobs": []}} if rule else {}), **k})
    def code(id, name, tool, reads, works, gives, x, y): A.append({"id": id, "name": name, "kind": "tool", "tool": tool, "model": None, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None}], "x": x, "y": y, "breaks": "retry_once"})
    S = 520; X = lambda n: n * S
    res("raw", "Your clips", "video", "the raw film of the day, or its clips", X(0), 60, "variable"); res("numbers", "Your earlier videos in numbers", "text", "words, cuts, silences of 5 to 8 earlier videos", X(0), 420, "variable"); res("earlier", "Your earlier videos in stills", "list", "a sheet of stills for each", X(0), 560, "variable")
    res("seen", "What is in the clips", "list", "words, silences, face, camera by second, and sheets of stills", X(1), 60); res("stills_said", "What the stills show", "list", "a line for each still", X(2), 60); res("all_seen", "Everything seen and said", "text", "the clips as a text, second by second", X(3), 60)
    res("signs", "This person's own signs", "list", "what helpers saw on the earlier videos", X(1), 480); res("person", "The person's rules and look", "text", "always, never, prefers; limits; the look", X(2), 480)
    res("thread", "The thread of the day", "text", "one question, its beats, what grows", X(4), 60); res("plan", "Plan of the cut", "text", "which words stay", X(5), 60); res("cut", "The cut film", "list", "upright; its words with new seconds", X(6), 60)
    res("lower", "The lower part", "text", "what grows under the picture", X(7), 60); res("laid", "Laid-in things and moves", "text", "only what the picture lacks", X(8), 200); res("caps", "The captions", "text", "small; heard words corrected", X(7), 340)
    res("edit", "The whole edit", "text", "all three in the person's look", X(9), 60); res("looked", "Stills of the edit", "list", "every move, thing and turn", X(10), 60); res("look_check", "Remarks on the stills", "list", "faults seen before the film is made", X(11), 60)
    res("video", "The short", "video", "finished", X(12), 60); res("places", "Log of places", "list", "what lies where", X(12), 200); res("checked", "The check by numbers", "list", "faults by code", X(13), 200); res("beside", "Original above, short below", "list", "a still every two seconds, and the numbers", X(13), 60); res("verdict", "Is it still this person?", "list", "the final judge", X(14), 60)
    h = 260
    code("see", "Watches the clips", "raw_see", ["raw"], ["hears every word, measures silences, face and camera"], ["seen"], X(0) + h, 60)
    one("eyes", "Eyes on the clips", ["seen"], ["say what each still on your sheet shows"], ["stills_said"], EYES, X(1) + h, 60, kind="crew", rule="one subagent per given picture", effort="low")
    code("said", "Puts words and pictures together", "raw_said", ["seen", "stills_said"], ["writes what was seen beside what was said"], ["all_seen"], X(2) + h, 60)
    one("signs_eyes", "Eyes on the earlier videos", ["numbers", "earlier"], ["find this person's own signs on your sheet"], ["signs"], SIGNS, X(0) + h, 480, kind="crew", rule="one subagent per given picture", effort="low")
    one("reader", "Reads the person", ["numbers", "signs"], ["turn earlier videos into rules, limits and a look"], ["person"], PERSON, X(1) + h, 480, check="day_person", effort="high")
    one("planner", "Plans the thread", ["all_seen", "person"], ["choose one question and the beats that answer it"], ["thread"], THREAD, X(3) + h, 60, effort="high")
    one("cutter", "Cutter", ["all_seen", "thread"], ["find the exact words of each beat"], ["plan"], CUTTER, X(4) + h, 60, check="raw_plan", fixed=[("The card for the plan", PLAN + WINDOW)], effort="medium")
    code("cuts", "Cuts", "raw_cut", ["seen", "plan"], ["cuts the film upright and gives its words new seconds"], ["cut"], X(5) + h, 60)
    one("lower_maker", "Lower part", ["thread", "cut", "person"], ["let one thing grow under the picture"], ["lower"], LOWER, X(6) + h, 60, check="day_part", fixed=[("The card for the lower part", LAST)], effort="medium")
    one("layer", "Laid-in things", ["thread", "cut", "person", "lower"], ["show what is said and cannot be seen"], ["laid"], THINGS_, X(7) + h, 200, check="day_part", fixed=[("The card for things", THINGS), ("The card for moves", MOVES)], effort="medium")
    one("captioner", "Captions", ["cut", "plan", "person"], ["correct what was heard wrongly"], ["caps"], CAPTIONS, X(6) + h, 340, check="day_part", effort="low")
    code("joiner", "Puts the edit together", "day_edit", ["cut", "person", "lower", "laid", "caps"], ["makes one edit in the person's look"], ["edit"], X(8) + h, 60)
    code("stills", "Draws the stills", "raw_look", ["cut", "edit"], ["draws every move, thing and turn"], ["looked"], X(9) + h, 60)
    one("judge", "Eyes on the edit", ["looked", "person", "edit"], ["look for what a viewer or this person would mind"], ["look_check"], EYES2, X(10) + h, 60, kind="crew", rule="one subagent per given picture", finds="send_back", back=["lower_maker", "layer", "captioner"], effort="medium")
    code("film", "Makes the film", "raw_film", ["cut", "edit", "look_check"], ["draws the finished short"], ["video", "places"], X(11) + h, 60)
    code("checker", "Checks the film", "raw_check", ["places"], ["faces free, words whole, captions readable"], ["checked"], X(12) + h, 200)
    code("besides", "Lays it beside the original", "day_compare", ["places"], ["original above, short below; counts the moves"], ["beside"], X(12) + h, 60)
    one("last", "Final judge", ["beside", "person", "checked"], ["hold the short against the person's rules"], ["verdict"], FINAL, X(13) + h, 60, kind="crew", rule="one subagent per given picture", finds="tell_me", effort="medium")
    return {"resources": R, "agents": A}
if __name__ == "__main__": d = flow(); print(len(d["agents"]), "agents and tools,", len(d["resources"]), "resources")
