Answer with JSON only: a list, one object for every row that shows more than the speaker and the running words. Places are [x, y] in percent of the picture (0,0 = upper left). Sizes are percent of the picture's height (`tall`) or width (`wide`). Seconds are those of the short.

{"row": 3,
 "world": "paper" (grey sheet) | "night" (blue-black sky, the glowing edge of the Earth at `earth`: y in percent, or false) | "room" (the speaker's footage, only when speaker is full). Speaker full + "night" = his room sinks into night behind him.
 "ground": "floor" (things stand on the paper, seen from `camera.tilt` degrees above: 8 low, 16 normal, 45 from above) | "wall" (the paper is upright behind the things; for hanging or flat things and words),
 "camera": {"tilt": 16, "from": {"to": [30, 50], "zoom": 2}, "moves": [[second, {"to": [50, 50], "zoom": 1, "turn": 12, "in": 0.7}]]}   the camera always creeps in a little by itself; all places are meant for zoom 1 before any move. Zoom 3 to 6 onto a thing goes through or into it.
 "things": [{"thing": "chair", "place": [20, 74] (feet on the ground; the top for hanging things; the middle for others), "tall": 30 (as it is seen, lying things too), "colour": "grey",
    several: "count": 8 and one of "to": [92, 74] (a line from place to there; "sag": 5 bends it into a curve), "ring": 18 (a circle round place, radius in percent of the width, all facing the middle), "scatter": [80, 50] (loosely over so much width and height, at different depths),
    "one": {"3": {"colour": "blue", "place": [..], "size": 1.2, "says": [..]}} (what is different for the third),
    "face": degrees turned to the right, "roll", "lean": degrees (lean 60 shows the top of a flat thing to us); "air": true (floats, does not stand); "near": metres nearer to us (0 to 3) or farther (negative); "front": true = before the speaker, otherwise behind him;
    "says": ["my", "parents"] (only things that can be written on); "state": {"ripe": 0};
    "from": [x, y], "end": [x, y] for a thread pair; on the world map "on map": [longitude, latitude], for threads "from map" and "end map",
    "acts": [["drops in", 4.05, {"each": 0.05}], ["rocks", 6.48, {"who": [6]}], ...]}],
    Instead of "thing" write "letters": "dream" (+ "slanted": true): a word cut from thick card, standing like a thing, with the same places, sizes and acts.
 "big": {"text": "joke", "at": 6.48, "place": [55, 24] (its middle), "wide": 40, "colour": "blue|white|red|grey|black", "slanted": true, "until": second or null, "front": false}   (or a list). In the room it stands BEHIND the speaker: place it so that head and body leave most letters free.
 "cards": [{"lines": ["Jessica Meir", "first flight: September"], "at": 2.9, "place": [78, 50], "tall": 15, "line": [60, 72] (a thin line to that point), "falls": 11.9, "until": null}]   white paper labels, one or two lines
 "marks": [{"box": [x0, y0, x1, y1], "at": 2.6}]   thin corners round something in the footage
 "light": 0.6   how bright the room behind the speaker is (1 = as filmed)
 "speaker": {"place": [18, 0], "tall": 30}   only on a page: where his face is (x) and how tall the face
}
What things can do. Entering (invisible before; it stands there AT the second you give): drops in; slides in {"from": "left|right|front|back"}; swings in {"from"}; comes down (hanging things); grows; pops in; rises; floats in {"from": "left|right|below", "in": 1.1}; flies in (from us); fades in. Without an entering act it stands there from the first picture.
After that: sinks (as if somebody sat down); rocks {"in": 0.6} (tips back on its hind legs and down again); shakes; swings {"by": degrees}; jumps; turns {"by": 180, "in"}; tips over; moves {"to": [x, y], "in"}; grows to {"size": 1.5}; lifts off {"up": 14} (loses its weight, drifts up); drifts (weightless on the spot); flies up (all gone upward, turning); falls (down out of the picture); flies at us {"in": 0.4} (covers the camera: a passage); leaves {"to": "left|right|up"}; fades out; becomes {"ripe": 1, "in": 0.3} or {"colour": "blue"} (a state of the thing); writes (its words appear).
Every act may have "who": [numbers] (only these of a group, counted from 1) and "each": seconds from one to the next.
Two rows that follow each other with `cut`, both drawn in the same world with things, go on without entering anew: give the things the same places, or let them move.
