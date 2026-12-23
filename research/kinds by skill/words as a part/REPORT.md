# Words as a part: the report (24 December 2026)
**What it is:** an agent that plugs in behind any finished main picture. An Allocator gives it 2 to 4 places, it fills them with the narrator's words, code joins them and writes a log so that nobody else sits there. Behind it, a Sound agent writes down which sounds are wanted; a tool lays the owner's files on their moments. `THE PART.md` says it exactly.

**Three workflows** (`paper/*.flow.json`, the app's builder takes all three): data story (words take the turn, the question, the breath before the last picture), 2D explainer (the question, the "not"), talk cut (captions that act on stressed words). The same ten boxes; four wires and two texts change.

## Did the words make it better?
- **By hand, on the best remake** (`combined/`): a little, in rhythm, not in understanding. "Those numbers are from 2001" is better; "The truth was", inside the empty frame just before the bar breaks it, is a good breath; "They were not even close" is louder but hides the struck-out 59. **Words laid over the chart were busier both times and are out.**
- **By cheap agents in the app:** two of three places better, one worse; after one note the worse one is gone.
- The rule from both: words win where the main picture has nothing to show. They lose where they repeat it.

## Proven (pictures opened, numbers)
- One workflow ran whole in the app, Sonnet only: 642 credits, 7.4 minutes; a note on the finished video 132 more. `app run/real run.md`.
- Outside the places the main film is unchanged, its sound copied untouched.
- The placing tool: 17 checks (`tool/test_sound.py`), then 3 real sounds and 1 piece of music (CC0, `sounds/SOURCES.md`). Voice -21.5 dB, everything else -43.3 dB while it speaks; sounds 5, 9 and 14 dB under the voice, as asked. A listening machine hears the same 116 words with and without.
- `python tools/test_flow.py`: 263 passed.

## Not proven
- **Nobody has watched any of these films move or listened to one.** Whether the music fits is unknown; it has drums, the request said none.
- The owner has judged nothing.
- Explainer and talk cut are paper; only the measuring step was tried on the explainer's film. The talk cut needs a wide picture and a face finder first.
- The last texts of Allocator and final judge were not run again.

## To look at
| | |
|---|---|
| Combined by hand | `combined/new old above new.png`, `combined/new.mp4` (before: `combined/old.mp4`) |
| By the agents | `app run/result after the note/old above new.png` |
| **The whole thing, with sounds** | **`app run/result with sounds/video.mp4`** |

`FAILURES.md`: 14 wrong turns as types. Most useful for all kinds: word times are still up to 0.8 s early after pauses (4), corrected inside `tool/part.py` (`heard`).
Code: `engine/flow_tools_part.py`, one line in `engine/flow_tools.py`, `tool/part.py`.
