# The videos, each from its own file (`python "research/inside the app/user/run.py" row <video>`)

State of 16:08, 25 December. **Consistent** = the same feeling as the earlier videos, measured by code (15 numbers). **Matches** = the final reviewer (Opus) against the written reference. Two different things.

| Video | Length | Calls | Tokens | Dollars | Tokens a minute | Dollars a minute | Animator | All others |
|---|---|---|---|---|---|---|---|---|
| 1. what_your_inventory_really_weighs | 34.5 s | 67 | 1.85 million (1.55 read, 0.30 written) | 6.70 | 3.22 million | 11.65 | 2905 | 3782 |
| 2. the_fastest_thing_is_a_rowing_boat | 34.4 s | 76 | 2.28 million (1.83 read, 0.45 written) | 7.11 | 3.98 million | 12.41 | 3409 | 3696 |
| 3. buckets_are_the_strongest_item | 34.2 s | 27 | 0.96 million (0.70 read, 0.26 written) | 3.02 | 1.69 million | 5.31 | 1660 | 1355 |
| 4. this_guy_digs_faster_than_a_tunnel | 33.7 s | 27 | 0.59 million (0.33 read, 0.25 written) | 2.11 | 1.04 million | 3.76 | 985 | 1108 |

Video 2 up to its third cut: 6.34 dollars, 11.05 a minute. The rest is cuts 4 and 5, which proved the repairs; cut 5 (only the sound) was not reviewed. Tokens are counted from the app's own diary, a talk's repeated numbers only once. 1000 credits = 1 dollar.

## Video 1: what_your_inventory_really_weighs

| Agent | Model | Asked | Credits | Minutes | Versions it gave |
|---|---|---|---|---|---|
| Writer | opus | 2 | 60 | 0.3 | script v2 |
| Voice | haiku | 1 | 20 | 4.3 | voice_order v1, voice v1, seconds v1 |
| Planner | sonnet | 1 | 121 | 1.2 | plan v1 |
| Set builder | sonnet | 4 | 377 | 2.9 | places v4 |
| Builds the places | code | 0 | 0 | 6.0 | place_pics v4 |
| Animator | sonnet | 12 | 2905 | 24.9 | shots v6, anim_log v6 |
| Films the stills | code | 0 | 0 | 29.8 | stills v6 |
| Stills checker | sonnet | 6 | 730 | 4.2 | still_check v6 |
| Films the shots | code | 0 | 0 | 47.9 | film v4 |
| Effects | sonnet | 6 | 704 | 2.6 | effects v4, fx_log v4 |
| Subtitles | haiku | 9 | 453 | 2.3 | subs v3, subs_log v3 |
| Music chooser | haiku | 1 | 25 | 0.1 | music v1 |
| Cut | code | 0 | 0 | 4.2 | video v3, sheet v3, measures v3 |
| Final reviewer | opus | 6 | 1290 | 2.0 | look_orders v3, verdict v3 |
| Strips of the moments | code | 0 | 0 | 0.2 | moments v3 |
| Watchers | haiku | 21 | 11 | 0.4 | seen v3 |
| **All** | | 69 | **6697** | 133.5 of work | |

Notes of the user: 3
- on script: Do not call him Steve: he is our own grey figure with a stone slab for a head. Say "this guy" the first time, then "he".
- on subs: The subtitles change their row from shot to shot and cross the figure's body. That is not calm. Every subtitle on the one fixed row, always.
- on shots: Shot 3, the pocket: stop the towers flying about. From picture 104 there is only ONE small tower, as long as his arm, in his hand; he pushes it down into his hip on "pockets", it is gone, and he pats the place, happy. His hip is large and in the middle of the picture, seen from the side. Change nothing else.
Asked back by an agent: 1
- Animator to Set builder, about places: done: **Which piece:** the things built into the places that have to appear, move or vanish. The card has no call that hides or moves a placed block, so "movable" pie
Sent back by a reviewer: 8
- Stills checker to Animator: 6 faults: A hill hides the figure, the gold cube and most of the lowest jet, and the lower third of the picture is bare  / CODE: the label "44,000 t" is cut by the edge of the picture or outside it (at picture 865 it reads "4,000 t") / The towers do not go into his pocket: they rise at full size out of the top of the frame, one is still there a
- Stills checker to Set builder: 2 faults: The three elephants read as one grey building with square windows, dark shutters and sticks, not as elephants  / The goldyard is so dim that the gold looks olive brown, the sand looks purple grey and the grey figure looks b
- Stills checker to Animator: 3 faults: The towers do not all go into his pocket: the small ones stream in at his body, part of one still hangs at the / The pig hardly seems to walk: the pond and house stay the same size in all four pictures, and no fence posts g / At picture 631 a large dark slab close to the camera covers the upper left corner and part of the grid.
- Stills checker to Set builder: 1 faults: The goldyard is so dim that the gold looks olive brown and the grey figure looks blue, which affects Shots 14 
- Final reviewer to Animator: 3 faults: In pictures 537-574 the three jets overlap into one tall grey shape and the lowest one runs into the gold cube / In pictures 106-118 the towers drift down in front of his head and chest and then vanish, so the opening claim / In pictures 607-620 he hops but the gold cube stays where it was, so he seems to jump under a hanging cube ins
- Final reviewer to Subtitles: 2 faults: In pictures 962-995 the words "a pond,", "standing" and "on a" lie on the lily pad under his feet, hiding the  / From picture 298 the word "elephants," covers the lowest elephant, so only two of the three are seen whole.
- Final reviewer to Animator: 2 faults: One very large jet, cut off by the top edge, already hangs there at picture 533 before "three" is said, and th / In pictures 904-946 the path, posts, flowers and pond stay almost in the same place, so the pig seems to stand
- Final reviewer to Subtitles: 2 faults: In pictures 962-1004 the words "a pond,", "standing", "on a" and "single" lie on or against the lily pad under / From picture 298 the word "elephants," covers the lowest elephant, so only two of the three are seen whole.
Began 07:26 | measured: {'length_s': 34.5, 'shots': 22, 'shot_s': 1.57, 'shot_shortest_s': 1.0, 'shot_longest_s': 2.1, 'camera': 0.057, 'camera_spread': 0.09, 'words_a_minute': 191, 'words_a_subtitle': 1.69, 'subtitle_px': 56, 'subtitle_row': 76, 'subtitle_on_row': 1.0, 'light': 0.459, 'colour_strength': 0.217, 'effects_a_10s': 3.77, 'sounds_a_10s': 1.74, 'figure_in_shots': 0.86, 'loud_db': -22.1, 'peak_db': -3.0}
- Consistent: the first video
- v3 MATCHES THE REFERENCE: partly, 8 out of 10. The growth from one gold block to five walls works as in the reference; the three jets are now equal and land on the count, the jump is clear, and the posts now pass as the pig walks. Missing most is a clear first and last joke: the small tower and the pat on the pocket are hard to see, and the lily pad slips behind the subtitle at the end. He is also too tiny in front o
- The file: `cache/inside the app/user/projects/what_your_inventory_really_weighs/flow/mc/cut/video v3.mp4`

## Video 2: the_fastest_thing_is_a_rowing_boat

| Agent | Model | Asked | Credits | Minutes | Versions it gave |
|---|---|---|---|---|---|
| Writer | opus | 1 | 47 | 0.3 | script v1 |
| Voice | haiku | 1 | 17 | 4.8 | voice_order v1, voice v1, seconds v1 |
| Planner | sonnet | 2 | 201 | 1.6 | plan v1 |
| Set builder | sonnet | 2 | 215 | 2.3 | places v2 |
| Builds the places | code | 0 | 0 | 5.0 | place_pics v2 |
| Animator | sonnet | 14 | 3409 | 33.0 | shots v8, anim_log v8 |
| Films the stills | code | 0 | 0 | 40.1 | stills v8, overview v0 |
| Stills checker | sonnet | 8 | 777 | 4.8 | still_check v8 |
| Films the shots | code | 0 | 0 | 40.9 | film v4 |
| Effects | sonnet | 7 | 714 | 2.3 | effects v5, fx_log v5 |
| Subtitles | haiku | 7 | 316 | 1.9 | subs v2, subs_log v2 |
| Music chooser | haiku | 1 | 22 | 0.2 | music v1 |
| Cut | code | 0 | 0 | 5.5 | video v5, sheet v5, measures v5 |
| Final reviewer | opus | 10 | 1385 | 2.0 | look_orders v5, verdict v4 |
| Strips of the moments | code | 0 | 0 | 0.2 | moments v4 |
| Watchers | haiku | 23 | 10 | 0.4 | seen v4 |
| **All** | | 76 | **7115** | 145.3 of work | |

Notes of the user: 3
- on subs: The subtitles change their row from shot to shot and cross the figure's body. That is not calm. Every subtitle on the one fixed row, always.
- on shots: In five shots the thing we look at is a dot on a phone. On its word, and from then on, it is at least a fifth of the picture's height. Shot 1: the very first picture already shows the boat large, rushing at us. Shot 8: he sprints large and near. Shot 11: the minecart with him is near when it is named. Shot 16: the boat stays large while the camera flies with it. Shot 18: he and the boat fill the middle when he ducks under the gate. Shot 22: the whole ice tower is in the picture. Change nothing else.
- on effects: The spring sound comes at the very end and in the gap after jog and is louder than the voice: leave the one after jog out, and at the end only a short, quiet one. No book-drop sound on the words normal ice.
Asked back by an agent: 2
- Subtitles to Effects, about fx_log: done: Two of Effects' signs lie on the subtitle row (76, letters at y73-79) and would hide words: - The counter 1 to 5 (x44-56, y71-81), pictures 621-639, covers "fiv
- Subtitles to Animator, about anim_log: done: His face lies on the subtitle row (76, letters at y73-79) and the words would cover it: - Shot 21, pictures 920-928 (face y66-79, then y75-79), under "track eat
Sent back by a reviewer: 5
- Stills checker to Animator: 6 faults: The pig's rear fills the frame from 1004 to 1032 with no face or snout, so it reads as pink blocks, while the  / At 989 the pig's snout sticks out of the man's chest, and at 996-1003 the pig stays mostly hidden behind him,  / The boat and the ducking man are tiny, lie behind the subtitle and slide out at the left, so by 804 only an oa
- Stills checker to Animator: 6 faults: The label is cut by the left edge and reads "'3 BLOCKS" at 722, 737 and 752, so the viewer loses the number 73 / At 964-981 the falling man comes apart into loose grey bars that hang above the ice, with his shadow below the / The man still reads as a heap of tilted grey blocks, with the head standing off the body at 62-95.
- Stills checker to Set builder: 1 faults: The sunset valley in shots 10 to 13 looks almost like night, so the railway, cart and runner are hard to make 
- Final reviewer to Animator: 6 faults: Neither the figure nor the boat is visible in the whole shot: we see only a piece of banner, a post, ice and s / The armour is almost the same grey as the figure's body and the helmet cannot be seen arriving, so with the so / The pig pops into the empty back seat from nothing at about picture 996 while the camera stands still, so the 
- Final reviewer to Animator: 3 faults: In pictures 489-515 the 8 m line is a thin white thread that ends behind a redstone torch, and "1 SECOND" touc / In pictures 236-257 the walking line is a thin white stick at the lower left that runs into the subtitle "fift / In the near front view at picture 983 his lower legs stand in front of the bow as if they had gone through the
Began 08:00 | measured: {'length_s': 34.4, 'shots': 24, 'shot_s': 1.48, 'shot_shortest_s': 0.73, 'shot_longest_s': 2.07, 'camera': 0.123, 'camera_spread': 0.583, 'words_a_minute': 186, 'words_a_subtitle': 1.69, 'subtitle_px': 56, 'subtitle_row': 76, 'subtitle_on_row': 1.0, 'light': 0.488, 'colour_strength': 0.212, 'effects_a_10s': 3.78, 'sounds_a_10s': 2.03, 'figure_in_shots': 0.83, 'loud_db': -22.0, 'peak_db': -2.6}
- Consistent: AGAINST THE 1 EARLIER VIDEO OF THIS PROJECT (the same feeling, not better or worse): 87% of the numbers are the same
- v4 MATCHES THE REFERENCE: yes, 8 out of 10. The claim is spoken and shown at once, the cuts are quick, and each comparison has a filmed payoff: the iron suit, Usain Bolt, the ice tower and the pig. Walk, sprint, minecart and boat share the same gold one-second line, so the speeds can be compared without sound. What is missing most is speed in two boat shots: in the opening the boat does not come nearer, and under the
- The file: `cache/inside the app/user/projects/the_fastest_thing_is_a_rowing_boat/flow/mc/cut/video v5.mp4`

## Video 3: buckets_are_the_strongest_item

| Agent | Model | Asked | Credits | Minutes | Versions it gave |
|---|---|---|---|---|---|
| Writer | opus | 1 | 35 | 0.3 | script v1 |
| Voice | haiku | 1 | 15 | 2.4 | voice_order v1, voice v1, seconds v1 |
| Planner | sonnet | 2 | 184 | 1.6 | plan v1 |
| Set builder | sonnet | 2 | 187 | 1.7 | places v2 |
| Builds the places | code | 0 | 0 | 5.1 | place_pics v2 |
| Animator | sonnet | 5 | 1660 | 13.5 | shots v3, anim_log v3 |
| Films the stills | code | 0 | 0 | 42.6 | stills v3 |
| Stills checker | sonnet | 3 | 299 | 1.7 | still_check v3 |
| Films the shots | code | 0 | 0 | 7.9 | film v1 |
| Effects | sonnet | 2 | 288 | 1.1 | effects v1, fx_log v1 |
| Subtitles | haiku | 1 | 66 | 0.4 | subs v1, subs_log v1 |
| Music chooser | haiku | 1 | 14 | 0.1 | music v1 |
| Cut | code | 0 | 0 | 0.7 | video v1, sheet v1, measures v1 |
| Final reviewer | opus | 2 | 274 | 0.4 | look_orders v1, verdict v1 |
| Strips of the moments | code | 0 | 0 | 0.1 | moments v1 |
| Watchers | haiku | 7 | 3 | 0.1 | seen v1 |
| **All** | | 27 | **3024** | 79.5 of work | |

Notes of the user: 0
Asked back by an agent: 0
Sent back by a reviewer: 3
- Stills checker to Animator: 5 faults: The game says "Monsters cannot be summoned in Peaceful difficulty", so there is no cave spider: pictures 801,  / The height label "1 m" lies on top of "1000 LITRES", so it reads like "1 m0 LITRES" in pictures 152 to 181. / No water block ever appears: only a thin blue streak at picture 582, nothing at 597 or later, and the figure i
- Stills checker to Set builder: 3 faults: The hole place is missing: there is no 2 × 2 hole, water or mine, only flat grass with the feet and measure li / There is no lava and no cliff: no pool shows in pictures 299 and 313, and at 326 and 340 it is a flat black sq / The yard is not there: behind the figure is only endless flat grass and sky, with no fence, oak trees, hill, p
- Stills checker to Animator: 6 faults: The bucket comes up still grey and empty on "lava" (pictures 326 and 340), and a raised black slab lies in the / The elephant never turns hot: at pictures 447 and 463 it is still plain grey with only the label and a few fla / The hand and bucket read as a flat grey post carrying a white crown-like grid, not as a bare hand holding a bu
Began 08:00 | measured: {'length_s': 34.2, 'shots': 25, 'shot_s': 1.37, 'shot_shortest_s': 0.67, 'shot_longest_s': 2.0, 'camera': 0.11, 'camera_spread': 0.08, 'words_a_minute': 187, 'words_a_subtitle': 1.88, 'subtitle_px': 56, 'subtitle_row': 76, 'subtitle_on_row': 1.0, 'light': 0.403, 'colour_strength': 0.176, 'effects_a_10s': 3.8, 'sounds_a_10s': 2.05, 'figure_in_shots': 0.84, 'loud_db': -22.7, 'peak_db': -3.4}
- Consistent: AGAINST THE 2 EARLIER VIDEOS OF THIS PROJECT (the same feeling, not better or worse): 100% of the numbers are the same
- v1 MATCHES THE REFERENCE: partly, 7 out of 10. The claim is seen and spoken within two seconds, the figure is the ruler in nearly every shot, and the cars, the elephant and the water tower make the weights clear even without sound. The cutting is as quick as in the reference, and the video stops on the last word. What is missing most is exact labels: "1000°C+" loses its first digit and "1 TONNE" on the milk runs int
- The file: `cache/inside the app/user/projects/buckets_are_the_strongest_item/flow/mc/cut/video v1.mp4`

## Video 4: this_guy_digs_faster_than_a_tunnel_machi

| Agent | Model | Asked | Credits | Minutes | Versions it gave |
|---|---|---|---|---|---|
| Writer | opus | 3 | 91 | 0.4 | script v2 |
| Voice | haiku | 3 | 22 | 1.5 | voice_order v2, voice v2, seconds v2 |
| Planner | sonnet | 2 | 215 | 2.0 | plan v2 |
| Set builder | sonnet | 2 | 203 | 1.8 | places v2 |
| Builds the places | code | 0 | 0 | 1.6 | place_pics v1 |
| Animator | sonnet | 5 | 985 | 18.2 | shots v3, anim_log v3 |
| Films the stills | code | 0 | 0 | 6.9 | stills v3, overview v3 |
| Stills checker | sonnet | 3 | 238 | 1.5 | still_check v3 |
| Films the shots | code | 0 | 0 | 6.7 | film v1 |
| Effects | sonnet | 1 | 100 | 0.7 | effects v1, fx_log v1 |
| Subtitles | haiku | 1 | 6 | 0.7 | subs v1, subs_log v1 |
| Music chooser | haiku | 2 | 1 | 0.1 | music v1 |
| Cut | code | 0 | 0 | 0.8 | video v1, sheet v1, measures v1 |
| Final reviewer | opus | 3 | 250 | 0.6 | look_orders v1, verdict v1 |
| Strips of the moments | code | 0 | 0 | 0.0 | moments v1 |
| Watchers | haiku | 2 | 1 | 0.1 | seen v1 |
| **All** | | 27 | **2114** | 43.5 of work | |

Notes of the user: 1
- on script: The planner is right: the game waits 0.3 seconds between two blocks. So one block takes 0.7 seconds, a tunnel two high grows 0.7 metres a second: 15 metres in 21 seconds, 170 metres in 4 minutes, about 860 metres in one Minecraft day with 7 pickaxes; he carries about 4,400 tonnes. Correct only these numbers.
Asked back by an agent: 0
Sent back by a reviewer: 2
- Stills checker to Animator: 6 faults: In pictures 897 and 914 there is only grass, hills and sky with a speck of a figure, he stays tiny to the end, / In the opening shot the figure is gone by picture 33 and stays gone, the cutter head is only a dark slab cut o / The labels "15 m" and "1 day" lie on top of each other in pictures 427 and 440 and cannot be read.
- Stills checker to Animator: 6 faults: All four pictures show only a blank grey stone surface and a strip of dark grass, with no cutter head, no figu / There is still no bright square of daylight at the far end of the tunnel, only a dull speck just under the lab / The huge cutter head is still only a dark slab cut off at the left edge, the figure is small and partly behind
Began 14:23 | measured: {'length_s': 33.7, 'shots': 23, 'shot_s': 1.37, 'shot_shortest_s': 0.93, 'shot_longest_s': 2.13, 'camera': 0.068, 'camera_spread': 0.08, 'words_a_minute': 186, 'words_a_subtitle': 1.51, 'subtitle_px': 56, 'subtitle_row': 76, 'subtitle_on_row': 1.0, 'light': 0.372, 'colour_strength': 0.071, 'effects_a_10s': 3.26, 'sounds_a_10s': 2.37, 'figure_in_shots': 0.91, 'loud_db': -20.9, 'peak_db': -2.1}
- Consistent: AGAINST THE 3 EARLIER VIDEOS OF THIS PROJECT (the same feeling, not better or worse): 80% of the numbers are the same
- v1 MATCHES THE REFERENCE: partly, 7 out of 10. The claim is there at once, the cuts are quick, nearly every number has its own picture, and the seven breaking pickaxes, the falling flag and the last jump are filmed jokes as in the reference. What is missing most is the payoff at 4,400 tonnes, because the counter vanishes before anyone can read the full number, and "look behind him" shows an empty meadow instead of hi
- The file: `cache/inside the app/user/projects/this_guy_digs_faster_than_a_tunnel_machi/flow/mc/cut/video v1.mp4`
