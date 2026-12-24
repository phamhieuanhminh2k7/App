# Run F2: C plus: code sends a missing spoken number to the narrator, and a code-written rule about spoken numbers

Manager: sonnet; last look: always
- making: 6 calls, $0.0308, 139 s on the clock (runs side by side share 7 slots), manager $0.0235
- the fix: 5 calls, $0.0069, 57 s on the clock (runs side by side share 7 slots), manager $0.0026
- faults at first join: 3
  - order: 2 line charts (one, held with "same")
  - sync: the line chart's pen stops on fewer than 2 words
  - kit: beat 4: "on": 'twenty-five' is said 2 times here: say "line" or "nth"
- faults at the end: 0
- faults after the fix: 0
- fix went first to narrator; code said look again: charts, titles; files changed: narrator, charts, titles
