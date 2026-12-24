# E1: Sonnet writes script and picture plan; Haiku draws and marks; code owns time, pauses, subtitles

- calls 22, $0.1089, 343 s on the clock (code checks included)
- faults code found at the end: 2
- tries beyond the first: {'bank': 4, 'labels': 4, 'money': 4, 'people': 2}
- manager of the whole: {"ok": false, "score": 6, "role": "labels", "change": "Remove the 'DEPOSIT INSURANCE' label before 'CENTRAL BANK' appears at second 50.4, so the two titles never overlap.", "worst": "At line 12 the 'CENTRAL BANK' title is drawn over 'DEPOSIT INSURANCE', making the protection payoff unreadable."}
- fix1: 7 calls, $0.0162, 147.3 s, looked: fix:stress, fix:beats, fix:labels, fix:people, fix:money, fix-repair:pauses, fix-repair:people; changed: labels, money, people; length 59.95 s; new faults 8
- fix2: 0 calls, $0, 19.4 s, looked: code only; changed: nothing by a model; length 60.83 s; new faults 0
- fix3: 1 calls, $0.0002, 33.9 s, looked: fix:pace; changed: pace; length 62.57 s; new faults 0

Every call is in ledger.jsonl; prompts and answers in raw/.
