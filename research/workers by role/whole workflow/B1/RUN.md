# B1: Haiku roles; Sonnet job managers; Sonnet manager of the whole

- calls 37, $0.1532, 314 s on the clock (code checks included)
- faults code found at the end: 2
- tries beyond the first: {'pauses': 2, 'people': 2, 'labels': 3}
- manager of the whole: {"ok": false, "score": 6, "role": "labels", "change": "Draw ev_09 and ev_18 in the top band with g.at, so the word RUMOUR appears at 26.3 s as the paper-flip plays and INSURED UP TO A LIMIT appears at 51.3 s with the chime.", "worst": "The two labels are never drawn, so the rumour that starts the run and the insurance that ends it are not shown, and their sounds play over nothing."}
- fix1: 6 calls, $0.0049, 108.6 s, looked: fix:emph, fix:breaks, fix:stress, fix:beats, fix:money, fix-repair:pauses; changed: money; length 60.0 s; new faults 0
- fix2: 0 calls, $0, 62.9 s, looked: code only; changed: nothing by a model; length 59.96 s; new faults 0
- fix3: 1 calls, $0.0002, 49.4 s, looked: fix:pace; changed: pace; length 63.74 s; new faults 0

Every call is in ledger.jsonl; prompts and answers in raw/.
