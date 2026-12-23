# The card of the drawing kit (2D explainer)

`KIT` = `research/kinds by skill/animation 2d/kit`. Run everything from the app's folder with relative paths.
A video is a folder with `times.json` (which second each word is said) and `video.js` (what is drawn). You write only `video.js`
(and `parts.js` for drawings of your own, loaded before it). No imports, no files, no packages: only the words below and plain JavaScript.

```
node "KIT/film.mjs" times <folder>                  script.txt (one sentence a line) -> times.json, estimated; skip it if times.json is there
node "KIT/film.mjs" look  <folder> 1.2 3.5 4-5.2x8  these seconds side by side -> look.jpg (4-5.2x8 = eight pictures from 4 to 5.2: a movement)
node "KIT/film.mjs" sheet <folder>                  one picture a second -> sheet.jpg, or sheet 1.jpg and sheet 2.jpg
node "KIT/film.mjs" check <folder>                  faults found by numbers -> check.txt
node "KIT/film.mjs" film  <folder>                  video.mp4 (with voice.wav if it is there)
```

## The picture
1080 wide, 1920 high; x to the right, **y DOWN**. `W`, `H`. The subtitles are laid on by themselves in y 1385 to 1515: keep faces, labels and the point of the scene out of there. Keep words between x 40 and 1040.
```js
scene(from(3), to(3), (g, t, s) => { ... });   // line 3 of the script. t = second of the video, s = seconds since the scene began
```
Every picture is drawn new from `t`: paint the ground first (`g.fill`), then from far to near. Nothing is remembered; use no Math.random (use `rnd(n)`: the same number 0..1 for the same n), no variables that grow.
A scene may also be `scene(at("bubbles") - .2, to(4), ...)`. The scenes must join without a hole.

## The clock
`at("frost")` second the word begins (its first time in the video); `at("frost", 2)` its second time; `at("3:frost")` in line 3. `till("frost")` its end. `line(3).s`, `line(3).e`.
These go from 0 to 1 between two seconds: `ease(t, a, b)` soft both ends (things that travel) · `out(t, a, b)` things that arrive · `into(t, a, b)` things that leave or fall · `lin(t, a, b)` steady · `pop(t, a)` appears, a little too large, then right · `spring(t, a)` swings into place.
`mix(p, q, k)` between two numbers or two [x, y] · `keys(t, [1, 0], [2, 100], [3, 40])` from value to value · `arc([x, y], [x, y], k, high)` a throw · `wave(t, every, size)` to and fro · `bump(t, a, long)` 0-1-0, a beat · `during(t, a, b)` there from a to b, faded · `along(points, k)` a place on a path.
A thing arrives ON its word: `pop(t, at("frost") - .1)`.

## Drawing (x, y is always the MIDDLE)
```js
g.fill(["#8cc6ea", "#dff0f7"]);                       // the whole ground, top to bottom
g.ground(1250, "#7cc36a", { hill: 30, seed: 2 });      // land from y down
g.rect(x, y, w, h, { fill, round: 20 });  g.circle(x, y, r, { fill });  g.oval(x, y, w, h, { fill });
g.shape([[x, y], ...], { fill, soft: true });          // any form; soft rounds it
g.line([[x, y], ...], { w: 12, color, soft: true, draw: k, dash: [20, 16] });   // draw 0..1: it draws itself
g.arrow([x, y], [x, y], { bend: 80, draw: k, color, w: 14 });
g.text("xylem", x, y, { size: 64, color, plate: "#fff", font: "hand" });         // labels, numbers; at least 44 high
```
More for every form: `line: 0` no outline (default `LOOK.line`), `ink`, `shade: true` (darker right side), `fill: null` outline only, `fill: [top, bottom]`.
**Groups:** `g.at({ x, y, s, r, a, sx, sy, id: "tree" }, g => { ... })` moves, sizes (s), turns (r, degrees), fades (a) all inside, drawn round its own 0, 0. Give the chief things an `id`: the check follows them.
**Camera:** `g.cam({ x, y, zoom }, g => { ... })`. **Window:** `g.inside(c => c.arc(x, y, r, 0, 7), g => { ... })`. **Enlarged:** `g.lens(x, y, r, g => { drawn round 0,0 }, { to: [x, y] })`. **Look here:** `g.spot(x, y, r)`. **Light:** `g.glow(x, y, r, color)`.
**Colours:** `tint(a, b, k)`, `dark(c)`, `light(c)`.

## Ready things
```js
g.person({ id: "ana", x, y, h: 600, shirt: "#e8604c", pants, hair, skin, long: true,      // x, y = the ground between the feet
  turn: 1, walk: steps, lean: 10, sit: 0, handR: [.3, .6], handL: [-.2, .3],                // hands in heights of the person, from the feet, y UP
  face: { mood: "worried", look: [1, 0], talk: 0 }, hold: g => { ... }, hat: (g, r) => { ... } });
g.face(x, y, size, { mood: ["calm", "scared", k], look: [0, 1] });                          // on anything: a drop, a germ, a planet
g.tree(x, y, h, { leaf, full: 1, kind: "pine", snow: 1, face: { mood } });
g.sun(x, y, r); g.cloud(x, y, w); g.drop(x, y, r); g.flake(x, y, r); g.shadow(x, y, w); g.falling("snow", 60);
```
Moods: calm happy joy sad worried scared shocked angry cold sleepy proud think. A walk: `walk` grows by 1 for every .68 h of way.
