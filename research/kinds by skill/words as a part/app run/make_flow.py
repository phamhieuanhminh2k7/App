# The workflow "Data story with words": the data story's own agents (read from its flow.json, never changed there) and the two parts plugged in behind its film.
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(os.path.dirname(HERE)); APP = os.path.abspath(os.path.join(K, "..", ".."))
def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as f: return f.read()
AWAY = "\n\nThe owner is away and nobody answers: never ask him a question, decide it yourself."
S = read(APP, ".claude", "skills", "words-on-screen", "SKILL.md"); CARD = S[S.index("## The score"):S.index("## What is proven")]; CARD = re.sub(r"^- (Facts: write|The picture reader|Words painted).*\n", "", CARD, flags=re.M)
ALLOCATOR = """You give out places in a finished short video. The main picture (charts that move) is made. The Words agent can take a few moments in which the narrator's own words, set large, ARE the picture. You decide which moments, nobody else does: what you do not give stays with the main picture. You do not see the film; code measured it at every breath of the voice: how long the picture stands still ("IT WAITS"), whether it has a calm box, how long the voice is silent afterwards.

Give the words 3 places, 4 at most, only where words carry the moment better than the main picture:
- a turn ("but", "not even close", "then it dropped"): a sentence that says something about the numbers and shows none;
- a line the chart cannot show: a question, a limit ("it doesn't say why"), who counted, a jump in time;
- a beat whose picture in the story file is itself only text ("kind": "words", or a "?" on an empty paper): there the main picture has nothing to show;
- the breath BEFORE the strongest picture, so that this picture hits harder;
- the ending, when the last picture is weaker than the last sentence.
Never take from the main picture: a sentence in which a number lands or a line is drawn (look into the story file: what has an "on" there is an event people must see); a sentence in which a chart or dots already stand with a "?" for the number of the next sentence (the chart asks better there); the first line (it is the cover); two places in a row.
A place is 0.9 to 5 seconds, 3 to 12 words, best a whole sentence or the piece up to a comma, best where the picture WAITS or a silence follows. At least 1.5 seconds of the main picture between two places. All inserts together: under a third of the film, better a fifth.
"how": "insert" (the words take the whole picture) is the usual one. "over" (the words lie on the main picture, in its calm box) only where the box is at least 500 x 300 AND the picture under it still says something useful at that moment; the video has subtitles already, so words over the picture that only repeat them make it busier: usually none.

Answer with one JSON object and nothing else:
{"places": [{"id": "w1", "line": 6, "from": "Take a", "to": "guess", "how": "insert", "why": "one sentence: what the main picture does not do there"}]}
"from" and "to" are the first and last words, copied from the list; "line" is the line's number."""
WORDS = """You are the Words agent. In a few places of a finished short video the narrator's own words are the picture: large, arriving on the moment they are heard, acting out what they say. Somebody else gave you the places; you never take more, and you change nothing outside them. For each place you get its seconds, its words with the second each is heard, what is said before and after, and the colours of the main picture there.

The words must look as if they belong to that video:
- "look": "font": "narrow" (the letters of this video's charts). Define your colours from the ones you are given: a ground, a text colour. This video has ONE strong colour (the brightest one) and it belongs to its main thing: use it only for that thing, never as decoration.
- An insert takes the picture for 1 to 5 seconds: 1 or 2 screens, rarely 3. It comes and goes by a cut that code makes. Its ground is dark after a light picture or light after a dark one, or the main picture's own ground when it should feel like a breath.
In every place:
- an insert shows every word of its place, once, in order, spelled as given. Words over the picture ("over") may leave words out, have no ground of their own, and stay in their box.
- one thing ACTS: the act shows the meaning of the stressed word (dropped: it falls; not: it is struck; jumped: it jumps; a question: it stands alone and still). No act only for decoration, one or two a place.
- never one small word alone in an empty picture: usually "poster": true, and the first line holds the first two or three words.
- a word has to stand at least 14 frames after it is heard: the last words of a place need this too, so nothing falls or fades before.
- numbers said in words may stand as figures: "nine=9".
"sounds": when a moment really wants a sound, name the word and what one would hear, in plain words. At most one a place, often none. You make no sound.
You cannot see the result; the card says what each thing does. Leave out "title", "times" and "code".

Answer with one JSON object and nothing else:
{"look": {"font": "narrow", "ground": "dark", "text": "light", "colours": {"dark": "#0A0A0C", "light": "#F5EEDD", "accent": "#..."}},
 "places": [{"id": "w1", "screens": [{"poster": true, "lines": ["Then it", "*dropped.*"], "acts": [{"do": "fall", "of": "dropped", "at": "dropped+16"}]}], "sounds": {"dropped": "a short dull fall"}}]}
When remarks come back, change what they name and leave the rest as it is."""
EYES = """You look at ONE place of a short video in which the narrator's words take over from the main picture, or lie on it. You did not make it. You see the main picture just before, the words at every new word, and the main picture just after; below stand the lines of the score and what code found. The row under each picture says what the voice has just said.
Ask as a stranger with the sound off: can I read it at once; does it belong to the same video; does the change from the main picture to the words and back make sense, or does something flash up or repeat; does the act show the meaning.
Send back to the Words agent only what a viewer would notice: words cut, covered, too small or unreadable; words lying on something of the main picture; one small word alone in an empty picture for half a second; the video's strong colour on a word it does not belong to; an act that hides the word or says the opposite. When the words are plainly worse than the main picture was there, say so in "feedback"; it is not a fault of the Words agent.
At most two faults. "item": the place (w1). "fix": what to write instead, in the words of the score. Single pictures cannot show movement: a word that is blurred or half there is just arriving. If it works, give an empty list."""
SOUND = """You are the Sound agent. You make no sound and you have none: you write down which sounds this video wants, so that the user can look for them among his own. You read what strikes and moves in the video by second, the words' own wishes, and the script with its silences.
A sound is wanted where something hits, falls, breaks or opens and the picture alone feels empty, and nowhere else: a sound on everything is a sound on nothing. In a video under a minute 3 to 7 sounds. Leave the most important silence of the voice empty, or give it the only strong sound. The usual ones are soft; one, at most two, are strong. A sound longer than a second does not lie under speech unless it is soft. At least 0.35 seconds between two.
Music: one piece, or two with a stop between them at the turn; say its character, its speed, whether it has a beat, where it stops. It lies far under the voice. None is a good answer too.
Say what one HEARS, so that somebody can find it by ear or by typing it into a search ("a heavy book falling shut, dry, no echo"), never a feeling alone ("epic").

Answer in rows, exactly this form, seconds of the film as numbers, and nothing else:
SOUNDS
- s1 | at 5.03 | a heavy book falling shut, dry | 0.4 s | strong | the word "close" lands
MUSIC
- m1 | 0.0 to 41.2 | slow plucked strings, no drums, about 80 beats a minute | under the voice | stops before the last sentence
(soft, middle or strong; the length in seconds; the last part: why)"""
FINAL = """You are the last pair of eyes on a finished short video. Its main picture is charts; in a few places the narrator's words take the whole picture. Nothing is changed any more: you tell the owner what it is. You see the film twice, one picture every two seconds: above without the words, below with them (yellow: a place of the words). You cannot hear it and never see it move.
Most pictures of a place show its words half arrived; its LAST picture shows them all: judge a place by that one.
Judge honestly, place by place: did the words carry that moment better than the main picture above, worse, or are they only busier? Then the whole: at most five plain sentences: what is best, what is weakest, a mark from 1 to 10 for the film without the words and one for the film with them, and what you could not judge. Faults a viewer would notice go into the list with their second. Do not be kind."""
def flow():
    d = json.loads(read(K, "data story", "app run", "flow.json")); d.pop("name"); R, A = d["resources"], d["agents"]; back = d.get("back")
    A[:] = [a for a in A if a["id"] != "last"]; R[:] = [r for r in R if r["id"] not in ("final_check",)]; film = next(r for r in R if r["id"] == "video"); film.update(name="The main film", about="the charts with the voice, whole without any words laid in"); X = 4160
    for a in A:
        if a["id"] == "writer": a["instructions"] = a["instructions"].replace("- Only the spoken words: no heading, no notes.", "- Two or three of the sentences carry no number at all: a turn, a question, a limit said plainly. Later the words of such sentences become the picture themselves.\n- Only the spoken words: no heading, no notes.")
    res = lambda id, name, kind, about, x, y, type="made", **k: {"id": id, "name": name, "type": type, "kind": kind, "gate": False, "about": about, "x": x, "y": y, **k}
    def one(id, name, reads, works, gives, text, x, y, kind="one", rule=None, check=None, fixed=(), **k): return {"id": id, "name": name, "kind": kind, "model": "sonnet", "reads": reads, "steps": [{"works": works, "gives": gives, "after": None, **({"check": check} if check else {})}], "instructions": text + AWAY, "x": x, "y": y, "breaks": "retry_once", "fixed": [{"name": n, "text": t} for n, t in fixed], **({"crew": {"rule": rule, "size": "", "jobs": []}} if rule else {}), **k}
    code = lambda id, name, tool, reads, works, gives, x, y: {"id": id, "name": name, "kind": "tool", "tool": tool, "model": None, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None}], "x": x, "y": y, "breaks": "retry_once"}
    R += [res("waits", "Where the main picture waits", "list", "for every breath of the voice: still, calm, silent", X, 60), res("places", "Places of the words", "text", "which words, insert or over, and why", X + 520, 60), res("place_notes", "What each place is like", "list", "its seconds, words and colours", X + 1040, 60),
          res("words", "The words' scenes", "text", "the screens of every place", X + 1560, 60), res("word_sheets", "The words in their places", "list", "a sheet for each place", X + 2080, 60), res("word_check", "Remarks on the words", "list", "faults seen in the places", X + 2600, 60),
          res("joined", "The film with the words", "video", "main film and words together", X + 3120, 60), res("taken", "Log of places", "list", "what the words took: nobody else puts anything there", X + 3120, 200), res("hits", "Hits", "list", "what strikes or moves in the words' places, by second", X + 3120, 340), res("compare", "Old above new", "list", "the film without and with the words", X + 3120, 480),
          res("sound_ask", "Sound request", "list", "the sounds and the music wanted, in plain words", X + 3640, 200), res("sounds", "Your sounds", "sound", "your own files, each named by its row (s1 ..., m1 ...)", X + 3640, 340, "variable", asked_by="sound_ask"), res("final", "Final video", "video", "with the sounds you gave", X + 4160, 200), res("last_words", "Final remarks", "list", "did the words make it better", X + 4160, 480)]
    A += [code("measure", "Measures the main film", "part_free", ["seconds", "video"], ["finds where the picture waits and where it is calm"], ["waits"], X - 260, 60),
          one("alloc", "Allocator", ["script", "story", "waits"], ["give the words their places"], ["places"], ALLOCATOR, X + 260, 60, check="part_places", effort="high"),
          code("ground", "Describes the places", "part_ground", ["waits", "places"], ["measures seconds, words and colours of each place"], ["place_notes"], X + 780, 60),
          one("wordsmith", "Words", ["place_notes"], ["make the words act in their places"], ["words"], WORDS, X + 1300, 60, check="part_words", fixed=[("The card for scores", CARD)], effort="high"),
          code("lay", "Draws the words", "part_look", ["place_notes", "words"], ["draws each place with the picture before and after"], ["word_sheets"], X + 1820, 60),
          one("wordeyes", "Eyes on the words", ["word_sheets"], ["look at your place"], ["word_check"], EYES, X + 2340, 60, kind="crew", rule="one subagent per given picture", finds="send_back", back=["wordsmith"], effort="medium"),
          code("joiner", "Joins the words", "part_join", ["place_notes", "words", "word_check"], ["lays the words into the main film", "writes the log and the hits"], ["joined", "taken", "hits", "compare"], X + 2860, 200),
          one("sound", "Sound", ["script", "seconds", "hits", "taken"], ["say which sounds and which music the film wants"], ["sound_ask"], SOUND, X + 3380, 200, check="part_request", effort="medium"),
          code("mixer", "Places your sounds", "part_sound", ["sound_ask", "sounds", "joined"], ["lays your files on their moments and levels them"], ["final"], X + 3900, 200),
          one("last", "Final judge", ["compare"], ["compare the film without and with the words"], ["last_words"], FINAL, X + 3640, 480, kind="crew", rule="one subagent per given picture", finds="tell_me", effort="medium")]
    d["resources"], d["agents"] = R, A; return d
if __name__ == "__main__": d = flow(); print(len(d["agents"]), "agents,", len(d["resources"]), "resources")
