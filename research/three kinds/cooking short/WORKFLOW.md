# A short recipe video: the workflow (23 December 2026)

Made with the skill `workflow-builder`, on paper: nothing was cooked, filmed or cut, and no agent of the app ran.
Two finished videos were taken apart in `BREAKDOWN.md` beside this file. Three helpers (Sonnet 5.6) answered as the
makers of the components (`work\cards A.md`, `B`, `C`); they did not see each other's answers. No thinking component
was added afterwards, so there was no second round of cards. The tables of sections 2, 3, 4 and 11 are made by
`work\flow.py` from one list, which also checks that every thing has a maker and a reader and that nothing waits for
itself.

**What is special here.** In the middle of the workflow stands a piece of work that no agent can do: **he cooks and
films**. It happens once. An egg falls into the bowl one time. So the workflow has two halves with his kitchen
between them, and most of its thinking goes into two moments: just before the cooking, and just after it.

## 1. The finished video
About 40 seconds, upright, 15 to 20 pieces of 1 to 4 seconds. First the finished dish, close: a fork cuts in, the
inside is seen, the name of the dish stands on it. Then the making in cooking order, one action per piece and only its
telling part. While things go into one bowl the view stays; when the work changes, the view changes. The name of each
ingredient comes in big letters when it goes in, with or without the amount. Waiting is jumped or told by a card
("CHILL 4 HOURS"). At the end the dish again, and "recipe in the description" or a question. Under it the kitchen's own
sounds, perhaps music or a voice (a guess: nobody could hear the two videos). One of the two also has small running
words at the bottom. The dish is filmed last and shown first.

## 2. Components
| Component | What it is | Made by | Today |
|---|---|---|---|
| The recipe | his recipe, rough or exact; and whether he has cooked it before | the user gives it | exists |
| His kitchen | what holds the phone, the light, the table, alone or with help, one test picture of the spot; given once and kept | the user gives it | missing: nothing is kept from video to video |
| House look | lettering, colours, amounts on the picture yes or no, language, face yes or no, picture shape, the free zones of the screen, reading speed; given once and kept | the user gives it | missing: nothing is kept from video to video |
| Filmed files | what his phone recorded, untouched; a list that grows: files may come in several goes | the user gives it | partly: a given video exists; a list that grows is missing |
| What he changed | one line after the cooking: what he did differently from the page; may be empty | the user gives it | exists: a given text |
| Music or his voice | a sound file he may use, or his own spoken lines; may be empty, then only the kitchen is heard | the user gives it | exists: a given file |
| Recipe sheet | the recipe made exact: numbered ingredients with amount and screen name, numbered steps, waits, what must be ready before; every guess marked | Director | not checked |
| Shot plan | the promise, the parts with their seconds, and every shot: step, the moment to catch, view, how important, can it be filmed again and until when, and what stands in for it if it fails | Director | exists as a whole list; a row cannot live alone |
| Kitchen page (gate) | one page to read with wet hands: the recipe with its guesses marked, the few places of the phone, when to press record, the shots that come only once, what to send at once and what not to eat yet | Director | partly: the text exists; a printed page is missing |
| File table | per file: length, when filmed, which way up, where it is dark, blurred or shaking, where somebody speaks and what he says | File check-in | missing |
| File pictures | pictures out of every file, one a second, on sheets with file and second | File check-in | missing: pictures are not a kind of resource |
| Footage log | what is really seen, to half a second: the action, the thing going in, its best moment, where food and hands are, how good; sure, unsure or not seen | Watchers | missing |
| Shot check (gate) | every planned shot with its picture: there, weak, missing or wrong, and what happens to it; what to film again and by when; questions with a picture; the plan as it now stands | Director | partly: the list exists; pictures beside it are missing |
| Words | every text tied to a step, an ingredient or a part, never to a second: names, waiting cards, small running lines, title, description with the whole recipe; with the shortest time to read it | Director | not checked |
| Recipe findings | each place where the words do not tell the recipe that was really cooked, and whose fault it is | Recipe checker | exists: a reviewer that sends back |
| Chosen pieces | in order: file, from, to, speed, crop, the moment the thing goes in, the free place for text, own sound yes or no, one spare piece | Editor | not checked |
| Draft video | the pieces cut together with texts and sound | Assembler | exists: export |
| Check pictures | the draft as pictures: each piece at its start, its moment and its end, as small as on a phone; with the second | Assembler | partly: a look at any moment exists; the sheet is missing |
| Measured faults | what code can say: steps out of order, a name that is not on the recipe sheet, text too short to read or outside its place, dark, black or shaking stretches, sound jumps, length | Assembler | partly: a check that nothing lies over another thing exists |
| Picture findings | per piece: what is understood at one look, is it appetising, is text in the way; the picture that shows the fault and whose it is; and what could not be judged | Hungry viewer | exists: a reviewer that sends back |
| Final video (gate) | the draft that passed; beside it title and description, and the list of what nobody could check | Assembler | exists: export |

## 3. Agents
Seven boxes: four single models and one crew think, two are tools.

| Agent | Kind | Its works in order: reads -> gives |
|---|---|---|
| Director | one model, Opus 5.6 | 1. make the recipe exact, mark every guess: The recipe -> Recipe sheet<br>2. choose what is shown; plan every shot and its stand-in; write the page for the kitchen: Recipe sheet, His kitchen, House look -> Shot plan, Kitchen page<br>3. hold the plan against what was filmed; decide what stands in for a lost shot, and what to film again: Shot plan, Recipe sheet, Footage log, File pictures, What he changed -> Shot check<br>4. write all words for what is really there: Shot check, Recipe sheet, Footage log, What he changed, House look (after the yes to Shot check) -> Words |
| File check-in | tool (code) | 1. measure every file, turn it the right way up, write down speech; take the pictures: Filmed files (after the yes to Kitchen page) -> File table, File pictures |
| Watchers | crew of 1 to 6, Sonnet 5.6: one subagent for every five minutes of film, short files put together; all share the names of the recipe, none sees the shot plan | 1. write down what is really seen; ask for closer pictures around a short moment: File pictures, File table, Recipe sheet -> Footage log |
| Recipe checker | one model, Sonnet 5.6, a reviewer that sends back | 1. try to cook it from the words alone, then compare: Words, Recipe sheet, Shot check, What he changed, Footage log -> Recipe findings |
| Editor | one model, Opus 5.6 | 1. choose the best seconds for every part; mark the moment and the free place for its text: Shot check, Footage log, File table, File pictures, Words (after the yes to Shot check) -> Chosen pieces |
| Assembler | tool (code) | 1. cut the pieces together; lay every text on its moment; join the sound; take pictures and measure: Chosen pieces, Words, Filmed files, Music or his voice, House look, Recipe sheet, Recipe findings -> Draft video, Check pictures, Measured faults<br>2. hand out the draft that passed, with title and description: Draft video, Picture findings, Words -> Final video |
| Hungry viewer | one model, Opus 5.6, a reviewer that sends back | 1. say what each piece shows, before reading what it should show; judge appetite, clearness and text: Check pictures, Measured faults, Shot check, House look -> Picture findings |

**Why these and not more.**
- **Director** is one agent for recipe, shots, kitchen page, shot check and words. It is one line of thought: what the
  video promises, and how to keep that promise when a shot is lost. He also has one place for a note. The dearer way
  not taken: a planner, a repairer and a writer; each would have to learn the recipe and the lost shots again.
- **Watchers** are apart because they must NOT know the plan. Who knows that an egg should come sees an egg. They are a
  crew because looking at pictures is simple, long, and can be split. The dearer way: Opus looks at an hour of film.
- **Editor** chooses with its eyes. It also marks, for each piece, the moment the thing goes in and the free place for
  the text. The smallest thing handed over: with these two marks, laying the text needs no thinking.
- So there is **no agent for text on the picture**. The Assembler, a tool, lays each name on its marked moment. When
  the cut changes, the names move along by themselves. The dearer way: a text agent that waits for every new cut.
- **Recipe checker** and **Hungry viewer** are two reviewers, because they need different knowledge. One reads: can the
  dish be cooked from these words? One looks: is it clear and does it make hungry? The first runs before the cutting,
  beside the Editor, so a wrong amount never reaches the picture.
- **File check-in** and **Assembler** are tools: measuring, cutting, laying and joining need no thinking.

## 4. Connections
| From | To | Kind | What passes | | Why |
|---|---|---|---|---|---|
| the user | Director | the user gives, at the start | The recipe | must have | everything hangs on it; the only thing he must write |
| Director | Director | gives (its own earlier work) | Recipe sheet | must have | shots, words and checks all use its numbers |
| the user | Director | kept from video to video | His kitchen | must have | a view his phone cannot take is a shot lost |
| the user | Director | kept from video to video | House look | must have | amounts, face, language and shape decide what is filmed |
| Director | Director | gives (its own earlier work) | Shot plan | must have | what was wanted, and the stand-in chosen before the cooking |
| Watchers | Director | needs a look first | Footage log | must have | what is there, told by somebody who does not know what was planned |
| File check-in | Director | needs a look first | File pictures | must have | weak or good enough is decided on the picture; the questions to him carry one |
| the user | Director | the user gives, asked without waiting | What he changed | better with | three eggs or two: no picture tells it for sure |
| Director | Director | stops for approval | Shot check | must have | words are written for the video that can be made, not for the one that was planned |
| the user | File check-in | the user makes it in the real world, to order | Filmed files | must have | cooked and filmed by him after the kitchen page; it may come in several goes |
| Director | File check-in | stops for approval | Kitchen page | must have | his yes is the start of the cooking |
| File check-in | Watchers | split among a crew | File pictures | must have | it cannot watch a film; it orders closer pictures where something short happens |
| File check-in | Watchers | gives | File table | must have | which stretches are dark or shaking, and what he said while filming |
| Director | Watchers | gives | Recipe sheet | must have | the names of the things and of the steps, no more |
| Director | Recipe checker | gives | Words | must have | the description must be enough to cook from |
| Director | Recipe checker | gives | Recipe sheet | must have | the truth before the cooking |
| Director | Recipe checker | gives | Shot check | must have | his answers to the questions; which steps are left out on purpose |
| the user | Recipe checker | the user gives, asked without waiting | What he changed | better with | the truth after the cooking |
| Watchers | Recipe checker | gives | Footage log | must have | an ingredient that was filmed but is in no text |
| Director | Editor | stops for approval | Shot check | must have | the order of the parts, and which stand-in was chosen |
| Watchers | Editor | gives | Footage log | must have | where to look; the best moments |
| File check-in | Editor | gives | File table | must have | which stretches shake: a single picture does not show it |
| File check-in | Editor | needs a look first | File pictures | must have | it chooses with its eyes; closer pictures on order |
| Director | Editor | gives | Words | must have | a piece must stand as long as its text needs to be read |
| Editor | Assembler | gives | Chosen pieces | must have |  |
| Director | Assembler | tied to a word or event | Words | must have | a name appears when the thing goes in and moves with its piece |
| the user | Assembler | the user makes it in the real world, to order | Filmed files | must have | the originals, picture and sound |
| the user | Assembler | the user gives, asked without waiting | Music or his voice | better with | laid under the kitchen's sounds; empty is fine |
| the user | Assembler | kept from video to video | House look | must have | one look over all videos |
| Director | Assembler | gives | Recipe sheet | must have | code holds the order of the steps and the names against it |
| Recipe checker | Assembler | waits for another agent | Recipe findings | must have | nothing is cut with words that are sent back |
| Assembler | Assembler | gives (its own earlier work) | Draft video | must have |  |
| Hungry viewer | Assembler | waits for another agent | Picture findings | must have | nothing goes out while work is sent back |
| Assembler | Hungry viewer | needs a look first | Check pictures | must have | it cannot watch; it sees each piece at start, moment and end |
| Assembler | Hungry viewer | gives | Measured faults | must have | it sends the faults code found to their maker |
| Director | Hungry viewer | gives | Shot check | must have | what each piece should make clear; which weak shots he has already accepted |
| the user | Hungry viewer | kept from video to video | House look | better with | the zones of the screen |
| Recipe checker | Director | sent back by a reviewer | faults, each with its second and proof | must have | at most twice, then it tells the user |
| Hungry viewer | Editor | sent back by a reviewer | faults, each with its second and proof | must have | another piece, crop or place for the text; at most twice, then it tells the user |
| Hungry viewer | Director | sent back by a reviewer | faults, each with its second and proof | must have | words too long or not true to the picture; at most twice, then it tells the user |
| Editor | Director | asks back | the part that cannot be filled | must have | no piece is good enough or long enough: another stand-in or shorter words; once per part |
| Director | the user | orders work in the real world | Shot check: what to film again | must have | the shots to film again, each with the hour until which it is still possible; a shot he does not send is done without |

The gates also hold back what comes after them: the check-in begins after the yes to the Kitchen page, the words and
the choice of pieces after the yes to the Shot check.

## 5. The order
1. The Director makes the recipe exact, plans the shots, writes the Kitchen page. **He reads it and says yes.**
2. **He cooks and films.** Hours, or a day. The app waits and spends nothing.
3. He sends files, best in several goes. Each file is measured and looked at when it comes, several side by side.
   The first pictures of the finished dish go first.
4. The Director holds the plan against what is there. **He looks at the Shot check**, while the dish still stands.
   He films again what he wants to, or says "go on".
5. The Director writes the words. Then side by side: the Recipe checker reads them, the Editor chooses the pieces.
6. The Assembler cuts, lays text and sound, takes check pictures. The Hungry viewer looks. Work may go back twice.
7. **He watches and listens to the whole.**

### Every shot gets its class before the cooking
This is the heart of the shot plan. It is decided when it costs nothing.

| Class | Which shots | How it is protected | When it is lost anyway |
|---|---|---|---|
| **Only once** | cracking, pouring in, mixing, pressing, the raw state | phone fixed, wide and steady, recording starts well before the action; closer is made later by cropping | another moment of the same step; else its name on a waiting card or on the neighbour piece; else left out of the picture and kept in the description |
| **Until it is eaten** | the finished dish, the cut, the bite, the inside | sent first; one portion stays whole until his yes to the Shot check | a second portion; else the best shot of the making opens the video |
| **During a wait** | the tin in the oven or fridge, the dish coming out | written at its hour on the page | a waiting card |
| **Any day** | packets, single ingredients, the empty table, the same thing poured into a clean bowl | nothing needed | filmed again tomorrow |

### What happens to a shot that is not as ordered
| What the Watchers found | What the Director does | What he is asked |
|---|---|---|
| **There** | uses it | nothing |
| **Weak** (dark, his hand in front, shaking) | another moment in the same recording, a crop, a brighter picture, one good still with a slow zoom | nothing, unless it is the opening |
| **Missing**, can still be filmed | puts it on the list "film again", most urgent first, at most three | "film it, or go on without?" No answer: without |
| **Missing**, cannot be filmed again | takes the stand-in from the shot plan | he sees it in the Shot check |
| **Wrong** (another action, another ingredient) | asks what it is, with the picture; what he really cooked is the truth | "Is this sugar or salt?" |
| **Something good that nobody ordered** | may use it | nothing |
| **No finished dish at all** | says plainly: the opening is gone; offers the best shot of the making | he decides: cook again, or open that way |

The video bends to what was filmed. He is never asked to cook the whole dish again just to fix one shot.

## 6. Gates
| What he approves | Where | What a wrong yes costs |
|---|---|---|
| **The Kitchen page**: one page, the recipe with its guesses marked and the shots in cooking order | before he buys and cooks | the dearest mistake here: food, an afternoon, and shots that cannot be had again |
| **The Shot check**: every planned shot with its picture, what stands in for the lost ones, what to film again | after the files, while the dish still stands | the dish is eaten and the kitchen is clean: the opening is lost for good |
| **The final video** | at the end | little: another cut costs minutes. It is the only moment when movement, sound and taste are judged at all |

Not a gate: the shot plan itself (a long table; the page is the part he can judge) and the words (they are read in the
draft, on the picture, and changing one is cheap).

## 7. What the user is asked
| The question | When | What it saves | Assumed without an answer |
|---|---|---|---|
| "Your recipe, and have you cooked it before?" | at the start | everything hangs on it | nothing starts; "not cooked before" |
| "What holds your phone, where is the light, is somebody helping?" and one test picture | once, then kept | views he cannot film; a dark cooking | one phone, leaning on something, alone, by the window |
| "Amounts on the picture? A face? Which language?" | once, then kept | a second lettering; a shot of a person nobody wants | no amounts (they are in the description), no face, the recipe's language |
| "Did you do anything differently?" | with the files, without waiting | a false recipe under a true picture | he followed the page |
| "What is this white powder?", with the picture | in the middle, in the Shot check | a wrong name on the picture | the order of the recipe, marked unsure |
| "Film these again, or go on without?" | in the middle, in the Shot check | the opening | go on without |
| "Music you may use, or your own voice?" | without waiting | a second mix | only the kitchen's sounds |

**Rules made because the helpers assumed different things.**
- One helper wanted one long recording per step, another a button press per shot. Rule: **one recording per stage of the
  cooking**, started before, stopped after. Fewer wet-hand presses, and nothing is cut off.
- One wanted him to say the shot number aloud, another throws all speech away. Both hold: speech is written down to find
  the shots, and is **never heard** in the video unless he gives it as his voice.
- One thought the dish is gone at once, another that it waits. Rule: one portion stays whole until his yes.
- **The picture leads, the words follow**, also when he gives a voice: a sentence can be said again, a pour cannot.
  (My decision. In the real video nobody knows which led.)

## 8. Missing parts
| Part | What it must do | Kind | Size |
|---|---|---|---|
| **Assembler for his own footage** | many files into one cut by a list (from, to, speed, crop, right way up); names on their moment and in their free place; cards; the kitchen's sound with soft joins, speech muted; a second round changes only what changed | tool; the app lays, cuts, crops, writes and exports already, but not driven by a list from many phone files (partly a guess) | large |
| **A list that grows and rows that live alone** | files come in several goes; one new file or one new shot is worked through alone, all else stays | the app's logic | large |
| **Check-in and closer pictures** | measure any phone file, note dark, blurred, shaking and speech; pictures once a second, and ten a second around a moment on order | tool | medium |
| **Pictures as a thing he approves** | the Shot check: a table with pictures, readable on his phone, with a yes, "film again" and an answer beside each row | the app's logic | medium |
| **From his phone to the PC and back** | original files in, page and Shot check out, without going to the PC with wet hands. A shared folder may be enough | tool | small to medium |
| **Kept from video to video** | his kitchen and the house look | the app's logic | small |
| **Check pictures and measures** | the sheet of the draft; steps out of order, a name not on the sheet, text too short, dark or black, loudness jumps | tool | small |
| **The printed kitchen page** | one page, large letters | tool | small |
| **Somebody who watches and hears the film** | shake, rhythm, an ugly noise | outside model | not decided |

## 9. The walk
One cheesecake with three things wrong: **(a)** the recipe says "some flour", and while cooking he takes three eggs
instead of two; **(b)** the phone stopped by itself, so the butter pour is missing, and the egg is hidden by his hand;
**(c)** the finished dish was filmed in the evening, dark and sideways, and the family is waiting to eat.

"First drawing" is how the cards fitted before they were changed. Most of these breaks already showed while the cards were
laid side by side; the walk shows where each one would have hurt.

| Step | What happens | Holds? |
|---|---|---|
| Director, recipe | "some flour" gets a usual amount, marked "guessed" | yes; he sees the mark on the page |
| Director, shots | butter pour and eggs are "only once", each with its stand-in | yes |
| Kitchen page | he says yes and cooks | yes |
| Files, first drawing | all files at the end, the answer after the meal | **broke, flaw (c).** Changed: files come in several goes, the dish first; **one portion stays whole until the Shot check** |
| Check-in | turns the dish the right way up, marks it dark; sees that one recording ends early | yes |
| Watchers, first drawing | they knew the shot plan and might report the egg behind the hand as "egg goes in" | **broke, flaw (b).** Changed: they get only the names of the recipe, not the plan. They write "hand over bowl, not seen" |
| Watchers | count three egg shells beside the bowl, marked unsure | yes |
| Director, shot check | butter pour: missing, cannot come again; the wet crumbs being mixed stand in. Egg: the next second, with the yolk in the bowl. Dish: weak, film again by the lamp now | yes |
| He | films the kept portion again, answers "yes, three eggs" | **broke, flaw (a): nobody had a thing for what was REALLY cooked.** Changed: "What he changed" was added, and his answers stay in the Shot check; words and Recipe checker read both |
| Words and pieces, first drawing | the words wanted the length of the pieces, the pieces the length of the words | **a circle.** Changed: words first, tied to steps, each with its shortest reading time; pieces are chosen to hold them; if one cannot, the Editor asks back |
| Recipe checker | the description still says two eggs: back to the Director | yes, before anything is cut |
| Editor, Assembler | the crumbs piece carries the name "MELTED BUTTER"; names sit on their moments | yes |
| Hungry viewer | names the crumbs piece "crumbs, not butter": the name lies on the wrong picture; back to the Director | yes: the name goes onto a small card, or stays only in the description |
| Final | he hears a loud mixer. No agent could | his note goes to the Editor, which switches the own sound of that piece off |

**The changes**
| Change | Made again | Kept |
|---|---|---|
| He changes the recipe before cooking | sheet, that step's shots, the page; a new yes | his kitchen, the look, the other shots |
| He changes the recipe after cooking | the words touched, the Recipe check, the texts in the video | all footage work, the pieces |
| One more file comes | its measures, its log rows, the open shots | the rest, **if rows can live alone; today the whole list is new** |
| One piece is refused | that piece (the spare first), the cut | words, all other pieces |
| He has filmed already, without a page | recipe and files come together; the page is only passed, the shot plan becomes a wish list | everything else works; more shots will be missing |
| He answers nothing at the Shot check | nothing: the work waits there, it is a gate | after his yes the assumptions of section 7 hold |
| The model service is down for an hour | nothing; the check-in still measures | his recordings; the danger is only the dish: the page tells him to keep one portion |
| A reviewer sends back twice | those words or pieces, twice | then it stays and he is told |

**Still weak.** The Shot check must come fast. My guess is 10 to 20 minutes after the last file; nothing was measured.
If it takes longer, the page must say: film the dish three ways before anybody eats.

## 10. New kinds of connection, and what the logic could not say
- **The user makes it in the real world, to order.** The Filmed files are neither "given" nor "made". They are ordered
  by an agent's page, made by him, late, and never quite as ordered. The drawing shows them as a thing he gives. It
  cannot show that they answer the Kitchen page; only the gate on the page holds the order in time.
- **Orders work in the real world, with an end hour.** "Film the cut again, before it is eaten." No other link has a
  moment after which it is worthless.
- **A stand-in chosen beforehand.** A link that says what takes the place of a thing that does not come. Here every
  only-once shot has one.
- **Must not read.** The Watchers may not see the shot plan. The app can leave a link out, but cannot say that it was
  left out on purpose, so somebody may "repair" it.
- **A list that grows.** Files arrive one by one and are worked on as they come. The logic knows a thing only as there
  or not there.
- **The logic could not say:** that a waiting answer is urgent; that one step waits for hours or a day; that one shot is
  followed as a row through plan, log, check, piece and text.

## 11. The workflow as data
```json
{"resources": [{"id": "recipe", "name": "The recipe", "type": "variable", "kind": "text", "gate": false}, {"id": "kitchen", "name": "His kitchen", "type": "variable", "kind": "text", "gate": false}, {"id": "house_look", "name": "House look", "type": "variable", "kind": "text", "gate": false}, {"id": "files", "name": "Filmed files", "type": "variable", "kind": "video", "gate": false}, {"id": "changes", "name": "What he changed", "type": "variable", "kind": "text", "gate": false}, {"id": "tune", "name": "Music or his voice", "type": "variable", "kind": "sound", "gate": false}, {"id": "recipe_sheet", "name": "Recipe sheet", "type": "made", "kind": "text", "gate": false}, {"id": "shot_plan", "name": "Shot plan", "type": "made", "kind": "list", "gate": false}, {"id": "kitchen_page", "name": "Kitchen page", "type": "made", "kind": "text", "gate": true}, {"id": "file_table", "name": "File table", "type": "made", "kind": "list", "gate": false}, {"id": "file_pictures", "name": "File pictures", "type": "made", "kind": "list", "gate": false}, {"id": "footage_log", "name": "Footage log", "type": "made", "kind": "list", "gate": false}, {"id": "shot_check", "name": "Shot check", "type": "made", "kind": "list", "gate": true}, {"id": "words", "name": "Words", "type": "made", "kind": "list", "gate": false}, {"id": "recipe_review", "name": "Recipe findings", "type": "made", "kind": "list", "gate": false}, {"id": "pieces", "name": "Chosen pieces", "type": "made", "kind": "list", "gate": false}, {"id": "draft", "name": "Draft video", "type": "made", "kind": "video", "gate": false}, {"id": "check_pictures", "name": "Check pictures", "type": "made", "kind": "list", "gate": false}, {"id": "measures", "name": "Measured faults", "type": "made", "kind": "list", "gate": false}, {"id": "picture_review", "name": "Picture findings", "type": "made", "kind": "list", "gate": false}, {"id": "final", "name": "Final video", "type": "made", "kind": "video", "gate": true}], "agents": [{"id": "director", "name": "Director", "kind": "one", "model": "opus", "reads": ["recipe", "kitchen", "house_look"], "steps": [{"works": ["make the recipe exact, mark every guess"], "gives": ["recipe_sheet"], "after": null, "reads": ["recipe"]}, {"works": ["choose what is shown", "plan every shot and its stand-in", "write the page for the kitchen"], "gives": ["shot_plan", "kitchen_page"], "after": null, "reads": ["recipe_sheet", "kitchen", "house_look"]}, {"works": ["hold the plan against what was filmed", "decide what stands in for a lost shot, and what to film again"], "gives": ["shot_check"], "after": null, "reads": ["shot_plan", "recipe_sheet", "footage_log", "file_pictures", "changes"]}, {"works": ["write all words for what is really there"], "gives": ["words"], "after": "shot_check", "reads": ["shot_check", "recipe_sheet", "footage_log", "changes", "house_look"]}]}, {"id": "checkin", "name": "File check-in", "kind": "tool", "reads": ["files"], "steps": [{"works": ["measure every file, turn it the right way up, write down speech", "take the pictures"], "gives": ["file_table", "file_pictures"], "after": "kitchen_page"}]}, {"id": "watchers", "name": "Watchers", "kind": "crew", "model": "sonnet", "reads": ["file_pictures", "file_table", "recipe_sheet"], "steps": [{"works": ["write down what is really seen", "ask for closer pictures around a short moment"], "gives": ["footage_log"], "after": null}], "crew": {"rule": "one subagent for every five minutes of film, short files put together; all share the names of the recipe, none sees the shot plan", "size": "1 to 6", "jobs": []}}, {"id": "taster", "name": "Recipe checker", "kind": "one", "model": "sonnet", "reads": ["words", "recipe_sheet", "shot_check", "changes", "footage_log"], "steps": [{"works": ["try to cook it from the words alone, then compare"], "gives": ["recipe_review"], "after": null}], "finds": "send_back", "back": ["director"]}, {"id": "editor", "name": "Editor", "kind": "one", "model": "opus", "reads": ["shot_check", "footage_log", "file_table", "file_pictures", "words"], "steps": [{"works": ["choose the best seconds for every part", "mark the moment and the free place for its text"], "gives": ["pieces"], "after": "shot_check"}]}, {"id": "assembler", "name": "Assembler", "kind": "tool", "reads": ["pieces", "words", "files", "tune", "house_look", "recipe_sheet", "recipe_review"], "steps": [{"works": ["cut the pieces together", "lay every text on its moment", "join the sound", "take pictures and measure"], "gives": ["draft", "check_pictures", "measures"], "after": null}, {"works": ["hand out the draft that passed, with title and description"], "gives": ["final"], "after": null, "reads": ["draft", "picture_review", "words"]}]}, {"id": "viewer", "name": "Hungry viewer", "kind": "one", "model": "opus", "reads": ["check_pictures", "measures", "shot_check", "house_look"], "steps": [{"works": ["say what each piece shows, before reading what it should show", "judge appetite, clearness and text"], "gives": ["picture_review"], "after": null}], "finds": "send_back", "back": ["editor", "director"]}]}
```

## 12. A first real run on this PC
Claude models only (Opus 5.6, Sonnet 5.6), Windows with ffmpeg and speech-to-text, no voice service, nobody makes
sound. **There is no filmed cooking on this PC, so nothing past the Kitchen page can be tried before he has filmed.**

**The dish for the test:** not a cheesecake. Something that is ready in half an hour, with 5 to 7 ingredients, few
waits and a good moment at the end, for example an omelette with cheese that pulls, or a grilled sandwich. He
can cook it again the same day if the whole thing fails. The dish is his choice.

**Which agents can work as they are** (a skill text each, no new code)
| Agent | Can work | Needs first |
|---|---|---|
| Director, works 1 and 2 | **tonight, from a recipe alone** | nothing |
| Director, works 3 and 4 | yes | footage, its pictures and log |
| Watchers | yes, they look at single pictures | the file pictures |
| Recipe checker | yes, text only | the words |
| Editor | yes | file pictures, and closer pictures on order |
| Hungry viewer | yes | the check pictures of the draft |
| File check-in, Assembler | **no** | they are code and must be written |

**What must be written first.** Sizes are my guesses, for this one test, outside the app.
| Code | For the test it is enough that it can | Size |
|---|---|---|
| 1. Check-in | length, right way up, brightness, sharpness, speech; sheets with file and second; closer pictures around a second | small to medium, about 150 lines |
| 2. Cutter | the list of pieces into one upright film: from, to, speed, crop, brighter | medium, about 150 lines |
| 3. Text and cards | names, title, waiting cards at their moment and place, drawn with Pillow and laid by ffmpeg | medium, about 150 lines |
| 4. Sound | kitchen sound of the chosen pieces, even loudness, soft joins, speech muted | small, about 80 lines |
| 5. Check pictures and measures | three pictures a piece on a sheet; order of steps, names, reading time, length | small, about 100 lines |
| 6. Page and Shot check as something he can read on his phone | one picture or one PDF each | small, about 60 lines |

How much shaking there is can only be roughly measured from the pictures; the tool usually used for that (OpenCV) is
not installed here. For the test: he watches for it himself.

**What he must film and give**
1. A recipe, typed or a photo of the page, and one line about his kitchen: what holds the phone, which light.
2. The filming: upright, one recording per stage, 5 to 10 files. The dish at the end whole, cut and close; then one
   portion kept until the Shot check.
3. The **original files**, by cable or a shared folder. A chat app makes them smaller and may drop the time.
4. His time after the cooking: a look at the Shot check, and perhaps two or three shots again.
5. If he wants music: a file he may use. Otherwise the kitchen is heard.

**The order of the test.** First only the first half: recipe in, Kitchen page out. He sees at once whether the page is
usable. While he cooks on another day, the code can be written and tried on any phone clip, for example of him making
tea. Then the second half.

**The finished test video:** 1080 x 1920, 30 pictures a second, 30 to 45 seconds, kitchen sound, names without amounts,
the recipe as text beside it.

**Passed when:** the page was usable with wet hands (he says so); the Watchers' log names every action rightly, checked
against his own memory; no text names a thing at the wrong moment; somebody can cook the dish from the description; and
**one shot was lost and the video still holds**. If none is lost by itself, one file is held back on purpose: that is
the part of this workflow that most needs proof.

**Before it starts** he should know that pictures from his kitchen go to Claude, and faces with them if they are in the
picture.
