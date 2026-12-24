# Run o2-G2: roles write meaning (rooms, times, who goes where), code does the geometry
Order: the harder one (kit/ORDER2.md)
Making: 12 calls, $0.0944, 646 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 36s, 4358 out), map (haiku, 3s, 444 out), look (haiku, 7s, 1498 out), story (haiku, 4s, 269 out), route (haiku, 128s, 26610 out), camera (haiku, 10s, 296 out), words (haiku, 8s, 148 out), repair:map (haiku, 54s, 9632 out), repair:camera (haiku, 27s, 3812 out), repair:words (haiku, 9s, 1161 out), repair:camera (haiku, 42s, 7918 out), manager:read (sonnet, 6s, 332 out)
Fix: 6 calls, $0.0278, 291 s on the clock (shared with other runs). Calls: fix:map (haiku, 56s, 11525 out), fix:route (haiku, 61s, 11423 out), fix:words (haiku, 15s, 2058 out), fix:route (haiku, 81s, 16821 out), fix:camera (haiku, 27s, 5315 out), fix:words (haiku, 5s, 481 out)
Faults first draft: 8
- map.json: corridor door is narrower than 110 (100x120)
- map.json: room lab is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room power is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room engine is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room store is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- shots.json: the view centre moves faster than 1500 units/s between t=12 and 12.5
- shots.json: at t=11.3 red at (463,1223) is not followed (view (1089,1717) zoom 0.92; from 8.5 to 12 red on screen, zoom 0.8 or more)
- words.json: label "BLUE IS DOWN" (y 150) covers green at t=11.9 (he is at screen y 196)
Faults made: 0
Faults right after the map was moved: 7
- route.json: red moves 775 units/s between t=1 and t=1.294 (max 500)
- route.json: blue moves 627 units/s between t=1 and t=1.768 (max 500)
- route.json: red touches the shut door at t=11.5 at (1359,1877) (shut 9..12.5; door x 1100..1340, y 1850..1990)
- route.json: yellow touches the shut door at t=12.2 at (1071,1921) (shut 9..12.5; door x 1100..1340, y 1850..1990)
- route.json: purple touches the shut door at t=9.0 at (1070,1900) (shut 9..12.5; door x 1100..1340, y 1850..1990)
- words.json: label "BLUE IS DOWN" (y 300) covers green at t=10.6 (he is at screen y 222)
- words.json: label "BODY FOUND" (y 150) covers green at t=14.9 (he is at screen y 207)
Faults after the fix: 1
- words.json: label "BODY FOUND" (y 150) covers green at t=14.9 (he is at screen y 207)
Manager's last look: OK
Looked again in the fix: map, route, words, route, camera, words
