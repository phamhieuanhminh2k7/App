# One kind of video, made inside the app by a user (lead 1). Final state, 25 December, 16:10

**The answer.** From a reference to a workflow: 48 seconds, 15 cents. From the workflow to videos that feel alike: three videos, about 5.5 hours on the clock with a pause of nearly 3 hours at the usage
limit, 16 dollars, 2 notes and 7 rules of mine as the user and 1 note of the owner's. The third video had 100% of the numbers of the feeling like the first two in its first cut. After that a minute of video fell from 11 dollars to 3.76.

| Video (each about 34 s) | To its last cut | Tokens | Dollars | **Dollars a minute** | Consistent with the earlier ones | Matches the reference (Opus) |
|---|---|---|---|---|---|---|
| 1 What Your Inventory Really Weighs | 3 cuts | 1.85 million | 6.70 | **11.65** | the first | partly, 8 of 10 |
| 2 The Fastest Thing Is A Rowing Boat | 3 cuts | 1.93 million | 6.34 | **11.05** | 80% | yes, 9 of 10 |
| 3 Buckets Are The Strongest Item | 1 cut | 0.96 million | 3.02 | **5.31** | 100% | partly, 7 of 10 |
| 4 This Guy Digs Faster Than A Tunnel Machine | 1 cut, 44 minutes | 0.59 million | 2.11 | **3.76** | 80% | partly, 7 of 10 |

The row of video 2 ends at its third cut. It was then used to prove the repairs below (cuts 4 and 5): 0.78 dollars more, 7.11 in all.

**Read this fairly.** Videos 3 and 4 were stopped at the first cut: the reviewer told its faults and sent nothing back. Up to the first cut, before the reviewer,
the four cost 3.30, 4.08, 2.75 and 1.86 dollars (a minute: 5.7, 7.1, 4.8, 3.3): about half, not a third. About 0.20 of video 4 is my correction of a wrong number in the topic. The mark at the first cut stayed about the same: 7, 6, 7, 7 of 10.
Files: `VIDEOS.md` (every agent, note and round), films under `cache/inside the app/user/projects/<video>/flow/mc/cut/` (only on this PC).

**What went in.** YouTube showed this PC none of the four named videos ("Sign in to confirm you're not a bot"). The app got a shot table written earlier of Half Slab's "Life-Sized Minecraft Mobs" and a coarser
one of his digging video. No picture of the reference, nothing of Joaquin. "Matches" is therefore against a written table.

**The road** (`engine/build_split.py`: one agent for each judgement, the order follows from who cannot start without whom):

    topic -> Writer -> (your yes) -> Voice's order -> [voice service, seconds of the words] -> Planner -> Set builder -> [game builds the places] -> Animator -> [game films stills]
      -> Stills checker -> [game films] ; Effects reads the Animator's change log ; Subtitles read both logs ; Music chooser -> [cut] -> Final reviewer names moments
      -> Haiku watchers look picture by picture -> verdict -> each fault to the agent that owns it

**How they talk.** Each picture agent hands on a change log: `Shot 5 | 213-245 | cake (main) x20-70 y30-62 | he's face x15-35 y20-28 | label "62.5 cm" ...`. The agent names the main thing; code measures the places.
Everyone starts with "Received: ..." and may refuse. It happened: the Animator refused places in which things that must move were built in; the owner's note on the subtitles' row made Subtitles ask Effects and the
Animator to clear the row, and both did; the Planner found that the Writer's numbers left out the game's pause between two blocks; a watcher saw "he jumps, but the cube stays in the air".
Is the log worth it? Pictures with a label or face covered (`variants/logs.py`, Sonnet, 4 or 5 runs each): log measured and checked by code 0, not checked 18, stills instead 34, no log 90, log in the agent's own words 201.

**How the cost fell, change by change** (`cost.py`: the same job of video 3 done once more, from the same inputs; one run each, so small differences may be chance)

| Change | Before -> after, credits | Taken? |
|---|---|---|
| Agents asked once no longer pay double for a kept text | reviewer's first look 252 -> 127 | yes |
| A correction reads and writes only the shots it is about | 455 -> 369 | yes |
| Less thinking: effort low; every switch to limit it | 369 -> 362; 128 -> 112 to 125 | no: two thirds of what Sonnet writes is thinking, whatever is set |
| Haiku does the first correction | 369 -> 32, the checker finds 6 faults after it, as after Sonnet | yes |
| Code moves cut labels, lets a still camera creep, mends what it can; Haiku mends the rest of the first write | 656 -> 507 | yes |
| Animator as lead 3's block | 507 -> 280 | no: the car a red slab, no elephant, no water |
| Haiku writes all shots | 507 -> 57 | no: 8 grave faults, also after the repair of my kit |
| Effects see one page, Subtitles, Music and Voice by Haiku, the reviewer reads less | 645 -> 319, the same verdict | yes |

What is left of video 4: Animator 985 (first write 566, Haiku's correction 37, Sonnet's second correction 383), reviewer 250, checker 238, Planner 215, Set builder 203. **The next saving:** Sonnet's second correction.
A shelf now keeps what the shots built (elephant, car, jets, 10 things; `engine/shot_shelf.py`); video 4 needed none of them, so its worth is not known.

**Repaired in the engine:** agents can see pictures (`sees`), small corrections go to a cheaper model (`mender`) and only to the pieces meant (`TRIM`, `MERGE`), code's last hand on an answer (`FINISH`): `flow_skill.py`,
`flow_work.py`, `flow_tools.py`; teaching an agent that has not worked yet: `flow.py`; building from a reference by a route: `flow_app.py`; double price of kept texts: `crew.py`; the film mod saves beside filming, about three
times faster: `tools/mc_film_mod/`; the figure in its own skin, one fixed subtitle row, own ground for each video: `flow_tools_mc.py`; all tools and checks of the kind: `flow_tools_short.py`.
Checks: test_short 42, test_flow 267, test_runs 81, test_skills 66 (before the last repairs), all green. test_grow 65 of 66: the red one wants a watcher at stills, and `flow_grow.py` (changed by someone else today) now does that only when "eyes" is set.

**After the films were watched picture by picture** (`research/inside the app/watched/REPORT.md`: 34 faults, my reviewer had named 10), repaired for every later video, each with a check:
a main thing that is a dot, or cut off, on its word goes back to the Animator; so does a camera inside rock; a count stands 20 pictures on its last value; a flash at the start of a shot is taken away; sounds are set by
what is heard, a tenth of a second at a time, and fade before the end; the reviewer gets what code saw in every picture and in the sound. Rules only, not checked by code: a new distance or side at each cut, no grey before grey.
Proof on film 2: the four shots I looked at (opening boat, sprint, minecart, gate) are larger; the loudest sound beside the voice went from 1.3 dB over it to 2.8 under; the last moment from -19 to -82 dB. **My first repair of the sound was wrong:**
in cut 4 two thuds were 4 dB over the voice; only measuring the finished mix showed it. **The reviewer did not find film 2 better: 9 before, 8 of 10 after** (cut 4): the boat now stands still in the opening and under the gate.
Cut 5 differs only in sound and was not reviewed: the app stopped at its own spending warning. The other three films still have their old faults.

**Not proven.** Nobody has watched a film move or heard one; I looked at two pictures a second. No new video has been made with the last repairs, so what the stricter checks cost is not known. The room within which a number counts as "the same" is my own guess. The comparison of the reviewer's ways of looking
(`variants/eyes.py`) was written, not run. The learning of lead 2 was switched off for this project after video 3. Video 4 is greyer than the others (0.07 against 0.21 colour strength): the topic, not a rule.
**Only the owner can say:** whether these feel like one channel, and whether 7 of 10 for 2 dollars is better for him than 9 of 10 for 6.
