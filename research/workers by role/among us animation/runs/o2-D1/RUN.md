# Run o2-D1: six roles by screen thing, reading in order
Order: the harder one (kit/ORDER2.md)
Making: 8 calls, $0.1037, 498 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 37s, 4552 out), map (haiku, 17s, 3272 out), look (haiku, 9s, 2204 out), story (haiku, 9s, 1757 out), movement (haiku, 236s, 53044 out), camera (haiku, 46s, 9107 out), words (haiku, 10s, 145 out), manager:read (sonnet, 14s, 434 out)
Fix: 3 calls, $0.0345, 320 s on the clock (shared with other runs). Calls: fix:map (haiku, 13s, 1821 out), fix:movement (haiku, 185s, 42433 out), fix:camera (haiku, 93s, 20430 out)
Faults first draft: 0
Faults made: 0
Faults right after the map was moved: 4
- paths.json: at the kill t=9.5 red and blue must both be in power (red (330,1180), blue (430,1180))
- paths.json: red is still in power at the report t=13
- paths.json: at the report t=13 yellow (540,1300) must be in power within 220 of the body (430,1180)
- paths.json: red must walk to the power vent (1800,1100) and after the kill, before the report, have a key with jump:true at the engine vent (200,1100)
Faults after the fix: 0
Manager's last look: OK
Looked again in the fix: map, movement, camera
