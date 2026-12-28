# Engine code that only served the old workflows (28 December 2026)

The owner said: do not delete it by yourself, give me a list. Nothing on this list was deleted.
How it was sorted: which file of the engine imports which (read by code), and which old project named its tools. "Lines" are the lines of the files together.
Everything here is also in git, at the tag `before-the-workspace`.

## A. Belongs to one old project and nothing else uses it
| Old project | Files in `engine/` | Lines | Its checks in `tools/` |
|---|---|---|---|
| Intro Piece, Load test (the night of 28 December) | `flow_tools_piece.py`, `piece_team.py`, `piece_crew.py`, `piece_work.py`, `piece_load.py`, `bench_piece.py`, `by_hand.py`, `kinds/piece/` | about 690 and the texts | none |
| Talk Short (few) | `flow_tools_talkfew.py`, `bench_few_work.py`, `kinds/talkfew/` | 115 | `test_bench_few.py` |
| Talk Short (form 3) | `flow_tools_talkform3.py`, `bench_form3_work.py`, `flow_block_form3.py`, `kinds/talk/form3/` | 500 | `test_bench_form3.py` |
| Talk Short (split on Sonnet) | `flow_tools_talksplit.py`, `bench_split_work.py`, `kinds/talk/split/` | 520 | `test_bench_split.py` |
| Talk Short (Opus) | `flow_tools_talkshort.py`, `bench_talk.py`, `bench_talk_work.py`, `bench_cutout.py`, `kinds/talk/` | 440 | `test_bench_talk.py` |
| Studio Explainer (rejected by the owner) | `flow_tools_studio.py`, `build_studio.py`, `studio_page.js`, `studio_shot.mjs`, `kinds/studio/` | 940 | `test_studio.py` |
| Minecraft Short | `flow_tools_short.py`, `flow_tools_mc.py`, `flow_block_mc.py`, `flow_block_subs.py`, `kinds/minecraft/` | 1,750 | `test_short.py` (needs the game's letters) |
| Among Us Short | `crew_slots.py`, `stickers.py`, `script_check.py`, `workflow.py` (the older engine), `skill_sound.py`, the folder `crew/`, a good part of `crew.py`, `flow_tools.py` and `animkit.py` | about 3,000 | `test_stickers.py`, `test_script_check.py`, `test_animkit.py`, `test_cutouts.py`, `crew_check.py` |

**Take care, these are tied to the rest:**
- `flow_tools_studio.py` is the file that loads the workbench and all talk tools (`flow_tools_bench`, `flow_tools_talkshort`, `flow_tools_talkfew`, `flow_tools_piece`). Whoever takes it out moves those lines first.
- `flow_tools_mc.py` and `flow_tools_short.py` are also read by `shot_shelf.py`, `flow_grow.py` and `desk.py` (the shelf of built things).
- `crew.py` runs EVERY model call of the app. Only its Among Us part (from about line 750 on, and its texts) is old.
- `by_hand.py` is read by `flow_app.py` at the start.

## B. Tools for kinds of video that were only tried outside a real project
They still read their code out of `research/` (`APP STILL READS FROM RESEARCH.md`). If they go, `research/` is free of the app.
| Kind | File | Lines |
|---|---|---|
| Story on a map | `flow_tools_map.py` | 245 |
| Words on screen, words by night workers | `flow_tools_words.py`, `flow_tools_night.py` | 470 |
| Data story | `flow_tools_data.py` | 137 |
| 2D explainer | `flow_tools_explainer.py` | 216 |
| Screen tutorial | `flow_tools_tutorial.py` (it also writes into `<home>\kinds-work`) | 165 |
| Raw footage to a short, six sorts | `flow_tools_raw.py`, `_day`, `_pack`, `_fault`, `_steps`, `_watch`, `_explains` | 640 |
| Words and sound for any finished film | `flow_tools_part.py` | 125 |
| Cut from one long talk | `flow_tools_talk.py` | 196 |

## C. Looks old, but is general: keep
The workbench for one maker (`bench.py`, `bench_work.py`, `flow_tools_bench.py`, `kinds/bench/`), built from a reference (`build_from_reference.py`, `build_split.py`, `build_add_agent.py`, `watch_reference.py`), the block (`flow_block.py`, `block_design.py`, `block_jobs.py`), the store and the switch (`flow_grow.py`), the learner (`flow_learn.py`), the shelf (`shot_shelf.py`), the record (`record.py`), GPT (`supplier.py`), voice and sound.

## D. Helpers in `tools/` that no longer work or have nothing to work on
- `skill_text.py`, `boxes_show.py`, `boxes_shots.mjs`, `stress_flow.py`, `stress_cases.py`, `stress_faults.py`, `stress_server.py`: they use the folder `skills/` or settings that are gone.
- `sticker_build.py`, `sticker_index.py`, `sticker_sheets.py`, `sticker_sentences.py`, `sticker_spec.py`, `sticker_test.py`, `animkit_resources.py`, `animkit_reel.py`, `crew_calibrate.py`: Among Us, the first PC.
