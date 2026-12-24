# The order: remake the picture of one Half Slab video

You already know the film tool from your test. Now you make a whole video's picture with it, alone, from the
script. Four other helpers make the same video; the owner is sent the best one, and the others are used to learn
why a picture is not good. So do not play safe: make the best picture you can, and say honestly where it is weak.

## The video
"Minecraft Recipes Are Broken" by Half Slab, a YouTube Short of 45.1 seconds, 1.8 million views. Its family is
"real size": things of the game shown at the size they would really have. **Nobody here has seen its picture, and
you must not look for it** (do not search for the video, its thumbnail or descriptions of it): it is the answer
your picture will be held against later.

His words (the script; they are spoken by one voice over quick music that speeds up towards the end):

> Realistic crafting recipes would break Minecraft. One button takes a whole block of oak planks to craft, which is
> way too much. If you actually cut the planks into buttons, you would get over 80 of them, or a button this big. A
> cake is only this large. But in reality, you need 3,000 L of milk, over 50 kilos of wheat, two sugar, and one egg
> to craft it, which would make it around this size. A boat takes five entire wood blocks to craft, which would make
> it just a tiny bit bigger than its original size. I think you can fit slightly more people in it now. Anyways, now
> for some tools. You need six wood blocks and an iron ingot for a shield, and three stone blocks and two sticks for
> a stone axe. I think you can see where this is going. Combine these two and you get the largest set of tools ever.

## The seconds
`research/minecraft film/remake/timing.json` gives every word a start and an end, and every beat its first and
last frame (run `python "research/minecraft film/remake/timing.py"` to print the beats). There is no sound file on
this PC, so these seconds are estimated; everybody uses the same ones. The video is **1353 frames at 30 a second,
720 x 1280**.

## What the picture of this channel is like (seen in a sister video of his, "Life-Sized Minecraft Mobs")
Read `research/half slab test/BREAKDOWN.md`, sections 3, 4 and 5: the sister video shot by shot and its eight
rules. The short of it:
- One **figure** in nearly every shot: grey-white, player-sized, its head a half slab. It is the ruler: every size
  is shown beside it. It does things (stands, looks down, swings, runs, is hurt).
- **Every claim is one comparison you can see**: the thing at its game size, then at the size the recipe would
  really give, both beside the same figure. The size changes **on the word that says it**. "This big" and "this
  size" (four times in this script) are answered by the picture alone.
- **A new shot every one to three seconds, cut on a word.** About 30 shots in 45 seconds. Nothing stands still:
  the camera always moves a little. Shots get shorter towards the end.
- Each thing is shown **in a place where it belongs**, not on an empty flat world.
- After the comparison comes **what it means**, filmed as a joke (here: the people in the boat; the figure with the
  largest shield and axe ever).
- A **measure label** (a number with its unit, sitting on the thing) where a size or a count is said: here the
  80 buttons, the 3,000 litres, the 50 kilos, the sizes.
- The subtitles are NOT yours: they are laid over at the end by the same tool for everybody (one or two words,
  white, a little below the middle, between about y = 720 and y = 830 of 1280). Keep the important thing of every
  shot out of that band, and do not write the spoken words into the world yourself.

## What you have
- Your own test and its findings, and **everybody else's**: read every `FINDINGS.md` under
  `research/minecraft film/tests/` that exists when you start (figure, items, camera, clock, sets), and the three
  pages in `research/minecraft film/online/`. Use the others' helpers (`paths.py`, `stage.py`, `smooth.py`) by
  reading or copying them into your folder; do not change their files.
- The same game, the same line of jobs, the same rules as in `research/minecraft film/BRIEF.md` (your own plot
  and your own tags; nothing that is heard; no git; relative paths).
- Your plot for this work: the same x as in your test, but **z = 500** as its middle (so your test set is not in
  the way). Tags start with `rm_` and your name.

## How to work
1. Plan first, in `research/minecraft film/remake/<your name>/SHOTS.md`: a table of shots (frames from-to, the
   words, what is seen, where the camera is and how it moves, the label). Work out the real sizes with numbers and
   write the sum down (what is "a button this big" if one block of planks becomes one button; how big is a cake of
   3,000 litres of milk; and so on). A wrong size is the worst fault this video can have.
2. Build and film shot by shot, each shot its own job, frames numbered as in the whole video
   (`f00081.png` ...) into ONE folder `C:\Users\Quan\mc-film\out\remake <your name>\`.
3. **Look at your own pictures** shot by shot (sheets), and at the finished video as a sheet of one picture every
   second (45 pictures). Film again what is wrong. Plan for at least one whole round of repairs: a first try is
   never the best one. Check the camera moves with numbers too (the camera helper's `smooth.py`, if it exists).
4. Finish: `python "research/minecraft film/remake/timing.py" finish "C:\Users\Quan\mc-film\out\remake <your name>" "research/minecraft film/remake/<your name>/remake.mp4"`
   (it lays the subtitles over; all 1353 frames must exist). Also leave `sheet.png` (one picture every second, with
   the subtitles, taken from the finished mp4 with ffmpeg) in your folder.
5. Leave `NOTES.md` in your folder, at most 400 words: what you think is good, **what is weak and why**, what you
   could not do with the tool, and what you would do with twice the time.

The line of jobs is shared by five helpers and each video is 1353 pictures: do not film the whole video again for
one bad shot, only that shot.

Your last message to me: five lines at most.
