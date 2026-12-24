# the catalogue: one line per agent for the orchestrator; "fields" is only for the Haiku worker that was called
# field kinds: w = one word number, ws = several word numbers (in time order), t = a short label in capitals
PIECES = {
 "sheet":      ("a large sheet of paper fills the picture with one spoken word printed on it; it beats once", {"printed": ("w", "the word that is printed large on the sheet"), "beat": ("w", "the word on which the sheet beats")}),
 "flat":       ("the sheet tips over until it is only a hairline (nothing, tiny, thin)", {"on": ("w", "word on which it starts to tip"), "until": ("w", "word by which it is flat (the next word or two)")}),
 "measure":    ("two arrows close in on the hairline, as a measurement", {"on": ("w", "word on which the arrows come")}),
 "open":       ("the hairline opens back into a whole sheet", {"on": ("w", "word on which it opens")}),
 "folds":      ("the sheet folds in half once per chosen word; the new count or that word lands on its back", {"ons": ("ws", "one word for EVERY time the paper folds: every spoken count (two, four, eight) AND the words between that say it doubles again, until the count reaches the next one the script names; usually 7 words")}),
 "side":       ("the folded paper turns to show how thick it is, one word as a label on its side", {"on": ("w", "word on which it turns (the word that says what is shown)"), "label": ("t", "one spoken word as the label")}),
 "beside":     ("a familiar object of the same size slides in beside the block, with its name on it", {"in": ("w", "word on which it slides in (a word or two BEFORE its name)"), "word": ("w", "the word that is the object's name"), "out": ("w", "word on which it leaves"), "name": ("t", "the object's name")}),
 "press":      ("a spoken word falls onto the block as a heavy thing and presses it, then goes limp", {"on": ("w", "the word that falls (a noun for who is pressing)"), "limp": ("w", "word on which it goes limp"), "block": ("t", "label on the block: FOLD and the fold count reached, like FOLD 3")}),
 "fightback":  ("the block crouches, springs up and throws the pressing word out of the picture", {"on": ("w", "word on which it crouches"), "throw": ("w", "word on which it throws (a later word)")}),
 "row":        ("a row of the same sign runs across the picture without end", {"on": ("w", "word on which it starts"), "symbol": ("t", "the sign, at most 3 characters")}),
 "swing":      ("the block folds by swinging one half over the other, three times, growing taller and narrower", {"ons": ("ws", "exactly three words, one per swing, close to each other")}),
 "compare":    ("the pile becomes a column; known things stand beside it at their true height (HAND, YOU, HOUSE, TALLEST BUILDING)", {"hand_on": ("w", "word on which the first small thing appears beside the column"), "show": ("t", "which of HAND, YOU, HOUSE, TALLEST BUILDING appear at any time while the column stands, also later than your moment, comma separated: the column must have something to beat, so every thing the script compares with, and the steps YOU and HOUSE between them"), "painted": ("ws", "the spoken words that name one of those things and are drawn on it instead of as text")}),
 "grow":       ("the column grows by leaps and the world shrinks: it reaches fold 22 and then 23 (past the tallest building), fold 30 (space), fold 41 and then 42 (past the Moon)", {"g22": ("w", "word on which it starts growing towards fold 22 (the word that names twenty-three)"), "g23": ("w", "word on which one more fold beats the building"), "g30": ("w", "word that names thirty"), "g41": ("w", "word that names forty-two"), "g42": ("w", "word on which it passes the Moon")}),
 "moon":       ("the Moon beside the column, an arrow line marks that the column reaches past it", {"on": ("w", "word on which the line is drawn")}),
 "dive":       ("the camera dives into the number on the column; the paper becomes the whole background", {"on": ("w", "word on which it dives"), "after": ("w", "a later word on which the big number leaves"), "number": ("t", "the number dived into, as digits")}),
 "strike":     ("spoken words are struck through with a line just after they are heard", {"words": ("ws", "the words to strike")}),
 "creases":    ("creases halve the whole picture again and again (2, 4, 8 fields)", {"ons": ("ws", "exactly three words on which creases come")}),
 "collapse":   ("the whole picture falls flat into one hairline", {"on": ("w", "word on which it falls flat")}),
 "double":     ("the hairline doubles its thickness once per chosen word, too little to notice", {"ons": ("ws", "exactly three words, the repeated ones")}),
 "explode":    ("after a still hold the line doubles at once until it is the whole picture, one word giant on it", {"on": ("w", "the one word of the biggest moment")}),
 "shrink":     ("the full picture shrinks back into the small folded block, tiny and alone", {"on": ("w", "word on which it shrinks")}),
 "tip":        ("the small block tips over, then stands up again", {"tip": ("w", "word on which it starts to tip"), "stand": ("w", "word on which it stands up")}),
 "near":       ("the camera comes near to the small block, which carries its fold number", {"on": ("w", "word on which the camera starts to come near"), "until": ("w", "word by which it is near (the last number word)"), "block": ("t", "label like FOLD 3")}),
 "lastfold":   ("the block folds once more and stays still", {"on": ("w", "word on which it folds")}),
}
OTHERS = {                       # agents of the catalogue with no drawing in this video's kit: calling one is a wrong call
 "counter": "a number that runs up to a value", "bar_chart": "bars that grow side by side", "dot_grid": "a field of dots, some lit", "ring_mark": "a hand-drawn ring around a word",
 "underline": "a line under a word", "map_pin": "a pin drops on a map", "clock": "a clock face whose hands turn", "calendar": "pages of a calendar flip", "money": "a pile of coins grows",
 "confetti": "confetti bursts", "bubble": "a speech bubble", "figure": "a stick figure walks and gestures", "magnifier": "a lens enlarges a detail", "split": "the picture splits into two halves to compare",
 "typewriter": "words typed letter by letter", "shake": "the whole picture shakes", "echo": "a word repeated many times down the picture", "pointer": "an arrow points at a thing", "spotlight": "a circle of light on one thing", "thermometer": "a column of mercury rises"}
PALETTES = {
 "blue":  {"blue": "#1E37D8", "deep": "#14259A", "night": "#0D0F1C", "paper": "#F2EEE6", "ink": "#12131A", "sun": "#FFD23F", "edge": "#DDD5C3", "line": "#A39B88"},
 "red":   {"blue": "#B3261A", "deep": "#7C160E", "night": "#160C0C", "paper": "#F4EEE2", "ink": "#16110F", "sun": "#FFC845", "edge": "#DFD4C0", "line": "#A79A86"},
 "green": {"blue": "#0E5B44", "deep": "#0A3D2E", "night": "#07130F", "paper": "#F4EFD9", "ink": "#10201A", "sun": "#FFB52E", "edge": "#DED6BA", "line": "#A29C80"},
 "black": {"blue": "#17171B", "deep": "#26262C", "night": "#050507", "paper": "#F2EEE6", "ink": "#0E0E12", "sun": "#FFC400", "edge": "#D8D4CA", "line": "#98948A"},
 "warm":  {"blue": "#C4471B", "deep": "#8F2F10", "night": "#1F0E09", "paper": "#FBF0DC", "ink": "#2A140C", "sun": "#FFD04A", "edge": "#E8D6B8", "line": "#B39A78"},
}

# places a drawing offers to ONE spoken word (set big, part of the picture); the place is declared by the piece, the word is chosen by the picture placer
SLOTS = {"moon": ("moon", "moon", "the Moon is drawn beside the column; the spoken word that NAMES it is set big right under it", (690, 600, 210)),
         "grow": ("sky", "space", "the column has grown into the dark sky; the spoken word that says WHERE its top is now is set big up there", (540, 390, 260))}
# the handover contract: what each drawing takes over -> what it leaves. Code checks the orchestrator's chain against it.
STATES = {"sheet": ("start", "sheet"), "flat": ("sheet", "line"), "measure": ("line", "line"), "open": ("line", "sheet"), "folds": ("sheet", "packet"),
          "side": ("packet", "block"), "beside": ("block", "block"), "press": ("block", "block"), "fightback": ("block", "block"), "row": ("block", "block"),
          "swing": ("block", "column"), "compare": ("column", "column"), "grow": ("column", "column"), "moon": ("column", "column"), "dive": ("column", "paper"),
          "creases": ("paper", "paper"), "collapse": ("paper", "line"), "double": ("line", "line"), "explode": ("line", "full"), "shrink": ("full", "small block"),
          "tip": ("small block", "small block"), "near": ("small block", "near block"), "lastfold": ("near block", "end")}
