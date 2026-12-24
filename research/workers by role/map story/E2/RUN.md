# Run E2
by kind of knowledge: geographer + timekeeper, then cameraman + drawer; Sonnet manager.

- Calls 9, $0.0436 (manager $0.0260), 3.5 minutes. Largest prompt 5887 tokens.
- Faults found by code: first join 19, after sending faults back 18, final 11. Sent back: {'cameraman': 8, 'drawer': 11}
- Manager look: {"ok": false, "role": "cameraman", "change": "Fix cues: @In#2 and @In#3 fire too early; cue S4 and S5 moves on November and April. Never overlap moves. Start on Lisbon with its dot in view. During S2 show Lisbon and Calicut, both on the visible globe, inside the edges. During S3 frame Africa and the Atlantic swing, moving slowly. Keep Cape, Malindi and line tip above y 1150."}
- Fix ("show the Cape closer"): $0.0107, 121 s, looked again: ['geographer', 'cameraman', 'drawer', 'cameraman', 'drawer']; change made: NO; faults 11 -> 20.
- Free code tidy afterwards (names' side and end, no model): 11 -> 7.
- Result: `film final.json`; faults: `faults final.json`; after the fix: `film fixed.json`; every call: `ledger.jsonl`, `prompts/`, `files/`.
