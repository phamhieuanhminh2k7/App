# Figures that act (23 December 2026)

Judged by stills and rows of close pictures; nobody has watched it move. Word times are estimated.
`people/video.mp4` (28 s: one man, then two people), `things/video.mp4` (23 s: tree, drop, germ, box, animals, planet).
Every gesture and its name: `poses/s0.jpg` (people), `s1.jpg` (things), `s2.jpg` (animals), `s3.jpg` (clothes).

## Works
**For the kit: put the whole of `parts.js` after `kit.js`**.
```js
const go = path(t, 720, [0, -160], [at("stops"), 700, .4], [at("turns"), 700, -1]);   // 720 = his height; [second he arrives, x, looks where]
man(g, { id: "tom", go, y: 1230, h: 720, shirt: "#e8604c", face: { mood: "happy" },
  do: [wavePose(pop(t, at("waves") - .25), t), shiver(k, t), jump(t, at("jumps"))] });   // later ones lie over earlier ones
alive(g, { id: "drop", x: 500, y: 1240, w: 170, h: 215, legs: 80, limb: "#4aa8ea", faceAt: [0, 34], armsAt: .22,
  do: [point(1, [800, 900])], face: { mood: "calm" } }, g => g.drop(0, 0, 86));          // arms, legs, face on ANY drawing
beast(g, { kind: "dog", go: path(t, beastSize(400), [1, -260], [2, 235]), y: 1240, h: 400, sit: k, wag: 1 });   // dog cat bear fox; lie: 1 sleeps
bird(g, { x, y, h: 190, fly: 1, turn: -1 });
```
- Gestures 0..1: wavePose point shrug shiver think hips cheer carry crouch push sitPose tired laugh clap tell leanBy. With their own clock: jump startle fall nod no. `talking(t, a, b)` = the mouth on the words.
- Own gesture: `G(k, { handA: [forward, up], bendA: -1 }, { lean: 5 })`; hands in arm lengths from the shoulder, so it fits men and things, left and right.
- **Feet do not slide**: each step has a fixed place on the ground; the hip sinks as far as the legs need, which gives the bob by itself. `node slide_check.mjs people`: a standing foot is 0.0 points off (men, drop, four beasts). With steps made too long on purpose the same check says 145, so it can fail.
- Reaction: the second one starts .2 to .4 s after the first; first the face, then the body.
- Lifting: `box: g => crate(g, 150), boxAt: [x, y, 1 - ease(t, grab, grab + .3)]`.
- Clothes, props, hair: listed above `man` in `parts.js`, drawn in `s3.jpg`.

## Does not work
- `turn: 0`: use .2 or -.2 for "to us". Let `path` turn him: by hand the arms jump.
- Things whose arms begin beside the eyes: the arm crosses the face. Lower `armsAt`, or a smaller face.
- `sitPose` on `alive` hardly reads as sitting. A tree's hanging hand reaches below the ground if `arm` is long.
- For a push the distance of the two is set by eye.

## Not tried
Running with both feet in the air, stairs, handing a thing over, more than two people, back view.

## Faults of the kit
- `person`: `walk` starts in the middle of a stride, so by its code the feet jump at start and stop (not measured); it has no way to turn round. Repair: `man` and `path`.
- `shade` changes sides when mirrored with `sx: -1`; `man` corrects it.
- `film.mjs check` once ended with "unsettled top-level await" and wrote nothing, after a row of runs; the next run worked. Cause not found.

## Wrong turns
1. **The feet were nailed but the head fell 76 points in one picture.** Noticed by luck: I had added a second number to the check. Cost: a round. *Type:* a rule switched on and off at a limit. *Prevents:* measure what a repair does to its neighbours.
2. **Hands across faces, elbows up at the chin.** Noticed on the pose sheet. Cost: two rounds. *Type:* the end is right, the way to it is not. *Prevents:* a sheet of every state on every kind of body before any scene.
3. **"Turns around", but he already looked at the box.** Noticed on the overview. *Type:* the start already equals the result, so nothing happens. *Prevents:* ask for each verb what is different before it.
4. **The box slipped sideways when lifted.** Noticed in close pictures, not by the check (a held box has no `id`). *Type:* a thing changes owner and takes the new owner's place at once. *Prevents:* blend at every handing over.
5. **A waving fist with a thumb looked like pointing**, visible from the first sheet, repaired last. *Type:* a flaw seen early and passed over. *Prevents:* cover the name and ask what the picture says.
