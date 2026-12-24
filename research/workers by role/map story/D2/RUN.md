# Run D2
5 small roles side by side, sheet only, code writes the route timing; Sonnet manager.

- Calls 12, $0.0492 (manager $0.0300), 3.8 minutes. Largest prompt 4346 tokens.
- Faults found by code: first join 16, after sending faults back 17, final 15. Sent back: {'camera': 4, 'distance': 1, 'names': 4, 'stops': 7}
- Manager look: {"ok": false, "role": "camera", "change": "Keep every spoken place and its label inside x 40-1040, y 180-1150. Widen or recentre S3 so the Atlantic and the route show. While following, keep the Cape, then Malindi, above y 1150 and clear of the edges. Frame S2 and S6 so the Calicut and India names aren't cut off at the right."}
- Fix ("show the Cape closer"): $0.0094, 110 s, looked again: ['camera', 'camera', 'stops']; change made: NO; faults 15 -> 20.
- Free code tidy afterwards (names' side and end, no model): 15 -> 8.
- Result: `film final.json`; faults: `faults final.json`; after the fix: `film fixed.json`; every call: `ledger.jsonl`, `prompts/`, `files/`.
