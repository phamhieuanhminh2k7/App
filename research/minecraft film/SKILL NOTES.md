# Notes behind the skill `minecraft-film`

Read, not run. "Newer" = measured on the mod repaired at 08:39.

## Contradictions
1. **Least settle.** Brief: 2. Camera (newer): 0 is clean when only the camera moves. Items (newer): 2 for a `tp`. Clock: 3 proven, 2 not. Figure: 4 for a walk (version not stated).
2. **Frozen clock.** Brief and CLAUDE.md: new things do not appear or turn. Clock (newer): blocks and animals appear at once; displays need one step; `tp` and `rotate` work without a step.
3. **Changes and step in one frame.** Figure test: smooth, with `tp` and settle 4. Sets remake: a race, with `transformation`; two frames cure it. Not tested side by side.
4. **Clock running or frozen.** Three remakes ran it, two froze it. Figure and camera report no repeats. Clock's "3 to 5 ticks a picture" is from the old mod.
5. **One tick a picture** (figure) is 1.5 times too fast; clock steps two of three pictures. For a mannequin's stride that was not tried.
6. **Fov.** The online page's distance sums use the asked angle; the camera, clock and sets code uses 1.1 times it.
7. **Shield offset.** Figure and clock: (.5, -.5, .5). Camera: (.5, -.5, .406). Items: (-.449, -.449, -.353) in its own axes, and 0.9 as big.
8. **Buttons in a block.** 84 whole ones or 85 by volume. Wheat was taken at 150 or 770 kg a cubic metre.
9. **CLAUDE.md is behind:** it says 1080 x 1920 and a figure are not tried, and names one `job.json`; jobs now lie in `run\film\jobs`.
10. `preview.py`'s first line shows other arguments than its code takes: out.png, from, to, pictures per shot, columns.

## What an agent must still find out alone
- Whether the current mod file (09:47, later than 08:39) changes any test number. Nobody repeated the tests.
- How games 2 to 5 are started: CLAUDE.md describes only the first. `status()` reads only the first game's file.
- How to fill the lower third of an upright picture. All five failed at it.
- How a clip looks when it moves.
- Whether the small unevenness on water and in the kitchen (sets) can be seen.
- How to time shots on a real voice.
- A kit free of one video: all five carry their own plot, tag and paths.
