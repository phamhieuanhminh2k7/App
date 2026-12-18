---
name: workflow-builder
description: How to turn a few videos a flagship model made (Opus or Fable, with the owner's notes) into a SKILL - one .skill file the app uses to make that kind of video cheaply - with the app's own creator (engine/skills.py, tools/skill_create.py), and what to do by hand only where the creator reports a gap. Use when the owner says "automate this kind of video", "make a skill from these", "make the next ones cheaper", "from now on ..." about a skill or format, or asks which part can be cheaper and what that costs in quality.
---

# Building a skill for one kind of video

A SKILL is everything the app has learnt about one kind of video, as ONE file `skills/<Name>.skill` (JSON, no Python): style,
inputs, material, jobs and who does each, PIECES (templates of the app's edit calls with slots), the kinds of BEATS a writer fills,
FIND rules (code reads the screen), checks, judge rule, learnt rules, prices, versions. Contract: `skills/README.md`; template
language: `skills/LANGUAGE.md`; why each part exists: `SKILLS DESIGN.md`. The working store is `formats/<name>/`.

## 1. Use the app's function (do not write a script per skill)
```
python tools/skill_create.py <name> --about "..." [--example <video folder>]... [--video <finished video or a style folder already read>]... [--words "..."]
python tools/skill_create.py <name> --go          # after the owner's yes to the printed plan and cost; goes on from where it stopped
python tools/skill_run.py <name> --text <input.md or words> --file <clip> --file ... --go [--against <flagship video of the same input>]
```
(or `skills.create / run / learn / give / answer` from Python, or the page "Create a skill"). Run with `FORMAT_APP=<a test copy's
app.json>` and `FORMAT_SPEND`; never test on the owner's open app; test copies with `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`.
What the creator does: gather (code) -> take apart (Opus once: beats, pieces, find rules, the writer's instruction, each example's
own beats) -> test by code (each example rebuilt from its own beats, offline, against the accepted project, 0-10, pass 8.5; what
differs and any position the writer would GUESS go back to Opus, at most twice) -> who (the edit list written again by Opus,
Sonnet, Haiku on the examples, scored the same way; `find` against the accepted boxes) -> save (file, queue, report).
With finished videos only: a temporary "learning" skill the flagship follows (each first video in a FRESH chat). Words only: rules.

## 2. By hand only what the creator reports
- `cache/skills/gaps.md`: what the general pieces could not express, checks that could not be read, positions still guessed.
- create.json `test` note under 8.5: read `formats/<name>/create/test.json` and the last `fix_*_answer.txt`; usually a call the app
  refuses (fix `skills/LANGUAGE.md` so the next take-apart knows, not the one skill) or a slot named like the app expects otherwise.
- The examples must be good: 2 accepted videos, each made in a FRESH chat (a second video in the same long chat cost 3x), in the
  right shape, with `input.md` (what went in, second by second) and the files given.

## 3. What the tests taught (REPORT.md sections 14-16)
- The edit list (beats) is the creative core; it stays with Opus unless pairs say otherwise ($0.1-0.2 a video). Everything fixed
  is code. Replay scores against the accepted video measure SHAPE only: a cheaper writer is "tested alone" until a whole video holds.
- Positions: models are poor at pixel boxes, good at choosing; when the words are known, `find` + a rule needs no model (36 of 36).
  Read what the flagship LOOKED at in its session (looks, finds, corrected crops): each becomes a find rule or stays a strong job.
- Judge whole videos only in blind PAIRS of the same input, both orders, Sonnet and Opus (skill video-judge); settled only when
  every judge agrees in both orders; splits go to the owner. No flagship copy for new inputs: the first 3 videos of a new version
  go to the owner as "watch" items.
- Check the PROJECT, not only the picture: layering (a shot's dim darkens its parts), region names of cut-outs, resource ids.
- A note: `skills.learn(name, note, "from now on")` changes only the parts it touches (new version, examples re-checked by code,
  file re-saved), about $0.14. A note for "this video" changes nothing built.
- The old per-format scripts (`tools/format_*.py`, formats pov_meme, meme_short, fact_explainer) still work; `WORKED.md` keeps
  their numbers. New kinds of video go through the creator.
