# Worked example: meme Shorts from the owner's game (format `meme_short`, 2026-12-18)

Material: three 22-30 s clips of one game (a vote, the ejection, "X was An Impostor"), the owner's sound effects, no narrator.
Examples: Opus in the app's chat made "meme 1" and "meme 2" (test copy, `cache/fmtcopy`), with two and one owner notes.
A third clip was made by the flagship (for the judge) and by the workflow. Prices: what `claude -p` reports (agents) or the
diary's token count at list price (the chat). One run per cell, two examples: differences under 0.6 of 10 are noise.

## The jobs (take-apart by Opus, $0.28)
edit list (variable: which seconds, order, lengths, what each shot shows, captions, hits, the role of each shot) ->
aim (variable, needs eyes: camera and cut-outs) / caption look and timing (fixed) / effects and ways in (fixed, by role) ->
sound (fixed, by role: whoosh on every cut, long whoosh into results and ejection, hits, vine boom at the reveal, win jingle).

## Replay results (score of 10 = code 0-5 + blind judge 0-5)
| Job | Opus (the flagship doing it again) | Sonnet | Haiku | Code | Now | Verdict |
|---|---|---|---|---|---|---|
| edit list, no pictures | 8.2, $0.060 | L2 7.8, $0.021 | L2 6.2, $0.002 | - | (v1-v2: Sonnet) | looked like "down a lot"; failed on the new clip |
| edit list, with a sheet of the clip | 7.8, $0.094 | L2 6.8, $0.038 | L2 6.2, $0.003 | - | Opus L2 | stays with the strong model (Haiku 31x cheaper, 1.6 lower) |
| aim | 7.3, $0.136 | L2 7.8, $0.105 (1 run) | L2 7.1, $0.008; L1 7.0, $0.015 | - | Haiku L2 | down a lot, 17x |
| caption look, timing | - | - | L1 5.8, $0.002 | 6.9, $0 | code | down a lot |
| effects, ways in | - | - | L1 7.9, $0.006 | 7.7, $0 | code | down a lot |
| sound | - | - | L1 6.0, $0.002 | 6.2, $0 | code | down a lot (judged by code only: nobody hears) |
The accepted videos themselves got 2.6-3.8 of 5 from the blind judge, often below the replays: the yardstick is the flagship
doing the job again, not the accepted file.

## One video
| Who | Cost | Time | Blind judge (of 5) |
|---|---|---|---|
| Flagship (Opus chat), first build of an example | $1.26 / $1.97 | 3.5 min | - |
| Same, with the owner's notes in a long chat | $2.70 / $4.04 | - | - |
| Flagship, third clip, fresh chat | $1.30 | 3.3 min | 3.4-3.6 |
| Workflow v2 (Sonnet edit list, blind) | $0.04 | 1 min | 2.4 |
| Same with an Opus edit list, blind | $0.10 | 1 min | 2.0 |
| Workflow v4 (Opus edit list with the clip sheet, Haiku aimers, code) | $0.09 | 1 min | 2.0-2.4 |
The workflow is 14x cheaper and about 1 point of 5 lower: a grey zone, so the owner decides (and the first 3 of a version go to him anyway).

## What went wrong on the way (each is now in the skill or the code)
- v1 stored a pointer instead of the aim instructions: the crew aimed blind. Store the texts themselves in workflow.json.
- Exact calls inside a brief: the runner's promise check took every quoted word for a text to find; quotes stripped made recipes
  unreadable. Calls and recipes go in the plan's notes.
- The edit list writer without the clip copied the example's ending ("FROM SECOND ONE:") and froze the reveal 9 s.
- The take-apart's crop rule ("about 1000 x 110 px") came from one clip with big chat text: on the next clip the words were tiny.
  A rule marked sure from two examples can still be specific to them; the judge found it.
- The test chat wrote the owner's rules into the owner's own memory folder (undone). Start test copies with auto memory off.

## Updates
| Change | How | Cost | Time |
|---|---|---|---|
| "Captions a bit lower and smaller" (from now on) | Haiku sorts it: param; workflow v5; code re-checks both examples | $0.0005 | 6 s |
| "End on the game's ending screen, reveal under 4 s, no reused captions" + the judge's "the edit list writer must see the clip" | rule + a structural change to one job; that job replayed with 3 models on 2 examples, one run, one judge | about $0.60 | 6 min |
| "Crop chat lines tightly" (from the judge) | rule for one job; one run, one judge | $0.06 | 2 min |
| Building it anew | 2 flagship examples + take-apart + replays | about $9.3 | about 1 h |
