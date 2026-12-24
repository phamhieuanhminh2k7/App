# PIECES (each written once by a middle model; form `draw(t, box, settings, anchors)`)
There are no spoken words, so `anchors` are named moments that code turns into seconds: `caption`, `arrive`, `hit`, `vote 1..n`, `leave`.

| name | shows | settings | takes over -> leaves | moves | KEY | first video |
|---|---|---|---|---|---|---|
| Room | one room: floor, edge, lights, door gaps, name pill | name, 2 to 3 things, doors | map -> map | none | K2 | yes |
| Corridor | link between two rooms | across, down | map -> map | none | K2 | yes |
| Middle table | round table with knob | none | map -> map | none | | yes |
| Figure | our helper, six states | colour, name, state: stand, walk, work, turn on, lie, drift | any -> any | steps, nod, sparks at the hand | K2 K4 K6 | yes |
| Work spark | small bar over a thing, stars round it | colour | map normal | bar fills | | yes |
| Common gauge | bar in eight parts, percent | share (code) | all map states | grows, freezes | K9 | yes |
| Dark cover | dims the map, soft light round every standing figure | dark, alarm | map -> map dark | lights go with the figures | K3 | yes |
| Hit burst | star of blades, red edge of frame | colour | map -> map | bursts at `hit`, fades in 0.6 s (G) | K4 | yes |
| Sign | full-width band, striped edges, tint | words, tone | map -> map | way in not seen | | yes |
| Board | head, one row a figure, count, tick, small heads | rows, statement, votes | map -> board | rises, heads slide in, leading row turns yellow | K5 | yes |
| Speaking mark (added) | row of the one who speaks lifts, a small bubble at its head | who | board | at `caption` | K5 | yes: fills the 7 s still stretch |
| Empty space | far dots, streaks, typed sentence | sentence, figure | board -> empty space | figure drifts across turning, letters appear | K6 | yes |
| End rays | rays, large figure, two lines | tone, figure, words | any -> end | rays turn (G), figure breathes | K8 | yes |
| Large figure | figure at 3 times the size with angry or glad face, thing in hand | colour, face | end | small sway | K8 | yes |
| Caption box | dark pill, one or two lines | text, high or low | all | fades | K1 | yes |
| Watching eyes | cone of sight from a doorway | who | map | cone opens | | no (Witness scene) |
| Hidden hatch | hatch in a floor, figure sinks and rises | two rooms | map | lid | | no (Passage scene) |

## Things for the rooms (first the shelf, then flat forms by code, then found online with licence)
Seen: screen with a graph, control desk, side table with food, plant in a pot, bed with a pulse screen, crates, motor with a fan, panel of coloured wires, glowing reactor, tank with liquid, round table. Not on the reference but useful for other places (G): shelf of books, stove, tool bench, door with a lock, window, lamp, chest, bench. First video: 8 things are enough.
Nothing is cut out of the reference.

## Missing tools
| tool | must do | without it |
|---|---|---|
| `moments_cut` | number the lines of the user's brief | the leader reads the brief as it is; hardly worse |
| `world_walk` | from plan, map and places: replay every figure's room, shortest path, second; count who is in play; give `faults` | no kind without it: people jump and claims are wrong. FIRST to build |
| `orders_split` | plan into one order per agent | by hand |
| `timing_silent` | second of every moment = the longest of reading time, walking time, action time | fixed 3.5 s a moment; stiff |
| `camera_path` | one smooth path from the camera words, keeping the acting figures in the frame and off the caption | cuts from room to room; loses K2 |
| `tables_check` | section "Checks" of DESIGN.md on the tables | |
| `map_build` | puts pieces, figures, camera and captions into frames | nothing is made |
| `film` | frames into one video file, silent | |
Missing also: the letter file (Archivo Black, free), and any sound: the reference came silent, so nobody knows whether music or hits belonged to it. Sounds can only come from the shelf.
