# Run F1: C plus: code sends a missing spoken number to the narrator, and a code-written rule about spoken numbers

Manager: sonnet; last look: always
- making: 9 calls, $0.0434, 176 s on the clock (runs side by side share 7 slots), manager $0.0352
- the fix: 4 calls, $0.0059, 56 s on the clock (runs side by side share 7 slots), manager $0.0024
- faults at first join: 2
  - kit: 11.6 s: the voice says 'twenty twenty' (line 3) and 2020 is not on the screen within a second
  - kit: 14.3 s: the voice says 'twenty twenty five' (line 4) and 2025 is not on the screen within a second
- faults at the end: 2
  - kit: 11.6 s: the voice says 'twenty twenty' (line 3) and 2020 is not on the screen within a second
  - kit: 14.3 s: the voice says 'twenty twenty five' (line 4) and 2025 is not on the screen within a second
- faults after the fix: 0
- fix went first to narrator; code said look again: charts; files changed: narrator, charts, titles
- manager's last look asked titles: Rewrite the titles for lines 3 and 4 in correct English with no years, since line 3's title shows 2019 and 2020 before the voice says them and line 4's ("far ahead, 2025 of China and the world") is garbled. For example, "*Norway* keeps climbing" and "*Norway* is far ahead of
China and the world".
