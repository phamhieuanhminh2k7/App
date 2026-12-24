# Job 5, recipe card, by the skill `role-workflow` v10 (trial of 24 December 2026)

Three ways, the same code checks. (a) and (c) got the job, the file form and the checked limits, nothing of the skill.
(b) followed the skill: drawing row, so Sonnet drew 7 icons, Haiku placed them, code computed texts, labels and flights,
one Sonnet look, stills, one repair on stills. Sheet: `../../pictures/trial job05 v9.png`. After the fix: `job05 v9/stills_fixed.png`.

| way | calls | $ making | minutes | faults by code, first try | tries to zero | what the stills show | $ fix | s fix | $ per video minute |
|---|---|---|---|---|---|---|---|---|---|
| (a) one Haiku alone | 1 | 0.0048 | 0.7 | 0 | 1 | right and readable, but icons tiny (size 140, 4 shapes each: the least allowed), egg = two yellow discs, whisk = spoon, list crowded at the top, foot bare | 0.0032 | 23 | 0.014 |
| (b) the skill's way | 4 + code | 0.092 | 1.5 | 0 | 1 | the best icons (outlined, 8 to 14 shapes), biggest text and title, two groups; still a plain list, right third light | 0.024 | 25 | 0.28 |
| (c) one Sonnet alone | 1 | 0.036 | 0.3 | 0 | 1 | clean, well spaced, icons simple but readable (whisk reads as a kite), text smaller, right third empty | 0.046 | 20 | 0.11 |

Fix, the same for all: "Add 1 tbsp sugar as a new ingredient, right after the eggs." Its check was written first.
All three: 0 faults at once, icons, colours and texts kept; rows moved (all of them in (b) and (c), the lower five in (a)). (b) redrew nothing old:
one Sonnet call for the sugar icon ($0.0227), one Haiku call for the places. (b)'s rows are now very tight.

## Smooth?
Yes for the workers: 10 calls in all (making, look, fixes), $0.21, no failed call, no model repair needed.
Not for me: two small crashes of my own scripts (a path printed in cp1252, a wrong assert), no rerun of a worker.
(b) had two rounds after green (the look, then the stills); the job list's "at most one repair round" is met only if
those do not count.

## The question
Better-looking than one Haiku alone: **yes, clearly**, in every still after 4 s. Against one Sonnet alone:
**somewhat better (icons, text size), not clearly worth it**: 2.5 times the price, 4.5 times the time. Part of the gain is
not the way but what only (b) was told or given: a full icon brief, a look, a bigger font and centring by code.
A Sonnet alone with that brief may well match it at about $0.04 (a guess, not tried). The Haiku in (b) only put rows
in one column, which code can do; the quality is Sonnet's drawing and my code. Making plus one fix: (b) $0.116, (c) $0.082.

## (b) step by step
- Point: "200 g flour, 2 eggs, 300 ml milk, a pinch of salt; whisk, rest 10 minutes, fry 1 minute a side."
- First answer 0 faults. Look ($0.02) said: part ingredients from steps (gap and divider line); text 66 not 58. Both fair.
  Size was code's; the gap went to Haiku with a new check (done first time); the divider the file form cannot say: dropped.
- Stills: list hugged the left edge (margins 30 and 113 px). New check, repaired by code alone, second stills seen.
- Seen limits: stills only; the flights were judged by code in 0.1 s steps, not seen; no sound.

## Designer's own cost
About 38,000 characters of code and orders plus this report: about 12,000 to 13,000 tokens, about $0.13 at $10 a
million (reading and looking not counted). The workers of (b), with its fix, cost $0.12; of all three ways $0.21.
Of the code, about 10,000 is the checks, shared; about 11,000 is (b)'s own (orders, merge, look, repairs).

## What I had to decide that the skill did not say
1. The job fits "lists and choices (cards)" and "a new drawing". The drawing rule wins, but the row offers two ways:
   "Sonnet draws: the whole job, or the parts that Haiku places". The first is the control (c). I took parts + Haiku.
2. What the placer still does after section 1. I left it icon position, size, second and side of flight.
3. What (a) and (c) "alone" get: the checked limits had to be in their order or the checks would be stricter than it.
4. Least icon size (140), flight length, least shapes (4), "centred" (margins within 60), group gap (50): all mine.
5. Who owns a look's change: code (size), a worker (gap), nobody (divider).
6. A wish that needs a new drawing AND new places: two owners, two calls.
7. One Sonnet for all icons in one call; colours and background fixed by me in the sheet.
8. No drawer or still tool is given: I wrote both (canvas page, one headless Chrome shot, lock `safe.heavy`).
9. Kits in `research/kinds by skill/` not looked at (the trial said read only the skill, the tool and the job).

## Where the skill was wrong or unclear
- "Sonnet draws: the whole job, or the parts that Haiku places": no rule to choose; the stills behind it did not test this.
- "add a check where code can, then ONE code repair round": repair by code, or a model repair of what code found?
- "Send all changes in one call": a look's changes can belong to code, to two workers, or to nobody.
- "is a later screen emptier or paler than the first?": in a build-up the first screen is empty by design (all three have
  a bare card for the first 1 to 2 s); the skill has no check or advice for an empty opening.
- "One call to the owner (or the one worker)": not enough for a wish that adds a drawn thing.
- "Code takes from the answer only the rows the wish may touch": an insertion moves every row, so nothing is protected
  except icons and texts.
- "open the picture yourself (your Read tool)": Read with the full path failed here (the twin folder); I had to copy
  the picture to a temp folder. Also a stray `cd` with the typed path lands in the other folder.
- Right and useful: "A lone Haiku draws the minimum that passes"; "Following section 1 to the end leaves the worker
  placing a few points and all quality in your code: say so" (exactly what happened); stills find what code cannot.

## Wrong assumptions of a Haiku
- (a): the least allowed is the wanted: every icon exactly 140 px and exactly 4 shapes.
- (a): a thing named by its colour is drawn: eggs as yolk-coloured discs, a pan that reads as a fried egg, a whisk
  as a spoon; its sugar (in the fix) is a dish much like its salt dish.
- (a): "cover 60%" is met by the title plus a list; the lower third stays bare.
- (b) placer: a limit is a place to stand: all icons at x = 90, the lowest x allowed, with the right side left free.
- (b) placer: equal gaps everywhere; it saw no groups until a rule with a number told it.
- No Haiku broke a written rule in any call (5 Haiku calls: a 2, b 3).

## Not checked
Movement, sound (none made), a phone screen, whether the owner likes any of the three. One run per way.
