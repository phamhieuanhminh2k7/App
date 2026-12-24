# Run o2-H1: C with a Haiku manager
Order: the harder one (kit/ORDER2.md)
Making: 10 calls, $0.0856, 870 s on the clock (shared with other runs). Calls: manager:sheet (haiku, 33s, 6389 out), map (haiku, 22s, 4731 out), story (haiku, 5s, 757 out), movement (haiku, 397s, 89501 out), show (haiku, 71s, 15598 out), repair:movement (haiku, 42s, 8581 out), repair:movement (haiku, 12s, 2462 out), manager:read (haiku, 9s, 1220 out), manager-asked:movement (haiku, 42s, 9100 out), repair:movement (haiku, 106s, 21430 out)
Fix: 5 calls, $0.0572, 490 s on the clock (shared with other runs). Calls: fix:map (haiku, 12s, 2177 out), fix:movement (haiku, 354s, 79116 out), fix:show (haiku, 60s, 12793 out), fix:movement (haiku, 39s, 8102 out), fix:show (haiku, 17s, 4148 out)
Faults first draft: 1
- paths.json: at the report t=16 yellow (800,1160) must be in power within 220 of the body (450,1250)
Faults made: 1
- paths.json: paths.json is not valid JSON: Unexpected non-whitespace character after JSON at position 1706 (line 9 column 1)
Faults right after the map was moved: 1
- paths.json: paths.json is not valid JSON: Unexpected non-whitespace character after JSON at position 1706 (line 9 column 1)
Faults after the fix: 1
- words.json: label "BLUE WAS KILLED" (y 150) covers yellow at t=13.2 (he is at screen y 102)
Manager's last look: ROLE movement: at t=16 move yellow into power, e.g. key (600,1200) at t=16 (within 158 of the body at 450,1250), reached from (795,1160) through the corridor, so he is inside power at the report.
Looked again in the fix: map, movement, show, movement, show
