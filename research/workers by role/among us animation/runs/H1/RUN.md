# Run H1: C with a Haiku manager
Order: the first one (kit/ORDER.md)
Making: 8 calls, $0.0441, 414 s on the clock (shared with other runs). Calls: manager:sheet (haiku, 18s, 3002 out), map (haiku, 18s, 3667 out), story (haiku, 4s, 260 out), movement (haiku, 223s, 50008 out), show (haiku, 37s, 7238 out), repair:story (haiku, 8s, 370 out), repair:movement (haiku, 48s, 9111 out), manager:read (haiku, 40s, 7183 out)
Fix: 3 calls, $0.0240, 218 s on the clock (shared with other runs). Calls: fix:map (haiku, 24s, 3089 out), fix:movement (haiku, 161s, 36330 out), fix:show (haiku, 23s, 4546 out)
Faults first draft: 1
- events.json: the task spot (350,1100) is not inside the lab
Faults made: 0
Faults right after the map was moved: 4
- paths.json: red is in or through a wall at t=2.4 at (493,1166) (outside every room and corridor)
- paths.json: blue is in or through a wall at t=2.8 at (320,992) (outside every room and corridor)
- paths.json: at the kill t=10 red and blue must both be in power (red (300,1200), blue (350,1100))
- paths.json: at the report t=13 yellow (480,1050) must be in power within 220 of the body (350,1100)
Faults after the fix: 0
Manager's last look: OK
Looked again in the fix: map, movement, show
