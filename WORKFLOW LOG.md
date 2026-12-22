# Workflow log: the Among Us Shorts workflow, built in the app on 2026-12-20

Written from the six agents' logs (flow, cutouts, animkit, stickers, writer, skillflow), their notes to each other, your own design, and the record of the best whole run. Nothing here is invented: where the logs do not say, this log says so.

## 1. In short

- **Built:** your design as a crew of agents plus code, inside the app. It is also a skill, `among_us_short`, with 12 agents, 8 stages and 4 stops for you.
- **Parts added today:** ready-made cut-outs (chat lines, vote cards, vote results, banners), a kit of animation pieces, a library of 246 stickers with a chooser, a better script writer with checks, side-footage requests, pauses in the voice, a plain record per run.
- **Best video** (video 05, 166.9 s, Sonnet effects): rated **7 of 10** by the final rater (Opus). Before the work the same video was rated 6 of 10.
- **Judged blind** by models (Sonnet and Opus, both orders): better than the other chat's video, and better than your accepted video 05. Every judge's reason was the captions, which your accepted video does not have. So it says the story is told as well, not that it looks as good. You should watch both.
- **Cost now:** 767 credits (1,000 credits = $1) in the run's record, 4 min 12 s. The allocator's 560 credits and about 3 minutes are not inside that, so the whole video is about 1,330 credits ($1.33). Before the work: 1,429 credits, 26 minutes.
- **Three biggest things still wrong:**
  1. The middle is repetitive: about 20 s of chat cards in a row (97-120 s), a slow hook (8 s over a still card), and 18 moments of the recording shown twice.
  2. Animation is still weak: no real kill, no melting body (the melt is also out of frame at 82-84 s), "Except Yellow" shows a tiny Yellow on a full map.
  3. Pictures do not always match the words: user names show where the voice says colours, and the check still finds 7 pieces lying on top of each other and one ejection text not shown.
- **Nobody has listened to the sound.** It was only measured (-16.1 LUFS). Every result is one run per setting.

## 2. Your design, step by step

| Step of your design | What the first attempt (the other chat) did | What it does now | Still open |
|---|---|---|---|
| Analyse footage at 1 fps | Not discussed | Not looked at in these logs | Nothing said |
| Script writer chooses cuts, and writes the story | One approved script as the model; game notes cut at 170 letters (a chat line could be cut in half); no check | A card of your rules, two of your approved scripts as models, whole notes, the game's rules, a hand-over list "Real events told", a check by code (hook words, 430-700 words, cuts inside the recording, every chat quote really typed). Writer is Sonnet | The judges liked the new scripts better than yours, but they said yours have the stronger hook; not settled, goes to you. One run per game |
| Side footage: your colour and what to type | The flow read a folder; video 05 asked for none; the other chat's run records were written into that folder | A plain list "please record" (also saved as `TO RECORD.txt`); clips checked by code (the line is readable, the colour under the avatar is yours). Tried with a stand-in clip for video 05: works | Never tried with your real clips. The run ends with the list; "go on" means starting it again |
| A subagent checks the script | None | Code checks everything it can; a small Haiku checker looks for one thing (a sentence telling a real event with no line in the list); 3 of 3 planted faults found | Hook critic, fact checker and final reviewer with the new form: not tried |
| Voice first, pauses, word-time file | 41 voice takes; the words were measured again every time (418 s) although a word-time file existed; nobody could add a pause | Word times are kept (5 s instead of 418 s). The allocator can ask for a pause; code puts silence in the nearest gap and moves everything after it | Word times are kept per folder, not per file. Recording the voice with the Google voice inside the skill is written but never ran with a real voice |
| Agent 1: allocate and trim | Opus allocator, 80 slots; no pauses; some seconds used twice | Opus allocator (560-730 credits), pauses, gives the typed words; code checks every slot is inside the script's cuts | 18 moments still shown twice in the best run. Sonnet allocator (320 credits) shows the same moment 23 times against 9: not handed down |
| Agent 2: effects, zoom, stickers, memes, cutting chat | The effects agent cut the chat itself; 8 of 22 things found were wrong; stickers 0 to 2 a video from 6-8 game icons | Code cuts and lays chat lines, vote cards, vote results and banners; the agent only aims the camera. Code lays stickers chosen from 246 pieces (Sonnet picks one of three or none). The grey rewind and the chat background are reused | Haiku against Sonnet effects not settled. Memes from real pictures and GIFs: none |
| Agent 3: animation | Single crewmates on a dark empty background | Pieces from a kit on the real Skeld map (walk, room, vent, shapeshift, ejected, map...); the animator picks the piece | No real kill, report splash or melt. The one-to-one session with you has not happened. Agent 2 telling agent 3 about timing changes: the logs do not say |
| Agent 4: subtitles, music, sounds | Haiku: no music at all, 2 alarms for 4 banners | Code: 258 captions, music always, alarms on every banner, whooshes by rule | You have not listened |
| Workflow reviewer (reads the log) | The log was read, but a correction sent back the whole part | Code reads the log (blank, twice, on top of each other) and reads each finished picture back for its words. A correction gets only its problems | The best run still lists 7 pieces on top of each other and 1 ejection text not shown |
| Final reviewer, does nothing until you say | It changed nothing, but its proposals lived in a report | Opus rates it, proposals are numbered; you say "do 1, 3 and 5"; saved as notes for the app's apply-notes flow | Not tried with you |
| Show which model did what | Not shown | A plain record per run: step, model, credits, seconds, what changed. Skill boxes show the model | The record is a file; the logs do not say it is on a page |
| Quality: script, stickers, animation | See above | See above | Animation is the weakest; it needs your one-to-one |

## 3. Who does which job

Money is in credits; 1,000 credits = $1 (for example 560 credits is $0.56). Seconds are what a run took.

| Job | Model now | What was tested (models, numbers) | Cost per video | How sure |
|---|---|---|---|---|
| Lay out voice, music, recording | Code | Word times kept: 5 s instead of 418 s | 0 | Sure |
| Script writer | Sonnet (medium effort) | Game 04 and game 02, judged against your scripts. Haiku new 30 credits and lost to yours; Sonnet new 650 and won both orders in the Sonnet judge; Opus new 920, no better (7.8 against 8.0) | About 650 | One run per cell; judged by models only; Opus judged one pair only; not settled |
| Script checks | Code, plus Haiku for one thing | Code: 14 test cases, all pass. Haiku checker 3 of 3, 9 credits each | 0 + about 9 | Sure for code; Haiku on one script and two spoiled copies |
| Side-footage check | Code | Stand-in clips: accepted, wrong colour refused, missing line found | 0 | Stand-in clips only |
| Voice instructions for Google voice | Not covered in the logs | - | Not stated | Not stated |
| Allocator (agent 1) | Opus | Opus 560-730 credits, 155-188 s. Sonnet 320 credits, 169 s, 23 moments twice against 9. Haiku 24 credits, 5 slots outside the cuts, no pause | 560-730 | Opus kept; Sonnet not tried on a whole video |
| Place: slots, cut-outs, typed words | Code | Cut-outs: 18 of 93 right before, 84 of 93 after (free, no model) | 7-17 (with stickers) | Sure on the test set; 9 cases still fail |
| Sticker choice | Code finds up to 3, Sonnet picks one or none | 75 sentences, two judges. Tags alone: about a quarter fit. Haiku: picks almost none. Sonnet: 7 fits in 9 picks (Opus judge), 5 in 9 (Sonnet judge) | The sticker agent says about 30; the run's place step says 7. Not explained | Judged by models only; you have not looked at the pieces |
| Effects, camera (agent 2) | Sonnet in the best video; Haiku twin exists | Haiku 81 credits, Sonnet 586. Rater: Haiku 6, Sonnet 7 of 10. Blind pair: Sonnet judge split, Opus judge chose Sonnet both orders ("nearly identical") | 586 (or 81) | Not settled. Opus slightly prefers Sonnet |
| Animator (agent 3) | Haiku | On 8 slots: old way Sonnet 220, kit Haiku 6, kit Sonnet 130, kit Opus 230. Blind: kit beat the old way; Haiku beat Sonnet; Opus against Sonnet split | 4-17 (8 in the best run) | One run per cell; judges saw 2 frames a second |
| Captions | Code | 258 captions | 0 | Sure |
| Music and sounds | Code (rules) | Haiku: no music, 2 of 4 alarms. Code: music always, alarm on each banner, 21 sounds | 0 | Measured only, not listened to |
| Fit check (reviewer 1) | Code | Planted 5 faults: code found all, no false alarm, free. Haiku reading the log: 4 of 5, up to 8 false alarms, 4-5 credits | 0 | One test set |
| Final rater (reviewer 2) | Opus | Against 17 faults seen by eye: Opus 7-10, Sonnet 3 (and its answer was broken). Neither saw the wrong chat lines; code did | 146-175 (167 in the best run) | One video |
| Record for you | Code | - | 0 | Sure |
| Skill: try one job with another model | Skill page | One line job: Sonnet 3.9 credits against Haiku 0.2 | Tests only | Stand-in run, not a real video |
| Judging two whole videos (tests only) | Sonnet and Opus, both orders | About 910-950 credits a pair | Not in a video's cost | Models only |
| **Whole video** | | Best: 767 credits without the allocator, about 1,330 with it | | |

Money spent on testing, as each log says: flow about $7.6 of $25; writer $9.74 of $10 (about $0.70 of it estimates for lost calls); stickers $1.73 of $5; animkit about $1.6 of $10; skillflow about 4 credits; cutouts $0.

## 4. Functions the app was missing

Group A: making a skill

| # | The function | Where it stopped the work | Status |
|---|---|---|---|
| A1 | A skill file that holds agents, steps and stops | A skill held only rules: "The chat's Claude makes it", no model per job | Mended |
| A2 | Taking an existing crew flow into a skill | The Crew page flows and skills did not meet | Mended |
| A3 | Running a crew flow from a skill, stopping for you | The runner had one fixed chain | Mended on a stand-in run (0.4 credits); the real skill run was not done by this agent |
| A4 | Trying one job with other models | None existed | Mended for one job; the compare of two whole videos is written, never ran |
| A5 | A skill's gate allows the `animate` call | The gate did not allow it | Still missing (animkit's note; no later entry says it is done) |
| A6 | Where the skill looks for animation pieces | It looks in a folder `crew/kit`; the pieces live elsewhere | Still missing (the question to animkit has no answer in the logs) |
| A7 | The creator naming a ready-made chat-card piece | Optional change from cutouts | Still missing (not done) |
| A8 | A run that waits for you | The writer's side-footage step ends and is started again | Partly: stops work inside the skill; the writer's own flow still restarts |

Group B: finding things on screen, cut-outs

| # | The function | Where it stopped the work | Status |
|---|---|---|---|
| B1 | A chat message cut as one message | `find` gave the whole chat row: a thin bar | Mended |
| B2 | Never taking the typing box | "yellow viper" and "100%" took the box with Send | Mended |
| B3 | A vote card looked up only in the card places | Cards asked by name took chat lines, titles, "has voted" | Mended |
| B4 | Sharp enlargement | Plain 2x resize was soft | Mended |
| B5 | Long messages wrapped | They could only be shrunk | Mended |
| B6 | Readable vote counts | The game shows no numbers; nothing could show "5 to 4" | Mended (4 of 8 read back, 7 of 8 with every card asked) |
| B7 | A banner cut when it stands still | Cut at a fixed second, nearly the whole screen | Mended |
| B8 | Reading the banner's red lettering | Windows text reading cannot read it | Mended (red letters picked out) |
| B9 | Waiting for a sliding chat line | `place` took the box while it slid in | Mended |
| B10 | Waiting for typed words to be complete | An ejection shown with its words half typed | Mended |
| B11 | Vote cards not taken while the chat is open | Blank white cards in run 2 | Mended |
| B12 | Reading back the finished picture for its words | The fit check could not see a wrong picture | Mended (found all 9 wrong cards in run 2, free) |
| B13 | A region that fits this recording | Fixed "dead screen" region: a tiny window at 31.9 s | Still missing |
| B14 | Colour beside the user name | The voice says colours, the picture shows user names | Still missing |
| B15 | Reading names and lines the reader skips | A patterned name, 2 chat lines, letters over about 90 px, | Still missing (9 of 93 test cases fail) |
| B16 | A face finder | Stickers cannot avoid faces | Still missing |
| B17 | Refusing a zero-width crop | Haiku wrote one; the whole render stopped (division by zero) | Still missing (the path stays; code now lays the pieces) |
| B18 | Showing a video that holds a ready-made piece | `plan.py` read a crop that the piece has not: the crew saw no shots | Mended |

Group C: animation

| # | The function | Where it stopped the work | Status |
|---|---|---|---|
| C1 | A camera on a big still picture (the map) | Camera worked on footage only | Mended |
| C2 | A crewmate on a spot of that picture | Not possible | Mended |
| C3 | Walking on the map | Not possible | Mended |
| C4 | A looping walk cycle | Not possible | Mended |
| C5 | A piece called by name (`animate`) | The animator drew from scratch | Mended |
| C6 | Map art and a table of rooms, halls, vents | No rooms, no map | Mended |
| C7 | Real kill animation | A flash and the body pops | Still missing |
| C8 | Report splash | Only a punch-in | Still missing |
| C9 | Vent animation | A hop and a fade | Still missing |
| C10 | Acid melt art | Pink's body does not melt | Still missing |
| C11 | Map piece with true-size crewmates | Icons larger than life | Still missing |
| C12 | Melting body kept in frame | Not in frame at 82-84 s | Still missing |
| C13 | Small slip: `to` meant both track and walk end | Bad calls | Mended |
| C14 | Small slip: shots not sorted when a scene was added early | A scene lasted to the end | Mended |
| C15 | Small slip: text needs a font in a style | Failures | Mended |
| C16 | Small slip: a piece sent again for a refused slot | The todo was gone | Mended |
| C17 | Small slip: a room where all stand looked frozen | "moves" check failed | Mended (camera drifts) |
| C18 | Small slip: the killer stood on the body | Body hidden | Mended (steps back) |

Group D: stickers and downloads

| # | The function | Where it stopped the work | Status |
|---|---|---|---|
| D1 | A source of reaction stickers | Search gave photos only | Mended (Noto emoji source) |
| D2 | Real meme GIFs | Tenor and Giphy need an account key | Still missing |
| D3 | Asking for a file type | Got photos and unfileable drawings | Mended |
| D4 | Checking a picture is really see-through | 17 of 17 "png sticker" results had a checkerboard drawn in | Mended in the agent's own step; still missing in `fetch` |
| D5 | Obeying the library's "come back later" | Each line waited 80 s for nothing | Mended |
| D6 | Search words apart from the list line | Junk files from Commons | Mended |
| D7 | Keeping pictures small, moving ones as WebP | 4000 px stickers, ragged GIF edges | Mended |
| D8 | A picture description a chooser can use | 15 words, no feeling or "use when" | Mended (cards) |
| D9 | Adding facts to a filed entry | No update function | Mended |
| D10 | Ids not cut at 32 letters | Ugly ids like `..._a` and `_2` | Still missing (not mended on purpose) |
| D11 | Fetching in a batch | 190 emoji took 12 minutes | Still missing |
| D12 | A download holding only what it needs | Holds 60 MB for a 40 KB file; a stopped job held it 30 minutes | Still missing (by design) |
| D13 | Telling stickers from animation parts | Same folder, no tag | Still missing |
| D14 | Memory between videos | Same stickers again | Mended (usage file) |
| D15 | "Never the same twice" by code | Only said in words | Mended |
| D16 | A chooser that is wired into the flow | Not wired | Mended (`place` lays them) |
| D17 | Sticker library available in a test copy | A test copy sees an empty library without any message | Still missing |
| D18 | Objects and thin feelings (dead, time, cool, disgust) | Few or no pieces | Still missing |
| D19 | Better first description by Haiku | Sonnet agreed with only 20 of 30 | Mended by code rules and 10 corrections |

Group E: script

| # | The function | Where it stopped the work | Status |
|---|---|---|---|
| E1 | The writer sees whole notes and more than one model script | Notes cut at 170 letters | Mended (merge into main unclear, see section 6) |
| E2 | A hand-over list of real events | Code could not tie a sentence to a cut | Mended |
| E3 | A check by code of the cuts | None | Mended |
| E4 | A stop for side footage | None | Mended |
| E5 | Colour check on side clips | First version took "rose" inside a message as the colour | Mended |
| E6 | A cheap way to judge scripts | Each call reads the whole game: a pair costs about 800 credits | Still missing |
| E7 | Small slip: "I said nothing" counted as a chat quote | False alarm | Mended |
| E8 | Small slip: the test tool lost answer and price when it crashed | About $0.55 paid for nothing | Mended |
| E9 | The writer's flow needs two lines in `crew.py` | The crew check fails on it until then | Unclear: flow's log says merged, writer's log says not |

Group F: running and checking

| # | The function | Where it stopped the work | Status |
|---|---|---|---|
| F1 | The allocator can pause the voice | It could not touch the voice | Mended |
| F2 | Reusing word times | Setup took 418 s | Mended |
| F3 | Word times per file | A new folder measures again (7 minutes) | Still missing |
| F4 | The Short's styles living with the flow | They sit in a private example that is not in git: a test copy cannot run until linked | Still missing |
| F5 | A plain record per run | Models only in a machine file | Mended |
| F6 | The one heavy-job lock held by export and `find` | They do not hold it; in a test copy it is another file | Still missing |
| F7 | Corrections that carry only the problems | The agent got its whole part again | Mended |
| F8 | A fit check without false alarms | 3 kinds: "touched by two", an animation piece still named `todo_`, crewmates on the map | Mended |
| F9 | Notes for slots outside the cuts and moments shown twice | Nothing noted | Mended (noted only; repeats not prevented, see F11) |
| F10 | Proposals you can order | They lived in the report | Mended (numbered, saved as notes) |
| F11 | Preventing the same moment twice | Allocator repeats | Still missing |
| F12 | Music when pauses make the video longer than the music | The finisher laid none; later music was refused 0.2 s too short | Mended |
| F13 | Not holding words on screen past their end | "Was An Impostor" held 0.4 s too long | Mended |

Group G: the pages

| # | The function | Where it stopped the work | Status |
|---|---|---|---|
| G1 | The canvas draws steps, model and last cost | One box "The chat's Claude makes it" | Mended |
| G2 | The stop answered on the page | None | Mended (clicked "Approved", it went on) |
| G3 | Crew page with a run that has no video | The page crashed | Mended (one guard) |
| G4 | Page text about who made the first videos | Said "flagship" because it counted examples | Mended (now "On trial" until three videos are accepted) |
| G5 | First canvas layout | One column of 30 boxes, then lanes under the plugs | Mended |
| G6 | Giving files without the Windows file window | Typing a path is refused | Still missing |

**Count: 91 functions listed: 62 mended (4 of them only in part: A3, A4, D4 and F9), 27 still missing, 1 partly mended (A8), 1 unclear (E9).**

## 5. What went wrong while building

- **The first attempt** (the other chat) did not test and did not show the model, as you said. Its run ran in a copy that could not even start (styles in a private folder).
- **The baseline run.** Of 22 things found on screen, 8 were wrong (a card took a chat line, "has voted", the title; the typing box was taken). Done: cut-outs by code, see section 4.
- **The first plan to make a skill from two finished videos** would have made a "learning" skill with one instruction and no agents, so it was not paid for. The workflow was built into the skill file instead.
- **Setup took 418 s** every time because every word was measured again. Done: word times kept.
- **Run 2: blank white vote cards, no music, false alarms.** The cards came from a chat panel open over them; the Haiku finisher followed its rule "at least as long as the video" and laid no music; the fit check blamed every footage slot. Done: all three mended; Haiku did not mend the cards in its one correction round.
- **The whole run broke on a missing crop** ("cannot show it: 'crop'"): the crew saw no shots, the effects agents found empty lists. Done: one line in `plan.py`; music shorter than the video now ends at its own end.
- **More false alarms in the fit check** (an animation piece named `todo_`, crewmates on the map, vote cards showing the colour). Done: mended for the next run.
- **The usage limit** was reached once (13:29 to 15:50, named in flow's log): the Haiku allocator try failed at once, nothing paid, and had to wait until 16:14. The logs name no second agent stopped by it. The writer and the stickers agent ran into their own money caps instead.
- **Tests that misled:**
  - Code scores for the Sonnet allocator looked fine (30 of 31 words found) but hid 23 repeats. Done: not handed down without a whole video.
  - The blind pairs' reasons were mostly the captions, so "better than your accepted video" says less than it seems.
  - Script judges prefer the new scripts, but when each side's "made up" scenes were listed, the gap shrank from 4 points to 1.3.
  - Sticker rules at 2 points gave 12% stickers, most unwanted; raised to 3 points (5%).
  - The Sonnet final rater found 3 of 17 faults and its answer was broken; neither rater saw the wrong chat lines.
  - The animator "first attempt" test was its prompt only, not the whole old flow.
- **The writer's cost surprise:** a Sonnet script cost 650 credits, not 270; a judged pair cost about 800. A typo in the test tool lost the answers and prices of calls that were paid (about $0.55); the safety rules refused to stop the broken runs by name, so they ran out. Done: answers saved first; judges cut to Sonnet only after $6.8 of $10 was spent.
- **The sticker library's surprises:** 17 of 17 free "transparent" pictures had a checkerboard; the free library refused after 200 searches; a stopped job kept 60 MB held. Done: see section 4 (D4, D5, D12).
- **A test passed wrongly:** the side-footage colour check accepted "Pls trust rose" sent by Banana, because "rose" was inside the message. Done: the colour must be its own line.
- **The animkit baseline project lacked its style:** 4 refusals, about $0.10 lost; run again.
- **Skill building:** a stand-in test answered nothing because of a typo in the check; the Skill page said "flagship" wrongly; the first canvas was one long column; the Crew page crashed on a run with no video. Done: all mended. The file window that opened on the PC was closed by the agent.
- **The other chat's run wrote its records into a read-only folder** of the recording's side footage. Not stated as mended.
- **Merges:** main's `skills/costs.json` was being changed by another agent's live runs; every merge left it alone. The writer branch was not merged by its own agent because of that.

## 6. Not done and not verified

- Nobody listened to the sound. Music and loudness were measured only.
- Every result is one run per setting; differences under 1 point are noise (the writer's own words).
- The best run's picture of faults: 7 animation pieces on top of each other (91.0 s and 141.5-142.4 s), and the ejection text at 63.9 s not shown. Not mended in the best video.
- Not mended in the best video: the melting body out of frame at 82 s, 20 s of chat cards in a row (97-120 s), user names instead of colours, one vote card shown dim, the tiny dead-screen window at 31.9 s, 18 moments shown twice, the slow hook.
- The 10 proposals of the final rater: none done (nothing happens until you say "do ...").
- Sonnet as allocator on a whole video; Haiku as allocator beyond one try.
- Effects Haiku against Sonnet: not settled; it goes to you.
- Script verdict (new scripts against yours): not settled; Opus judged only one pair; the best new scripts (video 02 and 04 games) are only for you to read.
- A real script that asks for side footage; side footage with your real clips; the whole flow inside the app with the writer's new form; hook critic, fact checker, final reviewer with the new form.
- The voice step of the skill (record the voice, copy the takes) never ran with a real voice. The blind compare of two whole videos inside the skill never ran. The real skill run was not done by the skill agent.
- The one-to-one session with you for animation.
- Real memes (pictures and GIFs), objects, more "dead", "time", "cool", "disgust" stickers; your own eye on the stickers.
- Real kill, report splash, vent, acid melt art; true-size crewmates on the map piece.
- Merge of the writer: flow's log says it merged the writer's work; the writer's log says its branch was not merged. Not checked here.
- The cost of the sticker step: 30 credits (stickers log) against 7-17 (flow's table); not explained.
- Time of the best video: the record says 4 min 12 s; flow's log says about 14 minutes for the run before it. Not explained.

## 7. The same video through the skill's own page (added after the six logs)

So far the whole run had gone through the crew directly. The last test drove the skill `among_us_short` the way you would: the canvas, "Make a video", your stops, "Go on".

| What | Result |
|---|---|
| A whole video through the page | Works. 808 credits ($0.81) for the good run, about 16 minutes on a new folder. Rated 6.5 of 10 by the rater |
| You arrive with an approved script | Was missing: the skill always wrote a new script first. Now a script, a voice file or voice takes already in the folder are used and nothing is paid. The approval stop still asks: "is it the one you approved?" |
| Side footage stop | Asked only when the script needs some. Tried on a copy whose script asks for one line: it waited, "Go without" was accepted, the run went on. Never tried with your real clips |
| The stop "you look at it" | Had no video to look at. Now the video file is made before that stop |
| The card at the top of the video | Showed the skill's name. Now it shows the story's title from the approved script |
| Models on the boxes | Each box shows model, credits and seconds after a run, and what the step did |
| A skill keeping old models | After the workflow changed, the skill still said "writer Opus". Now a model stays only when it was proven on a whole video; otherwise it follows the workflow |

Still missing on this path:
- Notes you give at the stop "you look at it" are saved, but nothing corrects the video from them yet.
- The price shown before "Go on" is a high guess: 4,560 credits shown, 853 real.
- A new folder measures the voice's word times again (7 minutes), although they were measured before.
- The animator runs on Sonnet on this path; the test said Haiku is enough with the animation pieces.
- The measurements of this run are not in the main skill file yet (they were in the test copy).

## 8. Where the logs disagree (checked afterwards)
- **Time of one video:** the best run's record says 4 min 12 s, but that leaves out the allocator (about 3 min) and a first-time measuring of the voice (7 min). A whole video takes about 7 minutes in a folder used before, about 16 in a new one, plus making the video file.
- **Cost of one video:** 767 credits in that record plus 560 for the allocator: about 1,330 credits with Sonnet effects. Through the skill's page with Haiku effects: 808 to 853.
- **Moments shown twice:** 18 in the best run (the run's own record), not 9.
- **The usage limit** stopped two agents (the flow and the cut-outs) from 13:29 to 15:50; both went on afterwards and lost nothing.
- **One free check was wrong after the merges:** the sound check skipped a part when no test sound was there, so every agent saw it pass; on the full copy it failed. Mended; 124 pass.

## 9. The first real use: two new recordings, and a crewmate script (2026-12-20, evening)
Done by Claude as the developer and as the user of the app only (no helpers of its own), at the owner's request.

What was run, all through the skill's page:
- Footage analysis of both new recordings. It is the owner's own analysis: his tools in `Among us (2)\tools` (the game's sounds, the room names, the state file) and his watcher and places instructions, with a checker and a reviewer added.
  - Crewmate game (173351, 8 min 26 s): 1,304 credits, 3 min 44 s. Impostor game (171611, 12 min 21 s): 1,800 credits, 10 min 14 s.
- The script of the crewmate game by the Script writer (Opus 5.5): 606 spoken words, 11 parts, 6 deductions, no reaction word. 2,583 credits and 12 min 41 s for this one step. It waits for the owner's approval in the workflow's chat.

What went wrong, and what was done:
1. **The meetings were not found.** This lobby shows no countdown in a meeting, which is what the app read; and the owner's sound tool heard only 1 of the 4 meetings (and one that was not there). So the game was cut in the middle of meetings and the notes came out wrong: they said the owner died at 2:27 (he won the game), had no places for a whole round, and a wrong reporter. Mended: code now reads every second's whole screen with the Windows text reader (free, under a minute) and finds a meeting by its own screens. After that: 4 of 4 meetings in the crewmate game, 6 in the Impostor game. The first, wrong analysis cost 1,044 credits.
2. **A wrong line could kill a player in the notes** ("BODY Salami walks back into Weapons"). Mended: a BODY line that names no body stays a plain line.
3. **A folder's own analysis was not found again**, so a second run would have analysed (and paid) again. Mended.
4. **The approved example scripts were not found** when the video's folder is not inside `Among us (2)\work`. Mended: they are read where they lie.
5. **Opus's safety filter refused the script** ("looked like a request for Claude's internal reasoning") after 10 minutes, twice: 1,827 credits lost. The cause was Claude's new wording in the Script writer's text ("The reasoning, step by step", "for yourself first", "work silently"). Reworded as "The hero's deductions": it went through.
6. **A message meant for the Footage analysis box went to the workflow's chat** (the click missed the box), and that chat started a whole run on the Impostor game. It was stopped right after the analysis: no script was written for that game.
7. The script was only a file path in the chat. Now the script itself is shown in the workflow's chat, above the question.

What the app still lacks (seen in this use):
- No way on the page to analyse a recording again, or to run only the analysis, except by writing to the Footage analysis box's chat. Wrong notes had to be removed by hand.
- When an agent fails, the page shows nothing: the reason is only in `cache\app.log`, and the step is tried again silently (and paid again).
- The Footage analysis box's chat cannot say what the analysis found ("the step returned no text").
- The script step is slow and dear on Opus at high effort: about 13 minutes and 2,600 credits.
- The notes are still only as good as the cheap watchers: nobody checked them against the owner's eyes. Known doubts in the crewmate game: whether Maroon left or died, the kind of sabotage at 5:48.

## 10. Where a video is made: the project, not the Skills page (2026-12-20, night)
The owner: "I am supposed to work in project, in the editing page, right? and the skill only responsible for building." Then: "I want the
watching section at the top left, the agent workflow showing in the bottom and the chat is in the right", and to see each agent's work
as it is done.

What changed:
- New video (Projects) asks for the recording and the skill (a branch is its own choice). The run works in the project's own folder.
- The editing page: the preview top left, under it the skill's agents in one row (the same boxes as on the Skills grid), the chat on the
  right. The box at work is marked, a done box shows its credits and time, and a click on it shows what that agent reported.
- The run's questions (script approved, side footage, the voice) and one line per agent come in the project's chat. The chat can also
  carry on or stop the workflow.
- The Skills page only builds: it has no Run button. A recording analysed once is not analysed again for another video.

What went wrong: the Run button, the folder question and the approval had been built on the Skills page, which is not where the owner
works. The builder agent changed three files of the owner's running app for about three minutes by mistake and put them back.

Checked only with stand-in agents (free): the preview follows each step (after the voice: the voice lines and no picture; after the
allocator: the cuts). Not checked: a real paid run on the new page; the nine boxes fit the app's own window (1560 wide), on a narrower
one the row scrolls sideways.

## Part 11: the new app built for real and its first whole video (2026-12-22)

What was built: the owner's own design (a project is a skill; agents link to resources only; gates inside an agent; notes
that go back to their agent; reviewers that send work back) as a new engine (`engine\flow*.py`) and new pages (home, the
skill page, the video page). Built by two Opus 5.6 helpers from one brief (`cache\short-log\REAL BUILD.md`), joined, then
tested with real models.

The real tests (all in the app, on the games of 2026-12-20):
| Test | Result |
|---|---|
| Script, crewmate game (Opus 5.6) | 4 min 35 s, 979 credits ("I Guarded a Dead Button", about 600 words, no forced reaction word) |
| A narrow note on it | 6 s, 327 credits; 37 of 38 lines identical, only the part named changed; waited for approval |
| The four outputs after the gate | 2 min 6 s, 565 credits; the narrator's character line is in the voice instruction |
| The voice breaking | Google's daily limit at line 13 of 40: plain reason, 12 lines kept; went on at 15:02 without making them again |
| The voice measured | 605 words, 2:47, 217 words a minute (video 05: 210; the old app: 115); each line within 0.8 % of its pace; 7 words not heard |
| The plan gate | 4 min 17 s, 819 credits, 108 slots; approved |
| Cut, effects, animation, side things, both reviewers | 16 minutes; the workflow reviewer sent work back three times by itself; final reviewer 7.5 of 10 |
| A note on the finished video at 1:50 | Animation changed one scene in under a minute (about 390 credits); after approval the later agents adjusted in 3 minutes (about 850 credits); final reviewer 8 of 10 |
| Script, Impostor game | 3 min 17 s, 819 credits; a broad note ("about 450 words, keep hook and ending") gave 459 words in 75 s, hook and ending word for word |
| One-to-one chat with the Script writer on a test branch | answered in 24 s, changed its own instructions on the branch only |
| The app restarted in the middle of a run | the run went on where it was |
The whole video: 9,021 credits, about 40 minutes of work plus the wait for the voice limit.

What went wrong:
- Effects and Animation started when the plan was approved, before the cut was laid (my design of the mock): the workflow
  reviewer caught it and sent Effects back. Mended: both now read the cut.
- An added whoosh was lost each time Side things rebuilt the sounds; the reviewer sent it back until its limit of two.
  Reported as back after the last adjust; not checked by ear (nobody has listened to anything).
- The checks that count videos failed on the app itself because the owner's old videos are in the list (mended).
- A recording can only be given by the Windows file window or by dropping it (a drop copies the whole file). For the
  tests a way by its place on disk was added (`POST /flow/video/add {paths}`).

What is lacking (seen in these tests):
- The word timing is the slow part of the voice (about 24 s a line).
- The plan is shown as lines with "|", not as a table. A skill cannot be deleted. The run's lines stand below the general
  chat's lines after a reload.
- The video's quality is judged only by the agents: the owner has not judged it, and the script is still near 600 words
  because the Script writer's own instructions say 500 to 630.
