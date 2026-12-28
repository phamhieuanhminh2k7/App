---
name: test-domain
description: Runs a full test of a whole DOMAIN of video editing inside the owner's video app - several kinds of editing in it, each as a real project whose workflow makes video 1, 2, 3 - and leaves one report with the films and a general skill for that domain, written as Opus's starting knowledge. Use when the owner types /test-domain, gives new footage or references and wants to know how the app handles that type of videos, says "test this domain", "test this kind of editing", "try the workflows on new footage", or wants a starting skill for a new field of video. Not for designing one workflow on paper (workflow-builder) and not for making one single video.
---

# /test-domain: test a whole domain, leave what was learnt

`/test-domain <the domain> [small | normal | large] [where the footage or the references lie]`

**What it is.** The owner names a field of video (shorts from raw footage, product videos, game shorts). You test how the app makes SEVERAL kinds of it, far apart from each other, inside the app. You leave two things:
1. **One report** as one road, with the films and pictures.
2. **One domain skill**: what Opus must know to start in this field. Its fixed form: `DOMAIN SKILL OUTLINE.md` beside this file.

**What it is not.** It does not deliver a workflow, and it is not about one kind of editing. Workflows are built on the way, because they are what is tested. The lasting thing is the knowledge.

First version, 25 December 2026. It stands on one day: four Minecraft shorts, one drawn talking style, and 197 small test films for side-by-side tries. The first `/test-domain` has not run yet.
Marks: **M** = measured that day. **G** = my guess. Where the numbers come from: `research/inside the app/*/REPORT.md` and `user/VIDEOS.md`. 1,000 credits = 1 dollar.

## 0. Asked at the start, once, never in the middle

The owner has not settled the first four. Do not decide them silently. Send ONE message: the questions, your default for each, the kinds you would test, the price as a range. What his command already says you do not ask.

| Question | Default when he says nothing |
|---|---|
| 1. How big is this domain? | All videos whose picture comes from the same source (raw phone footage; a game; a screen; drawn). It holds 3 to 8 kinds. Fewer: take the neighbour source with it. More: take the part his references lie in, and list the rest. |
| 2. What does he hand in? **If the kinds need raw footage and he gave none, ask for it first and by name: two or three sets a kind.** | A reference shows how it should look; it is never used as footage. No footage from him: raw files already on this PC (`C:/Users/Quan/raw-work`; who they are: `research/raw to short/creators`; note the owner and the licence, and publish nothing of them). None that fit: that kind gets no video and is reported as "not tested". Only a name of a domain: you look for public references. |
| 3. Who reads the domain skill: the Opus agent inside the app, Opus in Claude Code, or both? | Both: one text. Its sections 1 to 9 name no tool of Claude Code. Section 10 is for whoever sits at this PC. (The app cannot read such a skill by itself yet: say so.) |
| 4. How large is the run? | Normal (section 1). |
| 5. May I download, and what? | Nothing is downloaded without his yes here. Without it: only his files, files already on this PC, and pages looked at as a visitor. |
| 6. May I restart the app when its code was repaired? | Only when nothing in it is at work. |

Then **wait for his one answer**. "Go" means: every default as you wrote it. Start without waiting only if his command already said "just run" or that he is away. The defaults used stand at the top of the report.
After that he is asked nothing. A question that comes up later goes on the list "Only the owner can decide" (section 9), and you go on with a guess marked as a guess.
You play the user in the app: you give topics, say yes at the stops, write notes. Every such yes is written down as **"yes by the tester"**, never as the owner's.

## 1. How large

| | kinds | videos a kind | leads at once | side-by-side tries |
|---|---|---|---|---|
| **small** | 2 | 2 | you alone | none |
| **normal** | 3 | 3 | you and 1 more | one question |
| **large** | 5 | 3 or 4 | you and 3 more | two or three questions |

**Price of the app's agents, a video of about 34 seconds (M):** filmed in the game 2.1 to 6.7 dollars; drawn, nearly all on Haiku, 0.4 (one round, only 5 of 10) to 1.0 dollar (several rounds). Watching a reference 0.2, building the project 0.15 to 0.23.
So a normal run of nine videos lies anywhere between about 4 and 60 dollars. Say that range, then say a better number after the first video of each kind. Your own tokens and the leads' come on top; nobody has measured them.
**Time (M):** 44 to 134 minutes of work a video in the game (filming is the slow part), 21 to 29 minutes for the drawn ones.
**Usage (M):** four leads side by side plus the app's agents used up a whole 5-hour limit in about two hours (07:04 to 09:11). So: small should fit in one limit, normal in two, large needs several (G). Go wide only when he says he wants the usage spent; if he says slower, one kind at a time and no tries.
"You alone" means no other lead; the one fresh helper of section 9 is always allowed. The size says how many videos a kind gets, wherever this file says "1, 2, 3".
**A new road (section 4) is work on top, and nobody has measured it.** Build one road for the SOURCE of the domain (footage in, its sound kept, a cut, change logs, a film) in which a part is there only when the kind needs it: words lead in one kind, the picture in another. That is how the two split roads work (`PARTS`: "when it is needed"). Small: only this one road. If the shared part has not made a first film after about two hours (G), stop the run there: the report then says what is missing, and that is its result. If only one kind's own parts fail, go on with the other kind.
**Ceiling (G):** a video that has cost 8 dollars is stopped where it stands and reported so.
**Order for every size:** one kind to its first finished video, then the others. The first one finds the faults of the app that would hit all of them.

## 2. Before anything runs (about 20 minutes)

1. Read what is there about this field: the list of skills (`.claude/skills/`), `research/` (`raw to short`, `three kinds`, `breakdown`, `kinds by skill`), an older domain skill (`*-domain`). What stands there is a start, not a proof: most of it was made outside the app.
2. The test runs in the app where it is built (`D:\App`) with its own test workspace (`D:\App test workspace`), never in the copy the owner uses (`D:\Video app`). One kind of video = one project there; another try of the same kind = another VIDEO in it, never another project. Footage goes into the workspace's `Footage`. Other people's videos and stills lie in the app's memory only (`C:\Users\<name>\.video-app\building\test-domain\<run>\`), never in the app's folder or in git. Where this text says `cache/`, that folder is meant.
3. A page that asks "are you a bot", a sign-in, a captcha: stop there, do not go around it. Take another source, or work from a written shot table and say that no picture was seen. (M: all four YouTube references were refused that way; "7 of 10" was then only against a written table.)
4. Make `research/domains/<domain>/` with `PROGRESS.md`, `MAP.md`, `REPORT.md`. Write the first lines of the report now: the limit can come any hour.
5. `python engine/safe.py`: who works on this PC. Voices: Google's daily limit for a voice resets at 15:00 here; speak all approved scripts early in the day.

## 3. The map of the domain (`MAP.md`, one page)

List every kind you can name in the field. The topic does not make a kind (a cook and an engraver need the same edit, M). These five questions do:

| Kind | Where does the picture come from? | Who speaks? | What carries the story: words, hands, what is seen, numbers? | What is a silence: dead, work, or the point? | What must be MADE NEW because the picture lacks it? |
|---|---|---|---|---|---|

- Choose kinds that differ in at least two columns. Two neighbours teach you one thing twice.
- Prefer kinds he gave a reference or footage for. Say in one line why the others were left out.
- More references than the size has kinds: keep the two that differ most in the table; the others stay in the map as "known, not tested".
- For each chosen kind: one reference (3 or 4 are better, to see what stays the same), one topic or one set of footage for each video, and one sentence "it is right when ...".
- With several references: watch them all, build from the one nearest to the wish, and use the others to see which numbers stay the same.

## 4. One kind: from the reference to a workflow in the app

Everything happens in the owner's own app as real projects (a test copy only if he asks for one). You click through `hands.py` beside this file, never make a part of the video yourself:

```
python .claude/skills/test-domain/hands.py            # prints every command
hands.py serve                                        # only if no app is running
hands.py watch <reference.mp4> cache/watch/<name>     # the app watches it
hands.py read cache/watch/<name>                      # what it understood, its questions
hands.py build "<project>" cache/watch/<name> '{"footage": "..."}'
hands.py agents "<project>"                           # check the split
```

Use Git Bash for these (PowerShell breaks the quotes of the answers). `H` below = `python .claude/skills/test-domain/hands.py`.
The order: `watch` and `read` first, they tell which road the reference gets; then the new road if one is needed; only then `build`.

**Check the split before you make a video.** The owner's rule: agents are split by what relies on what, one for each sort of judgement (animation, subtitles, effects...), never one that does everything.
The builder has three roads today:

| The reference is | What comes out |
|---|---|
| a game the app films itself, a narrator nobody sees | split: 16 agents and tools (`engine/build_split.py`) |
| one person talks and things are drawn, and nobody will be filmed | split: 18 (`engine/build_studio.py`) |
| **anything else, also all raw footage** | **the old road**: Writer, Chooser, Drawer. Not split, no change logs, and the film is cut WITHOUT the sound of the footage |

So a new kind usually needs **its own road first**, and that is part of the test, not a failure of it:
- `engine/build_<kind>.py`: a list of parts, each with what it reads and what it gives; the order follows by code. Model: the two files above, and the line that calls them in `build_from_reference.py` (`shape`).
- `engine/kinds/<kind>/*.md`: one short order for each agent. Good knowledge from older skills of this field goes in here.
- `engine/flow_tools_<kind>.py`: the code tools (cut, place, film, measure). Look first for a kit that exists (`research/raw to short/kit`, `research/kinds by skill`).
- `tools/test_<kind>.py`: a free check. Then `python tools/check_all.py flow` stays green. Small edits in shared engine files, never a rewrite. New code counts after the app was started again (question 6).
- Write down the minutes this road took. Nobody has that number yet, and it is the true price of "something new".

**The parts most kinds need**, in the order they rely on each other: words (writer, or chooser of what was said) -> voice or the speaker's own sound -> the second of every word -> plan, moment by moment -> material (places, things, clips) -> picture (animator) -> stills and a stills checker -> film -> effects -> subtitles -> music -> cut -> final reviewer with watchers.

**Change logs.** Whoever puts something on the picture hands on, beside the work, what stands where and when: `Shot 5 | 213-245 | cake (main) x20-70 y30-62 | his face x15-35 y20-28`. The agent says only what it alone knows (the main thing, what nobody may cover); **code measures the places and code checks the next agent against them**. Each agent begins with "Received: ..." and may refuse what it cannot build on.
Why code (M, 64 runs, pictures in which something was covered): measured and checked 0; measured, no check 18; stills instead 34; no log 90; the agent's own words **201**. A log in words is worse than none.

## 5. The same workflow makes video 1, 2, 3

```
hands.py new "<project>" "<title>"      hands.py give <video> wish "<topic>"      hands.py givefile <video> footage <file>
hands.py run <video>    hands.py follow <video>    hands.py look <video> script    hands.py yes <video> script
hands.py note <video> <thing> "<words>" [always]    hands.py go_on <video> <agent>    hands.py row <video>
```
`wish`, `footage`, `script` are examples: the real names of the things stand in `hands.py agents`, and differ from road to road.
At a stop you say yes when a viewer would not stumble; a middling script may pass, and you write that down. You do not polish it: the workflow is tested, not you.

- Video 1: look at every resource as it comes. Give notes as a user would, one wish a note, in plain words. A wish for all videos gets `always`.
- Video 2 and 3: new topics, the same workflow. Do not help it. What you must say again is a finding.
- **Look at the stills yourself** before the film is made, and at two pictures a second of every cut.
- "Done with your note" is not proof (M: the app said it while nothing had changed). Compare the thing before and after.
- A fault in the app: repair it or build over it, with a free check, write it down, go on. Do not only list it.
- While the result is still wrong, dearer models and retries are fine. Making it cheaper starts when the videos are alike.
- After the usage limit: start the app if needed, `state`, then `go_on` for each agent that stopped. A stopped run needs `run`.

**For every video, into the report** (`hands.py row` gives the first four; "minutes" are minutes of work, waiting for a yes not counted): minutes and credits per agent; tokens; notes; rounds (who sent what back, who asked whom); credits **to the first cut without the reviewer** (the only fair number between videos); what each agent handed to whom and what was bent on the way.

## 6. Three different judgements, never mixed

| | Who says it | How |
|---|---|---|
| **Consistent**: the same feeling as the videos before | code | length of a shot, speed of the camera, words a minute, place and size of the subtitles, light, strength of colour, effects and sounds in ten seconds. Video 1 has no such number. Which numbers MAKE the feeling differs by kind: name them per kind. How far a number may lie off is still a guess in the code. For any film: `research/inside the app/one time/measure.py` |
| **Approved**: what the user expected | the final reviewer (Opus) with watchers (Haiku) | Opus sees two pictures a second and names 3 to 7 moments with one exact question each; a Haiku looks at twelve pictures of that moment. (M: all watchers of one video cost 1 to 11 credits, and saw what no still had shown: the cube stayed in the air when he jumped.) Always against the reference; say if that was pictures or only a table |
| **Checked for movement and sound** | code and you, then the owner | below |

A video can be 100% consistent and only 7 of 10 (M: video 3).

**A video is finished when all four hold:** (1) a film at a path that opens; (2) the reviewer says "yes", or three cuts were made and the last verdict is written down as it is; (3) movement and sound were checked as below; (4) its row and its files stand in the report. "Finished" is not "good".
Video 2 is compared with one earlier video only, so its number for consistency says little; from video 3 on it counts.

**Movement and sound, before anything is called finished:**
1. Movement: strips of twelve neighbouring pictures at each moment that moves; code looks over all pictures for jumps, empty shots, things that pop in, standing pictures.
2. Sound: loudness and peak measured; a transcript of the FINISHED film compared with the script, word for word; the second of some words compared with the picture they belong to; no hole and no double voice at the cuts. Raw footage: is the speaker's own sound still there? Nobody speaks: no transcript; then the sound of the place must run through without holes, and a watcher says from the strips what happens, to be compared with the plan.
3. Then write "checked by strips and numbers; nobody has watched it move or listened". Only the owner can take that sentence away. Nobody makes a sound for a test: voices only by the app's voice tool.

## 7. Several ways: run them side by side

Only for a question whose answer changes the domain skill ("one agent or two?", "Haiku or Sonnet for this job?").
- The same input, the same checks, and **the same number of improvements for every way**. (M, the mistake: one way was improved three times, the others never. In the fair pair its lead was small.)
- At least 4 to 6 runs a box, better 10. One film a way says nothing. 5 against 8 of 10 can be chance.
- Whoever judges does not know who made it. Numbers first, then stills you look at. **When they disagree, the stills win.** (M: 27 facts right, and the figure hid the thing the shot was about.)
- Say in the report what was fair and what was not.

What the first day found, to be tested again in your field and not simply believed:
- Several workers inside one agent: each owns one table with names agreed on before, code joins them. Never let workers retell the plan to each other: numbers survive, their meaning does not.
- Parts that share neither place nor time (subtitles, cuts) work side by side; parts that rely on each other work one after the other.
- A manager who only passes on orders cost ten times as much and was no better.

## 8. Cost: one change at a time, on the same video

1. First ask where the money goes (`hands.py row`). M: the Animator was 43 to 55% of every Minecraft video.
2. Change ONE thing, run the same job of the same video again, compare credits, faults found by code, faults found by the checker, and the stills. Keep it only if the stills hold.
3. Say what the change did NOT do.

| Tried on the first day | Credits | Kept? |
|---|---|---|
| Haiku mends what code found in the first write | mending 207 -> 8 | yes |
| Haiku corrects shots instead of Sonnet | 369 -> 32, as many faults left | yes, for small corrections |
| Haiku WRITES all shots | 507 -> 57, but 8 grave faults | no |
| First table Sonnet, the rest Haiku, code joins | 507 -> 280, things became slabs | no, not where things are built |
| Effects see one page instead of 25 strips; reviewer reads less; subtitles, music, voice order on Haiku | 645 -> 319, same verdict | yes |
| Effort low, thinking off or limited (Sonnet) | no saving | no: these settings did nothing |
| A Sonnet above cheap workers | reads a table 7 to 8, reads the work 14 to 19; not better | read a table, if at all |

- **Experience comes before cheaper models.** Rules from notes, with a number wherever one is possible, and the last approved works. M: in two of three test series the price of a video fell to about half and notes from 5 or 6 to 0 or 1; in the third only the notes fell. That was with texts and tables and a played user, not with films. In the real films it was not switched on.
- Four fifths of a correction's price was thinking, so fewer rounds and fewer shots asked save more than shorter reading.
- The price to the first cut without the reviewer, four Minecraft videos: 3.30, 4.33, 2.75, 1.86 dollars. It did not fall by itself: it fell when these changes were laid in.
- Cheaper models take over job by job: placing and lists early, taste (which sentences stay) perhaps never.

## 9. While it runs, and how it ends

**Progress**, one line for each finished thing in `PROGRESS.md`: `HH:MM | what is done | the number or file that shows it | what broke`. To the owner: a short plain line when a kind begins, when a video is cut (with the file), when something stops the run. Films go to his phone with the session's tool for sending files, if there is one; if not, give the full path. No question inside such a line.

**Helpers.** A lead gets one kind, its own folder, and this file. It starts no helpers of its own. A shared file of the engine belongs to one lead at a time. Close only programs you started, by their process id. One game or film at a time unless `engine/safe.py` allows more; memory under 80%.

**The report, `REPORT.md`, at most 150 lines, ONE road, not a list of jobs:**
1. One sentence: what a stranger who brings this kind of footage gets from the app today.
2. The films: one line and one picture each.
3. The road from what came in to what came out, once for the domain; where the kinds part ways, say so there.
4. A table: kind x video: minutes, credits to the first cut and in all, notes, rounds, consistent, approved.
5. What broke, and what was repaired.
6. What is fair, what is chance, what nobody has seen.
7. **Only the owner can decide**: at most 7 lines, each with your default.

**Then the domain skill:**
1. Write `.claude/skills/<domain>-domain/SKILL.md` by `DOMAIN SKILL OUTLINE.md`, only from the results of the run. A sentence that rests on one kind says which.
2. Test it once: one fresh cheap helper (Sonnet) that knows nothing gets ONLY that skill and one ordinary wish for a kind of this field, and must say how it would start. It passes when it (a) names the right kind or says it is a new one, (b) starts with the right first step, (c) splits by what relies on what, with change logs checked by code, (d) does not take a guess for a fact, (e) does not promise what the app lacks. Give it also one wish that was NOT tested.
3. Where it goes wrong the skill is unclear: repair that place, and test that place with another fresh helper.
4. A kind without a film gets one line in the domain skill, "known, not tested, because ...", and no advice.
5. Commit only your own files, by name, on the branch that is checked out; push as `CLAUDE.md` says.

## 10. Never claim
- that something looks good, without stills you looked at; that it moves well, when nobody watched it;
- that the sound is good: only what was measured;
- "done", without a film at a path that opens; "0 faults", when you mean "code found none of what it looks for";
- that it matches the reference, when only a table of it was read;
- that the workflow got cheaper, when the later video simply had fewer rounds or stopped earlier;
- a rule for the whole domain from one kind; a yes of the owner that was yours.

## 11. Wrong turns of the first day (do not repeat)
- Tests outside the app on made-up jobs: the owner called that work very bad. A result only counts if the app made it.
- The played user wrote six notes whatever he got, so the price could never fall. A played user writes only what would spoil the video.
- Things that must move were built in as fixed scenery. The Animator refused them, because he was allowed to: let agents refuse early.
- The game stood in its pause menu for 31 minutes and helpers went on asking and paying. Look at the first picture of every filming.
- Land was moved while video 3 already stood on it: 300 credits. Do not change shared code under a running video.
- A checker sent back what was meant to be so (a white flash). The checker must read the plan.
- A planner asked for what the pieces cannot do. Give it the list of what they can do: the plan got much better for the same 9 credits.
