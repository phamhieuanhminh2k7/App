# The card of the drawing kit (2D explainer)

`KIT` = `research/kinds by skill/animation 2d/kit`. Run from the app's folder, relative paths only.
A video is a folder with `script.txt`, `times.json` (the second of every word) and **`video.js`, the one file you write** (`parts.js` beside it, if you want your own drawings apart). Plain JavaScript with the words below; no imports, no files.

```
node "KIT/film.mjs" times <folder>                  script.txt (one sentence a line) -> times.json, estimated. Only if times.json is not there
node "KIT/film.mjs" look  <folder> 1.2 3.5 4-5.2x8  these seconds side by side -> look.jpg   (4-5.2x8 = eight pictures from 4 to 5.2: a movement)
node "KIT/film.mjs" sheet <folder>                  one picture a second -> sheet.jpg, or sheet 1.jpg and sheet 2.jpg
node "KIT/film.mjs" check <folder>                  faults found by numbers -> check.txt
node "KIT/film.mjs" film  <folder>                  -> video.mp4 (with voice.wav if it is there). Last of all.
```

## Picture and clock
1080 wide, 1920 high; x right, **y DOWN**. Subtitles come by themselves at y 1385 to 1515: no face, label or point of the scene there; no words outside x 40 to 1040.
```js
scene(from(3), to(3), (g, t, s) => { ... });      // the picture of line 3. t = second of the video, s = seconds in this scene. Scenes join without a hole
```
Each picture is drawn new from `t`: ground first, then far to near. No Math.random (use `rnd(n)`), nothing that grows from call to call.
`at("frost")` = the second the word begins; said twice in the video? `at("5:frost")` = in line 5. `till("frost")` its end. `line(3).s`, `.e`; `TIMES.length` = the end of the video. Large and small letters, commas and points do not matter.
`land(t, "frost")` 0..1, a thing pops up and is there ON the word; `land(t, "frost", "ease", .6)` it travels there; also "out", "into", "spring". Instead of a word a second.
From 0 to 1 between two seconds: `ease(t, a, b)` travels · `out` arrives · `into` leaves, falls · `lin` steady · `pop(t, a)` appears (0, a little over 1, then 1) · `spring(t, a)`. All give 0 before a.
`mix(p, q, k)` numbers or [x, y] · `keys(t, [1, 0], [2, 100])` stops at each value · `glide(t, [1, [x, y]], [2, [x, y]], ...)` passes through · `arc([x, y], [x, y], k, high)` · `wave(t, every, size)` · `bump(t, a, long)` 0-1-0 · `during(t, a, b)` · `along(points, k)` · `clamp`.

## Drawing (x, y = the MIDDLE)
```js
g.fill(["#8cc6ea", "#dff0f7"]);  g.ground(1250, "#7cc36a", { hill: 30 });
g.rect(x, y, w, h, { fill, round: 20 });  g.circle(x, y, r, { fill });  g.oval(x, y, w, h, { fill });
g.shape([[x, y], ...], { fill, soft: true });  g.line([[x, y], ...], { w: 12, color, soft: true, draw: k, dash: [20, 16] });
g.arrow([x, y], [x, y], { bend: 80, draw: k, color, w: 14 });  g.text("40 L", x, y, { size: 90, color, plate: "#fff" });
```
For all forms: `line: 0` no outline, `shade: true`, `fill: null`, `fill: [top, bottom]`. Colours: `tint(a, b, k)`, `dark(c)`, `light(c)`.
**Group:** `g.at({ x, y, s, r, a, sx, sy, id: "drop" }, g => { round its own 0, 0 })`: place, size, turn (degrees), fade. Chief things get an `id`: the check follows only things with a name.
A ground you paint yourself must reach every edge: what is not painted shows bright pink. **Camera:** `g.cam({ x, y, zoom }, g => {})`. **Window:** `g.inside(c => c.arc(x, y, r, 0, 7), g => {})`. **Enlarged spot:** `g.lens(x, y, r, g => { round 0, 0 }, { to: [x, y] })`. `g.glow(x, y, r, color)`, `g.spot(x, y, r)`.

## Places: each fills the whole picture, also under the subtitles
```js
outdoors(g, { hour: 12, season: 1, house: [850, 190] }, (g, L) => stand(g, 470, 1310, L, g => yearTree(g, 470, 1310, 980, { season: 1, face: { mood: "happy" } })));
```
`hour` 12 day, 18.8 evening, 23 night; `season` 0 spring 1 summer 2 autumn 3 winter 4 spring; both may run (`season: mix(2, 3, ease(t, a, b))`). `stand(g, x, y, L, g => ...)` gives light and shadow to an actor who stands at x, y (no words inside).
`outdoors` {house, cut: false = meadow, near: false = nothing dark in front, sun: false} feet at y 1310 · `underground` {land: 760} earth cut open, `root(g, x, y, length, { angle, seed })` · `room` {lamp} 1340 · `kitchen` {fridge, table: {}} on the table 1300 (without `table` a pot stands on its counter) · `city` {car: x} 1340 · `underwater` {deep, surface: y} · `space` {below: "planet" or "moon"} · `paper` {title, kind: "grid", board: true} draw in x 110 to 970, y 280 to 1300 · `blood` (inside a vessel). All `(g, options, (g, L) => {...})`; `near: false` in any of them takes the dark things in front away.
`panels(g, a, b, { base })` two pictures one above the other; `{ dir: "across" }` side by side, tall things only. `tableTop(g, { y: 1190 })`.

## Actors
```js
const go = path(t, 720, [0, -160], [at("stops"), 700], [at("turns"), 700, -1]);       // 720 = his height; [second he arrives, x, looks where (.3 = to us)]
man(g, { id: "tom", go, y: 1320, h: 720, shirt: "#e8604c", hair, skin, style: "long", face: { mood: "happy" }, do: [wavePose(land(t, "waves"), t)] });   // or x: 400, turn: .3 instead of go
alive(g, { id: "drop", x, y: 1300, w: 170, h: 215, legs: 80, limb: "#4aa8ea", faceAt: [0, 34], do: [point(k, [800, 900])], face: { mood } }, g => g.drop(0, 0, 86));   // ANY drawing gets arms, legs, face
beast(g, { kind: "dog", x, y, h: 400, turn: 1, sit: k });  bird(g, { x, y, h: 190, fly: 1 });     // dog cat bear fox
yearTree(g, x, y, h, { season, face });  g.tree(x, y, h, { kind: "pine", snow: 1, face });
```
Gestures (k 0..1) for man and alive: `wavePose(k, t) point(k, [x, y]) shrug(k) shiver(k, t) think(k, t) hips(k) cheer(k, t) carry(k) crouch(k) push(k, t) sitPose(k) tired(k, t) laugh(k, t) clap(k, t) tell(k, t) leanBy(k, deg)`; with their own clock `jump(t, a) startle(t, a) fall(t, a) nod(t, a) no(t, a)`. Mouth on the words: `face: { mood, talk: talking(t, a, b) }`.
Wear and hold: `scarf: "#d9534a"`, `glasses: true`, `hat: (g, w) => beanie(g, w)` (strawHat topHat helmet), `hold: g => notepad(g, 120)` (pencil umbrella), `coat`, `pack`. For alive also `arm` (length of an arm in points; the usual one is .62 of w, too long for something wide and low), `armsAt` (0 the middle, -.5 the top), `faceSize`, `hatAt`, `twig: true`.
`g.face(x, y, width, { mood: ["calm", "scared", k], look: [0, 1] })`. Moods, no others: calm happy joy sad worried scared shocked angry cold sleepy proud think. `blink: false` when a blink would hide a great moment.

## Things
`thing(g, "cup", x, y, h, { face: { mood } })` stands at x, y: house car phone cup book lamp window bulb clock battery magnifier heart brain lungs fridge plant thermometer bottle germ globe pot cloud bed. Moving parts: lamp/bulb/car {on, lit}, battery/bottle/thermometer {level}, book/fridge {open}, clock {time}, heart {beat}, plant {grow, droop}, globe {turn}, pot/cup {hot}.
`g.sun(x, y, r) g.cloud(x, y, w) g.drop(x, y, r) g.flake(x, y, r) g.falling("snow" or "rain", 60) molecule(g, x, y, r, { face })`.

## The unseen
```js
dive(g, { k: ease(t, a, a + .9), x, y, r: 60, ring: pop(t, a - .5), outer: g => pictureA(g, t), inner: g => pictureB(g, t) });   // into it; back with k from 1 to 0. inner paints x -570 to 1650
cutaway(g, { hole: points, k, how: "peel", front: g => skin, inside: g => what is behind });                                    // "doors", "slide"
pipe(g, points, { w: 70, full: k, moved: t * 200, color });  stream(g, points, { n: 9, moved, draw: (g, i, k) => ... });  chain(g, points, { n: 9, moved, at: .5, snap: k, gap: 150, draw: g => molecule(g, 0, 0, 80) });
cells(g, { size: 250, state: (i, x, y) => ({ hurt: 0..1, fill, face }) });  crystal(g, x, y, { dir: -90, spread: 60, r: 400, k });  hurtBy(tips lines, x, y, r)
level(g, points, { k, color, glass: "rgba(255,255,255,.3)" });  airBubble(g, x, y, r);  heat(g, x, y, w, h, { k: 1, color });  flame(g, x, y, h);  puffs(g, points);  bolt(g, a, b);  wire(g, points, { on: k });  gear(g, { x, y, r, turn });  impact(g, x, y, second, { r: 120, color })
```
A thing on a pipe: `const T = track(points); const [x, y] = T.place(k)`. Moving at a changing speed: `gone(t, [second, speed], ...)`, never `t * speed(t)`.

## Labels, numbers, signs
```js
g.label("xylem", [420, 560], [-130, -330], { at: at("pipes") });       // the thing (or t => [x, y]) and where the word stands from it
g.count(0, 100, x, y, { start: at("drinks"), on: at("hundred"), fmt: n => n + " L" });
g.title(["WHY", "SIX?"], 540, 300, { gone: 1.5, size: 190 });
g.cross(x, y, r, k); g.tick(x, y, r, k); g.ring(x, y, rx, ry, k); g.under(x, y, w, k); g.bubble(x, y, w, h, [headX, headY], k, g => picture, { think: true });
g.steps([{ at, draw: g => ... }, ...], { from }); g.sum([{ at, draw }, { at, draw }, { at, draw }]); g.thermo(x, y, h, k) (x, y = the middle of its bulb); g.clock(x, y, r, hours); g.calendar(x, y, w, days, i => i + 1); g.wipe(k, before, after);
```
A label names what the picture cannot, one at a time, 1 to 3 words, never the word the subtitle shows then.

## From scene to scene, written after all scenes
A hard cut is the usual thing. `change(from(3), slide("down"))` the journey goes on (right, left, up) · `through(x, y, r)` into the small (a change begins about .45 s BEFORE the cut and ends as long after it: none where the scene before has its payoff at the end) · `match([x, y, r], [x, y, r])` round thing to round thing · `wipe(carry, width)` · `iris([x, y])`, `page()` once a video.
Life in a held picture: `drift(g, t, a, b, { by: .04 }, g => {})` slow push, `...breathe(t, 3)` in a group.
The end joins the beginning: `scene(from(9), TIMES.length, loop(opening))`, opening(g, t) right from t = -0.6.
