# Showing the unseen (23 December 2026)

Three silent clips with estimated word times: `tree/` (16.7 s), `earth/` (16.1 s), `sound/` (13.2 s). The functions, with their arguments, are in `parts.js` (same file in each clip). Judged by stills and numbers: nobody saw them move.
Drawing takes 8 to 13 ms a picture on average (95 of 100 under 23); a few single pictures stalled 350 to 600 ms, cause not looked for.

## Works
```js
// cut open: draw the whole thing, then this on top. how: "peel" | "doors" | "slide"
cutaway(g, { hole: points, k, how: "peel", back: "#d8a56e", front: g => bark, inside: g => pipes });
// into it and back (k from 1 to 0): two ordinary full pictures, one ring
dive(g, { k: ease(t, a, a + .9), x: 522, y: 1010, r: 52, ring: pop(t, a - .5), outer: g => treeView(g, t), inner: g => pipeView(g, t) });
// labels: pin INSIDE the camera, tag OUTSIDE it
pin(g, "air", x, y);   tag(g, "air", "air", { at: [890, 1130], k: lin(t, s, s + .4) });
// flows
pipe(g, path, { w: 70, full: k, moved }); puffs(g, path, { upTo: k }); wire(g, path, { on: k });   // also heat, bolt, flame, stream
chain(g, path, { n: 9, moved, at: .55, wedge: bubbleRadius + 88, snap: k, gap: 150, draw: g => molecule(g, 0, 0, 84, { face }) });
// needles into cells: tips first, then cells, then needles
const lines = tipsOf(n).map(p => [[n.x, n.y], p]);
cells(g, { size: 250, state: (i, x, y) => ({ hurt: hurtBy(lines, x, y, 105) }) }); crystal(g, n.x, n.y, n);
level(g, anyShape, { soft: true, k: .62, boil: 0 });  air(g, x, y, w, h, { start, front });  B.turn = driven(A, B); gear(g, B);
```
- **One world, one camera** (`earth`): heat, water, steam, wheel, magnet, wire, lamp in one wide drawing; the camera follows.
- **Changing speed**: `gone(t, [2, 300], [3, 0])`, never `t * speed`.
- **Cause**: `impact(...)` at the touch; the change starts then, never before.

## Does not work
- An inner picture painted only 1080 x 1920: its edges show in the ring. Paint x -570 to 1650, y -150 to 2070.
- A dive at a plain surface: for about 0.2 s nearly one colour. Dive at something with detail.
- `level` fills by HEIGHT: "62 %" of the body is height, not volume.

## Not tried
`swing` (line wave), `cause` and the `bubble` of `pipe` are written but in no clip; a dive inside a dive; `cells` under 90 wide; real word times.

## Faults of the kit
1. `g.fill` is only 1920 high, so it leaves bare corners in a dive or a turned camera: `fill(colors) { this.rect(W / 2, H / 2, W * 3, H * 1.3, { fill: colors, line: 0 }); }`
2. `_paint` cannot take a ready path. Add: `shapePath(p, o = {}) { this._paint(p, o, o.box || [0, 0, W, H]); }`
3. A person standing still has bent knees and elbows, and a raised arm covers the face. Not repaired.
4. The check still says "EMPTY" 3 times (sky, flesh); left on purpose. It does not measure drawing time.

## Wrong turns
1. **The effect came before its cause.** Cells browned before a needle existed (length 0 still "touched"). Two looks missed it; eight pictures close together showed it. Cost: a round. Type: a rule is wrong at its zero value. Prevention: look just BEFORE each cause.
2. **A push that faded with distance** squeezed the broken chain into a heap. Seen at look two. Type: a rule made for one phase is kept in the next. Prevention: look at each phase alone.
3. **No time to see the result.** The way back began 0.2 s after the snap; I lengthened the next sentence. Type: the next step starts before the last is understood. Prevention: plan 0.6 s of rest after each payoff.
4. **Labels too late or on their own dot** ("core", "hot rock"). Type: a pointer hides its target. Prevention: label 150 or more away.
5. **The number stood under the subtitles** at 0 %. Type: a moving thing is judged only at its end place. Prevention: look at both ends.
6. **Arms over the shouting face**, two rounds. Type: a borrowed part is used without its own test.
