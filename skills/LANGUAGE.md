# The template language of a skill (pieces, frame, beat kinds)

The video already exists and is empty when the calls are sent: the runner made it in the skill's `video.shape` (`short` = 1080x1920 with the
zone `band` [0, 388, 1080, 1137] in the middle; `upright`; `wide`). So never `new`, and never `take_over` from another project (a skill must work
when the examples are gone): bring every file in with `bring_in` from `input` (the files the owner gives for a new video), and write every style.

A piece is a list of the app's edit calls (exactly what the tool `edit` takes). Code expands every beat of an edit list into calls:
- A string `"=expr"` becomes the VALUE of `expr` (a number, a list, an object, true/false). `"text ${expr} text"` puts the value inside a text.
  Example: `"start": "=t"`, `"id": "${i}_card"`, `"start": "${i}.start + 0.35"` (an anchor string of the app), `"scale": "=1.6 if big else 1.25"`.
- In any list (the calls of a piece, the `parts` of a scene, `changes`, `effects`...), an element `{"if": "expr", ...}` is kept only when expr is true,
  and `{"each": "expr", ...}` repeats the element for every element of the list expr; inside it `item` is that element, `n` its place from 0, `items` the list.
  Both may be on one element (`if` is then tested per item). The keys `if` and `each` are removed from the result.
- `"stage": number` on a top-level call orders the calls of the whole video: 0 setup (styles, bring_in, set video), 1 shots (default for pieces), 2 things over
  the shots, 3 sounds and the end (default for frame.end). Inside a stage the calls keep the order of the beats. Sounds anchored on items (`"b03.start"`) need stage 3.
- `"let": {"name": "expr", ...}` on a beat kind or a piece computes names first (in order; later ones may use earlier ones).
- A beat kind's `"pieces"` list: `"card"` or `{"piece": "flash", "with": {"at": "=t + 0.25"}, "if": "big"}` (`with` adds names for that piece only).

Expressions are Python-like: numbers, strings, lists `[...]`, objects `{...}`, `+ - * / // %`, comparisons, `and or not`, `a if c else b`,
`x[0]`, `obj.key` (a missing key is null), `[f(x) for x in L if c]`. Functions: round min max abs int float str len sum sorted range list any all bool
num(x, default) name(path)=the file name in lower case without extension (`react_shock`) wrap(text, n)=lines of at most n letters half(text, 12)=two lines
near the middle when longer fit(text, base, width=900)=a font size so the longest line fits upper lower strip replace(s,a,b) split(s, sep) join(list, sep)
words(s) lines(s) startswith endswith contains(s, x) count(list, x) get(obj, key, default) match(regex, s) isnum(x). Nothing else exists.

Names while a beat is expanded: its slots (the beat's values, or the slot's default), `beat` (the whole beat), `t` (its start in the video, seconds), `d` (its
length), `i` (`b01`, `b02`... an id unique to the beat: build item ids from it), `k` (its place from 0), `first`, `last`, `prev`/`next` (the beats around it or null),
`prev_kind`, `next_kind`, `total` (the video's length), `beats` (how many), `kinds` (the list of kinds), `edl` (the whole edit list: its top-level fields such as a
caption), `input` (the new video's inputs by the skill's `needs` ids: `input.clip` = a full path; a need with `many` = a list of paths; `input.files` = all),
`have` (the names `name(path)` of every input file: test `"react_shock" in have`), `consts` (the skill's constants). The frame's calls have the same names
without the beat's (t = 0 at the start, t = total at the end).

Timing: `"timing": {"length": "dur"}` - the beats follow one another, each lasting its slot `dur` (or the slot's default); or `{"start": "a"}` - each beat starts at
its slot `a` (seconds in the video) and lasts until the next one (the edit list may give `"total"`).

Find rules (code finds what is WRITTEN on screen, by OCR on this PC; no model): on a beat kind,
`"find": {"words": "${who} ${text}", "at": "=hold", "cut": "strip|card|words", "alt": "=text", "clip": "=input.clip", "gives": {"<slot of this beat>": "crop" | "hold" | "text"}, "otherwise": [x0, y0, x1, y1]}`
(for example `"gives": {"box": "crop", "hold": "hold"}` fills the beat's slot `box` with the found box and moves `hold` to the readable second)
- code looks for those words around second `at` of the clip and fills the beat's slots: `crop` = the box `[x0, y0, x1, y1]` in the clip's own pixels (`strip` = the whole
plain strip the line sits in, `card` = the speaker's avatar and the words, `words` = only the words), `hold` = the second the line is whole and not sliding, `text` = the words
read. `otherwise` is used when nothing is found. A cut-out's `crop` is the NAME of a region of its resource, so a piece that cuts a found box first
names it: `{"do": "set", "items": "rec", "regions": {"${i}": "=region"}, "stage": 0}` and then `"crop": "${i}"` (the example beats carry the box itself, `[x0, y0, x1, y1]`,
in the slot the find rule gives; never a region name taken from an example). The writer never writes the slots a find rule gives (except `hold`, its first guess of the second).

Checks: `{"id": "length", "what": "25 to 45 seconds", "rule": "25 <= total <= 45"}` (names: total, beats, kinds, edl) or per beat `{"per": "beat", "kinds": ["card"],
"rule": "0.8 <= d <= 2.6", "what": "a card lasts 0.8-2.6 s"}` (names: the beat's slots, d, t, k, last). A failed check goes back to the writer once.

Bounds (a skill file is data from anywhere): an expression has at most 2000 letters and one `for` per list; powers, repeats and `range`
are bounded (values at most 100 000 long); one video's expansion at most 200 000 steps and 5000 calls. Every expanded call passes the gate:
only `bring_in style mark end add show remove cut trim pause move set replace find` (never `new`, `take_over`, `undo`, `redo`); `bring_in`
only of a file given for this video (its inputs and the material given); no other value may name a file or folder (`C:/...`, `\\server`, `..`).

A skill's `workflow` (README "A workflow of agents") holds NO calls and no expressions: agents, steps, stops and services are data that the
crew engine runs; the edit calls its agents make go through the app's own `edit` tool and its checks, as every crew agent's do. Its values may
not name a file or folder outside the app (the same rule as above); a step's `file` is a path inside the video's own folder.
