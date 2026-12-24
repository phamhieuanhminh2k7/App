# Run F3: C plus: code sends a missing spoken number to the narrator, and a code-written rule about spoken numbers

Manager: sonnet; last look: always
- making: 8 calls, $0.0410, 158 s on the clock (runs side by side share 7 slots), manager $0.0317
- the fix: 4 calls, $0.0069, 60 s on the clock (runs side by side share 7 slots), manager $0.0026
- faults at first join: 4
  - kit: 0.3 s: the voice says 'twenty twenty five' (line 1) and 2025 is not on the screen within a second
  - kit: 12.7 s: the voice says 'twenty twenty five' (line 4) and 2025 is not on the screen within a second
  - kit: 16.3 s: the voice says 'twenty twenty five' (line 5) and 2025 is not on the screen within a second
  - kit: 16.6 s: the voice says 'twenty five' (line 5) and 25 is not on the screen within a second
- faults at the end: 1
  - kit: 16.6 s: the voice says 'twenty five' (line 5) and 25 is not on the screen within a second
- faults after the fix: 1
  - kit: 16.6 s: the voice says 'twenty five' (line 5) and 25 is not on the screen within a second
- fix went first to narrator; code said look again: charts; files changed: narrator, charts
