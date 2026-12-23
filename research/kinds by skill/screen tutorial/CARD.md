# The card: how a screen tutorial is ordered (draft of the skill's core, 23 December 2026)
One file `order.json` says everything; code films it, moves the camera, draws pointer, boxes, captions, and checks by numbers.
    python tools/tutorial.py map  <order.json> [after step N]      what stands on the page (names to use) + a picture
    python tools/tutorial.py try  <order.json>                     quick run of all steps: a sheet with before and after of each step, and the checks
    python tools/tutorial.py make <order.json> <out.mp4>           the film (1080x1920, 30/s, silent), its sheet, the checks
```json
{"title": "Keep the headers in view", "start": "path/to/page.html or http://...", "stage": [800, 816], "open": "result", "ready": "#grid",
 "steps": [
  {"say": "Scroll down: the headers are *gone*.", "do": "scroll", "at": "#grid", "by": [0, 600], "look": "all"},
  {"say": "Open *View*.", "do": "click", "at": "text=View", "see": "text=Freeze top row"},
  {"say": "Click *Freeze top row*.", "do": "click", "at": "text=Freeze top row", "see": {"gone": "#menu"}, "look": "all", "mark": "thead", "label": "stays"}]}
```
- `start`: a file (path relative to the app's folder) or an address. `stage`: the page's size in its own pixels (narrower = everything larger). `ready`: what must be there before the start. `prepare`: JavaScript run before filming (example data). `dark`: true for a page that has a dark look.
- Names of things: `text=Save` (its whole words), `has=Save` (contains), or CSS (`#id`, `.class`). ` #2` at the end = the second one. Shadow roots are searched too.
- `do`: click, double, right, hover, type (`words`, `enter`), keys (`keys`: "Ctrl+A"), scroll (`by`: [x, y] or `to`: a thing), drag (`to` a thing or `by`), choose (a browser drop-down: `value`), goto (`to`: address), look (nothing is done: only a line and a view).
- `see`: what must be there AFTER the step and was not there before: a name, {"gone": name} or {"js": "expression"}. It is the proof that the click worked.
- `look`: what the camera shows afterwards (a name, or "all" = the whole page); without it, `see`. `mark` + `label`: a box round a thing afterwards, with at most 3 words.
- `say`: the caption, at most 12 words; *stars* = names exactly as on the screen. `hold`: longer rest at the end of a step, in seconds.
- `open`: "result" shows the finished picture first for 2.5 s under the title.
