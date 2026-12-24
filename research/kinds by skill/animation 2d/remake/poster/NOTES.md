# Notes of `poster` (night blue, amber = life, red = danger, no line)

**Judged by stills and numbers; nobody saw it move.** Word times are estimated.

**Good:** the first picture (hand of ice, moon, amber crown) and the last (same place, sun) belong together. Colour tells the story: amber cells go grey, sugar makes them amber, the heart lights on "not". The tree acts in 10 of 21 scenes.

**Weak:** blue nearly everywhere in the first 25 s. Pipe scenes (12.6 to 22 s) stay in one place for 9 s, and the tree is only in the small round picture. The pine is dark on dark. The coat is there for .3 s. Some browns (cells, suitcase, bud) and plum at dawn go past six colours.

**Can the kit carry another look? Half.** Clock, `land`, `glide`, camera, `drift`, `through`, groups, subtitles, check: yes, untouched. Pictures: no. With `LOOK.line = 0` its places, tree, cells and animals work without a line but keep their own green, brown and orange (`kit in this look/look.jpg`). So `parts.js` draws everything anew.

**What the kit needs** (all in `parts.js`):
1. `LOOK.colors` (night, ground, leaf, bark, water, life, danger) read by every place and actor.
2. `form(g, points, { fill, lit, side })`: an edge of light instead of a line.
3. `run()` (a colour in any direction), `vignette`, `cone`.
4. A face for dark bodies: `face(..., { color, ink })`. The kit's brows vanish on dark wood.
5. The long shadow: the same tree again, `only: colour`, laid flat.

**Faults of the kit**
- `fill: ["#abc"]` (a list of one) stops with "non-finite". In `_paint`: `i / Math.max(1, fill.length - 1)`.
- The check calls a form cut by the edge "HALF OUT", also when it is meant.

**Wrong turns, as types**
1. *Two parts joined with opposite direction cancel each other*: holes in the trunk like a second mouth. One round. Prevents: test the smallest joined form alone.
2. *A thing is turned as a whole though one part must stay*: the roots leaned with the tree, so nothing held it. Seen only in eight pictures close together. Prevents: ask "what stays?" for every move.
3. *The way in was put on the most important spot*: the round window opened over the face.
4. *Numbers spread by chance fall in a heap*: bubbles on one side. Prevents: even steps, then a little chance.
5. *An effect made for thick things breaks thin ones*: the edge of light ate the twigs.

The film is 72 MB: grain is costly to store. Filming took 643 s with four helpers at work.
