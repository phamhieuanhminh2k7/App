# Job H1 (the bakery, 60 s) with the skill role-workflow, version 2 (24 December)

No render, stills or sound. Nobody has watched anything. Code in `jobH1 v2/` (job.py = order texts and checks).

| way | calls | dollars making | minutes | faults by code, first try | tries to zero | dollars fix | seconds fix | dollars per video minute |
|---|---|---|---|---|---|---|---|---|
| (a) one Haiku alone | 1 | 0.0134 | 1.8 | 0 | 1 | 0.0052 | 43 | 0.0134 |
| (b) the skill: one Haiku, Sonnet look, its 3 changes | 3 | 0.0561 | 4.4 | 0 (old file against the look's new checks: 5) | 1 + 1 for the look | 0.0106 | 86 | 0.0561 |
| (c) one Sonnet alone | 1 | 0.0612 | 0.6 | 0 | 1 | not asked | - | 0.0612 |
| extra, not what the skill says: 4 Haiku roles | 4 | 0.0160 | 2.0 | 0 | 1 | not run | - | 0.0160 |

The fix (same for a and b): "the bike comes at 44, not 40" (narrator lines 10 to 13 move). Old file: 8 faults under the
changed checks. Both: one call, 0 faults. (a) changed 3 walks, 3 sales, 8 camera rows, no drawing. (b) changed 3 walks,
3 sales, 6 camera rows, and also the dog's DRAWING (head 48 to 46), which nobody asked for.

The same five checks added after the look, laid on every first file: Haiku alone 5, Sonnet alone 3, four roles 5.

## Was it smooth
Yes: checks written and tried (good and empty file) before the runs, no crash, no repair round, every first file green.
Not fully: (b)'s fix touched one thing it should not have. The known good file first failed my own "5 s with nothing" rule.

## Where one Haiku broke
By code: it did not, on a full minute with 10 drawn things. What the Sonnet look found, as types:
1. A companion left out of the act: the dog appears only at 28 s, when a line first names it, and is left behind.
2. An action done at the fastest the limit allows: "carries the tray" is a 0.5 s walk, over before the camera shows it.
3. A carrier without its person: a delivery bike that drives, takes four loaves and leaves with nobody on it.
Sonnet alone did 1 and 3 too. So these are holes in the order and checks, not a Haiku limit.

## Did the split rule name the right moment
Yes: "no split" was right here. Four roles cost slightly more, were not faster and had the same five blind spots.
The slow role was walks plus sales (95 s, 21,598 of 30,568 billed tokens), which the skill rightly keeps as one.
One run each: the margin is not known, and the Sonnet-made checks may simply be satisfiable by one call.

## Where I had to decide what the skill does not say
1. The data form for a whole animation: named places, walk rows, one sale row a loaf, camera rows listing ids.
2. What (b) is when the first try is green: I took (a) plus the look (section 8).
3. "send each change once to its role": there are no roles after one Haiku. All three went to it in one call.
4. A look change that contradicts a rule of the order (the dog comes in early). I added "new rules win".
5. Turning the look's changes into checks (dog within 350 px; a rider = one head circle). The numbers are mine.
6. Which version is "better" once new checks exist: I judged both by the new checks.
7. The fix when one worker made everything: section 9 says "Call the ONE role", so the whole file went back.
8. A kit: section 2 points at `research/kinds by skill/`; I was told to read only three things, so I used none.
9. Every limit: 450 px/s, 100 px apart, 600 px framing, 5 s still, 0.7 s between sales, the second each number is said.
10. In the extra run: look split into people and things; camera in a second wave; roles started fresh.
11. No code that draws the floor, words, count or loaves in hands was written (no render), so joining is untested.

## Wrong or unclear in the skill
- "The one answer would pass about 6,000 tokens (a long drawing, a whole minute)." Visible or billed? Here the answer
  was about 1,000 visible tokens and 26,130 billed. "a whole minute" reads as "always split a minute"; wrong here.
- "A full minute with 8 or more moving things: 4 to 6. (G, not measured yet)" Not needed here: one did it.
- "Ask: "Up to three things..." ... send each change once to its role, add a check for it where code can" says nothing
  about the one-Haiku case, or about a change that breaks a rule of the order.
- "a Haiku role 10 to 40 s; a fix under $0.005" is for 20 s. For a minute: up to 95 s a call, a fix $0.005 to $0.011.
- Section 6 has no check for "who belongs with whom is there" or "an action lasts long enough to be seen" (types 1, 2).
- "Speed/limits, both ends" (section 4: "limits, both ends") is right and I did not follow it for walk length: type 2.
- "a full path or `cd` can land in the OneDrive twin": true, it happened to me once on a `cd`; nothing was written there.

## Wrong assumptions of the Haiku (none broke a written rule)
| it assumed | the order said |
|---|---|
| the dog is needed only when the narrator names it | "old man with a dog" |
| a walk may be as short as the speed limit allows | only "at most 450 px per second"; "carries ... to the counter" |
| a delivery bike is just the bike | "delivery bike" |
| in the fix, a drawing may be touched in passing | "Change only what these need, keep every rule" |
| a new camera row every 2 s is fine (26 rows in 60 s) | only the line rules; nothing about calm |

## The designer's own cost (not in the ledger)
Written characters: shared (job.py, good.py) 21,000; (a) and (c) runner 1,300; (b) look and apply about 2,900; the fix
2,000; extra roles 3,900; this report about 5,000. In all about 37,000 = about 9,300 tokens, $0.09 at the skill's $10.
With my thinking and re-reading it is more: guessed 25,000 written tokens and several hundred thousand read.
About 20 minutes. So the designer costs several times all the workers ($0.15 together, every run).

## Not checked
Dull or ugly drawing; whether the people look like people; calmness of the camera; walking round one another beyond the
100 px rule; standing things overlapping; the count (code computes it, so it was never at risk); truth on a screen.
