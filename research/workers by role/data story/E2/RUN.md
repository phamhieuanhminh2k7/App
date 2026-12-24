# Run E2: roles in a chain: facts -> narrator -> charts -> titles

Manager: sonnet; last look: always
- making: 12 calls, $0.0421, 130 s on the clock (runs side by side share 7 slots), manager $0.0288
- the fix: 6 calls, $0.0079, 65 s on the clock (runs side by side share 7 slots), manager $0.0019
- faults at first join: 6
  - lines: line 2 has digits; numbers are written as words
  - lines: line 3 has digits; numbers are written as words
  - lines: line 4 has digits; numbers are written as words
  - sync: the bar nor.2025 does not rise on a word
  - sync: beat 1: the number lights up on 'Nearly every', which does not say it
  - kit: 7.1-7.1 s: '56%' stands for only 0.4 s
- faults at the end: 4
  - sync: the bar nor.2025 rises on 'twenty-twenty-five', which does not say 97
  - sync: beat 1: the number lights up on 'Nearly every', which does not say it
  - kit: 10.0 s: the voice says 'twenty twenty' (line 3) and 2020 is not on the screen within a second
  - kit: 14.9 s: the voice says 'twenty twenty five' (line 4) and 2025 is not on the screen within a second
- faults after the fix: 2
  - sync: the bar nor.2025 does not rise on a word
  - kit: 0.0-4.2 s: nothing changes for 4.2 s
- fix went first to facts; code said look again: charts; files changed: facts, narrator, charts, titles
- manager's last look asked titles: Replace line 3's title, "Norway in 2020 and up", which is garbled and shows 2020 before the voice says it, with a number-free one such as "*Norway* soars\nshare of new cars sold". Also remove "2025" from line 4's title, since the voice only says the year at the end of that line.
