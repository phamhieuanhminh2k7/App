# About the skill `workflow-builder`, after one test

Test: an Among Us story Short, from a recording. 18 subagents answered a card (5 opus, 13 sonnet), then attach and walk.

**What worked and should stay:** the card; not telling a subagent what the others answered (the best findings came from
answers that did not fit); "a thing, not a job"; the five changes of the walk; "a guess is marked as a guess".

## Where it was unclear, missing or in the way

| Where | The problem | What I decided |
|---|---|---|
| Step 2, `exists` or `missing` | It cannot be filled in without knowing the app, and the skill does not say where the list of what the app has is | wrote "not checked"; section 7 lists every part beyond plain text work |
| Step 3, one subagent per component | Components found in step 4 (19 of the 38 here) have no card. The skill does not say whether they get one | gave them none; they rest on my own judgement, so they are the weakest part of the result |
| Step 3 | Does a thing the user gives get a card? | no: nobody makes it |
| Step 3, cost | 18 fresh subagents used about 1.2 million tokens in all, by the counter, nearly all of it each one's own start-up (about 66,000), for cards of about 400 words. The skill says nothing about it | shared brief in one file, each card written to a file |
| Step 3, saving | "What came back" has to be saved, but the skill does not say how; retyping 18 cards is dear and changes them | each subagent wrote its own card; a command joined them |
| Step 3, the card | "I would ask the user" gave about 40 questions, and the same question with different silent answers (real names or colours) | compared the assumptions by hand; the skill does not say to |
| Step 4, "a fault only eyes can find" | Three different checks hid in one component, "the check" | split by what each compares |
| Step 4, two agents that both need a rule (free areas, names, loudness) | Not in the list of misfits, but it came up in most of the cards | one fixed look sheet |
| Step 4, tools and agents | "Every need to a hand on" gives over 100 rows. By hand, the table (section 3) and the data (section 10) drift apart | wrote one list and made both from it, with a check for things nobody makes or reads |
| "The logic": gate = the user's approval | No word for work that waits for a reviewer, or for a new yes on only the changed lines | described in section 9 |
| Step 5, the walk | "One imaginary video" is easily too kind. The good breaks came from a bad recording | added missing screens, a closed chat, the hero's death |
| Rules, "never invent a part that no card asked for" | Against "add the things nobody sees" in step 2, and against parts that only the walk shows to be needed | kept parts that a card **or** a break in the walk asked for |
| "Components" and "resources" | Section 2 lists things, section 10 lists resources; it is not said that they are the same list. "Maker" in section 2 and "agent" in section 10 likewise | used one list for both |

## What I would change in its text

**1. Step 3, after the paragraph under the card. New:**
> Write the description, the component names and the card once, in one file; each subagent reads only that file and writes
> its card to its own file, at most 400 words. Join the files; do not retype them. A thing the user gives gets no card.
> Tools that only turn one thing into another may share one subagent, one card each. Every fresh subagent costs its
> start-up, whatever the card's length: say the number of subagents before you start.

**2. Step 4, new points in the list of misfits:**
> - **The same thing needed by three or more cards and given by nobody** (who is who, the rules of the subject, the style,
>   the free areas of the picture): make it one shared thing, and make it **early**. Look for these first.
> - **Different silent assumptions**: put all lines "what I assume if he gives none" side by side. Where two makers assume
>   different things about the same question, make one rule that both read.
> - **An order that cannot be filled**: for each maker that works to a plan, say how it answers "this cannot be done", and
>   who then changes what.

**3. Step 4, at its end. New:**
> **Second round.** Every component added in this step that thinks (not a tool) gets its own card from a subagent. Attach
> again. Stop when a round adds nothing; two rounds are usually enough.

**4. Step 5, first sentence. Instead of "Pick one imaginary video and go through the workflow from the first thing to the
last.":**
> Pick one imaginary video with **flawed** input: write down three things that are wrong with or missing from what the user
> gave (the start is cut off, a part cannot be read, the hero loses). Go through the workflow from the first thing to the last.

**5. Step 2, last sentence. Instead of "Mark it `exists` or `missing` in the app; missing changes nothing in the design.":**
> Do not look at what the app has yet. After the walk, compare with the list of what the app has (`<path of that list>`)
> and mark each `exists`, `missing` or `not checked`.

(The path has to be filled in by somebody who knows the app. Marking last also keeps the design from bending.)

**6. "The logic you design in", new lines:**
> - A **fact** carries how sure it is (seen / worked out / guess) and, where a story needs it, since when it is known.
> - A **reviewer** compares one thing with one other thing. Two comparisons that need different knowledge are two
>   reviewers. Say how often it may send back and who ends it.
> - A read is **must have** or **better with**.
> - After a change, only the changed items need a new yes.

**7. "Name every connection by its kind", add the kinds found here:**
> asks back (the order cannot be filled); orders a look (one result tells the eyes where to look); set up once; kept from
> video to video; asked without waiting; tied to a word or event (slides, is not made again).

**8. "What you leave". Instead of "Components: a table":**
> Sections 2, 3 and 10 are the same list seen three ways: components = resources, makers = agents, one connection = one
> agent reading one resource. Write the list once and make the three from it with a small script; the script also says
> which thing has no maker, which has no reader, and where a circle is.

**9. Rules. Instead of "Never invent a part that no card asked for.":**
> Never add a part that neither a card nor a break in the walk asked for. Beside each added part, say which one asked.

## What this test does not show

Whether the workflow is good: it was not compared with one that works, and no card's claim was tried. Also, the
subagents' cards are plausible, not proven; where many of them agree it may be the shared brief speaking.
