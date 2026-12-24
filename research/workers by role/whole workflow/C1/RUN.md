# C1: Haiku roles; Haiku job managers; Sonnet manager of the whole

- calls 34, $0.0775, 420 s on the clock (code checks included)
- faults code found at the end: 0
- tries beyond the first: {'people': 2, 'bank': 2}
- manager of the whole: {"ok": false, "score": 6, "role": "money", "change": "Draw the money events at least three times larger (about 250 px or more), with big coin stacks marked 100, 10 and 90 in lines 2 and 3, and a clearly visible state shield and central bank cash pile with coins travelling to Mia and into the bank in lines 12 and 13.", "worst": "The key money moments, above all the 10/90 split and both protections, are drawn as tiny marks of about 50 to 90 px that a phone viewer will barely see, so the pictures do not show their sentences."} (its repair made things worse and was undone)
- fix1: 7 calls, $0.005, 147.6 s, looked: fix:emph, fix:breaks, fix:stress, fix:beats, fix:money, fix:people, fix-repair:pauses; changed: people; length 59.98 s; new faults 0
- fix2: 0 calls, $0, 35.3 s, looked: code only; changed: nothing by a model; length 60.02 s; new faults 0
- fix3: 1 calls, $0.0002, 45.7 s, looked: fix:pace; changed: pace; length 63.35 s; new faults 0

Every call is in ledger.jsonl; prompts and answers in raw/.
