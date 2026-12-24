# The items of the other kits: things laid on footage (raw), the map, charts (data), words that act (words). Same fields as items_2d: id, section, group, name, call.
R = []
def add(kit, sec, group, rows):
    for r in rows.strip().splitlines():
        i, name, call = [x.strip() for x in r.split(" | ", 2)]; R.append({"id": i, "kit": kit, "section": sec, "group": group, "name": name, "call": call})
# ---------- raw: one row of edit.json. The words of the still's base film are in BASE; "~look" before the row = the look it was drawn in
BASE = "look at this little cup of tea it cost two pounds and now it costs three pounds every single morning so we stop here".split()
add("raw", "stickers", "things laid on footage", """
price-tag-paper | a price on a torn paper scrap, the old price crossed out | ~raw {"thing": "number", "from": "it cost", "to": "three pounds", "value": "£3", "strike": "£2", "note": "a cup of tea", "on": "three"}
number-card | one number on a dark glass card | ~clean {"thing": "number", "from": "it cost", "to": "three pounds", "value": "£3", "note": "a cup of tea", "on": "two"}
number-sticker | one number as a cut-out sticker with a white rim | ~playful {"thing": "number", "from": "it cost", "to": "three pounds", "value": "£3", "note": "a cup of tea", "on": "two"}
sum-lines | a small calculation, line by line, with a rule above the result | ~raw {"thing": "sum", "from": "it cost", "to": "every single morning", "lines": [{"t": "£3.00", "name": "today", "on": "cost"}, {"t": "- £2.00", "name": "before", "on": "two"}, {"t": "= £1.00", "name": "more", "on": "three"}]}
check-list | up to four short points with a tick or a cross | ~clean {"thing": "list", "from": "it cost", "to": "every single morning", "title": "Every day", "points": [{"t": "one tea", "on": "cost", "mark": "tick"}, {"t": "no cake", "on": "two", "mark": "cross"}, {"t": "home by nine", "on": "now", "mark": "tick"}]}
bars-on-footage | two to six bars laid on the footage or as the whole picture | ~playful {"thing": "chart", "how": "insert", "from": "it cost", "to": "every single morning", "bars": [{"name": "before", "value": "£2", "on": "cost"}, {"name": "now", "value": "£3", "on": "two"}], "stress": "now"}
picture-sticker | a cut-out picture with the look's rim and a few words | ~playful {"thing": "sticker", "from": "it cost", "to": "three pounds", "file": "@cup", "wide": 0.42, "say": "this cup", "where": "bottom"}
spoken-words-large | the spoken words themselves, large, each on its second | ~playful {"thing": "words", "how": "insert", "from": "it cost", "to": "two pounds", "stress": ["two"]}
marker-drawing | a simple figure drawn stroke by stroke with a marker | ~raw {"thing": "draw", "how": "insert", "from": "it cost", "to": "every single morning", "tall": 100, "shapes": [{"path": [[25, 40], [28, 85], [72, 85], [75, 40]], "closed": true, "sharp": true, "fill": "water", "on": "cost"}, {"circle": [82, 58, 11], "on": "two"}, {"path": [[40, 32], [36, 22], [42, 14]], "on": "pounds"}, {"path": [[58, 32], [54, 22], [60, 14]], "on": "and"}]}
""")
add("raw", "marks", "drawn on the footage", """
label-with-pointer | a word with a pointer to a spot of the footage, it stays on the spot | ~clean {"thing": "label", "from": "it cost", "to": "three pounds", "at": [0.5, 0.42], "say": "the speaker", "on": "cost"}
label-tape | a word on tape with a drawn arrow to a spot | ~raw {"thing": "label", "from": "it cost", "to": "three pounds", "at": [0.5, 0.42], "say": "the speaker", "on": "cost"}
ring-on-footage | a ring round a spot of the footage | ~raw {"thing": "box", "from": "it cost", "to": "three pounds", "at": [0.3, 0.3, 0.7, 0.55], "shape": "ring", "say": "look here"}
box-on-footage | an exact box round a spot of the footage | ~clean {"thing": "box", "from": "it cost", "to": "three pounds", "at": [0.3, 0.3, 0.7, 0.55], "shape": "box", "say": "look here"}
freeze-and-circle | the picture stands still and a circle is drawn on it | ~raw {"move": "freeze", "from": "it cost", "to": "three pounds", "mark": "circle", "at": [0.3, 0.3, 0.7, 0.55]}
freeze-and-arrow | the picture stands still and an arrow points at one thing | ~raw {"move": "freeze", "from": "it cost", "to": "three pounds", "mark": "arrow", "at": [0.3, 0.3, 0.7, 0.55]}
screen-pointer | a mouse pointer that moves and clicks on a screen recording | ~clean {"thing": "screen", "from": "it cost", "to": "three pounds", "steps": [{"to": [0.6, 0.45], "on": "two", "click": true, "box": [0.4, 0.38, 0.8, 0.52]}]}
""")
add("raw", "transitions", "between two shots of footage", "\n".join(f'turn-{k.replace(" ", "-")} | {n} | ~{l} {{"turn": "{k}", "at": "it cost"}}' for k, l, n in [
 ("scribble", "raw", "a marker scrubs the next picture in"), ("rip", "raw", "the picture is ripped like paper"), ("tape jump", "raw", "a short jump like a worn tape"), ("hand", "raw", "a hand covers the lens"), ("flash frame", "raw", "one bright flash"), ("slide", "clean", "the next picture slides in"), ("wipe", "clean", "a clean edge wipes the next picture in"),
 ("grid", "clean", "four columns change one after another"), ("fade", "clean", "one picture melts into the next"), ("spin", "playful", "the picture spins into the next"), ("slices", "playful", "slices of the next picture shoot in"), ("pop", "playful", "the next picture jumps in as a sticker"), ("blob", "playful", "a round soft form opens to the next picture"),
 ("slow fade", "calm", "a long soft melting"), ("light leak", "calm", "warm light runs over the picture"), ("breath", "calm", "a short dark breath between two pictures")]))
add("raw", "looks", "a whole look", "\n".join(f'look-{l} | {n} | ~{l} {{"look": "{l}"}}' for l, n in [("raw", "torn paper, tape and marker: honest and unpolished"), ("clean", "dark glass, exact lines, soft moves: matter of fact"), ("playful", "stickers with a white rim, bouncing, huge words: joking"), ("calm", "serif letters, soft shade, long fades: quiet")]))
# ---------- map: things of a film.json; "cam" is the camera of the still
import json
def m(i, sec, name, cam, *things, group="on the map"): R.append({"id": i, "kit": "map", "section": sec, "group": group, "name": name, "cam": cam, "things": list(things), "call": ", ".join(json.dumps(t, ensure_ascii=False) for t in things) or "\"camera\": [" + json.dumps(cam) + "]"})
EU = {"look": [10, 48], "wide": 3600}
m("globe", "maps", "the whole earth as a globe", {"look": [20, 25], "wide": 9800}, group="the ground")
m("school-map-flat", "maps", "the flat school map of the world", {"look": [10, 25], "wide": 40000, "flat": True}, group="the ground")
m("country-coloured", "maps", "a country in a strong colour, its true shape", EU, {"do": "paint", "who": "FR", "color": "red", "at": 0})
m("country-raised", "maps", "a country that stands up like a block", {"look": [10, 44], "wide": 2600, "tilt": 40}, {"do": "paint", "who": "IT", "color": "yellow", "raise": 130, "at": 0})
m("land-hatched", "maps", "land with stripes: claimed but not held", EU, {"do": "paint", "who": "ES", "color": "orange", "hatch": True, "at": 0})
m("border-traced", "maps", "a border is traced with a line", EU, {"do": "outline", "who": "DE", "color": "blue", "width": 12, "at": 0})
m("sea-route-ship", "maps", "a route over the sea with a ship at its head", {"look": [20, 20], "wide": 6500}, {"do": "line", "points": [[3.5, 51.9], [-6, 48.5], [-10, 43], [-9.8, 37], [-6, 35.9], [5, 37.8], [15, 35.8], [32.4, 31.5]], "head": "ship", "color": "red", "at": 0, "take": 1})
m("flight-path-plane", "maps", "a flight over the globe with a plane at its head", {"look": [-35, 45], "wide": 8200}, {"do": "line", "points": [[-73.8, 40.6], [2.5, 49]], "curve": "great", "head": "plane", "color": "blue", "at": 0, "take": 1})
m("country-carried", "maps", "a country's true shape is lifted and laid on another place, to compare sizes", {"look": "Africa", "wide": 8200}, {"do": "carry", "who": "Greenland", "to": [20, 3], "color": "blue", "at": 0, "take": .8})
m("distance-ruler", "maps", "a ruler between two places with the true distance", EU, {"do": "measure", "a": [2.35, 48.86], "b": [13.4, 52.52], "color": "red", "at": 0})
m("town-dot", "maps", "a dot with the name of a town", EU, {"do": "dot", "place": [2.35, 48.86], "text": "Paris", "color": "red", "pulse": True, "at": 0})
m("map-tag", "maps", "a coloured sign on a stick that stands on a place", EU, {"do": "label", "text": "here", "kind": "tag", "place": [2.35, 48.86], "color": "red", "at": 0})
m("country-name", "maps", "a country's name in large capitals on the land", EU, {"do": "label", "text": "FRANCE", "kind": "country", "place": [2.4, 46.6], "at": 0})
m("sea-name", "maps", "a sea's name in slanted letters", {"look": [15, 38], "wide": 4000}, {"do": "label", "text": "Mediterranean", "kind": "sea", "place": [17, 35], "at": 0})
m("all-dark-but-one", "maps", "everything grows dark but one country", EU, {"do": "dim", "but": ["CH"], "amount": .55, "at": 0})
m("map-number", "charts", "a counting number over a map", EU, {"do": "number", "to": 551500, "after": " km²", "at": 0, "take": .8})
m("map-bars", "charts", "lengths compared over a map", EU, {"do": "bars", "rows": [{"name": "France", "value": 551500, "color": "red", "at": 0}, {"name": "Spain", "value": 505990, "color": "yellow", "at": 0}], "unit": " km²", "at": 0})
for n, w in {"flag": "a flag on a pole", "person": "a person", "question": "a question mark on a disc", "cross": "a cross on a disc: no", "check": "a tick on a disc: yes", "ship": "a ship from above", "plane": "a plane from above", "truck": "a truck from above", "car": "a car from above", "train": "a train from above", "anchor": "an anchor", "house": "a house", "crown": "a crown", "tent": "a tent", "star": "a star", "clock": "a clock", "box": "a parcel", "coin": "a coin"}.items():
    m("sign-" + n, "signs", w + ", a small flat drawing for a map", {"look": [2.4, 46.6], "wide": 700}, {"do": "icon", "name": n, "place": [2.4, 46.2], "size": 330, "color": "red", "at": 0}, group="small signs")
for s, w in (("paper", "a map on warm paper with dark words"), ("night", "a dark blue map that glows"), ("atlas", "a bright school atlas")): R.append({"id": "map-style-" + s, "kit": "map", "section": "looks", "group": "a whole look", "name": w, "cam": EU, "things": [{"do": "paint", "who": "FR", "color": "red", "at": 0}, {"do": "dot", "place": [13.4, 52.52], "text": "Berlin", "color": "blue", "at": 0}], "style": s, "call": f'"style": "{s}"'})
# ---------- data: one picture of story.json, and the words of its line
def d(i, name, line, pic, title, paper="cream", sec="charts", at=None, foot=None): R.append({"id": i, "kit": "data", "section": sec, "group": "charts that move on a word", "name": name, "line": line, "pic": pic, "title": title, "paper": paper, "foot": foot, "call": json.dumps(pic, ensure_ascii=False)})
d("huge-number-dots", "one huge number with a hundred dots under it, so many lit", "Now it is ninety seven here", {"kind": "number", "value": "nor.2025", "unit": "%", "note": "of new cars have a plug", "say": "ninety"}, "New cars in *Norway*", "night")
d("hundred-people", "a hundred small people, the lit ones change on a word", "Once it was only a few people", {"kind": "hundred", "thing": "person", "steps": [{"value": "nor.2020", "note": "of 100 people", "on": "few"}]}, "Of a hundred")
d("standing-bars", "one to five standing bars", "Compare the three of them now", {"kind": "columns", "unit": "%", "bars": [{"name": "Norway", "value": "nor.2025", "on": "three", "hero": True}, {"name": "China", "value": "chn.2025", "on": "Compare"}, {"name": "World", "value": "wrl.2025", "on": "the"}]}, "Three places")
d("bars-old-and-new", "standing bars, the old state stays as a dashed line", "It was small and then it grew", {"kind": "columns", "unit": "%", "was_word": "2020", "bars": [{"name": "Norway", "value": "nor.2025", "was": "nor.2020", "on": "small", "hero": True}, {"name": "China", "value": "chn.2025", "was": "chn.2023", "on": "then"}]}, "Then and now", "slate")
d("line-over-years", "a line over years, drawn by a pen that stops where one says", "The line climbs and then it jumps", {"kind": "line", "hero": "nor", "others": ["wrl"], "unit": "%", "top": 100, "ticks": [25, 50], "stops": [{"year": 2015}, {"year": 2020, "on": "climbs", "keep": True}, {"year": 2025, "on": "jumps"}]}, "The way *up*", "night")
d("line-with-band", "a line over years with one stretch marked and named", "Those four years changed all of it", {"kind": "line", "hero": "nor", "others": [], "unit": "%", "top": 100, "ticks": [50], "stops": [{"year": 2025, "on": "years"}], "marks": [{"kind": "band", "from": 2015, "to": 2020, "text": "5 years", "on": "changed"}]}, "Five years")
d("line-with-guess", "a line that waits at a question mark: the viewer guesses", "Take a guess where the line goes next after this", {"kind": "line", "hero": "nor", "others": [], "unit": "%", "top": 100, "ticks": [50], "stops": [{"year": 2015}], "marks": [{"kind": "guess", "year": 2025, "on": "guess"}]}, "Take a guess", "ice")
d("bar-race", "lying bars that change their places over the years", "They change their places in the race", {"kind": "race", "series": ["co_chn", "co_usa", "co_ind", "co_rus"], "hero": "co_chn", "rival": "co_usa", "divide": 1e9, "digits": 1, "stops": [{"year": 1990}, {"year": 2024, "on": "places"}]}, "Who is *first*", "night")
d("times-larger", "how many times larger: copies of the small one are stacked", "It is more than twice as much now", {"kind": "times", "big": "co_chn.2024", "small": "co_usa.2024", "names": ["China", "United States"], "on": "twice", "divide": 1e9}, "How many times?", "slate")
d("part-of-one", "a part of one thing, very large", "Only a third of one is left", {"kind": "part", "value": "fact.third", "note": "of one coin", "on": "third"}, "What is left", "black")
d("huge-question-mark", "a huge question mark or huge words on a plain ground", "So who is it then in the end", {"kind": "words", "text": "?", "hero": True, "note": "Who is it?"}, "Guess", "black")
# ---------- words: one screen of a score
def w(i, name, screen, sec="words that act", at="end"): R.append({"id": i, "kit": "words", "section": "words", "group": sec, "name": name, "screen": screen, "call": json.dumps(screen, ensure_ascii=False)})
w("poster-words", "huge words that fill the whole picture, one stressed", {"poster": True, "lines": ["Take", "a sheet of", "*paper*"]})
w("quiet-line", "one small line in an empty picture, after something loud", {"lines": [{"say": "It is nothing.", "size": 110}]})
w("word-struck-out", "a word is struck out: not true", {"poster": True, "ground": "night", "text": "paper", "lines": ["That is", "*wrong*"], "marks": [{"do": "strike", "of": "wrong", "at": "wrong+8"}]})
w("word-slams-in", "a word hits the picture and the camera shakes", {"poster": True, "ground": "accent", "text": "paper", "lines": [{"say": "Stop", "in": "slam"}], "camera": [{"do": "shake", "at": "Stop"}]})
w("word-tips-over", "a word leans and is about to fall: it gives up", {"poster": True, "lines": ["and it", "*fails*"], "acts": [{"do": "lean", "of": "fails", "at": "fails+6", "turn": 9}]})
w("word-repeated", "a word is repeated again and again behind itself", {"lines": [{"say": "again", "size": "fill"}], "acts": [{"do": "repeat", "of": "again", "n": 4, "at": "again+4"}]})
w("dots-share", "a field of dots, some of them light up: a share", {"lines": ["a quarter", {"row": "dots", "n": 24, "lit": 6, "cols": 6, "h": 620, "at": "start", "until": "quarter"}]})
w("bar-fills", "a bar that fills: how far something is", {"lines": ["almost there", {"row": "bar", "from": 0, "to": .85, "h": 130, "at": "start"}]})
w("number-runs", "a number that runs up and stops on its word", {"lines": [{"row": "count", "from": 0, "to": 8848, "format": "{:,.0f} m", "h": 300, "at": "start", "until": "high"}, "so high"]})
w("word-underlined", "one word gets a line under it", {"poster": True, "lines": ["only", "*you*"], "marks": [{"do": "underline", "of": "you"}]})
w("word-doubles", "one word becomes two, four, eight ... and fills the picture", {"paint": "double_words", "note": {"word": "doubles", "at": ["start+8", "start+16", "start+24"]}, "lines": [{"say": "it doubles", "painted": True}]})
w("word-bursts", "copies of one word fill the whole picture", {"paint": "burst", "note": {"word": "everybody"}, "lines": ["for everybody"]})
w("letters-drop", "the letters of a word let go and drop", {"poster": True, "lines": ["we", "*quit*"], "acts": [{"do": "scatter", "of": "quit", "at": "quit+10"}]})
