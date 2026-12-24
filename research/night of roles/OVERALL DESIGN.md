# The overall design: how the app makes a video with cheap workers (24 December 2026, 21:17)

## 1. For the owner, in 20 lines
1. A strong agent makes the workflow once from a reference. After that, cheap workers make each video.
2. The **designer** looks at the reference and leaves the workflow: the agents, the look, the rules, what must be drawn once.
3. The **leader** (your orchestrator) reads the script once and names which agent works at which moment. An agent it does not name costs nothing.
4. A new or uneven kind: Opus leads, every time. That is your rule. A consistent kind: Sonnet may lead.
5. You watched four videos of one script, led by Opus or Sonnet: "all videos feel like the same to me". Sonnet's cost 9 to 10.5 cents, Opus's 12 to 15.
6. Haiku does the small choices: which word, which drawing, what happens on it. All of it together costs 1 to 3 cents a video.
7. Haiku does not invent the picture and does not draw from nothing. Sonnet draws a thing once; code moves it.
8. Code works out every size, place and second, looks at every frame, and repairs what it can. The double "thick" is now found by code, not by a reviewer.
9. No cuts: one drawn thing can live through the whole video. Then place and speed carry over by themselves.
10. Passing hard decisions up to Opus (your designs) did not pay in the app: 20 to 22 cents, against 15 for Opus doing it all.
11. Reason: Opus read its whole long instructions again for a few lines. With a short order: 13 to 15 cents, worked out and not run. Still dearer than Sonnet alone.
12. Sonnet does not know by itself what it cannot do. It has to be told, from tests, as you said.
13. The second check on a Sonnet leader is therefore code every time, and one last look by a strong model where there is a story.
14. One minute, models only: words 8 to 29 cents (36 to 53 the first time with a carried thing), your example's kind about 14, an explainer about 25, Among Us 19 the first time and then about 1.
15. That is far under 2 dollars. It leaves out the voice, the script in most cases, and the designing work done by the helpers.
16. A small note costs a tenth of a cent or less and 2 to 15 seconds, plus 1 to 4 minutes to make the film again. A new idea or drawing: 3 to 5 cents.
17. Cheap fixing is not yet safe fixing: in one test of 72 changes only 43 came out right.
18. The biggest thing missing in the app: the tools (cut, split, check, build, film) exist per kind, not in one general form. So a new design is a drawing on paper until someone writes them.
19. No workflow made with the designer skill has produced a video yet. Six designs exist on paper.
20. You have judged a few words videos by eye. Everything else was judged by helpers from still pictures. Nobody has judged any sound.

---
**Marks.** (M: report) = measured there. (S: report) = a helper's eye on stills there. (W) = your word. (C) = worked out here from measured numbers, not run. (G) = guess.
"Night" reports are under `research/night of roles/`, "day" reports under `research/workers by role/`. Prices are API prices. In the app 1000 credits = 1 dollar.
Most numbers rest on one or two runs: trust the order of size.

## 2. The seats
| Seat | What it does | Model, and when another | Reads | Gives | Costs | Your eyes | Still a guess |
|---|---|---|---|---|---|---|---|
| **Designer** | from a reference to a workflow, once per kind | Opus (W: a new kind is Opus's) | stills with seconds, the spoken words with seconds | look, catalogue, rules for the leader, the workflow file, list of what to draw, the design | 4 to 7 min and 130,000 to 175,000 tokens a design; dollars not counted (M: designer SKILL). At least about $0.50 to $0.70 on Opus if every token is paid once (C). A test on paper with a strange text $0.06 to $0.09, once $0.25 (M: trials' ledgers) | nothing yet | that its design gives a good video |
| **Leader** (orchestrator) | cuts the script into moments, has the idea of each, names the agents | Opus for a new or uneven kind; Sonnet for a consistent one (W) | rules of the kind, one line per agent, the look, the numbered script | one short line per call of an agent | plan in the app: Opus $0.130, Opus with a short order $0.092, Sonnet $0.074 (M: in the app). Outside: Opus $0.031 to $0.114, Sonnet $0.030 to $0.065 | "all videos feel like the same to me. I think it is a good sign tho." (four leaders, one script) | that this holds for a second script or kind |
| **Carried thing** | one object that lives through the whole film (sheet, block, column) | Opus names it, Sonnet draws it once, one Haiku sets its states, code moves it | the leader's lines about it | one drawing that covers all screens | drawing $0.21 once, Haiku $0.004 to $0.008 a video (M: words D) | none on this version. About yesterday's, made by hand: "the first one animation is better also" | that it is as good as yesterday's; the helper says it is not (S: words D) |
| **Drawer** | the small pictures of one video, with their states | Sonnet, one call for all of them. Not Haiku from nothing | name, states in order, when and where | drawings with settings, kept in the library | about 2 cents a drawing, 7 to 10 cents a 32 s video (M: the drawer) | none on these. Why he wants them: pictures "like the outer space, a block next to the folding page ... That was what I want." | abstract subjects ("trust"); reuse after ten videos |
| **Cheap workers, one per layer** | one thing each through the whole video: key word, lines, colour, movement, which drawing | Haiku | the leader's lines for them, a closed list of choices | a small table | all of them with reviewers: 1.6 to 2.8 cents a video in the app (M: in the app); 1.2 to 2.5 outside (M: words A, B) | seen only as part of the whole video | the best number of layers |
| **Reviewer inside an agent** | holds one table against the leader's lines | Haiku | one order, one table | yes, or the line that failed | a third of the Haiku money (M: words A) | "the reviewer (if there is) didnt do its job good" | whether it earns its place where code checks well |
| **Code that works out numbers** | sizes, places, seconds, joins, counting | no model | the tables, the seconds of the words | the finished score of the video | nothing in credits; seconds of the PC | - | - |
| **Code that checks every frame** | words twice, words on words, empty screens, jumps; repairs or names the worker | no model | what is drawn at each moment | faults, repairs, at most two rounds back | nothing in credits | he found the double "thick" before any check did | one general list for all kinds (being tried: the stage) |
| **Last judge of sense** | does the story hold, does each picture mean what is said | Opus, one look at stills | a sheet of stills, the script | faults in words | $0.04, 15 s (M: Among Us wave 3) | none | how often it is needed |
| **Library** | drawings, grey objects, music, sounds, fonts | code finds; Haiku can look up | plain words | a file and its card | a look-up $0.0004 (M: the drawer); a grey object 2 to 5 s of the PC, no model (M: objects 2) | none on the objects | that it fills up: unlike subjects shared 0 of 4 drawings |
| **Footage tools** | where the face is; the speaker cut out | code with small ready models | the footage | face place per half second; see-through pictures | no credits; 1.5 to 2.5 min of PC a video minute at full size, only the parts needed (M: tools for the speaker) | none | moving hands; not joined to the pieces yet |

How the seats differ from each other:
- A **piece** belongs to the kind (a card, a list that ticks) and is drawn once per workflow. A **drawing** belongs to a subject (a bee, a jar) and is needed again for each new subject.
- An **ability** in the leader's list is not always an agent. Many are only code with settings. (M: designer trials A, B, E)
- The library now holds 40 object cards, 28 music cards and 60 sound cards (counted in `resources/cards/`). Nobody has listened to the sounds (`resources/README.md`).

## 3. The connections
| Connection | What the tests say | State |
|---|---|---|
| **An agent works only when the leader names it** (W) | It works: 12 of 22 agents worked in the example kind, 10 cost nothing (M: example kind). With a small list nearly all are called: 18 of 27 (M: words A). In the app each still needs its own box, order and table: 33 resources for 10 workers (M: in the app) | proven in tests, clumsy in the app |
| **The handover is data with speed, not pictures** (W) | Fixed by hand between screens, code still found a word jumping 216 points (M: words A), and one plan did not join at all and was thrown away, $0.11 (M: words C). With one carried thing there is nothing to hand over: one drawing runs through all screens and code keeps place and speed (M: words D) | carried thing first; data between neighbours only where nothing is carried. In the app the handover lines go nowhere (M: in the app) |
| **A reviewer checks the agent against its assignment** (W) | Good at clear rules in a table: 94 to 100% of planted faults (M: haiku lab). Blind to time and pictures: a word drawn twice for 242 frames passed (M: words A). It never refused a weak idea (M: example kind) | keep it for rules only words can say; code for the rest |
| **A fix finds its one worker and changes only what the note names** | Outside the app: one Haiku reads the note, one table changes, a tenth of a cent or less, 2 to 15 s (M: words A, B, C, D). First tries often failed: "third moment" was read as screen 9 (M: words A). In the app a note on the finished video is refused; you must pick the table yourself (M: in the app) | works in tests, missing in the app |
| **The rules of the kind, written once, so a cheaper leader can plan** | Written once by Opus: $0.04 to $0.10 (M: words A, B, C, example kind). Outside the app a Sonnet plan with it cost 35 to 55% less than an Opus plan (M: orchestrator skill). In the app, given ON TOP of the long instructions, it cost more: 105 against 90 credits (M: in the app) | give it instead of the long instructions, not beside them (G, not run) |
| **Passing a decision up** (W, three designs) | see below | none paid in the app |

**Your three designs, with numbers** (whole video in the app in credits; planning only outside the app)
| Design | In the app | Outside, one plan | Of Opus's 35 better choices, got back |
|---|---|---|---|
| Opus alone, long instructions | 149 | $0.102 | 35 |
| Opus alone, short order | 120 | not run | - |
| Sonnet alone | 90 | $0.061 (with the rules) | 0 |
| Opus takes what Sonnet is weak at, Sonnet does the rest | 222 | $0.082 | 11 |
| A Sonnet gives each decision to Opus or to another Sonnet | 214 (197 without the list of its limits) | $0.116 ($0.092) | 5 (0) |
| One Sonnet does it all and passes up what it cannot do | 224 (107 without the list: it passed up nothing) | $0.082 ($0.055) | 2 (1) |
| Extra: Sonnet plans, Opus checks every line | 217 | $0.106 | 3, and it undid 10 good ones |

(M: in the app; example kind.) Why none paid in the app:
- A call remembers nothing. The second Opus call read the whole instructions again: 84 credits, against 15 for the same question with a short order (M: in the app).
- The app also pays each time to store that text for a later call that never comes (M: in the app).
- With short second calls the last two of your designs would cost about 145 and 130 (C, in the app). Still not under Opus with a short order (120) or Sonnet (90).
- Shown Sonnet's plan, Opus mostly agrees with it (M: example kind).
- Outside the app two of the designs were about 2 cents cheaper than Opus alone, but still dearer than Sonnet alone. So the two reports do not say quite the same.

## 4. The path of one video
### A NEW kind, from a reference
1. You give the reference and say "mine" or "admired". No approval in between (W: directions/BRIEF).
2. Code takes stills and the seconds of the words. Looking at sound is not possible today.
3. **Designer (Opus)** writes the workflow, the look, the rules, the list of pieces. 4 to 7 minutes. **Paid once.**
4. A Sonnet plans a strange text from those papers only. Where it gets stuck, the designer mends. **Paid once**, 6 to 9 cents in five trials, 25 in the sixth (trials' ledgers). It found holes in all of the first five designs (M: designer SKILL).
5. **Sonnet** draws the pieces the first video needs. **Paid once**, about 2 to 3 cents a piece (M: the drawer; for other kinds G).
6. The missing tools are written. Today a helper does this by hand, and it is the largest work of all. **Paid once per kind** until general tools exist.
7. You give the script (or footage, or a table). **Opus leads**, because the kind is new (W).
8. Subject drawings: library first, then one Sonnet call.
9. Haiku workers side by side, code joins, checks and repairs. Film.
10. One sheet of stills, one last look by Opus. You watch. Your notes go to the worker, and into the rules only if you say so or the same fault comes back.

Steps 1 to 4 were done on paper; steps 7 to 9 ran for kinds that helpers built by hand. **The whole road was never walked in one go.**

### The TENTH video of a consistent kind
1. You give the script. Code cuts it into numbered pieces.
2. **Sonnet leads.** 7 to 8 cents in the app, 3 to 7 outside.
3. Library first. New drawings only where a state is missing: 0 to 2 cents if the subject is near an old one (G), 7 to 10 cents if it is new (M: the drawer).
4. Haiku workers and reviewers: 1 to 3 cents. Code checks every frame.
5. Film: 60 to 80 s for words, 2 to 4 min with a carried thing or the example's kind, plus waiting for the PC's one place for heavy work.
6. **Total for about 46 s of words: 9 cents measured in the app** with drawings already there (M: in the app, Sonnet row). With new drawings about 16 to 19 cents (C).
7. On the clock: about 1 to 1.5 minutes of models, then the film.

What a fix costs:
| Your note | Who works | Cost | Time before the film is made again |
|---|---|---|---|
| "this word should be the big one", "calmer", "warmer" | one Haiku, code | $0.0002 to $0.0011 | 2 to 15 s (M: words A to D) |
| "keep it on longer" | one Haiku, code | $0.0005 | 4 s (M: the drawer) |
| "I don't like this drawing" | Haiku, then Sonnet redraws | $0.034 | 23 s (M: the drawer) |
| "another idea for this moment" | Haiku, then Opus for that one moment | $0.052; about a third with a short order (G) | 29 s (M: example kind); the new idea was weak (S) |
Today the whole film is made again for each fix. Making only the changed seconds is not built.

## 5. The money, per minute of video
| | Words on screen | Your example's kind | Explainer with new drawings | Among Us, look drawn once |
|---|---|---|---|---|
| Leader | Opus $0.12 to $0.17 in the app (C); Sonnet $0.10 (C) | Opus $0.127 | none: one Sonnet makes it | none: one Haiku writes it |
| Haiku workers and reviewers | $0.02 to $0.04 (C) | $0.009 | $0 | about $0.012 |
| New drawings | $0.14 to $0.19 (C); a carried thing $0.27 to $0.45 (C) | none (objects by code) | inside the $0.25 to $0.27 | $0.18, first video only |
| **First video** | **$0.22 to $0.29** (new drawings, M); **$0.36 to $0.53** (carried thing, C) | **$0.14**, or $0.26 with its rules written (C) | **$0.25 to $0.27** in the app's fixed form; $0.43 to $0.50 free | **$0.19 to $0.21** |
| **A later video** | $0.12 in the app with Sonnet; $0.08 to $0.09 outside; add drawings if the subject is new | about $0.08 with Sonnet (C, not run) | the same again: each subject is drawn new | **about $0.012**; $0.05 with Opus's last look (C) |
| Against under $2, hoped $1 | under | under | under | under |
| Report | in the app; words A, D; the drawer | example kind | day: explainer wave 2, sonnet makes haiku fixes | day: Among Us wave 2 and 3 |

On your goal: the afternoon's brief says under 3 dollars, hoped 1. Tonight you said under 2. Both are met by these numbers.

**What these numbers leave out:**
- **The designing work.** None of the figures includes the helpers' own work (code, pieces, checks, looking). One helper guessed $0.25 for its writing alone (words A), others "many times a video's price" (words B, D). In the app this must be paid once per kind; how much is **unknown**.
- **The voice**, everywhere. The **script** too, except Among Us, where Haiku writes the story.
- **Failed tries.** All model calls of the example kind's tests came to $2.68 and the drawer's to $1.28, not only the good runs.
- Older whole videos inside the app, with script, voice and judges, cost about $1.14 a minute for words and about $22 for an explainer (M: ENGINE PLAN). Not the same work, so not "10 times cheaper".

**The leader's share** (you look at the share, not only the sum): Opus 87% of the video's price in the app, Sonnet 82% (C); Opus 94% in the example kind (M). A cheaper leader made the sum smaller, not the share. Only new drawings change it: then the plan is about a third (M: the drawer).

## 6. What the app lacks, in order of how much it blocks
"Alone" = can be built without deciding anything else. Sizes are the reports' or mine (G).
| # | Missing | What it blocks | Size | Alone? |
|---|---|---|---|---|
| 1 | **General tools**: cut the script, split the plan, check, build, film. The voice maker exists; the others only per kind | every new design stays paper (M: designer trials) | large | cutting and splitting: yes. Checking, building and filming need ONE form for drawings: see 9 |
| 2 | **A team in one box**: workers with their own table, code names the faulty one, two tries | cheap workers without 33 boxes on the drawing | medium | yes (ENGINE PLAN steps 4, 5) |
| 3 | **"Only if named"**: a mark on an agent, and shown as passed over | the leader's choice. Then a shelf of 50 agents outside the drawing | mark small, shelf large | yes |
| 4 | **A note finds its worker**: from a second of the film to the table; only allowed rows change | your notes on the finished video | medium | yes, by name or second. By clicking a thing: no, needs 9 |
| 5 | **A thing made once per project**: rules, look, pieces, kept and reused | the tenth video being cheap | medium | yes |
| 6 | **Short calls**: no paid storing on one-answer calls; the same text for a crew paid once; a short order for a second call | money: most of a short Opus call | small to medium | yes |
| 7 | **The designer as a seat in the app**: take a reference, make stills, give the papers, open the workflow | today it runs outside the app | medium (G) | yes, but useless before 1 |
| 8 | **Footage tools and objects joined in**: face, cut-out, asking for an object by settings | your example's kind with a real person | medium (G) | yes |
| 9 | **One drawing program in the page, one table per worker** (choice A in FOUNDATION) | clicking a thing, watching without rendering, one form for 1 | large, 10 to 15 days (G) | **no: your decision** |
| 10 | Price per worker and per try; the finished film plays in the PC page | seeing what a video cost, giving notes by second | small | yes |
| 11 | The handover as a thing the app knows | flowing videos without a carried thing | medium | yes; less urgent since the carried thing |

Suggested first block, nothing in it needs your decision: 6, 3 (the mark), 2, 4, 10, and the cutting and splitting half of 1.
ENGINE PLAN guesses about two weeks of helper days for its twelve steps; that does not include the general tools.

## 7. What is not proven
- **Stills only.** Apart from what you watched, every "good" in these reports is a helper looking at still pictures. Movement, rhythm and easing were not judged.
- **What you have watched**, as far as your words are written down: yesterday's words video (you liked it best, as I read "the first one looks way better"), two new ones (one had the double "thick"), and the four of the same script from the app. No word of yours is recorded on: the carried paper, the seed, bees, loan, forget, the example kind, Among Us, the objects.
- **One run.** One script in the app, one plan per leader. Four Sonnet plans of the same script got the same decision right only 1 or 2 times in 4 (M: in the app). The order of the mixed designs could change with a second run.
- **"The same to me" is one script of one kind.** It does not say Sonnet can lead another.
- **Sound: nothing.** No voice, music or effect was judged. The example kind, the seed, bees, loan, forget and Among Us are silent.
- **The gap to your example.** The grey pages are about two thirds of the way, the footage parts a third (G: example kind). The speaker is a grey stand-in. No real person was put through it.
- **The designer.** Six designs on paper, none built, none filmed. An earlier way (before this skill) ran two workflows from real people's videos: "their kind of editing, weaker than theirs"; the app's own judge gave one 5 of 10 (directions/from a reference).
- **Fixes.** The explainer test: 43 of 72 right, by one helper's eye. "Move it left" was right 0 of 9, and code said nothing (day: sonnet makes haiku fixes). The few fixes on words videos worked, some at the second try.
- **"Code found no fault" is not "good".** It chose the wrong winner in most kinds (day: RESULTS).
- **The Among Us story** got 4 of 10 for its logic from Opus before AND after the added step, though the five named faults were gone (day: wave 3).

**Where two reports disagree** (not settled here):
| Question | One says | The other says |
|---|---|---|
| Is Sonnet weak at the picture idea? | Literal, the sentence's own words put on cards (words B, one script) | As good as Opus: 7 better, 8 worse, 6 same (example kind, four scripts); 17 of 19 the same (in the app) |
| May Sonnet lead words videos? | "Not yet" (words B) | Good enough to film (words A); you saw no difference (in the app) |
| What makes Opus dear? | What it writes, about 90% (words B, C) | What it reads, about 85% in a short second call (in the app). Both can be true: long plan, short call |
| Can Haiku draw? | Weakly from nothing (RESULTS); 1 good of 13 from ready parts (the drawer) | Well with an exact order, but the order costs as much as the drawing (the drawer) |
| Several Haiku or one? | Several looked best for words (ENGINE PLAN) | One did as well as six for Among Us (wave 2) |
| What does a drawing cost? | About 2 cents (the drawer) | 21 cents for the carried thing (words D): a larger thing with many forms |
| Who writes the rules of the kind? | The designer, before the first video (designer skill) | Opus, after the first video (orchestrator skill) |
| Is words A's v2 free of doubled words? | Yes, by its own check (words A) | A new check's working file lists nine places (the stage, no report yet; it may count a label beside its word) |

## 8. The decisions that are yours
| # | The decision | What the tests suggest | Without your answer |
|---|---|---|---|
| 1 | **When is a kind "consistent", so that Sonnet may lead?** | Not measured. One helper's guess: its rules are written, you accepted five videos, and the last three needed nothing from Opus | that guess; one weak video sends the next back to Opus |
| 2 | **Who checks a Sonnet leader?** You do not want it alone | Opus checking the plan cost more and undid good choices. Code found the time faults. Opus found faults of story | code on every video; one last Opus look (about 4 cents) for videos that tell a story, and for the first five of a kind |
| 3 | **Words videos: one thing living through the film, or several small drawings?** Please watch `words D carried/video v3.mp4` beside `the drawer/bees.mp4` | The carried thing is nearest to what you liked; about 21 cents to draw, against 7 to 10 | the leader chooses: carried if the story has such a thing, else small drawings |
| 4 | **Do you want to click a thing on the live picture?** That means the large rebuild (6, line 9) | It would also give the general tools one form. Try it on one kind first | not yet: notes go to a worker by name or second |
| 5 | **Which kind goes the whole new road first**, from reference to film? | Words on screen: you know it, and most parts exist. It proves less than a strange kind would | words on screen, with a subject nobody has seen, then a second kind |
| 6 | **Whose footage for your example's kind?** Without a real person it cannot come nearer | Face place and cut-out work on close pictures; dark clothes and fast hands are weak | it waits with the grey stand-in; the pages go on |
| 7 | **At what price should the app warn, and at what price stop?** | The ways in section 5 stay under 60 cents a minute, without voice and designing. The app already has a warning and a ceiling | a warning at $1 a minute, a stop at $2 |
| 8 | **Does a new drawing need your yes before it is kept for later videos?** | A drawing passed the code and stills showed it wrong, so somebody must look | no stop: kept when you accept the video, taken out when you complain |

## 9. Which reports were missing
Looked again at the end, at 21:17.
- `the stage/`: no report. Its code and a working list of faults over 14 results exist; only one line above uses it, marked.
- `designer skill/VERSIONS.md`: does not exist. Used instead: the three versions of the skill, trials A to F, and the paper tests' ledgers. Trial F (a map story) arrived while this was written; its second paper test was still running, and its lessons are not in the skill yet. Which model did the trials is not written there.
- `objects 2/REPORT.md`: arrived at 21:13, taken in.
- `tools for the speaker/`: only the report of 20:27; nothing yet from the finer cut-out.
- `words on screen`, `documentary` and the other kinds of the afternoon: used through `RESULTS` and `ENGINE PLAN`, not read again one by one.
