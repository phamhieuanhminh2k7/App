# Notes beside the orchestrator skill (history and prices; do not put into a leader's instructions: text it reads is paid on every video)

Believed before version 11: plans written as `P <look>` and `agent first last`; the carried thing 'not judged, yesterday's still looked better' (the owner has since said it is the best version so far); Part Two stood inside the skill.

## 8. The price of you
| one video of 32 to 47 s | dollars | seconds |
|---|---|---|
| Opus plan, long form | $0.057 to $0.114 | 23 to 48 |
| Opus plan, one line a call | $0.031 to $0.032 | 11 |
| all Haiku around it (workers and reviewers) | $0.008 to $0.036 | |
| Sonnet planning from a sheet | $0.030 to $0.055 | 17 to 32 |
| Haiku planning from a sheet | $0.004 to $0.008 | 35 to 63 |
| the sheet of the kind, written by Opus ONCE | $0.040 to $0.097 | 14 to 31 |
(M: ledgers of words A, B, C and the example kind)
A new subject also needs new drawings: about 2 cents each, $0.07 to $0.10 a 32 s video, beside a $0.045 plan. So there the plan is a third of the bill, not nine tenths. (M: `the drawer/REPORT.md`)
- With a long plan you were 75 to 90% of the model money. (M: the same)
- Outside the app about 90% of your bill is what you WRITE, and more than half of that is thinking nobody sees (words B: ~610 seen, ~2,180 unseen in a short plan). (M: words B report)
- WHICH SIDE IS DEAR DEPENDS ON THE CALL. A long plan from a short order: writing. A call that reads a long skill to answer a few lines: READING, about 85% of it. The same question to you: 84 credits with this skill read again, 15 without. (M: `in the app/REPORT.md`)
- INSIDE THE APP what you read is billed dear: every one-answer call writes a cache nobody reads, at twice the input price. Same job: with this skill 7,902 tokens read, plan $0.130; with a short order 2,970, $0.092; writing the same (3,332, 3,399). (M: `in the app/runs/a`, `b`)
- So: give the orchestrator only what it uses (Part One, or for a known kind the sheet); give any second call a short order; then write less. (G)
- You remember nothing between calls. "Opus knows the kind by now" is true only of what is WRITTEN in a sheet that is read again. (fact about models)


## The two-model designs (moved from the skill)
The designs tried (same four scripts; price is one planning, per video; "recovered" = Opus's better choices got back, "lost" = Sonnet's better choices undone) (M: `example kind/runs/designs.json`)
| design | $ (of it Opus) | s | recovered of 35 | lost of 29 |
|---|---|---|---|---|
| Opus alone | 0.102 (0.100) | 57 | all | all, by definition |
| Sonnet + sheet alone | 0.061 (0) | 28 | 0 | 0, by definition |
| Sonnet, then Opus checks the whole short plan | 0.106 (0.045) | 40 | 3 | 10 |
| Opus first takes the kinds Sonnet is weak at | 0.082 (0.024) | 39 | 11 | 21* |
| Sonnet router sends moments to Opus | 0.116 (0.042) | 43 | 5 | 4 |
| Sonnet straight through, passes up | 0.082 (0.034) | 31 | 2 | 19* |
*These write a new Sonnet plan, and a new plan differs by itself: a second Sonnet run with almost nothing passed up "lost" 22. Read the starred losses as noise. Small numbers, one judge.
What it says:
- NO design with two models has yet beaten Sonnet alone by enough to see. Two cost MORE than Opus alone.
- IN THE APP every design that passed some up to you cost MORE than you doing all of it (words kind, whole video in credits): Opus alone 149; Sonnet with the skill 90; e 217, f 222, g 214, h 224. You read the long skill again for a few lines. With a short order for that second call g and h would be about 145 and 130 (worked out, not run). (M: `in the app/REPORT.md`)
- Opus reviewing a finished plan made it worse on this count (3 gained, 10 undone). Do not build it that way. (M)
- So for a consistent kind: ONE Sonnet with the sheet; its weak decisions written into the sheet as rules; code checks. (G from the above) It cost $0.061 against $0.102; in the app with this skill, $0.074 against $0.130 for the plan. (M: `in the app/runs/a`, `c`)
- Giving Sonnet the sheet ON TOP of this skill cost more, not less (11,495 tokens read, plan $0.083, video 105 credits). For a known kind give the sheet INSTEAD of this skill. (M: `in the app/runs/d`; the "instead" is G, not run)

