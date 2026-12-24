# The part "Words", and the part "Sound" behind it (24 December 2026)

A **part** is an agent with its own small tools that plugs in behind any FINISHED main picture. Take it out and the video is still whole.

## Words, exactly
| | |
|---|---|
| **Reads** | one thing only: *What each place is like*. In it, for every place it was given: seconds, words with the real second of each, what is said before and after, how long the voice is silent, the colours of the main picture there, and (for words over the picture) the calm box |
| **Works, in order** | 1. find the stressed word of each place 2. choose the one act that shows its meaning 3. write the screens (the score of the skill `words-on-screen`) in the video's own colours and letters 4. name a sound where one is really wanted |
| **Gives** | *The words' scenes*: for each place an **insert** (the words are the whole picture) or an **over** (the words lie in a calm box of the picture) |
| **Who gives it its places** | the **Allocator** (as in "Among Us Short"). Words never takes a place itself |
| **What it hands on** (written by code, not by the agent) | *Log of places*: from, to, which box, which words, so that nobody else sits there. *Hits*: what strikes, falls, splits, by second and strength |
| **Who reads the log** | whoever lays something on the film after it: effects, animation, side things (no subtitle or sticker there), the reviewer. **Who reads the hits**: Sound |

Around it, all code: *Measures the main film* (at every breath of the voice: does the picture stand still, has it a calm box, how long is the silence), *Describes the places*, *Draws the words* (each place with the picture before and after), *Joins the words* (the main film's sound is copied untouched, its pictures outside the places stay). A crew of eyes looks at each place and sends back to Words.

A place that is still wrong after the send-backs is not taken: the main picture stays there, and the log says so.

## Sound, exactly
| | |
|---|---|
| **Reads** | the script, the seconds of the words, the hits, the log of places |
| **Gives** | a **Sound request**, rows in plain words: `s1 \| at 5.03 \| a heavy book falling shut, dry \| 0.4 s \| strong \| the word "close" lands`; for music from, to, character, where it stops |
| **Then** | the resource *Your sounds* is asked of the user (the engine's own "asked by"; it is the pattern of the project "Count shorts"). He names his files by the row (`s1 thud.wav`), or says he has none |
| **A tool, no model** | *Places your sounds*: lays each file with its real beginning on the moment, levels it against the measured voice (strong 5, middle 9, soft 14 dB under it; music 20 under it while somebody speaks), never repeats, never makes one. It names rows without a file and files without a row |

## Three workflows (as data in `paper/*.flow.json`; the builder takes all three)
The same ten boxes each time. Four wires change (which film, which word times, which text, what tells what the picture shows) and two texts: where words belong in this kind, how they look in it.

| | Data story | 2D explainer | Talk cut |
|---|---|---|---|
| Main picture | charts moving on words | drawings acting every sentence | a person talking, or captions on dark |
| **Hook** | the chart keeps it: its number is the cover | the drawing keeps it | WORDS: the sentence the piece was cut for |
| **A number** | the chart, always | WORDS: a drawing cannot hold a number | WORDS, over the picture, on the word |
| **A turn** | WORDS: a sentence without a number ("Not even close") | WORDS: the question ("so who pulls the strings?"), the "not" | WORDS: "but", "actually" act once |
| **The ending** | WORDS just BEFORE the last picture, a breath; or on it, if the picture is weaker than the sentence | WORDS only when the joke lies in the words | the last sentence, quiet |
| How | 3, at most 4 inserts, under a fifth of the film | 2, at most 3 inserts, on a colour of the drawn world | mostly over, one insert a minute; there the quiet caption line is left out |
| What the Allocator must hand over | line, first and last word, insert or over, why. It reads where the picture WAITS and which words have an event in the chart | the same; it reads the picture plan: a mechanism shown for the first time is never covered. Measured on the real film: the picture never waits, so each place costs a drawing | the same, and: who speaks (colour), where the face is, where the caption line has to be left out |

**Allocate before or after the main picture?** After, here: the measures are true, and the part plugs into any film. It costs a few seconds of drawing that nobody sees. With expensive pictures (the 2D explainer: about 550 credits a shot) allocate before the shots are drawn.

## What does not fit yet
- The tools take upright film, 1080 x 1920, 30 pictures a second. The talk cut of 5 minutes is wide: on paper only.
- A calm box is not found on filmed people (everything moves a little): the talk cut needs a face finder.
- The talk tools give no word times in the form the measuring tool reads; the 2D explainer (tried on its film) and the data story (ran whole) do.
