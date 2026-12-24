# The order: a short of about 45 seconds, only words and simple shapes
Script: `remake/script.txt` (128 words, spoken by one voice). Times: `remake/times.json` (guessed for now; when the voice is made the same file gets the true times and the sound: write nothing that depends on a frame number).
Its sums are true: a sheet of 0.1 mm; 2^7 = 12.8 mm; 2^10 = 10 cm; 2^23 = 839 m (tallest building 828 m); 2^30 = 107 km; 2^42 = 439,800 km (Moon 384,400 km on average).
The model to equal: "The Girl Effect" (2008), taken apart in `tests/online model/FINDINGS.md`. Rules to follow, the most important first:
1. One thought on the screen; about 5 words, more only when things pile up. Every word is seen when it is heard.
2. One word becomes a character and comes back all through the video; things happen to it. Here: FOLD (or PAPER).
3. At least six words act what they mean (fold, double, thick, give up, nothing, taller, passed the Moon, small).
4. The numbers must be FELT: the picture shows doubling, and how absurdly big 23, 30 and 42 are against 7.
5. A turn: small and quiet at first, then it explodes, then a still, honest end about the viewer.
6. Words and simple shapes only. Few colours. One font family (a second one only for a reason).
7. Change of tempo: one still hold of about a second before the biggest moment, one burst.
8. The next phrase grows out of the last one where it can. Clean the picture only for a new thought.
9. The picture is upright and seen on a phone: fill it. Words stay in x 90-950, y 288-1440; shapes may go everywhere.
10. With the sound off a stranger understands it.
The first second decides whether anybody stays: its first picture is already strong. The last one fits the first.

## How to work (for each of you)
Read `tool/CARD.md`, this order, `tests/acting/FINDINGS.md`, `tests/look/FINDINGS.md` + `templates.md`, `tests/flow/FINDINGS.md`, and `tests/BRIEF.md` for the rules (paths, pictures, nothing heard, no git, nobody changes the tool). Since those findings were written the tool was repaired: "fill" goes to 1000 points, the first word rides in with push and turn, camera moves are blurred, contrast is measured on what really lies behind a word, `crop`, `painted` and `{word}` exist, the paint functions are always there. `CARD.md` is right where a finding differs.
1. `PLAN.md` first: screen by screen the words, what is seen, what happens on which word, why. 14 to 24 screens (or one large picture, if that is your approach).
2. Write the score with a small Python script. `check`, then `look` with screens named (every new word: weak middles hide there), repair, then `make`, look at its sheet and at strips of the fast places.
3. At least one whole round of repairs after the first film. Freeze the score while a film is rendering.
4. Leave in `remake/<your name>/`: PLAN.md, the script, `score.json`, `remake.mp4`, `remake sheet.png`, `NOTES.md` (at most 350 words: what is good, what is weak and why, what the tool could not do, your own wrong turns honestly).
Three people make the same video, each in another way; the best goes to the owner. Do not play safe.
