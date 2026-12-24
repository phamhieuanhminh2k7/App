# Run C3: roles: narrator -> charts + titles (by what is on screen)

Manager: sonnet; last look: always
- making: 7 calls, $0.0368, 108 s on the clock (runs side by side share 7 slots), manager $0.0310
- the fix: 3 calls, $0.0040, 31 s on the clock (runs side by side share 7 slots), manager $0.0019
- faults at first join: 2
  - lines: line 2 has digits; numbers are written as words
  - lines: line 3 has digits; numbers are written as words
- faults at the end: 0
- faults after the fix: 0
- fix went first to narrator; code said look again: charts; files changed: narrator, charts
- manager's last look asked charts: In the line chart, give the 2011 stop "on": "one-point-four" and "keep": true, so that 1.4% for 2011 is on screen when the narrator says it, like the other stops.
