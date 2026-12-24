# Places, light, things, and filling the upright picture

See `look.jpg`, `look lamp.jpg`, `layouts/look.jpg`, `things/look.jpg`. **For the kit: append `parts.js` to `kit.js`** (25 s of picture filmed in 80 s). Judged by stills only.

## Works
**`hour`** is the light (12 day, 18.8 warm, 23 night, 33 = 9 next morning). **`season`** is the year (0 spring, 1 summer, 2 autumn, 3 winter, 4 spring). Both may run during a scene.
```js
scene(from(1), to(1), (g, t) => outdoors(g, { hour: keys(t, [at("day"), 18], [at("night"), 23]), season: 2, house: [850, 190] }, (g, L) =>
  stand(g, 470, 1310, L, g => yearTree(g, 470, 1310, 980, { season: 2, face: { mood: "happy" } }))));
```
`stand` gives ANY drawing a long shadow, a lit edge, a dark side. Its x, y = the actor's ground point. No words inside.

| Place | Options | Actor at y |
|---|---|---|
| `outdoors` | season, hour, house [x, h], cut: false (no earth), sun: false | 1310-1330 |
| `underground` | land (ground line 520-760), season, hour | on the line |
| `room` | hour, lamp, wall, rug, curtain | 1340 |
| `kitchen` | hour, fridge, `table: {}` | 1300 on the table |
| `city` | hour, car: x or null | 1340 |
| `underwater` | deep, surface: y | 500-1250 |
| `space` | below: "planet", "moon" | moon 1340 |
| `paper` | title, kind "grid" "dots" "lined", board | 280-1300, x 110-970 |
| `vessel` (blood) | beat | 400-1250 |

`near: false` removes the dark things in front. `root(g, x, y, length, { angle, seed, draw })` before the tree.

**Things:** `thing(g, "cup", x, y, h, { face: { mood }, id })`, x, y = where it stands (`mid: true`: its middle). house (lit, snow), car (roll, lit), phone (show), cup (hot), book (open), lamp (on), window (hour), bulb (on), clock (time), battery (level), magnifier (show), heart (beat), brain, lungs (breath), fridge (open), plant (grow, droop), thermometer (level), bottle (level), germ, globe (turn), pot (hot), cloud, bed. Lungs, window, bed take no face.

**Palettes** `PAL.day`, `.warm`, `.night`: sky, far, mid, near (dark, in front), light (lit edge), shade (shadow), wash (over everything), wall, floor, accent (look here), second, glow (lamps).

**Layouts**
1. One actor: feet 1320, 750-900 high, x 470; a small far thing (200) on the other side.
2. Under the subtitles always the place itself: calm at 1385-1515, details from 1540 (earth, road with car, table cloth, sand, planet, desk).
3. Cause above effect: cause y 330, 270 across; arrows 530-800; effect 560 high on 1330.
4. Above and under ground: `land: 760`, tree 690, roots 700-820.
5. Two states: `panels(g, a, b, { base })`, stacked, actor 590; verdict in the strip at 1540-1880. The usual choice.
6. Side by side (`dir: "across"`): only tall things, at most 500 wide.
7. Table: `tableTop(g, { y: 1190 })`, thing 600-660 high at 1300.
8. Big against small: 1150, cut by the edge, against 380.

## Does not work
- A flat blue veil for night turns warm walls grey; `layer` mixes veil and multiply.
- A lit edge outside the ink line looks like a printing fault.
- `panels` with zoom under 1 (now an error).
- A face on a clock: the hands cross it.

## Not tried
Rain, a camera through a place, a whole video. When the moon takes over from the sun the lit edge changes side at once: seen in stills, not judged in movement.

## Faults of the kit
- `person` stands with bent knees, ugly when large. The leg (.36 h) is longer than hip to foot (.33). Untested repair, in `person`: `hip = [0, -(.385 - .2 * sit - bob) * u]`.
- `tree` fades its crown as a see-through blob: use `yearTree`.
- `film.mjs` sometimes warns "unsettled top-level await"; the output was there.

## Wrong turns
1. **Shadows lay hundreds of points from the feet** (the place added twice). For two rounds I passed the streaks as "a flat shadow"; noticed because one lay on the lamp's side. *Type:* an odd detail explained away. *Prevents:* say where an effect must be, then look there.
2. **Filmed before the pictures were judged**: 5 minutes thrown away. *Type:* the slow last step before the quick check. *Prevents:* film last.
3. **Speed read from one run** (61 s, later 22 and 34 with little changed). *Type:* one measurement on a busy machine. *Prevents:* repeat.
4. **I ran `film` on the folder `kit first`**, which is not mine; it writes a passing file there. Its files kept size and time. *Type:* a "reading" step that writes. *Prevents:* copy first.
5. **Night came after the word "night"**: one smooth run over the sentence. *Type:* right content, wrong moment. *Prevents:* tie each stop to a word.
