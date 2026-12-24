# STORY FORM: the story as one table, finished before anything is drawn
Written first, by the leader's story call, as ONE JSON (`story.json`). `check_story.py` runs STORY CHECKS on it. Until it says STORY HOLDS, no plan, worker or piece starts. A valid filled table is `story example.json`: copy the FORM, never its people, thing, secret or order.

**How to think it out, in this order:** the secret and the deed, with room and beat; who could have done it; two or three clues that leave only one of them; the harmless person who fits all but one clue; who sees which clue; the votes that follow; the ending the numbers give. Then the walks that bring everybody where they must be, then the captions.

## The parts
| part | fields |
|---|---|
| `people` (4 to 6) | id, name (2 to 4 letters), colour, `wears` (cap, scarf, bag, flower; each worn by two or more where a piece is left), want (what this person is after, at most 6 words) |
| `things` | id, name, room where it stands at the start |
| `secret` | question (the ONE fact the viewer must work out), culprit, deed (event id), told: start / middle / end, told_at (event id) |
| `events` | id, beat, kind, who [ids], room, cause, caption, hidden; and where the kind needs it: path, thing, to, clue, lie, round |
| `clues` (2 to 4) | id, kind, event (where it is seen), room, who, what, seen_by [ids], leaves [ids] |
| `false_trail` | on (the harmless person), clues [ids], true_reason (event id), undone_by (clue id) |
| `votes` | id, round, after (event id), voter, for (id or null), because [clue ids] or "hides" |
| `ending` | kind, left [ids] |

**Beat**: events with the same beat happen at once. A walk takes one beat and passes at most three doors; `path` lists every room. Everybody stands in the meeting room before beat 1.
**caption**: at most 48 letters, or "" for an event that is only seen or not shown. 12 to 18 captions, votes counted. A vote's caption is written by code ("NAME: NAME.").
**hidden**: true when the viewer may not see it yet. It then has no caption, and nothing else is shown in that room at that beat.
**cause**: an earlier event's id, or `want <person id>`, or `start` for the first standing only. Light goes out and comes back only because a hand was at the switch (`switch`).

## Event kinds (closed: each can be drawn)
stand, walk, work, switch, take, put, attack, light out, light back, find, alarm, claim, thrown out, nobody goes, unmask, end.

## Clue kinds (closed: each is a PICTURE, never a sentence)
| kind | the picture | whom it leaves (code works it out) |
|---|---|---|
| seen elsewhere | `who` in another room at the very beat of the deed | everybody but `who` |
| piece left | a cap, a bit of scarf, a bag strap or a petal on the floor of the deed's room | all who wear that sort |
| thing left | a thing lying where it does not belong | all who had it in hand |
| thing carried | `who` walks with the thing in hand | everybody; points at `who` |
| seen near | `who` beside the thing or the place | everybody; points at `who` |
| empty place | dashed outline where the thing stood | everybody; says only that and since when |

`leaves` is written by the leader and worked out again by code: if the two differ, the leader misread his own clue. A `claim` is never a clue: it only passes on a clue already shown (`clue`: its id). A lie (`lie`: true) is told by the culprit only.

## A wrong suspicion that is still reasonable
- `false_trail` records it: this person really fits those clues (they point at him, or leave him among few); `true_reason` is the harmless event that explains it; `undone_by` is the clue that clears him.
- The viewer sees `undone_by`; the voters may not have. That difference, held in `seen_by`, is what makes the error fair and lets the viewer be ahead of them.
- `because` in a vote may name only clues the voter SAW or HEARD in a claim before the vote. The person voted for must still be possible after everything that voter knows. A wrong vote is thus right reasoning on too few clues, never stupidity.
- The culprit writes "hides": he may follow only a suspicion somebody else has already spoken.

## Ending kinds
culprit out | culprit equals others (he and one more) | culprit gets away (more are left) | thing back | nobody knows.

If the secret is told at the start, the clues stay: they are what the others COULD have put together, and did not.
