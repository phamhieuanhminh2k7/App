# Run C2: his two roles: MAP (where allowed), MOVEMENT, plus STORY and SHOW
Order: the first one (kit/ORDER.md)
Making: 6 calls, $0.0761, 363 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 25s, 2445 out), map (haiku, 22s, 3603 out), story (haiku, 10s, 1009 out), movement (haiku, 229s, 50242 out), show (haiku, 45s, 9119 out), manager:read (sonnet, 10s, 397 out)
Fix: 4 calls, $0.0288, 263 s on the clock (shared with other runs). Calls: fix:map (haiku, 29s, 4150 out), fix:story (haiku, 9s, 249 out), fix:movement (haiku, 198s, 43880 out), fix:show (haiku, 19s, 4086 out)
Faults first draft: 0
Faults made: 0
Faults right after the map was moved: 6
- paths.json: yellow is in or through a wall at t=2.9 at (1480,1388) (centre closer than 40 to a wall of power)
- paths.json: purple is in or through a wall at t=4.1 at (1480,1368) (centre closer than 40 to a wall of power)
- events.json: the task spot (1600,1150) is not inside the lab
- paths.json: at the kill t=9 red and blue must both be in power (red (390,1150), blue (300,1100))
- paths.json: green is in power at the kill t=9
- paths.json: at the report t=12 yellow (350,1250) must be in power within 220 of the body (300,1100)
Faults after the fix: 0
Manager's last look: OK
Looked again in the fix: map, story, movement, show
