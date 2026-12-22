# A simple 2D animated explainer: the workflow (23 December 2026)

Made with the skill `workflow-builder`, on paper: no script was written, nothing was drawn for a video, no agent of
the app ran. Three helpers (Sonnet) answered as the makers of the components (`work\cards A.md`, `B`, `C`); they did
not see each other's answers. The tables of sections 2, 3, 4 and 11 are made by `work\flow.py` from one list, which
also checks that every thing has a maker and a reader and that nothing waits for itself.

Two honest remarks on the method:
- The list of what the app has was opened after the cards but before the agents and the walk were written down. The
  method wants it later. The design still asks for many things the app lacks.
- The second round of cards was not run. The parts added after the cards (the channel sheet, the shelf, the layouts,
  the stills) come from needs the cards named, but nobody answered as their maker.

**What is special here.** Nothing is filmed and nothing is given but a question. So everything on the screen must be
decided, and the dear work (drawing, moving) can be put off until he has seen a cheap grey version of the whole.

## 1. The finished video
**The look below is NOT verified.** No video of this kind was watched and no sound was heard. It is reasoned from the
words of three such videos, what their makers say, and one earlier study of small pictures (`BREAKDOWN.md`).

"How do trees survive winter?", about 2.5 minutes, lying, about 500 spoken words, 15 to 25 scenes. From the bottom up:
a plain ground in few colours; simple drawings that look made by one hand, the same tree coming back in many scenes;
arrows, ticks and crosses; short labels and numbers; moves (appear, slide, grow, fall, break) that fall on the word
that says them; plain changes of scene; over it one calm narrator, quiet music, perhaps small noises. It opens at once
on the question, goes one step at a time, ties the hard idea to a daily thing, and ends on a joke or a short summary.

## 2. Components
| Component | What it is | Made by | Today |
|---|---|---|---|
| The subject | a question or a subject; if he wants: his own lines, his sources, the length, who watches | the user gives it | exists |
| Channel sheet | what is the same in every video: picture size and shape, pictures a second, smallest text, language, voice, tone, colours, pictures he likes, how the look is drawn; the ONE place for these | the user gives it | missing: nothing is kept from video to video |
| Drawing shelf | finished drawings of earlier videos in the same look, with their names and parts; empty for the first video | the user gives it | missing: nothing is kept from video to video |
| Fact sheet | numbered facts, each with its source and how sure it is; and how each thing really looks | Researcher | missing: web research |
| Angle | the one question, the steps in order, the daily thing the hard idea is tied to and where that stops being true, the end | Writer | exists: a model writes text |
| Script draft | numbered lines, about one picture idea each, each with its fact numbers | Writer | exists: a model writes a list |
| Script fact check | per line: holds or not, the wrong part, the fact number, must be changed or may stay | Fact checker | exists: a reviewer that sends back |
| Script (gate) | the final numbered lines, exactly as spoken, with how hard names are said and where to pause | Writer | exists; a row cannot live alone |
| Voice | one sound per line, spoken by the channel's narrator | Voice | exists: a voice service |
| Word times | every word with its line, its number and its start and end second | Voice | exists for a voice the app made |
| Scene plan | per scene: its lines, its picture idea, the things in it, what changes on which word, the exact words shown, the fact numbers the picture leans on | Director | exists as a whole list; a row cannot live alone |
| Cast | every thing to be drawn, once: its name, its states (whole, cut open, with snow), its parts that move apart, its largest size, its scenes | Director | exists as a whole list |
| Picture fact check | per scene: would the planned picture make somebody believe something untrue | Fact checker | exists: a reviewer that sends back |
| Look sheet and sample | exact colours, line widths, lettering, how faces and arrows are drawn; with ONE finished sample drawing of this video | Illustrator | missing: pictures are not a kind of resource |
| Layouts | per scene: the place and size of every thing and every word, and every move with its start word, length and kind; with stand-in shapes | Animator | partly: places and moves of stickers and text exist; a sheet of them that lives apart from the video is missing |
| Rough film (gate) | the whole video with grey named shapes at the right seconds under the voice, and the sample drawing beside it | Film maker | partly: the app can lay and render it; stand-in shapes are missing |
| Drawings | one picture per thing, state and part, see-through ground, same scale, in the look | Illustrator | missing: a way to draw |
| Scenes | every scene with its real drawings, moves, arrows and labels, and the way to the next scene | Animator | partly: slide, grow, fade, turn exist; growing lines, filling up, colour change are missing |
| Music and noises | one quiet track, a few noises on moves, each with its second, its loudness, its licence and the credit line | Sound picker | exists: music and sounds from a library |
| The film | all scenes over the voice and the music | Film maker | exists: render |
| Stills | a picture before and after every change, named by scene and word | Film maker | partly: a look at any second exists; sheets by word are missing |
| Layout check | measured by code: words that overlap, leave the picture, are too small or show too short; late moves; black or empty pictures | Film maker | partly: a check that nothing lies over another thing exists |
| Picture review | per fault: the scene, the word, what is seen, what was planned, whose it is; and what could not be judged | Picture reviewer | exists: a reviewer that sends back |
| Final video (gate) | the finished file, with its sources, its credits, and what nobody watched or heard | Export | exists: export |

## 3. Agents
Eleven boxes: eight think, three are tools.

| Agent | Kind | Its works in order: reads -> gives |
|---|---|---|
| Researcher | one model, Sonnet 5.6 | 1. find the true facts, each with its source; say how each thing really looks: The subject, Channel sheet -> Fact sheet |
| Writer | one model, Opus 5.6 | 1. choose the question, the order and the daily thing; write the lines: The subject, Channel sheet, Fact sheet -> Angle, Script draft<br>2. finish the lines after the check; say how names are spoken: Script draft, Script fact check, Channel sheet -> Script |
| Fact checker | one model, Opus 5.6, a reviewer that sends back | 1. hold every line against the facts: Script draft, Fact sheet -> Script fact check<br>2. hold every planned picture against the facts: Scene plan, Cast, Fact sheet -> Picture fact check |
| Voice | tool (code) | 1. speak every line; time every word: Script, Channel sheet -> Voice, Word times |
| Director | one model, Opus 5.6 | 1. give every line its picture idea; say what changes on which word; list every thing to draw, once: Script, Angle, Fact sheet, Word times, Channel sheet, Drawing shelf -> Scene plan, Cast |
| Illustrator | crew, Opus 5.6: first work: one subagent. Second work: one subagent per group of things that belong together (the tree, its leaf, its trunk cut open); all get the look sheet and the sample | 1. write the look sheet and draw the most used thing: Channel sheet, Cast, Fact sheet, Drawing shelf -> Look sheet and sample<br>2. draw every thing in its states and parts; lay all drawings side by side; draw again what is not of one hand: Look sheet and sample, Cast, Fact sheet, Drawing shelf (after the yes to Rough film) -> Drawings |
| Animator | crew, Opus 5.6: one subagent per run of 4 to 6 neighbouring scenes; each also gets the last scene before its run | 1. place every thing and word; write every move on its word: Scene plan, Cast, Word times, Channel sheet -> Layouts<br>2. put the real drawings in; finish moves, arrows, labels and scene changes: Layouts, Drawings, Look sheet and sample, Scene plan, Word times (after the yes to Rough film) -> Scenes |
| Film maker | tool (code) | 1. render the rough film with grey shapes: Layouts, Voice, Word times, Look sheet and sample, Picture fact check -> Rough film<br>2. render all scenes over the sound; take the stills; measure the layout: Scenes, Voice, Word times, Music and noises, Channel sheet -> The film, Stills, Layout check |
| Sound picker | one model, Sonnet 5.6 | 1. choose the track; choose the few moves that get a noise: Angle, Layouts, Word times, Channel sheet (after the yes to Rough film) -> Music and noises |
| Picture reviewer | one model, Opus 5.6, a reviewer that sends back | 1. say what each still shows, then hold it against the plan: Stills, Layout check, Scene plan -> Picture review |
| Export | tool (code) | 1. write the file, the sources and the credits: The film, Picture review, Fact sheet, Music and noises -> Final video |

**Why these, and the dearer way not taken.**
- **Researcher** is apart from the Writer: looking things up is another work than telling, and a cheaper model can do
  it. Not taken: a researcher per scene; they would look up the same tree many times.
- **Writer** holds question, order and lines: each follows from the one before. Not taken: one agent for the idea and
  one for the lines; a note "start with the lettuce" would have two owners.
- **Fact checker** is one judge with two works: do the words say something untrue, and would the picture. Not taken:
  checking the finished drawings; then the dear work is already done.
- **Director** gives every line its picture and lists the things to draw. One mind for the whole, so that a tree in
  scene 2 is the tree in scene 14. Not taken: a planner per scene; the things would not match.
- **Illustrator** is a crew: many drawings, one look. The sample drawing and fixed names are the small thing handed
  over that lets them work side by side. Not taken: one agent for icons and one for the rest.
- **Animator** places and moves, first with grey shapes, then with the drawings. Labels, arrows, moves and scene
  changes are all his: they share the same free space. Not taken: one agent for labels and one for moves, with a log
  between them.
- **Sound picker** works beside the drawing. The voice is not his; it is a tool.
- **Picture reviewer** compares one thing (the stills) with one other thing (the plan). It did not make either.
- **Voice, Film maker, Export** need no thinking.

## 4. Connections
| From | To | Kind | What passes | | Why |
|---|---|---|---|---|---|
| the user | Researcher | the user gives, at the start | The subject | must have | everything hangs on it |
| the user | Researcher | kept from video to video | Channel sheet | better with | who watches decides how deep the facts go |
| the user | Writer | the user gives, at the start | The subject | must have | his own lines and his length |
| the user | Writer | kept from video to video | Channel sheet | must have | language, tone, usual length |
| Researcher | Writer | gives | Fact sheet | must have | it may say only what has a number on the sheet |
| Writer | Writer | gives (its own earlier work) | Script draft | must have | the final script grows from it |
| Fact checker | Writer | waits for another agent | Script fact check | must have | he should not be shown lines that are not true |
| Writer | Fact checker | gives | Script draft | must have | the lines to check |
| Researcher | Fact checker | gives | Fact sheet | must have | the thing it checks against |
| Director | Fact checker | gives | Scene plan | must have | a picture can say something untrue although the words are right |
| Director | Fact checker | gives | Cast | must have | how each thing is to look |
| Writer | Voice | gives, after his yes | Script | must have | a voice costs money; it speaks only approved words |
| the user | Voice | kept from video to video | Channel sheet | must have | whose voice, which pace |
| Writer | Director | gives, after his yes | Script | must have | every line needs its picture |
| Writer | Director | gives | Angle | must have | the daily thing must come back in the pictures |
| Researcher | Director | gives | Fact sheet | must have | how things really look |
| Voice | Director | needs a listen first | Word times | must have | how many seconds a scene has; it cannot hear |
| the user | Director | kept from video to video | Channel sheet | must have | shape of the picture, tone |
| the user | Director | kept from video to video | Drawing shelf | better with | a thing already drawn costs nothing |
| the user | Illustrator | kept from video to video | Channel sheet | must have | the look is of the channel, not of one video |
| Director | Illustrator | gives | Cast | must have | names, states and parts |
| Researcher | Illustrator | gives | Fact sheet | must have | how the thing really looks |
| the user | Illustrator | kept from video to video | Drawing shelf | better with | the new drawings must match the old ones |
| Illustrator | Illustrator | gives (its own earlier work) | Look sheet and sample | must have | every subagent draws after the same sample |
| Film maker | Illustrator | stops for approval | Rough film | must have | the drawing is the dearest work; it starts after his yes |
| Director | Animator | gives | Scene plan | must have | what is in the scene and what changes |
| Director | Animator | gives | Cast | must have | names, sizes, parts that move |
| Voice | Animator | tied to a word | Word times | must have | a move falls on the word that says it |
| the user | Animator | kept from video to video | Channel sheet | must have | picture size, smallest text, free edges |
| Animator | Animator | gives (its own earlier work) | Layouts | must have | places and seconds stay; only the shapes are exchanged |
| Illustrator | Animator | gives | Drawings | must have | the same names and parts as in the cast, so they drop into place |
| Illustrator | Animator | gives | Look sheet and sample | must have | arrows and labels in the look |
| Film maker | Animator | stops for approval | Rough film | must have | finishing starts after his yes |
| Animator | Film maker | gives | Layouts | must have |  |
| Voice | Film maker | gives | Voice | must have | the film is as long as the voice |
| Voice | Film maker | tied to a word | Word times | must have | turns every start word into a second |
| Illustrator | Film maker | gives | Look sheet and sample | must have | the sample drawing is shown beside the rough film |
| Fact checker | Film maker | waits for another agent | Picture fact check | must have | he should not approve a picture that is untrue |
| Animator | Film maker | gives | Scenes | must have |  |
| Sound picker | Film maker | gives | Music and noises | better with | without it the film has only the voice |
| the user | Film maker | kept from video to video | Channel sheet | must have | size, pictures a second, smallest text |
| Writer | Sound picker | gives | Angle | must have | the mood |
| Animator | Sound picker | gives | Layouts | must have | which moves there are |
| Voice | Sound picker | tied to a word | Word times | must have | a noise slides with its move; the length of the whole |
| the user | Sound picker | kept from video to video | Channel sheet | must have | his music, noises yes or no |
| Film maker | Sound picker | stops for approval | Rough film | must have | moves he refuses need no noise |
| Film maker | Picture reviewer | needs a look first | Stills | must have | it sees single pictures only, never the movement |
| Film maker | Picture reviewer | needs a look first | Layout check | must have | what code measured it need not search for |
| Director | Picture reviewer | gives | Scene plan | must have | the thing it compares with |
| Film maker | Export | gives | The film | must have |  |
| Picture reviewer | Export | waits for another agent | Picture review | must have | nothing is final while work is sent back |
| Researcher | Export | gives | Fact sheet | better with | the list of sources under the video |
| Sound picker | Export | gives | Music and noises | must have | credits that a licence asks for |
| Fact checker | Writer | sent back by a reviewer | lines or scenes, each with its fact number | must have | at most twice each, then it tells the user |
| Fact checker | Director | sent back by a reviewer | lines or scenes, each with its fact number | must have | at most twice each, then it tells the user |
| Picture reviewer | Animator | sent back by a reviewer | faults, each with its scene and word | must have | at most twice each, then it tells the user |
| Picture reviewer | Illustrator | sent back by a reviewer | faults, each with its scene and word | must have | at most twice each, then it tells the user |
| Picture reviewer | Director | sent back by a reviewer | faults, each with its scene and word | must have | at most twice each, then it tells the user |
| Film maker | Animator | asks back | a scene that cannot be rendered or breaks a measure | must have | code finds it before anybody looks |
| Illustrator | Director | asks back | a thing that cannot be drawn in simple shapes | must have | nobody made a mistake; the picture idea changes |
| Animator | Director | asks back | a scene with too much for its seconds | must have | the scene is split or loses something |
| Director | Writer | asks back | a line that has no picture | must have | the line changes, or is joined to its neighbour; needs his yes again |
| Writer | Researcher | asks back | a step that has no fact | must have | one more look-up, not a new sheet |

## 5. The order
1. The Researcher makes the fact sheet. The Writer drafts. The Fact checker holds the lines against the facts. The
   Writer finishes. **He reads the script.**
2. The Voice speaks and times every word. The Director plans the scenes and lists the things to draw.
3. Side by side: the Fact checker looks at the planned pictures; the Illustrator makes the look sheet and one sample
   drawing; the Animator places and moves grey shapes. The Film maker joins them. **He watches the rough film and
   sees the sample drawing beside it.**
4. Side by side: the Illustrator draws everything; the Sound picker chooses.
5. The Animator puts the drawings in and finishes the moves. The Film maker renders, takes the stills and measures.
6. The Picture reviewer holds the stills against the plan; work may go back twice. Export. **He watches the whole.**

## 6. Gates
| What he approves | Where | What a wrong yes costs |
|---|---|---|
| **The script** | after the fact check, before the voice | the voice again, and every scene whose lines change |
| **The rough film**, with the sample drawing beside it | before the drawing and the finishing | all drawings, or all scenes: the largest work of the video |
| **The final video** | at the end | nothing more is made; the only moment the smoothness of the moves and the mix of the sound are judged at all |

No gate on the scene plan: twenty rows of text cannot be judged by reading. The rough film is the first moment he can
judge by looking. The makers of such videos say the same: change things while they are rough.

## 7. What the user is asked
| The question | When | What it saves | Assumed without an answer |
|---|---|---|---|
| The subject; if he has them: his own lines, his sources, a length | at the start | everything hangs on it | no subject: nothing starts. Else 2.5 minutes, no fixed lines |
| "Which look? Any pictures you like?" | once for the channel | drawing everything again | flat colours, dark outline, plain ground |
| "Whose voice, which language? Music and noises?" | once for the channel | speaking everything again | one calm service voice, English; a quiet track, few noises |
| "Any picture you already see for this one?" | without waiting | a scene planned for nothing | the Director chooses |
| "The question rests on something untrue. Take the corrected one?" | in the middle, only when it happens | a whole video on a false idea | the work waits |

These assumptions of the cards did not agree and now stand in ONE place, the channel sheet: picture size and shape
(three makers asked, one assumed 1920 x 1080 at 30 pictures a second), how lively, how small a text may be.

## 8. Missing parts
| Part | What it must do | Kind | Size |
|---|---|---|---|
| **A way to draw** | turn a drawing written as shapes into a see-through picture, one per thing, state and part, always in the same scale; show it to its maker so he can correct it | tool for the Illustrator | medium; whether the drawings are GOOD is not known until tried |
| **Layout sheet to film** | a list of places and moves by word becomes the app's calls; grey named shapes until the drawings exist; a new voice only shifts the seconds | tool | medium |
| **Web research** | find pages, read them, keep the link and the quoted line | tool for the Researcher | medium |
| **Things kept from video to video** | the channel sheet and the drawing shelf; the shelf grows after each final yes | the app's logic | medium |
| **Pictures as a thing he approves and agents read** | the sample drawing at the gate; stills as something a reviewer is given | the app's logic | medium |
| **A crew split by a rule** | one subagent per group of things, or per run of scenes. Today a crew is one per given file | the app's logic | medium |
| **Rows that live alone** | one changed line touches one scene | the app's logic | large |
| **More kinds of move** | a line or arrow that grows, a shape that fills up, a change of colour, a part that turns around its own joint | code in the drawing engine | small each |
| **Stills by word, and layout measures** | a picture before and after each change; words outside the picture, too small, too short | tool | small |
| **A model that watches the moving film** | jerks, rhythm, dullness | outside model | not decided |

## 9. The walk
The imaginary video: "Why do cats always land on their feet?" Three flaws: **(a)** the question is not quite true (not
"always"); **(b)** one line has nothing to show ("nobody knew why for a long time"); **(c)** the Director wants a cat
that turns in the air, and that is character animation, not simple shapes.

| Step | What happens | Holds? |
|---|---|---|
| Researcher | finds that it is not "always"; marks it | flaw (a): it does not decide alone; **added the question "take the corrected one?"** (the fact sheet's card asked for it) |
| Writer, Fact checker | "always" slips back into line 1; the checker sends it back | yes. **Changed the drawing:** at first he approved the draft, before the check. A gate holds back every reader, the checker too. So now there is a draft without a gate and a script with one |
| Script, gate | he says yes | yes |
| Voice | speaks and times | yes |
| Director | line 6 has no picture | flaw (b): asks back to the Writer; the line is joined to its neighbour. The script changed after his yes, so he sees that line again |
| Director | "the cat turns in the air" | flaw (c), found only by the Illustrator: "not in simple shapes". Asks back; the Director takes four still states of the cat, shown one after the other |
| Illustrator, first work | draws the sample | the cat, because it is the most used thing. If the hardest thing is another one, the trouble shows late. **A weak place, left as it is** |
| Animator, first work | the plan says "left, beside the cat"; the film needs exact places | **broke in the cards:** the planner gives a rough zone, the rough film wanted exact boxes, nobody made them. **Added the Layouts** |
| Rough film, gate | he says "too fast in scene 4" and "I do not like this cat" | two notes, two owners: Animator and Illustrator. Both lie behind the tool that made the film. The app must ask which one is meant |
| Drawings | all in the named states and parts | yes; they drop into the grey places |
| Film maker | a label runs out of the picture | code finds it and asks back to the Animator before anybody looks |
| Picture reviewer | sees four stills of the cat; cannot see if the swap looks jumpy | says so; left to him |

**The changes**
| Change | Made again | Kept |
|---|---|---|
| He changes one line after the final video | that line's check, voice, scene plan row, layout, scene, stills; all later seconds shift by code | all drawings unless the line needs a new thing; all other scenes, **if a row can live alone; today the whole list is new** |
| He refuses one drawing | that drawing; the scenes with it are rendered again | places and moves, because names and parts stay |
| He refuses the whole look after the drawing | all drawings | script, voice, places, moves |
| The voice service is down for an hour | nothing; the Director waits | everything; meanwhile he can plan with a guessed reading pace, and only the seconds change later |
| He gives nothing where he was asked | nothing | the assumptions of section 7, named in the final report |
| The reviewer sends a scene back twice | that scene, twice | then it stays and he is told |

## 10. New kinds of connection, and what the logic could not say
- **Takes the place of a stand-in.** A real drawing goes where a grey shape stood; place, size, moves and seconds
  stay. The two are joined only by the name and the parts. This is what makes the rough film worth its cost.
- **Grows from video to video.** The drawings of a finished video go onto the shelf and are given to the next one. It
  is not given by him and not made in this video before it is read. In the data the shelf is a thing the user gives,
  because the logic has no better word.
- **One sample steers a crew.** The first work of the crew is done by one subagent, and its result goes to all others.
- **The logic could not say:** that a tool may ask back (the Film maker finds a word outside the picture); that a note
  on the rough film has one of several owners behind a tool; that one line is followed through voice, scene, layout
  and stills.

## 11. The workflow as data
```json
{"resources": [{"id": "subject", "name": "The subject", "type": "variable", "kind": "text", "gate": false}, {"id": "channel", "name": "Channel sheet", "type": "variable", "kind": "text", "gate": false}, {"id": "shelf", "name": "Drawing shelf", "type": "variable", "kind": "list", "gate": false}, {"id": "facts", "name": "Fact sheet", "type": "made", "kind": "list", "gate": false}, {"id": "angle", "name": "Angle", "type": "made", "kind": "text", "gate": false}, {"id": "draft", "name": "Script draft", "type": "made", "kind": "list", "gate": false}, {"id": "fact_faults", "name": "Script fact check", "type": "made", "kind": "list", "gate": false}, {"id": "script", "name": "Script", "type": "made", "kind": "list", "gate": true}, {"id": "voice", "name": "Voice", "type": "made", "kind": "sound", "gate": false}, {"id": "word_times", "name": "Word times", "type": "made", "kind": "list", "gate": false}, {"id": "scene_plan", "name": "Scene plan", "type": "made", "kind": "list", "gate": false}, {"id": "cast", "name": "Cast", "type": "made", "kind": "list", "gate": false}, {"id": "plan_faults", "name": "Picture fact check", "type": "made", "kind": "list", "gate": false}, {"id": "look", "name": "Look sheet and sample", "type": "made", "kind": "list", "gate": false}, {"id": "layouts", "name": "Layouts", "type": "made", "kind": "list", "gate": false}, {"id": "rough_film", "name": "Rough film", "type": "made", "kind": "video", "gate": true}, {"id": "drawings", "name": "Drawings", "type": "made", "kind": "list", "gate": false}, {"id": "scenes", "name": "Scenes", "type": "made", "kind": "change", "gate": false}, {"id": "sound_plan", "name": "Music and noises", "type": "made", "kind": "list", "gate": false}, {"id": "film", "name": "The film", "type": "made", "kind": "video", "gate": false}, {"id": "stills", "name": "Stills", "type": "made", "kind": "list", "gate": false}, {"id": "layout_faults", "name": "Layout check", "type": "made", "kind": "list", "gate": false}, {"id": "picture_review", "name": "Picture review", "type": "made", "kind": "list", "gate": false}, {"id": "final", "name": "Final video", "type": "made", "kind": "video", "gate": true}], "agents": [{"id": "researcher", "name": "Researcher", "kind": "one", "model": "sonnet", "reads": ["subject", "channel"], "steps": [{"works": ["find the true facts, each with its source", "say how each thing really looks"], "gives": ["facts"], "after": null}]}, {"id": "writer", "name": "Writer", "kind": "one", "model": "opus", "reads": ["subject", "channel", "facts"], "steps": [{"works": ["choose the question, the order and the daily thing", "write the lines"], "gives": ["angle", "draft"], "after": null}, {"works": ["finish the lines after the check; say how names are spoken"], "gives": ["script"], "after": null, "reads": ["draft", "fact_faults", "channel"]}]}, {"id": "checker", "name": "Fact checker", "kind": "one", "model": "opus", "reads": ["draft", "facts"], "steps": [{"works": ["hold every line against the facts"], "gives": ["fact_faults"], "after": null}, {"works": ["hold every planned picture against the facts"], "gives": ["plan_faults"], "after": null, "reads": ["scene_plan", "cast", "facts"]}], "finds": "send_back", "back": ["writer", "director"]}, {"id": "voice_tool", "name": "Voice", "kind": "tool", "reads": ["script", "channel"], "steps": [{"works": ["speak every line", "time every word"], "gives": ["voice", "word_times"], "after": null}]}, {"id": "director", "name": "Director", "kind": "one", "model": "opus", "reads": ["script", "angle", "facts", "word_times", "channel", "shelf"], "steps": [{"works": ["give every line its picture idea; say what changes on which word", "list every thing to draw, once"], "gives": ["scene_plan", "cast"], "after": null}]}, {"id": "illustrator", "name": "Illustrator", "kind": "crew", "model": "opus", "reads": ["channel", "cast", "facts", "shelf"], "steps": [{"works": ["write the look sheet and draw the most used thing"], "gives": ["look"], "after": null}, {"works": ["draw every thing in its states and parts", "lay all drawings side by side; draw again what is not of one hand"], "gives": ["drawings"], "after": "rough_film", "reads": ["look", "cast", "facts", "shelf"]}], "crew": {"rule": "first work: one subagent. Second work: one subagent per group of things that belong together (the tree, its leaf, its trunk cut open); all get the look sheet and the sample", "size": "3 to 6", "jobs": []}}, {"id": "animator", "name": "Animator", "kind": "crew", "model": "opus", "reads": ["scene_plan", "cast", "word_times", "channel"], "steps": [{"works": ["place every thing and word; write every move on its word"], "gives": ["layouts"], "after": null}, {"works": ["put the real drawings in; finish moves, arrows, labels and scene changes"], "gives": ["scenes"], "after": "rough_film", "reads": ["layouts", "drawings", "look", "scene_plan", "word_times"]}], "crew": {"rule": "one subagent per run of 4 to 6 neighbouring scenes; each also gets the last scene before its run", "size": "3 to 5", "jobs": []}}, {"id": "film_tool", "name": "Film maker", "kind": "tool", "reads": ["layouts", "voice", "word_times", "look", "plan_faults"], "steps": [{"works": ["render the rough film with grey shapes"], "gives": ["rough_film"], "after": null}, {"works": ["render all scenes over the sound", "take the stills", "measure the layout"], "gives": ["film", "stills", "layout_faults"], "after": null, "reads": ["scenes", "voice", "word_times", "sound_plan", "channel"]}]}, {"id": "sound", "name": "Sound picker", "kind": "one", "model": "sonnet", "reads": ["angle", "layouts", "word_times", "channel"], "steps": [{"works": ["choose the track", "choose the few moves that get a noise"], "gives": ["sound_plan"], "after": "rough_film", "reads": ["angle", "layouts", "word_times", "channel"]}]}, {"id": "reviewer", "name": "Picture reviewer", "kind": "one", "model": "opus", "reads": ["stills", "layout_faults", "scene_plan"], "steps": [{"works": ["say what each still shows, then hold it against the plan"], "gives": ["picture_review"], "after": null}], "finds": "send_back", "back": ["animator", "illustrator", "director"]}, {"id": "export", "name": "Export", "kind": "tool", "reads": ["film", "picture_review", "facts", "sound_plan"], "steps": [{"works": ["write the file, the sources and the credits"], "gives": ["final"], "after": null}]}]}
```

## 12. A first real run on this PC
The conditions: only Claude models (Opus 5.6, Sonnet 5.6); Windows; no voice service; no sound made by anybody.

**What changes in the drawing for this run**
- The **Voice** is replaced by a small tool, "reading pace": it gives every word a second from the text alone. A first
  setting, a guess: 2 words a second, plus 1 second of rest after each line, and no line under 3 seconds.
- The **words of the script appear on the picture**, one line at a time in a fixed strip at the bottom. The Animator
  must keep that strip free. Labels stay short, or there is too much to read.
- The **Sound picker** is switched off. The film is silent.
- The two crews run as one agent each. Eight to ten scenes do not need more.

**What was tried tonight** (a throwaway test in `cache\three kinds\animation 2d\try`, one circle and one word):
the app made and rendered a 3-second video with no voice and no sound; a picture slid to its new place on a named
moment and a label appeared on it. And the Edge browser of this PC turned a drawing written as shapes (SVG) into a
picture with a see-through ground. So the ground under this run holds. Nothing larger was tried.

| Agent | In this run |
|---|---|
| Writer, Fact checker, Director | can work as they are: they read and write text. Their instructions must still be written |
| Researcher | the app cannot search the web. For the test the facts are collected outside the app and given as text with their links; the agent only puts them in order |
| Voice | replaced by the reading pace: **to write** |
| Illustrator | can write the shapes; needs the tool that makes pictures of them: **to write** |
| Animator | can write the layout; needs the tool that lays it in the film: **to write** |
| Film maker | render exists; stand-in shapes, stills by word and measures: **to write** |
| Sound picker | off |
| Picture reviewer | can work, if the stills are given to it as pictures; how the app hands them over is not checked |
| Export | exists |

**What must first be written as code, in this order**
| Part | What it does for the test | Size |
|---|---|---|
| 1. Reading pace | text lines in; a second for every word and line out, set as named moments in the video | small |
| 2. Shapes to picture | one drawing file in; one see-through picture per thing, state and part out, by the Edge browser; and a sheet with all of them side by side | small to medium |
| 3. Layout to film | the layout list in; the app's calls out; grey named shapes where a drawing is not there yet | medium: the largest of the five |
| 4. Stills by word | a picture before and after every change, on sheets named by scene and word | small |
| 5. Layout measures | words outside the picture, over each other, in the strip, too small, too short | small |

**What the app can already draw and move** (from `format/FUNCTIONS.md`): a scene on a plain colour or a large picture;
pictures and texts on it, stuck to each other if wanted; slide, grow, shrink, fade, turn, bounce, pulse; a text that
types itself or counts; pushes, wipes and blends between scenes. **What it cannot:** a line that grows, a shape that
fills up, a change of colour. For the test these are avoided: an arrow pops in as a picture, and a change of colour is
two pictures blending. They are no reason to wait.

**The finished test video.** "Why does ice float?": about 60 seconds, lying (1920 x 1080), 8 to 10 scenes, about 100
words, silent. This subject because its things are simple shapes (a glass, ice, water particles as dots, a lake, a
fish), because the idea itself is a movement (the dots move apart and take more room), and because a wrong picture is
easy to see. About 10 to 12 drawings.

**It is good if:** he can say after one look why ice floats; every line has its own picture and the change falls on
its words; the drawings look made by one hand; no word lies over another. **What it does not test:** the voice, the
sound, the web research, things kept from video to video, and a change of one line that leaves the rest alone.

**The largest risk** is not the code. It is whether a Claude model can write drawings that look good and belong
together. So try part 2 with three drawings first (the glass, the fish, the ice), before anything else is built.
