# Run D1
5 small roles side by side, sheet only, code writes the route timing; Sonnet manager.

- Calls 13, $0.0431 (manager $0.0264), 2.4 minutes. Largest prompt 4235 tokens.
- Faults found by code: first join 12, after sending faults back 9, final 8. Sent back: {'distance': 1, 'names': 1, 'stops': 6, 'camera': 3, 'route': 1}
- Manager look: {"ok": false, "role": "camera", "change": "Reframe so every dot and label stays inside x 40-1040, y 180-1150 while visible (Lisbon 10.9 s, Atlantic 11.0 s, Cape 13.2-13.8 s, Malindi 17.5-19.0 s, India paint 19.8 s). Keep the Lisbon dot clear of the km label at 4.0 s. Make something mapped visible from 0.0 s."}
- Fix ("show the Cape closer"): $0.0096, 86 s, looked again: ['camera', 'camera', 'stops']; change made: yes; faults 8 -> 6.
- Free code tidy afterwards (names' side and end, no model): 8 -> 5.
- Result: `film final.json`; faults: `faults final.json`; after the fix: `film fixed.json`; every call: `ledger.jsonl`, `prompts/`, `files/`.
