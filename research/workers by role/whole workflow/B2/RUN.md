# B2: Haiku roles; Sonnet job managers; Sonnet manager of the whole

- calls 43, $0.1530, 427 s on the clock (code checks included)
- faults code found at the end: 2
- tries beyond the first: {'pauses': 3, 'people': 2, 'bank': 3, 'labels': 3, 'money': 3}
- manager of the whole: {"ok": false, "score": 5, "role": "labels", "change": "Fade out each label (100, 90, RUMOUR, NEWS) when its own sentence ends, and place 100 and 90 apart, so that no later text such as FAILS, LIMIT, CENTRAL BANK or SAFE is drawn over an old one.", "worst": "Old labels stay on screen and pile under later ones, so the collapse and the protection payoff are unreadable, and the bank event of the opening riddle is also reported as never drawn."}
- fix1: 8 calls, $0.0091, 134.9 s, looked: fix:emph, fix:breaks, fix:stress, fix:beats, fix:labels, fix:money, fix-repair:breaks, fix-repair:pauses; changed: labels, money; length 62.95 s; new faults 1
- fix2: 0 calls, $0, 22.6 s, looked: code only; changed: nothing by a model; length 59.99 s; new faults 0
- fix3: 1 calls, $0.0002, 38.8 s, looked: fix:pace; changed: pace; length 61.9 s; new faults 0

Every call is in ledger.jsonl; prompts and answers in raw/.
