# Job 7, chess replay (fool's mate, 20 s): trial of the skill role-workflow, 24 December 2026

## Was it smooth
Yes. Checks written first, every role right on the first try, code found no fault, one Sonnet look said ok, no repair round, no crash.
Nothing was rendered or watched: how it looks and moves is not checked. `job07 v1/out/page.html` draws it (never opened).

| | calls | dollars | model clock |
|---|---|---|---|
| making | 3 Haiku + 1 Sonnet look | $0.0066 (look $0.0045 of it) | 31 s |
| the fix | 2 Haiku | $0.0010 | 13 s |

Manager's clock (from after reading the skill): 2.3 minutes to the checked result, 2.8 with the fix.
Per minute of video: $0.020 making, $0.023 with the fix. The manager's own writing (code, checks, orders) is NOT counted.

## The fix
"The queen should not move before second 12, then slide 1.5 s." Owner: moves. Reader of it: callouts.
Moves changed one row (7.5-8.5 to 12.0-13.5); code compared; callouts was called and changed caption 4 (7.6 to 12.2) and the light (8.5 to 13.5).
All checks and one new check for the wish: no fault, first try.
What it left: no caption from 7.5 to 12.2 (caption 3 was not stretched). No check sees that.

## Roles: 3 (position, moves, callouts). Fewer would have been better
Position is the standard start, a fact: code should have written it. The four moves are in the order word for word.
One Haiku for moves + words + light (the times), code for the rest, would have done it, with no file to pass on.

## What I had to decide that the skill did not say
1. Frame size and form. Missing: any word on it when the order names none. Took 1080x1920.
2. The drawing code. "Prefer data that your code turns into the picture": not how much the manager writes, how it is checked, or who owns a fault in it. I wrote `join.py`; its faults are tagged [code].
3. "Numbers that are facts: give them as a table": nothing on facts that are not numbers (the start position). Role, sheet or code?
4. "Run each on a known good and an empty result": missing where the known good comes from. I hand-wrote one, against "you do not write the roles' files" (no worker saw it).
5. Pace limits (slide length, gap, latest end). The job gives none; I made them up, and the checks then test my guesses.
6. Missing: how to put a check on the user's wish at a fix. I added one before the call.
7. Missing: whether a fix gets a second Sonnet look. "Code green: ONE Sonnet look": I did not look again.
8. The fix order: "It gets old file + note" does not say whether it also gets its role order and the sheet again. I sent both.
9. The look's order: what it is given besides "files or a summary made by code" (the job's order? the sheet?). I gave the order and a board diagram, files and words, no sheet.
10. `call_many(... "system")`: text or a file name is not said here. I passed text.

## Where the skill was wrong or unclear
- "Under about one screen of output and one kind of thing ... ONE Haiku" against "Several things that must agree ... roles": this job is both. I took roles; one Haiku would have been enough.
- "Start with 3 roles": pushes a job whose facts are all given into inventing roles.
- "one filled example whose values cannot be used (NN, "XXX")": such an example does not say what a field means (see moves below).
- "Act", "Sync", "subtitle strip" (section 6): written for narrated videos. Nothing says what replaces them in a silent one.
- "ONE Sonnet look ... Say no only for what a viewer would notice as wrong": it passed a video where the mate lands at 8.5 s and then nothing moves for 11.5 s.
- "The manager is most of the money": no way to count it when the manager is the agent doing the job.

## Wrong assumptions of the Haiku roles
| role | assumed | the order said |
|---|---|---|
| moves | `n` is the chess move number (1,1,2,2) | only `"n":N` and "Exactly 4 rows in the order played". Harmless: code ignores n. |
| moves | the game may be over at 8.5 s of 20 | "The last slide ends by second 15". Allowed; the order's hole, mine. |
| callouts (fix) | a caption may stay ended while nothing replaces it | "ends no later than the next caption's from". Allowed. |
No role broke a counted rule.

## Files
All under `research/workers by role/skill/trials/job07 v1/`: `checks/` (check.py, step.js, good, empty), `join.py`,
`run/` (sheet, orders, prompts, ledger.jsonl, look), `out_before_fix/`, `out/` (after the fix).
