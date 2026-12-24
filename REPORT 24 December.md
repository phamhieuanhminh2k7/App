# What we decided and started on 24 December

Written for a reader who was not in the conversation. Every point says what was decided, why, and where the work stands. "We" is the owner and Claude.

## 1. Where the app stood this morning

- A desktop app in which a group of AI agents makes a video. Each agent has one job (write the script, make the voice, cut, add effects, check the result). A set of agents for one kind of video is called a project.
- A phone app design was chosen (four buttons: profile, the assistant, notifications, projects). It works against the real app in a test browser. It has not run on a real phone.
- Five kinds of video were built in one night and each ran inside the app with cheap models: words on screen, data story, 2D explainer animation, map story, screen tutorial. The owner judged the 2D explainer and the map story good, and the screen tutorial weak.
- Nothing has users yet. There are no accounts and no payment. The app runs on the owner's own Claude subscription for testing.

## 2. The new first customer

> "My target customers are individuals who dont do much edit ... they will just dump these footages into Claude and let it work."

- The first customer is one person who films with a phone and hardly edits. They give the footage and get a finished short video back.
- The computer version comes first. The phone comes after it.
- The five kinds built the night before are not thrown away. They become pieces that can be placed inside such a person's video: a drawn explanation, a number, a map, words on screen.

## 3. The problem we want to solve: every AI-edited video looks the same

> "People are using Claude for the work, but every Claude video feels the same."

Claude first offered four ready-made styles (raw, clean, playful, calm). The owner rejected that as the answer: four styles shared by everyone is still sameness. What was agreed instead is that an edit is decided on several levels, and a style of letters and colours is only the last and smallest one:

1. What the picture is made of: the footage as filmed, or the person cut out with animation behind them, or a split picture.
2. How much is added, and when: all the time, or only where it is needed.
3. Which moments stay exactly as filmed.
4. What makes an addition appear (a number, a place, a joke, a thing being held up).
5. Animation that shows what the person is talking about: a research paper on screen, a folder opening, how a machine works.
6. How fast it cuts.
7. The letters, colours and roughness.

For each person, all of these are read from the videos they have already posted. The list is not finished; more levels may turn up.

## 4. Reading the script to decide where animation belongs

> "You gotta, based on the script, know if they are just talking and dont need animation, or they want a visualization but they cant make it."

A cheap AI model reads what the person says and marks every sentence as one of three:

| Mark | Meaning | What the edit does |
|---|---|---|
| Talk | Chatting, opinions, jokes | Subtitles only |
| Already shown | The thing they talk about is in the picture | Nothing, or a small zoom on it |
| Wants a picture | A number, a comparison, a place, how something works, a source they mention | The fitting piece is added |

## 5. The cheap pack: cutting and subtitles only

- A ready-made project that only removes dead pauses and repeats and adds subtitles. Many people need exactly this and nothing more.
- It must be very cheap. Almost all of it is ordinary program code; an AI model is used only for the few judgements. It will use the cheapest Claude model (Haiku), which the app could not use until today.
- First real number: the AI cost of the raw-footage steps on Haiku was 10 to 25 credits a video, which is 1 to 2.5 US cents. The full pack has not been measured yet.
- The user can change only small things: how tight the cutting is, how the subtitles look, and how much animation (none or a little).

## 6. "Very little animation" for a person whose point is being unpolished

The owner's view: such a person needs subtitles and very little animation that does not spoil the raw feeling. Claude's first proposal, still to be judged by eye:

- A small zoom on one stressed word.
- One hand-drawn underline in the subtitle.
- A number shown on screen only when a number is said.
- At most three or four of these a minute, never over the face, none in the first seconds or at an emotional moment.

A test clip in three versions (none, a little, more) is being made so the owner can choose.

## 7. Real creators' videos were collected and sorted

- 134 videos from 27 people were downloaded for study. They stay on the test PC and are not uploaded anywhere; they belong to their makers.
- YouTube, TikTok and Vimeo refused automatic downloads from this PC, so most come from a smaller open video site. No PC-building creator like the owner's example was found there.
- Finding: the topic does not decide the edit. A cook and an engraver need the same edit. Six kinds were found, by what the edit has to do:

| Kind | What the edit must do |
|---|---|
| Steps to a result | Shorten the waiting, show each step |
| Find the fault | Keep the suspense |
| A day in pieces | One story line, a map, a running count |
| One person explains | Draw what the picture does not show |
| Do as my body does | Keep the whole body in the frame |
| Just watch | Almost no words; choose by what is seen |

All six, and the cheap pack, are being built now. For each kind the test is: edit two different people's footage and check whether the results differ in more than colour.

## 8. From a reference video to the user's own workflow (the owner calls this compulsory)

> "If a user wants to make a video in their style, how would my agents take the reference video apart and build the workflow for them? ... How do you know which one to take, which skill to take?"

- A user never uses a ready-made project as it is. They give reference videos, and the agents build a project for them out of the projects and pieces that already exist: one complete project is taken as the base, pieces of others are added, and it is changed as the user says.
- Two cases, chosen by the user when they hand the videos over:
  - **Their own videos.** Several are given. The agents look for what is the same in all of them and build a solid project from that.
  - **A video by someone else that they admire.** The result is a first attempt, and the user accepts that they will have to adjust it.
- The app does not stop to ask for approval in between. The user cares about the finished video.
- What matters most is speed: the time from handing over the reference videos to the first finished video.
- The page asks for footage at the same moment, if that kind of video needs footage.

This is being tested now. First with videos we made ourselves, where the right answer is known (does the agent name the project the video really came from?), then with four real creators' videos.

## 9. The page where a workflow is made

The app will have two pages that share the drawing of the agents and the chat on the right: one for making a video from a project, one for making a project from reference videos. The owner's picture of the second page:

- A chat box.
- The agents drawn as boxes joined by lines, as on the video page.
- Clicking an agent or a material opens a box with its settings, its instructions and its materials.
- A materials box where reference videos are brought in from the PC, and where the user can see what the agents are learning from each one.

Two layouts of this page are being drawn as clickable designs so the owner can choose.

## 10. Materials for the agents, and copyright

> "We will have our own database ... what the agent does is download from our database, not from the internet."

Agents need material to work with: characters, backgrounds, stickers, fonts, map shapes, sounds. The owner's idea is that this comes from our own database, with a section for each kind of agent, instead of the agent searching the internet each time. Agreed:

| Where material comes from | Example | Who answers for the rights |
|---|---|---|
| Our database | Things we drew, free fonts, free map shapes, free sounds | We do, once, when an item is added |
| The user's own | Their logo, a game's characters they bring | The user |
| Fetched online for one video | Something neither has | The user, under our rules: clear licence only, source written down |

- Nothing with unclear rights is shipped or fetched by us. Internet memes are the hard case, because most are film stills or photos that belong to someone.
- Each item gets a description written by an agent that looked at it, so agents know what they are choosing.
- The user accepts a download of the material a video needs, within a storage limit they set.
- On sameness: the owner's view is that each person's project is built separately, so the shared material will only become visible when very many people use the app, and by then there is money for a much larger database. Claude agrees this is not a problem at the start.
- A lawyer should check the rules for what may enter the database before launch.

A first version is being built from material we already own.

## 11. Research that was ordered

| Question | How it is answered | State |
|---|---|---|
| What kinds of users exist, sorted by how much they already use AI; how open they are; how they would react to this app; what changes when the user is a company | Reading: reports, reviews in app stores, product pages | Running |
| If a completely new kind of video is asked for, how good is the first result and what does it cost? Is the app better than plain Claude? | Trying it: three new kinds, each made three ways | Running |
| Does the app get better at new kinds the more kinds it has built? Can an agent join two existing skills by itself? | Our own records of eleven kinds, plus a trial | Running |
| Can instructions written for Claude be used by other companies' models? Which model is good at which job for less money? | Reading only (no keys for other models yet) | Done |
| Can a phone do basic editing by itself? | Reading | Not started (PC first) |

**Result of the model research** (read, not tried): yes, other models can follow the same instructions, but each needs a trial. Cheapest able models by its reading: Haiku for marking sentences; a cheap Chinese model (DeepSeek) for writing drawing code; Claude Sonnet stays for scripts and planning. A video that cost 590 to 1,630 credits last night could cost about 130 to 420 on the cheapest able models. These are sums, not measurements. One fault was found that needs no other model: half the cost of the 2D explainer was the same long text being paid for 79 times.

## 12. What the app still lacks before it can be published

- **The product:** a video the owner himself would post; finished projects for raw footage; material with clear rights; known cost and time per video.
- **For other people to use it:** accounts and sign-in; paid AI access through keys instead of the owner's subscription; payment and a spending limit; encrypted connections; safe handling of code written by agents; storage and deletion of users' footage. A friend with an IT background takes this part. A handover document exists.
- **The apps:** an installer for the desktop app; real phone apps (none built, none tried on a phone); store accounts; a name and an icon.
- **Law:** terms of use, a privacy policy, the rights to everything shipped.
- **Testing with people:** three to five real creators before launch.
- **One decision that shapes much of this:** are videos made on the user's own computer, or on our servers? For a phone-only customer it has to be our servers, which adds cost for every video.

## 13. Rules agreed today

- The test PC must not run at full load: heavy work (making videos, speech to text) goes one at a time.
- Other people's videos, pictures from them and notes about those people are never uploaded to the code store.
- A game's artwork or anything else that belongs to someone is brought by the user, never shipped by us.
- Usage of the AI subscription is not a limit this week.

## 14. What is still open

- The owner has not yet seen: the marked script, the three-version clip, the before-and-after of the six kinds, the two page layouts. They are being made.
- A reference given as a link: sites often refuse automatic downloads, so the file is the main way. Not finally decided.
- Where videos are made: the user's PC or our servers.
- The product's name.
- Nobody except the owner has watched any video move or listened to it. Claude judges by still pictures and numbers only.

_24 December 2026. Written by Claude from the day's conversation with the owner._
