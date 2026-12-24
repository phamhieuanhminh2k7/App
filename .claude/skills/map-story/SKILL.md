---
name: map-story
description: How to make a map story by code - a vertical video of 45 to 60 seconds that tells ONE story of places (a route, a border that moved, a comparison of sizes) on a drawn globe with a moving camera, labels, subtitles and a narrator's voice. Use when such a video, or one shot of a map, has to be made or repaired.
---
# Map story by code

One JSON file is the film; `map.mjs` draws it. `MS` = `research/kinds by skill/map story`. **Read `MS/tool/CARD.md` first: it holds every word the film file may use.** Nothing else can be drawn.

## 1. Paths, before anything
- Work from the app's folder, with RELATIVE paths, in the Bash tool only. The full path has accents stored in an unusual way: a file written with the Write tool or a full path lands in a wrong twin folder. Write files with a heredoc or Python inside Bash.
- To look at a picture: `cp` it to `C:\Users\Quan\kinds-work\map\look\<your name>\` and Read it there.
- Map shapes: today's countries from Natural Earth (public domain; `MS/tool/data/SOURCE.md`), about 38,000 points after thinning, and about 100 claimed areas by name ("Bir Tawil", "Halayib Triangle"). Good from the whole globe down to a picture 150 km wide when nothing depends on the coast's detail. No lakes, rivers, old borders: old borders are your own points.

## 2. The way of working
1. **Facts first.** Every number, date and place has a source. Claims like "the only", "the first", "the largest" are checked for the exception.
2. **Script**, 140 to 160 words (45 to 50 s at 190 a minute). Sentence 1 is odd or a promise, sentence 2 breaks it. One story, one question, answered at the end. Name a place only if the map will show it. Short sentences; each is one thing to SEE.
3. **Word seconds**: `map.mjs words script.txt words.json 190`, or the real voice (`MS/tool/voice.py`, once per script, only when the order says so).
4. **Plan** as a table: words | what is SEEN | camera | things. For every sentence ask: would it be understood with the subtitles off? If only a label says it, plan again.
5. **`film.json`**: cues are words, never bare seconds.
6. **`check`** until nothing is WRONG and each named fault is repaired or wanted. Read "SAID MORE THAN ONCE": a word means its first time.
7. **`sheet`** (one picture a second), look, repair; **`stills`** of the hard moments. Two rounds at least.
8. **`python "MS/tool/make.py" film.json out.mp4 [voice.wav]`** refuses a broken picture, renders, reads the file back, lays a sheet from the finished video. 2 to 10 minutes: run it in the background and WAIT. **There is a video only when it printed `DONE`.** Then open that sheet, and only then write your report.

## 3. The picture's rules (each was broken by a film that got worse for it)
- **First second**: the odd place is already marked, or something large moves.
- **The subject is large**: a third of the width at least when it is first named. A country fills the width: leave `wide` out and it is fitted.
- **Something new every 2 to 3 seconds**, on its word. The long sentence with a "because" is where films go dead: give it its own picture (people, tents, ships, a counter).
- **Fill the height.** The subject lies in the middle; below y 1320 is only map. Put something there that belongs: a neighbour in its colour, the sea, the route's next stretch. With a subject at a country's edge, tilt 25 to 40 and let the far land show above.
- **One colour, one meaning**, all film long. Two sides: two strong colours; the subject a third (yellow on red and blue).
- **The land itself acts**: it changes colour, rises, moves, is laid over another. That says more than any label.
- **The globe is large**: `wide` about 8200, 9800 when two far places must both be seen. Above 10500 it is a small ball over an empty floor.
- **Whatever is on the glass leaves with its sentence**: every `title` and `number` has an `until`.
- **A sign never has the colour of the land under it** (red on red is unreadable). Say once what each colour means, by a label on it.
- **`dim`** at most 0.35 and only for one thought; a whole film under it is grey mud.
- **Labels** 1 to 3 words, never the narrator's sentence. At most 4 at once. Gone when the next thought comes.
- **Camera**: far, near, far. Come close to show, go out so that he knows where he is. A move takes 1.2 to 2.2 s and ends 0.2 s before the word it is for. Never two moves without a rest of a second. Tilt only near.
- **Last picture leads back to the first.**
- One joke per place at most, made of the map's things.

## 4. Recipes (all rendered and looked at)
**The world is claimed, country by country, one spot stays**
```
{"do":"paint","who":["FR","DZ","ZA","KZ"],"color":"green","at":0.1,"until":"Not"}, {"do":"paint","who":["IN","ET","NG","SE"],"color":"orange","at":"every","until":"Not"}
{"do":"dot","place":"piece","pulse":true,"color":"yellow","at":0}
```
Or `"who":"all","but":["EG"]`.
**Dive from the globe**
```
"camera":[{"at":0,"look":[33.6,21.9],"wide":8200},{"at":"right-0.4","look":"piece","wide":320,"take":2.6,"tilt":25}]
```
**A border is drawn, then jumps**: the line on its word, then the land.
```
{"do":"line","points":[[25,22],[36.9,22]],"curve":"parallel","color":"white","width":14,"at":"one straight","by":{"1":"desert"},"head":"dot"}
{"do":"paint","area":"old outline","color":"red","at":"1939","becomes":{"area":"new outline","at":"1945","take":2}}
```
**Whose map is it**: the same land painted twice; the second `at` is the first `until`.
**How many times bigger**: `carry` the small one onto the large one, one copy every 0.12 s, each `to` its own free place (work the places out with a grid in Python, at most five minutes; a little overlap is fine). When the narrator counts aloud, each copy comes on its number, and a `number` counts along.
**True size against the school map**: the flat map is real Mercator; a carried country shrinks by itself on its way to the equator.
```
"camera":[{"at":0,"look":[10,25],"wide":40000,"flat":true},{"at":"Now","look":[10,20],"wide":13000,"flat":true,"take":2.4},{"at":"Really","cut":true,"look":"Africa"}]
{"do":"carry","who":"Greenland","to":[20,3],"color":"blue","at":"carry","take":2}
```
**A route that arrives on its words**
```
{"do":"line","points":"way","head":"ship","color":"red","at":"Shanghai","by":{"3":"Singapore","9":"Suez","17":"Rotterdam"}}
```
`by` counts points from 0. A ship needs a point at every cape and strait: `check` names the country it runs over. Two routes: both stay, two colours, then `bars` or two `number`s.
**A flight, or any long way: the camera rides with it**, then goes out and shows all of it from above its middle.
```
{"do":"line","name":"short way","points":[[104,1.4],[-73.8,40.6]],"curve":"great","head":"plane","color":"red","at":"rises","by":{"1":"Canada"}}
"camera":[{"at":"rises-1.5","follow":"short way","wide":5000,"take":1.4},{"at":"after Canada","look":[60,88],"wide":8800,"take":1.8}]
```
Two far places never fit from the middle between them seen from the side: look from above the way's middle. No `arc` for long ways: it flies out of the picture.
**A number stops on its word**: `{"do":"number","to":2060,"after":" km²","at":"Two thousand","lands":"kilometres"}`
**Hot potato**: `carry` the piece over the border with `"arc":60`, on "Sudan's"; a second `carry` with `from` brings it back.
**A country stands up**: `"raise"` = a twentieth of `wide`, tilt 30 or more, `sinks` when its turn is over. A line or label on it needs the same `high`.

## 5. Traps
- **Bare seconds**: three of three films had 28 to 560 of them. The real voice came 8 seconds shorter: things began after the end. If you inherit such a film: `MS/tool/retime.py`.
- `"In"`, `"it"`, `"and"`, a country's name: said several times. Use two words, or `#2`.
- A camera move that has not ended when the next begins is an error.
- `until` + 0.3 s of fading: a thing carries over into the next picture; set `"fade":0.05` before a cut.
- An `area` is cut off at the coast. Draw its sea side well out into the water. In the middle of land its border must lie on the country's: neighbours may shine through.
- Old outlines from memory are tens of km wrong: keep `wide` over 900 for them, and compare the area with a published one.
- Tags stand 80 pixels over their place; they are pushed sideways at the edge.
- Two `carry` of the same shape one after the other: the second needs `from` = where the first ended, or it jumps.
- An icon needs its own ground: a tent in the sea, a ship on land are read as mistakes.
- Never say a number the drawn map contradicts: `check` prints the km of lines, `where` the km2; when they differ from the source by more than a tenth, find out why.
- A ship or plane covers the name of the town it leaves: `"side": "down"` or `"up"` on that dot.
- The flat map may be centred on the Pacific; a line over the 180th degree uses longitudes past it (New York 286.2).
- Icons near y 1150 run into the subtitles.
- Paint covers earlier paint. What must stay visible comes later in the list.
- Red against green looks the same to some people.
- `check` does not see: ugly, boring, wrong history, a thing hidden under paint. You must look.

## 6. Not proven
Nobody has watched a film move: movement is judged by numbers. The kind's model video was never seen here. Borders of the past are only as good as the points given. No photographs, no faces, no real terrain. The voice was judged by its transcript only.

## 7. Examples to copy from
`MS/remake/argument/film voice.json` (best; a quarrel over a piece of land), `MS/remake/one move/film voice.json` (globe to 95 km and back), `MS/tests/facts/facts.json` (routes, an old outline, areas, with sources).
