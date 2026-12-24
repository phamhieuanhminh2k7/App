# STORY CHECKS: run by `check_story.py` on the story table and `map.json` alone, no model
Each fault is one line with its number; the list goes back to the leader, two repairs at most, then a new secret.
| n | check |
|---|---|
| S1 | every kind, room, person, garment and ending is from the closed lists |
| S2 | events stand in the order of their beats |
| S3 | nobody does two things in a beat; a walk starts where the person is, uses doors, at most three; a person acts only in the room he is in; so is the attacked one |
| S4 | the lost do nothing any more |
| S5 | a thing is taken where it lies and put down by the hand that holds it |
| S6 | a hidden event has no caption, and nothing is shown in its room at that beat |
| S7 | every event has a cause: an earlier event, or the wish of somebody in it |
| S8 | light goes and returns only by an earlier hand at the switch |
| S9 | the culprit does the deed |
| S10 | a clue hangs on an event the viewer sees, before the secret is told (unless told at the start) |
| S11 | a clue is seen only by somebody alive, in or passing through that room at that beat, with the light on |
| S12 | the picture is true: the person is there; an alibi is at the beat of the deed and in another room; a piece or thing left lies there after the deed and can be the culprit's |
| S13 | `leaves` equals what code works out from the picture |
| S14 | all clues together leave exactly the culprit; no single clue does |
| S15 | the false trail leads to a harmless person, has a harmless cause, and one clue clears him |
| S16 | one vote a person a round, by the living, for the living, not for oneself |
| S17 | each reason was seen or heard before the vote and leads to the person voted for; a claim is spoken by one who saw the clue; only the culprit lies or hides |
| S18 | nobody votes for a person he knows is cleared; nobody abstains who knows enough |
| S19 | everybody living has voted; the one sent off has the most votes; a tie or most for nobody sends off nobody |
| S20 | those left are start minus lost; the ending follows from the numbers and from where the thing is; 12 to 18 captions, 48 letters at most |

Tried in `scratch/make_example.py`: the example holds; 22 stories broken on purpose were all refused. Not tried on a story a model wrote.
What it cannot see: whether the story is interesting, whether a caption says the same as its event, whether two clues can be told apart when drawn. The first is for the user; the second goes to the reviewer; the third to the frame check below.

## The frames against the table (after the build, before the film)
The pieces mark what they draw: `clue:<id>` with kind, room, who or what, box, opacity; every person with id, room and state. Code compares each frame's marks with the replayed table:
| n | check |
|---|---|
| F1 | every clue id is marked, in its room, on its event, with its own kind and person or thing |
| F2 | it stays visible 1.5 s in one stretch, opacity 1, whole inside the frame, its box at least 90 px each way |
| F3 | nothing drawn above it covers more than a tenth: caption, name tag, bar, person, dimness |
| F4 | TRUE PIXELS: the same frame is drawn once without the clue; at least a third of the box's pixels must differ clearly. A mark without a picture fails here |
| F5 | every person is in the room and state the replay says, at every beat; the lost lie, or are gone |
| F6 | nothing of a `hidden` event is marked or drawn before `told_at`; nor a clue the table does not have |
| F7 | counts on the list equal the votes so far; those crossed out equal the lost |
| F8 | BLIND LOOK: one still a clue, without its caption, to a cheap model with two closed questions (which kind of picture is ringed or central; which person or thing). Its answer must equal the table; it never sees the table |
A clue that fails F1 to F4 is drawn again; one that fails F8 twice goes back as another clue kind, and the story is checked again.
