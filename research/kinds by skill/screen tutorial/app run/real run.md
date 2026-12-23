# Two tutorials made inside the app (24 December 2026, 01:14 and 01:25)
A test copy of the app (own skills, projects, settings, port 8791), all agents **Sonnet 5.6**, no gates. Page: SVGOMG, a public page that makes drawing files lighter. Nothing in the results was corrected by hand.

| Step | Run 1 credits, seconds | Run 2 credits |
|---|---|---|
| Reads the page: presses every button once (code) | 0, 29 s | 0 |
| Pathfinder: the acts, really walked | 85, 39 s | 90 |
| Walks the path (code) | 0, 11 s | 0 |
| Witness (crew, new in run 2): what is seen after each act | - | 74 |
| Writer: the whole order | 318, 145 s | 295 |
| Draws the draft (code) | 0, 38 s | 0 |
| Picture judge (crew): sent back twice in both runs | 149, 35 s | 131 |
| Speaks and films (code; run 1 with the real voice) | 11, 97 s | 0 |
| Final judge (crew) | 147, 37 s | did not run |
| **Together** | **709 credits, 7 minutes** | **591 credits, 4.5 minutes** |

**Run 1** (`result 1/video.mp4`, 43.5 s, real voice, all 119 words heard back by transcript) ran to its end at the first real try. Its judge: 5 to 6 of 10.
**Run 2** (`result 2 silent/video.mp4`, 49 s, no voice asked for on purpose) stopped at its very last step: the Claude plan's usage limit. The film was made. The last judge can be run with `go_on silent` after 03:40.

## What was wrong
1. Run 1: the viewer is told to look for damage and never sees any. The Writer gets no pictures. Repair: the Witness.
2. Run 1: the agent used `prepare` to enlarge the letters of the real page and to hide its messages. **So run 1 does not show the page exactly as it is.** Code refuses this now.
3. Run 2 reads better and calmer, but **its line "This car still looks fine at zero" is false**: enlarged, the tyres are cut flat. The Witness had written "not visible" from small pictures. Repair: he gets the changed part large, before and after. Rehearsed with stand-ins only, NOT run with models.
4. Before the real runs, rehearsals showed: only one correction after a code check; a picture copied after its folder was written over.

## Gaps of the engine
- An agent that writes cannot see a picture; only a crew can.
- A code check sends an answer back once, not until it is right.
- What one judge doubts and does not send back is read by nobody.
- Haiku cannot be chosen. The usage limit is met only when it is reached.

## Run it again
`python "research/kinds by skill/screen tutorial/app run/run_in_app.py" real` (with `silent` behind it: no voice is asked for); `rehearse` is free.
Another page: change `IDEA` (its line `Page:`) and `TITLE`.
