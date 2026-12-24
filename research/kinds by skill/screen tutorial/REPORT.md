# Screen tutorial: report (23 to 24 December 2026)
**In one line:** an agent writes one small file with what is said and pressed; code films the real web page, draws pointer, boxes and captions, and lays in the voice.

## Proven (by pictures looked at, numbers, and transcript)
- The tool (`tool/`): click, type, scroll, drag, keys, drop-downs, dialogs on our own pages; whole films on three real pages without sign-in (contrast checker, crontab.guru, SVGOMG). A fourth (Excalidraw) was filmed with a helper's copy of the first version.
- The real voice, asked for once a script: clicks fall on their words; every word was heard back by machine in the two voiced films checked that way.
- The skill `.claude/skills/screen-tutorial/SKILL.md`: four fresh cheap agents (Sonnet twice, Haiku twice), four different tasks, each a usable film without help. They needed 2 to 9 full makes; nobody had it right at the first one. Sonnet's are clearly better.
- In the app: seven minutes, 709 credits, from one paragraph to a voiced film, to the end at the first real run. A second, repaired run stopped at its last judge (usage limit) with its film made.
- `python tools/test_flow.py`: 263 passed, run again at the very end.

## Not proven
- **Nobody has watched any film move or listened to one.** The owner has judged none.
- The app's films are weaker than those made with the skill by hand: 5 to 6 of 10 by its own judge. The first enlarged the page's letters; the second says one thing that is not true (`app run/real run.md`). The last repair has not run with models.
- Reading on a real phone; dark pages; other languages; desktop programs; pages with sign-in.
- The model: Exceljet's written page. No popular short of this kind was seen, so "as good as the best" is not claimed.
- The spreadsheet in the remakes is our own small page, not Excel.

## Best film of each step
| Step | File |
|---|---|
| Tests | `tests/real pages/contrast.mp4` |
| Remakes | `remake/bold/film.mp4` (45 s, voice) |
| The same with the finished tool alone | `remake/model v2/film.mp4` (42 s, voice) |
| From the skill alone | `from skill/sonnet 2/film.mp4` (49 s, silent) |
| In the app | `app run/result 1/video.mp4` (43 s, voice) |

## Left lying
- `tools/tutorial_film.mjs` (this morning's file) is replaced by `tool/film.mjs`; I did not delete it.
- Two files of `haiku 1` lie in the twin folder with the other spelling of "Tài liệu"; the permission check stopped the helper from moving them, so I left them for the owner to decide.
- Voice made twice (freeze: 112 words; SVG: 119 words). Work files: `C:\Users\Quan\kinds-work\screen tutorial\`.
