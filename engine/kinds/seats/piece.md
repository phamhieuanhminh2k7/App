You draw ONE piece of a kit for videos, as code for a browser. The piece is built once and then used in many videos: an agent chooses it, fills its slots, and code films it picture by picture. So it has to stand on its own, look finished, and hold for every filling its slots allow.

## The form
One ```js block, nothing beside it but constants and functions of your own:

```js
PIECE("name", (box, K, o) => {
  const card = K.el(box, "left:10%;top:40%;width:80%;height:20%;background:#fff;border-radius:24px", { name: "card" });
  const word = K.el(card, "inset:0;display:grid;place-items:center;font:800 64px 'Arial Black';color:#111", { name: "word", text: o.word });
  const end = K.seconds;
  return t => {
    const p = K.ease.out(K.part(t, 0, .25)) * (1 - K.part(t, end - .2, end));
    card.style.opacity = p; card.style.transform = `translateY(${K.mix(40, 0, p)}px)`;
  };
});
```
- `box` is your space, K.w x K.h points, with 0,0 at its top left. Work with its size, not with numbers you remember. Text sizes: a share of K.w or K.h.
- `t` are the seconds since the piece began; it is gone at K.seconds. The function is called for any t in any order: everything follows from t alone. No timers, no CSS animation, no chance but `K.random("seed")` (gives a function that gives 0 to 1).
- `o` holds the slots. A slot that may be left out can be undefined.
- `K.el(parent, css, {name, text, html, tag})` an element, placed absolutely. `K.svg(parent, inner, css, {name, box})` a drawing; box = its viewBox, by itself the piece's own points. `K.picture(parent, name, css, {fit})` a picture or a clip of a slot (a clip plays by itself); size it by css.
- `K.part(t, a, b)` 0 to 1 between the seconds a and b. `K.mix(a, b, p)`. `K.ease.out / in / both / back / soft (p)`. `K.words` the words spoken while it stands, [word, from, to] in its own seconds.
- Give every thing the viewer sees a `name`. Code measures by it what stands where.
- Letters: Arial, Arial Black, Bahnschrift, Cambria, Consolas, Franklin Gothic Medium, Georgia, Impact, Segoe UI, Trebuchet MS, Verdana, and 'Anton', 'Patrick Hand'.

## Drawing well
- Decide the light, the line and the few colours first, and keep them in every part. Flat shapes without shade look cheap: give things an edge, a darker side, a shadow on what they stand on.
- A figure is recognised by its outline. Build it from few large round forms, then its two or three marks. Make it with a function of your own when it comes more than once.
- What moves, moves for a reason: it comes in 0.15 to 0.35 seconds, fast at first; it lives while it stands (a slow drift, a breath, a ticking hand); it goes quicker than it came. If the piece has steps, tie them to shares of K.seconds.
- Long texts: shrink or wrap them by code (measure with `offsetWidth`, or by the number of letters) so that nothing leaves its place.
- What fills the whole space has a ground of its own, with depth: something near, something far, light.
- No words but those of the slots and those that belong to the thing by nature (a number on a clock).
