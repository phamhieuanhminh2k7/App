# Screen tutorial, taken apart (23 December 2026)

A screen tutorial is a short how-to: a real program, used step by step on a recorded screen.

**Read this first. No video was watched.** The watching tool was not built tonight. YouTube also refused my
download of the words ("sign in to confirm you're not a bot"), and I did not go around that. So this file rests on
web pages only. It can say what is **said** and **done** in a tutorial. It cannot say what it **looks like**.

Marks:
- **WORDS** = from the published words of the video (I read them as a step-by-step summary, not word for word).
- **PAGE** = from a web page or a YouTube search listing.
- **MAKER** = a maker says it about their own work.
- **MY REASONING** = my conclusion. It can be wrong.
- There is **no SEEN mark** anywhere, because I saw nothing.

## 1. How makers say they work

**Robert Talbert, a teacher, about his own videos** ([his post](https://www.rtalbert.org/blog-archive/index.php/2021/06/07/my-video-creation-workflow-for-2021), 2021). MAKER
- He writes every word first.
- He records the voice alone, and cleans the sound.
- Then he plays the voice and records the screen, clicking along with it.
- He cuts mistakes, then adds zooms and arrows. He keeps these few.
- Tools: Camtasia (screen and editing), Audacity (sound), a USB microphone, a second screen for the controls.
- He sometimes skips all this for quick, rough videos.

**Cloudflare's help-pages team** ([their workflow page](https://developers.cloudflare.com/style-guide/how-we-docs/how-we-video/video-production-workflow/)). MAKER
- Start from the written help page. That page is the truth.
- A script is drafted by AI and fixed by a person. A test voice is made before recording, to check the pace.
- Record on a screen of at least 1920x1080. Make the window text big enough to read. Blur private data.
- Add callouts on the parts that matter. The voice must match each step.
- Music sits far under the voice. Captions have short lines.
- A person checks the script before, and the pictures after.
- [When the program changes](https://developers.cloudflare.com/style-guide/how-we-docs/how-we-video/maintenance/): product people tell them. They redo the script, pictures or voice and upload again.

**TechSmith, who make Camtasia** ([their page](https://www.techsmith.com/blog/how-to-update-training-videos-without-starting-from-scratch/); they sell the tool). MAKER
- Not every change in a program needs a new video. Redo it when the viewer can no longer finish the task.
- Record in short separate parts, so only the changed part is redone.
- Keep screen, camera and sound on separate tracks.
- A small change can be covered with a new screenshot laid over the old spot.

**Screen Studio, a recording tool** ([auto zoom guide](https://screen.studio/guide/auto-zoom)). PAGE, from the seller
- It zooms by itself where you clicked.
- Where there was no click, you must set the zoom by hand.
- It also makes the cursor bigger and smoother and can hide desktop icons ([guide home](https://www.screen.studio/help)).

**What this adds up to** (MY REASONING)
- Two orders of work exist. Voice first, then screen (Talbert). Or script, test voice, then record (Cloudflare).
  In both, **the words come before the screen recording**. Some makers surely record first and talk after; I found
  only sellers saying so.
- A zoom needs to know **where the click was**. A tool that records the clicks gets this free. A finished
  recording with no click list does not.
- None of my sources says much about notifications or a tidy desktop.

## 2. The three tutorials

| | A (taken apart) | B | C |
|---|---|---|---|
| Title | How to freeze columns or rows in a list | How to Freeze Panes in Excel | How to Remove Background from Photo in Canva |
| Maker | Exceljet (Dave Bruns) | Kevin Stratvert | Howfinity |
| Program | Excel | Excel | Canva |
| Length | not on the page; the site's videos are about 3 minutes | 3:36 | 3:26 |
| Views | **not known** | about 552,000 | about 850,000 |
| Link | [page](https://exceljet.net/videos/how-to-freeze-columns-or-rows-in-a-list) | [YouTube](https://www.youtube.com/watch?v=525FRQwpnQA) | [YouTube](https://www.youtube.com/watch?v=J1jKrDtJGhU) |
| What I have | its words | title, length, views only | title, length, views only |

**This is weaker than asked.** You asked for three popular YouTube videos, each watched. B and C are popular
YouTube videos, but I could read nothing inside them. I took A apart instead, because its maker publishes its words.
I did not confirm that A is on YouTube.

## 3. Video A, step by step

No seconds: the page gives no times. "Screen shows" is what the words imply. Nothing about zooms, highlights,
callouts or captions is known, so that column says "unknown" for the whole video.

| Step | What is said (in short) | What the screen must show | What is done | Laid over |
|---|---|---|---|---|
| 1 | Headers can stay visible in a long list; here is how | a long table with a header row | nothing | unknown |
| 2 | Look at this example | the same table | nothing | unknown |
| 3 | Scroll down and the headers are gone | header row leaves the screen | scroll down | unknown |
| 4 | Scroll right and the company name is gone | name column leaves the screen | scroll right | unknown |
| 5 | Now the sheet is hard to understand | rows of data with no headers or names | nothing | unknown |
| 6 | Excel has three freeze choices, on the View tab | the View tab, Freeze Panes menu | menu (maybe only shown) | unknown |
| 7 | Freeze the top row; undo with Unfreeze | header row stays while scrolling | click Freeze Top Row | unknown |
| 8 | Freeze the first column; undo | name column stays | click Freeze First Column | unknown |
| 9 | For both: pick the right cell first | the cell below the headers and right of the names | click the cell, then Freeze Panes | unknown |
| 10 | If the sheet has more above the data, pick the first data cell | a sheet with extra things around the table | click the cell, then Freeze Panes | unknown |
| 11 | Freezing does not change printing | unknown | nothing | unknown |
| 12 | Practice file is in the paid course | unknown | nothing | unknown |

The shape (WORDS): **problem shown first** (steps 1 to 5), then **the menu**, then **three fixes from easy to hard**,
then **one harder case**, then **a warning and an ending**.

## 4. The tree: what had to exist

```
The tutorial
|- the voice ............................................................ WORDS
|  |- the script, one short part per step .............................. MY REASONING (order: see section 1)
|  |  |- the right steps, in the right order ........................... from someone who knows Excel
|  |  |  '- checked in the real program ............................... the program itself
|  |  '- which mistake the viewer has ("my headers disappear") ........ from knowing the viewers
|  '- a speaker or a made voice ........................................ a person, or a voice service
|- the screen recording ................................................ WORDS (it speaks of what is on screen)
|  |- the program, installed and working ............................... ONLY THE USER
|  |  '- a licence or account ......................................... ONLY THE USER (Excel is paid)
|  |- example data .................................................... WORDS (a long list with company names)
|  |  |- long enough to scroll down ................................... WORDS (step 3)
|  |  |- wide enough to scroll right .................................. WORDS (step 4)
|  |  |- a second sheet with extra things above the table ............. WORDS (step 10)
|  |  '- made up, or real data the user may show ...................... user, or made by us; no real private names
|  |- a clean screen: window size, big enough text, nothing private .... MAKER (Cloudflare)
|  |- the file reset to "nothing frozen" before each part ............. MY REASONING (steps 7 to 9 each start fresh)
|  '- someone or something that moves the mouse ........................ a person, or a program that drives the screen
|- zooms and callouts .................................................. unknown in A; MAKER (Talbert, Cloudflare) use them
|  |- where on the screen each click is ................................ from the recording (click list) or by looking
|  '- when it happens ................................................. from matching the voice to the recording
|- captions ............................................................ unknown in A; MAKER (Cloudflare)
|  '- the words and the second of each ................................. from the voice
|- the practice file at the end ........................................ WORDS (step 12)
'- title and chapters .................................................. MAKER (Cloudflare)
```

**What hangs on what** (MY REASONING)
1. The task and the program come first. Nothing can start without the program.
2. The example data is built **to make the problem visible**. So it depends on the script: step 4 needs a wide table.
3. The script and the recording must agree. If one changes, the other must be checked.
4. Zooms, callouts and captions hang on both: the place comes from the recording, the moment from the voice.
5. If the program changes, the steps, the recording and the zooms of that part are redone. Other parts can stay.

**Only the user or the outside world can give:** the program and its account; the choice of what to teach;
permission to show any real data; and the truth about whether the steps work in the version the viewer has.

## 5. What the three share, and where they differ

I can say very little, because B and C were not opened.
- **Share** (PAGE): each is one small task in one named program. The title is the task, in the words a person would
  search. B and C are both about three and a half minutes.
- **Differ** (PAGE): A and B teach nearly the same Excel task. C is a design program, where the result is a picture,
  not a table. A comes with a practice file (WORDS). C's program runs on a website (general knowledge, not checked
  in the video).
- **Not known:** whether B and C show a face, a greeting, music, zooms, captions or a subscribe request.

## 6. Rules of the kind

None is marked SEEN. Treat them as **to be checked by watching**.

| Rule | Where it comes from |
|---|---|
| One video, one task. The title says the task. | PAGE (all three titles) |
| Show the problem before the fix. | WORDS (A, steps 3 to 5). One video only |
| Easy way first, general way after. | WORDS (A, steps 7 to 10). One video only |
| Say how to undo. | WORDS (A, steps 7 to 9). One video only |
| What is said and what is done happen together. | MAKER (Talbert, Cloudflare) |
| Text on screen must be readable. | MAKER (Cloudflare) |
| Nothing private on screen. | MAKER (Cloudflare) |
| Zooms and arrows help, but keep them few. | MAKER (Talbert) |
| The steps must work in today's program. | MAKER (Cloudflare, TechSmith) |
| Build in short parts so one can be redone alone. | MAKER (TechSmith) |

## 7. What is not verified

- **Everything about the picture:** zooms, cursor, highlights, callouts, captions, face, window size, speed, cuts.
- **Everything about the sound** except A's words. I cannot hear.
- A's words were read only as a summary. Its length, view count and YouTube copy are not known.
- B and C: nothing inside them.
- Times of any kind: no tutorial here has a second-by-second record.
- How Kevin Stratvert, Howfinity or Exceljet work. I found no account from them.
- **To finish this properly:** watch B and C (with the watching tool, when it exists, and only if YouTube allows),
  then add the seconds and the "laid over" column.
