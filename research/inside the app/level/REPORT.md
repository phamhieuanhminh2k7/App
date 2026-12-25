# Step 1: one Opus agent makes the whole picture, inside the app (25 December, final state 17:50, stopped on the owner's word)

**The project** "Level Test (Opus alone)" (`workflow.png`): the reference film, its sound, its words with their seconds -> ONE agent, "Maker of the picture" (Opus 5.6) -> one code tool, "Film and sound". No reviewer, no other model.
**The film**: v1, 49.3 s, with the reference's own untouched sound: `cache/level test/ai_gives_you_unlimited_employees/films/` (`film v1.mp4` green places, `film v1 black.mp4`, `both v1, the original above.mp4`, three side-by-side sheets). Never in git.
**In one line**: v1 reaches the original's finish in most moments, but it is a REDRAW: nearly every picture is the original's idea drawn again. It proves that Opus can draw at that level. It does not prove that Opus can plan a video.

## The rounds
| Round | What happened | Minutes of work | Credits |
|---|---|---|---|
| 0 | The service refused the first message (below) | 0 | 44 |
| 1 | Watched, began its own ray tracer; stopped by me: Windows' shader compiler hung | 11 | 1,458 |
| 2 | Watched again, made all of v1, filmed the whole 3 times, said itself that it was done | 31 | 7,695 |
| 3 | My one note as the user: own pictures instead of the original's, no foreign marks, its weakest seconds. Stopped after 41 minutes; of those, 26 were two drawings that never finished | 41 | 2,441 |
| All | 302 tool calls, 231 pictures seen; 790,988 tokens new, 5,799,744 read again, 202,633 written | 83 | 11,638 |

Round 3 is NOT in any film: the page code is still v1's, only some new things are drawn. So nothing newer could be cut.

## Where v1 reaches the original and where not (my eyes: one pair a second over the whole; five pairs a second at 0-12.2 and 24.4-36.8)
| Seconds | |
|---|---|
| 1.3-2.6, 4.9-6.7, 11.2-13, 16-17, 18.3-21.7, 32.3-34.5, 37.9-41.3, 43-49 (light pages) | **Reaches it**: paper, soft shadows, letters, blurred entries, lines that draw themselves, the big word woven through the tower. Side by side at one a second they are hard to tell apart |
| 22-24, 25, 30.5-32.2 (cards, typed word, army and 3,000) | **Reaches it** in layers and letters |
| 0-1.3 | Close; the original's hard white blocks between pictures are missing |
| 8.5-11.2 (blue hall) | **Below**: a crowd of clay heads instead of the man's own copies, flatter |
| 25.6-27.4 (empty office) | Close; the original looks filmed, this looks computed |
| 27.4-28.4 | **Below**: he enters with less force; the word fades in where the original's stands at once |
| 34.5-36.9 and every view of the people | **Below**: the green outlines are rough, hands missing or wrong, the head up to 150 points off at 36.8 (its own estimate). With green areas the feeling of these shots cannot be judged |
| Movement as a whole | **Calmer**: movement from picture to picture is 0.67 in the middle against 1.62. Part of that is the missing person; how much is not measured |
Code over all 1,233 pictures: no single wrong picture, no letters cut by the edge; one standstill of half a second at 41.4-41.96. It carries the original channel's mark and its sponsor's box: not for publishing.

## What the app lacked, and what was built
The app could hand one agent some texts and pictures once and take one answer. Now an agent can have a workbench: it looks, writes, films, looks at itself beside the reference, as often as it wants. Free check `python tools/test_bench.py`: 20 ok; `test_flow` 267, `test_runs` 81 (both run at 16:20, before the later changes, which touched only the bench's own files).

## The refusal
The first order asked the agent to write down what it rejected and why. The service refused it as a request for the model's internal reasoning. I made the request itself smaller, once: a production record (what was made, for which seconds, what was compared, what changed). **So "why" is not in the material.** For step 2 let the agent make a PLAN as a piece of work (a normal product, like a shot list) and break the workflow down from the plan, the calls and the changes, not from its thinking.

# FOR THE NEXT RUN
## The 12 tools and how an agent gets them
`reference` (any second, a part enlarged, consecutive pictures), `words`, `files`, `read`, `write`, `change`, `draw` (heavy things once, as see-through PNG), `shelf` (the app's clay pictures), `look` (its own picture under the reference's), `film` (every picture, and what code saw), `log` (the production record). That is 11; the count of 12 in PROGRESS.md was wrong.
- `engine/bench.py`: the tools (`TOOLS`, one function each, `do` is the door). `engine/bench_shot.mjs`: the hidden Chrome. `engine/bench_work.py`: `work` (the agent's step), `film` (the box after it), `given` (reads the lines `film:` and `watched:`), `ledger` (tokens by kind).
- `engine/tools.py` hands them out when the agent's tool list begins with `reference`. An agent gets them by a step with `"tool": "bench"`; the film box is `"tool": "bench_film"` (`engine/flow_tools_bench.py`, loaded by the last line of `flow_tools_studio.py`).
- The project is made by `go.py project` here; the agent's text is `engine/kinds/bench/maker.md`. Changes in `bench*.py` count from the next talk, nothing is restarted. A process of the app that has not loaded the boxes yet gets them by the route `flow/tools/fresh`.
- **Raw talk footage**: `look` and `bench_film` always compare with the film named in `film:`. The page cannot show footage: nobody has tried a video inside it (drawing its stills by `seek` would be the way). Both have to be built.
- A film must have been watched by the app first (`words.json`, `code.json`).

## What can be carried over (all in `cache/level test/ai_gives_you_unlimited_employees/`)
| What | Where |
|---|---|
| Its ray tracer (light, clay, paper, see-through ground) and the scenes built on it | `page/rt/core.js`; `people.js`, `infinity`, `tower`, `office`, `paper`, `robot`, `table`, `props`; from round 3 `chain`, `throne`, `frame` (tried, not finished), `maze` (do not reuse) |
| The drawn things | `page/art/` (14: microphone, laptop lid, cup, chair, bust, tower, office, paper heap, robots, table...), `page/seq/chain_*` (31 pictures of a paper chain opening) |
| The page: letters, camera, blur, paper, light (`lib.js`), the room (`set.js`: holds the foreign marks, take them out), the 27 shots (`film.js`) | `page/`; v1 as it was: `saved v1/` |
| The style in its own words ("What stays the same through the whole film") | `kinds of work.md` |
| Its record, 32 entries | `log.jsonl` |
| Every call, joined to its message; every changed line; tokens of every message | `call by call.jsonl`, `changes.txt`, `messages with tokens.jsonl`, made anew by `calls.py` here. Complete: 302 of 302 calls, 69 of 69 writes. Every picture it saw is in `looked/`, every version of a file in `kept/` |
It holds other people's words and pictures: it stays in `cache/`.

## What was slow or broke
- **Shaders**: through Windows' usual way (d3d11) one figure was not done after 100 s; OpenGL drew it twice in 13; Vulkan gave empty pictures. The bench uses OpenGL.
- **The maze**: 15 and 11 minutes in round 3 without one finished picture; most drawings took 3 to 70 seconds. `draw` now ends after 10 minutes, says how many are done and how long it took. **Not yet tried by an agent.**
- **Stop leaves a hidden Chrome behind** when a drawing is at work (I ended it by hand). Not repaired.
- A tool at work no longer counts as "stuck" after ten minutes (`alive` in `bench_work.py`).
- A restarted talk watches everything again: about 1,000 credits.

## What the maker did NOT do
- **It did not plan.** In round 2 it watched and went straight to drawing things; there is no shot list, no idea per sentence, nothing one could have approved. "Do not copy" stood in its order and it copied. Only after my note did it write one entry (17:08) with an own picture for almost every sentence. That list is the only plan there is. A plan with a gate, before the first line of code, is the first thing to add.
- It wrote 26 of its first 28 entries in one go at the end, although told to write as it goes. Only the note, and a reminder the bench now gives after 25 calls, changed that.
- It judged itself done after one round of corrections and named its weak places honestly, but did not correct them.

## Its own list of the kinds of work (from v1; its text: `kinds of work.md`)
| Kind | How often | Code alone? (its view) |
|---|---|---|
| Watch and measure | 62 looks at the reference, 3 at the words | partly |
| Choose the picture for each sentence | 27 shots | no |
| Base: letters, camera, blur, paper | once | reusable |
| Lit things | 31 draw calls | drawing yes, design no |
| The people's places | 27 outlines | probably, with a cut-out tool |
| Room and props | once | placing yes |
| Build the shots | 27 | word timing yes, the rest no |
| Compare and correct | 42 looks, 37 changes | finding offsets partly, judging no |
| Film the whole | 3 | yes |
| Record | 28 entries | partly |
**Tokens per kind are not known.** Its entries came too late: 8,305 of v1's credits lie on one kind, "picture made". What the log does show is the tokens of each message with its calls (`calls.py` prints the table), so a split by kind can be worked out by reading `call by call.jsonl`; nobody has done it.

## Not proven
Nobody has watched it move or listened. 12.2-24.4 and 36.8-49 were judged only at one picture a second. The black version was not looked at by me.
