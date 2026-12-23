# NOTES: Why popcorn pops

Unclear, wrong or silent (skill and card):
- Skill 1.3 asks 16 to 25 pictures for 50 s. For 39.7 s I made 13. Silent on short videos.
- Skill 2 "Large: 600 to 950 high": the wide leap (line 11) has a small actor. Silent on that case.
- Skill 2 "The first picture already shows the trouble" does not fit a script opening on a hook.
- Card: `alive` y is not said to be the feet; I took it from the example.
- Card: `cells` default colour is green; state keys undocumented. Pass `fill`.
- Card lists `crystal(...)` without `g.`; `g.crystal` does not exist.
- `check` reports FLASH on subtitle changes, not picture changes. Not in the skill.

Looked up in kit code: kit.js (`face` `blink: false`, `pop`, `kitchen`, `stand`); check.mjs (what STILL, EMPTY, FLASH measure).

Errors and fixes:
- `5:water`: line 5 has no "water". Fixed to `2:water`.
- `g.crystal`: fixed to `crystal(g, ...)`.
- EMPTY under the subtitles, 27.7 to 31.7 s: fixed with a second floor and foam.
- The leap's end left the actor outside the frame: moved in.
- STILL at the start and the end: fixed with a breath and a shiver.
- Blinks gave FLASH: `blink: false`.
- Kept on purpose: STOP AND GO at 13.6 and 16.4 s is the shell shaking.

Weak (seen in the mp4 at 33.5 s and 37.5 s):
- The leap: the popped actor is small; its arm is cut at the right edge.
- The crack reads as a roof line; the steam is faint.
- The row of unpopped kernels is cut at the frame edge.
- The inside is flat cream and green; the steam is plain white.

Nobody has watched the video move or heard it.
