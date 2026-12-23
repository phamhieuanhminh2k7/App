# calm: whole page, no zoom (47.4 s, with the voice)
Looked at as stills, measured, heard back by transcript (all 112 words). Nobody watched or listened.

**Rules**
1. Trouble before fix: yes (6 to 16 s). First second: the frozen list already scrolls.
2. One act a sentence, on its word: mostly. Clicks land 0.2 to 0.7 s after the word starts; the cell is pressed near "below".
3. Same names: yes. ("The names" is the column *Customer*.)
4. Letters: smallest 42 px.
5. Proven by what failed: yes. The same yellow 766 asks "Paid or open?" and "Whose?", then stands under *Open* and beside River Hotel.
6. Undo shown: yes; ends on the list at its start.
7. Calm, nothing hidden: 0 camera moves. The pointer touches some digits; "Whose?" covers a date.
8. Length yes; longest still 2.5 s.

**Good:** one number to follow; columns measured so every scroll stops on whole columns; thick lines appear on freezing.

**Weak**
- The voice is quick; twelve caption pieces are flagged as too fast.
- Captions vanish in rests; some break badly ("headers and the / names in view").
- No zoom: the lower quarter is empty.
- Hard cut at "Here's how".
- No row numbers, unlike Excel.

**The tool could not**
- Cut the voice in its silences: it trusts word times up to 0.5 s off, so "list" and "menu" would have been cut. `true_times.py` puts a private copy of the times on the measured silences. **To make this film again** run `true_times.py <order>`, then set `TUTORIAL_HOME` to `kinds-work/screen tutorial/calm home`. The other films with this voice need checking.
- Join two steps without a pause.
- Choose a label's place; mark two things in one step; start in another state (`prepare` + `goto` did it).
- `smooth.py` misreads films with sound (142 s for 47): measure a copy without sound.

**My wrong turns**
- Rendered with the voice before checking its cuts. Noticed: measured the silences. Cost: one stopped render. Type: *timing data believed without holding it against the thing itself.* Prevent: check every cut first.
- The pointer rested on digits, also in the last picture.. Type: *a leftover of one act spoils the next picture.* Prevent: choose each resting place.
- Set all pauses on estimated times; real ones were 5 s shorter. Type: *fine work on a placeholder.* Prevent: tune last.
