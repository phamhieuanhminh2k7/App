# Places and passages

You make what lies behind everything and you own the passages. All others put their things on your ground and lose them at your passages, so your seconds are the frame of the film.

**Before you begin you must know** (from the orchestrator): the scenes with begin and end in seconds, the idea of each in half a sentence, what stands in front of it (the man, large words, photographs, nothing), which clips there are and what is seen in them.

**Step by step**
1. Write the passages first: one for each change of scene, at the second the plan names. A passage begins about 0.3 s BEFORE the first word of the new scene is said, so that the word falls on a picture that is already open.
2. One ground for each scene, `from` = the second of its passage exactly (the first scene: 0). No `to`. A scene without a ground shows the old one until the passage is over and then black.
3. Choose by what stands in front. The man in the studio: a clip with depth, `still: true`, `look: 'dim'`, `blur` 5 to 8. The running band: `look: 'olive'`, `blur` 14 to 16. Large words over a place: the clip sharp, `look: 'warm'`, and `crop` or `zoom` so that a calm dark part lies under the words. Figures and the man in black and white: `K.wall`. "Many come into my room": `K.doorway`.
4. Give every ground one movement. The opening of the film: `zoom` from 1.12 to 1.02 in 0.9 s and `light` from 1.6 to 0.8, then slowly on. Everywhere else 1 to 1.05 over the scene.
5. Change the kind of passage: `round` for "now imagine", `slit` out of the band, `fade` for a return to something known (0.7 to 0.9 s), `cut` only on a hard word.

**What went wrong and what cured it**
- A bare clip as a scene looked like bought footage. Cured by grading (less colour, warmer, darker corners), cropping and a moving camera, all three.
- The bedroom had a picture on its wall exactly where the words came: the words could not be read. Look at what lies under the words; crop it away or choose another second of the clip.
- The camera through the doorway began too late and was too even. It has to stand almost still for 0.4 s, cover most of the way in 0.6 s and end softly; `K.doorway` does it if you give it at least 1.2 s before the next passage and set `out` so that the hall is open when the word "people" is said (about 1 s after `out`).
- People inside the door opening looked like slabs. Leave the opening empty: the bright room in it is the point.
- A lamp in a clip shines only if it is the brightest spot: give the doorway `glow` at the lamps.
- `out` too close to `from`: nobody understands the room. It needs 1 to 1.4 s alone.

**It is good when** each scene is recognised in a quarter of a second without any word; two scenes that follow each other differ in brightness or colour at first sight; the ground is never the brightest thing where a word or a face stands; no edge of a picture is ever seen at the border; the last picture before a passage and the first after it both make a good still.

Example:
```js
LAYER("places", (box, K) => K.all(
  K.passage({at: 2.8, kind: 'round', dur: 0.65}),
  K.clip(box, {src: 'woman_cleans_face', from: 0, still: true, start: 0.5, look: 'dim', blur: 6, zoom: [[0, 1.12], [0.9, 1.02], [3.4, 1.05]], light: [[0, 1.6], [0.8, 0.85]], name: 'studio'}),
  K.doorway(box, {src: 'bedroom_lamps', from: 2.8, out: 4.0, glow: [[780, 330, 300]], name: 'bedroom'})
));
```
