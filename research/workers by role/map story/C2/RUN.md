# Run C2
3 big roles in a chain (route, then camera, then marks); Sonnet manager writes the sheet and looks once.

- Calls 9, $0.0480 (manager $0.0243), 4.5 minutes. Largest prompt 5252 tokens.
- Faults found by code: first join 16, after sending faults back 8, final 5. Sent back: {'marks': 11, 'camera': 4, 'route': 1}
- Manager look: {"ok": false, "role": "camera", "change": "Slow the swing into route-following (longer take, starting earlier, wider view) so it stays under 1.35 widths a second. Frame it so the Calicut, Africa and Atlantic words stay inside x 40-1040, y 180-1150 while visible, and the Cape dot and name stay above the subtitles or leave the picture quickly during the final move."}
- Fix ("show the Cape closer"): $0.0087, 95 s, looked again: ['camera', 'marks', 'marks', 'camera']; change made: yes; faults 5 -> 6.
- Free code tidy afterwards (names' side and end, no model): 5 -> 1.
- Result: `film final.json`; faults: `faults final.json`; after the fix: `film fixed.json`; every call: `ledger.jsonl`, `prompts/`, `files/`.
