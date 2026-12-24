# LOOK: a small drawn world with a secret in it
(kind = holds for every video; one = seen in one video only, may be only that text)

**Frame** 1080 x 1920, 45 to 60 s, silent. The caption lines carry the story. (kind)

**World** (kind) One map seen from straight in front and slightly above: rooms on a grid, joined by corridors, on a night sky. Every room: rounded box, light outline, a darker band on top with six small lamps, square floor tiles, two or three objects on the back wall, its name on a dark plate at the bottom edge. Corridor: darker strip, dashed yellow middle line. The map is one fixed drawing (`map.json`); rooms never move.

**Grounds**: night `#0F0E2D` (deep `#05081B`), floor `#475477`, wall `#2A3256`, outline `#A0AFD2`, board `#C9D5EF`, board head `#26325A`, row `#F5F8FF`, out row `#8C8FA0`, end ground `#5C0B1A` to `#20020A` with slow rays from the figure.
**Colours that mean something**
- `harm #D91F36`: a hit, a found loss, the alarm stripe, the culprit's ending. Nothing else is that red, except one person when the viewer is told from the start that this person is the culprit. In a story that hides the culprit NOBODY wears red.
- `leading #FFE16D`: the row with most votes. `good #36C65A`: work done, a cast vote's tick, the group's ending.
- People, one each, given by code in this order: `blue #4E72C6`, `green #2F9A58`, `yellow #EAD266`, `violet #8A5CC0`, `orange #E08A3C`, `white #E6EAF5` (orange and white were not in the video: chosen; green is a middle of two read values); `culprit red #DE4242` only as said above.

**Letters** One very heavy wide face: Archivo Black (free, SIL OFL), else Arial Black. White, black outline.
| where | size (share of height) |
|---|---|
| caption, on a dark rounded plate | 0.036, never under 0.029; two lines before it shrinks; at most 24 letters a line |
| room name 0.028, board title 0.030, row name 0.022, count 0.022 | |
| name under a person, in the person's colour | 0.018 (small on purpose: a tag) |
| stripe 0.042, ending verdict 0.055 in two lines, typed truth 0.026 | |
Caption plate: middle at 0.83 of the height. In the opening it stands at 0.155, under the work bar, so the whole group can be seen; it moves down with the second line and stays there.

**Object style** flat drawing, thick near-black outline, one darker shade, small soft shadow. People: round helmet with a light blue visor, short body, belt with a yellow buckle, white hands, thin antenna; and one garment that can be told apart at a glance: cap, scarf, bag or flower. Their states: standing, walking, working (one hand out, small sparks), true face (dark visor, red jagged eyes and mouth, a blade), lying (crosses for eyes, dark pool), drifting (turning slowly).

**A clue** is a picture of at least 90 px each way (0.047 of the height): a garment's piece in its owner's sort but in a neutral white, a thing in a hand, a dashed empty outline, somebody in a room. A thin white ring round it for 1.5 s; no word over it. (new: the video had none)

**Sizes** Near view: one room is 0.78 of the width, a person 0.11 of the height. Wide view: a room 0.51 of the width, a person 0.075. Opening: from the wide view to the near one in half a second. Two rooms are always in sight; the room of the act stands between 0.25 and 0.70 of the height.

**Ways in** walks in from a corridor / slides up from below (board) / wipes across the whole width (stripe) / fades in 0.2 s (caption, end card) / drifts in from the left edge (void).
**Ways out** walks off / slides down / fades / drifts off at the right edge.
**Movements** a walk of about 1 s a room; the camera glides after the one it follows, never jumps inside the map; a burst of red rays 0.5 s; the whole frame reddens from the edges and clears in 0.7 s; a token hops onto a row; a line types itself; a bar fills. Nothing bounces, nothing shakes. (Not seen, only stills: easing.)

**Dim map** everything at a third of its brightness, one soft pale circle of light round every living person; the lying and the rooms stay dark.

**Rhythm** a new caption line every 2 to 5.5 s (16 lines in 60 s); something new in the picture every 3 s at most. Share of time: map 6 parts of 10, board at most 3, void and end card 1. A line lasts the longest of: reading (0.8 s + 0.35 s a word), walking (1 s a room), acting.

**On screen always** on the map: work bar at the top (label, segments, percent), names of people and rooms, everybody in the rooms where the story has them, also those nobody watches. On board, void and end card: no work bar.
**Never** a voice, a face in close-up, a photo, a cut inside the map, a person who jumps between rooms, a lying figure that vanishes before it is found, two captions at once, a caption over the acting person.
**Safe areas** top 0.02 and bottom 0.10 empty of words; words 0.03 from the sides; the stripe may cover rooms, never the one who raised it while they act.
