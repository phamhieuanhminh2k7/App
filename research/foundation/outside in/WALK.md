# The walk of a stranger through the app (25 December 2026, 01:19 to 01:40)

A stranger has one video he likes and some footage. He wants "videos like this". I walked that road in the real pages, in two
test copies, with a hidden Chrome. Pictures: `walk/01 ...` to `walk/55 ...`. The walk's own program: `walk/driver.mjs`.

**The answer: today he does not get there.** No video was made in the real run.
1. The assistant says it cannot build a workflow, and does not know who can.
2. The builder's own chat CAN build one. From one sentence it made six agents in about half a minute. But it never sees his video.
3. The agent made for watching the video cannot open it. It asked him for something nobody can give.
4. The agent that draws gave drawings as written code. The agent that animates cannot use them. 404 credits for nothing usable.
5. I stopped at 736 credits, with an empty picture.

## What was real and what was not
| Part | Real or stand-in |
|---|---|
| Pages, server, engine | Real, in copies. The owner's own folders were never used |
| Assistant (7 messages) and the builder's chat (2 messages) | Real models |
| The video "Zip fastener" | Real models. I set all six agents from Opus to Sonnet and a ceiling of 600 credits, to stay cheap |
| "My shorts" (steps 6 to 9) | Stand-in agents: they answer at once and change nothing. So how a REAL agent answers "add music" is not known |
| File windows of Windows | Replaced by code that hands over the file. Dropping a file was done as the browser does it |

## Step by step
| Step | What he does, where | What he sees | Picture |
|---|---|---|---|
| 1 | Opens the app; "Use without an account" | Email field, two buttons. Then one question: which folder should Claude work in, with a proposal | 01, 02 |
| 2 | "New project" | It asks a name. Nothing else: not what kind of video, no place for a reference | 03, 05 |
| 2 | Looks at the empty project | An empty field of dots, an empty table, an empty chat. No sentence says what to do | 06 |
| 3 | Drops his video on the first page, on the "New project" window, on the builder | Each time: "could not be added. Is it a file, not a folder, and is there enough free space?" The true reason is that no video is open | 04, 05, 07 |
| 3 | Gives it to "Import" of projects | "This is not a project file of this app, or it is broken" | 44 |
| 3 | Drops it on the assistant's page | Nothing. The file was copied into the video he had open last, and is shown nowhere | 45, 47 |
| 3 | Assistant, + button | The file hangs on the message. This works | 09 |
| 3 | An agent's "Examples, + add files" | Taken, stays with the project. The agent gets only the file's name and place, not the picture (read in the code) | 46 |
| 4 | Drops footage on Materials, or on the workflow | Works. On the workflow it is given to the empty place and the run starts by itself | 14, 34 |
| 4 | Drops footage on the preview | It lands in the chat's message, not in the materials | 15 |
| 5 | Assistant: "here is a video I like. make me a workflow that makes videos like this" | "I can't build a new workflow from here", and two choices: make a new video in the empty project, started or not | 10 |
| 5 | Takes "and start it" | An empty video is made. "I couldn't start it: no agents yet" | 11 |
| 5 | "what happens in the video I sent you?" | "I can't watch videos" | 12 |
| 5 | "tell me how do I get a workflow like that" | "I don't know the steps in the app for that ... or ask whoever set up the app for you" | 12 |
| 5b | The same wish in the builder's chat "Whole workflow" | Six agents, two stops, sensible texts, about half a minute. It says it could not find his video | 16, 17 |
| 5b | Looks at the drawing | All boxes lie on top of each other in one spot. The table below is right | 17, 18 |
| 5b | Double click on his video in the video's materials | The video is taken as the "Topic", which is a text. No word of warning, and no button to change it | 20, 23 |
| 5b | Real run: gives example and topic | The Style watcher: "Please load it into the editor as a recording and give me its id" | 27 |
| 5b | Gives the same video again | "is there already: give another one". Only "Go without" is left | 28 |
| 5b | Goes on | A good script, but in a plain made-up style. It says 16:9 although the project is upright | 29 |
| 5b | Waits | The Illustrator writes drawings as code (4 minutes, 404 credits). Ceiling reached. The Animator says it cannot use them | 50, 51 |
| 6 | Builds the smallest workflow by hand | See the count below | 30 to 34 |
| 7 | Notes on the finished video: "add music", "the captions should bounce" | Both go to the only agent. It "read your note and left The video as it is" and asks for approval again | 36 |
| 7 | The same to the assistant | "Told the Video maker", twice. No word that nobody does music | 37 |
| 8 | "make another video like the first one ... just same style" | Video 2 starts and waits for footage. The assistant says "in the same style"; nothing of the first video was passed on | 37 |
| 8 | "New video" by hand | Empty. The footage, and an example, must be given again | 54 |
| 9 | Adds an agent "Music" by hand | See "Adding an agent" below | 38 to 43 |
| 9 | Asks the builder's chat for a music agent | It adds a "Musician", and also rewrites three other agents he did not name | 52 |

**The smallest workflow by hand (step 6).** One agent, one thing it reads, one thing it gives, one video: 11 clicks, 4 choices from
lists, 6 texts to type, 1 file dropped. About 10 decisions, and three need knowledge he does not have: what a "resource" is,
that its kind must be "video", and that the agent needs written instructions. I knew the way from the code; he does not.

## Adding an agent to a project that has videos (step 9)
| Which video | What happened |
|---|---|
| Finished | It stays as it is. The app writes: "The skill has grown: New agent ... run that agent again from here". But the button "Run again from here" is grey. The engine CAN do it: asked directly, it ran and the video was finished again. Only the page's button stops him |
| Still waiting for footage | The new agent started AT ONCE, while I was still building it: no work written, nothing to read, no instructions. Stand-in cost 20 credits; with Opus it is real money for nothing |
| Stopped (real run) | The new agent stands there and waits. Nothing was spent |

## THE LIST OF DEAD ENDS
Missing = the function that is not there, not a page.

### These stop him
| No | He wanted | What stopped him | Missing function |
|---|---|---|---|
| 1 | "Make me a workflow like this video" from the assistant | It has nine tools; none makes a project, an agent or a workflow | The assistant hands a wish and a reference to a builder, and brings back the result |
| 2 | Somebody to look at his reference | No agent and no chat can open a given video. `look` shows only the video being made | Watching: any video becomes pictures and tables that agents can read (proposal 8 of tonight) |
| 3 | To give the reference to the PROJECT | A file belongs to one video, or to one agent that must already exist | A reference shelf of the project, which the builder and every video read |
| 4 | An answer the asking agent accepts | It asked for an "id"; the same video is refused; only "go without" is left | An agent may only ask for what he can give; the request is checked first |
| 5 | A video out of the six agents | The builder's chat gives jobs to agents without knowing what they can do. Drawings came as text, and no agent can write a file | A list of abilities for the builder, and a check "can the next one use this?" before anything runs |
| 6 | The new agent in his finished video | The app tells him to press a button that is grey | None in the engine. The page's button does not know a sleeping agent |

### These confuse him
| No | He wanted | What confused him | Missing function |
|---|---|---|---|
| 7 | To know what to do in an empty project | Nothing is said. The chat that can build it stays silent | The builder speaks first: "What do you want to make? Do you have a video you like?" |
| 8 | To drop his video anywhere | A wrong reason ("enough free space?"), or on the assistant's page silence | One place that takes a file from everywhere, and the true reason when it does not |
| 9 | Music, bouncing captions | The note goes to whoever is there and counts as done | "Nobody here does this": notice it, record it, and offer an agent the second time (proposal 7) |
| 10 | A second video like the first | The assistant says "same style"; nothing is passed on | "Like that video": take over its example, its choices and its approved work |
| 11 | To see the workflow the chat made | All boxes in one spot | Places for boxes that come without one |
| 12 | To give the example by double click | It became the "Topic", and cannot be changed on the page | A file only goes where its kind fits; what was given can be given anew |
| 13 | Only a music agent | Three other agents were rewritten too. It promises to "make or pick" a track; I saw nothing that gives it one | Changes to other agents are shown first, with yes or no |
| 14 | To read what an agent does | "Works" is empty in the video page's details: a style for the moving dots hides the list | None: a small fault (`preview/flow.css`, `.works`) |

### These cost him
| No | What | How much | Missing function |
|---|---|---|---|
| 15 | A new agent starts in a waiting video while he is still building it | One call for each such video | An agent works only when it is ready: it has work, something to read, and instructions |
| 16 | The ceiling lets the running agent finish | Ceiling 600, it stood at 708, and at 736 when I pressed Stop | Stop inside a step, or ask before a step that may break the ceiling |
| 17 | He cannot see the price before the first run | "expected: unknown" | A first guess from the kind of work |
| 18 | Building by chat costs, but is not shown there | 146 and 117 credits. The Usage page itself says talks are not in its numbers | Count the talks as well |

**The three to build first:** 2 (watching), 5 (abilities and the check of handing over), 1 with 3 (the assistant takes the reference to a builder).
Without 2 and 5 a workflow made from a reference looks right and makes nothing.

## What already works well
- The first screens: two clicks to an empty app, no account needed.
- The builder's chat: from one sentence a sensible workflow with stops in the right places. It said honestly that it had not seen the video.
- Agents are honest. The Style watcher wrote "THE EXAMPLE WAS NOT WATCHED" on top; the Writer and the Illustrator carried that on.
- The Animator did not fake a video. It said what it could not use and offered another way.
- The script was good, with a list of facts to be careful with.
- Dropping footage on the workflow gives it and starts the run in one move.
- The assistant sends his words on exactly as written. It corrected its own mistake about the empty video.
- A finished video stays untouched when the project changes. Stop worked at once.

## What it cost (credits; 1000 = 1 dollar)
| What | Credits |
|---|---|
| Assistant, 4 messages about the workflow | 51 |
| Assistant, 3 messages about notes and a second video | 33 |
| Builder's chat: six agents (Opus) | 146 |
| Builder's chat: music agent (Opus) | 117 |
| Real run, stopped: Style watcher 98, Writer 55, Illustrator 404, Animator 179 | 736 |
| **Together** | **1,083** (83 over the cap: the last chat message was asked at 966) |

With all six agents on Opus, as the chat had set them, the run would cost clearly more: Opus is twice the price of Sonnet.

## What I did not try
- The rest of the real run. Whether the Animator's simpler way would give a video is not known.
- "Add music" to a REAL agent. A real one may say that it cannot; the engine has no place where that is kept as "nobody's job".
- Writing to the video with nothing chosen. From the code: it goes to a general Claude chat, not to the workflow. Not tested.
- A real reviewer that finds a fault nobody owns. The phone. Export. A reference with sound. More than one reference.
- The learner with a real model. From the code: it can propose rules, models and stops, but never a new agent.
- The very first real run was a stand-in by mistake (picture 26), so I made a second video. The wrong "Topic" there I repaired by a direct call to the server; the page has no button for it.
- The copies were made at 01:19 and 01:25. Other helpers changed the engine later tonight, so a fault here may be repaired already.

Free memory before the start: 19.2 of 32.5 GB. Both servers and both browsers are closed.
