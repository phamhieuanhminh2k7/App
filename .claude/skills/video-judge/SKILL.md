---
name: video-judge
description: How to judge whole videos in the owner's video app - two videos of the same input compared blind, in both orders, by two judges, with faults per moment; how to check the judge itself (the same pair twice, spoiled copies); what it costs; when the agents' verdict can be trusted and when the owner must look. Use when a workflow's video must be compared with the flagship's, when two versions of a stretch are tried out, or when someone asks whether the agents can judge a video.
---

# Judging whole videos (agents first, the owner later)

Never score one video alone (round 1: the judge gave accepted examples 2.6-3.8 of 5; noise bigger than the differences).
Compare TWO videos of the SAME input. Tool: `tools/format_pair.py` (numbers: `NUMBERS.md` beside this file).

## How
1. Both as video FILES (`format_pair.py render <project> <out.mp4>`; heavy: it takes `cache\heavy.lock`). Frames come from the
   file by ffmpeg, so a channel's real videos are judged the same way.
2. `format_pair.py judge a.mp4 b.mp4 --labels flagship,crew --crew crew --input <input.md> --fmt <format>`:
   2 frames a second, 180 px wide, 24 to a sheet, each frame labelled with its second. Every judge sees both orders (X/Y swapped).
   Default judges: Sonnet and Opus. The judge gets the INPUT (what happens, the joke): without it no judge notices a missing beat.
3. Each answer: the beats each video leaves out, faults per second (cut-off text, too small to read, the thing that matters not
   shown, dull holds, clutter), which is better, how sure. Kept in `formats/<fmt>/judge/<id>.json` (shape: `formats/README.md`).
4. "Does it look like the channel": `format_pair.py channel a.mp4 b.mp4 <real channel video>` - the judge sees 2 sheets of the
   real video first, says which is closer and what each still lacks. A score of 0-10 is given but only the choice is trusted.

## When the agents' verdict stands (measured, NUMBERS.md)
- Settled only when EVERY judge says the same in BOTH orders. One judge that flips with the order = no verdict.
- Crew against flagship: flagship wins everywhere -> send back, with the faults of the crew's video to the jobs that own them.
  Tie or crew wins everywhere -> the crew holds. Sonnet alone preferring the flagship is not enough when the difference may be
  a story beat: Sonnet prefers the tighter video and missed a cut-out key beat; Opus caught it. So: Sonnet first (cheap, catches
  every picture fault tested), Opus as the second judge whenever the verdict decides something.
- Haiku is not a judge: it changed its mind with the order in 4 of 7 pairs.
- 1 frame a second is too few (verdicts flipped); 2 is enough for words and framing. Effects and transitions are not judged
  well at 2 (the reader needs 4-8): a fault in a whip or flash is for the owner.

## When the owner must look (the queue: `formats.ask`, `formats/<fmt>/queue.json`)
- The judges split (any judge flips with the order, or two judges disagree).
- A tie between two VARIANTS (a try-out): taste, not quality.
- Sound: no judge can hear. Loudness is measured by code; the rest is the owner's ears.
- The first 3 videos of a new workflow version, whatever the judges say (to keep checking the judges).
- "Like the channel": the channel judge only ranks; what is missing goes to the owner as a question when it needs material
  the app does not have (memes, voices).
Every item says in one plain question what to look at and at which seconds; the answer goes back with `formats.answer`.

## Check the judge itself before trusting it on a new kind of video (about $0.5)
The same pair twice must give the same answer; an identical copy must tie; copies spoiled on purpose must lose:
`format_pair.py spoil in.mp4 out.mp4 crop|caption|beat --at <s> --len <s>`. Put the "beat" spoil on a beat the joke needs
(cutting a dull hold makes the video better, and the judges rightly prefer it).
