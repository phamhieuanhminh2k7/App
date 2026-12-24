"""The parts as pieces of a workflow that can be joined to a base, and the forms code reads. A part names what it needs; the base's card says which of its things that is. No known joint = refused, never guessed."""
import copy, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(HERE)
AWAY = "\n\nNobody answers questions here: decide it yourself."
EYES = """You see ONE sheet of stills, one from the middle of each clip a person has filmed; its number stands above it. Answer with one line for each still and nothing else:
clip number | what is seen: who or what, doing what, where, how near | in one word what it could stand for (going, rest, trouble, home, start, tired ...)
At most 20 words a line. Only what is seen; if it is not clear, write "not clear"."""
PICK = """One person talks; while they talk, other clips they have filmed can fill the screen. You read the cut talk as numbered sentences with seconds, and what each clip shows with its length. You decide which words are covered by which clip.
- A clip lies on the words it BELONGS to: the thing, the place, the action, or the feeling of just these words. The word and the picture must meet: the clip begins on the first word of its thought. A clip that has nothing to do with the words is worse than none.
- The person's face stays on: the first words (who speaks?), a confession, a joke, the last sentence, unless a rule of this project says something else.
- A clip lasts as long as its thought, usually a part of a sentence (3 to 10 words). A long sentence can take two or three clips after each other.
- Between two stretches of clips the face is back for at least a whole short sentence.
- Each clip once. A clip that is too short for the words: fewer words.
- How much and how long: the rules of this project. Without one: a third of the video, 1.5 to 4 seconds each.
Answer with one JSON object and nothing else:
{"cutaways": [{"from": "3: first words", "to": "3: last words", "clip": 7, "start": 0, "why": "at most 8 words"}]}
"from" and "to": the number of the sentence, a colon, 2 to 4 words copied from it exactly. "to" may lie in a later sentence. "start": the second in the clip where it begins, usually 0."""
def res(id, name, type, kind, about, x, y): return {"id": id, "name": name, "type": type, "kind": kind, "gate": False, "about": about, "x": x, "y": y}
def tool(id, name, t, reads, works, gives, x, y): return {"id": id, "name": name, "kind": "tool", "tool": t, "model": None, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None}], "x": x, "y": y, "breaks": "retry_once"}
CUT = {"raw_pack": "cut"}                                                      # where a base of the raw line keeps its cut film (words with seconds)
def cutaways(f, base):
    if base not in CUT: return f"the clips need a cut film as the pack makes it; in '{base}' this joint is not known"
    c = CUT[base]; x = 3700
    f["resources"] += [res("clips", "Your other clips", "variable", "video", "short pieces you filmed: they are laid over your voice where they fit", 0, 620), res("clips_seen", "The clips at a glance", "made", "list", "a still of each, and its length", 520, 620), res("clips_said", "What the clips show", "made", "list", "a line for each clip", 1040, 620), res("cutplan", "Which clip on which words", "made", "text", "the plan of the cutaways", x + 200, 420)]
    f["agents"] += [tool("clips_look", "Looks at your clips", "ref_clips", ["clips"], ["takes a still of each clip"], ["clips_seen"], 260, 620),
        {"id": "clip_eyes", "name": "Eyes on your clips", "kind": "crew", "model": "haiku", "effort": "low", "reads": ["clips_seen"], "steps": [{"works": ["say what each clip shows"], "gives": ["clips_said"], "after": None}], "instructions": EYES + AWAY, "crew": {"rule": "one subagent per given picture", "size": "", "jobs": []}, "x": 780, "y": 620, "breaks": "retry_once"},
        {"id": "picker", "name": "Picks the clips", "kind": "one", "model": "sonnet", "effort": "medium", "reads": [c, "clips_seen", "clips_said"], "steps": [{"works": ["lay the clips on the words they belong to"], "gives": ["cutplan"], "after": None, "check": "ref_plan"}], "instructions": PICK + AWAY, "x": x, "y": 420, "breaks": "retry_once"}]
    s = next((a for a in f["agents"] if a.get("tool") == "ref_film"), None)
    if s: s["reads"] += ["clips_seen", "cutplan"]
    return None
def own_surface(f, base):
    if base not in CUT: return f"the surface needs a cut film as the pack makes it; in '{base}' this joint is not known"
    a = next(a for a in f["agents"] if a["id"] == "subtitles"); f["agents"].remove(a); more = ["clips_seen", "cutplan"] if any(r["id"] == "cutplan" for r in f["resources"]) else []
    f["resources"].append(res("surface", "Subtitles and signs", "variable", "text", "letters, colours, boxes, places: read from the video you showed; the same for every video", 3700, 700))
    f["agents"].append(tool("surface_film", "Makes the short", "ref_film", [CUT[base], "surface", *more], ["lays clips, subtitles and signs, makes the short, checks it"], ["video", "checked"], a["x"], a["y"])); return None
def from_words(ids, need):
    def join(f, base, sockets=None):
        P = json.load(open(os.path.join(D, "flows", "part words and sound.json"), encoding="utf-8")); s = sockets
        if not s: return f"'{base}' has no known places for it (film, seconds, script, a text of what the picture shows)"
        if need and not any(r["id"] == need for r in f["resources"]): return f"it needs '{need}', which another part gives"
        M = {"video": s["film"], "seconds": s["seconds"], "script": s["script"], "story": s["plan"]}
        if "measure" in ids:                                                   # the base's own last judge makes room: the part has one that compares without and with
            old = next((a for a in f["agents"] if a["id"] == s["last"]), None)
            if old and old.get("finds") != "send_back": f["agents"].remove(old); f["resources"][:] = [r for r in f["resources"] if r["id"] != s["last_gives"]]
            r = next(r for r in f["resources"] if r["id"] == s["film"]); r["name"] = "The main film"; r["kind"] = "video"
        A = [copy.deepcopy(a) for a in P["agents"] if a["id"] in ids]; G = {g for a in A for st in a["steps"] for g in st["gives"]}; R = [r for r in P["resources"] if r["id"] in G or (r["id"] == "sounds" and "mixer" in ids)]; have = {x["id"] for x in f["agents"]} | {r["id"] for r in f["resources"]}
        for a in A:
            a["reads"] = [M.get(x, x) for x in a["reads"]]
            if a["id"] in have: a["id"] = "w_" + a["id"]
        clash = [r["id"] for r in R if r["id"] in have]
        if clash: return "two things would have the same name: " + ", ".join(clash)
        dx = max([r["x"] for r in f["resources"]] or [0]) + 520 - min(r["x"] for r in R)
        for o in A + R: o["x"] += dx
        f["agents"] += A; f["resources"] += R; return None
    return join
JOIN = {"cutaways": cutaways, "own_surface": own_surface, "words_part": from_words(["measure", "alloc", "ground", "wordsmith", "lay", "wordeyes", "joiner", "last"], None), "sound_part": from_words(["sound", "mixer"], "hits")}
SURFACE = """resource "surface", a JSON object that code reads (pictures are 1080 x 1920; "at" = middle of the thing, 0 to 1 across and down):
{"captions": false OR {"font": "narrow | clean | clean thin | black | arial | round | serif | serif bold | hand | marker | impact", "size": 52, "case": "as said | upper | lower", "text": "#RRGGBB", "ground": "#RRGGBB" or null, "alpha": 1, "corner": 6, "edge": "#RRGGBB" or null, "words": 4, "at": [0.5, 0.12]},
 "signs": [{"say": "{topic}", "font": "clean", "size": 46, "text": "#FFFFFF", "ground": "#D93A3A", "corner": 10, "at": [0.5, 0.07], "from": 0, "to": null}],
 "cutaways": {"share": 0.6, "shortest": 1.2, "longest": 5}}
Measure sizes on the stills: a letter's height as a part of the picture's height, times 1920, times 1.4. "words" = the most words at once. "captions": false = no subtitles at all. "signs": only what stands there nearly always; what changes from video to video is written as {topic} and is asked for each time; [] when there are none; emoji cannot be drawn. "cutaways": how much of the short other clips cover (0 to 0.8), and how long one stays."""
SKIN = """resource "person", a text in two parts. First the rules, one a line, each beginning with its name: A1.. (always), N1.. (never), P1.. (prefers), at most 5 each, each something an editor DOES or leaves, with the second that shows it; then "WRITTEN VOICE:" two or three lines on how the written lines sound (length, capitals, whose thought), never one of the shown sentences as a sample to copy; then "LIMITS:" lines a minute, how long a picture stays. Then a JSON block that code reads:
```json
{"name": "...", "colours": {"text": "#FFFFFF", "edge": "#101010", "box": "#RRGGBB", "ink": "#RRGGBB", "accent": "#RRGGBB", "ground": "#0C0D0D"}, "font": "clean | black | round | narrow | hand | serif | marker | impact", "case": "as said | upper", "line": "plain | box | tag", "line_size": 54, "box_alpha": 1, "line_colour": "text", "edge": 0.09, "title": {"size": 96, "colour": "accent", "thick": 8}, "limits": {"lines_a_minute": 9, "closest": 1.35, "shortest_piece": 1.2, "events_a_minute": 24}, "never": []}
```
"line": "box" = letters in the colour "ink" on a plate in the colour "box"; "plain" = bare letters in "line_colour" with an edge. "shortest_piece" = the shortest picture allowed, in seconds: read it from the cuts of the video; the pieces need not be long. "never" = words that must not be written."""
SETTINGS = """resource "settings", one line: "pace: tight | natural | breaths; subtitles: <font clean, hand, serif, heavy or typewriter> <size small, medium, big or huge> <colour name or #RRGGBB> <top, middle or bottom> <box or nothing>; length: <seconds>; picture: fill | whole". Nothing else is understood. When the part own_surface is there, only pace, length and picture count here."""
READS = {"raw_pack": SETTINGS, "raw_watch": SKIN, "raw_body": SKIN, "own_surface": SURFACE}
INSIDE = {"cutaways": ["clips_look", "clip_eyes", "picker"], "words_part": ["measure", "alloc", "ground", "wordsmith", "lay", "wordeyes", "joiner", "last", "w_last"], "sound_part": ["sound", "mixer"]}
def unplug(f, id):
    """a part goes out as a whole: its agents, what they gave, what only they were given, and the wires to it"""
    if id not in INSIDE: return "it takes the place of an agent of the base: give it other values instead"
    A = [a for a in f["agents"] if a["id"] in INSIDE[id]]
    if not A: return "it is not plugged in"
    G = {g for a in A for s in a["steps"] for g in s["gives"]}; f["agents"][:] = [a for a in f["agents"] if a not in A]
    for a in f["agents"]: a["reads"] = [x for x in a["reads"] if x not in G]
    left = {x for a in f["agents"] for x in a["reads"]}; f["resources"][:] = [r for r in f["resources"] if r["id"] not in G and not (r["type"] == "variable" and r["id"] in {x for a in A for x in a["reads"]} - left)]
    return None
