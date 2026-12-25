# Four faults that the day's videos found, repaired (25 December 2026, 20:30)

Every repair is in the engine with a free check. No model was called, nothing was filmed. A running app has them only after it is started again.

| Fault | Where it came from | What happens now | Check |
|---|---|---|---|
| Things seen from high up were empty (video 5, four notes) | The game draws a thing only when the spot it was PUT on is in the picture. The kit put everything 2 blocks above the ground and lifted only the drawing | Everything is put near what the camera aims at, and moved along when the camera leaves that spot (up, down, to the side). Near the ground nothing changes. `unseen()` goes through the finished job picture by picture and refuses a shot in which a thing would not be drawn | `test_short.py`: at height 40 the things are put at 41, where the camera aims; the drawing ends at exactly 40; falling, far to the side, near the ground; a job as the old kit wrote it is refused |
| A film without subtitles (video 6) | The Cut went on when no line could be read | The Cut stops before it works: "I make no film without subtitles: the script has 4 words and I could read no line of what Subtitles gave...", also when only some words are covered. Then: a note to that agent, and Go on. A kind without subtitles, or subtitles he went without, is cut as before | `test_short.py`, three cases |
| His yes after a note silenced the checker | An older rule in `flow.py` (`approve`, `routes`): what he approved after his own note is never sent back. But he says yes before the stills exist, so the checker had not read that version | The yes no longer silences a reviewer. See below | `test_flow.py`, six cases changed or new |
| The export left the shelf behind | `desk.py`, `export` and `bring` | The project's file carries the shelf of code things and the folder of drawn things, never videos. Checked on the way in: only what a shelf can hold, and only code of the closed kit. A shelf left by an older project of that name is renamed, not deleted | `test_desk.py`, two cases |

## The yes and the reviewer: what was chosen
Two ways were possible: ask for the yes only after the reviewer has read, or let the yes not silence him. The second is the smaller change and is built.
- A reviewer may send the work back also after a yes: twice at most, as always.
- What changes then waits for his yes again, so nothing he approved is replaced without him. Two things that changed together ask once.
- The reviewer is told never to ask for the opposite of the note; the maker is told that the note stands, whoever asks for the opposite.
**This changes an older rule** ("a reviewer tells him, and sends nothing back", from the first real runs) and three of its checks were rewritten. The price: up to two more questions to him after a note, each still before the new stills. If that is too many, the other way has to be built.

## Checks after the changes
test_flow 270, test_runs 81, test_short 51, test_desk 86, test_security 65, test_skills 66, test_lead 70, test_relay 60, test_grow 69, test_block 64, test_one_truth 37, test_words 13: none failed.
Red, not looked into by me beyond the line that fails: `test_bench.py` breaks off (`bench_work.py` now writes a time into `asked`, where the check's stand-in keeps a list); `test_bench_split.py` 13 of 14 (the list of tools that hear a reviewer). Both lie in files other leads were changing. `test_sound.py` 123 of 124: it names line 10 of `tools/test_bench_talk.py` (another lead's check), which makes a sound with ffmpeg for its test film; that breaks the rule that nobody makes anything heard, also for a test. Left for its owner.
`test_tools.py` and `test_measure.py` stood in the line for heavy work and were not seen to the end; `test_phone.py` 106, none failed. The page checks in a browser were not run.
`check_all.py` was not run.

## Not proven
- The height in the game itself. A game of its own (`C:\Users\Quan\mc-film\mod6`) was started for one still and closed again before filming, because memory stood at 75 to 79%. To do it: start it as the skill `minecraft-film` says, film `s.block('cube', 'gold_block', (0, 40, 0))` with `s.cam((0, 41, -6), (0, 41, 0))`. Then delete `mod6` (534 MB).
- That a thing whose spot moves during a shot does not flicker: labels have always moved this way, but no film with the new kit was looked at.
- Stills made before the repair stay as they are until the code of their shot changes: the number of the kit was left alone, else every finished video would be filmed again.
- The export was tried with small made-up shelves, not with the real "Minecraft Short".

## Notes for the next session
`CLAUDE.md` and `NEXT MORNING.md` are brought to 25 December, 20:30.
