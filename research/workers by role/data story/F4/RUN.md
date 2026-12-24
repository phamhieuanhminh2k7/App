# Run F4: C plus: code sends a missing spoken number to the narrator, and a code-written rule about spoken numbers

Manager: haiku; last look: onfault
- making: 10 calls, $0.0129, 191 s on the clock (runs side by side share 7 slots), manager $0.0027
- the fix: 6 calls, $0.0059, 73 s on the clock (runs side by side share 7 slots), manager $0.0005
- faults at first join: 4
  - order: 2 line charts (one, held with "same")
  - sync: the line chart's pen stops on fewer than 2 words
  - kit: 13.9 s: the voice says 'twenty twenty five' (line 4) and 2025 is not on the screen within a second
  - kit: 0.8-5.2 s: nothing changes for 4.4 s
- faults at the end: 3
  - sync: the pen reaches 2011 on the words 'four', which say neither the year nor Norway's value 1.4
  - kit: 13.9 s: the voice says 'twenty twenty five' (line 4) and 2025 is not on the screen within a second
  - kit: 0.8-5.2 s: nothing changes for 4.4 s
- faults after the fix: 1
  - kit: 0.8-5.2 s: nothing changes for 4.4 s
- fix went first to titles; code said look again: charts; files changed: narrator, charts, titles
- manager's last look asked charts: The line chart must show the value 1.4 for 2011 on screen when the voice says 'four' at 8.4 s, and the columns chart must show the year 2025 as a visible label when the voice says 'twenty twenty-five' at 13.9 s. The line-1 number picture also needs a visible change during 0.8 to 5.2 s so the screen is not static for 4.4 s.
