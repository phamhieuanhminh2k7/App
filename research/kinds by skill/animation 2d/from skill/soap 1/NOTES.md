# NOTES (soap 1)

Done: PLAN.md, video.js (18 pictures, anchored on words), look.jpg, sheet 1.jpg and sheet 2.jpg, check.txt, video.mp4 (43.0 s, with voice.wav, 1289 pictures). Waited about 35 minutes for times.json and voice.wav, then built after the second message said they were there. Times are the given ones (estimated: false).

Where the skill or card was unclear, wrong or silent:
- Skill section 3: `myDrawing(g)` is a placeholder with no definition.
- Skill section 1.3 asks for 16 to 25 pictures; I split lines 2, 8, 10, 12 and 13 to reach 18 (13 sentences).
- `TIMES.length` is used by the skill's own example and not named in CARD.md (kit/kit.js line 7).
- CARD.md omits `room`'s `near` option and `level`'s `glass` option (both used in the example; kit/inside.js).
- CARD.md does not say the range of `pop(t, a)`.
- Skill section 4 does not say `at()` ignores case and punctuation (kit/kit.js lines 12, 15 to 21).
- `g.at({ s })` did not scale a drawing from a function as I expected in scene 4; I passed the scale to the function directly.

Looked up in kit code: kit/kit.js (`at`, `TIMES`), kit/inside.js (`level`), and the `alive` options from the example.

Errors: a Read with the full accented path failed (relative paths work). Scale in scene 4 (see above). A label repeating the subtitle (check) was removed.

Weak, judged by the sheets: the sky and floor are a pale wall and plain skin, so `check` still says the upper and lower thirds are one colour; line 10 drain is a grey oval and the ball sits beside the hero, not in its arms; the tails in line 12 are small at the edges; the pool in line 9 is a flat rectangle; a face of the ring in line 7 sits in the subtitle band (check, 21 to 23 s); line 13 has no rubbing motion; no one has listened to the voice.

Wrong turns: the first build had the hero 215 px high (too small for the skill's 600 to 950), and the first wall-less scenes were bare; both were fixed after the first sheets.
