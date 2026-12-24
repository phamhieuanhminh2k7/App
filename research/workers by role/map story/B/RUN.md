# Run B
Haiku alone, one call + one repair call.

- Calls 2, $0.0214 (manager $0.0000), 3.2 minutes. Largest prompt 6741 tokens.
- Faults found by code: first join 18, after sending faults back 15, final 15.
- Manager look: none
- Fix ("show the Cape closer"): $0.0014, 22 s, looked again: ['alone']; change made: NO; faults 15 -> 15.
- Free code tidy afterwards (names' side and end, no model): 15 -> 12.
- Result: `film final.json`; faults: `faults final.json`; after the fix: `film fixed.json`; every call: `ledger.jsonl`, `prompts/`, `files/`.
