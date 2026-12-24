# What does the user see from handing over a video to the first video of their own?

**The answer.** One page, the workflow building page (PC first), with the four places the owner named: the **chat**, the **drawn workflow**, a **box that opens** for the agent or resource one clicks, and the **materials**. The user does three things: drops videos in, says "these are mine" or "I admire this one", and drops in footage for the first video. After that nothing stops for a yes. The reason for the choice ("Built from ...") is shown, not asked. The user's say comes after the first video, as sentences in the chat.

**How sure.** Every step below was run by hand on this PC with real models (`HOW IT CHOOSES.md`, `HOW FAST.md`); all sample texts are real answers of those runs, shortened. The page itself does not exist: another helper is designing it. Which corner the box opens in is the owner's choice. That a user understands these words was not tried on anybody.

His words this rests on: "I dont think an approvement is needed as the workflow is just they handing you the reference video in order to make create the workflow. What they care is the final result." "There should be a material box too in order for them to import the video from their PC their for agents to learn or for they to see what agents are learning."

## The page (rough; places, not looks)
```
+---------------------------+----------------------------------------------+----------------------+
| MATERIALS                 |  THE WORKFLOW, drawn as on the video page    |  CHAT                |
| to learn from             |                                              |                      |
|  [still] [still] [still]  |  (footage)->[Eyes]->[What stays]->[Cuts]--+  |  Built from "Cut and |
|  ( ) mine  ( ) I admire   |                                           |  |  subtitles", with    |
| for the first video       |  (clips)--->[Eyes]->[Picks the clips]-----+  |  your other clips... |
|  [ drop footage here ]    |                     * 4 rules        [Film]  |                      |
|                           |                                              |  > keep my pauses    |
|                           |      +--- the box of what one clicked ----+  |                      |
|                           |      | Picks the clips                    |  |                      |
|                           |      | skill | reads | gives | rules |model| |  [ write here ]      |
+---------------------------+------+------------------------------------+--+----------------------+
```

## Moment by moment
| Moment | Chat | Workflow | The box one clicks open | Materials |
|---|---|---|---|---|
| **1. Empty page** | "Give me a video whose way of editing you want." | empty, one grey line | closed | a place to drop files; the choice **mine / I admire it**. Mine: 3 to 8 videos. Admired: one |
| **2. Taking apart** (about half a minute; several videos at the same time) | one line for each video as it is done: "A man talks; filmed clips cover his voice; teal boxes with the words at the top" | still empty | a video clicked: its stills, and each layer found with the second where it is seen | each video shows a small sheet of stills and a tick when it is read: **here one sees what the agents learn from** |
| **3. What they share** (only "mine") | "In all 5: captions on a box in the upper part, clips over the voice. Changes: a quoted page in 1. **One of your 6 videos is another kind; I left it out.**" | empty | the list: always / mostly / changes, each with its count | the video that was left out is grey, with the reason; one click takes it in |
| **4. The choice** (seconds) | **the ten-second line:** "Built from Cut and subtitles, with your other clips over the voice and captions styled like the video shown; without titles, music or drawings; new: nothing." Below, small: what it cannot do, in one line each | the chosen workflow appears whole; added agents in a second colour; what was left out is not drawn | | |
| **5. The style goes in** (under half a minute) | nothing | a small star with a number on each agent that got rules | an agent: its skill (not changed), what it reads and gives, and **"What this style taught it"**: each rule with "seen in 5 of 5" or "at 4 to 21 s", and a cross to take it out | a rule clicked: the still it was read from lights up |
| **6. The first video starts by itself** as soon as footage lies there | at most three questions, each with what is assumed; **the work does not wait for the answers** | runs as on the video page: which agent works | what each agent made | the footage, and "your other clips" if the workflow wants them |
| **7. First look** (stills, before the film is drawn) | one sheet: "This is how it will look" | the film step works | | |
| **8. The first video** | the video, and beside it a still row of the shown video. "Say what should be different" | finished | | the video lies here too |
| **9. A sentence** ("no music, and keep my pauses") | what was done with each half: "No music: it adds none, nothing to change. Pauses: the cut is now calm instead of tight." | **only the touched agent or resource blinks**; "1 of 267 things changed" | was / now, and undo | |

## The two types differ in these places only
| | Mine | I admire it |
|---|---|---|
| Videos | 3 to 8 | one is enough |
| Moment 3 | yes | no |
| Rules say | "always (5 of 5)", "usually (4 of 5)" | "seen at 4 to 21 s", and at the top: "a first try, from one video: correct it" |
| What it feels like at the end | "the next one like the others" | "a start"; the chat asks for corrections first |

## When nothing fits
Chat: "Nothing here makes such a picture. Nearest is ...; its skeleton (who writes, who judges) could stay, the picture maker would be new." No workflow is drawn as if it could run. Sacrifice: a user with such a video leaves with nothing that day.

## What the page must be able to do that the app cannot today
1. Take videos **for learning** apart from videos **for making** (today every given file belongs to one video, not to the project).
2. Things "given in advance": a text that holds for every video of the project (letters, colours). Today such a text is given again for each video.
3. Show a rule with the still it came from.
4. Colour signs (emoji) in signs and written lines: no tool draws them.

## Choices that are the owner's
- In which corner the box opens.
- Whether moment 7 (the first look) is shown at all: it comes early, but he said only the final result counts. Sacrifice without it: the longest stretch of waiting stays empty.
- Whether the six or so limits ("it cannot ...") stand in the chat or behind a click. Hidden, the first video disappoints without a reason.
