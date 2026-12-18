# The video reader: the measured numbers (2026-12-18)
Everything: `cache\reader\report.md`, every run in `cache\reader\lab\runs.jsonl`, the bench `tools\reader_lab.py`.
Test material: two reels made by the app with known truth (k1: 9 transitions of 8 kinds and many effects; k2: a meme-like reel) and two
25-s stretches of YASB Shorts with a reference made by Opus at 8 frames a second and checked by eye. Score = share of the truth or
reference found with the right name and time (0-1); on YASB judged blind by Sonnet. One run per cell: differences under 0.1 are noise.

## a) Frames a second: where it stops getting better, per kind (Sonnet, all four clips together)
| Rate | cuts | transitions | effects | camera | text | inserts | sound |
|---|---|---|---|---|---|---|---|
| 0.5 | (code) | 0.33 | 0.31 | 0.25 | 0.12 | 0.25 | - |
| 1 | 0.75 | 0.44 | 0.31 | 0.28 | 0.75 | 0.64 | 0.70 |
| 2 | 0.84 | 0.52 | 0.28 | 0.39 | 0.89 | 0.86 | 0.50 |
| 4 | 0.86 | 0.63 | 0.58 | 0.44 | 0.96 | 0.86 | 0.70 |
| 8 | 1.00 | 0.87 | 0.53 | 0.28 | 1.00 | 1.00 | 0.60 |
| 1 + bursts at cuts | 0.95 | 0.83 | 0.50 | 0.56 | 0.89 | 0.93 | 0.80 |
Plateau: text and inserts 2 a second; effects 4; transitions 8 (whips last 0.3 s); camera moves never good; sound needs the code's numbers, not frames.
The bursts ("smart") equal 8 a second but cost as much on fast channels (many cuts = many bursts).
Whole clips, Sonnet: YASB ya 0.77 / 0.88 / 0.93 / 0.90 (1, 2, 4, 8 a second), yb 0.55 / 0.55 / 0.61 / 0.80: a calm stretch is done at 4, a fast one needs 8.

## b) Model for watching (exact score; first-run cost of one 20-25 s stretch)
| | k1 | k2 | ya | yb | cost at 8/s |
|---|---|---|---|---|---|
| Haiku 8/s | 0.33 | 0.64-0.73 | 0.77 | 0.61 | $0.004 |
| Sonnet 8/s | 0.71-0.75 | 0.77-0.82 | 0.90 | 0.80 | $0.07-0.08 (180 px), $0.05 (120 px) |
| Opus 8/s or bursts | 0.79 | 0.82 | 0.93 | 0.83 | $0.12-0.15 |
Haiku is as good on text (2/s: 0.82 against 0.89) and cuts; not on transitions, effects or sound against picture. Opus adds 0.03: not worth twice the cost.
The crew as built (Haiku text + Sonnet motion 120 px + Haiku check) on the YASB stretches: 0.88 and 0.76 (one Sonnet doing both at 180 px: 0.90 and 0.80).

## c) Model for the reasoning (the same notes of four videos; blind pair judge, both orders)
| Reasoner | Judged (of 10) | Findings | Cost |
|---|---|---|---|
| Sonnet, medium (2 runs) | 6, 6, 6, 5.5 | 15, 14 | $0.18 |
| Opus, low | 6, 6 | 17 | $0.12 |
| Opus, medium | 7.5, 7, 7.5, 7 | 18 (24 in the crew run) | $0.42-0.48 |
The better model still helps here (concrete timings, the caption swaps, the ending punchline, honest unsure marks). Fable not tested.

## d) Number of videos (Opus medium; matched against the four-video list of 18 rules)
| Videos | Findings | Sure | Rules of the 4-video list already found |
|---|---|---|---|
| 1 | 17 | 0 | 14 of 18 |
| 2 | 24 | 16 | 15 of 18 |
| 3 | 16 | 11 | 13 of 18 |
| 4 | 18 | 15 | - |
In the four-video list: 13 rules seen in 4 of 4 videos, 2 in 3, 2 in 2, 1 in 1. One video already finds most rules; the second makes them sure.
More videos add little for a uniform channel like YASB; for a channel that varies, more are needed (not tested).

## e) Picture size and frames per sheet
| Who, what | 120 px | 180 px | 240 px | 320 px |
|---|---|---|---|---|
| Sonnet 8/s, motion, yb | 0.80 | 0.80 (24 a sheet: 0.83) | - | - |
| Sonnet 8/s, motion, ya | 0.88 (24 a sheet) | 0.90 | - | - |
| Sonnet 8/s, motion, k1 (iris, mask, wipe) | 0.46 | 0.71-0.75 | - | - |
| Haiku 2/s, text read right, yb | 3 of 4 | - | 4 of 4 | 2.5 of 4 |
| Haiku 8/s, all, k1 | - | 0.33 | - | 0.54 (270 px) |
A 9:16 frame costs about 35 tokens at 120 px, 77 at 180, 137 at 240. 12 or 24 frames a sheet made no difference.

## Cost of the experiment
All test runs: $6.55 (watching $2.54, references $0.50, judges $1.87, reasoning $1.63) + crew runs $1.70 (k2 smoke test $0.21, the four YASB videos $1.49) = $8.25 of the $10 cap.
