# Run o2-N1: C with no manager look at the end unless code finds a fault
Order: the harder one (kit/ORDER2.md)
Making: 5 calls, $0.0765, 386 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 27s, 3111 out), map (haiku, 36s, 7296 out), story (haiku, 5s, 794 out), movement (haiku, 216s, 48610 out), show (haiku, 69s, 14772 out)
Fix: 3 calls, $0.0506, 465 s on the clock (shared with other runs). Calls: fix:map (haiku, 30s, 4544 out), fix:movement (haiku, 376s, 85111 out), fix:show (haiku, 34s, 7090 out)
Faults first draft: 0
Faults made: 0
Faults right after the map was moved: 7
- paths.json: red is in or through a wall at t=2.3 at (735,418) (centre closer than 40 to a wall of mess)
- paths.json: blue is in or through a wall at t=1.3 at (720,470) (centre closer than 40 to a wall of mess)
- paths.json: yellow is in or through a wall at t=12.5 at (360,1132) (centre closer than 40 to a wall of store)
- paths.json: purple is in or through a wall at t=12.8 at (360,1135) (centre closer than 40 to a wall of store)
- paths.json: at the kill t=10 red and blue must both be in power (red (250,500), blue (250,600))
- paths.json: at the report t=13.6 yellow (360,661) must be in power within 220 of the body (250,600)
- paths.json: red must walk to the power vent (1800,420) and after the kill, before the report, have a key with jump:true at the engine vent (1650,1200)
Faults after the fix: 0
Looked again in the fix: map, movement, show
