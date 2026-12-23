# The card: one order file -> one finished tutorial
`T` = `research/kinds by skill/screen tutorial/tool/tutorial.py`. Run from the app's folder, with relative paths.

    python "T" map  "<order.json>" [n]          what stands on the page (after step n), with the names to use + a picture
    python "T" try  "<order.json>"              quick walk through all steps (10 s): a sheet with two pictures per step (the press, the end) + checks
    python "T" make "<order.json>" "<out.mp4>"  the film (1080x1920, 30/s), a sheet of one picture a second beside it (<out>.png), the checks (about 1 minute)

The pictures to open are printed with a plain path under `C:\Users\Quan\kinds-work\screen tutorial\<name of the order>\`. **Every order needs its own file name**: the name is its work folder.

```json
{"title": "Keep your headers in view", "start": "research/.../page.html", "stage": [660, 730], "ready": "#grid",
 "open": {"say": "This list is long, but its headers never leave. Here is how.", "show": 3},
 "steps": [
  {"say": "Normally, when you ^scroll down, the headers are gone.", "do": "scroll", "at": "#grid", "by": [0, 900], "look": "all"},
  {"say": "To fix that, open the *View* menu at the top.", "do": "click", "at": "text=View", "see": "text=Freeze top row"},
  {"say": "Now click *Freeze top row*.", "do": "click", "at": "text=Freeze top row", "see": {"gone": "#menu"}, "look": "all", "mark": ["text=Customer", "text=Open"], "label": "stays here"}],
 "end": {"say": "That is all."}}
```
**The order**
- `title`: over the whole film, best under 28 letters. `start`: a file (from the app's folder) or an address.
- `stage` [wide, high] of the page in its own pixels. It becomes 1016 wide in the picture, so narrower = everything larger. High is at most 1.112 x wide.
- `ready`: a name that must be there before filming starts. `prepare`: JavaScript run before filming (example data, a banner taken away). `dark`: true = the page's dark look.
- `open`: the first line; the picture shows the end of step `show` (left out: the last step). `end`: a last line over the last picture.
- `colors`: {"ground","ink","name","accent"} as [r,g,b]. `pointer`: [x, y] where the pointer starts.

**A step**
- `say`: the words spoken and shown. `*stars*` = names exactly as on the screen (yellow). The act falls on the word after `^`; without `^` on the first name.
- `do`: click, double, right, hover, type (`words`, `enter`: true), keys (`keys`: "Ctrl+A"), scroll (`by`: [x, y] or `to`: a name), drag (`to` a name or `by`), choose (a browser's own drop-down: `value`), goto (`to`: address), look (nothing is done).
- Names of things: `text=Save` (exactly these words), `has=Save` (contains them), or CSS (`#id`, `.class`). ` #2` at the end = the second one.
- `see`: what is there AFTER the step and was not before: a name, {"gone": name} or {"js": "an expression"}. It proves the act worked; without it the film stops.
- `look`: what the camera shows afterwards (a name, or "all"); left out: `see`. `near`: a zoom you set yourself for the act (1 to 2.2) or "all".
- `mark` (a name, or a list = one box round all) + `label` (up to 4 words): an orange box afterwards, the rest darker (`spot`: false = not darker). `mark_from`: "start" = from the beginning of the step.
- `hold`: seconds of rest at the end (0.5). `point`/`drop`: [0..1, 0..1] where in the thing the pointer presses / lets go.
The camera, the pointer, the captions and the timing are worked out by the tool. A step lasts as long as its line or its act, whichever is longer.
