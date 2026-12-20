# The owner's look, as calls

Taken from the Short "I Solved It. They Voted Me Out." (video 03, the one they accepted). Frame 1080 x 1920; the game lies in
the zone `band` (1080 x 1137). Positions on tracks `picture` and `over_picture` are pixels inside the band; on `over_frame`
pixels of the whole frame. Show any item of that Short for more: open it with `videos`, then `show`.

## Start
```
{"do": "take_over", "from": "example/i_solved_it"}
{"do": "bring_in", "id": "recording", "file": "D:/Claude/Among us (2)/analyzed footage/<day>/<name>.mp4", "type": "footage", "private": true, "analysis": "<the same folder>/<name> - state.md",
 "regions": {"chat_1": [358,10,1346,140], "chat_2": [358,158,1346,288], "chat_3": [358,306,1346,436], "chat_4": [358,454,1346,584], "chat_5": [358,602,1346,732],
  "my_chat_2": [476,158,1462,288], "my_chat_3": [476,306,1462,436], "my_chat_4": [476,454,1462,584], "my_chat_5": [476,602,1462,732], "role_screen": [380,100,1540,900], "defeat_screen": [480,130,1380,990]}}
{"do": "bring_in", "id": "take_01", "file": "<video folder>/voice/line01.wav", "type": "voice", "text": "the exact words of the take"}
```
The regions fit recordings of about 1920 x 1080. The rows of the chat move when it scrolls: check each with `look(at, in: "recording")`.
Vote cards are 502 x 124 in three columns (left edges 200, 720, 1240). Add regions later with `{"do": "set", "items": "recording", "regions": {"vote_pink": [720,343,1222,467]}}`.

## The voice
```
{"do": "add", "to": "voice", "kind": "voice", "id": "line_01", "style": "telling", "resource": "take_01", "start": 0}
{"do": "add", "to": "voice", "kind": "voice", "id": "line_02", "style": "telling", "resource": "take_02", "start": "line_01.end + 0.1"}
```
`said_louder` for a spoken reaction, with `.end + 0.85` before the next line. `disappointed` for the ending.

## Shots (track `picture`, each lasts until the next one starts; the first starts at 0)
The game, with a slow camera move. `view`: [when 0..1, x, y, zoom] in the recording's pixels:
```
{"do": "add", "to": "picture", "kind": "clip", "id": "reactor", "start": "line_01.say(with one single message).start", "resource": "recording", "source": {"from": 882.4, "to": 883.5}, "view": [[0,960,520,1.12],[1,1010,480,1.3]]}
```
Keep the speed between about 0.5 and 1.5 (seconds of footage against seconds of the shot); for a moment that must be read use `"source": {"hold": 531.5}`.

Chat lines cut out alone, one under the other, each on its word:
```
{"do": "add", "to": "picture", "kind": "scene", "id": "maroon_says", "style": "chat", "start": "line_04.say(I saw Yellow).start - 0.1", "parts": [
  {"id": "saw_vent", "kind": "cutout", "style": "bubble", "resource": "recording", "source": {"hold": 70.0}, "crop": "chat_2"}]}
```
A part of the screen as a card, with one row boxed:
```
{"do": "add", "to": "picture", "kind": "scene", "id": "three_impostors", "style": "on_blur", "start": "line_03.say(Fourteen players).start", "parts": [
  {"id": "three_card", "kind": "cutout", "style": "screen", "resource": "recording", "source": {"from": 33.4, "to": 34.4}, "crop": "role_screen"},
  {"id": "three_box", "kind": "box", "style": "row_box", "start": "line_03.say(Three Impostors).start", "on": "three_card", "around": [470,392,1400,452]}]}
```
`banner` instead of `screen` for the wide meeting banners; `card` with `"width": 860` for a vote card.

### Ready-made pieces: chat line, vote card, vote result, banner (use these; never build them from a crop by hand)
Give the recording, its second and the words; code finds the thing on screen (`engine/cutout.py`, Windows text reading) and draws
it big and sharp in the owner's look (white edge, round corners, shadow, pop in). No `crop`, no `style` needed.
```
{"do": "add", "to": "picture", "kind": "scene", "id": "coral_says", "style": "chat", "start": "line_04.say(lime viper).start", "parts": [
  {"id": "coral_line", "kind": "cutout", "piece": "chat_line", "resource": "recording", "source": {"hold": 59.5}, "words": "lime viper", "who": "remember", "colour": "Coral"}]}
{"do": "add", "to": "picture", "kind": "scene", "id": "coral_card", "style": "on_blur", "start": "...", "parts": [
  {"id": "coral_card_c", "kind": "cutout", "piece": "vote_card", "resource": "recording", "source": {"hold": 95.5}, "words": "remember"}]}
{"do": "add", "to": "picture", "kind": "scene", "id": "the_votes", "style": "on_blur", "start": "...", "parts": [
  {"id": "the_votes_c", "kind": "cutout", "piece": "vote_grid", "resource": "recording", "source": {"hold": 95.5}, "counts": {"remember": 5, "impostor": 4, "Skipped": 1}}]}
{"do": "add", "to": "picture", "kind": "scene", "id": "body_banner", "style": "on_blur", "start": "...", "parts": [
  {"id": "body_banner_c", "kind": "cutout", "piece": "banner_line", "resource": "recording", "source": {"hold": 43}}]}
```
- `chat_line`: the background of the chat for what one person said: avatar, name and words alone, on the game's own strip. `words`:
  the message as the state file has it; `who` (the name) and `colour` tell apart the same words said twice. A message still being
  typed in the box does not count. A long message wraps into 2-3 lines (its own words moved, never re-typed). Several in one
  `chat` scene stand one under the other.
- `vote_card`: one player's card; `words` = the name written on the card.
- `vote_grid`: the result made readable: the cards that got votes, most first, each with "5 votes" big beside it, and the skips.
  `counts` = the votes per name on the cards (the state file's VOTE line) and "Skipped". Use it at a second the results show.
- `banner_line`: "Dead body reported" / "Emergency meeting": code holds the first second the banner stands still.
- `source.hold` is a second near the moment (the state file's second is fine): code moves to the nearest second it reads (up to
  3 s before, 4 s after). Not found: the middle of the screen is shown and the preview shows it; give the words as the screen has them.

## Things on a shot (`to` = the shot's id)
A sticker with its number (the number is stuck to it):
```
{"do": "add", "to": "yellow_dead", "kind": "image", "id": "watch", "style": "sticker", "start": "line_01.say(dead for almost).start - 0.08", "resource": "pic_watch", "height": 210, "place": {"x": 430, "y": 330}}
{"do": "add", "to": "yellow_dead", "kind": "text", "id": "nine_min", "style": "heading", "text": "9 min", "size": 105, "align": "left", "start": "watch.start + 0.06", "place": {"on": "watch", "dx": 130, "dy": 4}}
```
A name tag on a player: `"style": "name_tag", "place": {"on_footage": [1500, 300], "dy": -60}` (the player's spot in the recording's pixels; it follows the camera).
More stickers: `resources\influencer\pictures\` (56 of the game's own pictures).

## Animating a thing
Any image, text, cutout or small clip. `enter` and `exit` are ready-made (pop, fade; shrink, fade to go). Everything else is `changes`: from `at`, go to new values in `over` seconds; `ease`: straight, smooth, pop (shoots past and settles), in, out, back (winds up first), bounce (lands and bounces), elastic (springs).
```
{"do": "set", "items": "watch", "enter": null, "changes": [{"at": "watch.start", "set": {"x": -200}}, {"at": "watch.start", "over": 0.3, "ease": "pop", "set": {"x": 430}}]}
```
- **Slides in**: as above: first at once (`over` left out) to a place outside (band: x 0-1080, y 0-1137), then to its place. Slides out: a last change that ends when it ends.
- **Hops**: y up 60 in 0.1 (smooth), y back in 0.12. **Beats** on a word: scale 1.25 in 0.08 at `line_04.say(word).start`, scale 1 in 0.2.
- **Shakes**: rotation 12, -12, 8, 0, each `over` 0.05. **Spins in**: rotation 360 at once, then 0 over 0.35 with scale 0 -> 1 beside it.
- **Drops**: y -250 at once, then to its place over 0.25 with `pop`. **One after the other**: the same changes, each 0.08 s later.
- A thing stuck to another (`place.on`) goes along: animate only the host. Such a thing has dx, dy and no x, y of its own.
- A walk of a crewmate is straight at one speed (no ease). The owner finds drawn lines, crosses, bars and yellow or red words cheap.
- The whole shot: `effects` (shake, flash, dim, edges, grey, drained, rewind), each with `start` and `length`; the camera is `view`.
- A new animated sticker: an animated GIF or WebP, `bring_in` with type `animation`, then `add` kind `image`.

## Between shots, speed, words, looks
One recipe each. Numbers that work, and the usual mistake.
- **A transition** is the later shot's `enter`; it lies half before, half after the cut: `{"do": "set", "items": "<later shot>", "enter": {"how": "whip", "from": "left", "length": 0.25}}`.
  push, slide, whip, wipe take `from` (left, right, up, down); zoom, iris, dissolve do not; mask takes `"shape": "<a picture id>"`. whip 0.2-0.3, push/slide 0.3-0.4, the others 0.4-0.7. Mistake: on a sticker (it takes pop or fade).
- **A speed ramp**: `{"do": "set", "items": "<shot>", "ramp": [[0, 1], [0.45, 0.25], [0.6, 3], [1, 1]]}`: [when 0..1, speed]. The shot still plays its source (choose it with `trim`). No own sound; put a whoosh where it gets fast. Mistake: speed 0 (use `trim` hold).
- **Typed text**: add the text with `"reveal": {"how": "letters", "length": 1.0}`. Word by word with the voice: `{"how": "words", "with": "line_04"}`. Counting up: text `"1,000,000 views"`, `{"how": "count", "length": 1.5}`. Mistake: count with no digits in the text.
- **A glitch on a word**: add to the shot's effects `{"type": "glitch", "start": "line_04.say(word).start", "length": 0.4}`; strength 10-20 (pixels).
- **A look**: `{"type": "grade", "look": "warm"}` (cold, vintage, punchy, noir), or brightness, contrast, saturation (1 = as it is). Dark edges: `{"type": "vignette", "strength": 0.6}`.
- **Motion blur**: `{"type": "motion_blur"}` in the effects of a shot with a fast camera move, or of a sticker or text that moves fast (the only effect they take).
- **A card flip**: `"changes": [{"at": "<card>.start", "set": {"turn": 90}}, {"at": "<card>.start", "over": 0.5, "ease": "out", "set": {"turn": 0}}]`. Its other side: a second card that turns from 90 to 0 when the first reaches 90. Turn 180 shows it mirrored.

## A made-up scene (what the footage does not show)
```
{"do": "add", "to": "picture", "kind": "scene", "id": "two_left", "style": "made_up", "made_up": true, "start": "line_21.say(Five clear).start", "background": {"glow": [20,40,70], "strength": 0.5}, "parts": [
  {"id": "who_gray", "kind": "image", "resource": "crewmate", "recolor": "gray", "height": 250, "place": {"x": 330, "y": 800}, "enter": {"how": "pop", "length": 0.14}},
  {"id": "who_gray_name", "kind": "text", "style": "figure_name", "text": "GRAY", "place": {"on": "who_gray", "dy": -340}}]}
```
A crewmate stands on its x, y (its feet). It walks straight at one speed: `"changes": [{"at": "two_left.start", "over": 1.2, "set": {"x": 800}}]`. Fallen: `crewmate_body`. The shapeshift: `egg`, at its own speed (1.46 s). Show one item of the Short (`a_shapeshifter`) for the whole sequence.

## Over the picture
- The title, during the hook only: track `over_frame`, kind `text`, style `title_card`, place x 540, y 288, `end` just before the rewind.
- A reaction (two at most): track `over_picture`, kind `clip`, style `reaction`, resource `light_shock`, `light_rage`, `light_smirk` or `light_cold`.

## Sounds and music
```
{"do": "add", "to": "sounds", "kind": "sound", "id": "into_two_left", "style": "whoosh_scene", "align": "peak", "start": "two_left.start - 0.09", "resource": "whoosh_long"}
{"do": "add", "to": "sounds", "kind": "sound", "id": "cut_detective", "style": "whoosh_cut", "align": "peak", "start": "detective.start - 0.1", "resource": "whoosh_short"}
{"do": "add", "to": "sounds", "kind": "sound", "id": "alarm", "style": "game_alarm", "align": "peak", "start": "banner.start + 0.2", "resource": "body_reported", "loudness": "voice - 4"}
{"do": "add", "to": "music", "kind": "music", "id": "music_1", "start": 0, "resource": "low_of_solipsism", "source": {"from": 22.24}, "loudness": "voice - 14.3", "fade_in": 0.5, "fade_out": 0.5}
```
No boom, no deep hit, no "ding". The music plays on unchanged through a reaction. If the track is shorter than the video, let it go back at a quiet word (a marker, and a second piece starting 0.25 s earlier).

## The ending
Mark the turn at the game's own banner (`mark`, `feeling_turns`). From there: shots with `"effects": [{"type": "drained"}]`, the music going on with `"source": {"continues": "music_1"}`, `"loudness": "voice - 22"`, `"effects": [{"type": "muffle", "strength": 1400}]`, lines in the style `disappointed`. Then `{"do": "end", "at": "line_44.end + 1.9"}`.
