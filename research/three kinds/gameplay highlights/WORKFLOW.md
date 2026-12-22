# Gameplay highlights, or montage: the workflow (23 December 2026)

Made with the skill `workflow-builder`, on paper: no recording was opened, nothing was cut, no agent of the app ran.
Two real videos were taken apart in `BREAKDOWN.md` beside this file, from small pictures only: **nobody has heard them
or seen them move.** Three helpers answered as the makers of the components (`work\cards A.md`, `B`, `C`) without
seeing each other's answers. One card of the second round (`cards D.md`) was written by the designer. The tables of
sections 2, 3, 4 and 11 are made by `work\flow.py` from one list, which also checks that every thing has a maker and a
reader and that nothing waits for itself.

**What is special here.** Nothing is written and nothing is invented: the moments are already in the recordings. Two
things decide the video. **Finding**: a few good seconds in many hours, by agents that cannot watch film. **Fitting**:
the peak of each moment on a beat of a song, by agents that cannot hear.

**Not covered:** funny highlights with memes, many captions and friends' voices. That is another kind; none was looked at.

## 1. The finished video
About three minutes, wide. The game's own picture fills the screen, with its bars and messages, so viewers can judge the
play. One player is the star. Each piece is one fight or trick: a short run-up, the peak, a breath; mostly 2 to 6
seconds, some 13, one long closing run. The place changes from piece to piece, because they come from many matches. A song
lies under everything; the game's sounds are low below it (a guess: not heard). The video has a shape: a calm opening,
fast fights, a calm middle, fast fights, a strong last moment, black. Few treatments: one part in black and white with
bars, a small zoom or a short slow motion on a peak. Words only on black cards, if he wants any. No voice tells anything.

## 2. Components
| Component | What it is | Made by | Today |
|---|---|---|---|
| The recordings | all his recorded play, several files, 2 to 20 hours; also any film scene he recorded from outside the player | the user gives it | exists for one file at a time; many long files: not checked |
| His wishes | his name in the game, moments he remembers, the length, words for the cards, what must never show; every line may be empty | the user gives it | exists |
| The song | one music file he may use; nothing of it is made here | the user gives it | exists |
| House look | his taste, given once and kept: clean or flashy, colour look, lettering of the cards, how loud the game is under the song, voices kept or not | the user gives it | missing: nothing is kept from video to video |
| Recording sheet | per file: length, picture size, pictures a second, what lies on each sound track, broken places; and a small light copy with the same seconds | Recording reader | missing: made only for Among Us recordings |
| Overview sheets | one small picture every half minute of all the hours, on sheets: which match, which place, where it is calm | Recording reader | missing |
| Signals | every second where something may have happened: loud places, game messages, markers he pressed, shouts, quick movement; and which kinds could not be looked for | Recording reader | missing |
| Song map | beats, bar starts, quiet and loud parts, the strongest hits, safe places to shorten or repeat; each with its second and sure or guessed | Song reader | missing |
| Game sheet | how to read this game: where its messages and bars sit, how HIS kill looks and how another's, how it looks when he only watches a friend, what is private | Scout | a text exists; kept for the next video of the same game: missing |
| Candidates | 30 to 60 possible moments, each a stretch of one file with wide edges, why it was picked, fight, trick or calm; the ones he named are marked | Scout | exists as a whole list; a row cannot live alone |
| Picture strips | per candidate: pictures close in time, each with its second, the message corner enlarged | Strip maker | missing: pictures are not a kind of resource |
| Close looks | only for the chosen moments: every picture of the second around the peak, and the sound's jump there | Strip maker | missing |
| Moment cards | per candidate: what happens, whose kill, earliest start, latest end, the second of the peak, strength 1 to 5, place and look, faults, private things | Watchers | exists as text from a crew; the pictures it needs are missing |
| Shape | the parts of the video on the parts of the song, calm or fast; which moment sits in each place, and two or three reserves | Montage planner | not checked |
| Cut plan | per piece: file, from and to, its speed, its place in the video, the peak and the beat it lands on, the song's own joins, the reason; what was left out and why | Montage planner | exists as a list; the cut from it: see Rough cut |
| Look plan | the few treatments: which piece, from when to when, what kind, how strong, why; the colour look. None of them moves a second | Montage planner | exists as a list |
| Words and title | his words for the black cards with their seconds, copied and never invented; one honest title; the second for the small picture | Montage planner | exists as a text |
| Rough cut (gate) | the pieces under the song with the game's sound low, every peak on its beat, no treatments; beside it the list of what was left out | Cutter | partly: cut by seconds exists; from many files under a song: not checked |
| Timeline | per piece: its seconds in the video and in its file, how far the peak is from its beat, how loud song and game are; it no longer moves after his yes | Cutter | partly: the open video knows its pieces; the measures are missing |
| Finished cut | the approved cut with treatments, colour and word cards on it | Cutter | partly: crop, zoom and text exist; speed, shake, colour: not checked |
| Check sheets | pictures of the finished cut at every peak, join and treatment, full size where writing may show; and what code measured | Cutter | partly: a look at one moment exists; sheets are missing |
| Cut review | per fault: piece, second, the picture that shows it, how sure; and what could not be judged | Checker | exists: a reviewer that sends back |
| Final video (gate) | picture and sound in one file; the title, the small picture, the list of pieces with their file and second | Export | exists: export; the small picture and the list are missing |

## 3. Agents
Nine boxes: two single models plan and find, one model reviews, one crew looks, five are tools.

| Agent | Kind | Its works in order: reads -> gives |
|---|---|---|
| Recording reader | tool (code) | 1. measure every file and make a light copy; lay one picture every half minute on sheets: The recordings -> Recording sheet, Overview sheets<br>2. go through all hours for loud places, messages, markers, shouts and quick movement: Recording sheet, Game sheet, His wishes -> Signals |
| Song reader | tool (code) | 1. find beats, bars, parts, hits and safe joins: The song -> Song map |
| Scout | one model, Opus 5.6 | 1. learn how this game shows what happens: Recording sheet, Overview sheets, His wishes -> Game sheet<br>2. join the signals into possible moments; add calm pieces from the overview: Signals, Recording sheet, Overview sheets, Game sheet, His wishes -> Candidates |
| Strip maker | tool (code) | 1. lay the pictures of every candidate on a strip: Candidates, Recording sheet, Game sheet, Signals -> Picture strips<br>2. take every picture around the peaks of the chosen moments: Shape, Moment cards, Recording sheet -> Close looks |
| Watchers | crew of 3 to 6, Sonnet 5.6: one subagent for every ten candidates, each candidate in exactly one | 1. look at one candidate and fill in its card: Picture strips, Candidates, Signals, Game sheet, His wishes -> Moment cards |
| Montage planner | one model, Opus 5.6 | 1. lay the video's parts on the song; choose the moments and the reserves: Moment cards, Song map, His wishes, House look -> Shape<br>2. see for itself that each chosen peak is true; set every piece to the picture and its peak on a beat: Shape, Close looks, Moment cards, Song map, Recording sheet, Game sheet -> Cut plan<br>3. choose the few treatments; place his words, name the video: Cut plan, Close looks, Song map, Game sheet, House look, His wishes (after the yes to Rough cut) -> Look plan, Words and title |
| Cutter | tool (code) | 1. lay the pieces under the song; mix song and game sound; measure every peak against its beat: Cut plan, The recordings, Recording sheet, The song, Song map, House look -> Rough cut, Timeline<br>2. put treatments, colour and word cards on; take the check pictures: Rough cut, Timeline, Look plan, Words and title, Game sheet, House look (after the yes to Rough cut) -> Finished cut, Check sheets |
| Checker | one model, Opus 5.6, a reviewer that sends back | 1. hold every piece of the finished cut against its row in the plans: Check sheets, Timeline, Cut plan, Look plan, Words and title, Moment cards, Game sheet, His wishes -> Cut review |
| Export | tool (code) | 1. write the file, the small picture and the list of pieces: Finished cut, Cut review, Words and title, Timeline -> Final video |

**Why these and not more, or fewer**
| Agent | Why it stands alone | The dearer way not taken |
|---|---|---|
| Recording reader | code goes through the hours once; no model looks at them | a model that looks at all hours: thousands of pictures for a few good seconds |
| Song reader | needs only the song, so it runs beside the long search | finding beats inside the planner: it cannot hear |
| Scout | knowing the game and picking possible moments is one kind of thinking: "what does this mean in this game?" | one agent for the game and one for the picking: the second would have to learn the game again |
| Strip maker | pictures from seconds, no thinking. First roughly for all, then closely for the chosen few | every single picture for all 60 candidates |
| Watchers | the same small job 30 to 60 times, side by side, on the cheaper model | one strong model that looks at all strips in one go; or one subagent per moment (each start costs about 60,000 tokens) |
| Montage planner | shape, choice, cut, treatments, words: each follows from the one before, and "make it calmer" must land in one place | a planner of moments and a planner of effects who send changes to and fro |
| Cutter | code. The mix is part of the cut, because he judges the cut by ear | an agent for sound: one song and one low track need no thinking |
| Checker | another judgement than making: it did not choose the pieces | the planner checking itself |
| Export | the app's own; waits for the review | - |

## 4. Connections
| From | To | Kind | What passes | | Why |
|---|---|---|---|---|---|
| the user | Recording reader | the user gives, at the start | The recordings | must have | the only place the moments can come from |
| Recording reader | Recording reader | gives (its own earlier work) | Recording sheet | must have | which sound track to listen to, which places are broken |
| Scout | Recording reader | needs a look first | Game sheet | must have | it can read the game's messages only when told in which corner they stand |
| the user | Recording reader | the user gives, asked without waiting | His wishes | better with | his name in the messages; the moments he remembers |
| the user | Song reader | the user gives, at the start | The song | must have | the backbone; it needs nothing else, so it runs beside the long search |
| Recording reader | Scout | gives | Recording sheet | must have | file lengths and broken places |
| Recording reader | Scout | needs a look first | Overview sheets | must have | it cannot watch hours; and calm pieces make no signal |
| the user | Scout | the user gives, asked without waiting | His wishes | better with | the moments he names are always taken along |
| Recording reader | Scout | needs a listen first | Signals | must have | the ears and eyes over all hours |
| Scout | Scout | gives (its own earlier work); kept for the next video of the same game | Game sheet | must have | whose kill a message means |
| Scout | Strip maker | gives | Candidates | must have | from where to where |
| Recording reader | Strip maker | gives | Recording sheet | must have | the right second when a file's pictures do not come evenly |
| Scout | Strip maker | gives | Game sheet | better with | which corner to enlarge |
| Recording reader | Strip maker | gives | Signals | better with | closer pictures where something was heard |
| Montage planner | Strip maker | orders a look | Shape | must have | only the chosen moments are worth every single picture |
| Watchers | Strip maker | gives | Moment cards | must have | around which second to look closely |
| Strip maker | Watchers | needs a look first; split among a crew | Picture strips | must have | they see single pictures only |
| Scout | Watchers | split among a crew | Candidates | must have | which ten are whose; why each was picked |
| Recording reader | Watchers | needs a listen first | Signals | must have | the loud second often is the peak |
| Scout | Watchers | gives | Game sheet | must have | all judge by the same rules: his kill, a friend's kill, private things |
| the user | Watchers | the user gives, asked without waiting | His wishes | better with | what he calls a great moment |
| Watchers | Montage planner | gives | Moment cards | must have | the stock: how many, how strong, how long, calm or fast |
| Song reader | Montage planner | needs a listen first | Song map | must have | it cannot hear; every peak needs a beat |
| the user | Montage planner | the user gives, asked without waiting | His wishes | better with | what must be in; the length; his words |
| the user | Montage planner | kept from video to video | House look | better with | clean or flashy |
| Montage planner | Montage planner | gives (its own earlier work) | Shape | must have | the places to fill |
| Strip maker | Montage planner | needs a look first | Close looks | must have | the peak to the picture, and a second pair of eyes on whether it is true |
| Recording reader | Montage planner | gives | Recording sheet | must have | slow motion only where the file has pictures enough |
| Scout | Montage planner | gives | Game sheet | must have | a zoom must not cut off the message that proves the kill |
| Montage planner | Montage planner | gives (its own earlier work) | Cut plan | must have | treatments sit on the peaks |
| Cutter | Montage planner | stops for approval | Rough cut | must have | no treatment on a piece he may throw out |
| Montage planner | Cutter | gives | Cut plan | must have | the order to the picture |
| the user | Cutter | the user gives, at the start | The recordings | must have | the cut is made from the full files, not from the light copies |
| Recording reader | Cutter | gives | Recording sheet | must have | which sound track to take |
| the user | Cutter | the user gives, at the start | The song | must have | it runs under everything |
| Song reader | Cutter | tied to a beat | Song map | must have | joins in the song fall on a bar; peaks are measured against beats |
| the user | Cutter | kept from video to video | House look | better with | how loud the game is; lettering; colour |
| Cutter | Cutter | stops for approval | Rough cut | must have | it goes on with exactly the cut he heard |
| Cutter | Cutter | tied to a beat | Timeline | must have | treatments are placed on seconds that no longer move |
| Montage planner | Cutter | gives | Look plan | must have |  |
| Montage planner | Cutter | gives | Words and title | must have | his words, letter by letter |
| Scout | Cutter | gives | Game sheet | better with | which corners to cover or keep free |
| Cutter | Checker | needs a look first | Check sheets | must have | single pictures at each peak, join and treatment |
| Cutter | Checker | gives | Timeline | must have | what code measured about beats and loudness |
| Montage planner | Checker | gives | Cut plan | must have | what each piece should show |
| Montage planner | Checker | gives | Look plan | must have | what was ordered and what was not |
| Montage planner | Checker | gives | Words and title | must have | spelling |
| Watchers | Checker | gives | Moment cards | must have | what truly happened there |
| Scout | Checker | gives | Game sheet | must have | what is private, what must stay readable |
| the user | Checker | the user gives, asked without waiting | His wishes | better with | what must never show |
| Cutter | Export | gives | Finished cut | must have |  |
| Checker | Export | waits for another agent | Cut review | must have | no file while work is sent back |
| Montage planner | Export | gives | Words and title | must have | title and the second of the small picture |
| Cutter | Export | gives | Timeline | must have | the list of pieces |
| Checker | Montage planner | sent back by a reviewer | faults, each with its shot and second | must have | at most twice, then it tells the user |

**What the cards did not agree on, and the one rule that settles it**
| Question | What the makers assumed | The rule, and where it stands |
|---|---|---|
| Whose kill is it? | five makers needed his name, how his kill looks and where the messages sit; nobody gave it | the **Game sheet**, made early by the Scout |
| How long? | "3 minutes" and "what the good moments fill" | what the good moments fill, never under 1 or over 4 minutes (Shape) |
| May the speed change? | the cut plan said "always normal", the look plan changed it later, and then every second moved and peaks left their beats | **speed belongs to the Cut plan.** After his yes no second moves any more |
| What is private? | chat, friends' names, voices: each maker drew the line elsewhere | game messages stay; chat, friends' voices and pop-ups of the PC do not (Game sheet, House look) |
| How exact is a peak? | the planner needs a tenth of a second or better; a strip gives an eighth at best | **Close looks**: every picture around the peak, only for the chosen moments |

## 5. The order
1. At once, side by side: the Recording reader measures the files and lays the overview; the Song reader maps the song.
2. The Scout reads the overview and writes the Game sheet. Then the Recording reader goes through all the hours.
   This is the long wait: 20 to 90 minutes for 10 hours, by a helper's guess.
3. The Scout names 30 to 60 candidates. The Strip maker lays their pictures. The Watchers fill in the cards, side by side.
4. The planner lays the shape and chooses. The Strip maker looks closely at the chosen peaks. The planner writes the cut plan.
5. The Cutter makes the rough cut under the song. **He watches and listens.**
6. After his yes: treatments, colour, words. The Checker holds every piece against the plans; work may go back twice. Then the
   file is written. **He watches the whole.**

He can start the search before he has a song. The song is needed only at step 4.

## 6. Gates
| What he approves | Where | What a wrong yes costs |
|---|---|---|
| **The rough cut**: the pieces under the song, no treatments, with a list of what was left out | before any treatment | treatments, check and file again: perhaps 10 to 30 minutes (a guess). The search through the hours is never repeated |
| **The final video** | at the end | nothing more is made. The only moment slow motion, shake and flash are seen moving |

The rough cut is the first moment he can judge at all: here for the first time somebody **hears** whether a peak sits on
the beat. No gate on the candidates or the shape: they are lists, and he cannot feel a montage from a list.

## 7. What the user is asked
| The question | When | What it saves | Assumed without an answer |
|---|---|---|---|
| The recordings | at the start | everything hangs on them | nothing starts |
| The song, one he may use where he posts | by step 4 | the whole cut depends on it | the search goes on; the planner waits |
| "Your name in the game?" | without waiting | somebody else's kill in his video | the name beside his own bars in most matches, marked "guessed" |
| "Any moment you remember? Which must be in?" | without waiting | a quiet great moment that no signal shows | none; strength decides |
| "Did you record a scene from outside the player?" | without waiting | a calm opening like in the first video | none; calm play is used |
| "Words for the cards? What must never show?" | without waiting | a second export | no cards; chat and friends' voices do not show or sound |

Asked once and kept in the House look: clean or flashy; how loud the game is; friends' voices yes or no; lettering.

## 8. Missing parts
| Part | What it must do | Kind | Size |
|---|---|---|---|
| **Signals from hours of play, for any game** | go through long files; find loud places, quick movement, markers, shouts; read the message corner. The app reads only Among Us recordings today | tool; a text-from-picture reader must be added for the messages | large (medium without the message reader) |
| **Pictures as a thing agents pass on** | overview, strips, close looks and check sheets, each picture with its second; given to a model and to a crew | the app's logic, and one small picture tool | medium |
| **A cut from many files under a song** | pieces from many files, to the single picture, one speed each; song with joins on a bar; low game sound; peaks measured against beats | tool | medium |
| **Song map** | beats, bars, parts, hits, safe joins | tool | small to medium |
| **Treatments** | black and white with bars, colour look, zoom on a peak, shake, flash; no second may move | tool | medium |
| **Files of many hours** | light copies with exactly the same seconds, also when a file's pictures come unevenly | tool | small to medium |
| **Kept from video to video** | House look; the Game sheet per game; the cards of moments not used yet | the app's logic | medium |
| **Rows that live alone** | one moment changes, the other cards, strips and pieces stay | the app's logic | medium |
| **A model that hears and watches** | "does this hit land on the beat, does it feel good" | outside model | not decided |

## 9. The walk
One video with three things wrong. **(a)** One file of three hours has game, his voice, a friend's voice and the game's own
music all on one sound track, and its pictures come unevenly. **(b)** He did not give his name in the game; and in one
match he is dead and the screen follows his friend, who makes the best kill of the night. **(c)** The song has a
quiet middle of 40 seconds, and he sent only fights.

| Step | What happens | Holds? |
|---|---|---|
| Recording reader, files | one mixed track; uneven pictures | the sheet says both. The light copy is made even, with a table back to the true seconds: else every later cut is off |
| Song reader | beats found; not sure whether 75 or 150 a minute | holds: marked "guessed". Both fall on the same places, so the cut works; he hears it at the first gate |
| Scout, game sheet | no name given | takes the name beside his own bars, marks it "guessed" |
| Recording reader, signals | with one mixed track, shouting and game music are loud everywhere | **bent, flaw (a).** Loudness alone says little; the messages carry the search. If the game writes none, the list must say "weak signals" and the Scout leans on the overview |
| Scout, candidates | the signals name only fights | **broke, flaw (c).** Calm play makes no signal. The drawing got the **Overview sheets**; the Scout adds five to ten calm stretches (a bridge, a view, a walk) |
| Watchers | the friend's kill: a perfect strip, five out of five | **broke, flaw (b).** A strip alone cannot show it. The **Game sheet** says how the screen looks when he only watches; the card gets the line "whose kill" |
| Planner, shape | the quiet middle needs 40 seconds; the calm stock holds 25 | holds: the Song map names safe joins, so the song is shortened there by some bars |
| Strip maker, close looks | one peak lies a third of a second beside the card | **changed the drawing:** the planner sets the peak itself, from the close look. It also throws out a second friend's kill that a Watcher had passed; a reserve moves up |
| Cutter, rough cut | the friend's voice sits in the only sound track | **cannot be mended:** a tool that splits voices from game sound is not planned. That piece runs with the song only; it is said beside the rough cut |
| He, first gate | "the third fight is boring; and where is my escape on the roof?" | the first half goes to the planner (a reserve). The second half belongs to the **Scout**: the roof was never a candidate. **A note on a cut has two owners**, see below |
| Cutter, treatments | the zoom cuts off the message of the kill | the Checker sees it on the sheet; back to the planner; the zoom gets smaller |
| Checker | cannot say whether the slow motion stutters | written down as "not judged"; he sees it at the end |

**The changes**
| Change | Made again | Kept |
|---|---|---|
| He gives another song late | song map, shape, cut plan, rough cut and all after it | the hours of search, candidates, strips, cards. The dear part is safe |
| He names a forgotten moment | one candidate, its strip, its card; its place in the plan | all others, **if a row can live alone; today the whole list is new** |
| One piece is refused at the first gate | that row (a reserve of the same length and mood), its close look, the rough cut | the other pieces and their beats |
| He adds another evening of play | light copy, signals and candidates of the new files | the Game sheet, all old cards |
| The search tool stops halfway | the file it was in | the finished files; the song map |
| He gives nothing where asked | nothing | the assumptions of section 7, named beside the rough cut |
| The Checker sends back twice | the treatments of those pieces, twice | then it stays and he is told |

If a fault the Checker finds would move a second (a wrong piece in the approved cut), the planner may not simply swap
it: the rough cut goes to him again. That should be rare, because the planner has already looked closely.

## 10. New kinds of connection, and what the logic could not say
- **Tied to a beat.** The app knows "tied to a word": the thing slides with its word. Here a thing inside the picture
  (the peak) is held to a thing in the song (the beat). If one moves, the piece slides under the other.
- **Orders a look, twice as sharp.** First a rough look at many, then a sharp look at few. The choice in between
  makes it cheap. The connection has a sharpness, and the drawing cannot show it.
- **Reserve.** A chosen list hands on second choices of the same length and mood, so that a "no" costs one row and no
  new search. A made thing with spare parts: the logic has no word for it.
- **Kept from video to video, but only the rest.** Moments looked at and not used are good for the next montage. A stock
  that fills with every evening and empties with every video. (Editors say they collect for months.)
- **A note with two owners.** "Boring" is the planner's, "you missed one" is the Scout's. The app sends a note on a made
  thing to its one maker; here that maker is even a tool.
- **The logic could not say:** that the long search may run without the song; that a crew's items are pictures cut from one
  file by seconds, not files.

## 11. The workflow as data
```json
{"resources": [{"id": "recordings", "name": "The recordings", "type": "variable", "kind": "video", "gate": false}, {"id": "wishes", "name": "His wishes", "type": "variable", "kind": "text", "gate": false}, {"id": "song", "name": "The song", "type": "variable", "kind": "sound", "gate": false}, {"id": "house_look", "name": "House look", "type": "variable", "kind": "text", "gate": false}, {"id": "rec_sheet", "name": "Recording sheet", "type": "made", "kind": "list", "gate": false}, {"id": "overview", "name": "Overview sheets", "type": "made", "kind": "list", "gate": false}, {"id": "signals", "name": "Signals", "type": "made", "kind": "list", "gate": false}, {"id": "song_map", "name": "Song map", "type": "made", "kind": "list", "gate": false}, {"id": "game_sheet", "name": "Game sheet", "type": "made", "kind": "text", "gate": false}, {"id": "candidates", "name": "Candidates", "type": "made", "kind": "list", "gate": false}, {"id": "strips", "name": "Picture strips", "type": "made", "kind": "list", "gate": false}, {"id": "close_looks", "name": "Close looks", "type": "made", "kind": "list", "gate": false}, {"id": "moment_cards", "name": "Moment cards", "type": "made", "kind": "list", "gate": false}, {"id": "shape", "name": "Shape", "type": "made", "kind": "list", "gate": false}, {"id": "cut_plan", "name": "Cut plan", "type": "made", "kind": "list", "gate": false}, {"id": "look_plan", "name": "Look plan", "type": "made", "kind": "list", "gate": false}, {"id": "word_list", "name": "Words and title", "type": "made", "kind": "text", "gate": false}, {"id": "rough", "name": "Rough cut", "type": "made", "kind": "video", "gate": true}, {"id": "timeline", "name": "Timeline", "type": "made", "kind": "log", "gate": false}, {"id": "finished", "name": "Finished cut", "type": "made", "kind": "video", "gate": false}, {"id": "check_sheets", "name": "Check sheets", "type": "made", "kind": "list", "gate": false}, {"id": "review", "name": "Cut review", "type": "made", "kind": "list", "gate": false}, {"id": "final", "name": "Final video", "type": "made", "kind": "video", "gate": true}], "agents": [{"id": "reader", "name": "Recording reader", "kind": "tool", "reads": ["recordings", "wishes"], "steps": [{"works": ["measure every file and make a light copy", "lay one picture every half minute on sheets"], "gives": ["rec_sheet", "overview"], "after": null, "reads": ["recordings"]}, {"works": ["go through all hours for loud places, messages, markers, shouts and quick movement"], "gives": ["signals"], "after": null, "reads": ["rec_sheet", "game_sheet", "wishes"]}]}, {"id": "songer", "name": "Song reader", "kind": "tool", "reads": ["song"], "steps": [{"works": ["find beats, bars, parts, hits and safe joins"], "gives": ["song_map"], "after": null}]}, {"id": "scout", "name": "Scout", "kind": "one", "model": "opus", "reads": ["rec_sheet", "overview", "wishes"], "steps": [{"works": ["learn how this game shows what happens"], "gives": ["game_sheet"], "after": null}, {"works": ["join the signals into possible moments", "add calm pieces from the overview"], "gives": ["candidates"], "after": null, "reads": ["signals", "rec_sheet", "overview", "game_sheet", "wishes"]}]}, {"id": "striper", "name": "Strip maker", "kind": "tool", "reads": ["candidates", "rec_sheet", "game_sheet", "signals"], "steps": [{"works": ["lay the pictures of every candidate on a strip"], "gives": ["strips"], "after": null}, {"works": ["take every picture around the peaks of the chosen moments"], "gives": ["close_looks"], "after": null, "reads": ["shape", "moment_cards", "rec_sheet"]}]}, {"id": "watchers", "name": "Watchers", "kind": "crew", "model": "sonnet", "reads": ["strips", "candidates", "signals", "game_sheet", "wishes"], "steps": [{"works": ["look at one candidate and fill in its card"], "gives": ["moment_cards"], "after": null}], "crew": {"rule": "one subagent for every ten candidates, each candidate in exactly one", "size": "3 to 6", "jobs": []}}, {"id": "planner", "name": "Montage planner", "kind": "one", "model": "opus", "reads": ["moment_cards", "song_map", "wishes", "house_look"], "steps": [{"works": ["lay the video's parts on the song", "choose the moments and the reserves"], "gives": ["shape"], "after": null}, {"works": ["see for itself that each chosen peak is true", "set every piece to the picture and its peak on a beat"], "gives": ["cut_plan"], "after": null, "reads": ["shape", "close_looks", "moment_cards", "song_map", "rec_sheet", "game_sheet"]}, {"works": ["choose the few treatments", "place his words, name the video"], "gives": ["look_plan", "word_list"], "after": "rough", "reads": ["cut_plan", "close_looks", "song_map", "game_sheet", "house_look", "wishes"]}]}, {"id": "cutter", "name": "Cutter", "kind": "tool", "reads": ["cut_plan", "recordings", "rec_sheet", "song", "song_map", "house_look"], "steps": [{"works": ["lay the pieces under the song", "mix song and game sound", "measure every peak against its beat"], "gives": ["rough", "timeline"], "after": null}, {"works": ["put treatments, colour and word cards on", "take the check pictures"], "gives": ["finished", "check_sheets"], "after": "rough", "reads": ["rough", "timeline", "look_plan", "word_list", "game_sheet", "house_look"]}]}, {"id": "checker", "name": "Checker", "kind": "one", "model": "opus", "reads": ["check_sheets", "timeline", "cut_plan", "look_plan", "word_list", "moment_cards", "game_sheet", "wishes"], "steps": [{"works": ["hold every piece of the finished cut against its row in the plans"], "gives": ["review"], "after": null}], "finds": "send_back", "back": ["planner"]}, {"id": "export", "name": "Export", "kind": "tool", "reads": ["finished", "review", "word_list", "timeline"], "steps": [{"works": ["write the file, the small picture and the list of pieces"], "gives": ["final"], "after": null}]}]}
```

## 12. A first real run on this PC
The conditions: Claude models only (Opus 5.6, Sonnet 5.6); Windows, ffmpeg, a speech-to-text tool; no voice service; nobody
makes sound; **no recording of play on this PC, and no song.** So today nothing can run. It starts when he gives both.

**What he must give**
| Thing | For the first run | Why |
|---|---|---|
| Recordings | 1 to 2 hours of one game, as files on the disk of this PC (not only in the cloud) | enough for 10 to 15 good moments of a 1 to 2 minute video; the search stays short |
| One song | a file, one he may use | nobody here makes music. For a private test any song he owns will do; for posting he must have the right to it |
| His name in the game | one line | see flaw (b) |
| Two moments he remembers, with the rough time | one line each | the test: does the search find them by itself? |

Best for the test: a game that writes a message for every kill, recorded with voices on their own sound track or none.

**Which agents can work as they are**
| Agent | Today |
|---|---|
| Scout | half: text yes; the overview must come to it as pictures. How the app hands sheets to a model is not checked |
| Watchers | half: the app has crews, but their items are given files; here each needs its strips |
| Montage planner | yes for shape, cut plan and words. Its text of instructions must be written. The close looks are pictures again |
| Checker | half: a reviewer that sends back exists; its sheets do not |
| Export | yes for the file; not for the list of pieces and the small picture |
| Recording reader, Song reader, Strip maker, Cutter | no: code to write |

**What must be written first, in this order**
| Code | What for the first run | Size |
|---|---|---|
| 1. Strip maker | pictures at given seconds on a sheet, each with its second. It serves the overview, strips, close looks and check sheets at once | small |
| 2. Pictures handed to a model and a crew | the sheets of step 1 as something agents can read | medium |
| 3. Recording reader, small | file facts, even light copies, loud places, quick movement; shouts by speech-to-text. **No reading of messages yet**: the Watchers see them on the strips | medium |
| 4. Song reader | beats, parts by loudness, hits. The usual ready-made beat finder is not on this PC; numpy and scipy are, so a simple one can be written, or the ready one installed | small to medium |
| 5. Cutter, first half | pieces from the files under the song, low game sound, peak against beat measured | medium |
| 6. Cutter, second half | only three treatments: black and white with bars, a zoom on a peak, black cards with words | small to medium |

**Left out of the first run:** reading messages by code, slow motion, shake, flash, colour looks, keeping anything for the next
video, several games at once.

**The finished test video.** One to two minutes, wide, 10 to 15 pieces of one game under his song: a calm opening, one
black and white part, the strongest moment on the strongest hit.

**It is good if:** both moments he remembers were found without his help; no piece shows another player's kill; he
says yes to the rough cut after at most one round; the peaks feel on the beat **to his ear**. Swap the song once, and
see that no hour of recording is read again.

**What this run cannot test:** many games, 20 hours of files, friends' voices, film scenes from outside the player.

**The largest risk** is the search. Without the game's messages it finds what is loud, not what is good. So try 1 and 3
alone first, on one hour, and count how many of his own favourite moments are among the candidates. If fewer than about
eight of ten, the message reader comes before everything else.

**Before it is built** somebody should watch the two videos with sound. That cuts fall on beats in this kind was read, not
heard.
