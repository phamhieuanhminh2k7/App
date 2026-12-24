# Run N1: C with no manager look at the end unless code finds a fault
Order: the first one (kit/ORDER.md)
Making: 5 calls, $0.0561, 251 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 20s, 2305 out), map (haiku, 13s, 2395 out), story (haiku, 5s, 594 out), movement (haiku, 172s, 37494 out), show (haiku, 40s, 8535 out)
Fix: 3 calls, $0.0204, 189 s on the clock (shared with other runs). Calls: fix:map (haiku, 24s, 4009 out), fix:movement (haiku, 129s, 28603 out), fix:show (haiku, 28s, 4344 out)
Faults first draft: 0
Faults made: 0
Faults right after the map was moved: 5
- paths.json: red is in or through a wall at t=4.2 at (730,1170) (centre closer than 40 to a wall of mess)
- paths.json: blue is in or through a wall at t=5.6 at (725,1167) (centre closer than 40 to a wall of mess)
- paths.json: yellow is in or through a wall at t=1.3 at (719,1190) (centre closer than 40 to a wall of mess)
- paths.json: at the kill t=9 red and blue must both be in power (red (300,1260), blue (300,1130))
- paths.json: at the report t=12 yellow (330,1300) must be in power within 220 of the body (300,1130)
Faults after the fix: 0
Looked again in the fix: map, movement, show
