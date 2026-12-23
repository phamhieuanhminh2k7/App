# Turns: from one picture to the next (`turns.py`)
"turns": "auto", or rows laid over it: `{"at": "word after the join" or second, "do": kind, "frames": 10}`. `"do": "cut"` switches one off.
A row also works at the first or last second of an insert. Every kind can be used in every look and takes that look's colours.
A look's `turns` may name one kind or a list, which is gone through in turn.

| Kind | Look | When | Never |
|---|---|---|---|
| cut | any | the usual one between two sentences | - |
| zoom cut | clean, playful | a pause was taken out of the same shot: the camera stands closer after it, wide again at the next | two different places |
| scribble | raw | a new part begins; a marker scrubs the next take in | twice within a few seconds |
| rip | raw | "forget that", a change of place or mind | a calm or sad moment |
| tape jump | raw | into and out of an insert; time was skipped | more than about 4 in a minute |
| hand | raw | into an insert, a new place | very dark footage (it is hardly seen) |
| flash frame | raw | out of an insert, a sudden thought | several in a row (flicker hurts some eyes) |
| slide | clean | the next step, the next point | the same shot on both sides |
| match zoom | clean | the same person in another place: face goes to face | no face in the picture (it then goes to the middle) |
| wipe | clean | before and after; into and out of an insert | - |
| grid | clean | an insert with a list or numbers; four columns change | fast one after another |
| fade | clean | when nothing else fits | two nearly equal pictures (double faces) |
| spin | playful | a jump to somewhere else | text that must be read right after |
| slices | playful | a new part, a list | a quiet moment |
| pop | playful | an insert jumps in as a sticker | an insert under 1.5 s |
| blob | playful | a funny insert, a face appears | serious talk |
| drop | playful | an insert is done with and falls off | the end of the film |
| slow fade | calm | into and out of an insert | quick talk |
| soft | calm | every pause taken out | a different place (looks like a mistake) |
| light leak | calm | a new part, a warm memory | bright white footage (it is hardly seen) |
| breath | calm | a new thought, after a heavy sentence | dark footage |

What auto does by itself
- A visible turn comes at a new take, or where over 2 s went after the end of a sentence; at least "every" seconds apart. All other joins get the look's "jump" kind.
- cut, zoom cut and soft are not counted as visible turns. Under 0.12 s taken out: nothing is done.
- It does not begin inside a stressed word (it waits for its end), nor where a freeze or split stands, nor under an insert.
- If the raw film has a cut of its own within 12 pictures of ours, the turn is made shorter, or left out when under 4 pictures remain.
- Two inserts less than 0.4 s apart: the first one stays until the second is there.
- A zoom cut is left out where another camera move is, or where a thing would then lie on the face.

Errors you may read: "no join and no insert at ..." (the joins are listed), "no room" (take `cut`), "the picture stands still or is shared there" (a freeze or split).
Not proven: nobody has watched them move. Rhythm, the bounce and the spin's speed were judged from stills and numbers.
