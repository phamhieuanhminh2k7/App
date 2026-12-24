# Run G3: F with a sheet written once by hand, no manager call at all

Manager: none
- making: 6 calls, $0.0061, 126 s on the clock (runs side by side share 7 slots), manager $0.0000
- the fix: 3 calls, $0.0037, 57 s on the clock (runs side by side share 7 slots), manager $0.0000
- faults at first join: 2
  - kit: 8.4-8.4 s: '56%' stands for only 0.3 s
  - kit: 12.3 s: the voice says 'twenty twenty five' (line 4) and 2025 is not on the screen within a second
- faults at the end: 1
  - kit: 8.4-8.4 s: '56%' stands for only 0.3 s
- faults after the fix: 2
  - sync: the line chart's pen stops on fewer than 2 words
  - kit: 8.3 s: the voice says 'fifty six' (line 3) and 56 is not on the screen within a second
- fix went first to narrator; code said look again: charts; files changed: narrator, charts
