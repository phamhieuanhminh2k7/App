# --- only the ready acts of the card ---
score("ready1", "Now fold it. Every fold doubles. Here your hands give up. The paper fights back.", [
 {"ground": "night", "text": "paper", "lines": ["Now", "*fold*", "it."],
  "acts": [{"do": "press", "of": "fold", "at": "fold+8", "sy": .5, "sx": 1.0, "over": 7, "ease": "in", "anchor": "top"}, {"do": "stretch", "of": "fold", "at": "it", "sx": 1.0, "sy": 1.0, "over": 6, "ease": "back", "anchor": "top"}]},
 {"lines": ["Every", "fold", "*doubles.*"], "place": "top", "acts": [{"do": "repeat", "of": "doubles", "at": "doubles+8", "n": 1, "colour": "same"}, {"do": "repeat", "of": "doubles", "at": "doubles+18", "n": 3, "colour": "same", "every": 2}]},
 {"lines": ["Here your", "hands", "*give up.*"], "acts": [{"do": "lean", "of": "hands", "at": "up+4", "turn": 14, "anchor": "left", "over": 8, "ease": "bounce"}, {"do": "fall", "of": "up", "at": "up+12"}, {"do": "lean", "of": "give", "at": "up+8", "turn": 78, "anchor": "left", "over": 14, "ease": "bounce"}]},
 {"ground": "accent", "text": "paper", "lines": ["The", {"say": "paper", "size": "fill"}, {"say": "fights back.", "size": "fill"}],
  "acts": [{"do": "press", "of": "paper", "at": "paper+6", "sy": .45, "sx": 1.0, "over": 10, "anchor": "bottom", "ease": "out"}, {"do": "shake", "of": "paper", "at": "paper+12", "by": 10, "over": 14}, {"do": "stretch", "of": "paper", "at": "back", "sy": 1.25, "sx": 1.0, "anchor": "bottom", "ease": "back", "over": 6}, {"do": "lift", "of": "the", "at": "back+1", "dy": -900, "dx": 200, "turn": 50, "over": 10, "ease": "out"}], "camera": [{"at": "back+1", "do": "shake"}]}])
score("ready2", "Twenty-three. Taller than the tallest building on Earth. It looks like nothing, nothing, nothing. And then it is everything. If your small thing still looks small, keep folding.", [
 {"ground": "night", "text": "paper", "place": "top", "lines": ["*Twenty-three.*", {"say": "Taller than", "size": "m"}, {"say": "the tallest building", "size": "s"}, {"say": "on Earth.", "size": "s"}],
  "shapes": [{"kind": "rect", "x": 320, "y": 1400, "w": 300, "h": 1000, "colour": "soft", "at": "building", "moves": [{"at": "building", "sy": .5, "anchor": "bottom", "over": 1}]}, {"kind": "rect", "x": 740, "y": 1400, "w": 300, "h": 1000, "colour": "accent", "at": "start", "moves": [{"at": "start", "sy": .05, "anchor": "bottom", "over": 1}, {"at": "earth-4", "sy": 1, "anchor": "bottom", "over": 16, "ease": "soft"}]}]},
 {"lines": [{"say": "It looks like", "size": "s"}, {"say": "nothing,", "size": 80}, {"say": "nothing,", "size": 80}, {"say": "nothing.", "size": 80}]},
 {"lines": [{"say": "And then it is", "size": "s"}, "*everything.*"], "acts": [{"do": "grow", "of": "everything", "at": "everything+8", "scale": 9, "over": 14, "ease": "in"}]},
 {"lines": [{"say": "If your small thing still looks", "xy": [540, 700], "size": 70}, {"say": "*small,*", "size": 70, "xy": [540, 960]}], "camera": [{"at": "small#2", "zoom": 5, "on": "small#2", "over": 30}], "acts": [{"do": "dim", "of": ["if", "your", "small", "thing", "still", "looks"], "at": "small#2", "over": 10}]},
 {"lines": ["keep", "*folding.*"]}])
HIDE = lambda *w, at="start-1": {"do": "fade", "of": list(w), "at": at, "over": 1}
# --- with moves.py ---
S = lambda w, y=860, size=90, x=540: {"say": w, "size": size, "xy": [x, y]}
N7 = {"faces": [["paper", "start"], ["2", "two-7"], ["4", "four-7"], ["8", "eight-7"], ["16", "sixteen-7"], ["32", "thirtytwo-7"], ["64", "sixtyfour-7"], ["128", "seven-3"]]}
score("fold", "Paper. Now fold it. Two. Again. Four. Again. Eight. Sixteen. Thirty-two. Sixty-four. Seven folds: |0.6 thick as a finger.", [
 {"ground": "night", "text": "paper", "paint": "fold_sheet", "lines": [S("Paper."), S("Now fold it.", 1500, 120), S("Two."), S("Again."), S("Four."), S("Again."), S("Eight."), S("Sixteen."), S("Thirty-two."), S("Sixty-four."), S("Seven folds:", 1500, 120)],
  "acts": [HIDE("paper", "two", "again", "four", "again#2", "eight", "sixteen", "thirtytwo", "sixtyfour"), {"do": "fade", "of": ["now", "fold", "it"], "at": "eight", "over": 8}], "note": N7},
 {"enter": "cut", "paint": "thick_word", "lines": [{"say": "*thick*", "size": "fill"}, {"say": "as a finger.", "gap": 280}], "note": {"word": "thick", "at": ["as", "a", "finger", "finger+7"], "first": 12}}])
score("foldword", "Now fold it. |1.2 Keep folding.", [
 {"ground": "night", "text": "paper", "paint": "fold_word", "lines": [{"say": "Now", "size": 150}, {"say": "*fold*", "size": "fill"}, {"say": "it.", "size": 150}], "acts": [HIDE("fold")], "note": {"word": "fold", "at": "it+8"}},
 {"lines": ["Keep", "*folding.*"]}])
score("double", "One. Two. Four. Eight. Sixteen. Every fold doubles everything before it. |0.5 That is what doubling does.", [
 {"paint": "double_pile", "lines": [S(w) for w in ("One.", "Two.", "Four.", "Eight.", "Sixteen.")] + [S("Every fold doubles", 1530, 90), S("everything before it.", 1630, 80)],
  "acts": [HIDE("one", "two", "four", "eight", "sixteen")], "note": {"at": ["two-4", "four-4", "eight-4", "sixteen-4", "every", "fold", "doubles", "everything", "before", "it"], "base": 1400}},
 {"ground": "night", "text": "paper", "enter": "cut", "paint": "double_words", "lines": [S(w, 960) for w in "That is what doubling does.".split()], "acts": [HIDE("that", "is", "what", "doubling", "does")],
  "note": {"word": "fold", "at": ["is", "what", "doubling", "doubling+8", "does", "does+7", "does+14", "does+21"], "colour": "accent", "other": "paper"}}])
score("giveup", "And here your hands give up. |1.0 The paper fights back. |0.6 Maybe it is not failing. |0.4 Maybe not.", [
 {"zone": [90, 420, 950, 1440], "paint": "give_up", "lines": [{"say": "And here your", "size": 110}, {"say": "*hands*", "size": "fill"}, {"say": "give up.", "size": "fill"}],
  "acts": [HIDE("hands", at="up+6")], "note": {"words": ["hands"], "at": "up+6", "floor": 1560, "every": 2, "tilt": 95}},
 {"ground": "accent", "text": "paper", "enter": "push", "zone": [90, 288, 950, 1500], "lines": [S("The", 700, 110, 190), {"say": "paper", "size": 270, "xy": [540, 900]}, {"show": "hands", "at": "paper+1", "size": 240, "xy": [540, -200], "colour": "ink", "in": "cut"}, {"say": "fights back.", "size": 135, "xy": [540, 1180]}],
  "acts": [{"do": "fade", "of": "the", "at": "paper+3", "over": 5}, {"do": "move", "of": "hands", "at": "paper+1", "dy": 1010, "over": 9, "ease": "in"}, {"do": "press", "of": "paper", "at": "paper+8", "sy": .3, "sx": 1.0, "over": 4, "anchor": "bottom", "ease": "out"}, {"do": "move", "of": "hands", "at": "paper+10", "dy": 60, "over": 3, "ease": "out"}, {"do": "shake", "of": ["paper", "hands"], "at": "fights", "by": 12, "over": 22},
           {"do": "stretch", "of": "paper", "at": "back", "sy": 1.35, "sx": 1.0, "anchor": "bottom", "ease": "back", "over": 6}, {"do": "lift", "of": "hands", "at": "back", "dy": -1500, "dx": 260, "turn": 70, "over": 13, "ease": "out"}], "camera": [{"at": "paper+10", "do": "shake", "power": 14}, {"at": "back+1", "do": "shake"}]},
 {"paint": "tip", "lines": [{"say": "Maybe it is not", "size": 100}, {"say": "*failing.*", "size": "fill", "gap": 430}, {"say": "Maybe not.", "size": 130, "gap": 90}], "acts": [HIDE("failing")], "note": {"word": "failing", "at": "failing+5", "up": "not#2", "far": 27}}])
C = lambda at, marks, **k: {"at": at, "marks": marks, **k}
M = [[10, "AS WIDE AS|YOUR HAND", "line"], [22.98, "TALLER THAN|THE TALLEST|BUILDING|ON EARTH", "line"], [29.9, "YOU ARE|IN SPACE", "line"], [41.8, "MOON", "disc"]]
hang = lambda *L: [S(w, 760 + 62 + 74 * j, 66, 720) for j, w in enumerate(L)]
blank = lambda i: [[v, "" if j >= i and h == "line" else n, h] for j, (v, n, h) in enumerate(M)]
NIGHT = {"ground": "night", "text": "paper", "paint": "climb", "enter": "cut"}
score("pass", "Ten: as wide as your hand. Twenty-three: taller than the tallest building on Earth. Thirty: you are in space. Forty-two folds, and you have passed the Moon.", [
 {**NIGHT, "lines": [S("Ten:", 640, 230, 300)] + hang("as wide as", "your hand."), "acts": [HIDE("ten")], "note": C([[10, "start"]], blank(0))},
 {**NIGHT, "lines": [S("Twenty-three:", 640, 90, 400)] + hang("taller than", "the tallest", "building", "on Earth."), "acts": [HIDE("twentythree")], "note": C([[10, "start"], [23, "start"]], blank(1), over=18)},
 {**NIGHT, "lines": [S("Thirty:", 640, 90, 400)] + hang("you are", "in space."), "acts": [HIDE("thirty")], "note": C([[23, "start"], [30, "start"]], blank(2), over=16)},
 {**NIGHT, "lines": [S("Forty-two", 640, 90, 400), S("folds, and", 390, 70, 300), S("you have", 390, 70, 300), S("*passed*", 390, 100, 320), S("the Moon.", 640, 90)], "acts": [HIDE("fortytwo", "the", "moon"), {"do": "fade", "of": ["folds", "and"], "at": "you", "over": 1}, {"do": "fade", "of": ["you", "have"], "at": "passed-2", "over": 1}], "note": C([[30, "start"], [42, "start"]], M, over=26, near=[1500, "passed-4"])}])
score("nothing", "It looks like nothing, nothing, nothing. And then it is everything. |0.5 If your small thing still looks small, |1.5 keep folding.", [
 {"paint": "level", "lines": [{"say": "It looks like", "size": 90}, {"say": "nothing,", "size": 150}, {"say": "nothing,", "size": 150}, {"say": "nothing.", "size": 150}, {"say": "And then it is", "size": 90, "gap": 90}, {"say": "everything.", "size": "fill"}],
  "note": {"at": ["start", "looks", "nothing", "nothing#2", "nothing#3", "and", "it#2", "is", "everything", "everything+5"]}},
 {"ground": "night", "text": "paper", "enter": "cut", "lines": [S("If your small", 620), S("thing still looks", 730), S("*small,*", 1000, 66)], "acts": [{"do": "fade", "of": ["if", "your", "small", "thing", "still", "looks"], "at": "small#2+8", "over": 10}],
  "camera": [{"at": "small#2+16", "zoom": 4.0, "on": "small#2", "over": 34}]},
 {"ground": "night", "text": "paper", "enter": "cut", "lines": ["keep", "*folding.*"]}])
