# Bars: findings (23 December 2026)

Module `bars.py`; clips: `demos.py`. Judged by stills and numbers: nobody has watched them move.

## What works
```python
race = Race(T, ["chn","usa",...], "chn", 1990, [(3.3, 1.3, {"year": 2005}), (6, .9, {"year": 2006})], rival="usa")
cols = Columns([("rich","richest 20"),...], {"rich":59,...}, [(8, 1.1, {"rich":84}), (9.3, .8, {"scale":10.4})], "rich", scale=15, ghost=(4.7,"guess"))
st = Stack(big, small, ("China","United States"), at=1.8, over=1.6, unit=1e9)      # each: .draw(p, t)
```
- **Race**: places change where two lengths meet. The hero passes in front; the passed bar loses its name until it is free. Name above the bar, so the bar has the full width. Six rows fit well; ten are small.
- Only years in the table can be stops. Between them: no numbers, no counted year, a dot on a line with true distances.
- **Columns**: 59 to 84 at one scale really leaves the top of the picture; then the scale shrinks with grid lines and outlines moving along. Headline right, above the short bars.
- **Stack**: copies slide out of the bar below. The last copy is filled only as far as true (2.5, 11.6).

## Sums not in the tables
12.401 / 4.912 = 2.52, shown 2.5. 29.0 / 2.5 = 11.6. 5.130 / 2.488 = 2.06, said "twice".

## What does not work
- Copies falling from above hit the counter.
- 0.3 beside 84 is a 3-point line: only the number and the outline tell it.

## Not tried
The camera going up along a bar; more than 12 copies; negative values; long names; a real voice.

## What the kit lacks
- `check` said "no fault" while a number stuck out of its bar, names were cut by bars, a halo bit into a bar, and an old value stood under a new headline. It compares letters only with letters.
- `lin(t, a, b)` with a > b silently becomes a switch.

## My wrong turns
1. **An old number under a new title.** "59" (the guess) stood about 3 s under "The real count". Seen in the third round, though already visible in the first sheet. Cost: one more film. Type: parts change one by one, the title at once. Prevents it: at every rest ask of each number "is this true under the title now?"
2. **A repair that broke something.** A dark rim for passing names cut notches into resting bars. Type: a cure for a rare moment applied to every moment.
3. **A helper used backwards.** The label "guess 59" never appeared; no error. Seen in the sheet. Type: silent wrong input.
4. **Counting the wrong thing.** The counter said 1x with two on the pile.
5. **Size computed from the wrong bar.** "29" stuck out of its bar after merging two cases. Seen in the sheet.
6. **Numbers gone before they are read.** 2005 stood about 0.6 s. Found by working out the seconds. Prevents it: list for each number when it stands and when it is said.
