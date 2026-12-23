# NOTES (haiku 1)

## Where the skill or card was unclear, wrong or missing
1. Rule 1 (cover: no `on`) conflicts with rule 2 (every number said is seen on its word). I gave beat 1 `on: ninety-seven`; the check then reports nothing moves for 5 s at the start.
2. Check rule "moves on a word" counts only moves more than 1 s after a beat starts; the CARD does not say so. Beat 10 needed a later word ("old").
3. `allow` is not in the CARD; the check needs it for axis ticks (50%, 100%) and for "5" in "5 years".
4. The `words` kind's two-word or digit text format is undocumented; I used `"text": "5 years"`.
5. `how` (written sums) is mentioned in the skill but story.json has no such field. Norway's "six years" (2013 at 5.8 to 2019 at 56) is not written down anywhere.
6. The title wipe clips the second line of beat 1 at 7.0 s (sheet).

## What is weak
- Beat 9 shows China only, so "Norway needed six years" is spoken over a picture that does not show Norway.
- The "2020 to 2025" poster sits over a "?" for 3 s before the word lands.
- Cover is static for about 2 s.

## Wrong turns
- Read and Glob failed on the accented path; relative Bash paths worked (the skill already says so).
- `on` said twice in a line needed `nth`; the first try for "six" in beat 8 failed.

Film: out/film.mp4, out/sheet.png. Nothing heard was judged.
