# Run o2-CL1: C with effort low
Order: the harder one (kit/ORDER2.md)
Making: 11 calls, $0.1369, 882 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 28s, 3436 out), map (haiku, 5s, 496 out), story (haiku, 5s, 779 out), movement (haiku, 223s, 51172 out), show (haiku, 15s, 1812 out), repair:map (haiku, 31s, 5722 out), repair:movement (haiku, 329s, 74929 out), repair:show (haiku, 27s, 5325 out), manager:read (sonnet, 10s, 642 out), manager-asked:show (haiku, 25s, 4414 out), repair:show (haiku, 19s, 4161 out)
Fix: 3 calls, $0.0343, 291 s on the clock (shared with other runs). Calls: fix:map (haiku, 12s, 2038 out), fix:movement (haiku, 241s, 55031 out), fix:show (haiku, 33s, 6883 out)
Faults first draft: 7
- map.json: corridor c7 is narrower than 110 (100x1000)
- map.json: room lab is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room power is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room engine is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room store is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- camera.json: the view centre moves faster than 1500 units/s between t=15.9 and 16
- paths.json: purple is 27 from yellow at t=7.2 (80 to 300 from second 4 to the meeting at 16; yellow is at (1056,2000))
Faults made: 0
Faults right after the map was moved: 7
- paths.json: red is in or through a wall at t=4.9 at (1028,1117) (outside every room and corridor)
- paths.json: blue is in or through a wall at t=3.9 at (1028,1117) (outside every room and corridor)
- paths.json: yellow is in or through a wall at t=13.2 at (1032,1118) (outside every room and corridor)
- paths.json: purple is in or through a wall at t=13.5 at (1024,1123) (outside every room and corridor)
- paths.json: at the kill t=10 red and blue must both be in power (red (340,1000), blue (250,1000))
- paths.json: at the report t=14.5 yellow (420,1120) must be in power within 220 of the body (250,1000)
- paths.json: red must walk to the power vent (1650,450) and after the kill, before the report, have a key with jump:true at the engine vent (1650,2100)
Faults after the fix: 0
Manager's last look: ROLE show: zoom the meeting shot in from 0.5 to about 1.2, centred on mess at (1000,300), from 16s to 20s, so the crew and votes are large enough to read, and check that no label then covers a crew member.
Looked again in the fix: map, movement, show
