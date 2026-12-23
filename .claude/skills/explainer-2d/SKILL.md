---
name: explainer-2d
description: How to make a 2D explainer animation by code - a vertical video of 45 to 60 seconds that explains how ONE thing works, with drawn figures, places and cut-open views that act every sentence of a narrator, and subtitles. Use when such a video, or one scene of it, has to be made or repaired.
---

# A 2D explainer animation, made by code

Work from the app's folder with relative paths (accents in the full path break tools). `A` = `research/kinds by skill/animation 2d`.

**Read these two before you write anything:** `A/CARD.md` (every word you can draw with, and the commands) and `A/kit/example/video.js` with its picture `A/kit/example/look.jpg` (a small whole video, written the way that works). You draw ONLY with that kit. For a drawing of your own look at `A/kit/kit.js`; never change the kit.

## 1. The way of working
1. **Script** (`script.txt`, one sentence a line; skip if you were given one). 11 to 14 sentences, 120 to 145 words, 6 to 15 words each. Line 1 = a threat, a riddle or an odd fact about something everybody knows, no greeting. Then a chain of "but" and "so": what should go wrong, why, the trick, the price, the answer. The last line pays off line 1. Each sentence has a VERB that can be seen. Only facts you are sure of; "can", "most", "many" where there are exceptions.
2. **Clock.** With a voice: `times.json` and `voice.wav` are given; never change them. Without: `node "A/kit/film.mjs" times <folder>`.
3. **Plan** (`PLAN.md`), the step that decides everything. One row for each picture: line, words, what is seen, what moves on which word, how large, the mood of the actor. 16 to 25 pictures for 50 seconds: divide a sentence at the word where something new is seen. Then ask of every row:
   - Sound off: does the picture SAY the sentence? A noun beside a word is decoration. Draw the verb: "ice cannot hold air" = a block of ice with arms, and a bubble that slips out of its hug.
   - What is different before the word and after it?
   - Is it another picture than the row before (size, place or colour)? Two rows alike: change one.
   - Who feels it? One main actor with a face goes through the whole video, with one wish and one enemy.
   - The five kinds of picture, mix them: the actor in its place · very close face · inside (dive, cut open, cells, pipes) · two things compared · a joke that is also true.
4. **Colour list** in the plan: 5 or 6 colours, each with ONE meaning everywhere (blue = water, gold = sugar). The same thing always looks the same: draw it with ONE function of your own and use it in every scene.
5. **Build** scene by scene: write 3 or 4 scenes, `look` at each (its start, just before and on each important word, its end), repair, go on. Open the picture every time. Say what you SEE, not what you wanted.
6. **`sheet`**: the whole video, one picture a second. Lay it beside `A/remake/quick/sheet 1.jpg`: are your things as large, your pictures as full and as different? If not, rebuild those scenes. Then **`check`** (BARE and SMALL are never meant): go through EVERY line: repair it, or write in `NOTES.md` why it is meant (a shiver, a thing cut by the edge on purpose). Two rounds at least.
7. **`film`** last (minutes; run it alone, in the background). Afterwards look at some pictures out of the finished mp4.

## 2. What a good picture has
- **Large.** The main thing is 600 to 950 high or fills the width. Not a small thing in the middle of a wide empty place. A small scene? Put `g.cam({ x, y, zoom: 1.4 }, ...)` round it.
- **Full from top to bottom.** The places of the kit fill the part under the subtitles by themselves (earth, table cloth, road, sand). Over a plain `g.fill` put things there yourself, or `level`, `cells`, `ground`.
- **Free of y 1385 to 1515** (the subtitles): no face, no label, no point of the scene.
- **One main movement at a time**, on its word: `land(t, "word")`, `into(t, at("word") - .35, at("word"))` for a thing that falls and hits, then `impact(...)` and `squash(...)`. First cause, then effect: the touch, then the change.
- **Rest** 0.4 to 0.6 seconds after a payoff, before the cut.
- **A reaction:** the face changes with the event, `mood: ["worried", "joy", lin(t, a, a + .2)]`, and the body does something (`do: [cheer(...)]`).
- **The first picture** (second 0) already shows the actor and the trouble. The last shows the actor again, changed.
- **The background belongs to the story**: not a bare wall and a tiled floor behind everything. Fill it with the actor, go closer, or use another place of the card.
- **At most 6 labels** in the video, 1 to 3 words, never the word that is just spoken.

## 3. Recipes that held up
```js
// the actor in its place; the place once, as a function, so every scene shows the same one
function home(g, t, does) { outdoors(g, { hour: 12, season: 1 }, (g, L) => stand(g, 470, 1310, L, g => alive(g, { id: "hero", x: 470, y: 1310, w: 420, h: 520, legs: 90, ...does }, g => g.drop(0, 0, 200)))); }      // instead of the drop: any drawing round 0, 0, w wide and h high
scene(from(2), at("away"), (g, t) => g.cam({ x: 470, y: 1000, zoom: 1.5 }, g => home(g, t, { face: { mood: "worried" } })));       // close; a hard cut on a word
// a window into the small, then the camera goes in: the same function on both sides
scene(from(3), to(3), (g, t) => dive(g, { k: ease(t, at("inside") - .5, at("inside") + .4), x: 540, y: 900, r: 70, ring: pop(t, from(3)), outer: g => home(g, t, {}), inner: g => inside(g, t) }));
// compare: two pictures, the second comes on its word
g.two(ease(t, at("but") - .3, at("but")), g => upper, g => lower, { cut: 690 });
// many of a thing, never in a dull row
for (let i = 0; i < 14; i++) g.at({ x: rnd(i) * W, y: 200 + i * 80 + wave(t, 2, 12, rnd(i + 9)), r: rnd(i + 5) * 40 - 20 }, g => g.drop(0, 0, 50));
```
- **An idea becomes an actor:** the enemy gets a face (a winter cloud, a smug bubble), water drops hold hands as "the thread", ice drinks the cell empty.
- **A thing that comes back** ties the video together: a gravestone that falls beside the hero in the first second and is tipped over at the end; a list ticked off.
- **A process** = the same object in the same place, changed: wet, freezing, torn. Do not jump to a new drawing.
- Cold to warm colours: `warm(a, b, k)`; `tint` turns grey-green on the way. Winter days are bright blue: `gloom(g)` over the place, before the actors.
- Whole videos to look at and copy from: `A/remake/quick/` (judged best) and `A/remake/actor/`: `video.js`, `parts.js`, `sheet 1.jpg`.

## 4. Traps
- `at("leaves")` takes the FIRST "leaves" of the video, in silence. A word of a later line: always `at("8:leaves")`. A comma does not make it another word. In line 8 twice: `at("8:leaves", 2)`.
- Never write bare seconds; hang every move on a word, so another voice can take the place of this one.
- Wrong at zero: a needle of length 0 "touches", a gesture with k below 0. Look just BEFORE each cause.
- Arms cross the face when they begin beside the eyes: lower `armsAt`, a smaller `faceSize`. Look at each new actor once at rest and once in each gesture before you build with it.
- Hands, heads, long things get cut by the edge when the camera is close: look at both ends of the move.
- `keys()` stops at every value; to pass through use `glide()`.
- `stand` is for actors, not for words or for things that fly.
- Inner pictures of a `dive` must be painted from x -570 to 1650, y -150 to 2070, or their edge shows.
- Your own names may be the same as the kit's; inside your file yours win. Do not name a thing `at`, `out`, `line`, `mix`, `t`.
- A blink can fall on the great moment: `blink: false` in the face.
- A ready drawing brings its own meaning: `cells` are green like a leaf until you give `fill` and `core`. Ask of each one: is it true HERE?
- `alive`: y is the ground; the body hangs `legs` above it.
- The check finds faults, never beauty: "nothing found" is not "good".

## 5. What four videos of the same script all got wrong (judged side by side)
- Three or four pictures in a row of the same inside (blue pipes for 9 seconds). Go out to the actor between them.
- Drops and faces passing under the subtitles.
- The end too crowded: sun, thaw and new leaves in 0.8 seconds. Start the last change on the word before.
- Labels shorter than they can be read (at least 0.5 s + 0.2 s a word).
- A page turn or ring laid over the payoff.

## 6. Voice
Only when the order says so, only through the app's own code: `python "A/remake/voice.py" <folder>` (once for an order; it writes `voice.wav` and `times.json`). Nothing else that is heard is made, ever.

## 7. Not proven
Who can do it: two fresh Sonnets each made a good video at the first try with this file (`A/from skill/popcorn 2`, 6 minutes; `fridge 1`). A fresh Haiku made a poor one, and after two tests (SMALL, BARE) were added a second Haiku a usable, plainer one (`A/from skill/popcorn haiku`: only 13 pictures, one of them wrong: green leaf cells inside a corn kernel).
Nobody has watched these videos move or judged the voice by ear. Another look without the ink line is possible (`A/remake/poster/`), but nearly everything had to be drawn anew. Figures seen from behind, running, handing things over: not tried.
