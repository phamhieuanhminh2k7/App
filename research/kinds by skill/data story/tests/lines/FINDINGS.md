# Lines over time: findings

`demos.py`: four clips of 11 to 12 s. `verify.py`: every picture against the source.

## Works
```python
ch = Lines(Table("coal uk.json"), {"coal": ORANGE, "gas": SOFT},       # first = the bright one
    {"x": 1990, "hi": 70}, [(.6, 1.6, {"x": 2012}), (8, 1.6, {"x": 2025}), (10, .5, {"focus": "coal"})],
    years=[1990, 2012, 2025], ticks=(25, 50), box=(160, 690, 745, 1210),
    guesses=[(4.9, 7.9, "coal", 2025)], bands=[(10.2, 99, 2012, 2016, "39% to 9% in 4 years")])
ch.draw(p, t)
```
- **Names never touch:** 0 overlaps in all 1,389 pictures. The bright name keeps its place; the other goes out for about 0.7 s while they change places.
- **Scale change:** `{"hi": 100}`; the old scale stays as a lit sheet that shrinks.
- **Holes in the years** (coal): dashes, a dot at each known year, a number only where the pen rests. A stop at a year the table lacks raises an error.
- Dot heights read out of ten finished pictures: within 0.05 points of the source.

## Does not work, or weak
- While the pen runs on yearly data, the number is the height between two years and the big year is the nearest one ("2013", 8.1%; the true 2013 is 5.8).. Speak a number only at a stop.
- In 7 pictures of `guess` and `cross` a fading number is slightly off its dot (65% at 64.4).
- Nobody saw it move: judged by stills and `still_time` (longest stand-still 2.0 s).

## Not tried
Subtitles or words together with it; negative numbers; more than three lines; pens at different years (`x.<id>`, written, never drawn); the yearly coal figures, so how far the dashes are from the truth is unknown.

## The kit lacks
- `check.py` skips `moving=True` numbers: it passed "46%" beside a dot at 43. It should compare a number with its dot.
- `check.py` lets letters touch by 3 points ("20112013" passed).
- `lin(t, a, b)` with a > b silently becomes a switch.

## My wrong turns
1. **Numbers showed while running and vanished at the stops**: `lin` called backwards. Seen on the first sheet; the kit's check said "no fault". Cost: one round of drawing. Type: a helper accepts a wrong call silently. Prevented by: writing `verify.py` first.
2. **The dot of the winner lay hidden under the loser's**, exactly when the headline said "even wind beats coal". Seen only at full size. Cost: two films again. Type: the picture hides the proof of its own sentence. Prevented by: asking at every headline "can I see this here?"
3. **Headlines told the result before the line got there.** Type: words ahead of the picture. Prevented by: timing headlines from the end of the movement.
4. **"0.0%" for 0.034.** Seen by luck. Type: rounding turns little into nothing. Now "<0.1%".
5. **A number flashed for two pictures** where two known years happen to be neighbours. Luck: one still hit it. Type: a rule per piece where it had to hold for the whole.
