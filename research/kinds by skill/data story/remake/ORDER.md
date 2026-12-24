# The order: remake "Wealth Inequality in America" as an upright Short of about 50 seconds

You make the WHOLE video alone. Two other helpers make the same video in another way; the best goes to the owner, all three are used to learn why a picture is not good. So do not play safe: make the best video you can, and be honest about where it is weak.

**The model** (politizane, 2012; 6 minutes, tens of millions of views; nobody here has watched it, read `remake/model video.md`): what made it work, as far as pages tell: (1) one cast of 100 people and one heap of money stay for the whole video, only the dealing changes; (2) three states one after another, each worse: what people want, what they believe, what is; (3) the third breaks the scale; (4) well made, never flashy; every number is SEEN as an amount, not only written. Its faults, told by critics: old figures without their year, two different measures on one picture. Do not repeat them.

**The words**: `remake/script.txt` (131 words). **Their seconds**: `remake/words.json` (estimated; the real voice comes later and will change them, so NOTHING in your code may be a typed second: take every second from `Clock.at("words", line=n)` with small offsets). The film ends 2 to 3 s after the last word. **The numbers**: `remake/numbers.json`, read its `how` and `unsure`; every number on screen comes from there.

**The tools** (read them all): `kit/kit.py`, `kit/check.py`, `kit/look.py` (looks, headline, counter, `Subs` the subtitles everybody uses, `View` going closer), `kit/bars.py`, `kit/units.py` (people, coins), `kit/lines.py`; how they are called: `tests/*/FINDINGS.md` and the demos beside them (written for older places of the files; import from `kit/`). Do not change `kit/`: copy a file into your folder under ANOTHER name if you need it otherwise. Read also `tests/online craft.md` and `tests/online voice and script.md`.

## Rules of the picture (from the tests; tick them off one by one in your NOTES)
1. The first picture alone is a cover: the finding or a riddle, large, complete at second 0.
2. The number stands still ON its word (it begins to count before it, and lands as the word begins or within .3 s), and stays at least 1.5 s.
3. No old number or name under a new title, at no moment. At every rest ask: is all that stands here true under this title?
4. Something means something every 1 to 3 seconds; never a stand-still over 2.5 s except the last picture (2 to 3 s).
5. Orange (or your one strong colour) belongs to the story's hero only. No legend. No letters under 34, important ones over 44.
6. The picture is full: no empty lower third, no nearly empty moment between two beats, nothing important under the phone's buttons (right of x 960, below y 1500) or under the subtitles.
7. The figures of 2001 and those of 2026 are never on one scale as if they were the same grouping; both years are on the screen when their figures are.
8. A third of one coin must be SEEN (a hairline bar is not enough).
9. The words "off the chart" must be true in the picture, honestly (the scale is seen to change, or one goes along it).

## How to work
1. `remake/<you>/SHOTS.md` first: a table of beats (words, second taken from which word, what is seen, what moves, what the viewer now knows). Then sums: sizes and places.
2. `video.py` with `draw(p, t)`; `python video.py stills | check | film`. Look at stills at full size too, in the MIDDLE of movements and .2 s after each change.
3. `check` must give no fault you cannot explain in one line. Then the film, one sheet of one picture a second (`sheet_of(..., 1, 8)`), `still_time`. Plan for two whole rounds of repair: a first try is never the best one.
4. You leave in `research/kinds by skill/data story/remake/<you>/`: `SHOTS.md`, `video.py`, `film.mp4`, `sheet.png`, `NOTES.md` (at most 400 words: the rules ticked, what is weak, what the kit lacked, **your own wrong turns** as in BRIEF-TESTS.md).
Rules of the house: `BRIEF-TESTS.md` (relative paths, no sound, no downloads, no git, at most 4 drawing processes). Large files to `C:\Users\Quan\kinds-work\data story\<you>\`.
Your last message to me: at most six lines.
