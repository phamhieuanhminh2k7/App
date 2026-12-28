# The kit `K`

Your answer is one JavaScript file:
```
LAYER("your id", (box, K) => { return K.all( K.something(box, {...}), K.something(box, {...}) ); });
```
Every function that shows something takes `box` first, then ONE object, and gives back a function of t. `K.all(...)` joins them; you must RETURN the result. One layer may hold the whole film. A third argument of LAYER is another z: `LAYER("words", (box, K) => ..., 50)`.

**The same everywhere**
- The picture is 1280 x 720 px, 0,0 is the top left. Seconds are seconds of the film.
- `from`, `to`: when it is there, in seconds. Arriving starts AT `from`; leaving is finished AT `to`. No `to` = it stays until its scene ends, and goes with the passage. Give a `to` only when it has to go earlier.
- `at: [..]`: the second at which each word is said, one number for each word of `text`, in order. `from` is then not needed.
- `name`: what others see in the list of places. Give each thing its own short name.
- **[k]** behind a parameter: a number, or a list of keys `[[second, value], [second, value]]` that is followed smoothly. Before the first key the first value holds, behind the last the last.
- `src`: the name of a clip exactly as the plan writes it. `start`: the second in the clip at which it begins. `crop: [x, y, w, h]`: the part of the clip's 1280 x 720 picture that is used; it is cut to the shape needed, never stretched.
- `look`: `plain`, `warm` (evening room), `photo` (small photographs), `cold2warm` (grey clips), `studio`, `dim` (dark, for a ground behind the man), `grey`, `olive` (dark ground behind a band), `night`; or a CSS filter of your own.
- Colours: `K.COLOR.orange, hot, white, cream, ink, rust, paper, brown, copper`, or '#rrggbb' (six digits).
- **Scenes:** a passage at second 7 ends the scene before it. A thing belongs to the scene in which it begins (with `at`: in which its first word is said), and is wiped away with it. So begin a thing of the new scene at the passage's second or later, never earlier. `through: true` on a thing that is no ground: it comes in with its scene but stays over all later passages until its own `to` (which it then needs).

## Places
**K.passage({at, kind, dur, side, y, h})** No box. The change to a new scene, for ALL layers at once. Only the agent of the places calls it. `at` s: it begins. `dur` s, 0.6 (0.4 to 1). `kind`: `'fade'`; `'round'` = a soft round edge comes down over the picture (`side: 'bottom'`: up); `'slit'` = the new scene opens out of a strip, middle `y` (392), height `h` (214): the measures of the band; `'cut'` = at once.
```js
return K.all(K.clip(box, {src: 'woman_cleans_face', from: 0, look: 'dim'}), K.passage({at: 3, kind: 'round', dur: 0.65}), K.wall(box, {from: 3}));
```
**K.clip(box, {src, from, to, start, speed, still, look, blur, light, zoom, shift, crop, mirror, x, y, w, h})** A clip as the ground, filling the picture; with `w`, `h`, `x`, `y` (px, top left) a smaller window. `start` s, 0. `speed` 1 (0.3 to 1.5). `still: true` holds the picture of `start`. `blur` px, 0 (6 to 16 behind a man or a band). `light` [k] 1 (0.3 to 1.4). `zoom` [k] default 1 to 1.05 in 5 s (1 to 1.3). `shift` px [k] sideways, needs zoom: at most (zoom-1) x 640. `mirror` false.
```js
return K.clip(box, {src: 'woman_cleans_face', from: 0, still: true, start: 0.5, look: 'dim', blur: 6, light: [[0, 1.6], [0.8, 0.8]], zoom: [[0, 1.12], [0.9, 1.02], [4, 1.05]]});
```
**K.wall(box, {from, to, floor, tile, zoom})** A white tiled wall and a grey floor, for figures and the man in black and white. `floor` px, 620: y of its edge. `tile` px, 105. `zoom` [k] 1 to 1.03.
```js
return K.wall(box, {from: 0, zoom: [[0, 1.12], [0.5, 1], [6, 1.03]]});
```
**K.doorway(box, {src, start, crop, from, to, out, dur, look, middle, glow, people, walk})** A room fills the picture; at `out` the camera goes back through its door into a dark wooden hall where people seen from behind look in. `out` s, from + 1.3. `dur` s, 1.4 (1 to 2). `look` 'warm'. `middle` px, 640: the x of the room that ends in the door. `glow` list of `[x, y, radius]` px: warm light round lamps. `people` 0 to 52, 50. `walk` s, out + 1.2: they begin to move. `crowd_light` 1.35 (0.8 to 1.8): how bright the people are.
```js
return K.doorway(box, {src: 'bedroom_lamps', from: 0, out: 1.4, glow: [[780, 330, 300]], people: 50});
```

## The man
**K.man(box, {from, to, start, x, size, grey, line, light, looks, mic})** The man cut out, with microphone and arm. `start` s: the second of HIS CLIP at `from`; with the piece's own voice it is the clip's second in which these words are said, or his lips are wrong. `x` px [k] 640: the middle of his head (300 to 980). `size` [k] 0.9 (0.75 to 1.15). At 0.9 his head reaches from y 110 to 550 and, with the headphones, from x - 170 on the microphone's side to x + 200 on the other; the hair below y 400 to x + 280. `grey` [k] 0 to 1. `line` [k] 0 to 1: the white line round him. `light` [k] 1.3 (1 to 1.6). `looks` 'left' or 'right'; the microphone stands on that side. `mic` true.
```js
return K.man(box, {from: 0, start: 2.7, x: [[0, 640], [2, 640], [3.4, 880]], size: 0.93, grey: [[2, 1], [2.8, 0]], line: [[2, 1], [2.6, 0]]});
```

## Photographs and people
**K.photo(box, {src, start, crop, from, to, x, y, w, h, look, speed})** A small photograph in which the clip lives; it springs up, then drifts outward. `x`, `y` px: its MIDDLE. `w`, `h` px 232, 194 (180 to 300). `look` 'photo'. `speed` 0.8.
```js
return K.all(K.photo(box, {src: 'tap_water', from: 0.2, start: 0.4, crop: [330, 60, 560, 470], look: 'cold2warm', x: 300, y: 178}), K.photo(box, {src: 'makeup_table', from: 0.7, x: 905, y: 590}));
```
**K.figure(box, {shape, from, to, x, y, h, enter, dur, mirror, tone})** One whole person. `x` px middle, `y` px top of the head, `h` px height (340 far to 660 near; feet at y + h, on the wall's floor between 640 and 720). `enter` px, 0 = simply there; -300 comes from the left, 300 from the right. `dur` s, 0.72. Shapes: `man_arms_crossed man_front man_front_bag man_coat woman_coat woman_walking`; from behind: `woman_long_hair man_dark_shirt woman_backpack man_cap_bag woman_skirt man_backpack man_white_shirt man_tshirt`. `tone` 'black'; from behind also 'left' or 'right' = in colour, warm light from that side.
```js
return K.all(K.figure(box, {shape: 'man_coat', from: 0, x: 196, y: 196, h: 424}), K.figure(box, {shape: 'woman_walking', from: 0.6, x: 1080, y: 206, h: 404, enter: 300, mirror: true}));
```
**K.crowd(box, {from, to, count, first, gather, keep, seed})** Black figures gather at both sides, the far ones behind the near ones. `count` 20 (6 to 26). `first` 2 stand there from the start. `gather` [s, s]: first and last arrival, both before the scene ends. `keep` [left, right] px, [390, 900]: left free for the man. `seed`: another number, other people. Three rows deep; a thin light edge keeps black people before black people apart. It is the way to show many people: figures drawn by hand look like door signs beside it.
```js
return K.crowd(box, {from: 0, count: 18, gather: [0.6, 3], keep: [390, 900]});
```
**K.draw(box, {from, to, x, y, w, h, name}, (g, t, age) => {...})** A canvas of your own, top left `x`, `y`; it arrives and leaves by itself. `g` is empty at every call, `age` = seconds since `from`. No Math.random, no clock.
```js
return K.draw(box, {from: 0.2, x: 540, y: 200, w: 200, h: 360, name: 'phone'}, (g, t, age) => { g.fillStyle = '#111'; g.beginPath(); g.roundRect(10, 10, 180, 340, 26); g.fill(); g.fillStyle = K.mix('#1c2733', '#ffb060', K.P(age, 0.4, 0.8)); g.fillRect(20, 40, 160, 280); });
```

## Words
**K.words(box, {text, at, to, font, size, x, y, align, color, hot, glow, shadow, max, push})** Large words, letter by letter: each comes up out of a blur in the colour `hot` and becomes `color`. `font`: `'tall'` narrow capitals, `'wide'` heavy, `'plain'`, `'serif'`. `size` px = height of the CAPITALS, 105 (30 to 130). `y` px = top of the capitals. `x` px 640, `align` 'center' ('left': x is the left edge, 'right': the right edge). `glow: 1` lets the letters burn orange first (for a dark studio). `shadow` 0 to 1, 0.7. `max` px 1200: wider text is made smaller. One line only; a second line is a second call.
```js
return K.all(K.words(box, {text: 'A HUNDRED PEOPLE', at: [0.2, 0.3, 0.6], size: 125, y: 148}), K.words(box, {text: 'WALK INTO YOUR BEDROOM', at: [1.2, 1.6, 1.9, 2.1], size: 56, y: 298}));
```
**K.label(box, {text, at, then, to, font, size, h, x, y, align, fill, color, hot, pad, tilt})** A coloured strip that opens and in which the words arrive. `size` px capitals, 36 (24 to 60). `x`, `y` px: top left of the STRIP; `align` 'left', 'center' or 'right' for x. `h` px, by itself about 1.45 x size, with small letters 1.95 x. `fill` orange, `color` ink. `then`: list of `[second, 'other text']`: the text rolls on and the strip takes the new width. `tilt` true.
```js
return K.all(K.label(box, {text: "DON'T LOOK AT", at: [0.1, 0.4, 0.6], x: 58, y: 162}), K.label(box, {text: 'report', at: [0.8], then: [[2, 'message'], [3, 'yesterday']], font: 'plain', size: 45, x: 90, y: 314, fill: K.COLOR.paper, color: K.COLOR.brown}));
```
**K.band(box, {words, from, to, y, h, size, x})** An orange band across the picture in which a whole sentence runs through; the word that is said is lit. `words`: list of `['word', begins, ends]` in seconds, 4 to 16 words. `y` px 392 = its middle, `h` px 214, `size` px 54, `x` px 560 = where the said word stands. A `slit` passage at its end opens out of it.
```js
return K.band(box, {from: 0, words: [['before', 0.4, 0.8], ['you', 0.8, 1], ['wash', 1, 1.5], ['your', 1.5, 1.7], ['face', 1.7, 2.2]]});
```

## Light
**K.light(box, {kind, from, to, amount, color, side, reach, x, y, r, soft})** `kind`: `'edges'` darkens the corners; `'side'` lays a coloured dark from `side` 'left' or 'right' inward, `reach` px 860; `'glow'` a soft light at `x`, `y`, radius `r` px 420. `amount` [k] 0.6 (0.2 to 1). `soft` s, 0.5: how long it takes to come.
```js
return K.all(K.light(box, {from: 0, kind: 'edges', amount: 0.55}), K.light(box, {from: 1, kind: 'side', side: 'left', color: '#46200a', amount: 0.9, soft: 0.8}));
```
**K.grain(box, {amount})** Film grain over the whole picture and film. Once, in a layer of its OWN with nothing else in it. `amount` [k] 0.06 (0.04 to 0.08).
```js
return K.grain(box, {amount: 0.06});
```

## Helpers
`K.P(t, a, b)` 0 before a, 1 behind b, even between. `K.lerp(a, b, p)`. `K.ease.out(p)` (arriving), `K.ease.io(p)` (from place to place), `K.ease.soft(p)`. `K.keys([[s, v], ...], t)`. `K.mix('#rrggbb', '#rrggbb', p)`. `K.rng(seed)` gives r(), 0 to 1, the same each time. `await K.frame(src, second)` a clip's picture for `drawImage` in K.draw (then `async (g, t) =>`).
