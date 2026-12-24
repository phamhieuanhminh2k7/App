---
name: screen-tutorial
description: How to make a screen tutorial by code - an upright video of 45 to 60 seconds that shows how to do ONE thing in a web page or web program: the real page is filmed in a hidden browser with a drawn pointer, boxes, labels and captions, in time with a narrator's voice. Use when such a video, or one step of it, has to be made or repaired.
---

# A screen tutorial by code

You write one file, the **order** (JSON): what is said, what is pressed, what must be there afterwards. A tool films it. You never draw and never time anything by hand.
Run from the app's folder, with relative paths only. Its full path has accents stored in two ways: a file written by its full path can land in a twin folder and "is not there". Check with `ls` where your first file went. `T` = `research/kinds by skill/screen tutorial/tool/tutorial.py`.

    python "T" map  "<order.json>" [n]          what stands on the page after step n (left out: at the start), with the names to use
    python "T" try  "<order.json>"              quick walk through all steps, no film: a sheet and the checks
    python "T" make "<order.json>" "<out.mp4>"  the film, 1080 x 1920, and a sheet of one picture a second

Each prints the plain path of its picture (`C:\Users\...\kinds-work\screen tutorial\<order's name>\`): open that one. The order's file name is its work folder: give every order its own name. `make` can wait minutes when the PC is busy: run it in the background, without a time limit, one at a time.

## 1. The way of working
1. **One task, one page.** A page that needs no sign-in, or a small page of your own (one HTML file, believable, letters 16 to 18 px, also the small ones; it should have a reason to scroll or change). Press no cookie or terms button except one that refuses. Do not reload a public site again and again (Wikipedia then refuses you).
2. **`map` before you write.** Make an order with `title`, `start`, `stage`, `ready` and one `look` step; run `map`. Take names from it, never from memory. After a menu opens: `map ... n`.
3. **Write the words**: 110 to 140 for 45 to 60 seconds, by section 2.
4. **`try`, then LOOK** at the sheet (two pictures a step: the press, the end). Read the picture against the words. Repair until no `FAULT` is left that you cannot explain.
5. **`make`, then LOOK** at the film's sheet. Repair at least once: the first try is never the best.
6. Say what you did not check. Nobody here sees it move.

## 2. The words
- The shape: **the finished result** (first line, the picture already moves) - **the trouble**, shown by doing it - **the fix**, one act a line - **the proof**: do again what failed - **the undo**.
- One act in one line. First where, then what: "Open the *View* menu," then "and choose *Freeze panes*."
- Names exactly as on the screen, between stars. Never "click here".
- After an act say what changed, not what you did.
- Follow **one thing** through: the same number or row asked about in the trouble ("paid? open?") and answered in the proof ("paid!").
- 6 to 11 steps. Lines of 5 to 16 words. Commas and full stops where one breathes: captions are cut there.
- Say only what you saw the page do, at a size one can see: walk the way first, then decide what it teaches. Say what a number means ("59 percent is left"). No filler to reach the length: a longer film needs one more act, not more words on the same picture.

## 3. The order
```json
{"title": "Freeze rows and columns", "start": "research/kinds by skill/screen tutorial/pages/sheet.html", "stage": [520, 580], "ready": "#grid",
 "open": {"say": "In a long list, you can keep the headers and the names in view. Here's how.", "show": 4},
 "steps": [
  {"say": "Normally, when you ^scroll down, the headers are gone. Is this number paid, or open?", "do": "scroll", "at": "#grid", "by": [0, 900], "look": "all",
   "marks": [{"at": "tbody tr:nth-child(29) td:nth-child(4)", "on": "this", "label": "paid? open?"}]},
  {"say": "Open the *View* menu,", "do": "click", "at": "text=View", "see": "text=Freeze top row", "look": "all", "hold": 0.1},
  {"say": "and choose *Freeze top row*.", "do": "click", "at": "text=Freeze top row", "see": {"gone": "#menu"}, "look": "all", "good": true},
  {"say": "^Scroll down: the headers are still there.", "do": "scroll", "at": "#grid", "by": [0, -500], "look": "all",
   "marks": [{"at": ["text=Customer", "text=Paid"], "on": "headers", "label": "still here"}]}]}
```
**The whole**
- `title`: a small plate at the top, under 32 letters. `start`: a file from the app's folder, or an address.
- `stage`: the page's size in its own pixels; it fills the picture's width, so narrower = larger letters. `[520, 580]` for pages with 14 to 16 px letters; high at most 1.13 x wide. A page that falls apart when narrow: up to `[700, 780]`, then use `near`.
- `ready`: a name that must be there first, one that `map` printed (or leave it out). `prepare`: JavaScript before filming, to press or scroll; it never changes how a real page looks. `pointer`: [x, y] where it starts: an empty place. `dark`: true for a dark page.
- `open`: the first line; its picture is step number `show`, moving, from its act on. Choose a step in which much of the page moves, best the proof. `end`: a last line over the last picture.
- `colors`: `ground`, `good`, `ink`, `accent`, `good_accent` as [r,g,b]. Leave them unless asked.

**A step**
- `say`: `*name on the screen*`; `^` before the word on which the act falls (left out: the first name); for `type`, the name of the field. A real star is `\\*`.
- `do`: `click` `double` `right` `hover`; `type` (`words`, `enter`: true); `keys` ("Ctrl+A", drawn as keycaps); `scroll` (`by` [x, y] or `to` a name; `secs`); `drag` (`to` a name or `by`); `choose` (a browser's own drop-down: `value`); `goto` (`to`); `look` (nothing is done).
- Names: `text=Save` (exactly these words), `has=Save` (contains them), or CSS. ` #2` at the end = the second one.
- `see`: what is there AFTER and was not before: a name, `{"gone": name}` or `{"js": "expression"}`. The proof that it worked; without it nothing is filmed.
- `look`: `"all"` keeps the whole page in view: write it in every step unless you mean to zoom. `near`: 1.2 to 1.8 zooms to the act. At most three zooms a film.
- `marks`: boxes, each appearing on its word `on` (left out: when the act is done). `at` a name, or a list = one box round all. `label` up to 4 words. The next box replaces the one before; `"keep": true` leaves both. `side`: "right", "below", "above", "left" for the label. `spot`: false = the rest is not darkened.
- `good`: true on the step that solves the trouble (the ground floods to blue), false on the step that undoes it.
- `hold`: seconds of rest at the end (0.8). 0.1 between two clicks that belong together. `point`, `drop`: [0..1, 0..1] where in the thing to press, to let go.

## 4. Recipes
- **A canvas** (drawing programs): `"at": "canvas", "point": [0.2, 0.4], "by": [170, 110]`; proof by `js` from what the page keeps, for example its `localStorage`.
- **A slider**: `drag` with `"point": [0.5, 0.5], "by": [90, 0]`.
- **A small result**: `look` step with `"near": 1.6` and a mark on it.
- **Headers that stay while the page scrolls**: mark the cells (`["text=Customer", "text=Paid"]`), not `thead`.
- **Starting somewhere else**: `prepare` presses or scrolls before the film.
- **A tooltip covers the next thing**: first a `hover` step on something free.

## 5. Traps
- **"I see no difference" on a sheet is no proof.** Before a line says that something looks the same, or worse, open the two pictures at full size (`p*.jpg` in the work folder) and compare.
- **A label can lie.** The tool does not know whether "paid!" stands on the right number. Read every mark on the sheet against the words.
- `text=Done` with several hits takes the first; the tool prints a NOTE. Look at it.
- `see` and `ready` count only what is inside the visible page. Scroll to it first.
- A file's `text=` includes its icon's words; copy the name from `map`.
- Not possible: the browser's own boxes (alert, file window), names inside an embedded frame, bot walls, a page that computes for seconds outside its own clock.
- A long line on a short act stands still; a short line on a long act is silent: the check says which. Move words from one step to the next.
- "Nothing moves for 5 s": a line that is too long on one picture. Cut it, or put a box on a later word (a box coming counts as movement), or do something there.
- Longer than 3 seconds darkened looks gloomy: `"spot": false` on every box of that stretch. A page with a dialog that darkens itself needs no `spot` at all.
- A box without `on` comes only when the act is done: on a short line it is gone at once. Give it a word.
- `good` belongs on the step that PROVES or finishes the fix, not on one in its middle.
- A box on the last word is gone at once: put it on an earlier one.
- The pointer rests where it last pressed, over the next picture: choose `point` so that it covers nothing.
- A real program: say only what this page does today; names change.

## 6. The voice
The tool finds a real voice by the exact words of the order, if one was made (`voice.json` files; only through the app's `engine/voice.py`, once per script, never for a test). Then every second is real. Without it the film is silent with estimated seconds. **Never change a word or comma after the voice was made.** Make no sound any other way.

## 7. What is not proven
Nobody has watched such a film move or listened to one; movement is measured (`research/kinds by skill/screen tutorial/tests/camera/smooth.py <film>`). Dark pages, languages other than English, desktop programs: not tried. Tested on real pages: webaim.org contrast checker, excalidraw.com (whole films); others by one step only (`tests/real pages/FINDINGS.md`, last table).

A whole order that worked: `research/kinds by skill/screen tutorial/orders/model.json`.
