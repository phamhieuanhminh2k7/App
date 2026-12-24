# Things you can count: people, coins, dots

`units.py`. Demos `demo_*.py` (add `film`), clips 1 to 4 with sheets, `count_check.py`.

## Works
```python
folk  = People(block(20,2,132,520,84,92,"1",ORANGE,82) + ..., [(3.0, 1.3, next_layout)], come=(0,1.5)); folk.draw(p, t)
coins = Coins({"bank": (510,640,5,"heap"), "1": (195,1040,6), ...}, {"bank":100}, [(1.2,1.9,{"1":32,"2":43,"3":25}), ...]); coins.draw(p,t); coins.numbers(p,t)
dots  = Dots(130,500,76, 42.8, [(1.7,.4,42), ...]); dots.draw(p,t)
```
- **People**: readable from 40 high. The code picks the shortest ways together. Groups are ranks, richest first, so the "one" comes out of the 20. `folk.closest()` gives the nearest two on the way: 41 to 44 points, 52 standing.
- **Coins**: six in a row, equal widths, so heights compare. Movers are pale, outlines stay where they lay. The number counts only coins that lie there. Parts of coins are cut and joined (38.6 / 29.9 / 2.5).
- **99.3**: the missing 0.7 melts away; the screen says so. `big_coin` magnifies the 0.3.
- **Dots**: 42.8 = 42 dark and 0.8 of one. Yellow = no longer dying since 1800.
- **Counted**: every picture's log (people from 1.5 s, coins and dots from 1.0 s, after they have come in), and at rest the finished picture by its points: whole things exact; parts within 0.01 of a coin, 0.02 of a dot.

## Does not work
- Groups stacked one under another after standing side by side: people run through each other (3.5 points apart). Keep the left-to-right order.
- Coins in flight pass behind the numbers.
- Between two known years the dots follow a straight line; only ticked years are data. Rests of 0.27 s: a trend, no single number can be read.
- Clips 1 and 2 begin nearly empty: bad as a first picture.

## Not tried
Subtitles or a voice with these; people carrying coins; light ground. Nobody saw it move.

## The kit lacks
- `check` calls counting numbers "too short" although `moving=True` ('20' in clip 2, '15' in clip 4: left standing).
- `check` rounds 9.35 to 9.3; `say()` gives 9.4, which I had to allow.

## My wrong turns
1. **Tangle.** Seen by my distance measure. Type: a new arrangement was chosen by its end, not by the way to it. Prevents: measure the way.
2. **The entrance was too fast**: over 100 points a picture, more than the gap between two people. Only the largest-change number showed it. Type: speed against spacing. Prevents: under a third of the gap per picture.
3. **The counter was wrong, not the drawing** (0.2, then 0.34 for 0.3): soft edges cut off, then helper lines counted. Type: an instrument never tried on a known thing. I changed how it measures, not the allowed error.
4. **9.35 shown as 9.3.** Luck: I read the sheet beside the table; my count never read the written number (now it does). Type: one link of the chain unchecked.
5. **Legs crossed** in half the steps: seen only at full size.
6. All dealt coins were pale, so pale meant nothing. Type: emphasis on everything.
