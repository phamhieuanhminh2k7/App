# The faceless stock-footage Short: the workflow (23 December 2026)

Made with the skill `workflow-builder`, on paper: no script was written, no clip searched, nothing spoken, no agent of
the app ran. Three helpers (Sonnet) answered as the makers of the components; they did not see each other's answers
(`work\cards A.md`, `B`, `C`). The tables of sections 2, 3, 4 and 11 are made by `work\flow.py` from one list, which
also checks that every thing has a maker and a reader and that nothing waits for itself.

**How sure this is.** The study of this kind is `BREAKDOWN.md` beside this file. It rests on pictures, one a second,
of **one** real faceless video (the second one had a presenter). Nobody has heard either. All that is said about voice
and music is a conclusion. One slip in the method: I opened the list of what the app has too early, right after the
first cards and before the agents were folded. I changed no part because of it.

**What is special here.** Nothing is given but a sentence, and nothing is filmed. The words are the only fixed thing;
everything else is found to fit them. So there are two dangers that other kinds do not have: a line that is not true,
and a picture that is not what the words say it is.

## 1. The finished video
Upright, 30 to 60 seconds. A threat or a surprise in the first 3 seconds, a promise ("the last is the creepiest"), then
three or four items built the same way, the best one last. No greeting, no goodbye, no end card.
Layers from the bottom up: about 20 clips by other people, a new one about every 3 seconds, mostly hard cuts, one mood
of colour; now and then a map or a card; the captions, a few words at a time, always at one height; thin white bars
where a sound plays alone; one voice; quiet music. A clip shows either the thing itself or only a mood.

## 2. Components
| Component | What it is | Made by | Today |
|---|---|---|---|
| The topic | one sentence, or only a theme; also what he surely wants in it | the user gives it | exists |
| House look | language, tone, the voice and its pace, longest length, may legends be told, caption look and height, card and map look, how loud the music is, where it is posted; given once and kept | the user gives it | missing: nothing is kept from video to video |
| Allowed sources | which libraries and folders may be used for clips, music and recordings, what each allows and forbids, and whether money may be spent; given once and kept | the user gives it | missing: nothing is kept from video to video |
| His own reading | the approved lines read by him; may be empty, then a voice service speaks | the user gives it | exists: a given sound |
| Angle | the promise, the hook, 6 to 8 possible items with what each must prove, which is the best, a working title | Story writer | not checked |
| Facts | numbered claims, each with its page, the exact sentence there, how sure it is; how a name is said; where a place lies; what the thing looks like and what it is easily mistaken for; whether a real recording exists, how long, whose | Fact keeper | missing: reading the web |
| Lines | the spoken words by number, each with its claims, its estimated seconds, 'may go' or 'must stay', how hard words are said; and the moments where the voice stops and a sound plays alone | Story writer | exists as a text |
| Search orders | for each 2 to 4 seconds of the lines: what must be seen, the thing itself or a mood, search words from exact to broad, a mood to fall back on, what must not be shown; also the recordings to fetch and the mood of the music | Story writer | exists as a whole list; a row cannot live alone |
| Proof sheet (gate) | all lines as they will be spoken, beside each the sentence it rests on and how sure it is; and its estimated length | Fact keeper | partly: the text and the stop exist; page and quote beside a line are missing |
| Found clips | for each order 3 to 5 clips: the file, a strip of pictures from start to end, length, size, what its page says it shows, real or drawn, maker, licence; or 'nothing found' | Material finder | missing: a link to clip libraries; pictures are not a kind of resource |
| Found sounds | the recordings that play alone and up to three music tracks, each with file, page, maker, licence | Material finder | partly: music from the app's own library exists; fetching a recording is missing |
| Voice | one sound per line, joined with the pauses; long enough, not too long | Voice maker | exists: a voice from a service |
| Word times | every word with its line, start and end second; every pause; which 'may go' lines were left out | Voice maker | exists for a voice the app made; for his own reading: missing |
| Heard again | what a listening tool understood, held against the lines: words that differ, with their second | Voice maker | missing |
| Picture plan | for each piece of the words: which clip, from which second of it, how it is cropped or boxed, lighter or darker to fit the others; or a map, number or card with its exact text; and a stand-in | Picture editor | not checked |
| Picture track | the clips and the made pictures cut to the words, upright, one size, one look; no words on it | Picture builder | partly: laying, cutting and cropping by seconds exists; one look for all clips and maps are missing |
| Sound track | voice, sounds that play alone, and the music lowered under both, with the measured loudness of each | Sound layer | partly: music and effects by rule exist; a recording that plays alone: not checked |
| Draft video | picture, captions, sound-wave bars and sound in one file | Joiner | partly: captions and export exist; the bars are missing |
| Check pictures | three pictures of every clip as it stands in the draft, each with the words spoken there, in order, as small as on a phone | Joiner | partly: a look at any moment exists; the sheet is missing |
| Measured faults | what code can say: misheard words, music too near the voice, black or frozen pictures, a clip used twice or held too long, a caption too short to read, too long in all | Joiner | partly: a check that nothing lies over another thing exists |
| Rights sheet | for each clip, sound and map really used: page, maker, what is allowed, what is forbidden, the credit line, the day it was read | Joiner | missing |
| Findings | per clip: does it show what the words say, is it honest, can it be read, whose fault; and what nobody could judge | Picture reviewer | exists: a reviewer that sends back |
| Final video (gate) | the draft that passed, with title, sources and credits for posting, the rights sheet, and a list of what nobody could check | Joiner | exists: export; the posting text is missing |

## 3. Agents
Nine: four think, five are tools.

| Agent | Kind | Its works in order: reads -> gives |
|---|---|---|
| Story writer | one model, Opus 5.6 | 1. choose the promise, the hook and the possible items: The topic, House look -> Angle<br>2. write the lines from the facts; say for every piece what must be seen and heard: Angle, Facts, House look, Allowed sources -> Lines, Search orders |
| Fact keeper | one model, Sonnet 5.6, a reviewer that sends back | 1. find for each item what is true, and the page that says so: Angle -> Facts<br>2. hold every line against its fact: Lines, Facts -> Proof sheet |
| Material finder | tool (code) | 1. search and fetch clips, recordings and music; read each licence, leave out what is not allowed; make a strip of pictures of each clip: Search orders, Allowed sources -> Found clips, Found sounds |
| Voice maker | tool (code) | 1. let the lines be spoken, or take his reading; time every word; listen to it again; leave out 'may go' lines if it is too long: Lines, House look, His own reading (after the yes to Proof sheet) -> Voice, Word times, Heard again |
| Picture editor | one model, Opus 5.6 | 1. choose the picture for every piece of the words, seeing the whole row: Found clips, Search orders, Word times, Facts, House look -> Picture plan |
| Picture builder | tool (code) | 1. cut the clips to the words, make them upright, bring them near one look; draw maps, numbers and cards: Picture plan, Found clips, Word times, House look -> Picture track |
| Sound layer | tool (code) | 1. lay music and recordings under and between the words; measure how loud each is: Voice, Word times, Found sounds, Lines, House look -> Sound track |
| Joiner | tool (code) | 1. lay the captions and the bars, join everything; take the check pictures; measure what code can measure; list the rights of all that is used: Picture track, Sound track, Word times, Heard again, Picture plan, Found clips, Found sounds, House look -> Draft video, Check pictures, Measured faults, Rights sheet<br>2. hand out the draft that passed, with the text for posting: Draft video, Findings, Rights sheet, Facts, Angle -> Final video |
| Picture reviewer | one model, Opus 5.6, a reviewer that sends back | 1. hold every picture against the words spoken over it: Check pictures, Search orders, Facts, Found clips, Measured faults, Rights sheet -> Findings |

**Why these and not more.** Each with the dearer way that was not taken.
- **Story writer** holds the whole: promise, lines, and what must be seen with each line. If words, clips and time
  disagree, the cure is always a changed line, so the one who writes the lines decides. Not taken: a director above it,
  who would read everything all the time only to say "change the line". Also not taken: another agent for the search
  orders. It would have to guess what the line meant.
- **Fact keeper** finds what is true, and later holds the lines against it. It did not write the lines, so it may judge
  them. Not taken: a second reader of the same web pages.
- **Picture editor** chooses all pictures in one go, seeing the whole row. Not taken: a crew with one helper per clip.
  That is faster, but nobody would see that three clips are alike or that one is bright among dark ones; and each helper
  costs its own start.
- **Picture reviewer** is apart from the Picture editor: whoever chose a clip believes in it.
- **Material finder** only searches, fetches and reads the licence. The search words are written already.
- **Voice maker, Picture builder, Sound layer, Joiner** need no thinking. The first three are not one tool, because
  picture and sound are made side by side, and a changed clip then does not touch the sound.

## 4. Connections
| From | To | Kind | What passes | | Why |
|---|---|---|---|---|---|
| the user | Story writer | the user gives, at the start | The topic | must have | the only thing he must give for each video |
| the user | Story writer | kept from video to video | House look | must have | language, length, tone, may legends be told: three helpers assumed these each on their own |
| Story writer | Story writer | gives (its own earlier work) | Angle | must have | the lines must pay what the hook promised |
| Fact keeper | Story writer | needs a look first (into web pages) | Facts | must have | a line is written from the fact, not proved afterwards; and it knows which sounds really exist |
| the user | Story writer | kept from video to video | Allowed sources | better with | it orders only what such libraries can have |
| Story writer | Fact keeper | gives; orders a look | Angle | must have | which items to look up, and what each must prove |
| Story writer | Fact keeper | gives | Lines | must have | is a line stronger than its fact? |
| Fact keeper | Fact keeper | gives (its own earlier work) | Facts | must have |  |
| Story writer | Material finder | gives; orders a look | Search orders | must have | it searches while the user still reads the lines: searching free libraries costs nothing |
| the user | Material finder | kept from video to video | Allowed sources | must have | what is not allowed never reaches the Picture editor |
| Story writer | Voice maker | gives | Lines | must have | exactly the words he approved |
| the user | Voice maker | kept from video to video | House look | must have | which voice, how fast, how long at most |
| the user | Voice maker | the user gives, asked in the middle (after his yes to the lines) | His own reading | better with | a person sounds better; without it a voice service speaks, and is paid |
| Fact keeper | Voice maker | stops for approval | Proof sheet | must have | the voice may cost money, and everything after it hangs on its seconds |
| Material finder | Picture editor | needs a look first | Found clips | must have | it chooses with its eyes, from strips of pictures, never from titles |
| Story writer | Picture editor | gives | Search orders | must have | the thing or a mood; what must not be shown |
| Voice maker | Picture editor | tied to a word or event | Word times | must have | how long each piece lasts, also the pieces without words |
| Fact keeper | Picture editor | gives | Facts | must have | the exact text and place for a map or a number; how the thing is told from its look-alike |
| the user | Picture editor | kept from video to video | House look | must have | keep the subject clear of the captions; how cards look |
| Picture editor | Picture builder | gives | Picture plan | must have |  |
| Material finder | Picture builder | gives | Found clips | must have | the clip files themselves |
| Voice maker | Picture builder | tied to a word or event | Word times | must have | a cut falls on its word and slides with it |
| the user | Picture builder | kept from video to video | House look | must have | picture size, look of maps and cards |
| Voice maker | Sound layer | gives | Voice | must have | how loud the rest may be |
| Voice maker | Sound layer | tied to a word or event | Word times | must have | music goes down where words are; a recording fills its pause |
| Material finder | Sound layer | gives | Found sounds | must have | the files; the first allowed track of the right mood is taken |
| Story writer | Sound layer | gives | Lines | must have | which recording plays in which pause |
| the user | Sound layer | kept from video to video | House look | must have | how far the music stays under the voice |
| Picture builder | Joiner | gives | Picture track | must have |  |
| Sound layer | Joiner | gives | Sound track | must have | also the shape of the bars |
| Voice maker | Joiner | tied to a word or event | Word times | must have | every caption on its own word |
| Voice maker | Joiner | needs a listen first | Heard again | must have | the only ears of this workflow |
| Picture editor | Joiner | gives | Picture plan | must have | which clips were really used |
| Material finder | Joiner | gives | Found clips | must have | page, maker and licence of each used clip |
| Material finder | Joiner | gives | Found sounds | must have | page, maker and licence of each used sound |
| the user | Joiner | kept from video to video | House look | must have | caption look and height |
| Joiner | Joiner | gives (its own earlier work) | Draft video | must have |  |
| Picture reviewer | Joiner | waits for another agent | Findings | must have | nothing goes out while work is sent back |
| Joiner | Joiner | gives (its own earlier work) | Rights sheet | must have | the credits come from here, never typed |
| Fact keeper | Joiner | gives | Facts | must have | the pages for the source list |
| Story writer | Joiner | gives | Angle | must have | the working title |
| Joiner | Picture reviewer | needs a look first | Check pictures | must have | it cannot watch; it sees each clip at start, middle and end with its words |
| Story writer | Picture reviewer | gives | Search orders | must have | what should have been seen, and what must not |
| Fact keeper | Picture reviewer | gives | Facts | must have | is it this animal and not the one it is mistaken for |
| Material finder | Picture reviewer | gives | Found clips | must have | what the clip's own page says it is; real or drawn |
| Joiner | Picture reviewer | gives | Measured faults | must have | it sends the faults code found to their maker |
| Joiner | Picture reviewer | gives | Rights sheet | must have | what is forbidden: for example a real person shown in a bad light |
| Fact keeper | Story writer | sent back by a reviewer | faults, each with its line and its picture | must have | at most twice each, then it tells the user |
| Picture reviewer | Picture editor | sent back by a reviewer | faults, each with its line and its picture | must have | at most twice each, then it tells the user |
| Picture reviewer | Story writer | sent back by a reviewer | faults, each with its line and its picture | must have | at most twice each, then it tells the user |
| Picture editor | Story writer | asks back | faults, each with its line and its picture | must have | no clip, no mood and no card can carry this line: the line must change; at most once each line |
| Voice maker | Story writer | asks back | faults, each with its line and its picture | must have | still too long after all 'may go' lines are out |
| Fact keeper | Story writer | asks back | faults, each with its line and its picture | must have | too few of the items are true: another promise is needed; then the user is told |

**What the cards showed when laid side by side**
| What did not fit | What was done |
|---|---|
| The angle wants proof before it names its items; the facts want the items first (a circle) | first a rough angle with 6 to 8 possible items, then the facts, then the lines with the 3 or 4 that hold |
| The script wants to know which real recordings exist; the sound maker looks for them only after the script | the Fact keeper says with each fact whether a recording exists, how long it is and whose |
| The search waits for the script, the script waits for his yes | the search orders are a thing of their own without a gate: the search runs while he reads |
| The rights were to be checked at the end, on the clips already used | the licence is read when a clip is found; what is not allowed never reaches the Picture editor. At the end code only writes the list |
| The voice comes out longer than planned. Who cuts, after he has approved? | lines carry "may go" or "must stay". He approves that too, so the tool may leave a line out without asking again |
| May a computer-drawn clip be used? One helper: yes, if it is not passed off as real. One: only where nothing real exists. One: as a mood only | one rule in the House look: allowed as a mood or a named legend, never as if it were real footage |
| Legends: one helper leaves them out, another asks for "some say" | one rule in the House look: only if called a legend |
| "English, 45 seconds, YouTube, free libraries only" was assumed by several, each alone | they stand once, in House look and Allowed sources |
| Nobody can hear. The sound check asked for a listener | the Voice maker listens to its own voice with a speech-to-text tool and compares the words; the rest is his ears |

The parts added here (Heard again, Measured faults, Check pictures) are made by tools. The Proof sheet is a second work
of an agent that has its card. So no second round of cards was needed.

## 5. The order
1. The Story writer makes the rough angle. The Fact keeper looks the items up.
2. The Story writer writes the lines and the search orders.
3. Side by side: the Fact keeper holds each line against its fact; the Material finder already searches.
4. **He reads the Proof sheet.** The search goes on meanwhile.
5. The Voice maker speaks the lines and times every word.
6. Side by side: the Picture editor chooses and the Picture builder cuts; the Sound layer lays music and recordings.
7. The Joiner makes the draft and measures. The Picture reviewer looks. Work may go back twice.
8. **He watches and listens to the final video.**

## 6. Gates
| What he approves | Where | What a wrong yes costs |
|---|---|---|
| **The Proof sheet**: every line, with its source and how sure it is, and which lines may go | before the voice is paid and anything is cut | the voice again, and the search, choice and cut of the changed lines. By the helpers' guess 10 to 30 minutes, plus the voice service |
| **The final video** | at the end | nothing more is made. The only moment that hearing, movement and pace are judged at all |

No gate on the angle: it costs a few minutes, and he sees its result on the Proof sheet. No gate on the clips: a list of
20 clips cannot be judged without the rhythm, and one wrong clip in the final costs only that clip.

## 7. What the user is asked
| The question | When | What it saves | Assumed without an answer |
|---|---|---|---|
| The topic, or a theme | at the start | everything hangs on it | nothing starts |
| "Do you want to read it yourself?" | in the middle, with his yes to the lines | the voice service; and a real person sounds better | the voice service speaks |
| "Is there something you surely want in it?" | without waiting | an item too many or too few | the writer chooses what can be proved and shown |
| "Clips of your own for this?" | without waiting | searching | the allowed libraries only |

Asked once and kept: language, tone, voice, longest length, may legends be told, caption look, how loud the music is,
where it is posted and whether it shall earn (House look); which libraries, how much risk with rights, how much money
(Allowed sources). What gives way first is kept there too: truth never, then the length, then how well a picture fits.

## 8. Missing parts
| Part | What it must do | Kind | Size |
|---|---|---|---|
| **The link to clip libraries** (Material finder) | search with words, take only upright or croppable clips that are long and large enough, fetch them, keep page, maker and licence, never bring the same clip twice | tool; a free account of the owner at each library | medium |
| **Pictures as a thing agents read and he can point at** | strips of a clip, a sheet of the draft; a note on one of them | the app's logic | medium |
| **Reading the web, with proof** | search, open a page, and let code check that the quoted sentence really stands there | tool for the Fact keeper | medium |
| **Rows that live alone** | one changed line changes only its facts, orders, clips and captions | the app's logic | large |
| **Maps, numbers, cards** | a place with a ring and its name, a number, a short text, in the house look; the map needs map data one may use | tool | medium |
| **One look for clips of twenty makers** | bring light and colour of each clip near the others, by measures | tool | small |
| **Listening again** | speech to text on the finished voice, compared with the lines; also times for his own reading | tool (speech to text is on this PC) | small |
| **A sound that plays alone, with its bars** | the recording fills a pause; the bars are drawn from it | tool | small |
| **Sheet of check pictures, measured faults, rights list, posting text** | as in section 2 | code | small |
| **Kept from video to video** | House look and Allowed sources | the app's logic | medium |
| **A model that hears and watches** | wrong tone, music too loud for the ear, dull rhythm | outside model | not decided |

## 9. The walk
One video with three things wrong: **(a)** he gives only a theme, "scary sea stuff"; **(b)** he surely wants the "Bloop"
in it as "a monster nobody can explain", but it is explained (as far as I know: breaking ice; the Fact keeper must
check it); **(c)** for one animal no library has a clip, only a look-alike under the right name.

| Step | What happens | Holds? |
|---|---|---|
| Angle | flaw (a): a theme is enough; it takes the promise that is easiest to prove and to show, and names 7 items | yes. He may dislike it; he learns that at the Proof sheet, a few minutes later |
| Facts | flaw (b): "monster" is not true. The Fact keeper gives the nearest true version | **changed the drawing: a fact carries how sure it is and the nearest true wording**, so the writer can still use the item: "for years nobody knew" |
| Lines and orders | about 110 words; one pause of 3 seconds for a recording | **broke:** what is seen while nobody speaks? Orders are cut by seconds, not by words, so a pause has its own order |
| Proof sheet | one line says "the loudest ever", its fact says "one of the loudest" | sent back once, then right |
| Material finder | flaw (c): five clips named after the animal; all show another one | **broke: nobody downstream knows how to tell.** The facts now also say what it looks like and what it is mistaken for; Picture editor and Picture reviewer read that |
| His yes | he changes one line and says "no music I have to pay for" | the line: that row again. The second belongs in Allowed sources, for all videos |
| Voice | 64 seconds instead of 55; the tool leaves two "may go" lines out: 57 | yes. **Changed: the mark "may go"** was put in because of this |
| Picture editor | refuses the look-alike, takes the mood the order named: a dark shape in deep water | yes. Without a mood: a card. Without that: it asks back for another line |
| Picture builder, Sound layer | side by side; one library clip shakes, seen by nobody | goes on to the end; only he can see it |
| Reviewer | finds a drawn monster under the words "was filmed": not honest | back to the Picture editor. Without this reviewer it would have gone out |
| Final | he finds the music too loud | **broke: the note lands on a tool.** It changes a number in the House look, and only the sound and the joining are made again |

**The changes**
| Change | Made again | Kept |
|---|---|---|
| He changes a line late | that line's proof, voice, orders and clips; all cuts and captions slide by the word times | all other lines and clips, **if a row can live alone; today the whole list is new** |
| One clip is refused | one row of the Picture plan, the picture track, the draft | voice, sound, all other clips |
| The library is down for an hour | nothing; the Material finder tries the next allowed one, or waits | he can read the lines meanwhile |
| The voice service is down | nothing; everything after it waits. He can read the lines himself | lines, clips |
| He gives nothing where asked | nothing | the assumptions of section 7 |
| The reviewer sends back twice | those pictures, twice | then they stay and he is told which |
| A clip loses its licence after posting | that clip, the draft | the Rights sheet says which clip and which page |

## 10. New kinds of connection, and what the logic could not say
- **Works ahead.** The search starts on lines he has not approved, because a wrong guess costs nothing there. The voice
  does not, because it costs money. The drawing shows it only by splitting one work into two things (lines, orders).
- **Approved to be left out.** He approves not only the lines but also which of them may go. A yes with room in it.
- **A ladder instead of asking back.** The thing, else the mood, else a card, else another line. The first three steps
  need no other agent. The data cannot say "try in this order".
- **A tool asks back.** The Voice maker (still too long) has to ask the Story writer. The data has no field for it;
  it stands only in the table of section 4, like the other two "asks back".
- **The material brings its own conditions.** A clip comes with a licence that forbids things later (a real person in a
  bad light). That is no order and no gift; it is a rule that travels with one row to the end.
- **The logic could not say** that one line is followed through fact, order, clip, plan, cut and caption (rows that live
  alone); nor that a note on a tool belongs to a number in a kept thing.
- **Seen, but not drawn, because neither a card nor the walk stopped on it:** a list of clips and topics already used in
  earlier videos. YouTube names videos that all look alike as a reason not to pay, so a channel will need it.

## 11. The workflow as data
```json
{"resources": [{"id": "topic", "name": "The topic", "type": "variable", "kind": "text", "gate": false}, {"id": "house_look", "name": "House look", "type": "variable", "kind": "text", "gate": false}, {"id": "allowed", "name": "Allowed sources", "type": "variable", "kind": "text", "gate": false}, {"id": "own_voice", "name": "His own reading", "type": "variable", "kind": "sound", "gate": false}, {"id": "angle", "name": "Angle", "type": "made", "kind": "text", "gate": false}, {"id": "facts", "name": "Facts", "type": "made", "kind": "list", "gate": false}, {"id": "lines", "name": "Lines", "type": "made", "kind": "text", "gate": false}, {"id": "orders", "name": "Search orders", "type": "made", "kind": "list", "gate": false}, {"id": "proofs", "name": "Proof sheet", "type": "made", "kind": "text", "gate": true}, {"id": "candidates", "name": "Found clips", "type": "made", "kind": "list", "gate": false}, {"id": "sounds", "name": "Found sounds", "type": "made", "kind": "list", "gate": false}, {"id": "voice", "name": "Voice", "type": "made", "kind": "sound", "gate": false}, {"id": "word_times", "name": "Word times", "type": "made", "kind": "list", "gate": false}, {"id": "heard", "name": "Heard again", "type": "made", "kind": "list", "gate": false}, {"id": "picture_plan", "name": "Picture plan", "type": "made", "kind": "list", "gate": false}, {"id": "picture_track", "name": "Picture track", "type": "made", "kind": "video", "gate": false}, {"id": "sound_track", "name": "Sound track", "type": "made", "kind": "sound", "gate": false}, {"id": "draft", "name": "Draft video", "type": "made", "kind": "video", "gate": false}, {"id": "check_pictures", "name": "Check pictures", "type": "made", "kind": "list", "gate": false}, {"id": "measures", "name": "Measured faults", "type": "made", "kind": "list", "gate": false}, {"id": "rights", "name": "Rights sheet", "type": "made", "kind": "list", "gate": false}, {"id": "findings", "name": "Findings", "type": "made", "kind": "list", "gate": false}, {"id": "final", "name": "Final video", "type": "made", "kind": "video", "gate": true}], "agents": [{"id": "writer", "name": "Story writer", "kind": "one", "model": "opus", "reads": ["topic", "house_look"], "steps": [{"works": ["choose the promise, the hook and the possible items"], "gives": ["angle"], "after": null}, {"works": ["write the lines from the facts", "say for every piece what must be seen and heard"], "gives": ["lines", "orders"], "after": null, "reads": ["angle", "facts", "house_look", "allowed"]}]}, {"id": "keeper", "name": "Fact keeper", "kind": "one", "model": "sonnet", "reads": ["angle"], "steps": [{"works": ["find for each item what is true, and the page that says so"], "gives": ["facts"], "after": null}, {"works": ["hold every line against its fact"], "gives": ["proofs"], "after": null, "reads": ["lines", "facts"]}], "finds": "send_back", "back": ["writer"]}, {"id": "finder", "name": "Material finder", "kind": "tool", "reads": ["orders", "allowed"], "steps": [{"works": ["search and fetch clips, recordings and music", "read each licence, leave out what is not allowed", "make a strip of pictures of each clip"], "gives": ["candidates", "sounds"], "after": null}]}, {"id": "voicer", "name": "Voice maker", "kind": "tool", "reads": ["lines", "house_look", "own_voice"], "steps": [{"works": ["let the lines be spoken, or take his reading", "time every word", "listen to it again", "leave out 'may go' lines if it is too long"], "gives": ["voice", "word_times", "heard"], "after": "proofs"}]}, {"id": "picker", "name": "Picture editor", "kind": "one", "model": "opus", "reads": ["candidates", "orders", "word_times", "facts", "house_look"], "steps": [{"works": ["choose the picture for every piece of the words, seeing the whole row"], "gives": ["picture_plan"], "after": null}]}, {"id": "builder", "name": "Picture builder", "kind": "tool", "reads": ["picture_plan", "candidates", "word_times", "house_look"], "steps": [{"works": ["cut the clips to the words, make them upright, bring them near one look", "draw maps, numbers and cards"], "gives": ["picture_track"], "after": null}]}, {"id": "sounder", "name": "Sound layer", "kind": "tool", "reads": ["voice", "word_times", "sounds", "lines", "house_look"], "steps": [{"works": ["lay music and recordings under and between the words", "measure how loud each is"], "gives": ["sound_track"], "after": null}]}, {"id": "joiner", "name": "Joiner", "kind": "tool", "reads": ["picture_track", "sound_track", "word_times", "heard", "picture_plan", "candidates", "sounds", "house_look"], "steps": [{"works": ["lay the captions and the bars, join everything", "take the check pictures", "measure what code can measure", "list the rights of all that is used"], "gives": ["draft", "check_pictures", "measures", "rights"], "after": null}, {"works": ["hand out the draft that passed, with the text for posting"], "gives": ["final"], "after": null, "reads": ["draft", "findings", "rights", "facts", "angle"]}]}, {"id": "reviewer", "name": "Picture reviewer", "kind": "one", "model": "opus", "reads": ["check_pictures", "orders", "facts", "candidates", "measures", "rights"], "steps": [{"works": ["hold every picture against the words spoken over it"], "gives": ["findings"], "after": null}], "finds": "send_back", "back": ["picker", "writer"]}]}
```

## 12. A first real run on this PC
Claude models only, Windows with ffmpeg, no voice service, nobody makes sound, no account at any clip library.

**What I looked at on this PC** (lists only): ffmpeg 9.1 is there; Python has numpy, Pillow, scipy and faster-whisper,
and two English speech-to-text models lie ready; Windows has two built-in English voices (David, Zira).

**Which agents can work as they are** (a skill text each)
| Agent | Can it work now? | Model |
|---|---|---|
| Story writer | yes, reads and writes text | Opus 5.6 |
| Fact keeper | its second work yes; its first needs the web, which the app does not have. For the test a Claude session outside the app can look the pages up | Sonnet 5.6 |
| Picture editor | yes, as soon as there are strips of pictures to look at | Opus 5.6 |
| Picture reviewer | yes, as soon as there is a sheet of the draft | Opus 5.6 |

**What must be written as code first, in this order.** Sizes are my guess, for this one test, not for the app.
| Code | For the test it is enough that it can | Size |
|---|---|---|
| 1. Times without a voice | give every word a second from a reading speed (about 2.5 words a second) and the pauses; same form as real word times | small, about 50 lines |
| 2. Joiner | captions from the times, join, check pictures, measured faults, rights list | medium, about 200 lines |
| 3. Picture builder | cut, crop upright, bring light and colour near each other | medium, about 150 lines |
| 4. Cards and a simple map | text and number cards; the map needs map data, so a card with the place's name will do | small, about 100 lines |
| 5. Strips | from a folder of clips: pictures from start to end, length, size | small, about 60 lines |
| 6. Library search | one library, with his key | medium, about 200 lines; can wait: a folder filled by hand does the same |
| 7. Sound layer, listening again | nothing to do while nobody makes sound | wait |

**What the owner must give or allow**
- **A footage source and its rights.** Either a free account at a library such as Pexels or Pixabay, which only he can
  open; or his yes to download named clips from places that need no account, such as public archives. I have not checked
  what they hold or allow; each clip's page must be read. Or a folder of clips that are his.
- **A voice.** Either an account at a voice service, or his own reading, or his yes to a built-in Windows voice. That one
  costs nothing and needs no account. I have not tried it; I expect it to sound flat, but it would give true word times.
- Later: a source of music.

**What a test without them could still show**
1. **Without footage and without a voice:** angle, facts, lines and Proof sheet for one topic. This is half of the
   thinking, and he can judge it on his phone by reading.
2. The same, joined to a **silent video of cards**: each piece of the words shows a plain card that says what should
   be seen there ("a white whale, close"). It shows pace, captions, the length and whether the orders make sense.
3. It would **not** show the heart of this kind: whether found clips fit the words, whether twenty strangers' clips look
   like one video, whether it holds anybody. For that, about 60 allowed clips in one folder are enough.

**Passed when:** every line has a page on which the quoted sentence really stands; no word is on the screen too short to
read; the video is under 60 seconds; every piece has a card that a stranger could search with. With clips: the reviewer
names each picture rightly without being told the choice, and every used clip has a row in the Rights sheet.
