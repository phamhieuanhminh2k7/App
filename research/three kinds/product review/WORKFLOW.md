# A short product review: the workflow (23 December 2026)

Made with the skill `workflow-builder`, on paper: nothing was filmed, written or cut, and no agent of the app ran.
Two real videos were taken apart from still pictures in `BREAKDOWN.md` beside this file; their words are not known.
Three helpers (Sonnet 5.6) answered as the makers of the components (their cards: `work\cards A.md`, `B`, `C`); they
did not see each other's answers. The skill asks for a stronger model on the group with the story; I was told to use
Sonnet for all three. No second round was run: no new thinking part came out of the joining, only new works for agents
that were there. The tables of sections 2, 3, 4 and 11 are made by `work\flow.py` from one list, which also checks that
every thing has a maker and a reader and that nothing waits for itself.

**What is special here.** Four things can come only from you: the product, the film, the voice and the opinion. So you
are not only the one who approves; you are a maker in the middle of the work. The agents ask, sort, plan, check and
cut. They never fill a gap in your opinion: they ask, or the sentence is not said.

## 1. The finished video
1 to 4 minutes; 90 seconds if you say nothing else. At the bottom: real film of the real thing, a new picture every 2
to 5 seconds, four kinds in turn: the thing alone on a plain surface, very close details, the thing in the hand or on
the body, the thing doing its job in real places. A named person uses it and says what is good and what is bad, to the
camera or over the pictures. Each claim has its own picture that shows it. On top: subtitles, the name of the person
and of the product, the price, short words for good and bad. If the thing was free, lent or paid for by the seller,
that is heard and seen. Under it: the real clicks and lids of the thing, perhaps quiet music. It opens on a very close
picture of the thing and ends on the verdict. (Seen in the real videos: the picture side. What is said, the price and
the verdict are a guess from what makers write about their work.)

## 2. Components
| Component | What it is | Made by | Today |
|---|---|---|---|
| Product card | exact name, version, link; what he paid and when; how he got it and any gain from the seller; box sealed, opened or used | the user gives it | exists |
| House look | lettering, colours, mark, his name; tall or wide, usual length, language, face seen or hands only, alone or with a friend; given once and kept | the user gives it | missing: nothing is kept from video to video |
| Film-first sheet | what he must film before the box is opened or use changes the thing; each shot to be marked filmed or lost | Writer | exists: a text by an agent |
| Opinion notes | after he used it: he says or types freely what he thinks and what he did with it; and which first shots are filmed or lost | the user, asked by: Film-first sheet | exists |
| Words of the notes | his notes as text, each word with its second, doubtful words marked | Ears and eyes | missing: the app does not turn a given recording into words by itself; the part is on this PC |
| Point list | his opinion sorted: good, bad or mixed; his exact words; what he did to know it, or 'not tried'; how much it weighs, or 'not said' | Writer | exists: a list by an agent |
| Fact sheet | numbered facts on this version: price, weight, battery, what is in the box; each with source, date, and whether it is only the seller's word | Truth checker | missing: no agent can read the web |
| Questions back | at most six open points, each answered in one breath; it never puts an opinion into his mouth | Writer | exists: a text by an agent |
| His answers | his own words on the open points, or 'leave it out' | the user, asked by: Questions back | exists: a request in the middle |
| Script (gate) | numbered sentences; each is opinion, own experience or fact, with the number of its point or fact; the line on how he got the product; the verdict | Writer | exists: a text by an agent |
| Script review | each sentence held against his words, the facts and the rules: what is sharper, softer, untried or without a source | Truth checker | exists: a reviewer that sends back |
| Filming plan | for his phone, by place: each shot with its sentences, what happens, how near, how long, must or extra; then the sentences to read aloud | Writer | exists as a whole list; a row cannot live alone |
| Posting sheet | title, description, the line on how he got it, and whether to tick 'paid promotion' | Writer | exists: a text by an agent |
| His film | all clips as the camera wrote them, the real product only; clips he adds later join them | the user, asked by: Filming plan | not checked: many clips given as one thing |
| His voice | the script read aloud, several tries, or spoken in the clips | the user, asked by: Filming plan | exists |
| Said words | every spoken word with file and second; the tries of each sentence; where he said something else than the script | Ears and eyes | missing: for given recordings |
| Stills and measures | per clip: pictures with their seconds, blur, shake, darkness, loudness, product noises | Ears and eyes | missing: pictures are not a kind of resource |
| Material list | per clip: what is really seen, good seconds, which planned shot, private things in view | Clip reader | exists: a list by a crew, one per file |
| Holes list | sentences with no usable try or no honest picture, and how to film each again; sent to him at once | Editor | exists: a list by an agent |
| Cut list | per sentence: the chosen try; the clips over it from second to second; crop; noises to keep; holes marked | Editor | partly: an app cut by seconds exists, by sentences not |
| Music | one track he may use, with where the right comes from; or 'none' | the user gives it | exists |
| Picture and sound track | the cut made: his voice even, product noises kept, music low; no texts on it | Cut and mix | partly: cut by seconds and music exist; many clips under a given voice not checked |
| Track measures | loudness, voice against music, black or frozen pictures, voice and lips apart, and the true second of every piece | Cut and mix | partly |
| Texts on the picture | subtitles, his name, product name, price, short good and bad words, and the line on how he got it | Side things | exists: captions and timed text |
| Texts log | every text with its seconds, its place and the point, fact or sentence it comes from | Side things | exists |
| Truth review | what is really heard, written on the picture and put on the posting sheet, held against his words, the facts and the rules | Truth checker | exists: a reviewer that sends back |
| Picture review | per second: a claim not shown, a picture that suggests a test he did not do, an unreadable text, something private | Picture reviewer | exists: a reviewer that sends back |
| Final video (gate) | picture, texts and sound in one file | Export | exists: export |

## 3. Agents
Nine boxes: five that think, one crew, three tools.

| Agent | Kind | Its works in order: reads -> gives |
|---|---|---|
| Writer | one model, Opus 5.6 | 1. say what must be filmed before the box is opened: Product card, House look -> Film-first sheet<br>2. sort his opinion into points: Words of the notes, Product card -> Point list<br>3. ask what his notes leave open: Point list, Fact sheet, Product card -> Questions back<br>4. write what is said, sentence by sentence: Point list, His answers, Fact sheet, Product card, House look, Words of the notes -> Script<br>5. plan the shots he must film; write the posting sheet: Script, Script review, Product card, House look, Words of the notes (after the yes to Script) -> Filming plan, Posting sheet |
| Ears and eyes | tool (code) | 1. turn his notes into words: Opinion notes, Product card -> Words of the notes<br>2. time every spoken word; take stills and measures from every clip: His film, His voice, Script, Product card -> Said words, Stills and measures |
| Truth checker | one model, Opus 5.6, a reviewer that sends back | 1. find the facts and their sources: Product card, Point list -> Fact sheet<br>2. hold the script against his words and the facts: Script, Point list, His answers, Fact sheet, Product card -> Script review<br>3. hold what is heard and written against them too: Said words, Cut list, Texts on the picture, Texts log, Posting sheet, Script, Point list, His answers, Fact sheet, Product card -> Truth review |
| Clip reader | a crew of Sonnet 5.6 | 1. say what each clip really shows: Stills and measures, Filming plan, Product card -> Material list |
| Editor | one model, Opus 5.6 | 1. say which sentences have no usable try or picture: Script, Filming plan, Said words, Material list -> Holes list<br>2. choose the tries and lay the clips on them: Script, Said words, Material list, Holes list, House look -> Cut list |
| Cut and mix | tool (code) | 1. make the cut and the sound; measure them: Cut list, His film, His voice, Music, House look -> Picture and sound track, Track measures |
| Side things | one model, Sonnet 5.6 | 1. subtitles, names, price, good and bad words, how he got it: Picture and sound track, Track measures, Cut list, Said words, Script, Point list, Fact sheet, Product card, House look -> Texts on the picture, Texts log |
| Picture reviewer | one model, Opus 5.6, a reviewer that sends back | 1. hold every shot against its sentence: Texts on the picture, Texts log, Track measures, Cut list, Material list, Script, Product card -> Picture review |
| Export | tool (code) | 1. join everything into one file: Picture and sound track, Texts on the picture, Truth review, Picture review -> Final video |

**Why these and not more.**
- **Writer** is one agent for the film-first sheet, the points, the questions, the script, the filming plan and the
  posting sheet: all are "what is said, and what must be seen for it". "I don't mean it like that" then lands in one
  place. The dearer way not taken: an interviewer, a script writer and a shot planner; each would have to learn your
  opinion again, and it would shift a little at each hand-over.
- **Truth checker** is apart from the Writer, because a writer does not see where he made your words stronger. It finds
  the facts AND checks against them: both are "is this so, and who says it". It compares one thing (what is claimed)
  with one other thing (what is known: your words and the facts). The dearer way not taken: a fact finder, an opinion
  checker and a rules checker, three agents reading the same sentences. The weak spot: a wrong fact it found itself is
  not seen by a second agent. So each fact carries its source and date.
- **Clip reader** is a crew, one helper per clip: simple looking, the same for every clip, side by side.
- **Editor** is one agent for the tries, the holes and the cut: which try, which picture and what is missing are one
  look over the same table.
- **Side things** is one agent for all texts: they share the same free space of the picture.
- **Picture reviewer** is apart from the Truth checker: it needs eyes, the other needs your words. Two different
  judgements.
- **Tools** are everything without thinking: hearing words, taking stills, cutting, mixing, joining.
- **Not there on purpose:** a voice maker (another voice must not speak your opinion), a picture maker (the real thing
  is shown), a music agent (one file you may use, or none). A picture for the front of the video (thumbnail) was asked
  for by no card, so it is left out.

## 4. Connections
| From | To | Kind | What passes | | Why |
|---|---|---|---|---|---|
| the user | Writer | the user gives, at the start | Product card | must have | what the thing is, whether the box is still closed, and any gain from the seller: without the last the script stops |
| the user | Writer | kept from video to video | House look | must have | length, tall or wide, face or hands: ONE place, because two helpers assumed different things |
| Ears and eyes | Writer | needs a listen first | Words of the notes | must have | the only source of the opinion; also which first shots are lost |
| Writer | Writer | gives (its own earlier work) | Point list | must have | questions and sentences point to a point by its number |
| Truth checker | Writer | needs a look first (on the web) | Fact sheet | better with | numbers only from here; a fact not found is left out |
| the user | Writer | the user gives, asked in the middle | His answers | must have | a gap in his opinion is asked, never filled; 'leave it out' is an answer |
| Writer | Writer | stops for approval | Script | must have | he films and speaks only what he has said yes to |
| Truth checker | Writer | waits for another agent | Script review | must have | a sentence that is not true must not cost him a filming day |
| the user | Ears and eyes | the user gives, after living with the thing | Opinion notes | must have | hours or days of use lie before it; no agent can shorten them |
| the user | Ears and eyes | the user gives, at the start | Product card | better with | the product's name spelled right |
| the user | Ears and eyes | the user makes it to an order | His film | must have | the real product, filmed by him from the plan |
| the user | Ears and eyes | the user makes it to an order | His voice | must have | his own voice; no other voice speaks his opinion |
| Writer | Ears and eyes | gives | Script | must have | to number the tries and find where he said something else |
| the user | Truth checker | the user gives, at the start | Product card | must have | the exact version and the gain |
| Writer | Truth checker | gives | Point list | must have | which facts are needed; later: his words, against which all is held |
| Writer | Truth checker | gives | Script | must have | what is claimed |
| the user | Truth checker | the user gives, asked in the middle | His answers | must have | his later words count as much as his notes |
| Truth checker | Truth checker | gives (its own earlier work) | Fact sheet | must have | each with source and date |
| Ears and eyes | Truth checker | needs a listen first | Said words | must have | he may say more than the script: what is heard counts, not what was written |
| Editor | Truth checker | gives | Cut list | must have | which tries are really in the video |
| Side things | Truth checker | needs a look first | Texts on the picture | must have | the line on how he got it must be seen as well as heard |
| Side things | Truth checker | gives | Texts log | must have | each text with where it comes from |
| Writer | Truth checker | gives | Posting sheet | must have | a title may claim more than the video |
| Ears and eyes | Clip reader | split among a crew | Stills and measures | must have | one helper per clip |
| Writer | Clip reader | gives | Filming plan | better with | to name the planned shot; the description stands without it |
| the user | Clip reader | the user gives, at the start | Product card | must have | is it the right thing and version |
| Writer | Editor | gives | Script | must have | the order and the sentence numbers |
| Writer | Editor | gives | Filming plan | must have | which shot was meant for which sentence |
| Ears and eyes | Editor | tied to a word | Said words | must have | a picture changes on a spoken word; the voice is the ruler |
| Clip reader | Editor | needs a look first | Material list | must have | it chooses by what is seen, not by the file name |
| Editor | Editor | gives (its own earlier work) | Holes list | must have | a hole gets a neutral honest shot, never one that suggests a test |
| the user | Editor | kept from video to video | House look | better with | shape and pace |
| Editor | Cut and mix | gives | Cut list | must have |  |
| the user | Cut and mix | the user makes it to an order | His film | must have | the clips themselves |
| the user | Cut and mix | the user makes it to an order | His voice | must have | the chosen tries |
| the user | Cut and mix | the user gives, asked without waiting | Music | better with | no answer means no music |
| the user | Cut and mix | kept from video to video | House look | must have | size and pictures a second |
| Cut and mix | Side things | gives | Picture and sound track | must have | where there is room |
| Cut and mix | Side things | gives | Track measures | must have | the true seconds after the cut |
| Editor | Side things | gives | Cut list | must have | which try is heard |
| Ears and eyes | Side things | tied to a word | Said words | must have | a subtitle is the word he said, not the word he should have said |
| Writer | Side things | gives | Script | must have | the verdict and the line on how he got it |
| Writer | Side things | gives | Point list | must have | short good and bad words stay in his meaning |
| Truth checker | Side things | gives | Fact sheet | must have | a number is copied, never typed again |
| the user | Side things | the user gives, at the start | Product card | must have | the exact name and what he paid |
| the user | Side things | kept from video to video | House look | must have | lettering, colours, mark, his name |
| Side things | Picture reviewer | needs a look first | Texts on the picture | must have | single pictures of the finished video: one a second, and at every cut and text |
| Side things | Picture reviewer | gives | Texts log | must have |  |
| Cut and mix | Picture reviewer | needs a look first | Track measures | better with | the only thing it knows of movement and sound |
| Editor | Picture reviewer | gives | Cut list | must have | which clip lies there and why |
| Clip reader | Picture reviewer | gives | Material list | must have | the private things already found |
| Writer | Picture reviewer | gives | Script | must have | what the picture must show |
| the user | Picture reviewer | the user gives, at the start | Product card | must have | the right version |
| Cut and mix | Export | gives | Picture and sound track | must have |  |
| Side things | Export | gives | Texts on the picture | must have |  |
| Truth checker | Export | waits for another agent | Truth review | must have | nothing is joined while work is sent back |
| Picture reviewer | Export | waits for another agent | Picture review | must have | the same |
| Writer | the user | gives, for him to act on | Film-first sheet | must have | he films these before he opens the box |
| Writer | the user | gives, for him to act on | Questions back | must have | he answers in his own words |
| Writer | the user | gives, for him to act on | Filming plan | must have | he films by it and reads the sentences aloud |
| Editor | the user | gives, for him to act on | Holes list | must have | he films what is missing, or lets it be; the work goes on meanwhile |
| Writer | the user | gives, for him to act on | Posting sheet | must have | he copies it by hand when he posts |
| Truth checker | Writer | sent back by a reviewer | faults, each with its place | must have | a sentence or title that is not his meaning, not tried or without a source |
| Truth checker | Editor | sent back by a reviewer | faults, each with its place | must have | he said something untrue or new: another try, or the sentence goes |
| Truth checker | Side things | sent back by a reviewer | faults, each with its place | must have | a text sharper than his words, or the line on how he got it not seen |
| Picture reviewer | Editor | sent back by a reviewer | faults, each with its place | must have | another clip or another crop |
| Picture reviewer | Side things | sent back by a reviewer | faults, each with its place | must have | a text unreadable or on the product |

## 5. The order
1. You give the product card. **If the box is still closed**, the Writer sends the film-first sheet at once. You film
   the opening and the first switch-on. This comes before everything, because it happens once.
2. You use the thing, for hours or days. Then you speak your notes, freely.
3. The tool turns them into words. The Writer sorts the points. The Truth checker finds the facts. The Writer asks you
   at most six questions. You answer.
4. The Writer writes the script. The Truth checker holds it against your words; it may go back twice. **You say yes.**
5. The Writer gives the filming plan with the sentences to read aloud, and the posting sheet. You film and speak, in
   any order.
6. The tool hears your voice and takes stills. The clip readers look, all clips side by side.
7. The Editor lists the holes and sends them to you at once. It does not wait: it cuts with what is there.
8. Cut and mix, then the texts. Then the Truth checker and the Picture reviewer look side by side. Work may go back
   twice.
9. Everything is joined. **You watch the whole.** You post it yourself, with the posting sheet.

Most of the time passes with you, not with the agents: the days of use, and by a helper's guess 30 to 60 minutes of
filming.

## 6. Gates
| What he approves | Where | What a wrong yes costs |
|---|---|---|
| **The script**: every sentence is what he thinks | before he films and speaks | his filming and speaking again; the dearest thing in this workflow |
| **The final video** | at the end | after posting: a public mistake under his name. It is also the only moment tone, movement and the mix are judged by eyes and ears |

- **No gate on the point list.** The same mistake is seen in the script, in the form the listener hears it.
- **No gate on the filming plan.** He carries it out himself; what he cannot film he leaves out.
- **No gate on the holes list.** He gets it at once, and a new cut costs minutes. Stopping would only add waiting. A
  hole gets a neutral honest picture (the thing alone, or his face).

## 7. What the user is asked
| The question | When | What it saves | Assumed without an answer |
|---|---|---|---|
| Exact name and version (a photo of the label is enough), what you paid, the link | at the start | facts about another version | nothing starts without the name |
| **How did you get it? Free, lent, paid for, a link that earns money?** | at the start | a hidden advertisement | **nothing is assumed: the script does not start** |
| Is the box still closed? | at the start | the one chance to film the opening | yes, closed: the film-first sheet comes first |
| Your notes, freely | after using it | everything hangs on them | the work waits |
| At most six questions: your verdict, what bothered you most, how long you used it, did you try this yourself | in the middle, once | an invented opinion | the work waits; "leave it out" is a full answer, and then the point is not said |
| Is the script what you think? | gate | filming twice | the work waits |
| Can you film the missing shots? | without waiting | sentences without a proof | no new film: neutral pictures, and the review names them |
| Do you have music you may use? | without waiting | a claim on your video | no music |

**Asked once and kept in the house look**, because the helpers assumed different things: tall or wide (one assumed
tall; the two real videos are wide); your face or only hands (one assumed hands only; in the real videos the person is
seen); the length; the language; alone or with a friend. **One rule for the price:** what you paid, with the word
"paid", not today's price in the shop.

## 8. Missing parts
| Part | What it must do | Kind | Size |
|---|---|---|---|
| **Eyes for your clips** (half of Ears and eyes) | open phone film of any kind; stills with their seconds; numbers for blur, shake, darkness and loudness; the peaks of product noises | tool | medium |
| **A cut by sentences from many clips** (Editor's list and the Cut) | lay chosen clips over chosen voice tries by sentence number, crop, keep a product noise, give back the true seconds | tool | medium; the app cuts by seconds already |
| **Reading the web, with the source kept** | find price, weight, battery on real pages; keep the link and the date; open a link again to see that it is alive | an agent's tool | medium |
| **Ears for a given recording** (the other half) | the second of every word in your notes, your voice and your clips; number the tries of each sentence; mark where you said something else | tool (speech-to-text is on this PC; matching the tries is new code) | small to medium |
| **Pictures as a kind of resource** | stills that agents read and that you see | the app's logic | medium |
| **Many clips as one given thing** | a folder of clips, to which later clips are added, and only the new ones are read | the app's logic | small to medium |
| **Hiding something private** | blur one area of a clip while it moves | tool | small if it stands still, medium if it moves |
| **House look kept from video to video** | given once, read by every video | the app's logic | small |
| **Track measures** | voice against music, black or frozen pictures, voice and lips apart | code | small; the last one medium |
| **Rows that live alone** | one changed sentence makes only its own shot, try and text new | the app's logic | large |
| **A model that hears tone and watches movement** | which try sounds best, does a cut jerk | outside model | not decided; until then it is you |

## 9. The walk
The imagined video: earphones. Three things wrong: **(a)** the box is already open and the first switch-on was never
filmed; **(b)** the notes say "battery is a bit short" with no number, and the product card says "a friend who works
there gave it to me"; **(c)** while speaking he adds "the best you can buy under 100", and one of his clips shows the
address on the parcel; three clips are blurred.

| Step | What happens | Holds? |
|---|---|---|
| Product card | "gave it to me" by somebody who works at the seller | **broke, flaw (b).** Is that a gain? The Writer may not decide it. Changed: how he got it is a must on the card. Here he is asked and says it was free. The line "I got it for free" is then a fixed sentence |
| Film-first sheet | the box is open | **broke, flaw (a).** The sheet comes too late. Changed: the card says closed, opened or used, and the notes say which first shots are lost. The Writer plans no lost shot, and nobody closes the box again and plays a first opening |
| Points | "battery: bad, a bit short; how he knows it: not said" | yes: the hole is visible, not filled |
| Facts | seller says 5 hours, with link and date | yes |
| Questions | "When did it run out for you?" He says: "after three hours on a walk" | yes: now it is experience |
| Script | the first text says "the battery is terrible" | the Truth checker sends it back: sharper than "a bit short" |
| Yes to the script, plan | eleven shots, four of them must | yes |
| He films and speaks | he adds "the best you can buy under 100" | **broke, flaw (c).** The first drawing checked only the script. Changed: the Truth checker has a third work and holds what is HEARD, written and posted against his words. He tried no others, so another try is used, or the sentence goes |
| Clip readers | one clip shows the address, three are blurred | yes: marked private, marked unusable |
| Holes list | the battery sentence has no picture | sent at once; the cut goes on with the thing alone on the table |
| Cut | he films the phone showing "battery empty" the next day | only the new clip is read; the Editor lays it in; one sentence is cut new |
| Side things | subtitle, "3 hours", "got it for free" | yes: numbers copied from points and facts |
| Picture reviewer | the address is seen for half a second at the edge of another clip | sent back: another crop. Between two stills it can miss this, so the review tells him to look for it himself |

**The changes**
| Change | Made again | Kept |
|---|---|---|
| He changes his opinion late (after a week the battery is fine) | that point, its sentence, the verdict if it hung on it, the check; **his voice for that sentence**; its cut and texts | all film, all other sentences |
| He cannot film one planned shot | nothing at once; the sentence gets a neutral picture or goes | everything |
| The price in the shop changes | nothing: the video says what he paid | everything; the posting sheet gets today's link |
| The seller offers money after the script is approved | the line on how he got it, his voice for it, texts, posting sheet | the opinion: it may not move, and the Truth checker holds it against the OLD notes |
| The web cannot be reached for an hour | nothing; the points are sorted, and facts, questions and script wait | everything |
| He gives no answer to the questions | nothing | the work waits. If he says "go on", each open point is left out. Without a verdict the video ends on the good and the bad, and says no verdict |
| A reviewer sends work back twice | that sentence or that shot, twice | then it stays marked, and he decides at the final. **One exception: a missing line on how he got it never passes** |

## 10. New kinds of connection, and what the logic could not say
- **The user makes it to an order.** Film and voice are not "given at the start" and not "an answer to a question". He
  gets a plan, works for an hour, and brings back something that can be good, bad or missing. The app can say it as a
  thing asked for in the middle, but not that he can fail at it like an agent.
- **Happens once.** The opening of the box cannot be made again. Every other thing in this workflow can. The logic has
  no mark for "lost for ever", so the mark stands in the text of the notes.
- **Waits for life.** Between the box and the notes lie hours or days of use. No agent can shorten them. The work must
  be able to sleep and wake.
- **May not be filled.** For most needs the workflow assumes something when he is silent. For his opinion and for how he
  got the thing it must not. The logic knows "must have" and "better with", but not "must have, and never assume".
- **The order grows its own hole.** The holes list asks for more film, and more film changes the holes list. Drawn
  openly this is a circle. It is broken like this: new clips join "His film" as a new version, and only they are read.
- **The logic could not say:** that one sentence is followed through plan, clip, try, cut and text (rows that live
  alone); that a reviewer may let everything pass after two rounds except one thing; that code should compare the notes
  before and after money is offered.

## 11. The workflow as data
```json
{"resources": [{"id": "card", "name": "Product card", "type": "variable", "kind": "text", "gate": false}, {"id": "house", "name": "House look", "type": "variable", "kind": "text", "gate": false}, {"id": "film_first", "name": "Film-first sheet", "type": "made", "kind": "text", "gate": false}, {"id": "notes", "name": "Opinion notes", "type": "variable", "kind": "sound", "gate": false, "asked_by": "film_first"}, {"id": "notes_words", "name": "Words of the notes", "type": "made", "kind": "text", "gate": false}, {"id": "points", "name": "Point list", "type": "made", "kind": "list", "gate": false}, {"id": "facts", "name": "Fact sheet", "type": "made", "kind": "list", "gate": false}, {"id": "questions", "name": "Questions back", "type": "made", "kind": "text", "gate": false}, {"id": "answers", "name": "His answers", "type": "variable", "kind": "text", "gate": false, "asked_by": "questions"}, {"id": "script", "name": "Script", "type": "made", "kind": "text", "gate": true}, {"id": "claim_review", "name": "Script review", "type": "made", "kind": "list", "gate": false}, {"id": "plan", "name": "Filming plan", "type": "made", "kind": "list", "gate": false}, {"id": "posting", "name": "Posting sheet", "type": "made", "kind": "text", "gate": false}, {"id": "footage", "name": "His film", "type": "variable", "kind": "video", "gate": false, "asked_by": "plan"}, {"id": "voice", "name": "His voice", "type": "variable", "kind": "sound", "gate": false, "asked_by": "plan"}, {"id": "said", "name": "Said words", "type": "made", "kind": "list", "gate": false}, {"id": "stills", "name": "Stills and measures", "type": "made", "kind": "list", "gate": false}, {"id": "material", "name": "Material list", "type": "made", "kind": "list", "gate": false}, {"id": "holes", "name": "Holes list", "type": "made", "kind": "list", "gate": false}, {"id": "cut_list", "name": "Cut list", "type": "made", "kind": "list", "gate": false}, {"id": "music", "name": "Music", "type": "variable", "kind": "sound", "gate": false}, {"id": "track", "name": "Picture and sound track", "type": "made", "kind": "video", "gate": false}, {"id": "track_check", "name": "Track measures", "type": "made", "kind": "list", "gate": false}, {"id": "texts", "name": "Texts on the picture", "type": "made", "kind": "change", "gate": false}, {"id": "texts_log", "name": "Texts log", "type": "made", "kind": "log", "gate": false}, {"id": "truth_review", "name": "Truth review", "type": "made", "kind": "list", "gate": false}, {"id": "pic_review", "name": "Picture review", "type": "made", "kind": "list", "gate": false}, {"id": "final", "name": "Final video", "type": "made", "kind": "video", "gate": true}], "agents": [{"id": "writer", "name": "Writer", "kind": "one", "model": "opus", "reads": ["card", "house"], "steps": [{"works": ["say what must be filmed before the box is opened"], "gives": ["film_first"], "after": null}, {"works": ["sort his opinion into points"], "gives": ["points"], "after": null, "reads": ["notes_words", "card"]}, {"works": ["ask what his notes leave open"], "gives": ["questions"], "after": null, "reads": ["points", "facts", "card"]}, {"works": ["write what is said, sentence by sentence"], "gives": ["script"], "after": null, "reads": ["points", "answers", "facts", "card", "house", "notes_words"]}, {"works": ["plan the shots he must film", "write the posting sheet"], "gives": ["plan", "posting"], "after": "script", "reads": ["script", "claim_review", "card", "house", "notes_words"]}]}, {"id": "ears", "name": "Ears and eyes", "kind": "tool", "reads": ["notes", "card"], "steps": [{"works": ["turn his notes into words"], "gives": ["notes_words"], "after": null}, {"works": ["time every spoken word", "take stills and measures from every clip"], "gives": ["said", "stills"], "after": null, "reads": ["footage", "voice", "script", "card"]}]}, {"id": "truth", "name": "Truth checker", "kind": "one", "model": "opus", "reads": ["card", "points"], "steps": [{"works": ["find the facts and their sources"], "gives": ["facts"], "after": null}, {"works": ["hold the script against his words and the facts"], "gives": ["claim_review"], "after": null, "reads": ["script", "points", "answers", "facts", "card"]}, {"works": ["hold what is heard and written against them too"], "gives": ["truth_review"], "after": null, "reads": ["said", "cut_list", "texts", "texts_log", "posting", "script", "points", "answers", "facts", "card"]}], "finds": "send_back", "back": ["writer", "editor", "side"]}, {"id": "looker", "name": "Clip reader", "kind": "crew", "model": "sonnet", "reads": ["stills", "plan", "card"], "steps": [{"works": ["say what each clip really shows"], "gives": ["material"], "after": null}], "crew": {"rule": "one helper per clip; all read the same filming plan and product card", "size": "", "jobs": []}}, {"id": "editor", "name": "Editor", "kind": "one", "model": "opus", "reads": ["script", "plan", "said", "material"], "steps": [{"works": ["say which sentences have no usable try or picture"], "gives": ["holes"], "after": null}, {"works": ["choose the tries and lay the clips on them"], "gives": ["cut_list"], "after": null, "reads": ["script", "said", "material", "holes", "house"]}]}, {"id": "cut", "name": "Cut and mix", "kind": "tool", "reads": ["cut_list", "footage", "voice", "music", "house"], "steps": [{"works": ["make the cut and the sound", "measure them"], "gives": ["track", "track_check"], "after": null}]}, {"id": "side", "name": "Side things", "kind": "one", "model": "sonnet", "reads": ["track", "track_check", "cut_list", "said", "script", "points", "facts", "card", "house"], "steps": [{"works": ["subtitles, names, price, good and bad words, how he got it"], "gives": ["texts", "texts_log"], "after": null}]}, {"id": "picture", "name": "Picture reviewer", "kind": "one", "model": "opus", "reads": ["texts", "texts_log", "track_check", "cut_list", "material", "script", "card"], "steps": [{"works": ["hold every shot against its sentence"], "gives": ["pic_review"], "after": null}], "finds": "send_back", "back": ["editor", "side"]}, {"id": "export", "name": "Export", "kind": "tool", "reads": ["track", "texts", "truth_review", "pic_review"], "steps": [{"works": ["join everything into one file"], "gives": ["final"], "after": null}]}]}
```

## 12. A first real run on this PC
What is here: Opus 5.6 and Sonnet 5.6, ffmpeg, Python, a speech-to-text part (faster-whisper). What is not here: a
voice service, sound made by anybody, a filmed product. **So there is no full run before you film something.**

**Which agents can work as they are**
| Agent | Today | What is needed |
|---|---|---|
| Writer | works as it is: text in, text out | its skill text |
| Truth checker | checking works as it is; **finding facts does not**: agents of the app cannot read the web | for the first run you paste the seller's page and your receipt into the product card |
| Ears and eyes | not yet | written as code, see below |
| Clip reader | the crew exists (one helper per file) | the stills must reach it |
| Editor | works as a list by an agent | the form of the list, so that code can check it |
| Cut and mix | partly: a cut by seconds, music and measured sound exist | written as code, see below |
| Side things | captions and timed text exist | its skill text |
| Picture reviewer | sending back exists; a look at single moments exists | its skill text |
| Export | exists | nothing |

**What must be written as code first, in this order** (sizes are my guess, not measured)
1. **Ears**: small. Speech-to-text is on this PC, and tonight's work on "a short cut from one long talk" already turns
   a long recording into timed words (`research\three kinds\long talk cut\work\words.py`). New: the tries of each
   sentence, and "he said something else here".
2. **Eyes**: medium. ffmpeg gives the stills and most of the numbers. The blur number needs trying out on real clips; a
   plain white surface looks blurred to code.
3. **Cut by sentences from many clips**: medium, the largest of the three. Best built on the cut the app has.
4. A fixed crop for private things: small. Reading the web and blur that follows a thing: later.

**What you must film and give**
| You give | How much |
|---|---|
| One real thing you own and really use. Best one bought with your own money: then nothing has to be declared | 1 |
| Product card: name, version, what you paid, how you got it, the seller's page as text | 5 lines |
| Notes: speak into the phone, freely, good and bad, and what you did with it | 2 to 5 minutes |
| Answers to at most six questions, then your yes to the script | a few minutes |
| Clips from the filming plan, phone held steady, the camera's own files (not sent through a chat app, that makes them worse) | about 10 to 15 clips of 5 to 10 seconds |
| The script read aloud, each sentence twice, in a quiet room | about 5 minutes |
| House look: tall or wide, your name on it, face or hands | once |

**The smallest first run.** The writing half should run without new code (not tried): give a product card, typed notes and
the seller's page as text. For this run the notes go straight to the Writer; the box Ears and eyes is left out of the
drawing until it is written. Out comes a checked script, a filming plan and a posting sheet. This tests the part that is
special here: does it ask where you said nothing, and does it leave your opinion as you said it? The picture half
follows when parts 1 to 3 are written and you have filmed.