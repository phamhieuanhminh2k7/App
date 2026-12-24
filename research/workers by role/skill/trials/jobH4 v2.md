# Job H4 (football attack, 60 s), skill `role-workflow` v2, 24 December 2026

Folder `jobH4 v2/`: `order.md` (job, narrator, data form, 12 rules), `checks.py`, `good.py` (known good, 0 faults; empty file 12),
`shared/render.py` (drawing code, written by one Sonnet call), `a/`, `b/`, `c/`, each with its ledger. Nothing was rendered or watched.

| way | calls | dollars making | minutes | faults by code first try | tries to zero | dollars fix | seconds fix | dollars per video minute |
|---|---|---|---|---|---|---|---|---|
| a: one Haiku | 1 | 0.022 | 3.0 | 0 (6 on rules added after the look) | 1 | 0.019 (3 calls) | 154 | 0.022 |
| b: the skill (that Haiku + Sonnet look + 1 repair) | 3 | 0.057 | 4.7 | 0, then 6 on the look's rules, then 0 | 1 + 1 | 0.008 (1 call) | 65 | 0.057 |
| c: one Sonnet | 1 | 0.073 | 0.75 | 0 (1 on the look's rules) | 1 | not asked | - | 0.073 |

Not in the rows: the renderer, $0.055 and 30 s, one for all three (add it to each: 0.078, 0.113, 0.128).
(b) re-uses (a)'s first answer, its cost counted in both. Minutes are model time.

## Smooth?
Making: yes. No crash, no failed call, checks written first, no code repair needed. The change: (b) yes; (a) no (3 calls).

## Where one Haiku broke
- Making: it did NOT break on the 12 rules: 11 people, 9 passes, offside, camera and words right first try.
- But it billed 44,070 output tokens for a file of about 3,000 characters (hidden work) and took 180 s; Sonnet 6,651 and 45 s.
- What code first missed (the look found it): replay too short to reach the goal; SWITCH PLAY shown one line late;
  centre-backs and keeper almost still at the goal, shot down the middle. Type: every limit met, the moment not acted.
- The change (back four 10 m higher at pass 9, striker stays onside). Call 1: 9.8 m for one man (my check wanted 9.9).
  Call 2: applied "10 m lower than now" AGAIN to its own changed file (now 20 m), and two players 1.5 m apart.
  Call 3: again (30 m). All checks green at 30 m, because my wish check had only a lower limit.
  Type: a relative wish repeated on a repair. With a 1 m tolerance call 1 would have been the answer (56 s, $0.006).
  So (a)'s green fix is wrong: a viewer sees the defence jump 30 m up. This is mostly the prompt's fault, not Haiku's.
- (b)'s fix: exactly 10 m, only the four defenders and the striker changed, one call. One run each: may be luck.

## Did the split rule name the right moment?
It said do not split (code green), and on the rules that was right. So whether ROLES help on a full minute was NOT measured.
Its other trigger, "a whole minute" as an example of a 6,000 token answer, would have split at once, wrongly: the file was
about 1,000 tokens. What the minute cost instead was time and hidden tokens, which no rule names.

## What I had to decide that the skill does not say
1. "Do not split before you have to" against "a full minute... 4 to 6 roles": I took the first.
2. The whole data form: code computes ball, camera framing, scoreboard, subtitles; models give positions, times, show-lists.
3. The narrator's lines, the speeds, 2.0 m spacing, offside as numbers, word lengths (all my limits).
4. Whether drawing code counts per way or once (once), and what to check in it (only: runs every 0.1 s on each file).
5. Whether the look applies when the "role" is one Haiku (yes: not a list job).
6. Whether rules born from the look apply to (a) and (c) (counted, shown apart, never asked of them).
7. What a repair of a CHANGE is given (old file or the last try), and how exact "by 10 m" is.
8. What the replay shows: my order says pass and shot, the renderer starts at the pass and checked nothing.

## Lines of the skill that are wrong or unclear
- "The one answer would pass about 6,000 tokens (a long drawing, a whole minute)." Visible or billed? A minute of data is small.
- "A full minute with 8 or more moving things: 4 to 6. (G, not measured yet)": contradicts section 0; one Haiku was green.
- "Call the ONE role that owns it: order, sheet, old file, the wish." Silent about round 2. Needed: "a second round gets the
  OLD file again, or target numbers; never 'than now' with a changed file."
- "Write a check for the wish first." Should add: both ends, with a tolerance ("limits, both ends" is said only for orders).
- "Seen for 20 s: ... a Haiku role 10 to 40 s": nothing warns that 60 s took 180 s, or that a repair took 30 to 85 s.
- "No kit: the code that turns data into picture is work and is COUNTED": nothing says check that it shows what checks assume.
- Section 6 has no "enough time to show it" check (replay: window x speed >= the play). Mine lacked it; both models failed it.

## Haiku's wrong assumptions (what it assumed / what the order said)
- A repair applies the wish once more / "10 metres ... than now" (my words invited it).
- 9.8 m is 10 m / "10 metres further".
- Players may pass 1.5 m apart after being moved / "at least 2.0 m apart".
- A word may come on the next line / only "not before the voice says it" (order silent).
- Any speed from 0.2 to 0.5 will do / "shows the last pass and shot again" (Sonnet assumed the same).
- "Moves 8 m in all" is enough acting / order silent about defenders and keeper at the goal.
- My order was also tight: a 6 s replay at 0.5 holds 3 s of play, so pass and shot had to fit in 3 s, never stated.

## The designer's own work
About 24,000 characters of order, checks and scripts plus this report: about 8,000 tokens written by hand, perhaps 15,000 with
thinking ($0.15), and about 50,000 read. About 15 minutes. Roughly three times all model calls ($0.24 in all, renderer
and three ways and fixes); shared by all three ways, the checks being by far the largest part.

## Not checked
Picture, motion, whether it reads as football, the renderer's look, name labels overlapping, anything heard. One run per way.
