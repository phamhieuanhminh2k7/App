# Plan of steps: "videos like this one" (designed, not proven)
Base: words on screen with one carried object. All paths are inside this folder unless they start with . or research/ or tools/.
Voice and word seconds come from the app's voice service; nobody else makes sound. Without it the floor cuts silent at 2.6 words a second.

## Once per kind
| # | step | skill opened | seat, model | in -> out (files) | hands over |
|---|---|---|---|---|---|
|1|look at the reference (DONE)|designer 0-1|designer; skill wants Opus, this run was Sonnet 5.6|reference stills.png, captions, word times -> design/measure/, design/decisions.md|to 2|
|2|pick the base (DONE)|designer 2 -> words-on-screen|designer|decisions.md -> base and what is dropped (in decisions.md)|to 3|
|3|first design (DONE)|designer 4-6; orchestrator (sheet, plan form); role-workflow (worker texts)|designer|-> design/LOOK.md, CATALOGUE.txt, SHEET.txt, design.json, plan.txt; code: check_design.py|to 4|
|4|cold text on paper|designer 10.1|Sonnet, 1 call, tools/role_run.py|LOOK, CATALOGUE, SHEET, a new short script -> cold/plan.txt with MISSING, STUCK|mend, back to 3 (2 calls at most)|
|5|rest of design|designer 5, 7, 8|designer|-> design/flow.json, PIECES.md, DESIGN.md (asks: next script; "mine or admired", assumed admired)|to 6|
|6|write the kind's pieces|designer 7 + floor/PIECE FORM.md|Sonnet, 1 call|LOOK, PIECES, CATALOGUE -> design/pieces.js (the word stack, backdrops, floor, moves)|to 7|

## Every video
| # | step | skill opened | seat, model | in -> out (files) | hands over |
|---|---|---|---|---|---|
|7|cut words|none (floor `cut`)|code|video/script.txt (and voice) -> out/words.json|to 8|
|8|plan|orchestrator (+ SHEET, CATALOGUE, LOOK)|leader, Opus until the kind is consistent|words.json -> out/plan.txt, video/facts.txt, the drawer's order (object and its forms)|plan check (code, 1 repair)|
|9|draw the object and beside things|no `drawer` skill exists; orchestrator 4, words-on-screen "The carried thing"|drawer, Sonnet, 1 call|order, LOOK, facts -> out/drawing.js|to 11; missing item to 10|
|10|only if a letter face or object is lacking|find-resource (after the app's database and the user)|the agent that lacks it|need -> the file with its licence; a download needs the user's yes|back to 9|
|11|fill the calls, side by side|role-workflow (order form; texts already in design.json)|letterer and stager, Haiku|plan.txt, design.json -> out/tables.json|reviewer|
|12|review the tables|role-workflow 4|reviewer, Haiku|tables.json -> faults back to the one worker|to 13|
|13|build and check every frame|words-on-screen "Code checks"; designer 8|code (floor `build`, `check`)|tables, plan, words, facts, pieces, drawing -> out/page.html, out/faults.json|1 repair to the owner of the fault; chain or missing back to 8|
|14|look at 4-6 stills, then film|role-workflow 7, 7b|one Sonnet look|page -> stills sheet, out/film.mp4|to user|
|15|a note from the user|fix-note|Haiku reads; code writes; stronger model only draws new|note, the second, the rows -> changed rows, new film, old kept|loop|

## Before it counts (designer 10.2-4)
Rebuild 10-15 s with a cheap leader and compare, then one cold subject filmed. After consistent videos (orchestrator 9) a Sonnet may lead.
Not opened: workflow-builder (there is a reference), video-editor and workflow (app pages), the other video kinds (picture made of something else).
