# RUN (fresh agent, Sonnet 5.6). Start 22:17:43, end 22:20:41. Model dollars: 0 (no role_run calls).
## Order opened, and why
1 designer (a reference, "videos like this"). 2 words-on-screen (designer 2: picture = huge words + drawn things). 3 orchestrator (sheet, plan form). 4 role-workflow (worker texts).
5 THE FLOOR, THE TOOL, check_design.py, measure.py (tools). 6 fix-note, find-resource: first 30 lines only, for files in/out. No `drawer` to open.
## Unsure which skill, or what came next
- "what the designer skill has you write first": section 0 "write the files in this order" lists flow.json third; section 10 says "LOOK, CATALOGUE, SHEET, design.json; the reference as plan lines; the cold text; THEN flow.json". Followed section 10, stopped before the cold text.
- designer: "A new or changing kind is designed by the strongest model". I am Sonnet and was not told to stop. Followed the task.
- role-workflow: "You hold ONE job (a Sonnet). You write checks and orders". But designer 5: "`instructions`, `common` and each `text` are written out in full", and the floor calls Haiku itself. Who opens role-workflow, and when, is not said.
- designer says "a worker's job is written by `role-workflow`" (a skill cannot write); read as: follow it when writing the texts.
## Two skills disagreeing
- words-on-screen's agent table (Screen cutter, Reader, Layout, Colour, Motion, Shapes...) vs designer 4: "Where every ability is code, the only agents are the leader and the writers of words and leftover choices". Took designer.
- role-workflow 0: "4 Haiku roles + Sonnet manager looked best" (words on screen) vs words-on-screen: Haiku agents, reviewers, no manager.
- Who draws the carried thing, and how often: words-on-screen "Drawn once by Sonnet" and "Drawer | all new drawings of the video ... skill `drawer`"; designer 7 "A PIECE belongs to the KIND ... written ONCE" / "A DRAWING belongs to a SUBJECT ... per video"; the floor's `draw` is "once per kind" and has no per-video drawing step.
- orchestrator 4 wants a full order for a new drawing (build, states, words); orchestrator 6 and designer 5: one plan form, "Write NOTHING code does not read". No line in the form holds that order.
- designer 4: "A piece not drawn yet stands in the list marked `not drawn`"; check_design then fails the reference's plan lines ("not drawn yet"), and at design time nothing is drawn. I did not mark them.
- words-on-screen: "A name on a drawing never repeats a spoken word of that screen"; the reference does (tag FINGERNAIL, 3.5 s), designer 8 says a check the reference breaks on purpose gets an exception. Kept the words rule.
## Said to be there and was not
- Skill `drawer`: named by designer, words-on-screen, orchestrator, role-workflow; not in .claude/skills. The largest hole: the carried object is the video.
- words-on-screen "Running it": the only carried-thing code it names is `words D carried/flow.py` (off limits here, made the reference); "each one lead's own build, not one general tool".
## Wrong or unclear lines
- designer 0: "stills taken a few a second" / "2 to 3 a second"; got 1 a second on ONE sheet with JSON words. measure.py wants "sheet N.png" and a tab words.txt; SKILL.md does not say. I made both (design/measure/).
- At 1 still a second measure.py's "big changes" lists every second: nothing about rhythm below 1 s. Movement not seen.
- designer 0 covers seconds "all alike or missing", not `"source": "estimated"`. All word timing here is estimated.
- words-on-screen: "a vertical video of 30 to 50 seconds"; reference 27.7 s.
- THE FLOOR: "JOB = `data` or `map`"; floor.py says JOB is a folder.
- THE FLOOR marks top pieces with `TOPS`/`on:`; designer 4 only says "`+` before its line".
## Also
- Fonts: app has Anton, no wide heavy face; assumed stretching is enough (not proven).
- Full paths with the accented folder failed in cd and Read; used relative paths, viewed pictures via a scratch copy.
- Checker: design.json passes, plan lines join, reference-word hits are plain English. It does not test the video.
