# A 5-minute video cut from one long talk: the workflow (23 December 2026)

Made with the skill `workflow-builder`, on paper: no agent of the app ran for this drawing. While it was drawn, another
helper really made one such cut by hand (`result\cut v1.mp4`, notes in `work\what it took.md`). What went wrong there is
the flaw list of the walk in section 9, and it changed the drawing.
Three helpers answered as the makers of the components (their cards: `work\cards A.md`, `B`, `C`); they did not see
each other's answers. One component was added while attaching; I wrote its card myself (`cards D.md`), because the
three helpers were used up. The tables of sections 2, 3, 4 and 11 are made by `work\flow.py` from one list, which also
checks that every thing has a maker and a reader and that nothing waits for itself.

**Two things to know about how sure this is.**
- **The look was not watched.** `BREAKDOWN.md` says so itself: no picture of a real clip was seen tonight. Everything
  below about views, captions, plates and jump marks is an assumption until somebody watches three clips.
- **The brief for the helpers was written before I found `BREAKDOWN.md`** (it had been saved in a look-alike folder by
  mistake). The brief said "three to ten passages". The breakdown suggests less: one stretch of the
  talk, a few cuts inside. I corrected this in section 1. The cards hold for both, because they speak of passages,
  not of a number.

**What is special here.** Nothing is written, spoken or drawn new. The whole work is **choosing**, and then **not
lying** by the way it is cut. So there is no writer, no voice maker, no music agent. The heart is one agent that reads
the whole talk, and one that holds the cut against the whole talk.

## 1. The finished video
Four to six minutes, wide. One question or one claim of the talk, from its first strong words to its finished thought.
From the bottom up:
- **The picture:** the recording's own film: a wide view, near views of the speakers, or two call windows. The one who
  speaks is seen. If the recording has sound only: a plain still background. (Not watched.)
- **The sound:** the recording's own voices, evened out in loudness, nothing added. Most "um"s stay.
- **The piece:** usually **one stretch of the talk with a few cuts inside**: side tracks of 15 seconds and more,
  advertising, repeats. Sometimes a second passage from elsewhere that belongs to the same thought. Every piece begins
  and ends on a whole sentence, in a quiet gap. (Read in rules of people who cut such clips; how many cuts real clips
  have is not known. The cut made by hand tonight fits: 5 minutes 20 seconds out of one stretch of under 7 minutes,
  7 passages in their own order.) A question, an answer, a doubt and an ending hold it together, not a row of good moments.
- **The captions:** every word, a few at a time, low in the picture, spelled right. (Not watched.)
- **Laid over:** each speaker's name once, the question as a line, a small mark where time is skipped, at the end the
  name of the full talk. (Not watched.)
- **Beside the video:** a title that says the claim, with the guest's name if he is known; one or two sentences with
  the link to the full talk.

It must make sense to somebody who never saw the talk, and the speaker must agree that he said and meant this.

## 2. Components
| Component | What it is | Made by | Today |
|---|---|---|---|
| The recording | the whole talk in one file, one to three hours, film with sound or sound only; its sound is the only sound of the video | the user gives it | partly: the app takes a film file; a talk of hours or sound only: not checked |
| His wish | what he wants or refuses, who is who, names spelled right, the text of the talk's own page (names and terms stand there), whether it may be published; every line may be empty | the user gives it | exists as text |
| House look | caption lettering and its zone, name plates, the background for sound without picture, the length wanted, loudness, how far a picture may be enlarged; given once and kept | the user gives it | missing: nothing is kept from video to video |
| Word times | every word of the talk with a number that never changes, its start and end second, and how sure the tool is; also as readable text | Ears | partly: words are timed only where the text is known; a long talk without text: missing |
| Voices | who speaks when, as voice A, B, C on every word number; talking over each other is marked | Ears | missing |
| Sound marks | every quiet gap with exact edges, places unsafe to cut, loudness; laughs only if they can be found | Ears | partly: silences and loudness of one sound file are measured; not as a list for a skill |
| View log | each stretch of the film: which view, one picture of it, where faces and burned-in text are; or the one line 'sound only' | View finder | missing |
| Fine words | the chosen passages heard a second time by the bigger, slower speech model: better words and seconds under the same word numbers; every word marked where the two hearings differ | Ears | missing |
| Topic map | the talk as subjects in order, by word numbers: where a question is asked, where its answer ends, where it is taken back later; advertising marked | Talk editor | exists: a list by one model |
| People and terms | voice A is who; names and special words spelled right, the wrong forms heard, where each comes from, and what is unsure | Talk editor | exists: a list by one model |
| Three ideas (gate) | three to five possible pieces: the question, the line of thought, the opening words, the length, why a stranger would watch, the risk | Talk editor | exists: a text with a gate |
| Cut list | the chosen piece: each passage from word number to word number with its exact words and speaker, in play order; what is taken out inside; the opening line | Talk editor | exists as a whole list; a row cannot live alone |
| Title and lines | the title and two spares, the question line for the screen, the line and the short description that name the full talk | Talk editor | exists: a text by one model |
| Truth report | per fault: the passage or title, the words elsewhere in the talk that prove it, the smallest repair; and jumps that must be shown openly | Truth reviewer | exists: a reviewer that sends back |
| Stranger's report | what somebody understood who read only the cut, and each place where he was lost | Stranger | exists: a reviewer that sends back |
| Joined piece | the passages cut out and joined, sound evened out, nothing laid on it | Cutter | missing: no cut by spoken words (cutting by seconds exists) |
| New times | for every kept word its old and its new second; every join with the time skipped | Cutter | missing |
| Join report | per join what code can measure: a chopped word, a click, a jump in loudness, no quiet gap found; the words heard again from the joined sound beside the words ordered; the joins a person should listen to | Cutter | missing |
| Caption draft | every word said on its new second, cut into groups of three to six by rule, right spelling put in, speaker beside it | Cutter | partly: captions from word times exist; line breaking for this kind is missing |
| Captions | the draft with badly broken lines repaired; where there is no film, the speaker shown | Picture editor | partly: captions from word times exist; repaired lines: not checked |
| Picture plan | for every moment of the cut which view or picture size, and how each join is hidden or shown openly | Picture editor | exists as a list; nothing carries it out by itself |
| Things laid over | name plates, the question line, marks where time is skipped, the end line: text, seconds, place | Picture editor | partly: text timed to words exists |
| Preview | the whole video small and quick, with everything on it; rows of pictures around every join; the clashes code can find | Render | partly: any moment can be looked at as a picture; rows of pictures around joins are missing |
| Last check | per fault: the second, the picture or words that show it, whose it is; and what nobody could judge, with the seconds to listen to | Last checker | exists: a reviewer that sends back |
| Final video (gate) | one wide file made from the original recording, with title and description beside it and the open doubts | Export | exists: export, also in the wide shape; from cuts by words: missing |

Left out on purpose: a **thumbnail**. The breakdown names it, but no card asked for it, and it is a second small
picture job that needs only the title and one good still. It can be added later without touching the rest.

## 3. Agents
Ten boxes: five think, five are tools.

| Agent | Kind | Its works in order: reads -> gives |
|---|---|---|
| Ears | tool (code) | 1. time every word; tell the voices apart; mark gaps and loudness: The recording, His wish -> Word times, Voices, Sound marks<br>2. hear the chosen passages again with the better model: The recording, Cut list, People and terms, Word times -> Fine words |
| View finder | tool (code) | 1. find every change of view; take one picture of each, mark faces and text: The recording -> View log |
| Talk editor | one model, Opus 5.6 | 1. read the whole talk and map it; say who is who and spell the names: Word times, Voices, His wish -> Topic map, People and terms<br>2. offer three to five pieces: Topic map, Word times, People and terms, His wish, House look, View log -> Three ideas<br>3. cut the chosen piece by words; write title and lines: Topic map, Word times, Voices, People and terms, Sound marks, His wish, House look (after the yes to Three ideas) -> Cut list, Title and lines |
| Truth reviewer | one model, Opus 5.6, a reviewer that sends back | 1. hold the cut and the title against the whole talk: Cut list, Title and lines, Word times, Voices, People and terms -> Truth report |
| Stranger | one model, Sonnet 5.6, a reviewer that sends back | 1. read only the cut and say where it is lost: Cut list, Title and lines -> Stranger's report |
| Cutter | tool (code) | 1. move each edge into the nearest quiet gap; join, even out the sound; measure every join and hear it again as words; break the words into caption lines: Cut list, The recording, Fine words, Sound marks, People and terms, Voices, House look, Truth report, Stranger's report -> Joined piece, New times, Join report, Caption draft |
| Picture editor | one model, Sonnet 5.6 | 1. put each name to a face; choose the view for every moment and hide the joins; place name plates, lines and jump marks; repair caption lines that break badly: New times, View log, Voices, People and terms, Title and lines, Truth report, House look, Caption draft -> Picture plan, Things laid over, Captions |
| Render | tool (code) | 1. draw everything into a quick preview; find clashes and unreadable places by code: Joined piece, Captions, Picture plan, Things laid over, View log, House look -> Preview |
| Last checker | one model, Opus 5.6, a reviewer that sends back | 1. hold the preview against what was ordered: Preview, Join report, Cut list, Fine words, Picture plan, Things laid over, People and terms -> Last check |
| Export | tool (code) | 1. make the full-size file from the original: The recording, New times, Joined piece, Captions, Picture plan, Things laid over, House look, Title and lines, Last check -> Final video |

**Why these and not more. The dearer way not taken is named each time.**
- **Talk editor** is one agent for the map, the names, the ideas, the cut and the title. Each needs the whole talk in
  the head. The dearer way: an agent for each; every one of them would read 25,000 words again, and "take the other
  story" would have to be told to four of them.
- **Truth reviewer** stands apart from the editor and reads the **whole talk itself**, not the editor's map. This is the
  one place where reading twice is worth its price: what the editor missed, his map misses too. The cheaper way (read
  only around the cuts) was refused, because its own card says that the take-back an hour later is then missed.
- **Stranger** is the smallest agent. It must NOT know the talk, and the Truth reviewer must know all of it. So one
  agent cannot be both. It reads about a thousand words with the small model.
- **Picture editor** is one agent for views, joins, name plates, lines and marks: they share the same free space of
  the picture. The dearer way: a plate agent beside it, and a log of free places between the two.
- **Last checker** compares one thing (the preview) with one other thing (what was ordered). It does not ask again
  whether the cut is true or clear; that was settled before anything was joined.
- **Captions are drafted by code and only repaired by the Picture editor.** Code puts the words on their seconds and the
  right spelling in. The dearer way: a model types a thousand words again, and can mistype them. The cheaper way (code
  alone) broke in the walk: some lines break badly, and a note of his would have landed on a tool that cannot read it.
- **Ears hear twice.** Once quickly through the whole talk, to choose; once slowly with the better model, only the
  chosen minutes. The dearer way: the better model through the whole talk (about a minute for each minute of talk).
- **Ears** and **View finder** go through the **whole** talk, not only the chosen piece. That costs minutes of the PC, but no
  model work, and it is kept: the second and third cut from the same talk begin at the Talk editor. It also says at
  once that a recording has no picture.

## 4. Connections
| From | To | Kind | What passes | | Why |
|---|---|---|---|---|---|
| the user | Ears | the user gives, at the start | The recording | must have | the only source of words and seconds |
| the user | Ears | the user gives, asked without waiting | His wish | better with | names given beforehand are misheard less; the number of people helps to tell voices apart |
| Talk editor | Ears | orders a listen (where to hear closer) | Cut list | must have | the better model is slow: about a minute for a minute of talk, so it hears only what was chosen |
| Talk editor | Ears | gives | People and terms | better with | names given to the model are heard right |
| Ears | Ears | gives (its own earlier work) | Word times | must have | the numbers stay the same, so nothing that points to a word breaks |
| the user | View finder | the user gives, at the start | The recording | must have | nobody who thinks can watch the film; it needs a list and single pictures |
| Ears | Talk editor | needs a listen first | Word times | must have | it cannot hear; it cuts by word numbers, never by clock times |
| Ears | Talk editor | needs a listen first | Voices | better with | a sentence given to the wrong person is a lie; without this list it works out the speaker from the sense and marks doubt |
| the user | Talk editor | the user gives, asked without waiting | His wish | better with | the subject he wants; right names; what is off limits |
| Talk editor | Talk editor | gives (its own earlier work) | Topic map | must have | the best passage may lie at the end; a take-back an hour later must be known |
| Talk editor | Talk editor | gives (its own earlier work) | People and terms | must have | the title and the ideas use the names |
| the user | Talk editor | kept from video to video | House look | must have | the length wanted; how long a line may be on the screen |
| View finder | Talk editor | needs a look first | View log | must have | a talk without a picture is another video; he must hear it at the first gate, not at the end |
| Ears | Talk editor | needs a listen first | Sound marks | better with | it chooses edges where there is a quiet gap; the Cutter would else ask back |
| Talk editor | Talk editor | stops for approval | Three ideas | must have | the wrong piece cut well is still the wrong piece |
| Talk editor | Truth reviewer | gives | Cut list | must have | what the viewer will hear |
| Talk editor | Truth reviewer | gives | Title and lines | must have | a title can put words in a mouth too |
| Ears | Truth reviewer | needs a listen first | Word times | must have | it reads the whole talk itself, not the editor's map: a miss in the map would be missed twice |
| Ears | Truth reviewer | needs a listen first | Voices | must have | who said it |
| Talk editor | Truth reviewer | gives | People and terms | better with | right names, and which are unsure |
| Talk editor | Stranger | gives | Cut list | must have | only the cut: whoever knows the talk cannot be a stranger |
| Talk editor | Stranger | gives | Title and lines | must have | does the piece answer what the title promises |
| Talk editor | Cutter | gives | Cut list | must have | which words, in which order |
| the user | Cutter | the user gives, at the start | The recording | must have | cut from the original |
| Ears | Cutter | tied to a word | Fine words | must have | word numbers become seconds, as exact as can be had |
| Ears | Cutter | needs a listen first | Sound marks | must have | word times were wrong by up to 0.4 seconds in the real run; the gap in the sound is exact |
| Talk editor | Cutter | gives | People and terms | must have | the right spelling is put in for the wrong form heard |
| Ears | Cutter | needs a listen first | Voices | better with | a new speaker begins a new caption |
| the user | Cutter | kept from video to video | House look | better with | how loud |
| Truth reviewer | Cutter | waits for another agent | Truth report | must have | nothing is joined while the cut is sent back |
| Stranger | Cutter | waits for another agent | Stranger's report | must have | nothing is joined while the cut is sent back |
| Cutter | Picture editor | tied to a word | New times | must have | where the joins are and which old second each moment comes from |
| View finder | Picture editor | needs a look first | View log | must have | which views there are, whose face is where, or that there is no film |
| Ears | Picture editor | needs a listen first | Voices | must have | the one who speaks is seen |
| Talk editor | Picture editor | gives | People and terms | must have | the text of the name plates is copied, never typed again |
| Talk editor | Picture editor | gives | Title and lines | must have | the question line and the end line |
| Truth reviewer | Picture editor | gives | Truth report | better with | which jumps must be shown openly |
| the user | Picture editor | kept from video to video | House look | must have | the zone kept free for captions; how far a picture may be enlarged |
| Cutter | Picture editor | gives | Caption draft | must have | code breaks most lines well, not all; it repairs, it does not type them again |
| Cutter | Render | gives | Joined piece | must have |  |
| Picture editor | Render | gives | Captions | must have |  |
| Picture editor | Render | gives | Picture plan | must have |  |
| Picture editor | Render | gives | Things laid over | must have |  |
| View finder | Render | needs a look first | View log | must have | where faces and burned-in text are, to find what is covered |
| the user | Render | kept from video to video | House look | must have | lettering and zone |
| Render | Last checker | needs a look first | Preview | must have | single pictures at every join, name plate and doubtful caption |
| Cutter | Last checker | needs a listen first | Join report | must have | the nearest thing to ears it has |
| Talk editor | Last checker | gives | Cut list | must have | the words as ordered |
| Ears | Last checker | needs a listen first | Fine words | must have | where two hearings differ, one lost 'not' turns the sense round |
| Picture editor | Last checker | gives | Picture plan | must have | the pictures as ordered |
| Picture editor | Last checker | gives | Things laid over | must have | the plates as ordered |
| Talk editor | Last checker | gives | People and terms | must have | spelling, and the right name on the right person |
| the user | Export | the user gives, at the start | The recording | must have | made from the original, so the picture is not pressed together twice |
| Cutter | Export | tied to a word | New times | must have | the same cuts again at full size |
| Cutter | Export | gives | Joined piece | must have | its evened sound |
| Picture editor | Export | gives | Captions | must have |  |
| Picture editor | Export | gives | Picture plan | must have |  |
| Picture editor | Export | gives | Things laid over | must have |  |
| the user | Export | kept from video to video | House look | must have | lettering, size, loudness |
| Talk editor | Export | gives | Title and lines | better with | the file's name; title and description beside it |
| Last checker | Export | waits for another agent | Last check | must have | nothing is finished while work is sent back |
| Truth reviewer | Talk editor | sent back by a reviewer | faults, each with its place and proof | must have | at most twice, then it tells the user |
| Stranger | Talk editor | sent back by a reviewer | faults, each with its place and proof | must have | at most twice, then it tells the user |
| Last checker | Talk editor | sent back by a reviewer | faults, each with its place and proof | must have | at most twice, then it tells the user |
| Last checker | Picture editor | sent back by a reviewer | faults, each with its place and proof | must have | at most twice, then it tells the user |

## 5. The order
1. At once, side by side: **Ears** (words, voices, gaps) and **View finder** (views, faces, or "sound only").
2. **Talk editor** maps the talk, says who is who, offers three to five pieces. **He picks one.**
3. Talk editor cuts the piece by word numbers and writes the title.
4. Side by side: **Truth reviewer**, **Stranger**, and **Ears** hearing the chosen passages a second time. Both reviewers
   may send the cut back to the Talk editor, at most twice each; then only changed passages are heard again.
5. **Cutter** moves the edges into silence, joins, measures every join, and drafts the captions.
6. **Picture editor** plans the picture and the plates, and repairs caption lines.
7. **Render** makes the quick preview. **Last checker** holds it against the orders, may send back twice.
8. **Export** makes the full-size file from the original. **He watches it.**

## 6. Gates
| What he approves | Where | What a wrong yes costs |
|---|---|---|
| **The three ideas**: a few lines each, he picks one or names another | after the talk is mapped, before anything is cut | the cut, two reviews, the picture and the preview again; the map, words, voices and views stay. A guess: 10 to 20 minutes and most of the model work of the second half |
| **The final video** | at the end | nothing more is made. It is the only moment when somebody **hears** the joins and sees movement |

No gate on the cut list: rows of word numbers cannot be judged by reading. No gate on the joined sound either, though
it is the first moment he can listen: what follows it costs little and is placed by word numbers, so a late "this
join sounds wrong" remakes only that join, its picture and the files.

At the first gate he is also told when there is **no picture**: "sound only: a plain background with the speakers' names,
or can you give the film?" At the final gate he gets a **short list of seconds to listen to** (each join, the worst first).

## 7. What the user is asked
| The question | When | What it saves | Assumed without an answer |
|---|---|---|---|
| The recording, as a file | at the start | everything hangs on it | nothing starts |
| "Which subject do you want, or refuse?" | at the start, without waiting | ideas he does not care about | all subjects count alike; only advertising is left out |
| "Who is in it, and how are the names spelled?" | at the start, without waiting | a wrong name on a face | only names said aloud in the talk, or found in its title; no guessed job titles. Unsure: no name plate, and he is told |
| "Which of these pieces?" | in the middle, the work waits (gate) | the wrong piece, cut well | nothing: it waits |
| "May this be published? Whose talk is it?" | at the start, without waiting | trouble with the owner of the show | no: the file is marked "for a private look" |

Asked once and kept in the house look: length wanted (assumed four to six minutes); captions yes or no and their
lettering; whether joins are hidden or shown openly (assumed: hidden by a change of view, jumps of more than about a
minute shown by a small mark); how far a picture may be enlarged (assumed: 1.2 times); whether the strongest line may be
heard first and then again in its place (assumed **no**; see section 9).

**Where the helpers assumed different things,** and the one rule now:
- "Um": the cut keeps them, the captions leave out a lone "um".
- The strongest line first: the cut-list card says yes, once. The truth card fails any move that changes the meaning. Rule: the piece keeps the order of the talk unless
  his house look allows a move.
- Which words are captioned: what was **said**, never what should have been said.

## 8. Missing parts
| Part | What it must do | Kind | Size |
|---|---|---|---|
| **The cut by spoken words** (Cutter) | word numbers in, joined sound and picture out; the edge moved into the nearest quiet gap; a very short fade on each side; a table old second to new second; say which joins have no gap; caption lines by rule. The script `work\cut.py` of tonight does most of it for sound only | tool | medium |
| **View finder** | every change of view, the same view recognised again, one picture of each, boxes around faces and burned-in text; or "sound only" | tool with a small ready model for faces | medium |
| **Voices told apart** | who speaks on every word, also the short "yeah" and talking over each other | ready outside model on the PC, called by a tool; which one: not decided, some need a free key | medium |
| **Render for this kind** (captions, preview, export) | lay the table of new seconds, the view choices, captions and plates into one wide video; rows of pictures around joins | tool; the app has much of the drawing already | medium |
| **Ears for a long talk** | times for every word of a talk **without** a given text; numbers that never change; silences; a second, slower hearing of chosen passages, with the differences marked | tool; `words.py` and `second_check.py` of tonight are a rough first form | small to medium |
| **Join measures** | clicks, chopped words, loudness jumps; the joined sound turned into words again and compared | code; `listen_check.py` of tonight is a rough first form | small |
| **Things kept from talk to talk, and from cut to cut of one talk** | the house look; words, voices, views and names of a talk already read | the app's logic | medium |
| **A model that really hears** | does a sentence sound cut off, was that irony | outside model | not decided; until then only he hears |

## 9. The walk
The three flaws are **real ones**, taken from the cut made by hand tonight:
**(a)** the recording is sound only (YouTube refused the film; the podcast's own feed gave only the sound);
**(b)** the words are partly heard wrong ("PyOne" for "Pi One", "meter" for "METR", "ask for a fable", which is still
unclear), and nothing says who is speaking;
**(c)** the word times are wrong by up to 0.4 seconds, and at 26:55 of the talk there is no silence at all where the cut
must fall.

| Step | What happens | Holds? |
|---|---|---|
| Ears, first hearing | 40 minutes of talk took about 7 minutes. Names wrong, no speakers | the words hold. Without a tool for voices, "voice A, B" is missing: **the Talk editor can say who speaks from the sense**, as was done tonight, and marks doubt |
| View finder | says "sound only" | **broke, flaw (a).** In my first drawing only the Picture editor read this, after the cut was made. Now the Talk editor reads it and he hears it at the first gate |
| Talk editor, map and names | corrects "meter" to "METR" from its own knowledge | holds, if the correction is marked "from knowledge, not heard". The **talk's own page** gives names and terms: added to "His wish" |
| Talk editor, ideas | three pieces, one line each on what is given up | holds. It must have read the **whole** talk. Tonight only 40 of 71 minutes were read, so the best piece may be missing; the map must say up to which minute it goes |
| He picks | one | the work waits; nothing is assumed |
| Talk editor, cut | first form begins in the middle of the host's doubt | holds, because of the next step |
| Truth reviewer | "the cut hides that the host disagrees" | holds; it was a real fault of tonight's first plan. The Talk editor keeps the 2 minutes 16 in one piece and drops a comparison instead |
| Stranger | lost at a word of the trade | holds; the Talk editor cuts it or keeps it with a reason |
| Ears, second hearing | the better model hears other small words | **broke, flaw (b).** The first drawing cut and captioned from the first hearing. Now there are "Fine words": chosen passages only, same numbers, differences marked. It took about 5 minutes for 5 minutes of talk |
| Cutter | a fixed margin before and after each word chops one word and lets in others | **broke, flaw (c).** Edges now move into the measured silence. At 26:55 there is none: softest place, and the join goes on his list |
| Captions | lonely words, lines that end on "the" | **broke:** code alone needed three rounds and was still not clean, and no agent owned the captions. Now code drafts, the Picture editor repairs |
| Picture editor | no views, no faces | half its work falls away: one still background, both names. With no film the viewer loses who talks: **captions must show the speaker** |
| Render, preview | plain | holds |
| Last checker | sees every word heard again at the 6 joins; "ask for a fable" differs from nothing, both models heard it so | **cannot judge it**; it goes on his list with its second |
| Export, he watches | he hears the joins for the first time | holds; the list of seconds makes it one minute of work |

**The changes**
| Change | Made again | Kept |
|---|---|---|
| He wants another piece, late | cut, title, both reviews, second hearing, join, picture, preview, file | words, voices, gaps, views, map, names, the other ideas |
| "Take out the mushroom story" (one passage) | the cut list, both reviews of the whole piece (cheap), the join, all new seconds by code, the views and plates after it | the other passages with their second hearing and their picture choices, **if a row can live alone; today the whole list is new** |
| A name is corrected | the names, title lines, captions, plates, the preview, the file | the cut and every join |
| He gives the film after all | the view log, picture plan, captions' place, preview, file | everything about words and cut, **if film and sound start at the same second**; else the times must first be shifted by one measured step |
| The speech tool is down for an hour | nothing; it waits | views; everything already made |
| He gives nothing where asked | nothing | the assumptions of section 7 are used and named. Only the first gate really waits |
| A reviewer sends back twice | the cut list, twice | then it goes on and he is told what stayed open. A **truth** fault that stays open must stand in the first line at the final gate |

**What the walk could not mend.** Nobody in this workflow hears. Whether a voice sounds cut off, whether a sentence was
irony, whether the piece drags: only he can say. And a dark screen with captions will hardly hold anybody for five
minutes; tonight's helper says the same.

## 10. New kinds of connection, and what the logic could not say
- **Must not know.** The Stranger is only useful because it does **not** get the talk. The logic says what an agent
  reads, but not "never give it this". Today it is only a rule in the drawing.
- **Kept for the next cut of the same material.** Not from video to video in general, but from cut to cut of **one
  talk**: words, voices, views, map and names. The app knows one video, not one source with several videos.
- **Orders a listen.** The choice tells the ears where to hear closer. It is the "orders a look" of other kinds, for sound.
- **Heard again.** The Cutter's own result goes through the ears a second time and is compared with the order. It is a
  test that code can make of its own work, before any reviewer looks.
- **Moves a little on its own, then asks back.** The Cutter may shift an edge into the next quiet gap by itself. If
  there is none, it takes the softest place between two words, says so, and the join goes on the list he listens to. Only
  when the words themselves are chopped does it ask the Talk editor for another edge. The logic has "asks back", but not "how much a tool may
  change without asking".
- **The logic could not say:** that one row of the cut list is followed through join, view, caption and preview, so
  that one changed passage does not make all rows new; that a thing may come in as "none" (a sound-only recording) and
  half a branch then falls asleep.

## 11. The workflow as data
```json
{"resources": [{"id": "recording", "name": "The recording", "type": "variable", "kind": "video", "gate": false}, {"id": "wish", "name": "His wish", "type": "variable", "kind": "text", "gate": false}, {"id": "house_look", "name": "House look", "type": "variable", "kind": "text", "gate": false}, {"id": "word_times", "name": "Word times", "type": "made", "kind": "list", "gate": false}, {"id": "voices", "name": "Voices", "type": "made", "kind": "list", "gate": false}, {"id": "sound_marks", "name": "Sound marks", "type": "made", "kind": "list", "gate": false}, {"id": "view_log", "name": "View log", "type": "made", "kind": "list", "gate": false}, {"id": "fine_words", "name": "Fine words", "type": "made", "kind": "list", "gate": false}, {"id": "topics", "name": "Topic map", "type": "made", "kind": "list", "gate": false}, {"id": "names", "name": "People and terms", "type": "made", "kind": "list", "gate": false}, {"id": "ideas", "name": "Three ideas", "type": "made", "kind": "text", "gate": true}, {"id": "cut_list", "name": "Cut list", "type": "made", "kind": "list", "gate": false}, {"id": "title_lines", "name": "Title and lines", "type": "made", "kind": "text", "gate": false}, {"id": "truth", "name": "Truth report", "type": "made", "kind": "list", "gate": false}, {"id": "lost", "name": "Stranger's report", "type": "made", "kind": "list", "gate": false}, {"id": "piece", "name": "Joined piece", "type": "made", "kind": "video", "gate": false}, {"id": "time_table", "name": "New times", "type": "made", "kind": "list", "gate": false}, {"id": "join_report", "name": "Join report", "type": "made", "kind": "list", "gate": false}, {"id": "caption_draft", "name": "Caption draft", "type": "made", "kind": "list", "gate": false}, {"id": "captions", "name": "Captions", "type": "made", "kind": "change", "gate": false}, {"id": "picture_plan", "name": "Picture plan", "type": "made", "kind": "list", "gate": false}, {"id": "laid_over", "name": "Things laid over", "type": "made", "kind": "change", "gate": false}, {"id": "preview", "name": "Preview", "type": "made", "kind": "video", "gate": false}, {"id": "review", "name": "Last check", "type": "made", "kind": "list", "gate": false}, {"id": "final", "name": "Final video", "type": "made", "kind": "video", "gate": true}], "agents": [{"id": "ears", "name": "Ears", "kind": "tool", "reads": ["recording", "wish"], "steps": [{"works": ["time every word", "tell the voices apart", "mark gaps and loudness"], "gives": ["word_times", "voices", "sound_marks"], "after": null}, {"works": ["hear the chosen passages again with the better model"], "gives": ["fine_words"], "after": null, "reads": ["recording", "cut_list", "names", "word_times"]}]}, {"id": "views", "name": "View finder", "kind": "tool", "reads": ["recording"], "steps": [{"works": ["find every change of view", "take one picture of each, mark faces and text"], "gives": ["view_log"], "after": null}]}, {"id": "editor", "name": "Talk editor", "kind": "one", "model": "opus", "reads": ["word_times", "voices", "wish"], "steps": [{"works": ["read the whole talk and map it", "say who is who and spell the names"], "gives": ["topics", "names"], "after": null}, {"works": ["offer three to five pieces"], "gives": ["ideas"], "after": null, "reads": ["topics", "word_times", "names", "wish", "house_look", "view_log"]}, {"works": ["cut the chosen piece by words", "write title and lines"], "gives": ["cut_list", "title_lines"], "after": "ideas", "reads": ["topics", "word_times", "voices", "names", "sound_marks", "wish", "house_look"]}]}, {"id": "truther", "name": "Truth reviewer", "kind": "one", "model": "opus", "reads": ["cut_list", "title_lines", "word_times", "voices", "names"], "steps": [{"works": ["hold the cut and the title against the whole talk"], "gives": ["truth"], "after": null}], "finds": "send_back", "back": ["editor"]}, {"id": "stranger", "name": "Stranger", "kind": "one", "model": "sonnet", "reads": ["cut_list", "title_lines"], "steps": [{"works": ["read only the cut and say where it is lost"], "gives": ["lost"], "after": null}], "finds": "send_back", "back": ["editor"]}, {"id": "cutter", "name": "Cutter", "kind": "tool", "reads": ["cut_list", "recording", "fine_words", "sound_marks", "names", "voices", "house_look", "truth", "lost"], "steps": [{"works": ["move each edge into the nearest quiet gap", "join, even out the sound", "measure every join and hear it again as words", "break the words into caption lines"], "gives": ["piece", "time_table", "join_report", "caption_draft"], "after": null}]}, {"id": "picture", "name": "Picture editor", "kind": "one", "model": "sonnet", "reads": ["time_table", "view_log", "voices", "names", "title_lines", "truth", "house_look", "caption_draft"], "steps": [{"works": ["put each name to a face", "choose the view for every moment and hide the joins", "place name plates, lines and jump marks", "repair caption lines that break badly"], "gives": ["picture_plan", "laid_over", "captions"], "after": null}]}, {"id": "render", "name": "Render", "kind": "tool", "reads": ["piece", "captions", "picture_plan", "laid_over", "view_log", "house_look"], "steps": [{"works": ["draw everything into a quick preview", "find clashes and unreadable places by code"], "gives": ["preview"], "after": null}]}, {"id": "checker", "name": "Last checker", "kind": "one", "model": "opus", "reads": ["preview", "join_report", "cut_list", "fine_words", "picture_plan", "laid_over", "names"], "steps": [{"works": ["hold the preview against what was ordered"], "gives": ["review"], "after": null}], "finds": "send_back", "back": ["editor", "picture"]}, {"id": "export", "name": "Export", "kind": "tool", "reads": ["recording", "time_table", "piece", "captions", "picture_plan", "laid_over", "house_look", "title_lines", "review"], "steps": [{"works": ["make the full-size file from the original"], "gives": ["final"], "after": null}]}]}
```

## 12. A first real run on this PC
Inside the app, Claude models only (Opus 5.6 and Sonnet 5.6), the speech-to-text model that is on this PC, and ffmpeg. No
voice service, no sound made by anybody.

**Which agents can work as they are**
| Agent | Today |
|---|---|
| Talk editor | yes: it reads text, gives lists and a text with a gate. It needs its skill text and the words with their numbers at the start of each line (not a row per word: too long to read) |
| Truth reviewer | yes: a reviewer that sends back |
| Stranger | yes: the same, with the small model |
| Picture editor | half: it can write its lists; for sound only there is almost nothing to plan |
| Last checker | half: it can read the join report and look at single pictures, once there is a preview |
| Ears, View finder, Cutter, Render, Export | no: the app has **three** ready tools for such a workflow (Among Us analysis, voice maker, cut by assignments) and none fits. A tool box without its code stops the run |

**What must be written first, in this order**
| Code | What for the first run | Size |
|---|---|---|
| Ears | a sound file in, numbered words and silences out; the second hearing. Tonight's `words.py` and `second_check.py` show it works | small |
| Cutter | cut by word numbers, edges into silence, new times, join report, caption draft. Tonight's `cut.py` and `listen_check.py` do most of it, as loose scripts; they must become a tool of the app and lay the piece into an open video | medium |
| Render and Export | the joined piece on a plain wide background with captions and names. The app has the wide shape, captions and export; the way from the Picture editor's lists to them is missing | small to medium |
| View finder | for this run one line: "sound only". The real one waits until there is a film | very small now, medium later |

**Left out of the first run:** telling voices apart by a tool (Ears hands on the line "voices not told apart", the Talk
editor works it out from the sense and marks doubt);
keeping a talk for the next cut; any look that depends on a film.

**The finished test video.** The same recording as tonight, so nothing has to be fetched: the talk in
`cache/longtalk` (71 minutes, sound only). This time **all 71 minutes** are read, not 40. One wide video, 1920 x 1080,
of four to six minutes on a plain background: the recorded voices, captions with the speaker shown, the question line, a mark
where time is skipped, the name of the full talk at the end; beside it title, description and the list of seconds to
listen to.

**How we see whether the workflow is good.** Lay its video beside the cut made by hand (`result/cut v1.mp4`).
1. Is the piece it chose at least as good, and does he pick one of its three ideas at once?
2. Does the Truth reviewer find real faults, or only small ones?
3. How many joins sound wrong to him?
4. One late wish ("take out one story"): how much is made again?

**What this run cannot test:** everything about pictures: views, faces, hidden joins, name plates on a person. For that
he must give one talk as a **film file**, or watch three real clips first. A guess of the time for one run, once the code is
there: about 13 minutes of first hearing for 71 minutes (from tonight's speed), 5 minutes of second hearing, and
the models' work, which nobody has measured.

It is somebody else's recording: a private test, not to be posted without the show's yes.