# Among Us, wave 3: a reason for every vote (24 December 2026)

1. The added step is ONE Haiku call: **$0.0018 to $0.0028 and 13 to 21 s** a video. A whole further video: about $0.012.
2. It was never right the first time: 2, 2 and 3 tries. Code refused, a retry fixed it, 3 runs of 3.
3. Opus's five worst faults: **all five are gone** (judged by ten stills of run 3).
4. Code now catches **all five by itself** on wave 2's video. The checks were written knowing those faults.
5. Opus's new scores: **logic 4 of 10** (before 4), **style 6 of 10** (before 5.5). The look cost **$0.04, 15 s**.
6. So the facts are no longer FALSE, but the reasons are WEAK. "BEN was alone" fits everybody.
7. The best clue (CAL stood next to the body's room with MAX) was on the sheet and Haiku dropped it.
8. The style repairs work: no whole-map shot, rooms visible in the dark, a 3 s end card, movement from second 0.
9. Video: `best.mp4` (run 3, 60 s, silent). Stills: `stills_best.jpg`. Opus's words: `OPUS.md`.
10. Nobody has watched it move. The first price with the Sonnet drawing is still $0.19.

## What I changed
- Way 5 of wave 2 (one Haiku script, code keeps time), drawings reused as they were (kit 1 or 2).
- The order: **exactly 5 on board** (1 impostor, 4 crew) instead of 8, so "impostor wins" follows.
- `kit/who.py` (free): every second who is in which room, who saw whom, who could have reached the body's room.
- `kit/w3.py`: the one Haiku call gives each vote a fact from that sheet and two lines about the thrown-out one.
  Code refuses a fact the sheet lacks, a vote against what the voter saw, a tie, a claim the fact does not hold.
  Retries: at most two, with the faults named.
- `kit/repair.py` (free, no new call): the style repairs on the three runs. It checks that the sheet's facts and
  Haiku's reasons still hold after them (yes, 3 of 3).
  - Each vote now shows its reason on screen ("MAX: BEN was with DIO."), written by code from the fact Haiku picked.
  - Votes 2.2 s apart; end card from 3 s before the end. The order's rule "end at most second 56" is now 57.
  - The camera goes to the impostor at second 0.1; never the whole map; never smaller than a set closeness.
  - Lights out 32% less dark. A line moves lower or higher when it would cover a head.

## Opus's five worst faults
| fault in wave 2's video | gone in wave 3? (run 3) | code catches it on wave 2? |
|---|---|---|
| 1 "Impostor wins" with four crew alive | gone: one against one | yes |
| 2 "OTTO was nearby", not true | gone: lines come from the sheet | yes |
| 3 KIKI votes against what she saw | gone: code refuses it | yes |
| 4 two votes for REX with no reason | gone as a rule: all four votes say why (two seen in stills) | yes |
| 5 "REX votes OTTO too" 2.3 s late | gone: each vote's line starts with its vote | yes |

## The checks (`kit/checks.py`, free)
| check | wave 2 best (1.2) | wave 3 before the repairs | after, runs 1 / 2 / 3 |
|---|---|---|---|
| win, "nearby", vote against seen, no reason | all found | none | none |
| reason not on screen | 5 votes | 3 votes | none |
| line far from its event | 2 | 1 | 0 / 1 (false alarm) / 0 |
| same sentence twice | 2 | none | none |
| line over a head | 4 (one is Opus's OTTO) | not run | 2 / 1 / 0 |
| still over 2 s at start or end | start | start, end | none |
| whole-map shots, figures tiny | 3 stretches | 2 stretches | none |
| end card over 5 s | yes | yes | none |
| dark part, brightness of 255 (25 wanted) | 15 | 19 | run 3: 29 |

## Price and time
| run | tries | step $ | step s | whole video $ without the $0.18 drawing |
|---|---|---|---|---|
| 1 | 2 | 0.0024 | 18 | 0.0116 |
| 2 | 2 | 0.0018 | 13 | 0.0105 |
| 3 | 3 | 0.0028 | 21 | 0.0120 |

Render: 104 s for the minute. Model money of this wave: about $0.034 Haiku in the three runs, $0.04 Opus.

## Still wrong (Opus's list, and mine)
- The charges are weak: "alone" and "was with the victim at the start" prove nothing, and the accused never answers.
- The best clue is dropped. Code lets Haiku pick ANY suspicious fact. Next step to try, free: code ranks the facts
  (near just after the kill first, "alone" last) and refuses a weak one when a strong one exists.
- The lights go out with no cause; victims walk off with no reason. The order needs both as events.
- Nobody rethinks after the wrong one is thrown out.
- The reason is a sentence, not a picture: the viewer never sees the moment.
- With 5 on board the station feels empty. The end card says "MAX was the impostor" though second 0 said so.
- Run 3 was picked by me as the best of three from their lines; only its stills were looked at.

Run again (from the app's folder): `python "research/workers by role/among us wave 3/kit/repair.py" build | stills 3 | film 3`.
`w3.py 1 2 3` makes new paid runs and deletes the old ones. Nothing is committed.
