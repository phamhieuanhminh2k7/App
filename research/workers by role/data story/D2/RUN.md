# Run D2: roles: narrator -> number, linechart, columns, timing, titles (by kind of knowledge, read only the sheet and the narration)

Manager: sonnet; last look: always
- making: 10 calls, $0.0400, 61 s on the clock (runs side by side share 7 slots), manager $0.0338
- the fix: 5 calls, $0.0059, 48 s on the clock (runs side by side share 7 slots), manager $0.0026
- faults at first join: 3
  - lines: line 2 has digits; numbers are written as words
  - lines: line 3 has digits; numbers are written as words
  - sync: beat 1: the number lights up on 'almost every', which does not say it
- faults at the end: 1
  - sync: beat 1: the number lights up on 'almost every', which does not say it
- faults after the fix: 1
  - kit: beat 1: "on": 'ninety-seven' (say) is not said while this picture stands (0.0 to 3.9 s); it is said at 11.1, 13.6 s
- fix went first to narrator; code said look again: linechart, timing; files changed: narrator, linechart, timing
- manager's last look asked titles: Line 3's title, "The surge: *Norway* / nearly all new cars", has no verb and reads as broken. Replace it with a clear phrase with no numbers, such as "Then *Norway*'s\nshare surges".
