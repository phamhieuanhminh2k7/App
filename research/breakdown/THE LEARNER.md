# A workflow that gets better by itself: the learner, the branch that removes itself, expected credits (22 December 2026)

On paper. Nothing here is built. The owner's words are in quotes; everything else is my making them exact, for him
to correct. His idea in one line: a workflow is not fixed; it gets better and cheaper as videos are made, and comes
to the user only when something is unusual.

His words:
- "for each new videos, if agents responsible for sound in general is lacked of enough materials, then asked to
  download it. And for 5 videos straight without asking, then remove that branch."
- "every actions, take money. So, you cant ask for every actions being taken by the model. May be a warn or
  something if the credit for one action went above expected ... one function needed here to may be expect the
  amount of credit for a task, and what happen if it exceeds and so on."
- "Our agents should itself have functions or connections or something to be have the workflow optimized overtime."
- "we lack of some agents like learners or something alike to work directly with user, and interact with other
  agents in order to optimize workflow."

---

## 1. The learner

| | |
|---|---|
| **What it is** | An agent of the project, not of one video. It makes no part of any video. Its material is the workflow itself. |
| **Why it is there** | Each video teaches something: where the user corrected, where work went back, what was dear. Today that is lost when the video is done, unless the user writes a rule by hand in a chat with one agent. |
| **What goes in** | What happened in each finished video. The app already keeps all of this per video: the user's notes (on what, to which agent, what changed), what reviewers sent back and to whom, what the user was asked and what he answered, the credits and seconds of every step, the final reviewer's verdict. Plus one word from the user on the video as a whole. |
| **What comes out** | Proposals, each one small, each naming the videos it comes from (see the table below). |
| **Who gets it** | The user, as a short list after a video. After his yes it is written into the project, with a line in its history, and can be taken back. |
| **When it works** | After a video is finished, and when the user talks to it. Never in the middle of a video: an agent that watches all the time costs credits and makes the others wait (the owner's own reason for putting the allocator in front). |
| **Done by** | Code counts (credits, how often, how many in a row). Opus 5.6 reads the notes and writes the proposals; that is little text, so it is cheap. |
| **Why one agent** | It must see across agents. A note given to Effects can have its cause in the Allocator. One learner inside each agent would see only its own half, and there would be ten of them. |

### What it proposes
These are the ones I can see from the six breakdowns and from the first real video. More will show with use.

| Proposal | From what | Example | Needs his yes? |
|---|---|---|---|
| A rule for one agent | the same correction in several videos | "He shortened the opening in three videos: the hook is at most two lines." | yes |
| The expected credits of a step | the last videos | "Script: about 980 credits." | no: it is a measurement |
| A branch switched off | it was not needed several videos in a row | the sound question (section 2) | his number decides (5) |
| A branch put in | the user had to supply or repair the same thing several times | "He added a missing sound by hand three times: ask before the sound step." | yes |
| A stop taken out, or put in | he approved with no note five times; or he gave a late note at the same place three times | "The plan was approved five times untouched." | yes |
| A reviewer made lighter | it found nothing several videos in a row | "The workflow reviewer sent nothing back in five videos." | yes |
| A cheaper model for one step | a trial on the next video | "Side things on Sonnet: same notes, a third of the credits." | yes, after the trial |
| A thing for the shelf | something made or downloaded that will be needed again | a sound, a sticker, a script he liked | yes |
| A change to a tool | a shot needed something the tool could not do | "The film mod got a wider view for crowds." | yes |

### How it deals with the other agents
- It **asks an agent to try**. Before a rule goes to the user, the agent concerned does its step again on an old
  video's material, with the new rule, on a trial branch. The user then sees before and after, not a sentence.
  (The app can already do each piece: a trial branch, one agent doing only its own step on a given video.)
- It **does not change an agent's instructions itself**. It proposes; the user's yes writes it.
- It **does not talk to agents during a video**.

### How it deals with the user
- After a video: "3 proposals", each with yes, no, or "try it first".
- Any time, in its own chat: the user asks "why is the voice always slow?" and it looks across the videos.
- At the moment of a note it may ask one thing: **"always, or only this time?"** Without this it cannot tell a
  standing wish from the taste of one day.

### Its limits (asked the owner's way: what can it not do with what it has?)
1. It cannot know whether a video was good. The notes say what was wrong, not what worked. It needs the user's
   one word on each video, and later the numbers of the posted video, which live in the owner's other app.
2. It cannot tell from one video whether a note is a rule. It needs the same thing several times, or the answer
   to "always?".
3. It cannot hear. A lesson about sound can only come from the user's words.
4. A proposal can make things worse. It needs the trial first and a way back after.
5. Silence tells it nothing: did the user agree, or not look?
6. With one or two videos it knows nothing. The first videos of a project are the ones it learns from.
7. Rules pile up and start to disagree. It must also merge and remove rules, or every agent's text only grows,
   and with it the credits of every later video.
8. It sees the project it belongs to. Whether a lesson holds for another project, it cannot know; the user says.

---

## 2. A branch that removes itself

| | |
|---|---|
| **What it is** | A connection that carries its own counter. It is there while it is needed and switches itself off when it has not been needed for a number of videos in a row. |
| **The owner's case** | The sound agent lacks material, so it asks the user for leave to download. Five videos in a row without asking: the branch goes. |
| **What it holds** | When it acts (the agent says "I lack ..."), what it asks of the user, how many videos in a row it did not act, and the number at which it goes (5). |
| **What "goes" means (my proposal)** | Switched off, not deleted: it stays in the drawing, grey. If the agent lacks something again, it switches itself on again and the count starts over. Deleting it would mean building it again by hand. |
| **Who decides** | Nobody each time: the number does. One line in the project's history says when it went and when it came back. |

The same counter fits other things the app already has (my reading):
- **an approval stop** approved five times without a note;
- **a request to the user** (side footage) that he answered "go without" five times;
- **a reviewer** that sent nothing back five times: it can be switched off, or look only every fifth video.

And the other way round: a connection that **puts itself in** when the same trouble came several times.
That one changes the user's work, so it is a proposal of the learner and waits for his yes.

Its limit: "not needed five times" can also mean five easy videos. So it must come back by itself, cheaply.

---

## 3. Expected credits

| | |
|---|---|
| **What it is** | For every step of every agent: the credits and the time it usually takes in this project. A number kept by code, no model. |
| **Where it comes from** | The last videos of the same project (the middle value of the last five). Before there are any: "not known yet", not a guess. |
| **Where it shows** | On each agent in the workflow, beside what the step really took. And as one sum before a video starts: "about 9,000 credits, about 35 minutes." |
| **What it is for** | Nothing asks before it spends. The user is told only when a step leaves what is usual. |

### What happens above it (my proposal; the numbers are his to set, per project)
| The step is at | What happens |
|---|---|
| up to 2 times the expected | nothing |
| above 2 times | a warning line in the workflow. The work goes on. |
| above a ceiling (5 times, or a sum he typed for the whole video) | the step stops, says what it has done and what is still missing, and he chooses: go on, go on with a cheaper model, or leave this part out. |

### Its limits
1. One call to a model is paid at its end. So a single long answer can only be warned about afterwards. The check
   in the middle works where a step is many calls (a crew, several tries) and where a price is known before the
   order (a voice, a generated clip, a bought photo).
2. The first video of a project has nothing to compare with.
3. A step that is dear for a good reason (a longer recording) looks the same as one that went wrong. The expected
   amount should follow the size of what went in (per minute of recording, per line), not be one fixed number.
4. Today there is one real video to measure from: 9,021 credits in all; the script 979, the plan 819.

The learner reads the same numbers: a step that grows dearer from video to video (its text keeps growing) becomes
a proposal.

---

## 4. The 17 gaps, marked against these three

The learner does not close any of the 17 by itself. Those are connections between agents and with the user while
a video is made. The learner sits above them: it works between videos. What it does is make several of them
**needed less often**, and it needs two of them to exist.

| # | Gap | Covered? | How |
|---|---|---|---|
| 1 | Rows that live alone | no | separate |
| 2 | Asking back, and coming back | no, but less often | it sees the same asking-back in several videos and proposes to make that thing earlier, so nobody has to ask |
| 3 | One fact followed through everything | no | separate |
| 4 | A question in the middle, with choices | no, but less often | the same answer several times becomes a rule, and the question stops coming: the self-removing branch |
| 5 | A shelf above the single video | **it needs it** | the lessons are one half of the shelf, and the learner is who fills that half |
| 6 | How far a note reaches and what it costs | partly | expected credits give the price of what must be made again |
| 7 | People other than the user | no | separate |
| 8 | The user does a piece himself | no, but it notices | he replaces the same thing every time: propose to make that step his |
| 9 | The user's money, account and leave | **the money half** | expected credits and the ceiling. A leave asked less and less: the self-removing branch. The account itself is separate |
| 10 | An outside place with its own clock | no | separate |
| 11 | Several videos from shared parts | no | separate |
| 12 | Life after posting | **it needs it** | the numbers of posted videos are the only proof of what worked |
| 13 | Conditions that travel with material | no | separate |
| 14 | A rough version that holds the place | no | separate |
| 15 | A run that may end with "no" | no | separate |
| 16 | Working by trying | partly | expected credits give the stop ("this shot has cost three times the usual"); the learner keeps which orders failed |
| 17 | "I will not do this" as its own state | no, but it remembers | what was refused once is not ordered again |

**New, beyond the 17** (they come from the owner, no helper found them):
- **18. The workflow changes from its own videos.** Connections, stops and reviewers switch off and on by counting;
  rules, models and expected credits follow what happened.
- **19. A tool of the workflow can grow.** When Claude wrote the tool (the Minecraft film mod), a shot that the
  tool cannot do is answered by a change to the tool, made once and there for every later video.

## 5. Not verified
- Nothing here was built or run.
- "The app already keeps this per video" was checked on the one finished test video's record (notes, what went
  back, steps); whether every number the learner wants is in it was not checked field by field.
- The numbers 2 times, 5 times and "the last five" are mine.
- With one real video there is nothing yet to learn from.
