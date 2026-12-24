# D1: Haiku roles; no job managers; code joins; Sonnet manager of the whole

- calls 24, $0.0660, 300 s on the clock (code checks included)
- faults code found at the end: 2
- tries beyond the first: {'pauses': 2, 'people': 2, 'money': 2, 'labels': 3, 'breaks': 3}
- manager of the whole: {"ok": false, "score": 6, "role": "labels", "change": "Draw ev_14, a large \"BANK RUN\" headline flashing on a screen at about 35.8s inside g.at({ id: \"ev_14\" }, ...), and raise the \"the bank may fail\" bubble text to at least 44.", "worst": "Line 8, \"The queue itself becomes news\", shows nothing at all: the headline is never drawn, so the paper-flip sound plays over no event."}
- fix1: 7 calls, $0.0096, 162.7 s, looked: fix:emph, fix:breaks, fix:stress, fix:beats, fix:money, fix:people, fix-repair:people; changed: money, people; length 60.48 s; new faults 0
- fix2: 0 calls, $0, 62.4 s, looked: code only; changed: nothing by a model; length 60.1 s; new faults 0
- fix3: 1 calls, $0.0002, 47.9 s, looked: fix:pace; changed: pace; length 62.35 s; new faults 0

Every call is in ledger.jsonl; prompts and answers in raw/.
