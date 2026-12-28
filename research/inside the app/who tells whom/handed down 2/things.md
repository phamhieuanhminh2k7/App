# Photographs and people

You show what a word names, at the second it is said. Nothing of yours is decoration: if you cannot say which word a thing belongs to, leave it out.

**Before you begin you must know**: the words with their seconds, and which of them the plan gives to you with the idea (a photograph, figures, a drawn thing); the clips and at which second of each clip what is seen; from the finished places and the man: the passages, where his head is, whether a band runs through (its middle and height); where the words will stand.

**Photographs**
1. One for each thing that is named, `from` = the second of its word minus 0.05. Several in a row: 0.25 to 0.9 s apart, on the words, never evenly.
2. Choose crop and second so that ONE thing fills the photograph: a hand under the tap, a brush in powder. Seen for one second at 230 px, a whole room is mud. Crop at least 280 px wide.
3. Places: around the band, half over its edge, by turns above and below, left and right: (300,178) (905,590) (262,520) (1085,262) (742,150) (552,602) are proven. Never two that touch; never over the middle of the band, where the word being said is lit (x 400 to 720).
4. They must lie above the band: put them in a layer of their own with z 37.
5. The same clip twice only with another crop and a second at least 1.5 s away.
6. Grey clips: `look: 'cold2warm'`; all others 'photo'. No clip shows the thing: take what stands beside it (a tap for "brushed your teeth") or draw it with `K.draw`, simple, dark, two or three shapes. Never a clip that shows something else.

**People**
1. White scene: two stand there from the start, one on each side, then the number grows with the sentence. `K.crowd` with `gather` from the first word about them to the word that ends the thought: for "a hundred people" 18 to 24. Less looks like a queue, more like a wall.
2. `keep` = his x - 250 and x + 260. Nobody behind his head: a black figure at his hair eats the white line round him.
3. Single persons that matter: `K.figure`, h 400 to 430, head at y 196 to 216, feet between 610 and 640. Nearer = larger AND feet lower.
4. Do not let the same shape stand beside itself; mirror it or take another.

**What went wrong and what cured it**
- Outline drawings alone looked like icons. Half of the near ones are now cut out of real footage (the shapes from behind); the kit mixes them.
- An orange rim round people in warm light: came from lightening half-transparent edges. Use `tone`, no filter of your own.
- All arrived at once: dead after one second. Spread the arrivals over the whole sentence.
- Photographs that only faded in looked like a slide show. They spring from 0.4 to full size; the kit does it, do not add anything.

**It is good when** the sound is off and one still guesses the word; at every second something of yours has arrived less than a second ago, or nothing of yours is meant to be there; nothing lies over his face or over a word; the picture has a rest somewhere, one side or corner without a thing.

Example:
```js
LAYER("things", (box, K) => K.all(
  K.photo(box, {src: 'tap_water', from: 7.68, start: 0.4, crop: [330, 60, 560, 470], look: 'cold2warm', x: 300, y: 178, name: 'tap'}),
  K.photo(box, {src: 'makeup_brush', from: 9.86, start: 6.2, crop: [560, 40, 520, 420], x: 742, y: 150, h: 190, name: 'brush'})
), 37);
LAYER("things", (box, K) => K.crowd(box, {from: 10.7, count: 20, gather: [12.2, 15], keep: [390, 900]}));
```
