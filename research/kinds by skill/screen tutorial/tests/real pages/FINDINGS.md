# Real pages (23 December 2026)
19 pages mapped, 18 tried (one or a few steps), 2 made whole: `contrast.mp4` (33.9 s), `arrows.mp4` (38.5 s), silent. I opened both sheets (one picture a second); nobody watched them move. All trials and both films ran on MY COPY of the tool, not on `tool/`. Orders: `orders/`, `trials.py`.

## Repair the tool first (`tool changes.diff`)
1. **Blank pages.** Excalidraw, Desmos, caniuse, RegExr came out white and "ready never came", now and then. If the clock ticks before `<html>` has arrived, `T.tick` puts its `<style>` in as the whole document. Repair: skip the document while it has no `documentElement`; append to `head ?? documentElement`. Blank in most runs before; in none after (9 of 9 in the direct check).
2. **`type` sends no keys** (`Input.insertText`). Desmos stayed empty; timeanddate never searched for the city. Repair: real keyDown/keyUp per letter. Both then worked.
3. **`map` hung on a long Wikipedia article** ("no answer in 30 s"). Repair: read each thing's words once per map (then 25 s).
4. A label under its own checkbox counted as "covered". Repair: `o === e.control`.

## Works
- Stage [700, 770] for nearly all; OpenStreetMap at [800, 880].
- Canvas: `"at":"canvas.interactive","point":[0.143,0.39],"by":[170,110],"near":"all","look":"all"`. `point` is a share of the canvas, `by` is pixels. Proof through what the page saves: `{"js":"JSON.parse(localStorage.getItem('excalidraw')||'[]').length==1"}`.
- A small result: `hover` on it with `"near":1.6,"point":[1.3,0.7]` and a `mark`. With `look` the picture stood still 4.2 s (a fault).
- `"spot":false` on the step that `open` shows; otherwise the film begins grey.
- No page needed `prepare`; no cookie banner blocked one.

## Traps
- `ready` and `see` count only what is inside the visible page: a field further down never "comes".
- Stars in `say` are name marks: `*0 9 * * 1-5*` is shown as "0 9 1-5".
- `scroll` at `body` fails when an inner part scrolls (Squoosh): name something inside it.
- "Letters 23 px" for a whole canvas is a false alarm.
- OKLCH opens with a random colour: give one in the address (`#0.7,0.1,130,100`).
- Splash screens (regex101): `"ready":{"js":"document.querySelector('.cm-content') && !document.querySelector('#app-loading')"}`.
- Wikipedia answered "Too many requests" once: do not reload it often. Its contents button, language list and link previews did not open in the film; cause not found.

## Pages a cheap agent can use (after the repairs)
"Whole" = a finished film; "step" = only that act was seen to work, the rest of the task is a guess.

| Page | Task | Proven | Mind |
|---|---|---|---|
| webaim.org contrast checker | is grey text readable | whole | `#Hex1`, `#ratio`, `#normalAA` |
| excalidraw.com | arrows that stick to boxes | whole | canvas, see above |
| crontab.guru | a schedule in plain words | step | `#input`, `#hr`; stars |
| tldraw.com | draw a shape by key | step | `.tl-canvas`, `.tl-shape` |
| desmos.com/calculator | a slider that bends a curve | step | repair 2; sign-in note at the bottom |
| desmos.com/fourfunction | a sum | step | small keys, zoom |
| openstreetmap.org | change the map's layer | step | welcome box on the left |
| caniuse.com | does my browser know WebP | step | `#feat_search` |
| oklch.com | turn a hex colour into OKLCH | step | field by its aria-label |
| fonts.google.com | find a font by name | step | `text=Search` |
| timeanddate.com converter | compare two cities | step | repair 2 |
| unitconverters.net | Celsius to Fahrenheit | step | lists need `choose` |
| SVGOMG | shrink a drawing | step | `text=Demo` |

Not for a cheap agent yet: Squoosh (still computing when filming ended), regex101 (crowded, a news box), jsonformatter.org (letters 16 px), MDN (its example is a frame; names inside frames cannot be found), Wikipedia, RegExr (offline for maintenance).

## Not tried
Wikipedia's appearance menu, other languages, dark look, clicking inside a frame, a page with a forced banner.

## What the tool lacks
- Names inside frames; a star in `say`; a wait for work outside the page's clock (Squoosh).
- Address and title when `ready` fails: a white page looks like a wrong name.

## My own wrong turns
- Took white pages for a wrong `ready` and ran them again with guessed names: about 3 minutes. Type: *a guess repeated instead of looking at the state.* Prevent: print address, title and number of elements at the first failure.
- Guessed names for several pages; they failed. Type: *writing from memory what can be read.* Prevent: `map` before every order.
- Opening picture was grey; seen in the sheet, one more render. Type: *an effect reused where it means something else.* Prevent: look at the first second on its own.
