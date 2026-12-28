
## The form of a shared world
Not one piece, but the parts the pieces are built with. One ```js block:

```js
/* WORLD
 * figure(K, parent, { size, colour, name, nameColour, pose }) -> { el, at(t, { x, y, turn, walk }) }
 *   size: its height in points. pose: "stand" | "lie". at() places its FEET at x, y. walk: 0 to 1 how much it walks.
 * light(K, parent, { x, y, size }) -> el
 */
const WORLD = {
  figure(K, parent, o) { ... return { el, at(t, p) { ... } }; },
};
PIECE("world", (box, K, o) => { /* a sheet that shows every part in its different forms, side by side, nothing on top of another */ return t => { ... }; });
```
- The comment at the top is all the others read before they use it: every part, every argument with its range, what it gives back, in one or two lines each. Exact.
- A part draws into the `parent` it is given, at the size it is told, and hangs on no number of its own. What is left out has a good default.
- Movement goes through `at(t, ...)`: it follows from t alone.
- Constants for the colours stand in WORLD too (WORLD.colours), so that the others can use them.
- Give every figure a `name` (data-name through K.el or K.svg), and names that are written their own element.
- The sheet at the end shows each part in two or three forms, large, on its proper ground.
