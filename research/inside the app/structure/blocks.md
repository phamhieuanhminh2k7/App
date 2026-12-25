# Talk Short (form 3): who is inside every box

Made by `blocks_md.py` out of the skill file. 12 boxes are teams, with 67 workers to choose from.

| Work | Agents of it |
|---|---|
| Listener | the only one (code) |
| Editor | the only one (one Opus) |
| Footage | the only one (code) |
| Thing maker, built | the only one (a team) |
| Thing maker, grown | the only one (a team) |
| Thing maker, paper | the only one (a team) |
| Scene, room | the only one (a team) |
| Scene, standing things | the only one (a team) |
| Scene, hanging things | the only one (a team) |
| Scene, space | the only one (a team) |
| Scene, map | the only one (a team) |
| Words, beside the head | the only one (a team) |
| Words, at the collar | the only one (a team) |
| Words, on a page | the only one (a team) |
| Stills | the only one (code) |
| Eye | the only one (a team) |
| Fine edge | the only one (code) |
| Film and sound | the only one (code) |

## Agents that are the only one of their work

### Thing maker, built
Into the box: The plan. Out of it: New things: built.

| Who | Model | One work | Reads | Gives |
|---|---|---|---|---|
| code `todo` | none | made by code | all before it | facts or drawings for the next |
| **Manager** (manager) | Sonnet | You are the MANAGER of the team that draws ONE solid thing for a short film, as a small piece of code. | code `todo` | table `assign`, `orders` |
| code `wants` | none | made by code | all before it | facts or drawings for the next |
| Shape (worker) | Haiku | Your name in this team is "shape". | Manager (of `orders` only its own lines); code `todo` | table `parts` |
| States (worker) | Haiku | Your name in this team is "states". | Manager (of `orders` only its own lines); code `todo`; Shape | table `states`; one worker for each row of `for_states` from code `wants`, none when it is empty |
| Surface (worker) | Haiku | Your name in this team is "surface". | Manager (of `orders` only its own lines); Shape | table `surfaces` |
| Builder (worker) | Haiku | Your name in this team is "builder". | Shape; Surface; States | a text; one worker for each row of `new` from code `todo`, none when it is empty |
| **Reviewer** (reviewer) | Sonnet | You see it as the film's light shows it. | code `todo`; Shape; pictures | table `faults`; faults go back to the one named in `to` |

### Thing maker, grown
Into the box: The plan. Out of it: New things: grown.

| Who | Model | One work | Reads | Gives |
|---|---|---|---|---|
| code `todo` | none | made by code | all before it | facts or drawings for the next |
| **Manager** (manager) | Sonnet | You are the MANAGER of the team that draws ONE solid thing for a short film, as a small piece of code. | code `todo` | table `assign`, `orders` |
| code `wants` | none | made by code | all before it | facts or drawings for the next |
| Shape (worker) | Haiku | Your name in this team is "shape". | Manager (of `orders` only its own lines); code `todo` | table `parts` |
| States (worker) | Haiku | Your name in this team is "states". | Manager (of `orders` only its own lines); code `todo`; Shape | table `states`; one worker for each row of `for_states` from code `wants`, none when it is empty |
| Surface (worker) | Haiku | Your name in this team is "surface". | Manager (of `orders` only its own lines); Shape | table `surfaces` |
| Builder (worker) | Haiku | Your name in this team is "builder". | Shape; Surface; States | a text; one worker for each row of `new` from code `todo`, none when it is empty |
| **Reviewer** (reviewer) | Sonnet | You see it as the film's light shows it. | code `todo`; Shape; pictures | table `faults`; faults go back to the one named in `to` |

### Thing maker, paper
Into the box: The plan. Out of it: New things: paper.

| Who | Model | One work | Reads | Gives |
|---|---|---|---|---|
| code `todo` | none | made by code | all before it | facts or drawings for the next |
| **Manager** (manager) | Sonnet | You are the MANAGER of the team that draws ONE solid thing for a short film, as a small piece of code. | code `todo` | table `assign`, `orders` |
| code `wants` | none | made by code | all before it | facts or drawings for the next |
| Shape (worker) | Haiku | Your name in this team is "shape". | Manager (of `orders` only its own lines); code `todo` | table `parts` |
| States (worker) | Haiku | Your name in this team is "states". | Manager (of `orders` only its own lines); code `todo`; Shape | table `states`; one worker for each row of `for_states` from code `wants`, none when it is empty |
| Surface (worker) | Haiku | Your name in this team is "surface". | Manager (of `orders` only its own lines); Shape | table `surfaces` |
| Builder (worker) | Haiku | Your name in this team is "builder". | Shape; Surface; States | a text; one worker for each row of `new` from code `todo`, none when it is empty |
| **Reviewer** (reviewer) | Sonnet | You see it as the film's light shows it. | code `todo`; Shape; pictures | table `faults`; faults go back to the one named in `to` |

### Scene, room
Into the box: The plan, The footage of the short, New things: built, New things: grown, New things: paper. Out of it: Scene, room: what stands where.

| Who | Model | One work | Reads | Gives |
|---|---|---|---|---|
| code `brief` | none | made by code | all before it | facts or drawings for the next |
| **Manager** (manager) | Sonnet | You are the MANAGER of the team that builds everything seen in a short film beside the running words. | code `brief` | table `assign`, `cast`, `labels`, `orders` |
| code `facts` | none | made by code | all before it | facts or drawings for the next |
| code `wants` | none | made by code | all before it | facts or drawings for the next |
| Things beside him (worker) | Haiku | Your name in this team is "beside_him". | Manager (of `orders` only its own lines); code `facts` | table `grounds`, `places`; one worker for each row of `for_beside_him` from code `wants`, none when it is empty |
| Weight (worker) | Haiku | Your name in this team is "landing". | Manager (of `orders` only its own lines); code `facts`; Things beside him | table `acts`; one worker for each row of `for_landing` from code `wants`, none when it is empty |
| Swing and growth (worker) | Haiku | Your name in this team is "swinging". | Manager (of `orders` only its own lines); code `facts`; Things beside him | table `acts`; one worker for each row of `for_swinging` from code `wants`, none when it is empty |
| Weightless (worker) | Haiku | Your name in this team is "weightless". | Manager (of `orders` only its own lines); code `facts`; Things beside him | table `acts`; one worker for each row of `for_weightless` from code `wants`, none when it is empty |
| Lines that draw themselves (worker) | Haiku | Your name in this team is "drawing_on". | Manager (of `orders` only its own lines); code `facts`; Things beside him | table `acts`; one worker for each row of `for_drawing_on` from code `wants`, none when it is empty |
| Camera (worker) | Haiku | Your name in this team is "camera". | Manager (of `orders` only its own lines); code `facts`; Things beside him | table `cams`; one worker for each row of `for_camera` from code `wants`, none when it is empty |
| Framing (worker) | Haiku | Your name in this team is "framing". | Manager (of `orders` only its own lines); code `facts` | table `persons`; one worker for each row of `for_framing` from code `wants`, none when it is empty |
| Big word behind him (worker) | Haiku | Your name in this team is "behind_head". | Manager (of `orders` only its own lines); code `facts`; Things beside him | table `bigs`; one worker for each row of `for_behind_head` from code `wants`, none when it is empty |
| Labels (worker) | Haiku | Your name in this team is "labels". | Manager (of `orders` only its own lines); code `facts`; Things beside him | table `texts`, `marks`; one worker for each row of `for_labels` from code `wants`, none when it is empty |
| Passages (worker) | Haiku | Your name in this team is "passages". | Manager (of `orders` only its own lines); code `facts` | table `ways`; one worker for each row of `for_passages` from code `wants`, none when it is empty |
| code `seen` | none | made by code | all before it | facts or drawings for the next |
| **Reviewer** (reviewer) | Sonnet | You are the REVIEWER of the team that built these moments, and you have the only eyes in it. | code `brief`; code `seen`; pictures | table `faults`; faults go back to the one named in `to` |

### Scene, standing things
Into the box: The plan, The footage of the short, New things: built, New things: grown, New things: paper. Out of it: Scene, standing things: what stands where.

| Who | Model | One work | Reads | Gives |
|---|---|---|---|---|
| code `brief` | none | made by code | all before it | facts or drawings for the next |
| **Manager** (manager) | Sonnet | You are the MANAGER of the team that builds everything seen in a short film beside the running words. | code `brief` | table `assign`, `cast`, `labels`, `orders` |
| code `facts` | none | made by code | all before it | facts or drawings for the next |
| code `wants` | none | made by code | all before it | facts or drawings for the next |
| Standing things (worker) | Haiku | Your name in this team is "standing". | Manager (of `orders` only its own lines); code `facts` | table `grounds`, `places`; one worker for each row of `for_standing` from code `wants`, none when it is empty |
| Weight (worker) | Haiku | Your name in this team is "landing". | Manager (of `orders` only its own lines); code `facts`; Standing things | table `acts`; one worker for each row of `for_landing` from code `wants`, none when it is empty |
| Weightless (worker) | Haiku | Your name in this team is "weightless". | Manager (of `orders` only its own lines); code `facts`; Standing things | table `acts`; one worker for each row of `for_weightless` from code `wants`, none when it is empty |
| Swing and growth (worker) | Haiku | Your name in this team is "swinging". | Manager (of `orders` only its own lines); code `facts`; Standing things | table `acts`; one worker for each row of `for_swinging` from code `wants`, none when it is empty |
| Camera (worker) | Haiku | Your name in this team is "camera". | Manager (of `orders` only its own lines); code `facts`; Standing things | table `cams`; one worker for each row of `for_camera` from code `wants`, none when it is empty |
| Person on the page (worker) | Haiku | Your name in this team is "on_page". | Manager (of `orders` only its own lines); code `facts` | table `persons`; one worker for each row of `for_on_page` from code `wants`, none when it is empty |
| Big word on paper (worker) | Haiku | Your name in this team is "on_paper". | Manager (of `orders` only its own lines); code `facts`; Standing things | table `bigs`; one worker for each row of `for_on_paper` from code `wants`, none when it is empty |
| Labels (worker) | Haiku | Your name in this team is "labels". | Manager (of `orders` only its own lines); code `facts`; Standing things | table `texts`, `marks`; one worker for each row of `for_labels` from code `wants`, none when it is empty |
| Passages (worker) | Haiku | Your name in this team is "passages". | Manager (of `orders` only its own lines); code `facts` | table `ways`; one worker for each row of `for_passages` from code `wants`, none when it is empty |
| code `seen` | none | made by code | all before it | facts or drawings for the next |
| **Reviewer** (reviewer) | Sonnet | You are the REVIEWER of the team that built these moments, and you have the only eyes in it. | code `brief`; code `seen`; pictures | table `faults`; faults go back to the one named in `to` |

### Scene, hanging things
Into the box: The plan, The footage of the short, New things: built, New things: grown, New things: paper. Out of it: Scene, hanging things: what stands where.

| Who | Model | One work | Reads | Gives |
|---|---|---|---|---|
| code `brief` | none | made by code | all before it | facts or drawings for the next |
| **Manager** (manager) | Sonnet | You are the MANAGER of the team that builds everything seen in a short film beside the running words. | code `brief` | table `assign`, `cast`, `labels`, `orders` |
| code `facts` | none | made by code | all before it | facts or drawings for the next |
| code `wants` | none | made by code | all before it | facts or drawings for the next |
| Hanging things (worker) | Haiku | Your name in this team is "hanging". | Manager (of `orders` only its own lines); code `facts` | table `grounds`, `places`; one worker for each row of `for_hanging` from code `wants`, none when it is empty |
| Swing and growth (worker) | Haiku | Your name in this team is "swinging". | Manager (of `orders` only its own lines); code `facts`; Hanging things | table `acts`; one worker for each row of `for_swinging` from code `wants`, none when it is empty |
| Weight (worker) | Haiku | Your name in this team is "landing". | Manager (of `orders` only its own lines); code `facts`; Hanging things | table `acts`; one worker for each row of `for_landing` from code `wants`, none when it is empty |
| Weightless (worker) | Haiku | Your name in this team is "weightless". | Manager (of `orders` only its own lines); code `facts`; Hanging things | table `acts`; one worker for each row of `for_weightless` from code `wants`, none when it is empty |
| Camera (worker) | Haiku | Your name in this team is "camera". | Manager (of `orders` only its own lines); code `facts`; Hanging things | table `cams`; one worker for each row of `for_camera` from code `wants`, none when it is empty |
| Person on the page (worker) | Haiku | Your name in this team is "on_page". | Manager (of `orders` only its own lines); code `facts` | table `persons`; one worker for each row of `for_on_page` from code `wants`, none when it is empty |
| Big word on paper (worker) | Haiku | Your name in this team is "on_paper". | Manager (of `orders` only its own lines); code `facts`; Hanging things | table `bigs`; one worker for each row of `for_on_paper` from code `wants`, none when it is empty |
| Labels (worker) | Haiku | Your name in this team is "labels". | Manager (of `orders` only its own lines); code `facts`; Hanging things | table `texts`, `marks`; one worker for each row of `for_labels` from code `wants`, none when it is empty |
| Passages (worker) | Haiku | Your name in this team is "passages". | Manager (of `orders` only its own lines); code `facts` | table `ways`; one worker for each row of `for_passages` from code `wants`, none when it is empty |
| code `seen` | none | made by code | all before it | facts or drawings for the next |
| **Reviewer** (reviewer) | Sonnet | You are the REVIEWER of the team that built these moments, and you have the only eyes in it. | code `brief`; code `seen`; pictures | table `faults`; faults go back to the one named in `to` |

### Scene, space
Into the box: The plan, The footage of the short, New things: built, New things: grown, New things: paper. Out of it: Scene, space: what stands where.

| Who | Model | One work | Reads | Gives |
|---|---|---|---|---|
| code `brief` | none | made by code | all before it | facts or drawings for the next |
| **Manager** (manager) | Sonnet | You are the MANAGER of the team that builds everything seen in a short film beside the running words. | code `brief` | table `assign`, `cast`, `labels`, `orders` |
| code `facts` | none | made by code | all before it | facts or drawings for the next |
| code `wants` | none | made by code | all before it | facts or drawings for the next |
| Floating things (worker) | Haiku | Your name in this team is "afloat". | Manager (of `orders` only its own lines); code `facts` | table `grounds`, `places`; one worker for each row of `for_afloat` from code `wants`, none when it is empty |
| Weightless (worker) | Haiku | Your name in this team is "weightless". | Manager (of `orders` only its own lines); code `facts`; Floating things | table `acts`; one worker for each row of `for_weightless` from code `wants`, none when it is empty |
| Lines that draw themselves (worker) | Haiku | Your name in this team is "drawing_on". | Manager (of `orders` only its own lines); code `facts`; Floating things | table `acts`; one worker for each row of `for_drawing_on` from code `wants`, none when it is empty |
| Weight (worker) | Haiku | Your name in this team is "landing". | Manager (of `orders` only its own lines); code `facts`; Floating things | table `acts`; one worker for each row of `for_landing` from code `wants`, none when it is empty |
| Camera (worker) | Haiku | Your name in this team is "camera". | Manager (of `orders` only its own lines); code `facts`; Floating things | table `cams`; one worker for each row of `for_camera` from code `wants`, none when it is empty |
| Person on the page (worker) | Haiku | Your name in this team is "on_page". | Manager (of `orders` only its own lines); code `facts` | table `persons`; one worker for each row of `for_on_page` from code `wants`, none when it is empty |
| Big word in the night (worker) | Haiku | Your name in this team is "in_night". | Manager (of `orders` only its own lines); code `facts`; Floating things | table `bigs`; one worker for each row of `for_in_night` from code `wants`, none when it is empty |
| Labels (worker) | Haiku | Your name in this team is "labels". | Manager (of `orders` only its own lines); code `facts`; Floating things | table `texts`, `marks`; one worker for each row of `for_labels` from code `wants`, none when it is empty |
| Passages (worker) | Haiku | Your name in this team is "passages". | Manager (of `orders` only its own lines); code `facts` | table `ways`; one worker for each row of `for_passages` from code `wants`, none when it is empty |
| code `seen` | none | made by code | all before it | facts or drawings for the next |
| **Reviewer** (reviewer) | Sonnet | You are the REVIEWER of the team that built these moments, and you have the only eyes in it. | code `brief`; code `seen`; pictures | table `faults`; faults go back to the one named in `to` |

### Scene, map
Into the box: The plan, The footage of the short, New things: built, New things: grown, New things: paper. Out of it: Scene, map: what stands where.

| Who | Model | One work | Reads | Gives |
|---|---|---|---|---|
| code `brief` | none | made by code | all before it | facts or drawings for the next |
| **Manager** (manager) | Sonnet | You are the MANAGER of the team that builds everything seen in a short film beside the running words. | code `brief` | table `assign`, `cast`, `labels`, `orders` |
| code `facts` | none | made by code | all before it | facts or drawings for the next |
| code `wants` | none | made by code | all before it | facts or drawings for the next |
| Map (worker) | Haiku | Your name in this team is "on_map". | Manager (of `orders` only its own lines); code `facts` | table `grounds`, `places`; one worker for each row of `for_on_map` from code `wants`, none when it is empty |
| Lines that draw themselves (worker) | Haiku | Your name in this team is "drawing_on". | Manager (of `orders` only its own lines); code `facts`; Map | table `acts`; one worker for each row of `for_drawing_on` from code `wants`, none when it is empty |
| Weight (worker) | Haiku | Your name in this team is "landing". | Manager (of `orders` only its own lines); code `facts`; Map | table `acts`; one worker for each row of `for_landing` from code `wants`, none when it is empty |
| Camera (worker) | Haiku | Your name in this team is "camera". | Manager (of `orders` only its own lines); code `facts`; Map | table `cams`; one worker for each row of `for_camera` from code `wants`, none when it is empty |
| Person on the page (worker) | Haiku | Your name in this team is "on_page". | Manager (of `orders` only its own lines); code `facts` | table `persons`; one worker for each row of `for_on_page` from code `wants`, none when it is empty |
| Big word on paper (worker) | Haiku | Your name in this team is "on_paper". | Manager (of `orders` only its own lines); code `facts`; Map | table `bigs`; one worker for each row of `for_on_paper` from code `wants`, none when it is empty |
| Labels (worker) | Haiku | Your name in this team is "labels". | Manager (of `orders` only its own lines); code `facts`; Map | table `texts`, `marks`; one worker for each row of `for_labels` from code `wants`, none when it is empty |
| Passages (worker) | Haiku | Your name in this team is "passages". | Manager (of `orders` only its own lines); code `facts` | table `ways`; one worker for each row of `for_passages` from code `wants`, none when it is empty |
| code `seen` | none | made by code | all before it | facts or drawings for the next |
| **Reviewer** (reviewer) | Sonnet | You are the REVIEWER of the team that built these moments, and you have the only eyes in it. | code `brief`; code `seen`; pictures | table `faults`; faults go back to the one named in `to` |

### Words, beside the head
Into the box: The plan, The footage of the short, Scene, room: what stands where, Scene, standing things: what stands where, Scene, hanging things: what stands where, Scene, space: what stands where, Scene, map: what stands where. Out of it: Words, beside the head: where they stand.

| Who | Model | One work | Reads | Gives |
|---|---|---|---|---|
| code `brief` | none | made by code | all before it | facts or drawings for the next |
| **Manager** (manager) | Sonnet | You are the MANAGER of the two workers who set the running words of a short film: the words as they are spoken, a few at a time, where nothing else stands. | code `brief` | table `orders` |
| code `facts` | none | made by code | all before it | facts or drawings for the next |
| Lines (worker) | Haiku | Your name in this team is "lines". | Manager (of `orders` only its own lines); code `facts` | table `lines` |
| Places of the words (worker) | Haiku | Your name in this team is "spots". | Manager (of `orders` only its own lines); code `facts`; Lines; pictures | table `spots` |
| code `wants` | none | made by code | all before it | facts or drawings for the next |
| code `seen` | none | made by code | all before it | facts or drawings for the next |

No reviewer: code measures every line of words against every face, thing, edge and big word, names the exact fault to the worker, and moves in what reaches over the edge; the Eye sees the finished stills anyway.

### Words, at the collar
Into the box: The plan, The footage of the short, Scene, room: what stands where, Scene, standing things: what stands where, Scene, hanging things: what stands where, Scene, space: what stands where, Scene, map: what stands where. Out of it: Words, at the collar: where they stand.

| Who | Model | One work | Reads | Gives |
|---|---|---|---|---|
| code `brief` | none | made by code | all before it | facts or drawings for the next |
| **Manager** (manager) | Sonnet | You are the MANAGER of the two workers who set the running words of a short film: the words as they are spoken, a few at a time, where nothing else stands. | code `brief` | table `orders` |
| code `facts` | none | made by code | all before it | facts or drawings for the next |
| Lines (worker) | Haiku | Your name in this team is "lines". | Manager (of `orders` only its own lines); code `facts` | table `lines` |
| Places of the words (worker) | Haiku | Your name in this team is "spots". | Manager (of `orders` only its own lines); code `facts`; Lines; pictures | table `spots` |
| code `wants` | none | made by code | all before it | facts or drawings for the next |
| code `seen` | none | made by code | all before it | facts or drawings for the next |

No reviewer: code measures every line of words against every face, thing, edge and big word, names the exact fault to the worker, and moves in what reaches over the edge; the Eye sees the finished stills anyway.

### Words, on a page
Into the box: The plan, The footage of the short, Scene, room: what stands where, Scene, standing things: what stands where, Scene, hanging things: what stands where, Scene, space: what stands where, Scene, map: what stands where. Out of it: Words, on a page: where they stand.

| Who | Model | One work | Reads | Gives |
|---|---|---|---|---|
| code `brief` | none | made by code | all before it | facts or drawings for the next |
| **Manager** (manager) | Sonnet | You are the MANAGER of the two workers who set the running words of a short film: the words as they are spoken, a few at a time, where nothing else stands. | code `brief` | table `orders` |
| code `facts` | none | made by code | all before it | facts or drawings for the next |
| Lines (worker) | Haiku | Your name in this team is "lines". | Manager (of `orders` only its own lines); code `facts` | table `lines` |
| Places of the words (worker) | Haiku | Your name in this team is "spots". | Manager (of `orders` only its own lines); code `facts`; Lines; pictures | table `spots` |
| code `wants` | none | made by code | all before it | facts or drawings for the next |
| code `seen` | none | made by code | all before it | facts or drawings for the next |

No reviewer: code measures every line of words against every face, thing, edge and big word, names the exact fault to the worker, and moves in what reaches over the edge; the Eye sees the finished stills anyway.

### Eye
Into the box: The plan, The stills. Out of it: What the Eye found.

| Who | Model | One work | Reads | Gives |
|---|---|---|---|---|
| code `brief` | none | made by code | all before it | facts or drawings for the next |
| **Manager** (manager) | Sonnet | You are the MANAGER of four pairs of eyes that look at a finished short for the first time. | code `brief` | table `assign`, `orders` |
| code `wants` | none | made by code | all before it | facts or drawings for the next |
| Eye for the story (worker) | Haiku | Your name in this team is "look_story". | Manager (of `orders` only its own lines); pictures | table `finds`; one worker for each row of `for_look_story` from code `wants`, none when it is empty |
| Eye for the things (worker) | Haiku | Your name in this team is "look_things". | Manager (of `orders` only its own lines); pictures | table `finds`; one worker for each row of `for_look_things` from code `wants`, none when it is empty |
| Eye for the letters (worker) | Haiku | Your name in this team is "look_letters". | Manager (of `orders` only its own lines); pictures | table `finds`; one worker for each row of `for_look_letters` from code `wants`, none when it is empty |
| Eye for the people (worker) | Haiku | Your name in this team is "look_person". | Manager (of `orders` only its own lines); pictures | table `finds`; one worker for each row of `for_look_person` from code `wants`, none when it is empty |
| **Reviewer** (reviewer) | Sonnet | Four pairs of eyes looked at a finished short; you get what they named, what code measured, the plan, and the sheets of the moments they named. | code `brief`; Eye for the story; Eye for the things; Eye for the letters; Eye for the people; pictures | table `faults` |
| code `route` | none | made by code | all before it | facts or drawings for the next |
