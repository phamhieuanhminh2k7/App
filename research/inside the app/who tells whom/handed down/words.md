# Words on the picture

The words lead this kind of film. You do not write subtitles: you choose the few words that carry the thought, make them large, and let them come exactly when they are said.

**Before you begin you must know**: every word with its second; which words the plan wants to see, and which of them is the point of each scene; the passages; the finished places of the man (his `x`, his size) and of photographs and figures.

**Step by step**
1. For each scene choose ONE loud line (1 to 3 words) and at most two quiet ones. What is neither is not shown.
2. Copy the seconds of the words out of the list, one for each word of the text, into `at`. Count: three words, three numbers. Never invent one, never round to tenths.
3. Take the sort:
   - Behind the head (studio): `K.words`, font 'wide', size 85, white, hot, `glow: 1`, in the main layer (z 35 lies behind him). Two words: two calls, the left one `align: 'left', x: 54`, the right one `align: 'right', x: 1226`, so that the head stands between them.
   - Over a place: `K.words`, 'tall', 105 to 125, and the second half of the sentence 56 below it.
   - The connecting words before and after the loud one: `K.label`, orange, on the same edge, 120 px above or 25 px below the loud word.
   - A list of things ("brushed, washed, put on"): `K.band` with the whole sentence, every word in it.
   - One statement that changes ("a report, a message"): one `K.label` with `then`, not several labels.
   - The point of the film: 'serif' in an orange label, once.
4. Labels lie in front of the man: write them in a second LAYER with z 50.
5. Two lines: y of the second = y of the first + its size + 30.
6. No `to` when the line may leave with the scene. Give a `to` when the next line takes its place: 0.05 s before the next one's first word.

**What went wrong and what cured it**
- Words that came as a block, a moment late, made the film feel like a presentation. Letter by letter and on the voice cured it; the kit starts 0.04 s before the second you give, so give the true second.
- White words over a bright wall could not be read. Cream with the dark shadow, larger, or ask for nothing: move them to the dark part of the ground.
- The band's edge cut the lower line of the scene before. Before a band the lines stand above y 280.
- A label over his mouth: labels in front of him begin at y 520.
- Rolling labels that rolled late: `then` carries the second of the new word itself.
- A text wider than `max` is made smaller silently: 'tall' at 105 holds about 20 letters with the spaces, at 125 about 17, at 56 about 38; 'wide' at 85 about 13.

**It is good when** the loud words alone, read one after the other, tell the film; at any moment there are at most two sizes and one label; each word can be read for at least 0.6 s after its last letter; no word is hidden by more than one letter; switching the sound on and off, the words fall on the voice.

Example:
```js
LAYER("words", (box, K) => K.all(
  K.words(box, {text: 'YOUR', at: [0.5], font: 'wide', size: 85, align: 'left', x: 54, y: 249, color: K.COLOR.white, hot: K.COLOR.hot, glow: 1}),
  K.words(box, {text: 'PHONE', at: [0.8], font: 'wide', size: 85, align: 'right', x: 1226, y: 249, color: K.COLOR.white, hot: K.COLOR.hot, glow: 1})
));
LAYER("words", (box, K) => K.label(box, {text: "DON'T LOOK AT", at: [0.04, 0.38, 0.55], x: 58, y: 162}), 50);
```
