# The resource database

Things an agent may put into a video without going to the internet. **We answer for the rights of everything here; they were settled once, when the item came in.** Agents never see a path: they ask in plain words (`res_find`) and get the few best cards; what they choose is laid into the video with its rights (`res_fetch`). The tools: `engine/flow_tools_resources.py`. The check: `python tools/test_resources.py`.

## Three shelves
| Shelf | What | Who answers for the rights |
|---|---|---|
| **Ours** | this folder | we do |
| **The user's own** | his logo, footage, a game's skins he brings | he does. It never comes in here |
| **Fetched for one video** | what neither has; clear licence only, its source written down (`.claude/skills/find-resource/SKILL.md`) | written down for that video. It comes in here only after somebody else than the finder checked the licence |

## What lies where
`cards/<section>.json` the items · `pictures/` a small still of each · `files/` items that are files (letters, sounds), each with its licence · `sections.json` the sections and who uses them · `kits.json` the drawing programs · `needs/<kind of video>.json` what a video of that kind needs before it begins · `REFUSED.md` what did not come in, and why

## A card
| Field | What it says |
|---|---|
| `id`, `what` | small letters and dashes; what it is in plain words |
| `section` | which kind of agent uses it |
| `looks` | how it looks, written by an agent that LOOKED at the still. A sound or music: what was measured by code (length, level, strokes or beat, start and end); nobody listened. Music: its mood is from title, album and genres |
| `mood`, `fits`, `not_for`, `words` | when it is right, when not, other words people would use for it |
| `use` | `call`: a function of a kit, exactly as it was drawn for the still. `row`: one row of data for a kit. `file`: a file to lay in |
| `size` | where it stands in the picture of 1080 x 1920, where its middle or face is |
| `restyle` | what can be changed so that two people's videos need not look alike |
| `rights` | `made here` (by whom, when), `public domain`, `CC0` or `OFL 1.1`: nothing else may lie here. Not made here: also maker, page, the licence's own words, when and by whom it was checked |

## How an agent gets its own shelf
A line in its fixed resource: `Sections: characters, poses`. When only one kit can draw where it works also `Kits: 2d`. `Cards: 3` = cards for one need.

## Putting something in
1. Rights first. Not clear = one line in `REFUSED.md`, and it stays out.
2. A still, looked at by an agent; a sound, measured.
3. The card. Then `python engine/flow_tools_resources.py check` has to say "no fault".
The first cards are written by `research/directions/resources/tool/make_cards.py` from the lists beside it.
What agents asked for and did not get is written down by itself in `cache/resources lacking.jsonl`: that is the list of what to add next.
