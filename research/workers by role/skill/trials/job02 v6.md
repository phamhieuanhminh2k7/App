# Job 2 (comic-strip story), skill `role-workflow` version 6, 24 December 2026

One run per way. Code: `job02 v6/` (lib.py form, checks, drawing; run.py orders and calls; shot.py stills).
All three ways had the same code checks and the same drawer. Way (b): Sonnet draws the parts, Haiku places them,
code places the bubbles, one Sonnet look, one repair after the look, one after the stills.

| way | calls | $ making | minutes (model) | faults by code, first try | tries to zero | what the stills showed | $ fix | s fix | $ per video minute |
|---|---|---|---|---|---|---|---|---|---|
| (a) one Haiku alone | 1 | 0.0103 | 1.4 | 0 | 1 | tiny cat with no legs or tail, faces hard to read, sad looks like defeated, milk a white pillar, open fridge an empty black box, bubble tails end in air | 0.0042 | 28 | 0.031 |
| (b) the skill | 6 (3 drawer, 2 placer, 1 look) | 0.197 | 2.4 (+3 waiting for the heavy lock) | 0 | 1 (then 1 look round, 1 stills round, 2 code repairs) | big clear cat, four readable moods; first still: front paws read as holes; payoff weak | 0.0030 | 24 | 0.59 (0.39 without the stills round) |
| (c) one Sonnet alone | 1 | 0.056 | 0.5 | 0 | 1 | NOT DRAWN, not judged | not asked | not asked | 0.17 |

**Smooth run?** By code yes: no crash, every first answer green, nothing to retry. Not smooth in the picture: the fix
broke a dependency in (b) that no check saw (below).

**Better looking than one Haiku alone?** YES, clearly (4 panel frames each). But the gain comes from Sonnet drawing
the parts (84% of (b)'s cost; (b) costs about 19 times (a)). Whether it beats one Sonnet alone at a third of the price: OPEN.

## The fix ("put the fridge to the left of the cat")
- Wish check written first: failed before on both, passes after on both.
- (a): whole file rewritten; parts letter for letter, only x positions changed. 0 faults.
- (b): Haiku placer only; code kept faces, doors, times, texts. It left the milk on the cat (90%); code moved it.
  0 faults by code, but `face_try` has a drawn arm reaching RIGHT (points 80,-260 to 188,-370) and the fridge is now
  LEFT: the cat tugs at empty air. The arm was added by the look round. The fridge door also still swings right,
  toward the cat. Read from coordinates; the fixed versions were NOT SEEN.

## Stills: what code did not say
- (b) paws as holes in the belly (no check can say this); after one Sonnet call they read as legs, stiff ones.
- (b) "Milk, finally!" over a face still crying; the cat never goes to or holds the milk; same body pose in all panels;
  upper third of each panel empty.
- (a) everything in the table. Code counted (a) and (b) as equal: 0 and 0.
- Stills show no movement. Used: (b) 6 frames (4 + 2), (a) 4 frames.

## Where I had to decide something the skill did not say
1. Which row of section 0 a comic is: "things moving that must agree" (one Haiku) and "free drawing code or a new
   drawing" (kit, else Sonnet) both fit. Took the second.
2. What "Sonnet draws" covers: parts only, with Haiku placing, or the whole job. Took parts only.
3. What the drawer must tell the placer. I passed boxes only; which way a pose or a door faces was never passed.
4. Look changes had two owners (drawer, placer) against one-call wording. Made one call to each.
5. How many repair rounds after the look AND the stills, and whether to draw again. Did one each, drew twice.
6. The look's new rule (milk not on the cat) was in no order. Kept it apart, as a (b) repair check; (a) and (c) pass it.
7. Where the milk goes when code repairs it.

## Where the skill was wrong or unclear (quoted)
- "give ready large parts (a kit) so Haiku places, not draws; else Sonnet draws (G)": says nothing of how the two
  meet (poses, facing, which part touches what).
- "A kit or card for this look exists (`research/kinds by skill/`): use it.": not reachable when only the skill is read.
- "Send all changes in one call, add a check where code can, then ONE code repair round": faults of two owners.
- "no check is stricter than the order" against "add a check where code can" / "A fault seen becomes a check": the new
  check is stricter than the order; and several seen faults (holes, a weak payoff) cannot become checks.
- "Code takes from the answer only the rows the wish may touch": no way to find what hangs on the wish. Here drawn
  parts (arm, door) hung on the fridge's side; they were not "rows the wish may touch".
- "Ask: \"Up to three things a viewer would notice as wrong...\"": the look's milk advice (move it 10 units) did not
  cure the overlap; its advice on numbers needs code's arithmetic.
- Section 4 has no check that faces differ from each other, or that the thing that is "got" is taken.

## Wrong assumptions of Haiku
- Alone: the minimum drawing passes (no legs, no tail; predicted by the skill). A "sad" face may differ from
  "defeated" by hardly anything. A bubble can stay at one place while the cat moves.
- As placer: "beside the cat" = overlapping it, within the distance allowed (both times, making and fix).
  Wrote "Milk, finally!" while keeping the sad face (there is no happy face in the parts; it did not say so).
  Put a `note` inside every panel, not once at the end (harmless, code ignores it).
- Haiku broke no stated rule in any of its 4 calls.

## My own cost
About 34,000 characters of code (8,500 tokens) plus prompts inside it and this report: about 11,000 tokens,
about $0.11 at $10 a million, about 15 minutes. Workers: (a) $0.015, (b) $0.20, (c) $0.056, all with fixes.

## Not checked
Movement and camera slide, any full video, the fixed versions as pictures, (c) as a picture, a second run of anything.
