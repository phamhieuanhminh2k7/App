# Run o2-E1: six roles, all read only the sheet
Order: the harder one (kit/ORDER2.md)
Making: 8 calls, $0.1402, 302 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 72s, 9733 out), map (haiku, 3s, 413 out), look (haiku, 8s, 1792 out), story (haiku, 8s, 1044 out), camera (haiku, 10s, 1744 out), words (haiku, 13s, 2371 out), movement (haiku, 142s, 32794 out), manager:read (sonnet, 10s, 410 out)
Fix: 4 calls, $0.0231, 251 s on the clock (shared with other runs). Calls: fix:map (haiku, 19s, 2585 out), fix:story (haiku, 13s, 667 out), fix:movement (haiku, 146s, 32402 out), fix:camera (haiku, 29s, 5585 out)
Faults first draft: 0
Faults made: 0
Faults right after the map was moved: 5
- events.json: the task spot (1600,1250) is not inside the lab
- paths.json: at the kill t=10 red and blue must both be in power (red (400,1250), blue (300,1250))
- paths.json: green is in power at the kill t=10
- paths.json: at the report t=14 yellow (450,1250) must be in power within 220 of the body (300,1250)
- paths.json: red must walk to the power vent (1750,1400) and after the kill, before the report, have a key with jump:true at the engine vent (300,2300)
Faults after the fix: 1
- camera.json: at the task t=6.2 someone at (450,1250) is off screen; the camera looks at (1025,1250) zoom 0.90
Manager's last look: OK
Looked again in the fix: map, story, movement, camera
