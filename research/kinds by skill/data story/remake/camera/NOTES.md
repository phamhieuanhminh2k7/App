# Notes: camera

One world, one coin size for the whole film; only the camera moves. `python video.py stills | one 33 | check | stand | film`.

**Rules**: 1 yes. 2 numbers land on their word; not measured one by one: 15 is in view only about 1 s before the camera leaves (it comes back at 35 s), 29.9 and 38.6 (not said) under 1 s. 3 numbers go before the title changes. 4 longest stand-still 1.8 s, the last picture. 5 orange = the richest only. 6 below: subtitles, source, a row of onlookers. 7 the study and 2026 are two places, a road of years between them. 8 the coin stands up, 490 wide, its 0.3 filled. 9 the sheet was made for the guess (75.5 coins high); 84 goes through its edge at the same scale.
`check`: no fault, also with the words at .8 and 1.15 of their time and at uneven speed. Nobody saw it move.

**Weak**
- 45 to 48.5 s is hectic: 2026, the way back, guess, truth.
- Last picture (silent film): small columns, the edge hardly passed.
- At 0 s the tower ends in mist: it may look cut, not tall.
- 99.3: the lost 0.7 melts without a word on the screen.

**The kit lacks**: a camera's way back (picture to world); marks drawn by hand do not count for "nearly empty"; `check` does not see letters half hidden by a cover or lying over marks.

**My wrong turns**
1. The third lay flat like the other coins: true, hardly visible. Seen on the first sheet. Type: one viewing angle kept where the thing needed another. Prevents: ask per beat "which side of it proves the sentence?"
2. Numbers half hidden under the headline (100, 84, 38.6), for two rounds. Type: room worked out for the thing, not for its label.
3. 38 to 40.5 s was an empty stage; seen on the film's sheet, though already in the stills. Type: a pause between two events belongs to nobody.
4. Counting numbers lay in the stream of coins. Type: only the ends of a movement were planned.
5. People taller than their rows: a white mass when close. Type: made for one distance, used at another.
6. A ten-minute film was drawn, then replaced. Type: the dear step before the cheap one was finished.

## Second round, with the real voice (`film voice.mp4`)
The first round's code took the new seconds without a fault from `check`; what needed repair was old. `python video.py stand` now lists from when to when each number stands.
- Last picture: the climb instead of the small columns; the tower is 456 wide and passes the edge by 168 points. Price: the poorest are not in it any more.
- "15" stands 2.1 s (the camera waits for it), 29 for 1.5 s, 84 at the end for 3 s. The 59 / 32 / 9 that come back at 49.7 s stand 1.4 s.
- The return: the view over all of 2026 is gone; the camera stays at the 29 with the 38.6 beside it, then goes back once. 29.9 has therefore no number on the screen.
- A label is shown only when the whole of it is below the headline.
- Weak: from 51.2 to 52.5 s much happens at once (title, coins, climb).

**Wrong turns**: 1. A loop variable took the name of a size of the drawing and broke it; the error showed it. Type: one name for two things. 2. I had written "stands 1.5 s or more" from the plan, before measuring; "15" stood 1 s. Type: a rule ticked from the intention. Prevents: measure from the log (`stand`).
3. The given seconds of small words are not always true: "The" (truth) is said to begin at 50.58, but the sound is silent until 51.44 (the same with "The" richest, 25.71 / 26.43). The title came .8 s early. Seen by listing the pauses of voice.wav (`silencedetect`) beside the words. Type: a measured input trusted without a second measure. Now that turn hangs on "truth".
