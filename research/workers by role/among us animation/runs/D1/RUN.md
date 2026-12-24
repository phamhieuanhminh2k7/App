# Run D1: six roles by screen thing, reading in order
Order: the first one (kit/ORDER.md)
Making: 11 calls, $0.0755, 406 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 23s, 2208 out), map (haiku, 9s, 421 out), look (haiku, 12s, 1718 out), story (haiku, 7s, 250 out), movement (haiku, 121s, 26847 out), camera (haiku, 24s, 4041 out), words (haiku, 13s, 1013 out), repair:map (haiku, 33s, 4905 out), repair:movement (haiku, 91s, 19120 out), manager:read (sonnet, 10s, 365 out), manager-asked:movement (haiku, 27s, 4229 out)
Fix: 4 calls, $0.0242, 211 s on the clock (shared with other runs). Calls: fix:map (haiku, 35s, 5903 out), fix:story (haiku, 8s, 588 out), fix:movement (haiku, 140s, 32573 out), fix:camera (haiku, 21s, 4195 out)
Faults first draft: 1
- map.json: map.json does not have the asked fields/numbers
Faults made: 0
Faults right after the map was moved: 4
- events.json: the task spot (1550,1100) is not inside the lab
- paths.json: at the kill t=9.5 red and blue must both be in power (red (385,1020), blue (300,1080))
- paths.json: green is in power at the kill t=9.5
- paths.json: at the report t=12.5 yellow (330,980) must be in power within 220 of the body (300,1080)
Faults after the fix: 0
Manager's last look: ROLE movement: make purple leave mess after second 0 for another room that isn't power (for example store), staying wholly inside rooms and corridors at 500 units/s or less, and be standing back in mess by the meeting at second 14.
Looked again in the fix: map, story, movement, camera
