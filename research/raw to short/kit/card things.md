# Card: THINGS laid into the footage (one row each in `"things"` of edit.json)
A row: `{"thing": kind, "from": "words said", "to": "words said", ...}`. It comes on the first word of `from` and goes after the last of `to`. All example rows below were drawn in all four looks.
**Keys every kind has**
- `from`, `to` (left out = the words of `from`), `near` (second, when the words are said twice), `hold` (seconds longer), `lead` (seconds earlier).
- `how`: `over` (on the footage) | `insert` (is the whole picture) | `behind` (only `number`: between the wall and the person).
- `where`: `top bottom left right middle`, or `[x, y]` pixels of the middle. Only a wish: the face and other things are never covered. `size`: 0.8 to 1.3.
- `on`: the word a part comes on, looked for from this row's first word (`"diesel#2"` = the second time). A part without `on` comes with the part before it.
- Nothing empty is shown: a thing begins with its first part, and stays 0.9 s after its last one by itself.
- Say little: 1 to 3 words a part. `python make.py check` tells what cannot be done and why; then `make.py look` and LOOK.
- Letters and numbers are never invented: only what is said or seen.

**number**: one price or number. `value`, `on`, `strike` (old one, crossed out before; `strike on`), `note` (small words; `note on`), `start` (counts from it and lands on the word of `on`)
`{"thing":"number","from":"if you get 8p","to":"still more","value":"£1.92","strike":"£1.99","note":"a litre of diesel","on":"£1.92"}`
`{"thing":"number","from":"beds","to":"there","value":"140","start":"0","note":"spiders","on":"cobwebs","where":"bottom"}`
`{"thing":"number","how":"behind","from":"I'm back and","to":"started","value":"2 km","note":"to the stream"}` (short values only, 2 to 4 signs: the head hides the middle)

**sum**: a calculation line by line. `lines`: `t` (begins with + - x / or =), `name` (small, beside it), `on`. The `=` line gets the rule and the stress. The code does not reckon: check it yourself.
`{"thing":"sum","from":"Let's just call","to":"still more","lines":[{"t":"£2.00","name":"diesel","on":"£2"},{"t":"- 8p","name":"off","on":"8p"},{"t":"= £1.92","name":"a litre","on":"£1.92"}]}`

**chart**: 2 to 6 `bars`: `name`, `value` (number or "£1.99"), `show` (other words for the value), `on`; `stress` (a name), `title`. Bars begin at 0. `"line": true` = points in time joined; its scale begins at the lowest value.
`{"thing":"chart","how":"insert","from":"£1.73","to":"take the diesel","bars":[{"name":"unleaded","value":"£1.73","on":"unleaded"},{"name":"diesel","value":"£1.99","on":"diesel"}],"stress":"diesel"}`

**list**: `points`: `t` (at most about 24 letters), `on`, `mark` `tick` | `cross`, `mark on`; `title`. At most 4 points.
`{"thing":"list","from":"You never want to","to":"plastic parts","title":"No straps over","where":"bottom","points":[{"t":"gas tanks","on":"gas","mark":"cross"},{"t":"exhausts","on":"exhausts","mark":"cross"}]}`

**label**: words with a pointer to a spot of the footage; the pointer stays on the spot while the camera moves. `at` [x, y], 0 to 1 of the picture of the cut film AS IT IS ON THE FIRST WORD, or at `seen` (word or second of the cut film) when you measured it there. `say` at most 28 letters.
- Point at the middle of the thing, never at its edge (at an edge the pointer slides to the ground behind it), and at something with marks on it (not a bare wall).
- When the spot leaves the picture or the shot changes, the label ends there. Under 0.8 s left = WRONG: take other words, or a `freeze` move there.
- See how well a spot is followed: `python things_track.py base.mp4 x y second long out.jpg`
`{"thing":"label","from":"My fuel","to":"guys, right?","at":[0.61,0.40],"seen":0.2,"say":"fuel filter","on":"fuel"}`

**box**: a ring or box round a spot, followed the same way. `at` [x0, y0, x1, y1] (or [x, y] and `r` 0.11), `say` (may be left out), `shape` `ring` | `box`, `seen`.
`{"thing":"box","from":"£1.73","to":"£1.99","at":[0.33,0.41,0.73,0.56],"say":"look here"}`

**draw**: a figure or cut-open view, drawn stroke by stroke. Places in units: 0 to 100 across, 0 to `tall` (100) down. `title`. `shapes` in the order they are drawn (later ones lie over earlier ones):
- `circle` [x,y,r] | `oval` [x,y,rx,ry] | `rect` [x,y,w,h] with `round` | `line` [[x,y],...] | `arrow` [[x,y],...] (bent through 3 points) | `path` [[x,y],...] (round; `closed`, `sharp`) | `text` with `at`, `size` (units, 8), `points at` [x,y]
- each may have: `fill`, `ink` (colour of the line), `wide` (1), `"line": false` (no outline), `dots` (how many specks), `dot` (their colour), `dot size`, `turn`, `mirror` (once more on the other side of x = 50), `on`, `until` (word it goes at), `goes` [dx,dy] with `goes on` (it moves).
- colours: water leaf soil stone metal wood skin fire sun dirt oil glass white black red grey, or accent second good bad ink paper of the look, or "#rrggbb".
- 5 to 12 shapes; big simple forms; a word stands wholly inside its shape or wholly beside it (made smaller by itself, else WRONG).
`{"thing":"draw","how":"insert","from":"So the entire","to":"at the bottom","tall":112,"shapes":[{"rect":[4,58,92,50],"round":3,"fill":"soil","dots":46,"dot":"stone","line":false,"on":"plant"},`
` {"path":[[49,60],[47,26],[38,10],[22,9],[11,22],[13,44],[26,59],[40,64]],"closed":true,"fill":"leaf","mirror":true,"on":"fat"},`
` {"path":[[44,56],[43,28],[36,16],[24,14],[15,26],[17,42],[28,54],[38,58]],"closed":true,"fill":"water","mirror":true,"on":"water"},{"text":"water","at":[30,34],"mirror":true},`
` {"path":[[48,64],[46,76],[40,88],[37,100]],"wide":1.8,"ink":"white","mirror":true,"on":"roots"},{"text":"roots","at":[15,78],"points at":[38,81]}]}`
`{"thing":"draw","from":"Definitely got","to":"besides water","tall":84,"hold":1,"shapes":[{"rect":[30,18,40,58],"round":2,"fill":"wood"},{"oval":[50,18,20,7],"fill":"metal"},{"oval":[50,18,8,3],"fill":"black"},`
` {"path":[[31,46],[42,42],[52,49],[61,43],[69,48],[69,70],[31,70]],"closed":true,"line":false,"dots":60,"dot size":1.4,"dot":"dirt","on":"something"},{"text":"dirt","at":[12,58],"points at":[33,58]}]}`

**sticker**: a picture with the look's rim. `file` (png, jpg) or `shot` {"word": ...} (the cut film at that word) | {"raw": second of the raw film}; `box` [x0,y0,x1,y1] 0-1 of it; `person`: true (the person cut out); `wide` 0.42 of the width; `say` (words under it)
`{"thing":"sticker","from":"50 litres at","to":"calculation","shot":{"word":"£1.73"},"box":[0.3,0.4,0.75,0.75],"say":"this pump","where":"bottom","on":"£1.92"}`
`{"thing":"sticker","from":"There's a lot of animals","to":"there anyway","shot":{"word":"experience"},"person":true,"wide":0.55,"where":"middle"}`

**clip**: a ready mp4 or png of another kit; its first picture comes on the first word. `file`, `start` (second in it), `fit` `fill` | `whole` (framed), `wide`. Usual `how`: insert. Its own sound is not used; shorter than the words = its last picture stands (the log says so).
`{"thing":"clip","how":"over","from":"I don't know you tell","to":"calculation","file":"research/kinds by skill/data story/kit/example/out/film.mp4","start":6,"wide":0.5,"where":"right"}`

**map**: `places` {name: [LONGITUDE, latitude]}, `when` {name: word}, `route` [names], `land` [countries to colour, "GB"], `wide km`, `title`; or `film`: a whole film.json of the map story (seconds from this row's first word). Usual `how`: insert. Drawn once (about 5 s), then kept. Coasts are coarse under about 300 km.
`{"thing":"map","from":"I do feel very far","to":"experience","places":{"Inverness":[-4.22,57.48],"the bothy":[-5.35,57.75]},"when":{"the bothy":"far"},"route":["Inverness","the bothy"],"land":["GB"]}`

**screen**: a pointer on a screen recording. `steps`: `to` [x,y] 0-1 of the recording (it ARRIVES on the word `on`), `click`, `box`. Without `file` the footage itself is the recording; `"how":"insert"` with `file`, `start`, `fit` for another one. The spots are not followed: the recording has to stand still.
`{"thing":"screen","from":"£1.99 for diesel","to":"£2","steps":[{"to":[0.54,0.47],"on":"diesel","click":true},{"to":[0.55,0.62],"on":"diesel#2","click":true,"box":[0.36,0.6,0.72,0.72]}]}`

**words**: the spoken words themselves, large, each on its second; `stress`: [words] stand alone and bigger. At most 14. Not at the same time as captions (`"captions": false` or an insert where they are few).
`{"thing":"words","how":"insert","from":"The winter scurries","to":"better of me","stress":["winter","better"]}`
`{"thing":"words","from":"this is an","to":"adventure Fiona","stress":["adventure"]}`

**What each look makes of it**: raw = torn paper, cardboard, tape, marker (hard on, trembles 7 times a second) | clean = dark glass, exact columns, corner marks | playful = cut-out stickers with a white rim, bouncing | calm = serif on a soft shade, hairlines, long fades.
**Seen to go wrong**: words already burnt into the footage are covered or stand beside ours: look first, then choose `where`. | A point measured in another second than the first word: write `seen`. | A thing on every sentence: at most one at a time, and none where the footage itself shows it.
