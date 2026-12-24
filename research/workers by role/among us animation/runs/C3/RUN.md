# Run C3: his two roles: MAP (where allowed), MOVEMENT, plus STORY and SHOW
Order: the first one (kit/ORDER.md)
Making: 9 calls, $0.0818, 361 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 23s, 2655 out), map (haiku, 6s, 510 out), story (haiku, 11s, 1768 out), movement (haiku, 5s, 870 out), show (haiku, 7s, 1645 out), repair:map (haiku, 28s, 6178 out), repair:movement (haiku, 217s, 49264 out), repair:movement (haiku, 35s, 6219 out), manager:read (sonnet, 14s, 447 out)
Fix: 3 calls, $0.0380, 331 s on the clock (shared with other runs). Calls: fix:map (haiku, 29s, 4621 out), fix:movement (haiku, 277s, 63150 out), fix:show (haiku, 15s, 3585 out)
Faults first draft: 15
- map.json: corridor c5 is narrower than 110 (400x100)
- map.json: room lab is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room power is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room engine is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room store is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- paths.json: yellow moves 958 units/s between t=11.3 and t=12.5 (max 500)
- paths.json: red is in or through a wall at t=1.1 at (727,478) (centre closer than 40 to a wall of mess)
- paths.json: blue is in or through a wall at t=1.8 at (752,670) (centre closer than 40 to a wall of mess)
Faults made: 0
Faults right after the map was moved: 5
- paths.json: red is in or through a wall at t=3.6 at (676,971) (outside every room and corridor)
- paths.json: blue is in or through a wall at t=4.1 at (666,966) (outside every room and corridor)
- paths.json: yellow is in or through a wall at t=11.5 at (733,1200) (centre closer than 40 to a wall of store)
- paths.json: at the kill t=10 red and blue must both be in power (red (640,1250), blue (540,1200))
- paths.json: at the report t=12.5 yellow (400,1200) must be in power within 220 of the body (540,1200)
Faults after the fix: 0
Manager's last look: OK
Looked again in the fix: map, movement, show
