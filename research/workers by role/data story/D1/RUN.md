# Run D1: roles: narrator -> number, linechart, columns, timing, titles (by kind of knowledge, read only the sheet and the narration)

Manager: sonnet; last look: always
- making: 13 calls, $0.0379, 85 s on the clock (runs side by side share 7 slots), manager $0.0271
- the fix: 6 calls, $0.0085, 77 s on the clock (runs side by side share 7 slots), manager $0.0027
- faults at first join: 5
  - sync: the pen reaches 2025 on the words 'nearly all', which say neither the year nor Norway's value 97
  - sync: the bar nor.2025 rises on 'Others', which does not say 97
  - sync: the bar chn.2025 rises on 'China', which does not say 53
  - sync: the bar wrl.2025 rises on 'the world', which does not say 25
  - kit: beat 5: "picture" needs a kind: number, hundred, columns, line, race, times, part, words (or "same")
- faults at the end: 5
  - sync: the pen reaches 2025 on the words 'nearly all', which say neither the year nor Norway's value 97
  - sync: the bar nor.2025 rises on 'Others', which does not say 97
  - kit: beat 2: "on": 'nearly all' (the pen at 2025) is not said while this picture stands (4.0 to 12.4 s); it is not said at all: copy the words exactly from the script
  - kit: beat 4: "on": 'Others' (the bar Norway) is not said while this picture stands (12.4 to 16.8 s); it is not said at all: copy the words exactly from the script
  - kit: beat 5: "picture" needs a kind: number, hundred, columns, line, race, times, part, words (or "same")
- faults after the fix: 0
- fix went first to narrator; code said look again: linechart, timing; files changed: narrator, linechart, columns, timing
- manager's last look asked narrator: Replace "nearly all" in line 3 and "Others" in line 4 with wording that says Norway's "ninety-seven" as the pen reaches 2025 and as Norway's bar rises, keeping each line within 2 to 3.5 words a second. Delete "No new numbers." from line 5, which sounds like a production note, and end on a plain closing sentence about Norway's lead.
