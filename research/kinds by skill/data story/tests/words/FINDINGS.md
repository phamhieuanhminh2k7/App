# Words, large numbers, looks

Start: `sys.path[:0] = [kit, tests/words]`, `from words import *`. Examples: `words_demo.py`. Nobody saw it move: stills and `still_time` only.

## Works
```
L = LOOKS["night"]; start(p, L, 1215)               # background + ground
Head(L, [(0, "What people *guessed*"), (23.7, "The *real* count")]).draw(p, t)
n = Count(L, 390, 715, 440, [(0, 0), (26.12, 84, .9)]); n.draw(p, t)   # n.value(t) drives the bar
Subs(clock, L).draw(p, t); source(p, L, "..."); crowd(p, L, on=(1,))
v = View([(30, 1.7, (x, y, 7.4))]).at(t); v.x(..), v.y(..), v.k; then window(p, L, top, ground, lin(v.k, 1, 1.5))
```
- **Openings** (`openings.mp4`, 3 x 5.4 s, longer than you allowed): all complete at 0.00 s. My choice: the 84 coins (picture and finding at once). The huge 84 reads fastest, shows no picture; the shutter hides the answer, needs most reading.
- **Bar and number share one value**; it stops at the guess (59), then passes it. 84 stands from 26.12, when it is said.
- **No empty lower third:** names, subtitles and source lie on a ground; below, the 100 people, the group spoken of lit.
- **Closer:** 7.4 times, to the last coin and back, redrawn, so sharp. **Last picture** stands 2.6 s.
- **Look: "night" for a phone.** Orange belongs to the story alone, 7.0:1 on the background. "signal" is the loudest cover, but story and letters are both black; "paper" is calm, red 4.8:1. Letters pass in all; story against pale bars fails 3:1 in night (2.3) and paper (1.6): keep gaps and names.
- **Subtitles:** the kit's cut badly: "unfair. The truth was off | the chart.", lone "coin.", "forty.". `Subs` cuts by sense (31 pieces, kit 38), starts always at the left, no yellow.

## Does not
- "Together," stands alone. Both headline lines changing leaves about .1 s with none.
- 0.3 as a bar is a hairline: use the coin.
- Orange also marks headline words, not only the richest.

## Not tried
Going closer in bars or lines; rolling digits; 2026 numbers; a real phone.

## The kit lacks
- Fonts with axes (I replace `kit.font` on import), look colours in `subtitles`, clipping.
- `subtitles.pieces` breaks its own promise about sentence ends (it cuts only from the second word on).
- `check`: "stands for only" ignores `moving=True` (the '31' in `looks` is false); it misses empty pictures and bars under a wrong headline.

## Wrong turns
1. The camera started 8 s early: the phrase was said twice, I took the first. Seen in stills. Type: a name that fits two things. Prevent: `Clock.at` refuses a phrase said twice without a line.
2. A font's two axes swapped: thin letters, no error. Seen in stills. Type: order guessed. Prevent: print the axes.
3. Old-style digits hung into the note. Type: chosen by name. Prevent: look at 0-9.
4. The title said "real" over the guessed bars, then 1.5 s of nearly empty picture. Seen on the film's sheet, not my stills. Prevent: stills .2 s after every change.
5. A repair script failed, films were drawn from old code (2 minutes lost). Prevent: stop on error.
6. `demo.py` had the kit's file name: the wrong one was imported. Luck. `remake/words.py` clashes with this `words.py`: never both on the path.
7. "signal": bar and ground were the same black, no foot. Seen only large.
