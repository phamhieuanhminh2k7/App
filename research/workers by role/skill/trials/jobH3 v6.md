# Job H3 (how a letter travels, 60 s), trial of skill `role-workflow` version 6, 24 December 2026

| way | calls | $ making | minutes (model) | faults by code, first try | tries to zero | what the stills showed (3 per way) | $ fix | s fix | $ per video minute |
|---|---|---|---|---|---|---|---|---|---|
| (a) one Haiku alone | 2 | 0.076 | 11.0 | 84 | 2 | train lying across the sorting hall, van inside it, Sam standing in the air above the bike, writer reads as a man, top half empty | 0.022 (2 calls) | 176 | 0.076 |
| (b) the skill | 4 (+1 after stills) | 0.054 (0.058) | 3.4 (3.8) | 1 | 3 (make, repair, look-apply) | clear woman writing at a table, a real hall with windows; belts are thin strips, top half empty, bike cut off at the edge, letter's glow hides the postbox | 0.004 (1 call) | 21 | 0.054 |
| (c) one Sonnet alone | 2 | 0.218 | 2.1 | 42 | 2 | not drawn (the 6 stills went to a and b) | - | - | 0.218 |

Code found none of what it looks for at the end of all three. That does not mean good.

**Did (b) look better than one Haiku? Yes, in these three stills.** But most of the gain is code (places and camera computed, so nothing lands on anything) and the Sonnet look (the writer redrawn), not Haiku doing better. Not compared with (c). Movement not seen; nothing is heard.

**Smooth? Not fully.** One repair did not clear (b)'s single fault. My stills script crashed after one picture (accented folder name in a print). I started (a)'s repair a second time while the first still ran, and killed my own duplicate (its cost is not in the ledger). The heavy-job lock was held by a Minecraft filming: about 45 minutes of waiting for six stills.

## The fix (both ways): "the van a big yellow lorry, about twice as long"
- Checks, sheet and order changed first (van 700 to 900 wide, largest shape yellow).
- (b): one call, only the van row taken, code recomputed stops and camera. 0 faults.
- (a): the whole file again. It moved only the van's start, not the stops that depend on its width: 25 faults (van on dog and belts). Second call: 0. No other drawing changed.
- Did the wish reach the screen (van pixels, lines 3 and 4): (b) 524 to 660 and 327 to 381, because the camera zooms out and hides most of "twice as long"; (a) 475 to 864 and 198 to 396. No still of the fixed versions.

## What the stills showed that code did not
(a): a train over the hall and a van inside it (the hall counts as background, so no overlap check); a person floating (no "stands on the ground" check). (b): belts too thin to read; empty upper half; a cut-off bike; the letter's glow over its carrier. One new check (belt height, rollers) gave one more call ($0.004, 6 faults to 0); NOT seen afterwards. Sky, glow and bike are faults of my drawer and camera, not repaired.

## What I decided because the skill did not
1. Which row of section 0: H3 is both "things moving that must agree" (one Haiku) and "a new drawing" ("else Sonnet draws (G)"). I took one Haiku.
2. How far "code computes" goes. In the end the worker gave only 20 drawings and 14 labels; places, moves, camera, days, map and holder were code (about 22,000 characters).
3. The form for (a) and (c): they wrote places and camera themselves; all three were turned into one format and checked by the same code.
4. Looked-over file: take only the drawings the look named (section 8 says this for a user's wish, section 7 does not).
5. Not to split into roles. Section 5 says split when stills show "minimum drawings" (hills 3, sea 3, sun 1 shape: exactly the least), section 7b says "A fault seen becomes a check, then a repair". I took the second.
6. Six stills read as six in all, three per way; the skill asks 4 to 6 per sheet, and a repair after stills cannot be looked at again.

## Where the skill was wrong or unclear
- "a fault that is not true: leave it, say so in `note` ... (G that it cures)". HARMFUL here: the label "Three belts" broke "no numbers"; Haiku answered that it holds no number, left it, and said so.
- "One round, a second only if faults fell" and "After code is green": with one fault that did not fall, neither says whether the look still runs. I put the fault, with its cause, into the look's apply call.
- "Still red: ... Change that, not the worker": no word on whether that costs another call or counts as a second round.
- "A kit or card for this look exists (`research/kinds by skill/`): use it": no word on how to tell whether one fits.
- Section 7b gives no way to draw a still (command, browser, size) and nothing for a lock held for an hour.
- "stills show the lone worker thin": no measure of thin, and no word whether to remake the whole job with roles then.
- Right and worth keeping: "Try each [check] on a tiny known good result" found 14 faults in my own layout code before any call was paid.

## Wrong assumptions of Haiku
- A number written as a word is not a number.
- Widths need no adding up: belts 240 wide put 180 apart, the postbox inside the writer, the van on the postbox ((a), 84 faults).
- A thing made longer needs only its own start moved (the fix in (a)).
- The least count is the target (hills 3, sea 3, sun 1).
- A train can face left, a woman can be a block of hair before the face, a bike's parts need not join (the Sonnet look found all three in (b)).
- Belts may be flat strips as long as the box limits hold.

## Cost of the designer
About 45,000 characters written (code, orders, this report), about 11,000 tokens, about $0.11 at $10 a million, without reading. That is twice (b)'s workers. Clock: about 25 minutes of work plus the wait for the lock.

Files: `jobH3 v6/` (`h3.py` checks, layout, drawer; `prompts.py`; `run.py`; `a/`, `b/`, `c/` with ledgers; `stills/`).
