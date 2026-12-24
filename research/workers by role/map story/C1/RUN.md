# Run C1
3 big roles in a chain (route, then camera, then marks); Sonnet manager writes the sheet and looks once.

- Calls 8, $0.0492 (manager $0.0312), 3.2 minutes. Largest prompt 5208 tokens.
- Faults found by code: first join 10, after sending faults back 9, final 5. Sent back: {'marks': 8, 'camera': 2}
- Manager look: {"ok": false, "role": "camera", "change": "Keep the ship in frame from 10 s. During S3\u2013S4, frame Lisbon, the Atlantic swing and the Cape, with all names inside x 40\u20131040, y 180\u20131150. As you move to Malindi, keep the Cape label above the subtitles or fully out of view. Keep Calicut uncut at 7.4 s."}
- Fix ("show the Cape closer"): $0.0104, 80 s, looked again: ['camera', 'marks', 'camera']; change made: yes; faults 5 -> 4.
- Free code tidy afterwards (names' side and end, no model): 5 -> 2.
- Result: `film final.json`; faults: `faults final.json`; after the fix: `film fixed.json`; every call: `ledger.jsonl`, `prompts/`, `files/`.
