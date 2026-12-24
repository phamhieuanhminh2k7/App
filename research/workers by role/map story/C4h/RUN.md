# Run C4h
as C, the manager is Haiku.

- Calls 9, $0.0185 (manager $0.0036), 3.7 minutes. Largest prompt 4804 tokens.
- Faults found by code: first join 12, after sending faults back 7, final 9. Sent back: {'marks': 7, 'camera': 4, 'route': 1}
- Manager look: {"ok": false, "role": "marks", "change": "Move the Lisbon, Cape of Good Hope and Malindi dots and their names inside x 40-1040 and y 180-1150, so none is cut off at the picture edge. Keep every label clear of the subtitle band y 1180-1320, and keep labels off each other."}
- Fix ("show the Cape closer"): $0.0067, 110 s, looked again: ['camera', 'marks', 'camera', 'marks']; change made: yes; faults 9 -> 9.
- Free code tidy afterwards (names' side and end, no model): 9 -> 3.
- Result: `film final.json`; faults: `faults final.json`; after the fix: `film fixed.json`; every call: `ledger.jsonl`, `prompts/`, `files/`.
