# The film file (what `map.mjs` can draw; there is nothing else)
One JSON file is one film. A real globe, one camera, things put on the map, subtitles by itself. 1080 x 1920, 30 a second, silent.
```
{ "style": "paper", "words": "words.json", "places": {"Bir Tawil": [33.7, 21.87]}, "shapes": {"triangle": [[lon,lat], ...]}, "lines": {"route": [[lon,lat], ...]},
  "camera": [ ... ], "things": [ ... ] }
```
Styles: `paper` (warm paper, dark words), `night` (dark blue, glowing), `atlas` (bright school map).
**Points are always [longitude, latitude]**: east and north are plus. `places` are names for points; `shapes` closed outlines; `lines` open ones.

## Seconds
A number (`12.5`) or words of the narration: `"Suez"` (when it begins), `"Suez#2"` (its second time), `"after Suez"` (when it ends), `"Suez-0.3"`, `"around the Cape"`. A word said several times means its FIRST time: `check` tells you, write `#2`. Use words: when the voice changes, the picture follows.

## Places
A point, a name from `places` or `shapes`, a country by name or code (`"Egypt"`, `"EG"`: its middle), `"capital of Egypt"`. In `who`, `but` and `look` also a continent: `"Africa"`, `"Europe"`, `"Asia"`, `"North America"`, `"South America"`, `"Oceania"`. Countries only by today's borders. No lakes, rivers, roads, mountains; cities only as your own dots.

## Camera: a list, first one at 0
`{"at": "Suez-1", "look": "Egypt", "wide": 1500, "tilt": 30, "take": 1.8}`
- `look`: a place, a country, a shape, or a list of them (all are fitted into the picture). `wide`: kilometres across the picture: 8200 the globe as large as the picture is wide and more (best), 10500 the whole globe with air, 4000 a continent, 1200 a big country, 300 a province, 60 the least; left out = fitted. `room`: 1.08 is fitted closely, 1.5 looser.
- `tilt`: 0 from above, 20 to 50 looks towards the north horizon, most 62. `turn`: degrees, keep it under 12. `up`: 0.1 moves the subject a tenth of the picture up.
- `take`: seconds of the move, begins at `at`. A move must end before the next begins. Far jumps fly out and in by themselves. `cut: true` jumps at once. `"follow": "route"` instead of `look`: the camera rides with the tip of the line whose `points` (or `name`) is that; give `wide` (4000 for an ocean). `"flat": true` with `"cut": true`: the flat school map (Mercator) instead of the globe, `wide` 40000 for the whole world; there a country really swells towards the poles, and a `carry` shrinks by itself on its way to the equator. Back to the globe also with `cut`. Between moves it drifts slowly by itself (`drift`: 0 off, 1 normal, 3 strong).

## Things: `{"do": ..., "at": ..., "until": ..., ...}`
`at` when it comes, `until` when it goes (left out: stays to the end), `take` how long its entrance lasts. Colours: red blue yellow green orange purple white black grey sand, or #rrggbb.
| do | fields | what it does |
|---|---|---|
| `paint` | `who` (country, list, or `"all"` with `but`: [...]) or `area` (shape); `color`; `how: "spread"` or `from: place` (grows from a point); `raise`: km high (stands up like a block; about 1/20 of the camera's `wide`; it shows only when the camera is tilted); `sinks`: when it goes flat again; `alpha`; `hatch: true` (stripes: claimed, not held); `land: false` (an `area` is cut off at the coast unless you say so); `becomes: {"area":..., "at":..., "take":...}` (one outline turns into another: a border that moves) | colours land |
| `outline` | `who` or `area`, `color`, `width`, `dash` | a border is traced |
| `line` | `points` (list or name), `color`, `width`, `dash`, `head` (`ship plane truck train car dot`), `curve` (`smooth` through all points, `great` shortest way, `parallel` straight on the map: borders), `arc`: km high, `by`: {"3": "Suez"} = point number 3 (from 0) is reached on that word, `size` of the head | a route or border draws itself |
| `carry` | `who`, `to` (place), `color`, `scale` ([from, to, at, take]: 3.2 = drawn 3.2 times too long), `spin`, `raise`, `arc`: km high in the middle of a throw | a country's true shape and size is lifted and laid somewhere else |
| `measure` | `a`, `b`, `text` (left out: the real km, counted by code) | a ruler between two places |
| `dot` | `place`, `text`, `color`, `pulse: true`, `side` (`right left up down`) | a town |
| `label` | `text`, `place`, `kind`: `country` (big capitals on the land), `sea` (slanted), `small`, `tag` (a coloured sign on a stick; `side: "down"` hangs below), `size`, `color`, `dx`, `dy` (pixels), `high`: km, when it stands on a raised block | words on the map |
| `icon` | `name` (flag person question cross check ship plane truck car train anchor house crown tent star clock box coin), `place`, `size` (100), `color`, `how: "drop"`, `dx`, `dy`, `high`; `to` + `goes`: walks to another place at that time; `jump: true` | a small drawing |
| `dim` | `but` (countries or shapes), `amount` (0.5) | darkens everything else |
| `number` | `to`, `from`, `before`, `after`, `digits`, `text`, `lands`: the word it stops on, `y` (285) or `place` | a counting number on the glass |
| `title` | `text`, `sub`, `y` (285), `size` (96) | big words on the glass |
| `bars` | `rows`: [{"name","value","color","at"}], `unit`, `y` | lengths compared |

`why` may stand anywhere: a note for people. Any other word is an error and is told.
Later things lie over earlier ones of the same sort. Flat paint lies under `dim`; raised paint, carried shapes, lines and words lie over it.

## Where things may be
Subtitles take y 1180 to 1320. Words belong inside x 40 to 1040, y 180 to 1150. The camera's middle is at x 540, y 800.

## Commands (from the app's folder, relative paths)
```
node "research/kinds by skill/map story/tool/map.mjs" where "Egypt"             code, middle, capital, km2
node ".../map.mjs" words script.txt words.json 165                              estimated seconds, only while there is no voice
node ".../map.mjs" check film.json                                              wrong fields, and faults in the picture by numbers
node ".../map.mjs" stills film.json out.jpg 1.5 8 "Suez"                        pictures side by side
node ".../map.mjs" sheet film.json out.jpg [from] [to] [step]                   one picture every second
node ".../map.mjs" render film.json out.mp4                                     the video
python "research/kinds by skill/map story/tool/moves.py" out.mp4                jumps, stutters, standing pictures
```
