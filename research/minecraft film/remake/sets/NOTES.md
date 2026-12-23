# Notes on this remake (sets)

34 shots, 1353 pictures, nothing played by a person. I judged it from sheets and single pictures. Nobody has watched it move.

## Good
- **Sizes are worked out, not guessed** (`SHOTS.md`). A block cut into game buttons really gives 84.
- The change comes on the word: "this big", "this size", "bit", "break".
- One valley with a workshop, kitchen, farm, lake and smithy: each thing stands where it belongs.
- The ending is a joke, not only a size: the axe falls and flattens a house.

## Weak, and why
- **The figure is stiff.** It is six boxes that I turn by numbers. It has no face.
- **The smithy is long**: 14 seconds before one row of houses.
- Much empty grass in the lower third.
- **Boat**: he says "a tiny bit bigger"; my sum gives nearly double. I kept the sum and read his words as a joke.
- The cake sum is a guess: nothing boils off and no air goes in.
- No shot through the figure's eyes.
- The check still names small uneven steps on the water and in the kitchen; I did not find out why.

## What went wrong on the way (so the next one need not)
1. Changes and `tick step 1` in one frame race: pictures repeat or skip. Two frames cure it (`t_lag.py`: 39 of 39 steps even).
2. A new game's player is not a spectator: black or underground pictures. Every job must say `gamemode spectator @a`.
3. Sets built inside hills are full of earth, so black. Clear the ground first.
4. Grey figure on grey stone: choose ground and walls against the figure.
5. A shield is not drawn round its own middle (`t_shield.py`); tools are mirrored.
6. Framing by guess was wrong in half the shots. `preview.py` draws any picture without the game in a moment. **Make this first.**

## The tool could not
Tilt the camera, blur movement, give a figure's skin of our own, throw real shadows.

## With twice the time
Vary the smithy (inside, dusk, from above), add two shots through its eyes, give it bending knees and elbows, and cut faster at the end.
