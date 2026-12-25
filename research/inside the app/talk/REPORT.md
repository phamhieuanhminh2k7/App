# One Editor and one Maker, both Opus, make a short out of a raw talk (25 December 2026)

The owner on the first two: "seriously, both video looks good ... you can go with that version and bring the cost down now".

**The project** "Talk Short (Opus)" in his app (`workflow.png`): the raw talk -> Listener (code) -> **Editor** (Opus 5.6: chooses 45 to 60 s, plans them row by row) -> the user's yes on the plan -> Footage (code) -> **Maker** (Opus 5.6: draws everything over, under and beside the speakers) with Fine edge (code) beside it -> Film and sound (code) -> the short. No other model.

## The films (in `cache/talk short/<video>/maker/films/`, never in git)
| | A "Two astronauts" | B "Daniel speaks" | C "Black holes are not a funnel" | D "Xiaolu Guo" |
|---|---|---|---|---|
| Final film | `film v2.mp4`; before the note: `before the note.mp4` | `film v1.mp4`; `before the note.mp4` | at work | at work |
| The talk, and what its licence asks | NASA, Jessica Meir and Christina Koch; public domain | Daniel, recorded by Wikitongues, Inc; **CC BY-SA 4.0: name the author, link the licence, say it was changed, and the short falls under the same licence** | NASA Curious Universe, Jacob Pinter and Ronald Gamble; public domain; its music is by others, so the part with the narrator's music was left out | Xiaolu Guo with Anita Sethi, English PEN (englishpen1921); **CC BY 3.0: name them, link the licence, say it was changed**; Commons has not yet confirmed the licence |
| Length, size | 52.4 s, 7 passages, 1920 x 1080 | 52.6 s, 13 passages, 1080 x 1920 | 59.8 s, 1920 x 1080 | 57.3 s, 17 passages, 1920 x 1080 |
| The picture that carries it | eight classroom chairs, one blue | a cherry, a twig, nine cherries that ripen with his nine phrases | a black ball that eats the first sentence; one blue star | a printing block: the Chinese "I", blank, the English I |
| Editor | 1,365 credits, 4 min | 1,617, 5 min | 1,714, 5 min | 1,406, 3 min |
| Maker until "done" | 8,573, 52 min | 5,965, 42 min | | |
| The user's one note | 1,775, 10 min | 2,647, 24 min | | |
| **All** | **11,713 = $11.71** | **10,229 = $10.23** | | |
Tokens: A new 748,003, read again 6,717,062, written 217,288; B new 638,442, again 6,185,683, written 191,765. Prices seen in the log: $8, $0.20, $20 a million.

## What step 1 lacked and is there now
- **The plan**: each row says seconds, sentence, what the viewer feels, where the speaker is, the picture, WHY this sentence needs it, the stressed word, how it comes and goes, what it takes from the store. Code refuses holes, wrong seconds, empty cells. Writing it cost 2% of the money and decides the film.
- **The store** (`skills/Talk Short (Opus) (its things)/store/`): step 1's 27 kinds of moving pictures as code with neutral words, 30 drawn things, its ray tracer, the style in words and numbers, its record; nothing of the example itself. A and B took hardly any code from it, they used it as a model. For C and D it also holds the films A and B (code, things, sheets, records) and `LESSONS.md`.

## The proof of A and B
- Every picture by code: no standstill in A; in B 0.9 s at 12.6 s, meant (the cherry at rest on "fruit"); none doubled, none flashing.
- The finished films heard again by the app's listener: A 206 of 206 words, plus a scrap at 12.8 s and her own "it's still" at 15.0; B 69 of 69.
- Sound: A -15.3, B -16.0 LUFS, highest peak -1.6 dB, voice 21 and 18 dB over all under it in the middle. In B the last tone at 41.2 s ("ting") lies over a short silence. Music and sounds are the app's own, asked for by the Editor.
- Known faults left in: B, 0.3 to 1.9 s: "My" and "favorite" stand up to 0.8 s before he says them (the listener's seconds). A: threads touch "back and forth" at 34 s.
- **Beside the owner's example** (my eyes, two pictures a second and strips): in light, material, letters, entries and passages both reach it; things that only fit this talk go beyond what our redraw had. Below it: B has long stretches of the same face with only words, and footage of a phone; A shows fine stripes in the blurred chair at 1.1 s. Nobody of us has watched them move or listened; the owner has.

## The capture (`capture/`)
`BOTH.md` side by side; per video `works.md` (every kind of work with calls, tokens, credits, what it saw before, what it gave, corrections, store), `plan.md`, records, the agents' own lists of works, `steps.md`, call by call, every changed line. The scripts: `capture.py`, `works.py`, `capture_works.py`. The one number to keep: looking and correcting rows and letters cost five times the first building of them.

## What the app lacked, and what was built
| It lacked | Now |
|---|---|
| A bench for any picture size, with footage inside the page | `bench.py`, `bench_talk.py` (tools of both agents), `bench_talk_work.py` (the boxes), `flow_tools_talkshort.py`; check `tools/test_bench_talk.py`, 18 ok |
| A cut that counts itself | the tool `cut`: clean edges, length, new seconds, pictures at the joins |
| The speaker without his background | drafts at once by the small model (0.15 s a picture); the fine edge on the processor beside the Maker, at most ten minutes |
| Stop left a hidden Chrome | the camera ends itself when who called it is gone |
| A user's bench record that says what work cost | tokens laid to kinds from the log |
**What broke**: the fine model took 15.8 of 16 GB of graphics memory (stopped at once; it never goes to the card now); long background work at the front of the line held up everybody (it gives way now); one input for 17 passages held 5 GB and made the lock refuse others; the listener and the face tool asked for the PC alone; peaks at -0.1 dB and a low tone over the voice (repaired in the film box); the app takes no files from outside its folders, so working copies of the talks lie in `cache/talk short/given`.

## C and D: state at 20:49, and how to go on
Both plans stand and are approved (`capture/<video>/plan.md`), the footage and the drafts of the cut-out speaker are made, both Makers have begun (C since 20:42, D since 20:39). Until then: C 2,788 credits (Editor 1,714), D 2,540 (Editor 1,406). **No film of them exists yet.**
If the usage ends in the middle: nothing is lost. Pages, every version of every file, records and calls lie in `cache/talk short/<video>/maker/`. When there is usage again, either press go on in the app on the video, or
`python "research/inside the app/talk/go.py" run C` (and `run D`); if the Maker shows as failed: `go.py again C maker`. It is told that it was broken off, reads its own files and goes on. When it says done, the film is cut by itself; after a note the picture waits for a yes: `go.py yes C page`. State of all: `go.py state`.
Then: `python "research/inside the app/talk/capture.py"` (records, plans, steps) and `works.py` for the tokens by kind (add the two names in its last lines), `check.py code C` for every picture and the sound.
What C and D are to show: whether the store with two finished films saves money. Not known yet. So far their Makers read more of it (12 and 13 calls against 9 and 10) before the first line of code.

**Checks at 20:53** (after all changes): `test_flow` 270 passed, `test_runs` 81, `test_bench` 20, `test_bench_talk` 18, none failed.
Shared files touched: `engine/tools.py` (2 lines: which bench an agent gets), `engine/safe.py` (the sort "cutout"), `engine/flow_tools_studio.py` (last 2 lines: the new boxes are loaded), `engine/bench.py`, `bench_work.py`, `bench_shot.mjs`; `common.py` and `cutout.py` of "tools for the speaker". Not touched: `CLAUDE.md` (nothing of this stands there yet).
