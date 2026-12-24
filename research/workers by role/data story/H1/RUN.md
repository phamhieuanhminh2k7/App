# Run H1: roles: narrator -> charts + titles (by what is on screen)

Manager: haiku; last look: onfault
- making: 9 calls, $0.0133, 148 s on the clock (runs side by side share 7 slots), manager $0.0034
- the fix: 4 calls, $0.0030, 46 s on the clock (runs side by side share 7 slots), manager $0.0002
- faults at first join: 4
  - order: 2 line charts (one, held with "same")
  - sync: the line chart's pen stops on fewer than 2 words
  - kit: 12.6 s: the voice says 'twenty twenty five' (line 4) and 2025 is not on the screen within a second
  - kit: 0.8-4.8 s: nothing changes for 4.0 s
- faults at the end: 1
  - kit: 0.8-4.8 s: nothing changes for 4.0 s
- faults after the fix: 2
  - sync: the line chart's pen stops on fewer than 2 words
  - kit: 0.8-4.8 s: nothing changes for 4.0 s
- fix went first to narrator; code said look again: charts; files changed: narrator, charts
- manager's last look asked charts: Make the Norway 97 number on the line 1 screen move during 0.8 to 4.8 s, for example by counting up from 0 to 97 as the narrator speaks, so the screen doesn't sit still for 4 seconds.
