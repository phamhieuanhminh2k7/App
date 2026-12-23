# Data story: report (night of 23 to 24 December 2026)

A film is one file, `story.json`: posters one after another, each with a chart; numbers only as references into a table; every movement hangs on a spoken word. `kit/story.py` draws it.

## Proven (pictures opened, numbers measured)
- **The kit**: huge numbers, a hundred dots or people, bars with the old state as a dashed line, lines, how many times larger, a part of one coin. Code finds typed numbers, a said number that is not shown, letters over letters, empty or dead pictures, and the strong colour used for a second thing.
- **The voice**: one call for a script, through `engine/voice.py`. The app's own word timing loses the numbers ("100" against "one hundred"); `kit/listen.py` finds them.
- **A cheap fresh agent makes a usable video at the first try with the skill**: Sonnet twice, Haiku twice, 5 to 7 minutes each; one of them with its own script and voice.
- **In the app**: "The end of British coal", from one sentence and a table to the film with voice, all Sonnet, no gates, 855 credits, 7 minutes, no break. Its own final judge: 6 of 10. A second one on CO2, 953 credits, 7 of 10: it stuck once on a fault of the kit, which was repaired, and went on without paying anything twice.
- `python tools/test_flow.py`: 263 passed.

## Not proven
- **Nobody has watched any film move or heard any voice.** Pictures were judged as stills, the sound by transcript and loudness.
- The owner has judged nothing. A real phone was not tried.
- The last repairs of the kit were not tried by another fresh helper.
- The figures were read on pages through a tool that summarises; the study behind the model video was not opened.
- The bar race inside `story.json` was looked at in stills only.
- Notes of the owner on such a film; gates.

## The best of each step
| Step | File |
|---|---|
| Tests | `tests/words/beats.mp4`, `tests/units/2 coins.mp4` |
| Remake of "Wealth Inequality in America" | **`remake/poster/film voice.mp4`** (best of all; hand-drawn code by Opus); `remake/camera/film voice.mp4` has the best single moments |
| The same story from the simple file | `kit/example/out/film.mp4` |
| From the skill alone | `from skill/sonnet 2/out/film.mp4` |
| In the app | `app run/result co2/video.mp4`, `app run/result coal/video.mp4` |

## What still makes it look cheap
The line chart is small (both final judges said so); the bottom quarter is only ornament; every film has the same five papers and one typeface. The hand-made `poster` is clearly better: its last picture is an event, theirs is a number.

## For whoever goes on
`FAILURES.md` (23 wrong turns as types), `remake/JUDGED.md`, `from skill/JUDGED.md`, `app run/real run.md`. Shared code touched: one line in `engine/flow_tools.py`, one word in `tools/project_standin.py`; new: `engine/flow_tools_data.py`, `.claude/skills/data-story/SKILL.md`.
