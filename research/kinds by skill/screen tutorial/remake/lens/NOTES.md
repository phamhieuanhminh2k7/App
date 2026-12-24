# lens: the camera leads the eye
`film.mp4`, 45.8 s, real voice, five camera moves. Order: `lens_film.json`. Page: `sheet.html` (same behaviour). Only stills were looked at; nobody watched or listened.

**The idea.** The same number is boxed twice: "paid? open?" when the headers are gone, "paid!" after the fix; "whose?", then "Juniper Tea II".

## The eight rules
1. Yes. The first second shows the finished effect moving; the trouble follows at 6 s.
2. Yes. Presses fall 0.2 to 0.5 s after their word.
3. Yes.
4. Yes. 28 px wide, 34 at the question, 42 close.
5. Yes. Same scrolls, same row.
6. Yes. After the undo the headers and names visibly go. Last picture: the whole list at its start.
7. Mostly. Labels cover the row below; the resting pointer dims one number in the proof.
8. Mostly. The last 2 s have no words.

## Weak
- 28 px is the floor; the right column is cut in the wide view.
- The voice is quick: six caption pieces pass at 4.3 to 5.4 words a second.
- About 300 px under the captions stay empty.

## What the tool could not do (added in my copy)
- Several boxes in a step, each on its word (`marks`); a camera sent by place and word (`cam`); a moving opening (`open.play`); scroll seconds (`secs`); fixed label side (`side`).
- Voice times could change between filming and drawing: now kept with the film.
- `smooth.py` reads a film with sound as three times too long: measure a copy without sound.
- `smooth.py` still names one fault (15.7 s): the table scrolling back, not the camera; the two overlap 0.4 s.

## My wrong turns
- **Camera and scroll moved together** (three places). Noticed: the movement measure. Cost: one render. Type: *two movements at once, each fine alone.* Prevent: list all movement times first.
- **Boxes came on the last word** and were gone in 0.7 s. Noticed: sheet. Type: *a thing timed by its start, never by how long it stays.* Prevent: check every mark stands a second.
- **A label jumped sides during a zoom.** Noticed: sheet. Cost: one render. Type: *a choice made anew for every picture.* Prevent: choose once.
- **My time limit ended a render still queueing.** Cost: 10 minutes. Type: *waiting counted as working.* Prevent: no limit on a queued job.
