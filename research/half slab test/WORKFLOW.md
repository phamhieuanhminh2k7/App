# The picture of a Half Slab "real size" Short: the workflow (23 December 2026)

Made with the skill `workflow-builder`, on paper: nothing was filmed, no game was started, no agent of the app ran.
The finished video was taken apart in `BREAKDOWN.md` beside this file. Three helpers answered as the makers of the
components (their cards: `work\cards A.md`, `B`, `C`); they did not see each other's answers. The tables of sections
2, 3, 4 and 11 are made by `work\flow.py` from one list, which also checks that every thing has a maker and a reader
and that nothing waits for itself.

**What is special here.** The sound is given finished (his voice, his music, his noises) and his words are the
script. The workflow makes only the picture. So it has no writer, no voice maker and no music agent.

## 1. The finished video
45 seconds, upright. Under everything, footage from inside the game: real-looking places, daylight or torch light.
In nearly every shot one grey figure with a half slab for a head, beside one thing of the game, first at the size
the game gives it, then at the size it would really have. About 30 shots, each cut on a word, the camera always
moving a little; some shots through the figure's own eyes. Over the footage: every word as a subtitle on its own
second, a thin white measure line with a number that stays on the thing while the camera moves, and one loud
caption for the joke. One subject takes 5 to 8 seconds: meet it, its game size, its real size on the word that says
it, then a small joke that shows what the size means. It ends on the last word.

## 2. Components
| Component | What it is | Made by | Today |
|---|---|---|---|
| The sound | the finished sound of the video: voice, music and noises in one file; nothing of it is made or changed | the user gives it | exists |
| The words | the spoken text, spelled right; he may give it, else it is taken from the sound | the user gives it | exists |
| House look | the figure, the lettering, the label style, the zones of the screen, picture size and pictures a second; given once and kept | the user gives it | missing: nothing is kept from video to video |
| Word times | every word with its number and its start and end second | Sound reader | exists for a voice the app made; for a given sound file: missing |
| Sound marks | loud hits, changes of the music and silences, each with its second: the ears of everybody who cannot hear | Sound reader | missing |
| Stage sheet | what the game set-up can do today (the figure's poses, sizes it can show, how many things, the two views) and whether it is ready | Stage check | missing |
| Game facts | the game's own sizes and recipes for the things the words name, read from the files of this game version | Game reader | missing |
| Beats | the words in pieces that belong together, each with its seconds, its subject, its claim and the word where the picture turns | Director | not checked |
| Measures | every size the picture shows, by name: value, the side measured, the text for the label, the sum behind it | Director | not checked |
| Shot orders | per shot: its seconds, what must be seen, the kind of place, the view, what figure and thing do, which word changes what | Director | exists as a whole list; a row cannot live alone |
| Label orders | per label or loud caption: its words, the thing, its two end points, its measure | Director | exists as a whole list |
| Places | per setting: the spot in the game world, which way the stage faces, the room around it, light and weather | Scene maker | missing: a link to the game |
| Scenes | per scene: what stands and happens there by the game's clock, sizes and moves tied to the words | Scene maker | missing: a link to the game |
| Takes | each scene played once and kept, so it can be filmed from any side | Game: play the scenes | missing: a link to the game |
| Body log | where the figure and each labelled thing are, moment by moment, in the take | Game: play the scenes | missing |
| Camera moves | per shot: from where, how near, how it moves, outside or through the figure's eyes | Camera | missing: a link to the game |
| Stills (gate) | a few pictures of every shot on sheets, in the order of the words, before the long filming | Game: film | missing: pictures are not a kind of resource |
| Clips | each shot filmed to its length with spare at both ends, no words on it | Game: film | missing: a link to the game |
| Screen log | picture by picture: where the two end points of each labelled thing, and the figure, are on the screen | Game: film | missing |
| Picture track | the clips under the sound at their seconds; with it the screen logs joined and the list of shots by second | Cut | exists: cut by seconds |
| Motion measures | what code can say about movement: jumps, frozen or black stretches, and rows of pictures close in time for eyes that see only single pictures | Cut | missing |
| Overlays | subtitles on every word, measure labels that stay on their thing, the loud caption | Side things | partly: captions and timed text exist; a label that follows a thing is missing |
| Overlay log | what was laid where and when, and what was shortened, moved or dropped | Side things | exists |
| Picture review | per fault: the shot, the second, the picture that shows it, whose it is; and what could not be judged | Picture reviewer | exists: a reviewer that sends back |
| Final video (gate) | picture, overlays and the given sound, untouched, in one file; with the list of shots by second | Export | exists: export |

## 3. Agents
Twelve boxes: five think, seven are tools.

| Agent | Kind | Its works in order: reads -> gives |
|---|---|---|
| Sound reader | tool (code) | 1. time every word; mark hits, music changes and silences: The sound, The words -> Word times, Sound marks |
| Stage check | tool (code) | 1. see that the game set-up is there and say what it can do: House look -> Stage sheet |
| Game reader | tool (code) | 1. read the game's sizes and recipes for the things named: Beats -> Game facts |
| Director | one model, Opus 5.6 | 1. cut the words into beats: Word times, The words, Sound marks -> Beats<br>2. work out every size, by name: Beats, Game facts -> Measures<br>3. give every word its shot; say which label lies on which thing: Beats, Measures, Stage sheet, House look, Sound marks -> Shot orders, Label orders |
| Scene maker | one model, Opus 5.6 | 1. find or build each place; stage what happens there, on the words: Shot orders, Label orders, Measures, Stage sheet, Word times -> Places, Scenes |
| Game: play the scenes | tool (code) | 1. play each scene once and keep it: Scenes, Places -> Takes, Body log |
| Camera | one model, Opus 5.6 | 1. set the camera of every shot: Shot orders, Body log, Places, House look -> Camera moves |
| Game: film | tool (code) | 1. take three pictures of every shot: Takes, Camera moves -> Stills<br>2. film every shot; log where things are on the screen: Takes, Camera moves, Label orders, Word times (after the yes to Stills) -> Clips, Screen log |
| Cut | tool (code) | 1. lay the clips under the sound; measure the movement: Clips, Screen log, Shot orders, Word times, The sound -> Picture track, Motion measures |
| Side things | one model, Sonnet 5.6 | 1. subtitles, labels, the loud caption: Picture track, Label orders, Word times, Measures, House look -> Overlays, Overlay log |
| Picture reviewer | one model, Opus 5.6, a reviewer that sends back | 1. hold every shot against its order: Overlays, Overlay log, Shot orders, Label orders, Measures, Motion measures -> Picture review |
| Export | tool (code) | 1. join picture and sound into one file: Overlays, Picture review, The sound -> Final video |

**Why these and not more.**
- **Director** is one agent for beats, sizes, shots and labels: each follows from the one before, and "show something
  else on this line" must land in one place. The dearer way not taken: a planner per subject (each would have to learn
  the whole video again, and jokes that point back would break).
- **Scene maker** holds place and action together: a thing shrinking on a floor is the floor and the thing at once.
- **Camera** stands apart from the Scene maker, because a kept take can be filmed from another side without playing it
  again: "too far away" then costs one shot, not a scene.
- **Side things** is one agent for subtitles, labels and the caption: they share the same free space of the screen.
- **Picture reviewer** is apart from all makers: it compares one thing (the picture at each word) with one other
  thing (the order for that word).
- Everything that needs no thinking is a tool: timing the words, reading the game's files, playing, filming, cutting,
  joining.

## 4. Connections
| From | To | Kind | What passes | | Why |
|---|---|---|---|---|---|
| the user | Sound reader | the user gives, at the start | The sound | must have | the only source of the seconds |
| the user | Sound reader | the user gives, asked without waiting | The words | better with | a tool mishears game names; with the text the times stay and the words are right |
| the user | Stage check | set up once, kept from video to video | House look | must have | the figure and its poses must be in the game before anything is ordered |
| Director | Game reader | gives | Beats | must have | it looks up only the things the words name |
| Sound reader | Director | needs a listen first | Word times | must have | it cannot hear; a shot begins on a word |
| the user | Director | the user gives, asked without waiting | The words | better with | right names for the things |
| Sound reader | Director | needs a listen first | Sound marks | better with | a hit in the music often wants a cut |
| Director | Director | gives (its own earlier work) | Beats | must have | sizes and shots hang on the beats |
| Game reader | Director | needs a look first (into the game's files) | Game facts | must have | a size remembered wrongly is a wrong label on the screen |
| Director | Director | gives (its own earlier work) | Measures | must have | a shot shows a thing at a size |
| Stage check | Director | set up once, kept from video to video | Stage sheet | must have | it must order only what the stage can do, or it asks for the stage to grow |
| the user | Director | kept from video to video | House look | must have | the zones of the screen decide where things may stand |
| Director | Scene maker | gives | Shot orders | must have | what must be seen, and on which word |
| Director | Scene maker | gives | Label orders | must have | the two end points of a label must exist in the scene before it is filmed |
| Director | Scene maker | gives | Measures | must have | the size a thing is given in the game |
| Stage check | Scene maker | set up once, kept from video to video | Stage sheet | must have | which poses and sizes exist |
| Sound reader | Scene maker | tied to a word | Word times | must have | a change of size falls on its word |
| Scene maker | Game: play the scenes | gives | Scenes | must have |  |
| Scene maker | Game: play the scenes | gives | Places | must have | the land must be loaded wide enough for every camera |
| Director | Camera | gives | Shot orders | must have | the view and the feeling of each shot |
| Game: play the scenes | Camera | needs a look first | Body log | must have | a push-in must end on the thing, wherever it is at that moment |
| Scene maker | Camera | gives | Places | must have | walls and room around the stage |
| the user | Camera | kept from video to video | House look | must have | keep the thing clear of the subtitle height, leave room for the label |
| Game: play the scenes | Game: film | gives | Takes | must have |  |
| Camera | Game: film | gives | Camera moves | must have |  |
| Director | Game: film | orders a look (which points to follow) | Label orders | must have | the screen log can only follow points it was told before filming |
| Sound reader | Game: film | tied to a word | Word times | must have | the exact length of each clip |
| Game: film | Game: film | stops for approval | Stills | must have | the long filming starts only after his yes to the pictures |
| Game: film | Cut | gives | Clips | must have |  |
| Game: film | Cut | gives | Screen log | must have | joined into one log counted in pictures of the whole video |
| Director | Cut | gives | Shot orders | must have | which clip lies where |
| Sound reader | Cut | tied to a word | Word times | must have | a cut falls two pictures before its word |
| the user | Cut | the user gives, at the start | The sound | must have | the track is exactly as long as the sound |
| Cut | Side things | gives | Picture track | must have | with the joined screen log: where each thing is |
| Director | Side things | gives | Label orders | must have |  |
| Sound reader | Side things | tied to a word | Word times | must have | every subtitle on its own word |
| Director | Side things | gives | Measures | must have | the number on a label is copied, never typed again |
| the user | Side things | kept from video to video | House look | must have | lettering and zones |
| Side things | Picture reviewer | needs a look first | Overlays | must have | single pictures taken at each word that changes something |
| Side things | Picture reviewer | gives | Overlay log | must have |  |
| Director | Picture reviewer | gives | Shot orders | must have | what must be seen, as points to tick off |
| Director | Picture reviewer | gives | Label orders | must have |  |
| Director | Picture reviewer | gives | Measures | must have |  |
| Cut | Picture reviewer | needs a look first | Motion measures | better with | the only thing it knows about movement |
| Side things | Export | gives | Overlays | must have |  |
| Picture reviewer | Export | waits for another agent | Picture review | must have | nothing is joined while work is sent back |
| the user | Export | the user gives, at the start | The sound | must have | laid under the picture untouched |
| Picture reviewer | Scene maker | sent back by a reviewer | faults, each with its shot and second | must have | at most twice each, then it tells the user |
| Picture reviewer | Camera | sent back by a reviewer | faults, each with its shot and second | must have | at most twice each, then it tells the user |
| Picture reviewer | Side things | sent back by a reviewer | faults, each with its shot and second | must have | at most twice each, then it tells the user |

## 5. The order
1. At once, side by side: the Sound reader times the words; the Stage check says what the game set-up can do.
2. The Director cuts the beats. The Game reader looks up the things the beats name. The Director works out the sizes,
   then gives every word its shot and every label its thing.
3. The Scene maker finds or builds the places and stages the scenes. The game plays each scene once.
4. The Camera sets every shot. The game takes three pictures of each. **He looks at the pictures.**
5. After his yes: the long filming. Then the cut, then the overlays (they need the screen log of the filmed clips).
6. The Picture reviewer holds each shot against its order; work may go back twice. Then picture and sound are joined.
   **He watches the whole.**

Little runs side by side: there is one game, and almost every step needs the one before. Only step 1 does, and the
subtitles could be made while the game films (they need the word times only).

## 6. Gates
| What he approves | Where | What a wrong yes costs |
|---|---|---|
| **The stills**: three pictures of every shot on sheets, in the order of the words | before the long filming | the filming again: 30 to 150 minutes of the PC by a helper's guess, plus the work on the shots that change |
| **The final video** | at the end | nothing more is made; this is the only moment movement and the fit to the sound are judged at all |

No gate on the shot orders: thirty rows of text cannot be judged by reading. The first moment he can judge by
looking is the stills.

## 7. What the user is asked
| The question | When | What it saves | Assumed without an answer |
|---|---|---|---|
| The sound file | at the start | everything hangs on it | nothing starts |
| "Do you have the words as text?" | without waiting | misheard names of things ("oak planks") | the words as the tool heard them, obvious game names corrected and marked |
| "Any picture you surely want, or refuse?" | without waiting | a shot filmed for nothing | the pattern of one subject, as in his sibling video |
| "The voice says X, the sum gives Y: which is shown?" | in the middle, only when they differ | a label that contradicts the voice | a number the voice says wins; the sum only sharpens loose words |
| "May the game be started and driven, and the PC be busy?" | once, for the project | a stall before every filming | no: nothing is installed or started without his yes |

Asked once and kept in the house look, not per video: one or two words per subtitle; whether a label tilts with the
thing; the picture size and pictures a second (two helpers assumed 60 a second, one 30: it must stand in ONE place).

## 8. Missing parts
| Part | What it must do | Kind | Size |
|---|---|---|---|
| **The link to the game** (Stage check, Game: play, Game: film) | start the game in its own folder; set a place; put the figure and things there at any size; act by the game's clock; keep a take; film it from given camera points into stills and clips; stop on demand. The owner's own film mod (`D:\Claude\Minecraft\film-mod`, first PC) does part of this | tools | large |
| **The figure in the game** | the half-slab figure as a body that can stand, look down, swing, run, be hurt, fall, sit in a boat, hold a thing of any size | part of the stage, set up once | medium |
| **Body log and screen log** | where figure and labelled things are in the take; where their end points are on the screen, picture by picture, and the picture where a size changes | code inside the film tool | medium |
| **Game reader** | sizes and recipes of named things from the files of the installed game version | tool | small |
| **Sound reader for a given file** | the second of every word of a sound the app did not make; hits, music changes, silences | tool (speech-to-text is on this PC; the marks are code) | small |
| **A label that follows a thing** | a line between two moving points with a number over it | tool for Side things | small |
| **Motion measures** | jumps, frozen and black stretches; rows of pictures close in time | code | small |
| **Pictures as a thing he approves** | the stills sheet shown at the gate, a note on one picture | the app's logic | medium |
| **A model that watches the moving film** | judge jerks, flicker, rhythm | outside model (`research\ASTRA.md`) | not decided |

## 9. The walk
One video with three things wrong: **(a)** the tool hears "oak plants" for "oak planks" and "3,000 L" as "3000 l";
**(b)** the words want several people in a boat, and the stage sheet says the stage has one figure; **(c)** the cake
from 3,000 litres of milk comes out many blocks wide, larger than the place the Scene maker has.

| Step | What happens | Holds? |
|---|---|---|
| Sound reader | times every word; "plants" stays wrong, he gave no text | yes; the fault goes on |
| Director, beats | reads "oak plants" beside "button": a game name it knows; corrects and marks it | **changed the drawing: the Director reads the words itself and may correct names; nobody else would have** |
| Game reader | looks up button, planks, cake, boat, shield, axe | yes |
| Director, sizes | the cake needs real-life facts (how much room 3,000 litres take): the game's files do not hold them | **broke: nobody gives real-world facts.** The Director works them out and marks each "assumed"; a reviewer of sums is code that does the sum again. Reading the web is a missing part of the app |
| Director, shots | orders "four figures in the boat"; the stage sheet says one figure | **broke, flaw (b).** A new kind of connection: the Director **asks the stage to grow** (below). Until then it orders the nearest thing the sheet allows: one figure, three stand-ins of the game |
| Scene maker | the cake does not fit its place | flaw (c): it widens its own place (same agent, no asking). When a place cannot be widened, it asks back to the Director for a nearer view |
| Game: play | plays; one scene will not load its land | it names the scene; the Scene maker stages again; nothing else moves |
| Camera | 30 shots from the body log | yes |
| Stills, gate | he says of one still "too far away" and of another "the boat should be oak" | **broke: the note lands on a tool.** "Too far" belongs to the Camera, "oak" to the Scene maker. The app can find one maker behind a tool, not two (gap 5 of the earlier study) |
| Film | films 30 clips | yes; long |
| Cut, Side things | labels follow the logged points | yes, if the end points were told before filming (they are: Label orders -> Game: film) |
| Reviewer | holds each shot against its order; cannot see a jerk | sends back twice at most; movement is left to him and said so in the review |

**The changes**
| Change | Made again | Kept |
|---|---|---|
| He gives another sound file late | everything | the house look, the stage, places that still fit |
| He corrects one word of the text | that beat, its sizes, its shots, their scenes, takes, clips, labels | all other shots, **if a row can live alone; today the whole list is new** |
| One still is refused | that shot's camera, or its scene and take; its stills | the other 29 |
| The game is down for an hour | nothing; play and film wait and go on | everything made |
| He gives nothing where asked | nothing | the assumptions of section 7 are used and named |
| The reviewer sends a shot back twice | that shot, twice | then it stays and he is told |

## 10. New kinds of connection, and what the logic could not say
- **Asks the stage to grow.** An agent needs something the tool cannot do yet (a second figure, a sitting pose).
  Nobody made a mistake and no other agent can give it: the tool itself has to be changed, once, and every later video
  has it. The app has asking back to an agent and to the user, not to a tool's maker. (The owner named this on
  22 December: "a tool of the workflow can grow".)
- **Orders a look, before the look exists.** The labels need points on the screen that only the filming can log, so
  the label orders must reach the film tool before it films. A late label means filming that shot again.
- **Set up once, with a check before every video.** The stage (game, figure, mods) is neither given per video nor
  made per video. It is there or not, and what it can do changes when it grows.
- **A given thing that replaces three agents.** The finished sound stands where a writer, a voice maker and a music
  agent would be. The logic takes it as an ordinary variable thing; nothing was missing for that.
- **The logic could not say:** that one row of the shot orders is followed through places, scenes, takes, camera,
  stills, clips and labels (gap 1, rows that live alone); that a note on a picture has two possible owners behind a
  tool; that a step works by trying and looking inside a running game.

## 11. The workflow as data
```json
{"resources": [{"id": "sound", "name": "The sound", "type": "variable", "kind": "sound", "gate": false}, {"id": "words", "name": "The words", "type": "variable", "kind": "text", "gate": false}, {"id": "house_look", "name": "House look", "type": "variable", "kind": "text", "gate": false}, {"id": "word_times", "name": "Word times", "type": "made", "kind": "list", "gate": false}, {"id": "sound_marks", "name": "Sound marks", "type": "made", "kind": "list", "gate": false}, {"id": "stage_sheet", "name": "Stage sheet", "type": "made", "kind": "text", "gate": false}, {"id": "game_facts", "name": "Game facts", "type": "made", "kind": "list", "gate": false}, {"id": "beats", "name": "Beats", "type": "made", "kind": "list", "gate": false}, {"id": "measures", "name": "Measures", "type": "made", "kind": "list", "gate": false}, {"id": "shot_orders", "name": "Shot orders", "type": "made", "kind": "list", "gate": false}, {"id": "label_orders", "name": "Label orders", "type": "made", "kind": "list", "gate": false}, {"id": "places", "name": "Places", "type": "made", "kind": "list", "gate": false}, {"id": "scenes", "name": "Scenes", "type": "made", "kind": "list", "gate": false}, {"id": "takes", "name": "Takes", "type": "made", "kind": "list", "gate": false}, {"id": "body_log", "name": "Body log", "type": "made", "kind": "list", "gate": false}, {"id": "camera_moves", "name": "Camera moves", "type": "made", "kind": "list", "gate": false}, {"id": "stills", "name": "Stills", "type": "made", "kind": "list", "gate": true}, {"id": "clips", "name": "Clips", "type": "made", "kind": "video", "gate": false}, {"id": "screen_log", "name": "Screen log", "type": "made", "kind": "list", "gate": false}, {"id": "picture", "name": "Picture track", "type": "made", "kind": "video", "gate": false}, {"id": "motion", "name": "Motion measures", "type": "made", "kind": "list", "gate": false}, {"id": "overlay", "name": "Overlays", "type": "made", "kind": "change", "gate": false}, {"id": "overlay_log", "name": "Overlay log", "type": "made", "kind": "log", "gate": false}, {"id": "review", "name": "Picture review", "type": "made", "kind": "list", "gate": false}, {"id": "final", "name": "Final video", "type": "made", "kind": "video", "gate": true}], "agents": [{"id": "listener", "name": "Sound reader", "kind": "tool", "reads": ["sound", "words"], "steps": [{"works": ["time every word", "mark hits, music changes and silences"], "gives": ["word_times", "sound_marks"], "after": null}]}, {"id": "stage", "name": "Stage check", "kind": "tool", "reads": ["house_look"], "steps": [{"works": ["see that the game set-up is there and say what it can do"], "gives": ["stage_sheet"], "after": null}]}, {"id": "gamefacts", "name": "Game reader", "kind": "tool", "reads": ["beats"], "steps": [{"works": ["read the game's sizes and recipes for the things named"], "gives": ["game_facts"], "after": null}]}, {"id": "director", "name": "Director", "kind": "one", "model": "opus", "reads": ["word_times", "words", "sound_marks"], "steps": [{"works": ["cut the words into beats"], "gives": ["beats"], "after": null}, {"works": ["work out every size, by name"], "gives": ["measures"], "after": null, "reads": ["beats", "game_facts"]}, {"works": ["give every word its shot", "say which label lies on which thing"], "gives": ["shot_orders", "label_orders"], "after": null, "reads": ["beats", "measures", "stage_sheet", "house_look", "sound_marks"]}]}, {"id": "scener", "name": "Scene maker", "kind": "one", "model": "opus", "reads": ["shot_orders", "label_orders", "measures", "stage_sheet", "word_times"], "steps": [{"works": ["find or build each place", "stage what happens there, on the words"], "gives": ["places", "scenes"], "after": null}]}, {"id": "play", "name": "Game: play the scenes", "kind": "tool", "reads": ["scenes", "places"], "steps": [{"works": ["play each scene once and keep it"], "gives": ["takes", "body_log"], "after": null}]}, {"id": "camera", "name": "Camera", "kind": "one", "model": "opus", "reads": ["shot_orders", "body_log", "places", "house_look"], "steps": [{"works": ["set the camera of every shot"], "gives": ["camera_moves"], "after": null}]}, {"id": "film", "name": "Game: film", "kind": "tool", "reads": ["takes", "camera_moves"], "steps": [{"works": ["take three pictures of every shot"], "gives": ["stills"], "after": null}, {"works": ["film every shot", "log where things are on the screen"], "gives": ["clips", "screen_log"], "after": "stills", "reads": ["takes", "camera_moves", "label_orders", "word_times"]}]}, {"id": "cut", "name": "Cut", "kind": "tool", "reads": ["clips", "screen_log", "shot_orders", "word_times", "sound"], "steps": [{"works": ["lay the clips under the sound", "measure the movement"], "gives": ["picture", "motion"], "after": null}]}, {"id": "side", "name": "Side things", "kind": "one", "model": "sonnet", "reads": ["picture", "label_orders", "word_times", "measures", "house_look"], "steps": [{"works": ["subtitles, labels, the loud caption"], "gives": ["overlay", "overlay_log"], "after": null}]}, {"id": "reviewer", "name": "Picture reviewer", "kind": "one", "model": "opus", "reads": ["overlay", "overlay_log", "shot_orders", "label_orders", "measures", "motion"], "steps": [{"works": ["hold every shot against its order"], "gives": ["review"], "after": null}], "finds": "send_back", "back": ["scener", "camera", "side"]}, {"id": "export", "name": "Export", "kind": "tool", "reads": ["overlay", "review", "sound"], "steps": [{"works": ["join picture and sound into one file"], "gives": ["final"], "after": null}]}]}
```
