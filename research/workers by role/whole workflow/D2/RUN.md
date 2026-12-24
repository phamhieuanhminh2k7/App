# D2: Haiku roles; no job managers; code joins; Sonnet manager of the whole

- calls 21, $0.0672, 362 s on the clock (code checks included)
- faults code found at the end: 0
- tries beyond the first: {'pauses': 2, 'people': 2, 'labels': 3}
- manager of the whole: {"ok": false, "score": 6, "role": "lines", "change": "Rewrite line 13 as a clear payoff to line 1's riddle, for example \"Only part is there, but with these protections, Mia has no reason to run.\", keeping the total at 130 to 148 words.", "worst": "The last line, \"A bank run is panic and insurance plus a central bank removes the reason\", is garbled, sounds at first as if a bank run is insurance, and never answers the opening question."} (its repair made things worse and was undone)
- fix1: 7 calls, $0.0061, 105.0 s, looked: fix:stress, fix:breaks, fix:emph, fix:beats, fix:people, fix:money, fix-repair:pauses; changed: money, people; length 59.81 s; new faults 1
- fix2: 0 calls, $0, 25.5 s, looked: code only; changed: nothing by a model; length 60.01 s; new faults 0
- fix3: 1 calls, $0.0002, 40.5 s, looked: fix:pace; changed: pace; length 62.13 s; new faults 0

Every call is in ledger.jsonl; prompts and answers in raw/.
