# bold: the ground says which state you are in
45.1 s, real voice. Judged by single pictures and numbers; nobody has watched it move or listened to it.
**Idea:** amber = not frozen, ice blue = frozen; the colour floods out from the press. One number (2,204) is the story: "Paid? Open? Whose?", later answered. First and last picture: both lists, same rows.

**Rules**
1. Yes: from picture 0 the headers are lost above, held below.
2. Yes: presses 0.2 to 0.6 s after their word.
3. Yes for buttons; "Frozen", "Not frozen", "Cell" are my words.
4. Yes: smallest 32 px, cells 39, captions 84 to 96.
5. Yes: same scrolls, same number.
6. Yes. The last picture gives both menu ways, but not "choose the cell first".
7. Partly: no camera; ghosts cover cells on purpose, the pointer covers one or two.
8. Just: 45.1 s, the last 1.5 s held. Five captions pass at 4.3 to 5.4 words a second (the voice's pace).

**Good:** captions right above headers and menu; frozen parts seen at a glance.
**Weak:** much red in the trouble part; lower 230 px empty; a real program shows only a thin line, not blue; after the undo our page stays scrolled (Excel not checked).

**The tool could not:** know where cells are while scrolling, park the pointer in a scroll step, show two moments at once, keep a caption until the next. Now in `tool/draw.py`; `tool/build.py` makes the copy; `tool/stills.py` shows any second without a render.

**Wrong turns**
- The frame round the pressed item outlived the menu. Seen in pictures 4 apart; one render. Type: *a mark tied to a guessed length, not to the event.* Prevent: use the recorded event.
- Blue shown at choosing vanished at freezing. Seen in stills; same render. Type: *the promise looks like the result.* Prevent: keep the result's look for the result.
- I started a render while my older one still queued; it would have overwritten the film. Seen in time. Type: *an unfinished job taken for finished.* Prevent: read its end line first.
- `smooth.py` called the voiced film 135 s. A copy without sound: 45.1 s, no fault; cause not found. It misses my larger pointer (the tool says 5.5% at most). Type: *a gauge used outside what it was tried on.* Prevent: check one known number first.
