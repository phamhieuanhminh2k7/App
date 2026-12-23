# The first video with the two parts plugged in, made in the app (24 December 2026, 01:02 to 01:22)
**It ran to the end at the first try: 642 credits, 7 minutes 23 seconds** (12 of the credits are the one real voice). Given: one sentence and a table (new cars in Norway). Seventeen agents and tools, every model Sonnet 5.6, no gates, a test copy with its own skills, projects and port 8788. No result was corrected by hand. A free rehearsal came first and broke once (below).

| Step | Credits | Time |
|---|---|---|
| Writer, number judge | 81 + 21 | 0:57 |
| Voice, and the second of every word (code) | 12 | 0:39 |
| Designer; stills; picture judge (one send-back) | 184 + 0 + 109 | 1:49 |
| Main film (code) | 0 | 1:11 |
| **Measures the main film** (code) | 0 | 0:14 |
| **Allocator**: 3 places | 38 | 0:17 |
| **Words** | 80 | 0:44 |
| Draws the words; eyes on the words (nothing sent back) | 0 + 48 | 0:12 |
| **Joins the words** (code) | 0 | 0:41 |
| **Sound**: 4 sounds, 2 pieces of music asked for | 29 | 0:16 |
| Places your sounds (none given); final judge | 0 + 41 | 0:11 |

The two parts together cost 236 credits.

## Then
1. **A note on the finished video** (written by me as a test, not by the owner): "Give up the place w1: the dots with the question mark ask better". The Allocator changed only that. **The run then waited for an approval**, as the engine does after a note; in the test copy I pressed the button. Words, eyes, joining, Sound (it took its first sound out by itself) and the final judge adjusted; script, voice and charts were not touched. 132 credits, about 1:10 of work. Together 774.
2. **Real sounds given the way the owner gives his** (`../sounds`, CC0): only the last tool ran, 4 seconds, 0 credits. All 5 rows filled.

## Judged from the pictures
`result after the note/old above new.png`. The question ("So where was the whole world... TAKE A GUESS.") is clearly stronger than the thin "?" card. "NOT THE CARS ON THE ROAD" with CARS struck out is a little better than the card with small letters. The first place (now gone) was worse than the dots. The final judge gave the film 6 without the words and 5 with all three; after the note it called both places better.
Weak: letters are pulled very tall; nothing but one strike really acts; the words' dark ground beside a light paper is plain.

## What broke, and the repair (always the tool or the workflow)
- Rehearsal: one faulty word scene stopped the run. A faulty place is now left out and named.
- The first word stood alone for up to 0.3 s: the first two words now come together (seen in a strip: 3 pictures).
- The final judge saw half-arrived words only: the sheet now shows each place complete.
- The Allocator took a sentence the chart already asked: a rule in its text. `flow.json` has the new texts; **the run was made with the old ones**.

## Again
`python "research/kinds by skill/words as a part/app run/run_in_app.py" rehearse | real | note places "..." | approve places | sounds`
