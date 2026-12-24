# The workflow "One person explains": raw talk and earlier videos in, a short out in which what the picture lacks is shown, where THIS person would show it. Data for the builder (engine/flow_skill.py).
import os
HERE = os.path.dirname(os.path.abspath(__file__)); PACK = os.path.abspath(os.path.join(HERE, "..", "..", "pack"))
def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as f: return f.read()
AWAY = "\n\nNobody answers questions here: decide it yourself."
SIGNS = """You see ONE sheet of stills from one of this person's EARLIER, finished videos; the second stands on each still. Say only what is on the sheet, each with its second:
- HOW IS SOMETHING SHOWN THAT IS NOT IN FRONT OF THE CAMERA? The most important line. Is the person away meanwhile (the thing is the whole picture); is the person cut out and standing in front of it; do both stand beside or above each other; or is nothing ever shown? How many seconds does it stay?
- how a picture changes to the next: hard, melting, flying in;
- letters and marks they put on it themselves: which letters, colours, which ground, where; or none at all;
- how it opens and how it ends;
- how large the person is in the picture; what colour lies round a picture that does not fill the frame.
Then one line: what is NOT there at all (captions, zooms, arrows, stickers). At most 12 lines, no praise."""
PERSON = """You turn what one person has already posted into RULES an editor can follow. You read numbers of their earlier videos and what helpers saw on the stills. The new raw film is not your business. You decide the most important thing of all: WHERE the subject goes when the picture lacks it. Choose it from what THEY do, never from what looks modern.

First the rules, one a line, each beginning with its name: A1.. (always, 3 to 5), N1.. (never, 3 to 5), P1.. (prefers, 2 to 4). Each says what an editor DOES or leaves and ends with the video and second that shows it, like: 6db42864 @ 4-9. No bare adjectives. A guess is marked (guess).
Then one JSON block:
```json
{"stage": "whole", "limits": {"shows_a_minute": 3, "shortest_show": 5}, "drawn like": "one or two sentences: what is shown in the short is always DRAWN by us, never a real photo, cover or page; say how a drawing must look to sit in THEIR videos (flat or moving, whole picture or scribble, which line, which letters, what ground)",
 "look": {"base": "calm", "change": {"colours": {"text": "#NNNNNN", "edge": "#NNNNNN", "accent": "#NNNNNN", "second": "#NNNNNN", "paper": "#NNNNNN", "ink": "#NNNNNN"}, "motion": {"in": "none", "out": "none", "in_frames": 1, "out_frames": 1}, "captions": {"size": 54, "words": 6, "ground": "none", "stress": "none"}, "limits": {"moves_a_minute": [1, 5], "still_at_most": 20}}}}
```
"stage": "whole" = the person's picture alone, and what is shown takes the whole picture for its time (they are away meanwhile) | "cut out" = the person cut out, standing in front of what is shown; only for somebody who does that | "split" = the person above, the subject below all the time; for somebody who shows two pictures together.
"shows_a_minute" and "shortest_show": measured in their videos, not wished.
Colours: write real ones, #RRGGBB, from THEIR signs. edge = the ground round and behind everything; text = captions on that ground (must be readable on it); paper = a sheet; ink = lines on that sheet; accent and second = their two colours.
"base": raw (torn, trembling), clean (exact), playful (bouncing), calm (quiet). "motion.in": none (hard, there at once), soft, sine, bounce. "captions.size" 48 to 80; "words" 3 to 8."""
CUTTER = read(PACK, "cutter.md") + """

FOR THIS KIND: aim at 45 to 60 seconds. Prefer the stretch with the clearest claim that can be SHOWN (marked PICTURE, or a sentence that says how something works or is made), its example and the person's verdict with their doubt. Nothing distressing is ever kept: no hurt child, no violence, death or illness, also when it is only the plot of a book; take another stretch, even a plainer one."""
DIRECTOR = """You decide what is SHOWN in one person's short and when. The person talks; whatever they cannot show is drawn by a colleague who reads only your words. You read the cut film (numbered sentences with seconds), the marks (what each sentence wants) and the person's rules with their limits.

For every sentence ask three things. 1: is the thing in the picture already, or in their hand? Then nothing. 2: is it opinion, joke, greeting, verdict? Then nothing: these stretches stay untouched, and they are what makes it theirs. 3: does it CLAIM something one would have to see: an amount split into parts, a comparison, how something is made or works, what lies hidden or outside the picture, a place, a source? Then it wants a picture. The marks are careful and miss many claims of the kind "how": look for them yourself.
Take the strongest, as many as the limits allow, never more. A show lasts from the first word of the thought to its last, so that it is over when the thought is over.

"seen" is the order for the drawing: what stands there at first; what changes, on WHICH word; what is there at the end. Everything you order is DRAWN: there are no photos, covers, scans or real pages, nobody will send any, and a drawing never pretends to be one (no made-up page of a real book, no portrait of a real person). What THIS person holds up themselves is better left bare. Draw the CLAIM, not the nouns: "just off camera" is not a camera; it is a calm room inside a frame, and then the frame moves back and one sees what lies beside it. Simple things a few lines can draw. Only numbers and names that are said.

Answer with one JSON object and nothing else:
{"shows": [{"from": "2: It's only about", "to": "2: 10 pages long", "seen": "A thick book lies there. On '16' it falls into 16 thin booklets in a row. On 'each' one is lifted out.", "why": "a number one cannot picture"}],
 "captions": {"fix": {"heard": "right"}}}
"from", "to": number of the sentence, colon, 2 to 4 words copied from it. "fix": a single word heard wrongly -> the right one; {} when none."""
ARTIST = """You draw what one person's short lacks. For every show in the director's list you write one JavaScript function that draws it, hung on the spoken words. You read the shows, the cut film (its numbered sentences and words) and the person's rules: "drawn like" says how things look when THIS person shows them. Never imitate a real page, cover, photo or person. Obey it in line, letters and movement: for somebody who shows still pages, a page that changes only where the sentence changes; for somebody who scribbles, fat lines and marks.

YOUR ROOM by the person's stage:
- whole: you have the whole picture. Lay a sheet of PAPER_ (about x 60 to 1020, y 110 to 1370) on the ground and draw on it, large; or fill the picture. y 1390 to 1510 belongs to the captions.
- cut out: x 40 to 1040, y 340 to 960. Below stands the person.
- split: x 40 to 1040, y 850 to 1410. Above is the person's picture, below the captions.

Answer with the code only, between ``` and ```. If somebody sends you a remark, give the WHOLE code again, changed only where the remark says."""
EYES = """You look at a sheet of stills from a short BEFORE it is made: a person's talk with drawings laid in. You did not make it. The text says what every show was meant to say. Look as a stranger with the sound off.
Per show: do I understand the claim from the drawing alone? Is the main thing large, or is most of the room empty? Is something cut off, lying over other things, unreadable, or covering the person's face? Is it true? Does it look like something THIS person would show (their rules)?
The captions are ours and stay, small, also for somebody who never has any: a phone is watched without sound; never ask to take them away. Everything shown is drawn on purpose; never ask for real photos.
Send back only what a viewer would notice, at most three faults, the worst first: "agent" the one who can repair it (Artist for the drawing, Director for a wrong moment or idea), "item" the show ("show 2"), "fix" what to change, exact: which thing, how large, where, on which word. The stills cannot show movement. If it works, give an empty list."""
FINAL = """You are the last pair of eyes on a person's short. On the sheet the original is ABOVE, the short BELOW, a still every two seconds. You read their rules and the numbers. You cannot hear it nor see it move. Nothing is changed any more: you tell the owner what it is.
1. Their rules one by one: kept, broken (second), or cannot be seen on stills.
2. Each show: would the sentence be poorer without it?
3. Does it still feel like THIS person, or did the edit take them over? What would they take out?
4. The weakest moment, with its second.
5. Two marks from 1 to 10: the short; how much of the person is left. Do not be kind."""
def flow():
    R, A = [], []; X = lambda n: n * 520; h = 260
    def res(id, name, kind, about, x, y=60, type="made"): R.append({"id": id, "name": name, "type": type, "kind": kind, "gate": False, "about": about, "x": x, "y": y})
    def one(id, name, model, reads, works, gives, text, x, y=60, check=None, rule=None, effort="medium", fixed=(), **k): A.append({"id": id, "name": name, "kind": "crew" if rule else "one", "model": model, "effort": effort, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None, **({"check": check} if check else {})}], "instructions": text + AWAY, "x": x, "y": y, "breaks": "retry_once", "fixed": [{"name": n, "text": t} for n, t in fixed], **({"crew": {"rule": rule, "size": "", "jobs": []}} if rule else {}), **k})
    def code(id, name, tool, reads, works, gives, x, y=60): A.append({"id": id, "name": name, "kind": "tool", "tool": tool, "model": None, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None}], "x": x, "y": y, "breaks": "retry_once"})
    PIC = "one subagent per given picture"
    res("raw", "Your footage", "video", "you, explaining one thing", X(0), type="variable"); res("numbers", "Your earlier videos in numbers", "text", "words, cuts, silences of earlier videos", X(0), 420, "variable"); res("earlier", "Your earlier videos in stills", "list", "a sheet of stills for each", X(0), 560, "variable")
    res("seen", "What is in the footage", "list", "words, silences, faces, stills", X(1)); res("stills_said", "What the stills show", "list", "a line for each still", X(2)); res("script", "The script in pieces", "text", "what is said, with what is seen", X(3)); res("marks", "The marks", "text", "talk, shown, picture, aside", X(4)); res("reading", "What each sentence wants", "list", "the script, coloured", X(5)); res("keep", "What stays", "text", "the stretches that are kept", X(6))
    res("signs", "This person's own signs", "list", "what helpers saw on the earlier videos", X(1), 480); res("person", "The person's rules", "text", "always, never, prefers; where the subject goes; limits; the look", X(2), 480); res("cut", "The cut film", "list", "its sentences and words with new seconds", X(7))
    res("shows", "What is shown", "text", "which moments get a picture, and which", X(8)); res("code", "The drawings", "text", "one small program for each show", X(9)); res("draft", "Stills of the short", "list", "the drawings in their place", X(10)); res("remarks", "Remarks", "list", "faults seen before the film is made", X(11))
    res("video", "The short", "video", "finished", X(12)); res("checked", "The check", "list", "faults by numbers", X(12), 200); res("beside", "Original above, short below", "list", "a still every two seconds, and the numbers", X(13)); res("verdict", "Is it still this person?", "list", "the final judge", X(14))
    code("see", "Seeing", "pack_see", ["raw"], ["hears every word, finds faces, takes stills"], ["seen"], X(0) + h)
    one("eyes", "Eyes on the footage", "haiku", ["seen"], ["say what each still shows"], ["stills_said"], read(PACK, "eyes.md"), X(1) + h, rule=PIC, effort="low")
    code("pieces", "Script", "pack_script", ["seen", "stills_said"], ["puts the talk into pieces"], ["script"], X(2) + h)
    one("reader", "Reading", "sonnet", ["script"], ["mark what each piece wants"], ["marks"], read(PACK, "reader.md"), X(3) + h, check="pack_reading")
    code("colours", "Coloured script", "pack_reading", ["marks", "seen"], ["shows the marks"], ["reading"], X(4) + h)
    one("cutter", "What stays", "sonnet", ["reading"], ["choose the stretches that stay"], ["keep"], CUTTER, X(5) + h, check="pack_plan")
    one("signs_eyes", "Eyes on the earlier videos", "sonnet", ["numbers", "earlier"], ["say how this person shows things"], ["signs"], SIGNS, X(0) + h, 480, rule=PIC, effort="low")
    one("person_reader", "Reads the person", "sonnet", ["numbers", "signs"], ["turn earlier videos into rules, a stage and limits"], ["person"], PERSON, X(1) + h, 480, check="explains_person", effort="high")
    code("cuts", "Cutter", "explains_cut", ["reading", "keep", "person"], ["cuts, and leaves the room the stage needs"], ["cut"], X(6) + h)
    one("director", "Director", "sonnet", ["cut", "reading", "person"], ["decide which moments get a picture, and which"], ["shows"], DIRECTOR, X(7) + h, check="explains_shows", effort="high")
    one("artist", "Artist", "sonnet", ["shows", "cut", "person"], ["draw every show, hung on the words"], ["code"], ARTIST, X(8) + h, check="explains_code", effort="medium", fixed=[("The card for drawing", read(HERE, "card for drawings.md"))])
    code("drafts", "Draws the stills", "explains_draft", ["shows", "code", "cut", "person"], ["draws every show in its place"], ["draft"], X(9) + h)
    one("judge", "Eyes on the drawings", "sonnet", ["draft", "shows", "person"], ["look for what a viewer or this person would mind"], ["remarks"], EYES, X(10) + h, rule=PIC, finds="send_back", back=["artist", "director"])
    code("film", "Makes the film", "explains_film", ["draft", "remarks"], ["makes the short and checks it"], ["video", "checked"], X(11) + h)
    code("side", "Beside the original", "explains_side", ["video"], ["original above, short below"], ["beside"], X(12) + h)
    one("last", "Final judge", "sonnet", ["beside", "person", "shows"], ["hold the short against the person"], ["verdict"], FINAL, X(13) + h, rule=PIC, finds="tell_me")
    return {"resources": R, "agents": A}
if __name__ == "__main__": d = flow(); print(len(d["agents"]), "agents and tools,", len(d["resources"]), "resources")
