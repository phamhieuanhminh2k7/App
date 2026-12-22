# The Builder: an agent inside the app that learns a kind of video and builds its workflow (23 December 2026, night)

On paper. Nothing here is built. The owner's words: "there are no internal agents that help doing this work, that help
learning and building the workflows. And I want that agent. I don't know how that agent would look like." This is my
making it exact, from what tonight's eight uses really needed. It is for him to correct.

**In one line:** you name a kind of video and show one; the Builder watches it, takes it apart, draws the workflow on
the skill page, writes each agent's text, says which tools are missing, and after your yes makes a first small video with it.

**One example, so you can say at once if I see it wrong.** You type "short cuts from long podcasts, like this one" and
give a file. After some minutes you see: the video as a sheet of pictures, five lines of what the Builder thinks it is
made of, and "is this what you mean?". You say yes. Later a new project stands on the home page, as a draft: four
boxes, their texts, two stops for you, and a short list: "I can make this today with sound only. For the picture I
lack a tool that sees who speaks. Try it?" You say yes, and get a video.

This is what happened by hand tonight for the long talk cut, with Claude Code in the place of the Builder.

---

## 1. What it is

| | |
|---|---|
| **What** | One agent of the **app**, not of a project and not of a video. Its material is finished videos of others and the app's own list of what it can do. What it makes is a project. |
| **Why one** | The parts, the plugs and the agents' texts hang on one thought: what matters in this kind. Tonight one mind held each kind from the taking apart to the drawing, and it held. The dearer way not taken: a researcher, a designer and a writer, who would each learn the kind again. |
| **Why not a swarm** | It starts few helpers, and only where a second pair of eyes finds what one cannot: the cards, the simple reader, the tool writer. |
| **Where you talk to it** | A chat on the home page beside "new project"; later in the chat of the draft project. |
| **Model** | Opus 5.6 for the agent itself. |

## 2. What goes in

| Thing | Who gives it | Must it be there? |
|---|---|---|
| The kind, in your words | you | yes |
| One finished video you mean, as a file or a link; two are better | you | yes, one. It offers to look for one, and says that it is its choice, not yours |
| Material to try it on (a recording, a recipe, a topic) | you | only for the first test video |
| How you design: cheapest arrangement that works, few agents, stops where a mistake is still cheap | kept in its text once, from the workflow-builder skill | yes. (Not `USER.md`: that file is only for Claude talking with you) |
| What the app can do **today**: tools, kinds of things, kinds of agents | the app's own code, asked fresh each time | yes. Tonight a hand-written page was out of date and misled helpers |
| Workflows that exist already, with the tools they use | the app | better with. A cutter made for one kind may serve the next |

---

## 3. Its works, in order

| # | Work | Reads | Gives | Done by | Stop? |
|---|---|---|---|---|---|
| 1 | **Look.** The film becomes sheets of pictures, words with seconds, loud and quiet places | the video | sheets, words, measures | tools, no model | |
| 2 | **Say what it saw.** What is on the screen from the bottom up, by seconds; what it could not see or hear; how makers of such videos say they work | 1, web pages | the study: each line marked seen / read / my reasoning | the Builder; one Sonnet helper goes through the sheets of a long video | |
| 3 | **Say it back.** One sheet of pictures and five lines: "a video like this is made of ...; what matters most is ..." | 2 | one screen | the Builder | **STOP 1: is this the kind you mean?** |
| 4 | **Take it apart.** The things that must exist, and what each is made from, down to what only you or the world can give | 2, your answer | list of parts; the brief | the Builder | |
| 5 | **Cards.** Each maker says what he needs, gives, assumes, must not see, and what he does when it cannot be done | the brief only | about 12 to 18 cards | 3 helpers side by side: Sonnet for two groups, Opus for the group that holds the story | |
| 6 | **Attach and fold.** Needs to gives; what is missing, double or in a circle; few agents, each with its reason | 4, 5 | the workflow as data | the Builder; **code** checks that every thing has a maker and a reader and nothing waits for itself | |
| 7 | **Walk.** One video with three real faults; late changes; mend the drawing | 6 | the mended drawing | the Builder | |
| 8 | **The simple reader.** Reads only the drawing, asks everything it does not understand | 6 after the walk | questions = holes | one Haiku helper; then back to 6 and 7, twice at most | |
| 9 | **Hold it against the app.** What runs today, what lacks a tool, what the logic cannot say; **the smallest form that still gives a whole video** | 7, 8, the app's own list | the small form, the tool list, what you must give | the Builder and code | |
| 10 | **Put it on the skill page** as a draft project, with every agent's text, the exact form of each list and its checks | 9 | a draft project | the Builder; code refuses a drawing the app cannot hold | **STOP 2: you look at the drawing, change it, and say yes to the test and to the tools** |
| 11 | **Write the missing tools**, one at a time, each tried on a small case first | the tool list | code in a **separate copy** of the app | a helper on Opus that may write code | |
| 12 | **Make one video** in that copy; read what happened; mend texts and lists once or twice (tonight L needed three runs) | the draft, your material | a video, and "what really happened" | the draft's own agents; the Builder reads the record | **STOP 3: you watch the video** |
| 13 | **Hand over.** Your yes makes the draft a project. From then on the Learner looks after it | 12 | the project, with its study and its open points | code | |

**Side by side:** the three card helpers; two videos in works 1 and 2; tools that do not touch the same file.
Everything else waits for the one before. **Several kinds at once** is fine for works 1 to 10. Trying (12) goes one at
a time: one heavy job on the PC.

### The three stops, and why no more

| Stop | What you judge | What a wrong yes costs |
|---|---|---|
| 1. The kind | pictures and five lines, half a minute | everything after it, for another kind than you meant |
| 2. The drawing | the boxes on the page you know; what you must give; what is missing | tools written for nothing: the dearest work after the test itself |
| 3. The video | by watching | nothing more is made; your notes go to the agents of the draft |

It does **not** stop for the study (long to read), the cards or the list of parts. It does **not** ask you to pick
the story of the test video. If you are away, it goes up to stop 2 with its own reading of the kind, marks it "not
confirmed", and writes no code.

---

## 4. The helpers it starts

| Helper | Model | How many | Sees | Must not see |
|---|---|---|---|---|
| Watcher, for long videos | Sonnet 5.6 | 0 to 2 | the sheets of its part | |
| Card makers | Sonnet 5.6, one on Opus 5.6 | 3 | the brief | each other's cards |
| Simple reader | Haiku | 1, at most twice | the drawing | the study, the reasons |
| Tool writer | Opus 5.6 | 1 per tool | the tool's order, the app's code | |
| Second reader of the test video | Opus 5.6 | 1 | the video as sheets and the drawing's promises | the agents' own reports |

The last one comes from tonight: the worst fault of the data story was found by a second reader, not by its maker.

---

## 5. Which tools it needs that the app lacks

| # | Tool | What it does for the Builder | Who else needs it | Size (guess) |
|---|---|---|---|---|
| 1 | **Watching: film to picture sheets** | a file in; pictures by second and at every change, laid on sheets with the second on each. Closer pictures on order, for a movement | **all eight kinds**: strips, stills, check pictures | small for a file |
| 2 | **Sheets handed to an agent** as a thing | the study needs eyes | seven of the eight | medium |
| 3 | **Words of any film or sound** with seconds, on this PC | the words of the example | five of the eight | small to medium; begun tonight |
| 4 | **"What can you do?" asked of the app's own code** | work 9 | the skill page | small: the engine can already list its tools |
| 5 | **From the drawing's data to a draft project** | work 10 | | small: tonight's first run did it by a script, through the app's own door for new skills |
| 6 | **Checks on a drawing**: maker, reader, circle, texts there | works 6 and 10 | every use of the skill | small: written eight times tonight; the engine checks part of it |
| 7 | **A copy of the app to try in** | works 11 and 12 never touch your projects | | small: tonight's runs each had one, by a script |
| 8 | **Reading the web** | how makers say they work | five of the eight | medium |
| 9 | **A safe way to add a tool** | written and tried in the copy; joined to your app only after your yes; can be taken out again | | medium to large, the hardest one |

**About links.** YouTube refused two helpers tonight ("sign in to confirm you're not a bot"). The sheets of eleven
videos were taken from a normal browser window instead. A small program for that lies in `tools/watch.mjs`; I did not see
proof that it works. The Builder should not try to get past a refusal. If the page does not simply play, it asks you for
a file or another video.

---

## 6. What it costs

**Measured tonight**

| What | Number |
|---|---|
| From the finished study to the finished workflow file, by one helper with three card makers | 4 to 6 minutes in seven kinds; 18 in L, which waited for the hand-made video |
| The 26 card files together | about 206,000 letters |
| Runs in the app, long talk cut (4 agents) | 300, 403 and 427 credits, 73 to 107 seconds each. The words had been made before (about 7 minutes for 40 minutes of talk) and are not in these times. One note on a finished one: 598 credits |
| First run in the app, 2D animation (4 agents) | 2,695 credits, under 10 minutes; 1,977 of them for the agent that animates. Its reviewer sent work back once by itself |
| A whole Among Us video, for comparison | 9,021 credits |

**For the Builder itself: a guess.** Nobody has measured it, because tonight the work was done in Claude Code.

| Part | Credits (guess) | Time (guess) |
|---|---|---|
| Works 1 to 3 (look, study, say back) | 300 to 800 | 5 to 15 minutes |
| Works 4 to 10 (parts to draft project) | 1,000 to 3,000 | 10 to 20 minutes |
| Work 11, per tool | 500 to 3,000 | 10 to 40 minutes |
| Work 12, test video | what that kind costs: 300 to 9,000 | minutes to an hour |

So a drawn workflow is perhaps 1.50 to 4 dollars, and the tools and the test are the dearer half. The first three real
uses should be measured; after that the app's own "expected credits" can show it.

---

## 7. How it differs from the Learner

| | The Builder | The Learner (`research/breakdown/THE LEARNER.md`; built in Build 2, not proven with a real model) |
|---|---|---|
| Belongs to | the app | one project |
| Works | before the first video | after each finished video |
| Learns from | other people's finished videos and how their makers work | your own videos: notes, what went back, credits |
| Gives | a whole new project | small proposals to a project that exists |
| Knows | what this kind usually needs | what **you** wanted differently |
| Your part | three stops | yes, no, or try it |
| Its danger | it draws what it thinks the kind is | it makes a rule of one day's taste |

They meet at two places:
- **The hand-over.** The Builder leaves the open points of the first test ("nobody has judged the joins"). They are the
  first thing the Learner looks at.
- **The way back.** When the Learner sees the same trouble that no rule or cheaper model mends (a missing agent, a tool
  that cannot do it), it calls the Builder for **one part** of the workflow, on a branch. You decide whether it goes in.

One rule holds for both: a note of yours for one video does not become a rule for a kind.

---

## 8. Its limits: what can it not do with what it has?

| It wants to | It cannot, because | What that calls for |
|---|---|---|
| know what a video is like | it sees single pictures. It does not see movement and hears nothing | closer pictures in a row; measures; your word; later a model that watches and hears |
| know the kind from one video | one video shows its maker's habits too. Both cooking examples were cheesecake | two videos by two makers; it says which part rests on one only |
| know in what order the makers worked | a finished video shows only the result | what makers say in public; else marked as reasoning |
| know why a video is good | views say that people came, not why | you. It copies the form and promises nothing about success |
| get every video | pages refuse, and it does not go around that | a file from you |
| design by paper alone | a paper walk finds only the faults one thinks of. Tonight's worst ones showed in real videos | the test video (12) belongs to the building, it is not extra |
| draw what the app's logic cannot say | rows that live alone, "must not see", code that asks back | it writes these beside the drawing as "the app cannot hold this yet", never leaves them out silently |
| write every tool | hands for other programs, a model that hears, a clip library: large, or they need your account | the smallest form without them; or a stand-in; or a plain "not yet" |
| know that its code is safe and right | whoever writes code does not see its own fault | the separate copy; a small case with a known answer; your yes before it joins the app; one step back |
| give what only you have | recordings, a voice key, a product, an opinion, a kitchen | a list at stop 2: "this I need from you" |
| judge its own workflow | the maker believes in it | the simple reader, the second reader, and you |
| know what the app does wrong with a new kind | paper does not show it. Tonight: plates that cannot leave the picture, every video in the shape of a Short, a reviewer that undid a note | the test run; and a list "found in the app" that goes to you, beside the draft |
| know when to stop | it could mend for ever | two rounds each; a ceiling in credits (the app has one for videos) |
| make sound | your rule: agents do not make sound effects themselves | silent tests, the sound of the recording, or a file of yours |

It may also end with **no**: "this kind hangs on something you or the app do not have. Here is what would have to come
first." For gameplay highlights this was the right answer tonight.

---

## 9. What I would build first, and why

| Step | What | Why here | You can see it work by |
|---|---|---|---|
| **1** | **Watching: a film file becomes picture sheets that an agent in the app can read** | Three of tonight's eight workflows were built without anyone having seen such a video. Without eyes the Builder makes things up. And the same tool is needed by all eight kinds for their own work, so it is worth its price even if the Builder never comes | dropping a video into the app, and an agent telling you what is on the screen at second 14 |
| **2** | **The Builder from the drawing on: works 4 to 10**, with the study still made in Claude Code | the skill works, the data form exists, the app can take it in. This is the part with the least new code | a draft project on the skill page that you can change by hand |
| **3** | **Works 1 to 3 and the first stop** joined to it | now it is one agent from "I want this kind" to a draft | you give a file, and it says back what you mean |
| **4** | **The test run in a copy, and reading its record** | the two scripts of tonight's runs show the way | the first video without Claude Code |
| **5** | **Writing tools by itself** | the hardest, and the only part that can break the app. Until then Claude Code writes them from the Builder's list | |

**The first kind to try it on:** the long talk cut again. The right answer is known, two runs in the app and one cut by
hand are there to lay beside it, and nothing has to be bought or filmed.

**It has passed when:** its drawing has the choosing agent, a reader who does not know the talk, and code that
cuts in the silences, without being told; the simple reader has no question left that matters; and you change less than you leave.

**Before step 4** two repairs in the app are needed, found by tonight's runs: a workflow must know the shape of its video
(today every new one gets the shape of the Among Us Shorts), and a film made by a tool must be seen on the video page. And one for
every workflow: a reviewer must not be able to undo your note (`GAPS OF EIGHT KINDS.md`, part e).

**What stays untouched:** Among Us Short and the Learner. **What would happen on your go:** step 1 is
built and shown to you before step 2 begins.

---

## 10. Not verified
- Nothing of this was built or run. The works come from what eight helpers did in Claude Code. Inside the app helpers
  are smaller and have fewer tools; whether an agent there can hold a whole kind in its head is not known.
- All costs in section 6 marked as guesses are guesses. So are the sizes.
- That Haiku is the right simple reader rests on your own words and on the 141 questions of 22 December.
- Works 11 and 12 rest on three real runs of two kinds, all prepared by a strong model that knew the app's code.
- That the app can list its own tools and take in a drawing I read in its code and in tonight's run script; I did not
  try it.