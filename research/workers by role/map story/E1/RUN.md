# Run E1
by kind of knowledge: geographer + timekeeper, then cameraman + drawer; Sonnet manager.

- Calls 9, $0.0562 (manager $0.0298), 4.1 minutes. Largest prompt 6381 tokens.
- Faults found by code: first join 17, after sending faults back 13, final 10. Sent back: {'cameraman': 8, 'drawer': 9}
- Manager look: {"ok": false, "role": "cameraman", "change": "Keep the ship and dot names inside x 40-1040, y 180-1150 throughout, especially Cape, Malindi, Lisbon and Calicut; widen or recentre views. Start a camera move within S3 (6.9-9.9 s) following the Atlantic swing. Lengthen the take near 11.2 s. Have Lisbon in view from 0.0 with an opening move."}
- Fix ("show the Cape closer"): $0.0051, 22 s, looked again: ['geographer']; change made: NO; faults 10 -> 10.
- Free code tidy afterwards (names' side and end, no model): 10 -> 4.
- Result: `film final.json`; faults: `faults final.json`; after the fix: `film fixed.json`; every call: `ledger.jsonl`, `prompts/`, `files/`.
