# C2: Haiku roles; Haiku job managers; Sonnet manager of the whole

- calls 39, $0.0669, 415 s on the clock (code checks included)
- faults code found at the end: 3
- tries beyond the first: {'lines': 2, 'stress': 2, 'pauses': 2, 'people': 3, 'money': 3}
- manager of the whole: {"ok": false, "score": 6, "role": "people", "change": "Draw the crowd as a clearly visible group that grows from two at the counter (line 3) to a long queue of several figures filling the street in front of the bank (lines 7 to 9), then disperses in line 13, instead of small slivers at the right edge.", "worst": "The run itself is barely shown: the \"people\" group is never drawn and the queue sits in a narrow strip at x 973 to 1049, so the lines about others joining the queue have almost nothing to see."}
- fix1: 7 calls, $0.0064, 107.8 s, looked: fix:breaks, fix:stress, fix:emph, fix:beats, fix:people, fix:money, fix-repair:pauses; changed: money, people; length 60.07 s; new faults 2
- fix2: 0 calls, $0, 23.8 s, looked: code only; changed: nothing by a model; length 59.97 s; new faults 0
- fix3: 1 calls, $0.0004, 29.0 s, looked: fix:pace; changed: pace; length 61.5 s; new faults 1

Every call is in ledger.jsonl; prompts and answers in raw/.
