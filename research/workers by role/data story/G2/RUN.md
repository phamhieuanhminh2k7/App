# Run G2: F with a sheet written once by hand, no manager call at all

Manager: none
- making: 6 calls, $0.0075, 115 s on the clock (runs side by side share 7 slots), manager $0.0000
- the fix: 3 calls, $0.0033, 60 s on the clock (runs side by side share 7 slots), manager $0.0000
- faults at first join: 2
  - kit: 8.4-8.4 s: '56%' stands for only 0.3 s
  - kit: 12.3 s: the voice says 'twenty twenty five' (line 4) and 2025 is not on the screen within a second
- faults at the end: 2
  - order: 2 line charts (one, held with "same")
  - sync: the line chart's pen stops on fewer than 2 words
- faults after the fix: 1
  - kit: 8.3-8.3 s: '56%' stands for only 0.4 s
- fix went first to narrator; code said look again: charts; files changed: narrator, charts
