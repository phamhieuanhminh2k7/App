# Run C3n
as C, Sonnet sheet, no manager look at the end.

- Calls 7, $0.0333 (manager $0.0166), 3.1 minutes. Largest prompt 5239 tokens.
- Faults found by code: first join 14, after sending faults back 10, final 10. Sent back: {'marks': 10, 'camera': 3, 'route': 1}
- Manager look: {}
- Fix ("show the Cape closer"): $0.0060, 85 s, looked again: ['camera', 'marks', 'camera']; change made: yes; faults 10 -> 10.
- Free code tidy afterwards (names' side and end, no model): 10 -> 6.
- Result: `film final.json`; faults: `faults final.json`; after the fix: `film fixed.json`; every call: `ledger.jsonl`, `prompts/`, `files/`.
