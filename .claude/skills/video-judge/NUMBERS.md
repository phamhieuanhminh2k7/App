# video-judge: the measured numbers (2026-12-18, meme Short "meme 3", 21 s; records in cache/formats-test/judge/)

| Pair (a = flagship) | fps | Sonnet (both orders) | Opus | Haiku | Right answer |
|---|---|---|---|---|---|
| flagship vs crew, no input given | 2 | tie / split | - | split / split | a |
| flagship vs crew, input given, run 1 | 2 | a | - | a | a |
| same pair again | 2 | a | - | split | a |
| same pair, Opus | 2 | - | a | - | a |
| crop off target 3 s (words cut at the edge) | 2 | a (2 of 2 runs) | - | a (2 of 2) | a |
| caption covered 6 s | 2 | a (2 of 2) | - | split (2 of 2) | a |
| dull 3 s hold cut out | 2 | b (both runs) | - | split | b is fair |
| key beat cut out ("O YELLOW" setup) | 2 | split | a | - | a |
| identical copy | 2 | tie | - | - | tie |
| flagship vs crew | 1 | split | - | split | a |
| crop off target | 1 | a | - | split | a |
| dull hold cut | 1 | split | - | tie | - |

Cost of one pair (two orders, one judge, 21 s video = 2 x 2 sheets): Sonnet $0.09-0.10, Opus $0.18, Haiku $0.005.
The same pair again costs a quarter (the sheets are read from the cache): $0.02.
A 35 s video is 3 sheets: about 1.4x the cost. At 1 frame a second Sonnet costs $0.06 a pair and its verdicts flip.

Reading: with the input, Sonnet both orders caught every picture fault (crop, caption) and preferred the flagship over round 1's
crew twice; it did not catch a missing story beat (it prefers the shorter video). Opus caught it. Haiku flips with the order.
