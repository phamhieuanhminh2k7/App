# What six kinds of video ask of the app (2026-12-22)

Six agents each studied one kind of video and designed its whole making in the app's own logic: complex animation,
documentary, Minecraft Shorts filmed through a mod, a product ad with generated footage, a marketing campaign, the
talking video. Each left `REPORT.md` and `workflow.json` in its folder here. This page puts them side by side.

How far to trust it: these are designs on paper. The research is second-hand (what makers and tool sellers write), no
service was called, no game or mod was run, and none of the six workflows has been loaded into the engine yet. Every
cost below is an agent's estimate, except the Among Us Short, which was measured today. The ranking below is mine,
from reading sections 5 and 6 of each report.

## 1. The one thing all six ask for first: a list whose rows live alone
Today a list (the plan's 108 slots, a set of clips) is one resource with one state, one version and one approval.
Every study ran into this as its first wall:

| Domain | The rows | What goes wrong today |
|---|---|---|
| Complex animation | 60 scenes | a note on scene 7 makes a new version of all 60 |
| Documentary | 200 shots, the facts, the chapters | he refuses shot 87 and the whole list waits |
| Minecraft Shorts | 12 shots | one bad shot films all twelve again |
| Product ad | shots and their takes | shot 3 is bad, approval waits for all, an adjust may buy all again |
| Marketing campaign | 42 versions | one corrected script should touch exactly 4 files, not 42 |
| Talking video | joints, clips | one refused joint sends all back |

The change, as the studies converge on it: a resource may be marked as made of **items**. Each item has an id, its own
state, version, notes and approval. The resource is ready when all its items are. Three additions that several ask for:
- **parents** ("from"): an item remembers which items it was made from, so a change travels only to its children
  (campaign, documentary, talking video);
- **per item work**: a crew gets one subagent per row, and a later agent may start on item 1 while item 30 is still being
  made (animation, campaign, Minecraft);
- **a table page**: the rows with a small picture, their state and what differs, to approve many or open one
  (documentary's shot table, the campaign's version table, the ad's choice of takes, the talking video's joints,
  Minecraft's stills).
This also helps the one skill that exists: a note on one slot of the Among Us plan.

## 2. The other changes to the logic, by how many of the six need them
| # | Change | Needed by | What exists today | Size (my guess) |
|---|---|---|---|---|
| 1 | Items with parents, per item work, the table page (above) | 6 of 6 | nothing | large |
| 2 | **A note finds the right agent**: a resource names who takes its notes; a note has a reach (this one / all from the same parent / the master); an agent may hand a note back up the line; one note on a subject may land in several places | 6 of 6 | a note on the final video is passed to the agent it is about; a note on the voice is turned into settings | medium |
| 3 | **A written end to sending back**: a number of rounds per reviewer, and what happens then | 6 of 6 | fixed at two rounds, then it tells the owner | small |
| 4 | **Empty is fine, and paths**: a resource that may be empty lets its readers go on; a gate skipped when there is nothing to approve; a filter on a line ("only rows with a fault"); a gate where he chooses one of several tries | 6 of 6 | an empty side footage request passes by itself; branches of a skill | small to medium |
| 5 | **Things that outlive a video**: a library that belongs to the project or to the user and grows (the drawing kit, the sets, the brand kit), with each run pinned to the version it started with; and a video that takes an approved thing from another video (Shorts from a film, round two from round one) | 6 of 6 | fixed resources live inside one agent; nothing passes between videos | medium |
| 6 | **A check by code that no agent can pass over** (a quote not on its page, a red joint, a wrong letter on a label, a camera inside a wall) | 6 of 6 | steps of the Among Us skill have checks by code; not yet a thing the builder page offers | small to medium |
| 7 | **Waiting that is not working**: days until a person answers, a service that takes minutes, a date; a row that goes on with a stand-in; a long tool job that shows how far it is and goes on after a stop | 5 of 6 | a run survives a restart; a thing asked for in the middle waits; the voice maker goes on after a break | medium |
| 8 | **Several results from one video**: tall, square and wide; cut-downs; clips; a version stored as "its parent plus what differs" | 4 of 6 | one video, one shape | large |
| 9 | **Approval by somebody else, with a name**: the speaker, a client, legal; a new version takes back only the signatures it touches | 4 of 6 | one owner, one yes | small for "entered by the owner", large with real logins |
| 10 | **New kinds of resource**: picture, table (and a world for the game) | 4 of 6 | text, list, video, sound, change, log | small |
| 11 | **A ceiling on spending**: credits per run; and for a service that charges real money one yes before the first paid order, a ceiling, and no second order after a break | 3 of 6 | nothing asks and nothing stops; a broken step is tried once more by itself | medium |
| 12 | **What an agent may not see**: a checker that does not get the maker's reasons; a reviewer that starts fresh each round; the page shows exactly what an agent receives | 3 of 6 | every agent gets what it reads | small |
| 13 | **Several workers on one video without stepping on each other**: each owns a stretch of time; one lock for a thing only one may touch (the running game) | 3 of 6 | one lock for heavy jobs; "touch only what is yours" is a sentence in the instructions | medium |

## 3. Faults and doubts about today's engine that the studies raise
- A broken step is tried once more by itself. With a paid order that would buy twice (product ad). Harmless today,
  because only the voice costs money and its lines are never made twice.
- An adjust wakes every later agent with everything. Fine for one Short; on a 20-minute film or 42 versions it is
  the main cost (documentary, campaign).
- A wait for the owner holds everything that reads the thing (animation).
- Does a run finish on the version of the skill it began with, when the skill is improved in between? Nobody checked
  (campaign).

## 4. New functions, grouped (each domain's own list is in its section 5)
| Group | What | Domains | Size |
|---|---|---|---|
| Pictures drawn by code | a scene kept as data with one player for preview, stills and render (animation: the one large build); maps, charts, timelines, document cards (documentary) | 2 | large |
| Outside material with rights | web research that saves each page and checks each quote; archive search that reads the licence; music that carries where it may be used | 3 | medium to large |
| Outside services | a wallet (the only code that may place a paid order), buying a clip, buying a picture (product ad); the link to the running game (Minecraft, large) | 2 | medium to large |
| The owner's own footage | a cut made of words, speech-to-text for his footage (a working script is in his clipping channel), a page that shows every joint; long recordings | 1 to 2 | large for the first |
| Many results | shapes of one video laid out by rule; export one after another, going on after a stop; render by scene or chapter | 4 | large |
| Pictures as material | photos given to a video, a sheet to compare, a choice by click | 3 | medium |

## 5. Real boundaries the six agree on
- **Nobody can hear.** Agents cannot judge how a line was said, and no agent judged motion well (in one cited test:
  0.84 for the look, 0.32 for the timing). So code measures, and the owner listens or watches at fixed short stops: the
  rough cut of a talking video, the storyboard played on the voice, one sample scene.
- **Truth is held by code, not by trust**: a quote must be found on its saved page; a film is a list of the speaker's own
  word numbers; a product's label is compared with the real photo. What code cannot settle goes to the owner.
- **Rights**: "unclear" counts as no; fair use is never an agent's decision; music for a paid ad needs a licence that
  says so; what is sent to a generation service may be used by it for training.
- **Money**: "nothing asks before it spends" is right for credits and wrong for a service that charges money.
- **The laptop**: a heavy render is hours for a long animation; Minecraft recommends the 16 GB he has; two cameras
  for one hour can be 90 GB of the 112 GB free on D:.
- **Only the owner installs** (a game and its mods, a mouth-shape tool, a small picture model), **and only he posts**.
- Out of reach for now: hand-drawn acting and studio-level animation; game characters with acting faces; a fully
  generated product that stays true shot after shot.

## 6. What a video would cost (estimates, except the first line)
| Kind | Credits | Agents' time | The owner's part |
|---|---|---|---|
| Among Us Short (measured 2026-12-22) | 9,021 | about 40 min | the script, the plan, notes |
| Minecraft Short | about 3,000 (2,000 to 5,000), plus the voice | 60 to 90 min | 5 to 10 min; first the installs and a proof |
| Talking video, 90-second announcement | 3,000 to 5,000 | not estimated | listen to the rough cut |
| Animated Short, 60 seconds | about 8,000 (kit once: 8,000 to 15,000) | 1.5 to 2.5 hours | watch the animatic and a sample scene |
| Product ad, 15 seconds | 5,000 to 9,000, plus about 11.50 dollars of generation | not estimated | photos, one yes to the spending plan, the choice of takes |
| Campaign, 42 files from one brief | about 14,000 | not estimated | brief, proof of claims, sign-offs, the numbers |
| Talking video, 1 hour into a 10-minute film and 6 clips | about 15,000 (10,000 to 25,000) | not estimated | about an hour |
| Documentary, 20 minutes | about 36,000 (25,000 to 50,000) | not estimated | four approvals; rights; money for pictures |
| Animated film, 10 minutes | about 41,000 | 6 to 10 hours | six stops |

## 7. My reading: what to do in which order
1. **Items first** (rows with their own state, version, note, approval and parents, with the table page). It is the only
   change all six need before anything else works, and it already helps the Among Us skill.
2. **Then the small ones that all six need**: who takes a note, the number of rounds as a setting, "empty is fine", a
   check by code the builder can attach. Each is small, and together they remove most of section 2.
3. **Then things that outlive a video** (a project's library with pinned versions; taking a thing from another video).
4. **A ceiling on spending before any service that charges money is plugged in.**
5. **Only then a new kind of video.** Nearest to a first real product, in my view, is the **talking video**: the largest
   group of users, no generated material, no installs, honesty that code can hold, and its speech-to-text already works
   in the clipping channel. Its one large build is the cut made of words. Furthest: the long animation (a whole drawing
   engine) and the campaign (everything in sections 1, 5, 8 and 9 at once).
The stress test still to come: load the six `workflow.json` into the engine with stand-in agents and run them, to see
what the engine itself refuses or gets wrong on large workflows. The campaign report lists eight cases to try (its 6.4).

## 8. Questions only the owner can answer (the two or three per study that change a design)
- Animation: which look; may his existing Remotion studio be the first engine?
- Documentary: how much money for pictures; may the first film be 6 to 8 minutes?
- Minecraft: does he own Java Edition; may a proof use a closed mod by an unknown maker (my advice: no)?
- Product ad: for his own products or for paying clients first; may an ad show an invented person?
- Campaign: is one campaign round one "video" that opens to a table?
- Talking video: may a joint be hidden under a picture; may recordings leave the PC for speech-to-text?
