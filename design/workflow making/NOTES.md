# The page that makes a workflow from reference videos: two layouts (24 December 2026)

Open `index.html`, or `layout1.html` / `layout2.html` and click through. Every step has an address (`#1` to `#8`, `#5r` a resource,
`#5p` pinned, `#7r` the run; `#a2` to `#a8` for an admired video); the arrow keys go step by step. Pictures: `layout 1.png`,
`layout 2.png`, all steps in `shots/` (`python shots.py`, then `python sheet.py`). All data is made up, the minutes and credits too.

## The idea
- **Layout 1, the bench.** Materials at the left. While the agents learn, that box takes the whole width and opens ONE reference like a
  timeline taken apart (six layers under each other); then it folds back and the drawing comes. A click opens a wide box at the bottom.
- **Layout 2, the canvas.** The drawing keeps the page. References are a strip of frames above it; while learning the strip becomes a
  table, videos side by side, one row a layer, and at the right what is the same. A click opens a card beside the thing; it can be moved
  or pinned to the right. The finished video joins the strip beside the references.
- **In both:** "Closest workflows" shows which existing workflow covers which layer and what none covers, so the choice can be seen. Each
  agent says where it came from; a click on a name in the "Built from" line lights its agents. A learnt rule names the second it was
  seen and in how many videos. For an admired video a guess is dashed blue, with other answers to click.

## What is weak
- Layout 1: with the box open the drawing gets little height; at 1280 x 720 it shows only a part, around the clicked thing. It is the
  wordiest (step 5: about 550 words, layout 2 about 340).
- Layout 2: the card covers the agents after the clicked one until it is moved or pinned; skill, rules and examples are behind tabs.
  At step 2 the lower half is empty. With more than about six references the strip needs scrolling, which is not drawn.
- Both: the drawing is laid out by hand for nine agents at most; a bigger workflow must be panned. Typing any sentence at step 5 shows the
  same prepared change. Import, Export and "Open the video" lead nowhere; "+ Agent" and "+ Resource" only add an empty box.
- Not decided: whether learning should start by itself. Now he presses "Make the workflow" once, because several files may still be coming.

## What the real page needs and the engine does not have
1. A run that belongs to a project and not to a video: Watcher, Comparer, Builder, with states and events as in a video's run.
2. Taking a reference apart into layers with seconds, sent piece by piece. The form and a first tool are in
   `research/directions/from a reference/`, not in the engine. A link needs a way to fetch the video; YouTube refuses this PC.
3. Comparing several references: what is the same, in how many, what varies.
4. A catalogue of existing workflows and agents by layer, and building a new skill from pieces of several.
5. In a skill: where an agent came from, the evidence of a rule (video, second), and a guess with its other answers.
6. A change from the chat as one set of operations, with before and after and one "Take back".
7. A resource's example before any video ran (read from the reference).
8. A clock from the references to the first video, with the time spent waiting for the user counted apart.
