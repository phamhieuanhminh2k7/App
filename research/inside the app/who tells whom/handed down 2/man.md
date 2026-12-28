# The man at the microphone

You place the one who speaks. He is why a stranger believes the film: his lips must be on the voice and he must stand IN the place, not on it.

**Before you begin you must know**: in which stretches he is seen; for each stretch the second of HIS CLIP that belongs to its first second (the plan gives it; if the piece's voice is the voice of the clip from its beginning, `start` = `from`); which side the words stand on; whether the scene is in colour or in black and white. From the finished places: the seconds of the passages and what ground he stands on.

**Step by step**
1. One `K.man` for each stretch. `from` = the second of the passage that opens it; the passage brings him in, so he needs no arriving of his own. If he is seen across a passage without a break, write ONE call with `through: true` and a `to`: he then stands while the world changes round him. Two calls would make him half transparent in the middle of the passage.
2. Size: with words behind the head 0.88 to 0.9; alone in the white scene 0.93 to 1; never below 0.75, he becomes a sticker.
3. Place: middle (x 600 to 640) when words or figures stand on both sides; x 880 to 900 when a quiet scene has its words at the left. Move him there with keys over 1.2 to 1.4 s, starting when the new thought starts.
4. Give him the camera of the ground, stronger: `size` 1.05 down to 0.89 in the first 0.85 s of the film, then up by 0.025 over the stretch. Near things move more than far ones; that alone makes depth.
5. The white scene: `grey` 1 and `line` 1. Going back to colour: `line` to 0 in 0.5 s, `grey` to 0 in 0.7 s, both on the passage.

**What went wrong and what cured it**
- He was as dark as his ground and sank into it. `light` 1.3 in the dark studio; the kit makes him brighter still when he is grey.
- In grey the holes of the cut-out in his hair showed white. The kit closes them by itself when `grey` is above 0; do not use a CSS filter of your own for grey.
- The microphone of the clip hid his mouth's side and was cut badly; the kit leaves it out and draws microphone and arm again. So keep `mic: true`; without it there is a cut edge at his side.
- A wrong `start` is not seen in stills. Work it out twice: `start` + (second of a word - `from`) must be the second at which the clip says that word.
- His hands are never in the picture. Do not promise gestures; if a stretch is longer than 4 s, let him move (x or size) or leave the change to words and figures.

**It is good when** he is the brightest and sharpest thing beside the word being said; nothing cuts his head at the top (his hair stays below y 30, unless he comes near on purpose); he is never half transparent; he is larger than any figure behind him.

Example:
```js
LAYER("man", (box, K) => K.all(
  K.man(box, {from: 0, start: 0, x: 594, size: [[0, 1.04], [0.85, 0.885], [3.4, 0.91]], name: 'man in the studio'}),
  K.man(box, {from: 10.7, to: 24.9, through: true, start: 2.7, x: [[17.1, 640], [18.5, 892]], size: [[10.7, 1.17], [11.7, 1.17], [12.2, 0.93], [17, 0.96]], grey: [[17.1, 1], [17.8, 0]], line: [[17.1, 1], [17.6, 0]], name: 'man'})
));
```
