# Gaps in the skill (trial B, silent drawn story)
Start 20:51:12, end 20:55:22.

## It did not tell me
1. **A silent reference has no form for the spine.** Section 1.9 is two lines, but section 5 starts with "cut the script into numbered units", section 7 has anchors as word numbers, section 8 begins with "every word of the script". I had to replace all three. Change: a short section "No spoken words": unit = one moment (one caption, one act); anchors = named moments (arrive, hit, caption); seconds = the longest of reading, walking and acting time; checks of words apply to captions.
2. **A kind whose video is a STORY.** The decisions that carry it are cause, who knows what, who is where, what is true. Nothing in the skill asks for them. Change: in section 1 add "who knows what, and when does the viewer know more"; in section 5 a tool that replays the world and refuses impossible plans.
3. **Where the subject ends and the kind begins.** "Never put the reference's subject in the catalogue", but here secret, deed and vote ARE the kind. I kept those and dropped names, rooms, the word for the villain. Change: "subject = names, places, things, values. What every video of the kind must have may stay, in general words."
4. **Reading size.** Stills are 216 pixels wide. No word on enlarging them. Change: "enlarge 8 to 10 stills once; measure on the originals".
5. **What if a scene is only code and a drawing?** Section 4 calls everything on screen an agent; section 5 has agents as model calls. In this kind most catalogue lines need no model after the leader. I had to decide that catalogue line = scene, agent = who fills a table. Change: say that a catalogue line may be a piece run by code, and that such lines get no entry in `flow.json`.
6. **How the leader gets catalogue, sheet and look.** They are files, but `resources` has only variable or made. I pasted them into the leader's instructions by a script. Change: say so, or add type `fixed`.
7. **The repair round has no form in `flow.json`**: who gets the fault, how often, what stands if it fails twice. I wrote it as text of the check tool. Change: a field such as `repair: {to: [ids], times: 1}`, or state that text is enough.
8. **Agents that work on every video** (caption writer, camera) are not something the leader calls. No place for them in the catalogue. I added a line "never call".
9. **Pieces listed but not drawn yet.** If they stand in the catalogue the leader calls them. I set them apart as "do not call".
10. **A look-alike of a known game.** Section 11 forbids pictures, logo, face, but not a known character design. Change: "nor the design of a known character; draw your own".
11. **Paper test.** Nothing between "written" and "filmed". Writing the reference as lines of the plan took a minute and showed a missing state change and that Vote board could not follow itself. Change: add it to section 10 as step 0, kept in DESIGN.md only.

## Wrong
12. **"No still stretch longer than the reference's longest"** copies the reference's weakness: here 7.4 s of a standing board. Change: "than the reference's usual one, and 3 s at most unless the hold is a KEY row". More general: nothing tells the designer to write down what the reference does BADLY. Add one line to section 1.
13. **Section 0 order**: `DESIGN.md` is last in the table, but the decision table has to exist before the catalogue. Change: say "think 1 to 4 first, write in this order", or put the decision table first.
14. **"One pass, the first result needs 1 to 4"**: `SHEET.txt` is fifth, though the leader cannot plan well without it. It should belong to the first result (the strong leader too).

## Unclear
15. `code / rule / choices / leader / eyes`, "the FIRST that holds": many rows are decided by the leader and carried out by code (the end that follows from the count). Allow two seats: decides / carries out.
16. The table's yardstick: rows or decisions? "341 decisions" against "30 rows has not looked". I made 56 rows with a count column. Change: name both numbers wanted.
17. `takes over / leaves`: is "same as before" allowed, are several states allowed? I used both.
18. "Section 2: one question" has no answer when no list is given and all else is closed; fine, but say it in one line at the top.
19. Free font: named by eye. No test given. Change: "name it as a guess; the piece's writer lays both side by side".

## Cost time for nothing
20. Marks with sources in every line: I cannot open those files here, they lengthen the reading. Put them in one list at the end.
21. Section 10 cannot be done by the designer alone (needs the tools and pieces). Say who does it.
22. The closed form of `flow.json` is given in one dense line; an example file of 20 lines beside the skill would have been faster. A small checker (every read is made before, nothing made twice, no word of the reference in the files) should come with the skill: I wrote one in a few lines.

Start 20:51:12, end 20:55:22.
