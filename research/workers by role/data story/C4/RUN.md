# Run C4: roles: narrator -> charts + titles (by what is on screen)

Manager: sonnet; last look: always
- making: 10 calls, $0.0351, 157 s on the clock (runs side by side share 7 slots), manager $0.0244
- the fix: 5 calls, $0.0095, 86 s on the clock (runs side by side share 7 slots), manager $0.0019
- faults at first join: 7
  - lines: line 2 has digits; numbers are written as words
  - lines: line 3 has digits; numbers are written as words
  - lines: line 4 has digits; numbers are written as words
  - order: 3 line charts (one, held with "same")
  - sync: the line chart's pen stops on fewer than 2 words
  - sync: the bar nor.2025 rises on 'Then', which does not say 97
  - early: title of beat 3 tells 75 before the voice says it
- faults at the end: 1
  - kit: 11.8 s: the voice says 'two thousand twenty five' (line 4) and 2025 is not on the screen within a second
- faults after the fix: 3
  - order: 2 line charts (one, held with "same")
  - sync: the line chart's pen stops on fewer than 2 words
  - kit: beat 5: "on": 'ninety-seven' (the bar Norway) is not said while this picture stands (15.3 to 21.7 s); it is said at 0.3, 13.9 s
- fix went first to narrator; code said look again: charts; files changed: narrator, charts
- manager's last look asked titles: Remove the number from the line 2 title (for example "*Norway*, 2011"), because it shows 1.4% about two seconds before the voice says it. Do the same for the line 4 title ("*Norway*, 2025"), which shows 97% before that line says it.
