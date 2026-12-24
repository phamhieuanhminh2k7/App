# Map story: report (23 and 24 December 2026)
**What it is:** one film file; a tool draws a real globe (or the flat school map), a camera, lands that change colour, rise and move, routes, labels, subtitles, and lays the voice under it. Shapes: Natural Earth itself (public domain; `tool/data/SOURCE.md`), countries 1:50m and claimed areas 1:10m, borders thinned to about 38,000 points by `tool/build_world.py`. The earlier source (a copy inside another installed program) is no longer read: the question before publishing is settled (24 December). The finished videos in this folder were made with the earlier shapes.

**Proven (by pictures I opened, and numbers)**
- The tool makes a 50-second film in 2 to 7 minutes. Its checker names faults to a worker who cannot see: a ship on land, an empty map, words cut off.
- A cheap agent with only the skill makes a usable film at the first try: Sonnet 2 of 2 (sizes, detour). Haiku 1 good-enough, dull (border); 1 failed (flight); 1 usable (flight 2) after the tool refused broken films. The Sonnet and Haiku orders were different ones.
- In a test copy of the app: Sonnet agents, one run, to the end, with voice, 1,640 credits.
- The real voice, made once for each of two scripts through the app's code, about 14 credits each.

**Not proven**
- Nobody has watched a film move or listened to one. The owner has judged none.
- No page described the picture of the model video (CGP Grey's bizarre borders); we followed its rules, not its look. The remake tells another story (Bir Tawil), because our shapes are too coarse for the American border.
- Old borders and ship routes are points from memory: right to some tens of km.
- The last version of the skill (flat map, riding camera) was tried by two helpers, not in the app.

**Best of each step**
| Step | File |
|---|---|
| test | `tests/flat/film.json` (flat map, riding camera; stills only) |
| remake, **the best film** | `remake/argument/with voice.mp4` (46 s, voice) |
| from the skill alone | `from skill/detour/video.mp4` (Sonnet), `from skill/flight 2/video.mp4` (Haiku) |
| in the app | `app run/result/video.mp4` (50 s, voice) |

**What stays weak in all of them:** the lower third is mostly bare map or ground; people are pawns without faces; a long "because" sentence goes quiet.

**Where things are:** skill `.claude/skills/map-story/SKILL.md`; tool `tool/` (`CARD.md` says all it can draw); app tools `engine/flow_tools_map.py`; judged remakes `remake/JUDGED.md`; wrong turns `FAILURES.md`. `test_flow.py`: 263 passed.

**Next, if wanted:** the owner looks at the best film and the app's film; the app run again with the newest skill; a faster lock for light work.
