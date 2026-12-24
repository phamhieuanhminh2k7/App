# Haiku lab (24 December 2026): what Haiku 5.5 can be trusted with

## For the owner, in plain words
1. Copying, looking things up, small sums, keeping a sheet of facts, changing a file after a note: trust it (almost always 100%).
2. Writing small animation code: trust it WHEN the order says the formula and the before/after. A loose order: half fail.
3. It is not mainly load that breaks it. 8 figures or 128 bars at once were still 100% right.
4. But load costs: 8 figures in one worker cost 23 times one figure and took 70 s; 16 took 5 minutes and some never ended.
5. Your split (one worker per figure) is cheap and fast, and each figure is right. Together they walk into each other.
6. So roles work when they do not share space or time, or when code finds the clash and sends it back. That repair has limits.
7. It breaks a lone rule it could easily keep, because it answers without working it out. "Work it out step by step" cures that.
8. More rules did NOT make it worse here: with 20 rules it worked harder and kept 95 to 100%.
9. Code that names the fault plus one retry: 95%. Two retries: 100%. This costs less than any reviewer.
10. As a reviewer of a file against clear rules it found nearly every planted fault, like Sonnet, at a twelfth of the price.
11. It drifts when a tempting task comes BEFORE the facts. Put the facts first.
12. Creative answers repeat: the same call often begins the same way. An example in the order makes it worse.
13. Over 100,000 tokens the price jumps 5 times (checked). Keep every worker far below.
14. Most of what you pay is its hidden thinking, not the answer. "Effort low" cuts about a quarter with no loss seen.
15. Not tested: taste, looks, motion, sound. Everything here is what code can check.

6,860 calls, $6.63 at API prices. All through `tools/role_run.py`, thinking "off" unless said. Each script runs again with
`python "research/workers by role/haiku lab/<script>.py"` (`--rescore` scores the kept answers for free). Rates on 20 to 80
tries: read a difference under 10 to 15 points as nothing. All numbers are MEASURED unless marked (guess). "$" is per call.
Seconds were taken with 12 to 36 calls running at once, so a lone call is likely a little faster (guess).

## 1. Load (e1_load.py, e1f_repair.py)
Figures on a 10x8 map with walls, 10 steps, never two on a cell. 30 maps each.
| one worker holds | right | $ | s | tokens billed out |
|---|---|---|---|---|
| 1 figure | 100% | 0.00039 | 4 | 577 |
| 2 | 100% | 0.00095 | 8 | 1,676 |
| 4 | 100% | 0.0022 | 17 | 4,229 |
| 8 | 100% | 0.0092 | 69 | 18,110 |
| 16 | 83% (misses: no usable answer, 4 over 400 s) | 0.033 | 307 | 65,056 |

One figure with 0, 2, 4, 8 extra conditions: 100% (30 each, $0.0004 to 0.0005). 1 to 128 bars with two sums each: 100% (20 each, $0.0001 to 0.0026, 3 to 17 s).

The same maps, one worker PER figure (20 maps). Every single figure right: 100%. The joined set (no clash):
| figures | split, no talking | + code names the clash, 1 round | 2 rounds | 4 rounds | one after another, each sees the cells taken |
|---|---|---|---|---|---|
| 4 | 55% ($0.0016, 7 s) | 95% ($0.0020) | 95% | 95% | 95% ($0.0026, 28 s) |
| 8 | 0% ($0.0034, 9 s) | 50% ($0.0068) | 65% ($0.0078) | 65% ($0.0097) | 70% ($0.0078, 72 s) |
| 16 | 0% ($0.0065, 12 s) | 0% ($0.027) | 20% ($0.039) | 25% ($0.058) | 20% ($0.024, 200 s) |
One worker for all: 100% at 8 ($0.0092, 69 s), 83% at 16 ($0.033, 307 s). Likely reason for the stuck repairs (guess): the
later figure's goal or way is already taken and only moving the EARLIER figure would help, which nobody asks for.

## 2. The form of a file (e2_form.py, e2w_write.py)
READING 40 things x 4 facts, 6 questions, 40 tries: JSON list, JSON by name, table, CSV, sentences all 100%.
Tokens sent: CSV 1,378, table 1,712, JSON by name 2,169, sentences 2,171, JSON list 2,289. $0.0003 to 0.0004.
A 14x10 map as drawn grid, wall list, row list, sentences: "wall here?" 100%, walking 6 moves 99 to 100% (drawn grid $0.0006, others $0.0004).
WRITING 20 things, 30 tries each:
| form written | code reads all 100 values back | a second Haiku reads it | $ to write |
|---|---|---|---|
| CSV | 100% | 98% | 0.00027 |
| markdown table | 100% | 92% | 0.00043 |
| fixed lines (with one example line) | 100% | 100% | 0.00046 |
| JSON | 100% (no fences) | 100% | 0.00051 |
| free sentences | 0% | 100% | 0.00048 |
Coordinates read off a drawn grid: 100%. DRAWING the grid from coordinates: 83% (30 each).

## 3. Reading other roles (e3_read.py), 25 tries each
| files read (40 lines each) | whole files: right / $ / tokens in | only needed lines | joined by code |
|---|---|---|---|
| 1 | 100% / .0003 / 2,100 | 100% / .0002 / 930 | 100% / .0002 / 930 |
| 2 | 100% / .0005 / 3,500 | 100% / .0002 / 1,100 | 96% / .0002 / 990 |
| 4 | 100% / .0009 / 6,200 | 100% / .0003 / 1,400 | 100% / .0003 / 1,100 |
| 8 | 100% / .0016 / 11,800 | 100% / .0006 / 2,000 | 96% / .0005 / 1,400 |
No mistakes begin up to 8 files. Cutting the lines buys price (up to 8x when only one file matters), not rate.

## 4. The shared sheet (e4_sheet.py), 30 tries each, all six facts kept
| sheet | in system | message, sheet first | message, sheet AFTER the task |
|---|---|---|---|
| 200 words, plain / tempting task | 100% / 97% | 100% / 100% | 100% / 83% |
| 1,000 words | 100% / 100% | 100% / 100% | 100% / 97% |
| 5,000 words | 100% / 100% | 100% / 100% | 100% / 90% |
$0.0003 (200 words) to $0.0013 (5,000); 5 to 11 s. The fact lost: the walking speed the task played with.

## 5. The same call again (e5_repeat.py)
30 times: hook line 20 different (10 start alike); screen layout 14 different; "a funny move" 30 different but 14 begin
"a tiny janitor"; 4 colours: 8 identical. Strict task (captions, 5 rules, 10 tasks x 12): one call 62% right; at least one of
2: 79%, of 3: 87%, of 5: 93% (if tries were independent: 86, 95, 99%). Some tasks stay hard every time (one: 8%).

## 6. Catching faults (e6_check.py), 80 caption tasks with 5 rules
| way | all rules kept | $ per task | s |
|---|---|---|---|
| one call | 56% | 0.00025 | 8 |
| thinking switched on | 65% | 0.00027 | 9 |
| "check every rule before you answer" | 95% | 0.00043 | 9 |
| code names the fault, one retry | 95% | 0.00040 | 12 |
| code names the fault, two retries | 100% | 0.00041 | 13 |
| a second Haiku checks every answer | 98% (broke 0 of 45 good ones) | 0.00069 | 20 |

As a REVIEWER of a shot file, 4 rules, planted faults, 20 files each (e13_review.py):
| reviewer | faults found | $ per file |
|---|---|---|
| Haiku, 10 / 40 / 120 shots | 97% / 100% / 94%, no false alarms | 0.0003 / 0.0007 / 0.0018 |
| Haiku, one per rule, 40 / 120 shots | 100% / 100% (0.2 false alarms a file at 120) | 0.0017 / 0.0043 |
| Sonnet, 40 shots | 100% | 0.0086 |

## 7. Long answers (e7_length.py), 20 tries each
| lines in one answer | each line stands alone: right | each line needs the one before: right | $ (second kind) | s |
|---|---|---|---|---|
| 50 | 100% | 100% | 0.0006 | 7 |
| 100 | 100% | 100% | 0.0016 | 11 |
| 200 | 100% | 80% | 0.0035 | 22 |
| 400 | not run | 25% (55% of lines) | 0.0083 | 52 |
| 200 as 8 pieces of 25, code gives each start | 100% | 100% | 0.0025 for all | 5 a piece |

## 8. Code (e8_code.py): one function, run in Node at 7 moments
| order | Haiku (40) | Sonnet (25) |
|---|---|---|
| name + one sentence | 48% | 24% |
| + what happens before and after | 85% | 84% |
| + the formula | 100% ($0.00024) | 100% ($0.0028) |
Loose orders fail where a choice was left open (easing, rounding): bar 0%, counter 0%. With the formula, 1, 5, 15 and 30
functions in ONE answer: 100% (20 each; 30 functions $0.0031, 20 s).

## 9. Rules and examples (e9_rules.py, e9c_one.py, e14_words.py)
| rules given (60 tries) | all kept | single rules kept | tokens out |
|---|---|---|---|
| 1 | 82% | 82% | 144 |
| 5 | 60% | 88% | 407 |
| 10 | 82% | 98% | 968 |
| 20 | 95% | 100% | 1,623 |
Dropped most: "at most 7 words", "exactly 2 captions with the word X", "one caption of exactly 2 words" (counting rules).
A lone rule, 30 to 40 tries:
| rule | plain | "check ... before you answer" | "work it out step by step, answer last" |
|---|---|---|---|
| word in exactly 2 captions | 15 to 17% | 68% (short sentence), 87% (long) | 92% |
| one caption of exactly 2 words | 47% | 73% | not run |
| at most 7 words | 67% | 77% | not run |
One example in the order (60 tries): starts with a question 52% (0% without), a "Day N" line 50% (17%), a copied line 7%.
With "do not copy its words or shape": 5%, 33%, 0%. The pull is reduced, not gone.

## 10. Hidden thinking (e10_think.py), 20 tries each
| task | visible signs | billed out: default | effort low | on + medium | on + high | right |
|---|---|---|---|---|---|---|
| map 1 figure | 75 | 619 | 558 | 609 | 734 | 100% all |
| map 4 figures | 300 | 4,235 | 3,230 | 3,890 | 5,093 | 100% all |
| code, exact order | 235 | 338 | 234 | 307 | 411 | 100% all |
| a sum | 6 | 8 | 5 | 10 | 16 | 70 to 85% (no thinking done) |
On hard tasks over 90% of the billed output is unseen. "Thinking off" does not stop it. Effort low: 10 to 30% fewer tokens,
6 to 40% faster, no loss seen. Whether high effort helps where low fails: NOT measured (these tasks were at 100%).

## 11. The 100,000 edge and caching (e11_edge.py)
94,999 tokens in: $0.0095 ($0.10 a million). 106,025 in: $0.0530 ($0.50 a million). Confirmed (input side; answer of 4 tokens).
8 roles, one 3,400-token sheet in the system part: no cache $0.0049; cache $0.0042, all at once or one first (-15%; the
first call costs $0.0011 against $0.0006). The claim "4 times cheaper" holds for the sheet's tokens, not for the whole bill.

## A fix (e12_fix.py), 20 tries each
| note | whole file back, 10 / 40 shots | only the changes back |
|---|---|---|
| one value | 100% ($0.0004 / .0015) | 100% ($0.00015 / .0003) |
| a name everywhere | 100% | 100% |
| one shot longer, later starts move | 100% | 50% / 60% |
Untouched lines were left alone in 100% of all 240.

## RULES FOR A ROLE (each with its number)
1. Give a role one JOB, not as few things as possible. 128 simple items: 100%. Split when price or time hurts: 8 linked figures cost 23x one and take 69 s.
2. Split along lines that do not share space or time. Where they do (figures on one map), either keep them in ONE role up to about 8 (100%) or add code's clash report (4 split: 55% -> 95%; 8 split: 0% -> 65%, not enough).
3. Order code with the formula, the before/after and the signature: 48% -> 85% -> 100%. Then 30 functions in one call are fine (100%).
4. Let code check and send back the fault, at most two times: 56% -> 95% -> 100%, $0.0004. Name the rule that broke, ask to repair only that.
5. Where code cannot check, add "work it out step by step before you answer, answer last": 15% -> 92%. Then code must cut the last part out (guess: ask for a fixed marker).
6. Do not trust a short, quick answer to a counting rule: tokens out near the size of the answer mean it did not work it out (1 rule 144 tokens, 82%; 20 rules 1,623, 95%).
7. Facts first: system part or top of the message (97 to 100%); never after a tempting task (83%).
8. Files between roles: CSV or fixed lines for lists (code 100%, cheapest), JSON when nested (100%). Never free prose for code (0%). Coordinates, not a drawn grid, as what a role WRITES (drawing: 83%).
9. A role may read up to 8 files of 40 lines (96 to 100%); hand it only its lines anyway (price down up to 8x).
10. A running chain of dependent steps: at most 100 per answer (100%; 200: 80%; 400: 25%). Longer: pieces of 25, code gives each its start (100%).
11. A fix: give the old file and the note, take the WHOLE file back (100%). "Only the changes" only for a local note (ripple: 50 to 60%); let code do the ripple (guess).
12. Never put a sample answer in a creative order (half copy its shape). For variety, give each call a different angle, seed word or constraint (guess, not measured); the same call 30 times repeats its openings (10 to 14 of 30).
13. "Run three and let code pick" works where code can tell: 62% -> 87%. A retry with the fault named is cheaper and better (95%).
14. A Haiku reviewer with clear rules is enough (100% at 40 shots, $0.0007 against Sonnet $0.0086). Over 100 lines: one reviewer per rule (94 -> 100%).
15. Set effort low for workers (-10 to -30% tokens, no loss seen on 100% tasks). Set a time limit above the load: 16 figures needed over 400 s.
16. Keep a prompt far under 100,000 tokens (5x price over it). Caching a shared sheet saves little here (15%): do it, do not design around it.
