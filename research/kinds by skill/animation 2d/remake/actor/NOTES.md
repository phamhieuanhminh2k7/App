# Actor: the tree is the star

Judged by stills, rows of close pictures and frames of the finished mp4. Nobody has seen it move. Silent, estimated times.

**Good.** The story shows on one body: orange, bald, sugar in the belly, buds, green. Winter as a cloud with a face gives an enemy; the end answers the first second. Strongest: the cell sucked dry (22-26 s), the bald tree and the giant glass (30-32), the bud as a bag (46), R.I.P. (50).

**Weak**
- Scenes 3, 4, 5, 9 all look into the belly.
- The torn thread (20.3 s) shows only two or three drops: the window is small. Better: a dive.
- "Wax" is not clear without the voice.
- Falling leaves hide the face for half a second (30.5); the bag crosses the subtitles (46.2).
- The roots do not quite join the trunk.

**What the kit could not do:** a tree that bends, stretches and prepares. My `hero` in `parts.js` takes a list of poses, each with its second; `act` first moves a little the other way. Also useful: `shirt` (doors in a body), `winter`, `shed`, `cellGuy`, `rootWay`.

**Faults of the kit**
- `line` and `shape` draw nothing, silently, when a number is broken. Repair: the test that `at` has, also in `line` and `trace`.
- Blinks fall on the moment that matters (snap, freeze). `blink: false` is missing on the card.
- `outdoors`: a sun rising behind the hills must be clipped by hand along `ridge(1085, 190, 2.1)`.
- `check` calls a turning dog a jump and a board flying in "words at the edge". Its 12 lines were read and left.

**Wrong turns**
1. Arms vanished without an error: I tested `v.at`, which every list has. Seen at the first look; one round. *Type:* a test that is always true, a failure without a voice. *Prevents:* broken numbers must complain.
2. `at("leaves,")` took line 3, not 8, though the findings warn of it: a comma does not make another word. *Type:* a known trap believed avoided. *Prevents:* always the line number.
3. Hands over the mouth in several poses. Seen on the sheets; two rounds. *Type:* an end place chosen without its surroundings. *Prevents:* a sheet of poses first; I skipped it.
4. A page turn covered "dry", the payoff. *Type:* ornament over the result. *Prevents:* half a second of rest after a payoff.
