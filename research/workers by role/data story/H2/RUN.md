# Run H2: roles: narrator -> charts + titles (by what is on screen)

Manager: haiku; last look: onfault
- making: 8 calls, $0.0094, 125 s on the clock (runs side by side share 7 slots), manager $0.0028
- the fix: 6 calls, $0.0061, 50 s on the clock (runs side by side share 7 slots), manager $0.0003
- faults at first join: 1
  - kit: 10.7-10.7 s: '56%' stands for only 0.2 s
- faults at the end: 1
  - kit: 10.7-10.7 s: '56%' stands for only 0.2 s
- faults after the fix: 2
  - sync: the pen reaches 2020 on the words 'twenty', which say neither the year nor Norway's value 75
  - kit: 10.6-10.6 s: '56%' stands for only 0.3 s
- fix went first to narrator; code said look again: charts, titles; files changed: narrator, charts, titles
- manager's last look asked charts: Hold the Norway 2019 pen stop (56%) on screen for the full time the narrator says "twenty nineteen" instead of the current 0.2 s at 10.7 s. Re-check that the line chart's stops match the narration timing.
