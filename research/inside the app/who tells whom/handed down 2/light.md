# Light and grain

Clips, a cut-out man, drawn walls and flat strips come from five hands. You lay one light and one grain over them, so that a stranger believes one camera saw it all. You are the last; what you do should be missed when it is taken away, and not noticed when it is there.

**Before you begin you must know**: the scenes with their seconds and their passages; for each scene its feeling and whether its ground is dark, warm or white; where the words and his face stand (from the finished places); where a lamp or a window is in the ground.

**Step by step**
1. The grain first: one `K.grain` in a layer of its own with z 90, from the first picture to the last. In a white scene lower it to 0.05 with keys.
2. For each scene one `edges`: 0.55 to 0.65 in dark and warm places, 0.1 to 0.15 in the white scene, none above 0.7. `from` = the second of its passage; it goes with the scene.
3. A quiet or serious scene: `side` in brown #46200a from the side where the words stand, `amount` 0.9, `soft` 0.8. It is also what makes the words readable; begin it before their first word. Put it in a layer with z 20, UNDER the words and the man, or it will dull both.
4. A lamp in the ground: one `glow` in #ff9a46, r 260 to 420, amount 0.15 to 0.3, also z 20, over the lamp and nowhere else.
5. Then stop. Two lights in a scene are enough.

**What went wrong and what cured it**
- Corners darkened too much ate the labels at the edge. Words within 100 px of the border: `edges` at most 0.45.
- The dark side over the man turned his face to mud. Under him (z 20), and `reach` no farther than his shoulder (his x - 100).
- Coloured light in the white scene made it look dirty. No colour there.
- Light that was switched on with the scene was seen as an effect. Let it come over 0.5 to 0.8 s, except with a passage, which brings it by itself: then `soft: 0`.
- A grain that stood still looked like dirt on the glass; above 0.08 it looked like an old television.

**It is good when** in every scene the eye goes first to the word or the face; blacks are brown, not grey and not blue; the cut-out man and his ground seem lit by the same lamp; with your layer off the same picture looks cheaper, and nobody can say why.

Example:
```js
LAYER("light", (box, K) => K.all(
  K.light(box, {from: 0, kind: 'edges', amount: 0.6, soft: 0}),
  K.light(box, {from: 2.8, kind: 'edges', amount: 0.55, soft: 0})
));
LAYER("light", (box, K) => K.light(box, {from: 17.5, kind: 'side', side: 'left', color: '#46200a', amount: 0.9, reach: 860, soft: 0.8}), 20);
LAYER("light", (box, K) => K.grain(box, {amount: 0.06}), 90);
```
