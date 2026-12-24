# Words, numbers, comparisons (23 December 2026)

Judged by stills only; times estimated, no voice. Facts in the scripts are from memory, unchecked.
Clips: `flake` (18 s, loops), `camel` (15 s), `tern` (17.5 s). `subs`: 135 words, for the subtitles (sheets only).

## Works: copy `parts.js` beside video.js
```js
g.title(["WHY", "SIX?"], 540, 285, { gone: 1.5, size: 190 });       // whole at second 0, moving
g.label("spare food", [420, 560], [-130, -330], { at: at("fat") }); // thing (or t => [x, y]), word's place from it
g.count(0, 100, 500, 400, { start: at("drinks"), on: at("hundred"), fmt: n => n + " L" });
g.cross(x, y, r, k); g.tick(x, y, r, k); g.ring(x, y, rx, ry, k); g.under(x, y, w, k);
g.wipe(k, before, after); g.two(k, upper, lower, { cut: 700 });
g.steps([{ at, draw }, ...], { from: at("three"), ticks: true });   // empty cards, filled on their words
g.sum([{ at, draw }, { at, draw }, { at, draw }]);                  // a + b -> c
g.thermo(x, y, h, k); g.vessel(x, y, w, h, k); g.clock(x, y, r, hours); g.calendar(x, y, w, days, i => i + 1);
const [x, y, deg] = g.way(points, k);                               // path and its traveller
g.bubble(x, y, w, h, [headX, headY], pop(t, a), draw, { think: true });
scene(from(5), TIMES.length, loop(opening));                        // opening(g, t) right from t = -0.6
```
- **Loop:** the end is the opening drawn with the seconds before 0. Last to first differs no more than first to second (PSNR 25, 24). Needs .5 s after the last word, and `g.snow`.
- **Sizes:** one floor line, a face that reacts. A small gain (12%) hardly shows: write the number.

## Label or no label
1. Yes: a part the picture cannot name and the viewer must find.
2. Yes: a number to compare or remember, even while spoken.
3. No: the subtitle shows that word now. Use a ring, or write what the voice does not say ("fat" said, "spare food" written).
4. No: what anybody recognises.
5. One at a time, 1 to 3 words.
6. The title may repeat the voice.

## Subtitles, 135 words
| pieces | kit | mine |
|---|---|---|
| one word alone | 11 | 1 |
| ending on "the", "in" | 11 | 2 |
| under half a second | 11 | 0 |

- Size 74 is small; 92 fits 20 letters.
- The old line stood on into the next picture; now new words come with the cut, unlit until spoken.
- The lit word reads on white, sand, green and night.
- Still poor: "treads, and you".

## Faults of the kit, with repair
1. **Subtitles:** the last block of `parts.js` (from `WEAK` on) replaces the kit's.
2. **`at("grows")` silently takes the video's first "grows".** `repair/kit.js` and `repair/check.mjs` name such words.
3. **No check for a label repeating the subtitle:** in `repair/check.mjs`. It flagged only my title (now exempt); untested on a real bad label.
4. **`falling()` loses flakes below second 0:** `((a % n) + n) % n`.
5. **film.mjs sometimes ends with an "unsettled await" warning** though the picture is saved: `Promise.race([send("Browser.close"), new Promise(r => setTimeout(r, 800))])`.

## Does not work
- A label over a sun, face or edge: the check misses it.
- A list waiting for its first word: empty sky.
- A hard cut to the opening: the last word loses its picture.

## Not tried
Real voice; phone; YouTube's buttons over the subtitles (Google's strict zone ends at y 1248, ours stand at 1450); two labels at once; bar chart.

## Wrong turns
1. **Wrong "grows":** label missing, arms early. *Seen* on the sheet. *Cost* a round. *Type:* a name fitting two things silently takes the first. *Prevents:* the tool says so.
2. **My edit script stopped half way**, drawings ran on half-old files. *Noticed* by its error. *Cost* a round. *Type:* a chain goes on after a failed link. *Prevents:* stop at the first error.
3. **My first subtitle repair left a gap after cuts.** *Noticed by luck:* a sheet second fell in it. *Cost* small. *Type:* a repair moves the fault next door. *Prevents:* look just before and after the change.
4. **Things on taken places** (title on sun, number on crystal). *Seen* on the first sheet. *Cost* a round. *Type:* parts placed without a plan of the whole. *Prevents:* list a scene's boxes first.
