# Report 11: the videos of 31 December 2026 and 1 January 2027

His order: a finance short, a war short, and a 12-minute video replicated in Minecraft. On 1 January the war short again, as a second video.

## The videos (all in his workspace)
| Video | Project | Length | Credits | He said |
|---|---|---|---|---|
| Why can't we just print money for everyone? | Finance shorts | 1:01 | 35,096 | "Leave as it is" |
| Bayonet, Little Round Top 1863 | War shorts | 0:52 | 46,574 | "Leave the war short as it is" |
| War short 2, the speech and the fight (Agincourt 1415) | War shorts | 1:27 | 56,457 | not judged |
| How to Make Crazy Video Editing, in Minecraft | Minecraft remakes | 12:48 | about 296,000 for the film | not judged |

The credits of the first three hold the agents' own updates of their skills. Those of the long video did not when this was written: the updates began after the film was finished. The state at each moment stands on the video's page.

## The long video
- **Time:** ordered on 31 December, finished on 1 January at 13:07. The makers' own time: watcher 24 minutes, measurer 113, builder 182, speaking woman 138, scenes 297, What stays 211. Joining took 5 minutes.
- **Why it took so long** stands in report 12, "What the reading showed". My first times for it were far too early.
- **Checked by me on the finished file:** 153 stills beside the original, 48 larger ones at the places the review doubted, and every one of the 18,434 pictures measured against the original's. All cuts are where they were. No black or standing picture inside the film. The sound is the original's, without any shift, -14.2 LUFS as in the original. Astra was not used as a reviewer.
- **The workflow review** had 14 points. It reads only the logs. The places I looked at were in order.
- **Nobody has seen it in motion.**

**Known faults**
1. The last two pictures (0.08 seconds) are black: the joined film is rounded up to 24 pictures a second, the original has 23.976. One picture in 42 seconds is doubled by this, which is not to be seen. The parts sent to him end before the black.
2. At 73 seconds the two in the office jump once in their turn.
3. Tiny thumbnails in two picture walls (422 and 513 to 516 seconds) still show the original's small faces, blurred by their size. Smaller leftovers of single pictures stand in the log of What stays.
4. The original's film grain was ordered and not made.
5. The pictures on the walls (calendar, paintings, board) are shrunken cut-outs of the original's own stills.
6. 229 seconds: the hand does not hold the key, the key flies ahead of the fingers. 230 seconds: her legs are half sunk in the heap of keys.

**Rights:** video, voice and text belong to somebody else. As it is, it is a test and not for publishing without that person's yes.

## War short 2: known faults
"HOLD!" at 61.8 has no man who is seen shouting it. A wood crash is heard at 62.5 and 69.2 where nothing breaks. The enemies over the king are suddenly gone at 71.1. Several sounds have unknown licences.

## Repaired in the app
- A sound is given to Astra as a film, because its tool opens films only (5e1b8a90).
- A recording under everything keeps its picture rate and its own loudness when it is the only sound (fc54075a).
- An Allocator who says only in words that the given film lies under everything is asked for the exact lines. Without them the long video would have had neither picture nor sound (8aa6f5e8). **This one waits in the branch `ready` and comes in the next time the app is opened.**

## Not repaired
1. The joined film is rounded to 24 pictures a second (fault 1 above).
2. `test_workspace.py` still fails now and then for its timing, as in report 8.
3. Two projects cannot see each other's workshop: both animators solved the same light problem on one evening (report 12).
