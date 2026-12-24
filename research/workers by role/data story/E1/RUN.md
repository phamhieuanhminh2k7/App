# Run E1: roles in a chain: facts -> narrator -> charts -> titles

Manager: sonnet; last look: always
- making: 11 calls, $0.0419, 120 s on the clock (runs side by side share 7 slots), manager $0.0306
- the fix: 6 calls, $0.0066, 53 s on the clock (runs side by side share 7 slots), manager $0.0019
- faults at first join: 12
  - lines: line 1 has digits; numbers are written as words
  - lines: line 2 has digits; numbers are written as words
  - lines: line 3 has digits; numbers are written as words
  - lines: line 4 has digits; numbers are written as words
  - lines: line 4 has 1.9 words a second (2 to 3.5)
  - lines: line 5 has digits; numbers are written as words
  - sync: the pen reaches 2019 on the words '56', which say neither the year nor Norway's value 56
  - sync: the pen reaches 2025 on the words 'nearly all', which say neither the year nor Norway's value 97
  - sync: the bar nor.2025 rises on 'Norway', which does not say 97
  - sync: the bar chn.2025 rises on '53', which does not say 53
  - sync: the bar wrl.2025 rises on '25', which does not say 25
  - sync: beat 1: the number lights up on '97', which does not say it
- faults at the end: 1
  - sync: the bar nor.2025 rises on 'Norway', which does not say 97
- faults after the fix: 1
  - sync: the bar nor.2025 rises on 'Norway', which does not say 97
- fix went first to facts; code said look again: charts, titles; files changed: facts, narrator, charts, titles
- manager's last look asked titles: Put 2025 in the titles for lines 4 and 5 (for example "2025: *Norway* leads,\nChina is far behind" and "2025: the world is\nfurther behind still"), because the voice says the year and the columns chart never shows it.
