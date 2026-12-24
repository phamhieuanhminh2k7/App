# Run E1: six roles, all read only the sheet
Order: the first one (kit/ORDER.md)
Making: 8 calls, $0.0942, 286 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 38s, 4667 out), map (haiku, 12s, 1400 out), look (haiku, 12s, 1606 out), words (haiku, 6s, 145 out), camera (haiku, 12s, 1480 out), story (haiku, 15s, 1961 out), movement (haiku, 219s, 48087 out), manager:read (sonnet, 9s, 352 out)
Fix: 4 calls, $0.0085, 89 s on the clock (shared with other runs). Calls: fix:map (haiku, 13s, 1930 out), fix:story (haiku, 10s, 477 out), fix:movement (haiku, 40s, 7052 out), fix:camera (haiku, 21s, 2967 out)
Faults first draft: 0
Faults made: 0
Faults right after the map was moved: 4
- events.json: the task spot (1600,1300) is not inside the lab
- paths.json: at the kill t=9.4 red and blue must both be in power (red (520,1350), blue (400,1350))
- paths.json: green is in power at the kill t=9.4
- paths.json: at the report t=12.2 yellow (600,1350) must be in power within 220 of the body (400,1350)
Faults after the fix: 1
- camera.json: at the task t=6.6 someone at (450,1350) is off screen; the camera looks at (1025,1300) zoom 0.90
Manager's last look: OK
Looked again in the fix: map, story, movement, camera
