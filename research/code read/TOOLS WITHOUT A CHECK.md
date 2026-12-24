# The code tools without a check of what they do (24 December 2026)

The read of the code found 21 of 24 tools that only stand-ins replace in the checks: a mistake in them shows at the first real run, after the agents were paid.
**Three now have a real case, in `python tools/test_tools.py` (half a minute, nothing paid, 15 cases): `talk_cut`, `map_voice`, `map_film`.** 18 are left.
Chosen because: `talk_cut` cuts the owner's own sound; `map_voice` is the way all paid voices go (ceiling, booking, never twice); `map_film` draws a whole film with Chrome, voice and mp4.
"Fails today" = by reading the code, not tried. "Heavy" = it draws in Chrome or the game: it takes the PC's one lock, so it runs last and never beside another.

| Tool | The one case that would prove it | Heavy |
|---|---|---|
| `talk_ears` | a real take of 36 s with its `words.json` beside it: every word stands in one numbered sentence, "$20" and "-ish" are one word, a line that follows without a pause has its ~ | no |
| `talk_piece` | two passages: exactly their sentences, "cut: N seconds" between them, and the length it says is the length of the list | no |
| **`talk_cut`** | **done**: as long as its passages, nothing of what lies between, edges in the quiet, captions word for word, a wrong passage refused | - |
| `mc_places` | needs the game: one small place built, three pictures, not black. Then a SECOND video with another place: the first is not shown as "as it was" (finding 13: fails today) | yes, game |
| `mc_draft` | one shot with correct code and one with a mistake: six stills for the first, the mistake in words for the second; no change means nothing filmed again | yes, game |
| `mc_shoot` | a shot of 15 pictures: 15 files, none black, the count of standing pictures is right for a figure that does not move | yes, game |
| `mc_finish` | 60 plain pictures and a script that is NOT "Minecraft Recipes Are Broken": 2 seconds long, and this script's words in the subtitles (finding 10: fails today; write it together with the repair) | small |
| `map_words` | a script with "ship" twice: the second is `ship#2`, seconds only rise, the length fits 190 words a minute | no |
| **`map_voice`** | **done**: the ceiling asked first, the price booked once, the same words not paid again, a refusal books nothing and says NO VOICE | - |
| `map_draft` | the small film of `test_tools.py`: one sheet with a picture for each second and its words; a film file that cannot be drawn gives the red card | yes |
| **`map_film`** | **done**: 1080 x 1920, as long as the narration, with the voice, the country turns yellow, an unknown thing refused | - |
| `ws_voice` | as `map_voice`, and the silence of 1.1 s that was asked for is measured in the sound. The booking fails today (finding 22): write it together with the repair | no |
| `ws_look` | a score of three screens: one picture for each new word, and the word is in the picture | small |
| `ws_film` | the same score: as long as the voice, a program that breaks after the mp4 is not taken for finished (it is today) | yes |
| `data_voice` | as `map_voice`, with numbers: "$3 billion" and "43%" in the script each get the second they are said | no |
| `data_draft` | a story of one bar chart: a sheet for each change; a bar's length on the picture fits its number | yes |
| `data_film` | the same story: size, length, voice, and the number at the end is the one in the data | yes |
| `ex_voice` | as `map_voice`; and a script changed twice does not leave the older seconds pointing at the newer sound. Fails today (findings 17 of `5 tools.md`, 22) | no |
| `ex_cast` | two shared things: two sheets, not empty; a mistake in the code of one is said and the other is still drawn | yes |
| `ex_draft` | two shots, one changed: only that one is drawn again; a shot with a mistake gives its error in words | yes |
| `ex_film` | two shots of 1 second: 60 pictures, the voice under them; Stop ends its Chrome within seconds (finding 11: fails today) | yes |

**Next most worth it:** `mc_finish` (with its repair), `ws_voice` with `ex_voice` (credits not booked), `data_film`.
**Newer than the read, also without a real case:** `part_free`, `part_ground`, `part_look`, `part_join`, `part_sound`, `tut_map`, `tut_walk`, `tut_draft`, `tut_film`. Their files were still being written when this was; for `tut_film` and `part_sound` begin with the voice and the owner's sounds (what is paid, what is his).
How to write one: `Job` in `tools/test_tools.py` is all a tool needs; a voice is always a real take from `cache\voices`, never a made sound.
