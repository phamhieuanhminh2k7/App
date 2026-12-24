# Run F1: by kind of knowledge: SPACE, TIME, MOTION, APPEARANCE
Order: the first one (kit/ORDER.md)
Making: 10 calls, $0.0820, 442 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 28s, 2658 out), space (haiku, 10s, 420 out), look (haiku, 14s, 2329 out), time (haiku, 11s, 1431 out), motion (haiku, 198s, 42639 out), repair:space (haiku, 10s, 420 out), repair:space (haiku, 9s, 420 out), manager:read (sonnet, 9s, 95 out), manager-asked:space (haiku, 39s, 6782 out), repair:motion (haiku, 84s, 18432 out)
Fix: 3 calls, $0.0168, 146 s on the clock (shared with other runs). Calls: fix:space (haiku, 33s, 6222 out), fix:time (haiku, 7s, 791 out), fix:motion (haiku, 101s, 23086 out)
Faults first draft: 4
- map.json: room lab is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room power is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room engine is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room store is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
Faults made: 0
Faults right after the map was moved: 5
- paths.json: yellow is in or through a wall at t=1.9 at (734,1360) (centre closer than 40 to a wall of mess)
- events.json: the task spot (1700,1100) is not inside the lab
- paths.json: at the kill t=8.5 red and blue must both be in power (red (260,1200), blue (360,1160))
- paths.json: green is in power at the kill t=8.5
- paths.json: at the report t=12 yellow (260,1250) must be in power within 220 of the body (360,1160)
Faults after the fix: 0
Manager's last look: ROLE space: In map.json, make every corridor overlap the rooms and corridors it joins by at least 90 units in both directions of the shared area (not just touching edges), so that lab, power, engine and store are each connected to mess, keeping the existing room rectangles and crew paths walkable.
Looked again in the fix: space, time, motion
