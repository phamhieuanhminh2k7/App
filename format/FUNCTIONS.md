# The functions: rule cards

An agent never opens the project file to change it. It calls one of these. The engine checks the call, changes the file,
and answers. 19 functions: 2 to look, 12 to change, 3 for a new video and its media, 2 to go back. **All are built** (2026-12-16).

**How to call them:** a list of calls; each has `do` and the inputs named on its card:
`[{"do": "add", "to": "voice", "kind": "voice", "resource": "take_01"}, {"do": "end", "at": "voice_1.end + 1"}]`.
- In the app: the tool `edit` (server `editor`), and `look` to see moments. The preview follows at once.
- Without the app: `python engine/edit.py <project.json> <calls.json>`. To see it: `python engine/render.py <project.json> --at 3,12.5`
  (those moments side by side in look.jpg), or without `--at` the whole video (video.mp4).

### new(title, ...)
**For:** an empty project with its six tracks, lowest first: `picture`, `over_picture`, `over_frame`, `voice`, `music`, `sounds`.
- **Inputs:** the title; if wanted the size, the zones, which zone the picture uses, what fills the rest, the folders.
- **Refuses:** when there is already a project, unless `over: true` (start again from nothing).

### take_over(from, names)
**For:** the looks and files of another video, already measured: `from: "example/i_solved_it"`. Without `names`: all looks,
pictures, animations, music, sounds and small clips. Voice takes and recordings come only when named.
**Refuses:** a video or name that does not exist. What this video already has is left as it is.

### end(at)
**For:** when the video ends. A time, so it follows the voice: `line_44.end + 1.9`. **Refuses:** an end before something stops.

## Rules for every call

**Words used**
- *Item*: anything on a track, or a part lying on a shot. Each has a fixed name (id), such as `line_17`.
- *Time*: seconds (`12.5`), or one anchor plus or minus seconds: `line_16.end + 0.85`, `line_04.say(four Engineers).start`,
  `marker(feeling_turns)`. If the words come twice in the line: `say(White #2)`.
- *Hangs on*: an item whose time is written from another item. When the other one moves, it moves too.

**Before:** the file is valid. **After:** the file is valid, or nothing was changed at all.

**Several calls can go together.** They all happen or none does. The file is only checked after the last one, so
"remove a line" and "re-tie what hung on it" can be sent as one.

**Every answer has the same five lines, and leaves out the empty ones:**
1. *Done* or *Refused*, and why in one sentence.
2. What changed, old value and new value.
3. What else moved, grouped: "line_18 to line_44 and everything on them: 0.50 s later".
4. Watch out: a shot that now plays slower than half speed, a time that rests on a word the machine did not hear.
5. The video's new length.

**Every function refuses when**
- the item, resource, style, region or marker does not exist (it answers with the closest names);
- the result would break the file: times in a circle, a hole in the picture, two voice lines at once, footage or music
  past its end, a part outside its shot;
- the item is **locked** by a decision of the owner, unless the call carries the owner's new words (`owner_said`).
  The answer quotes the old decision.

---

## Looking

### show(what, when)
**For:** seeing the video, or one corner of it, without reading the whole file.
- **Inputs:** nothing (a list of the shots with their times and words), an item (everything about it, and what hangs on
  it), a resource (for a take: every word with its second), a style, the words `styles`, `resources` or `markers` (the list), or
  `when`: a time or a stretch (`when: 49`, `when: [49, 52]`: everything seen and heard there).
- **Before:** nothing. **After:** nothing changed.
- **Answers:** the short list, with times in seconds and the words being said.
- **Refuses:** a time after the end.
- **From your history:** "The first ding was in 49s, the second one was in 1:21s" is `show(when=49)`.

### find(words, in)
**For:** finding an item, or a moment in the footage.
- **Inputs:** `words`: plain words, a resource, a style or a kind. `in`: left out = the video; or a recording's id (then it
  searches the 1 FPS analysis: what happens, where, who, kind of event). `when`: only this second, or [from, to].
- **Before:** nothing. **After:** nothing changed.
- **Answers:** at most 10 hits (40 with `when`). In the video: id, time, what it is. In a recording: second, sentence, whether it was
  looked at closely.
- **Refuses:** nothing; it says "no hits".
- **From your history:** every item that uses one sound; "somebody shapeshifted into me".

---

## Changing

### add(to, kind, id, ...)
**For:** putting something new in: a sticker, a sound, a shot, a voice line.
- **Inputs:** `to`: a track, or the shot it lies on. `kind`: clip, scene, cutout, image, text, box, fill, voice, music, sound.
  `id`, or the engine makes one. Then what that kind needs: resource, start, source, place, height... (`format/project.schema.json`
  has every property). A voice line in the middle: `after: "line_05", gap: 0.1`.
- **Before:** the resource is in the project and measured.
- **After:** the item exists once. A new shot takes its time from the shot it lands in; the video does not get longer. A
  new voice line does make it longer: what followed the line before it now follows the new line.
- **Answers:** the id, its time, what moved.
- **Refuses:** a kind that does not belong on that track; a part that would outlive its shot; a shot that starts at the
  same moment as another one.
- **From your history:** "a clock with a pop up animation above the yellow crew bar".

### remove(items, then)
**For:** taking something out. One item, or a list from `find`.
- **Inputs:** `items`: ids (or a file nothing uses any more). `then`: what to do with things hanging on it: `stop` (the normal
  case), `close` (they hang on what came before, with the same gap) or `with` (they go too; later voice lines, markers and the end
  are always kept and closed up).
- **Before:** the items exist.
- **After:** they are gone, and nothing hangs on them. A removed shot: the shot before it lasts longer.
- **Answers:** what went, what was re-tied, what moved.
- **Refuses:** with `stop`, when anything hangs on it: it lists those things. With `close`, when pictures hang on *words*
  of a removed line, because the words are gone: they must be removed or tied to other words in the same call.
- **From your history:** "remove the ding sound effect" (all of them, in one call); the red cross; the line from the tag.

### cut(item, at)
**For:** splitting one item in two, so the halves can be treated differently.
- **Inputs:** `item`, `at`: a time inside it. `name` for the second half, if wanted.
- **Before:** `at` is inside the item, at least one frame from both ends.
- **After:** the halves follow each other with no gap, and together look and sound exactly as before. The first keeps the
  id. The second goes on in the footage or music where the first stopped. What hung on the end hangs on the second; what
  hung on a word follows the word. Parts that cross the cut are cut too.
- **Answers:** both ids with their times.
- **Refuses:** inside a spoken word (it answers with the nearest gap); in an animation that must play whole; in the middle of a
  movement, a flash or a way in or out; a ramped shot; a text whose words are still coming in; a scene that lays its pieces out together while they do not all show; a shot with its own
  sound at another speed than its picture.
- **From your history:** the music at the last banner, so that the ending could be muffled.

### trim(item, from, to)
**For:** choosing which seconds of the footage, music or take are used.
- **Inputs:** `item`; `from` and `to`, in the resource's own seconds; or `from` and `speed`; or `hold`: one still frame.
- **Before:** the item plays footage, music, sound or voice.
- **After:** a shot still begins and ends at the same moment of the video, so its **speed** changes. A voice line or a
  sound gets longer or shorter, and what hangs on its end moves.
- **Answers:** the new speed of a shot ("now 0.4 of real speed"), or the new length.
- **Refuses:** seconds the resource does not have; footage on something that must keep its own speed; cutting off words
  that pictures hang on (it lists them).
- **From your history:** "you can stop the scene, zooming the first white"; not one frame of the teleport before a meeting.

### pause(at, length)
**For:** a break in the telling, right here.
- **Inputs:** `at`: a moment of the video (or a word: `line_04.say(vent).end`); `length`: seconds.
- **After:** the voice waits at the nearest gap between two words or two lines. A line is cut there in two if needed; what hung
  on its words still hangs on them; everything later moves.
- **Refuses:** when nobody speaks around that moment.
- **From your history:** "you have to stop for nearly a second after that".

### move(item, to | by | after | above | below)
**For:** earlier, later, a longer pause, another order.
- **Inputs:** `item` and one of: `to` (a time), `by` (seconds; it keeps what it hangs on), `after` another item (with a `gap`),
  `above` or `below` another item (which one is drawn on top).
- **Before:** the item has a start of its own.
- **After:** it starts there, shows as long as before, and everything hanging on it moved with it. A shot: its start is the cut,
  so the shot before it gets shorter or longer. A shot moved with `after` keeps its length; the shots in between close up.
- **Answers:** old and new time, what else moved.
- **Refuses:** a circle; a shot moved past its neighbour without `after`; speaking over another line.
- **Watch out:** it warns when a start that hung on a word becomes a bare number, because it will no longer follow the voice.
- **From your history:** "you have to stop for nearly a second after that" is `move(line_17, to="line_16.end + 0.85")`.

### set(items, name: value ...)
**For:** how something looks or sounds.
- **Inputs:** `items`: one, or a list. One or more properties: volume, loudness, speed, place, width, height, size, text, opacity, view (the
  camera), ramp (speed inside a shot), reveal (words that come in), effects, enter, exit, changes over time, length or end (how long it shows). `x`, `y`, `dx`, `dy` move it
  in the picture. `null` takes a property away. `items: "video"`: title, voice_level, final_loudness, outside. `items`: a file's
  id: its regions (added to those it has), anchor, recolor. `volume=1.4` is "louder by ear, on top of what it was". `loudness=
  "voice - 14"` is "where it should sit against the voice", and the engine works out the rest from the measurement.
  Sound over time: `fade_in` and `fade_out` (seconds), `changes` with `set: {"volume": 0.5}` (the volume moves to it over `over`),
  and on music `duck`: it goes down while anyone speaks and comes back after (`true` = 10 dB, 0.12 s down, 0.35 s up; or
  `{"by": 12, "attack": 0.1, "release": 0.5, "bridge": 0.6}`, a pause between lines shorter than `bridge` stays down).
- **Before:** the property exists for that kind of item.
- **After:** only those properties changed. What the item took from its style stays tied to the style.
- **Answers:** old and new value of each.
- **Refuses:** a property that kind does not have (it lists those it has); start, source and resource (they have their
  own functions); the length of a shot (move the next one); a speed on something that must keep its own; a place outside the picture.
- **From your history:** "put the animation above, not below the footage"; "a little louder"; "no need to lower the music".

### replace(items, with)
**For:** the same job done by another file: another take, picture or song.
- **Inputs:** the item (or a list), the new resource.
- **Before:** the new resource is measured and of the same type.
- **After:** same place in the video, same look, same loudness against the voice. A voice line: every picture hanging on
  its words now follows the new take's words, and what comes after moves by the difference in length.
- **Answers:** the difference in length, what moved.
- **Refuses:** another type (a text to a sticker is `remove` and `add` together); music that is too short; a take that does
  not say the words pictures hang on (it lists the words and the pictures).
- **From your history:** the two shouts for spoken ones; the Influencer pictures for the real ones.

### style(name, property: value ...)
**For:** changing a look everywhere at once, or making a new one.
- **Inputs:** the style, the properties.
- **Before:** the values are allowed for the items that use it.
- **After:** every item with that style follows, except where the item says otherwise itself.
- **Answers:** how many items changed, and which ones did not because they say otherwise.
- **Refuses:** when one of those items would break.
- **From your history:** "The text you made throughout the whole video looks cheap."

### mark(name, at)
**For:** naming a moment that several things depend on.
- **Inputs:** the name, a time. Without a time: remove it.
- **Before:** nothing. **After:** the name can be used as an anchor. If it existed, everything on it moved.
- **Answers:** its second, what moved.
- **Refuses:** removing a marker that things hang on.
- **From your history:** the moment "the feeling turns" at the last banner: picture, colours, music and voice all change there.

---

## Ways between shots, speed, words that come in, looks
All are properties, given with `add` or `set`. Times hang on words like everything else. A wrong value is refused with what is allowed.

### enter on a shot: the way from the shot before
`{"do": "set", "items": "<shot>", "enter": {"how": "push", "from": "left", "length": 0.3}}`
- **how:** `dissolve` (blends), `push` (pushes the old one out), `slide` (comes in over it), `whip` (a fast push with blur), `zoom` (flies through
  the old one into the new), `wipe` (a straight edge crosses), `iris` (a circle opens from the middle), `mask` (a picture's shape opens: `"shape": "<image>"`),
  `dip` (the old one washes to one colour, then the new one comes out of it: `"color": [255, 255, 255]`; black unless said).
- **from:** `left`, `right`, `up`, `down`: the side the new shot comes from (push, slide, whip, wipe; right unless said).
- **zoom** can blur on its way: `"blur": 0.3` (a zoom blur, strongest at the cut). **flash** (the shot starts white) takes a `color` too.
- It lies half before and half after the cut, so the cut stays on its word. Usual lengths: whip 0.2-0.3, push and slide 0.3-0.4, dip 0.3-0.6, the others 0.4-0.7.
- **Refuses:** on a thing that is not a shot (a sticker comes in with pop, fade, slide, or changes); longer than twice the shorter of the two shots; mask
  without a picture; a colour on anything but dip and flash; blur on anything but zoom. On the first shot it is not seen (a warning).

### enter on a sticker, a text or a cut-out: slide
`"enter": {"how": "slide", "from": "left", "length": 0.35}`: it comes in from outside that side of its zone to its place, fast then slowing down
(a banner, a chat strip, a sticker). Things stuck on it come along. Also `pop` and `fade`, as before.

### ramp on footage: slow to fast inside one shot
`{"do": "set", "items": "<shot>", "ramp": [[0, 1], [0.4, 0.25], [0.6, 3], [1, 1]]}`
- [when, speed]: when 0..1 of the shot, as in `view`; speeds against each other. The shot still plays exactly its source (`trim` chooses it), so
  only where it is slow or fast changes. The speed goes smoothly from step to step.
- **The sound:** a ramped shot has no own sound (it would not follow the picture). Lay a sound over it (a whoosh on the fast part).
- **Refuses:** steps that do not begin at 0 or go down; a speed of 0 (use `trim` with `hold`); own_sound; a still frame; footage that keeps its own speed.

### reveal on a text: words that come in by themselves
`"reveal": {"how": "letters", "length": 1.2}` types it; `{"how": "words", "length": 1}` one word after the other; `{"how": "words", "with": "line_04"}`
each word when that voice line says it (words it does not say come with the one before); `{"how": "count", "length": 1.5}` counts the number in the
text up from 0 (`from`: another start; `ease`: out unless said). A `from` above the number counts **down**: `"text": "1", "reveal": {"how": "count",
"from": 6, "length": 2.5, "ease": "straight"}` shows 6, 5, 4, 3, 2 for half a second each, then 1 (straight = even steps). The text keeps its place while it comes in. It starts with the text's own start.

### A text on a plate (a caption bubble, a chat strip)
Already one call: a style with `label_box` (`{"color": [255, 255, 255], "corners": 34, "opacity": 1}`) gives every text of that style a rounded plate that
fits the text by itself (one line or several; the style's `width` and `height` fix its size instead). Such a label never leaves its zone: it is pushed back to 8 points
inside. For a shape or a strip that shall touch the edge, stand half outside or wait outside, say `"over_edge": true` on the text or its style.
- **Refuses:** count without a number in the text; with that is not a voice line; letters or words without length or with.

### effects (more)
On a shot, beside the old ones: `vignette` (dark edges, strength 0 to 1), `glitch` (colours split and slices jump; strength in pixels, 14),
`grade` (`look`: warm, cold, vintage, punchy, noir; or `brightness`, `contrast`, `saturation` with 1 = as it is, `color` a tint with `strength`
0 to 1), `motion_blur` (the camera's own movement smears the footage; strength 1 = one frame). On a sticker or a text only `motion_blur`: it smears
along its own movement. Each with `start` and `length` or `end`, or the whole item.
- `punch`: one call for a zoom punch. At `start` (the cut, unless said) the whole picture jumps to `strength` (1.25 unless said; 1.6 = hard) and
  settles back within `length` (0.2 s unless said). `"flash": 0.8` adds a flash that is gone at half way (`color` its colour, white unless said).
  `{"type": "punch", "start": "line_04.say(dead).start", "strength": 1.6, "flash": 0.8}`. A cut never lands inside a punch.
- `zoom_blur`: the picture smeared outwards from its middle (strength 0.2 = to 20% larger). Also inside the zoom between shots: `"blur"`.
  On a shot or a picture over the frame; not on a sticker or a text.

### changes (more)
- `turn`: degrees around the upright middle line, like a card turned over (0 flat, 90 from the side, 180 its back, mirrored). Stickers, texts, cut-outs.
- `ease`: straight, smooth, pop, and `in` (starts slow), `out` (ends slow), `back` (backs up a little first), `bounce` (lands and bounces), `elastic`
  (springs past several times).
- **Repeats** (a pulse, a blink, a glow): `"every": 0.6` on a change. From `at`, every 0.6 s it goes to the values in half a round and comes back in the
  other half, taking `over` each way (at most half of every; 0 = it blinks: on half a round, off the other half), until `until` (a time) or the end
  of the item; then it is as before. Pulse: `{"at": "skull.start", "over": 0.3, "ease": "smooth", "every": 0.6, "set": {"scale": 1.2}}`; blink:
  `{"at": "skull.start", "every": 0.4, "until": "skull.start + 2", "set": {"opacity": 0}}`. A cut never lands inside a repeat that goes on.

---

## Media and going back

### bring_in(id, file, type, ...)
**For:** making a file usable.
- **Inputs:** `id`, `file` (a full path), `type`: footage, voice, music, sound, image, animation. Voice: `text`, the exact words.
  A recording: `analysis`, the path of its state file (also later, with only `id` and `analysis`). And `regions`, `recolor`,
  `anchor`, `private`... if wanted.
- **Before:** the file is on this PC. This function never downloads anything.
- **After:** the resource exists and was measured once: length, size, loudness, loudest point, silences, word times,
  moments. The media file itself is untouched.
- **Answers:** the length, the loudness, and for voice the words the machine did **not** hear.
- **Refuses:** a file that cannot be read; a voice take where too many words were not heard.

### undo(steps), redo(steps)
**For:** going back, and forward again. Sent alone. The last 300 changes are kept, also after the app was closed.
- **Inputs:** how many calls (1 if not said). Calls sent together go back together.
- **Before:** there is something to undo. **After:** the file is exactly as it was then.
- **Answers:** what was undone.
- **Refuses:** more steps than there are.
