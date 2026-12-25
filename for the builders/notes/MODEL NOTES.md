# Model notes: what the tests showed per job (for later, when a model is lowered on a branch)

Written 2026-12-20 from the tests of the last days (WORKFLOW LOG.md part 3, REPORT.md sections 12 to 16). Every box of "Among Us Short" starts on Opus 5.5.
Money in credits (1,000 credits = $1). "One run" means one try per setting: a difference under 1 point of 10 is noise.
What every test taught: a job tried alone can look fine while the whole video is worse. A cheaper model counts only after a whole video, judged blind in pairs, both orders, by Sonnet and Opus (Haiku is no judge), and by the owner.

## Footage analysis (stays cheap, as the owner said)
| Model | What happened | How sure |
|---|---|---|
| Sonnet watchers, Haiku place followers and checkers, one Opus reviewer for the key moments | The flow that made every state file of the owner's games; checked, in use | Sure: used on every game |

## Script writer
| Model | What happened | Cost | How sure |
|---|---|---|---|
| Haiku | Lost to the owner's own script | about 30 | One run per game |
| Sonnet (medium effort) | Won both orders in the Sonnet judge against the owner's scripts (games 04 and 02); when each side's made-up scenes were listed, the gap fell from 4 points to 1.3; judges said the owner's hooks were stronger | about 650 | One run per cell; models judged, not the owner |
| Opus | 7.8 against Sonnet's 8.0: no better in that test | about 920 | Opus judged one pair only |
The owner is not happy with the reasoning of any of them. Not settled.

## Code checks of the script (cuts, chat lines, colour)
| Who | What happened | Cost | How sure |
|---|---|---|---|
| Code | 14 test cases pass | 0 | Sure |
| Haiku (one thing: a sentence telling a real event with no line in the list) | Found 3 of 3 planted faults | about 9 | One script and two spoiled copies. Not in the workflow now (no checkers hang on an agent) |

## Voice instructions
| Model | What happened | How sure |
|---|---|---|
| Sonnet, Haiku (the old voice writer) | Wrote the voice files of earlier videos; the word check by code caught missing or added words | Not measured against each other |
Never measured per model. The voice itself is Google's (paid per character), not a model.

## Allocator (agent 1)
| Model | What happened | Cost | Time | How sure |
|---|---|---|---|---|
| Opus | Kept: the slots of the best video | 560 to 730 | 155 to 188 s | Several runs |
| Sonnet | Code scores looked fine (30 of 31 words found) but it showed the same moment of the recording 23 times, against Opus's 9 | 320 | 169 s | One run; never on a whole video |
| Haiku | 5 slots outside the script writer's cuts, no pause | 24 | - | One try |

## Placing the slots, the cut-outs (code)
| Who | What happened | How sure |
|---|---|---|
| Code | Chat lines, vote cards, vote results, banners cut right: 18 of 93 before the work, 84 of 93 after; free | Sure on the test set; 9 cases still fail |
| Models guessing boxes (older test) | Haiku 3 of 36 right, Sonnet 33 of 36, Opus 28 of 29; code with `find` 36 of 36 at no cost | One set |

## Sticker choice (now the effects agent's choice, among up to 3 pieces code finds)
| Who picks | What happened | How sure |
|---|---|---|
| Code tags alone | About a quarter fit | 75 sentences, two judges |
| Haiku | Picks almost none | Same test |
| Sonnet | 7 fits in 9 picks (Opus judge), 5 in 9 (Sonnet judge) | Same test; the owner has not looked at the pieces |
| Opus | Not tested | - |

## Effects (agent 2)
| Model | What happened | Cost | How sure |
|---|---|---|---|
| Haiku | Rated 6 of 10 on the whole video | 81 | One run |
| Sonnet | Rated 7 of 10; blind pair: Sonnet judge split, Opus judge chose Sonnet both orders ("nearly identical") | 586 | One run; not settled |
| Opus | Not run on a whole video | - | - |
Older test (one effect at a time, REPORT 12): with one page of recipes Haiku reached Opus (8.2 against 8.3) at about a thirty-fifth of the cost; aiming at the right player stayed hard for every model.

## Animator (agent 3)
| Model | What happened | Cost (8 slots) | How sure |
|---|---|---|---|
| Sonnet, the old way (drawing) | Lost to the kit | 220 | One run per cell |
| Haiku with the animation kit | Beat Sonnet with the kit | 6 | One run; judges saw 2 frames a second |
| Sonnet with the kit | - | 130 | - |
| Opus with the kit | Against Sonnet: split | 230 | - |
The weak part is the kit (no real kill, report splash, vent lid, acid melt), not the model.

## Finisher (agent 4: captions, music, sounds)
| Who | What happened | How sure |
|---|---|---|
| Code (captions) | 258 captions, every word | Sure |
| Haiku (music and sounds) | Laid no music at all; 2 alarms for 4 banners | One run |
| Code (music and sounds by rule) | Music always, an alarm on every banner, whooshes by rule | Measured only: nobody has listened |
Now code lays them first and the finisher (Opus) checks them against the rules.

## Workflow reviewer (the fit check)
| Who | What happened | Cost | How sure |
|---|---|---|---|
| Code | Found all 5 planted faults, no false alarm | 0 | One test set |
| Haiku reading the log | 4 of 5, up to 8 false alarms | 4 to 5 | One test set |
Now code finds and the reviewer (Opus) decides whose each problem is.

## Final reviewer
| Model | What happened (against 17 faults seen by eye) | Cost | How sure |
|---|---|---|---|
| Opus | Found 7 to 10 | 146 to 175 | One video |
| Sonnet | Found 3, and its answer was broken | - | One video |
Neither saw the wrong chat lines; code did.

## Judges (tests only, never in a video's cost)
| Model | What happened | How sure |
|---|---|---|
| Sonnet | Good first judge; prefers the shorter video, misses story beats | Checked with spoiled copies |
| Opus | Catches a missing key beat Sonnet misses | Checked with spoiled copies |
| Haiku | Flips its verdict with the order: not a judge | Checked |

## A whole video (the best run before today's change)
About 1,330 credits with Sonnet effects (767 in the run's record plus 560 for the allocator), about 7 minutes in a folder used before, about 16 in a new one. Rated 7 of 10 by the Opus rater. The new workflow (every box on Opus, the script and voice inside the run) has never run on a whole video: its cost is not known.
