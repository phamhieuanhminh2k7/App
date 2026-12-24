# How the workflow-builder skill held up in eight uses (23 December 2026, night)

The skill file itself is not changed. This is what I saw in the eight workflows, their work folders and their clock
times, and what I would change in the text. Letters: A = 2D animation, L = long talk cut, S = screen tutorial,
G = gameplay highlights, F = faceless stock short, K = cooking short, P = product review, D = data story.

**The short answer.** The skill works. Eight helpers got eight workflows of the same form that can be laid side by side,
each in about 5 minutes after the study of the video was done (L took longer, because it waited for the video made by
hand). Its best parts are the cards ("what I assume if he gives none") and the walk with real faults. Its three weak
places: it lets a workflow be built without anyone having seen such a video, its page about the app is out of date, and
nobody tests the result with a simple agent as you want it tested.

## 1. What held

| Part of the skill | What it gave tonight |
|---|---|
| Cards from helpers who cannot see each other | contradictions nobody would have seen: tall or wide (P), 30 or 60 pictures a second (+9), "one recording per step" or "one press per shot" (K), "um" kept or cut (L) |
| "If my order cannot be filled" | the ladder of ways out (F), the table of lost shots (K), "tool asks back" (S, F) |
| Fold into few agents | 7 to 11 boxes in all eight. "About ten" is right |
| The dearer way not taken | written by all eight, beside each agent or in a table; this is the part closest to how the owner thinks |
| The walk | changed the drawing in all eight |
| One list, tables made from it by a script | all eight could prove that every thing has a maker and a reader and nothing waits for itself |

## 2. Where helpers left the order

| Use | What happened | How I know | Why it matters |
|---|---|---|---|
| A | opened the page of what the app has after the cards, before agents and walk | says so | the design may bend to the app |
| F | opened it right after the first cards | says so; "changed no part because of it" | the same |
| A | added four things after the cards (channel sheet, shelf, layouts, stills) and ran no second round | says so | nobody answered as their maker |
| L | wrote the card of the added component itself; the three helpers were "used up" | says so | the designer agrees with itself |
| G | the second round's card was written by the designer | says so | the same |
| P | used the smaller model for the story group; the skill asks for the stronger one | says so: it was told to | not known whether it cost anything |
| K, P, D | no second round, because no new thinking part came out | K and P say so; D has no card for it | allowed by the skill |
| L, S | the helpers answered from a brief written before the study of the kind was read. It had been saved in a second folder with a look-alike name | both say so | cards rest on general knowledge |
| A, L, S | nobody saw one video of the kind. "The finished video" is reasoning | all three say so | everything about the look is a guess |
| all | added a section 12, "a first real run on this PC". The skill does not know it; the task asked for it | sections 1 to 11 are the skill's | it turned out to be the bridge from paper to a run |

Two of eight opened the app's page too early although the skill says twice not to. So the text alone does not hold it.

## 3. What the skill does not say, and they had to decide

| Question | Who met it | What they decided |
|---|---|---|
| How is a video "seen" by an agent that only sees single pictures? | all | five got sheets of small pictures made by somebody else; three went without |
| How do I say an agent must NOT get something? | L, S, K, D | a sentence in the text. The data has no field, so someone may later "repair" the missing line. (An earlier use, "talking video" of 22 December, had already asked for a line in the card) |
| How do I write "a tool asks back" in the data? | S, F | not at all: only in the table of section 4 |
| May a checker read a thing before your yes? | A | the walk broke on it. A made two things: a draft without a stop and a checked one with a stop |
| How many helpers are normal? | all | three each. The skill says "at most 8" |
| What if a video of the kind was really made by hand? | L, D | took its real faults as the three flaws of the walk |
| What stands on the pages for the one who builds next? | all | section 12, each in its own form |
| What does "exists" mean for the app? | all | the old page. Several write that the app has no asking back; Build 2 has it for agents |
| Does the story sometimes come late? | L, G, S | no writer; the skill's example "one writer" was rightly dropped |

## 4. What cost time for nothing

| What | How much | Who |
|---|---|---|
| Each helper wrote its own `flow.py`: 113 to 165 lines, with the same three functions and mostly the same work | eight times one small program | all eight |
| Working from the wrong folder: a study saved in a twin folder, found too late | the cards of two uses rest on less than was known | L, S |
| The section 4 table: about 40 to 65 rows. Complete, but nobody sees the shape in it | the reader's time | all |
| The brief: the same card and rules copied out again | small | all |
| Marks "exists / missing" from an out-of-date page | must be done again | all |

Not for nothing: three fresh helpers per use, 24 in all. By the skill's own number (about 60,000 tokens each just to
start) that is near one and a half million tokens. It is the dearest part, and it is also where the contradictions came
from. Three was enough; I see no kind that suffered from not having eight.

## 5. The exact changes I would make

| # | Where | Change | Asked for by |
|---|---|---|---|
| 1 | Step 1 | **Add:** "Look at two real finished videos of this kind as sheets of pictures (at least one a second for a Short, one at every change for a longer one), and read their words if there are any. If you cannot, stop and say so: ask for a file or a link. Do not go on from general knowledge." | A, L, S |
| 2 | Step 1 | **Add:** "Write for each layer: seen, read, or my reasoning. What you could not hear or see moving is a line of its own." | all studies did it by themselves |
| 3 | Step 3, before the brief | **Add:** "The brief is written after the study, from it. Check that the study lies in the same folder you work in; use paths from the app's folder, never whole ones." | L, S |
| 4 | Step 3, the card | **Add a line:** "I MUST NOT SEE: (what would spoil my judgement; not at all, or not before my first work; or nothing)" | L, S, K, D |
| 5 | Step 3, the card | **Add to "if my order cannot be filled":** "First what I can put in its place without asking, in order; then whom I ask." | F, K, G, L, D |
| 6 | Step 3, number | **Change** "At most 8 subagents" **to** "Three is usual, five at most, the second round's one included." | all eight used three |
| 7 | Step 3, second round | **Change to:** "Any added thing that thinks gets its card from a helper who did not design it. Never write it yourself. If you added none, say so in one line." | A, L, G |
| 8 | Step 4, gates | **Add:** "Checkers, and the tool that makes a thing watchable, must work before the yes. So make two things: the draft (no stop) and the checked one (stop)." | A |
| 9 | Step 4, notes | **Add:** "For each thing he can look at: which notes could he give, and which one agent takes each? If two could, name on the thing itself who ordered which part." | A, G, F, D |
| 10 | Step 4, kinds of connection | **Add the names found tonight:** must not see; held back until it has looked; a tool asks back; sent back by code; asks the tool to grow; way out decided beforehand; you make it to an order; happens once; never assumed; tied to a beat. Keep the sentence "name the new kind": it found all of these | all |
| 11 | Step 4, wrong pictures | **Add:** "Ask of every picture or sound: can it mislead although every part of it is right? Who sees that, and does he look in the middle of a movement?" | D, A |
| 12 | Step 6, flaws | **Add:** "If a video of this kind was really made, by hand or by the app, take its real faults. Else invent three." | L, D |
| 12b | Step 5, the end | **Add:** "Then draw the smallest form that still gives a whole video, and say what each box you left out would have added." | A, L, S: 11, 10 and 10 boxes on paper, 4 in the first real form |
| 13 | Step 6, new last part | **Add:** "Give sections 3 to 7 to the smallest model with nothing else. It writes down every question it has. Each question is a hole: mend it, or say why it stays." This is the owner's own test. It was done for the six kinds of 22 December (141 questions) and by none of tonight's eight | all eight lack it |
| 14 | Step 6, the app's page | **Change:** do not read a page written by hand. Let a small program ask the app what it has: its tools, its kinds of things, its kinds of agents. Until then: bring `WHAT THE APP HAS.md` up to date with Build 2 | all |
| 15 | Step 6, order | **Change:** the one who starts the use gives the app's page only when the walk is handed in. A rule alone did not hold | A, F |
| 16 | What you leave | **Add section 12:** "A first real run: which agents work with only a text; which code must be written first, in order; what you must give; when it has passed; what it cannot show." | all eight wrote it |
| 17 | What you leave, section 4 | **Add:** "Above the table: the five to ten connections that matter most, one line each." | all; the use of 22 December asked for it too |
| 18 | What you leave, section 11 | **Add fields:** `must_not` (things an agent never gets), `asks` (whom it may ask, also for a tool), `instead` (what stands in, in order). Say which of them the app does not know yet | S, F, L, K, D |
| 19 | Beside the skill | **Put one finished `flow.py` there** (list in, tables and checks out). Each use writes only its list | all eight wrote it again |
| 20 | Rules | **Add:** "Never put a stop on the choice of story or angle in a kind where he gives only a topic. Offer the chosen one and name the others below it." D did this against the advice of the video made by hand. L asks him to pick one of three; there he picks from what somebody else said, not a story to write. **Whether that is right for him, only he can say** | D, L |

**First to change:** 1, 4, 13, 14 and 19. They cost a few lines each. 1 stops blind workflows. 13 is the owner's test.
14 stops wrong marks. 19 saves a program per use.

## 6. What only a real run can teach

The skill ends on paper. Tonight's first real runs needed three things it does not touch:
1. **The agents' texts.** The drawing says what an agent reads and gives. In the long talk cut the editor's text was
   about 45 lines: rules of length, of whole sentences, the exact form of the answer.
2. **The form of each list, exact enough for code.** "101 to 117 | why it is in" is what let code cut without a question.
   A mark on the lines that follow without a pause mended the joins between the first and the second run of L.
3. **A smaller first drawing.** 10 boxes on paper became 4 in the first run (L), 11 became 4 (A), and for S (10) its maker names 4. What was left out was
   written down. That should be a step: "the smallest form of this workflow that gives a whole video".

4. **What the app itself does wrong with a kind that is not an Among Us Short.** A: plates cannot leave the picture. L: a
   reviewer undid a note. Neither can be found on paper. So add to step 6, changes: "He gives a note, it is done, and then
   a reviewer wants the opposite. Who wins, and is he asked?" (asked for by L; no walk of tonight had it).
5. **The card of what a tool can and cannot do** must stand in the agent's text. In A one missing line about the edge of the
   picture cost about a fifth of the credits.

## 7. Not verified
- Clock times come from when files were last saved. They do not show the time before the first file.
- I did not see the helpers work, only what they left. "Left the order" is mostly what they say about themselves.
- Whether three helpers find as much as five: nobody compared.
- Whether the changes help: none was tried.