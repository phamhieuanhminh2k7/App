# Words for a short how-to (web reading, 23 Dec 2026)

PAGE = a source says it. GUESS = mine.
[VdM] = [van der Meij & van der Meij 2013](https://ris.utwente.nl/ws/portalfiles/portal/6827789/s4.pdf).

## 1. How good ones word it
- First sentence: state the goal, casually, before the steps (PAGE [VdM] 4). Exceljet opens with when you would want this.
- One action with its object, verb first; say where before what: menu, then item (PAGE [VdM] 6; [Microsoft](https://learn.microsoft.com/en-us/style-guide/procedures-instructions/writing-step-by-step-instructions)).
- Say the step just before it happens, never late (PAGE [VdM], citing Morain & Swarts). Words and picture together ([contiguity](https://assets.cambridge.org/97813166/38088/index/9781316638088_index.pdf), seen as a search summary).
- Then say or show what the program did (PAGE [VdM] 6.2). Mark the spot (6.3).
- Only what is needed to do it; little theory (PAGE [VdM] 5; [minimalism](https://www.instructionaldesign.org/theories/minimalism/), which also asks for help recovering from mistakes).
- Conversational "you" helps learning; [a review](https://pmc.ncbi.nlm.nih.gov/articles/PMC5132380) also advises 185-254 words a minute, but from lecture courses.
- For software: conversational, not fast, with 2-5 s extra rest at natural breaks (PAGE [VdM] 3.1). GUESS: 120-140 words a minute, so 90-130 words in 45-60 s.
- Steps: Microsoft says at most seven. [VdM] cites 15-60 s as a good length. GUESS: 3 acting steps plus the undo.
- End: [VdM] 8 invites practice. GUESS for a Short: show the result working, give the undo, stop.
- [VdM] prefers speech to on-screen text; but many watch silent ([NN/g](https://www.nngroup.com/articles/instructional-video-guidelines/)), so captions stay, short.

## 2. What goes wrong for followers
|Trouble|Cause in the video|Source|
|---|---|---|
|Pausing, rewinding again and again|creator's pace, many steps in one video|[NN/g](https://www.nngroup.com/articles/instructional-video-guidelines/)|
|Missed detail|fast act, tiny change on screen|[SoftVideo](https://kixlab.github.io/website-files/2022/iui2022-SoftVideo-paper.pdf)|
|Result differs; lost|unshown step, other data or version|[Excel comments study](https://arxiv.org/html/2404.07114v1): of 360 comments, 65 unexpected behaviour, 26 missing steps, 61 version|
|Cannot read or keep up|small interface on phones, too fast|same, 35 production|
|Does not understand|a term or prior step assumed|same, 70|
|Cannot use it on own sheet|one example, no rule|same, 78|

## 3. The model: [Exceljet](https://exceljet.net/videos/how-to-freeze-columns-or-rows-in-a-list)
(Read by summarising fetch; about 375 words.)
Order: when you need it; what the lesson covers; a big table; scroll down, headers go; scroll right, names go; why that hurts; three choices and their menu; top row, result, undo; first column, result, undo; both (pick the cell, choose, result, undo); when this option matters; does not affect printing.
Rules to take: show the pain before the cure; easiest first; undo right after each act; give the cell rule, not only the clicks.
Do not copy: the lesson announcement; results claimed, not shown by scrolling; the length.

## 4. The facts
**Excel** ([Microsoft](https://support.microsoft.com/en-us/Excel/get-started/freeze-panes-to-lock-rows-and-columns)):
- View > Freeze Panes > Freeze Panes keeps rows **above** and columns **left of** the selected cell. B2 keeps row 1 and column A.
- Same menu: Freeze Top Row, Freeze First Column. These take the top row or first column **now visible** (Exceljet).
- Undo: View > Freeze Panes > Unfreeze Panes.

**Google Sheets** ([help](https://support.google.com/docs/answer/9060449?hl=en)):
- Select a row, column or cell; View > Freeze; pick how many. Items: "Up to row N", "Up to column X" ([Zapier](https://zapier.com/blog/how-to-freeze-columns-google-sheets)).
- Undo: View > Freeze > No rows / No columns.
- A grey bar at the top-left corner can be dragged instead (Zapier).
- Trap: "Up to" appears to **include** the selected line (inferred from Zapier's example), while Excel excludes it. Check in the real program before saying it.
- Not confirmed on Google's page: the "1 row", "2 rows" labels.

## 5. Ten rules (examples are mine)
1. Open with the pain or goal. Good: "Scroll down and your headers vanish." Bad: "Hi, today we will look at freezing."
2. One act a sentence. Good: "Open *View*." Bad: "Open View, pick Freeze, then choose one row."
3. Place, then act. Good: "In the *View* menu, click *Freeze*." Bad: "Click Freeze, which is in View."
4. Exact screen names. Good: "Click *Freeze Top Row*." Bad: "Hit the lock option."
5. Act falls on the name, words first (`^`). Good: "Now click ^*Freeze*." Bad: "I have just clicked Freeze."
6. Show the result by moving. Good: "Scroll: row one stays." Bad: "It is now frozen."
7. Short lines, about 10 words at most (GUESS). Good: "Pick cell B2." Bad: "What you will want to do here is select B2."
8. State the rule behind a chosen cell. Good: "Everything above and left of B2 stays." Bad: "Just click B2."
9. Give the undo. Good: "To undo, choose *Unfreeze Panes*." Bad: "You can always change it."
10. End on the result; no sign-off. Good: "Headers stay. Done." Bad: "Thanks for watching, like and subscribe."

## Does not work, not tried
- Twente's summary page and core.ac.uk: 403. A HAL paper: bot wall, left alone.
- Not read: Mayer's book, the 2022 eleven guidelines. Not tried: any menu in a real program.
- No source gives numbers for 60 s upright video.

## What the tool lacks
- Not checked: a warning for too many words or two acts in one `say`; the card names neither.

## My own wrong turns
- Full accented path failed; relative worked. Type: trusting a typed path.
- The fetch tool could not read PDFs; my script did, at the third try. Type: taking a tool's "no text" for the source's.
