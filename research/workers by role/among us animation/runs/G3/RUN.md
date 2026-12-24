# Run G3: roles write meaning (rooms, times, who goes where), code does the geometry
Order: the first one (kit/ORDER.md)
Making: 9 calls, $0.0573, 99 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 29s, 3267 out), map (haiku, 5s, 353 out), look (haiku, 10s, 2227 out), story (haiku, 3s, 249 out), route (haiku, 19s, 3929 out), camera (haiku, 3s, 272 out), words (haiku, 2s, 142 out), repair:map (haiku, 14s, 2794 out), manager:read (sonnet, 5s, 241 out)
Fix: 1 calls, $0.0035, 32 s on the clock (shared with other runs). Calls: fix:map (haiku, 32s, 6037 out)
Faults first draft: 4
- map.json: room lab is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room power is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room engine is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room store is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
Faults made: 0
Faults right after the map was moved: 0
Faults after the fix: 0
Manager's last look: OK
Looked again in the fix: map
