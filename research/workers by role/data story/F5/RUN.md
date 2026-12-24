# Run F5: C plus: code sends a missing spoken number to the narrator, and a code-written rule about spoken numbers

Manager: haiku; last look: onfault
- making: 10 calls, $0.0146, 197 s on the clock (runs side by side share 7 slots), manager $0.0039
- faults at first join: 1
  - kit: 0.5 s: the voice says 'twenty twenty five' (line 1) and 2025 is not on the screen within a second
- faults at the end: 1
  - kit: 0.5 s: the voice says 'twenty twenty five' (line 1) and 2025 is not on the screen within a second
- manager's last look asked charts: The line chart's pen must reach 2011 only when the narrator says 'one point four' (the value 1.4), not on 'point four', and the chart must show 1.4 at that moment. The columns chart and the line chart must also show the number being said within a second of the narrator saying it, including 'four' at 8.1 s.
