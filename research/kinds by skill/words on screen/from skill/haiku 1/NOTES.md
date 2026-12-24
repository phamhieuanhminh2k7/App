# NOTES (haiku 1)

## Guessed, because the skill did not say it
- The 2-7 words per screen rule clashes with the voice: pauses of 0.5 s or more come only every 5 to 13 words. Screen 7 has 13 words.
- The 14-frame rule (last word of a screen must last that long) is only in the check output, not the skill.
- `accent` must be a colour name; stressed words on a loud ground need `"colour": "ink"`.

## Errors met and what I did
- `check` WRONG on screens 5, 8, 9, 16, 18 (last word gone after 4 to 8 frames): moved the boundaries to pauses.
- `check` WRONG on screen 12 (HALF off the picture after `grow`): removed the act.
- `check` WRONG on screen 15 (words off the picture after a zoom): removed the zoom.
- `make` with `nohup ... &` returned at once and never ran. Used `run_in_background` instead.
- A stray render of my own kept running and wrote the same film file: corrupt frames. Killed it, rendered again; the new film decodes cleanly (45.7 s, 1080x1920).
- The Read tool failed on the accented path; `cat` in bash worked.

## Wrong turns
- A ring mark sat on top of "OF"; removed.

## Skill faults
- Screens end at pauses but the 14-frame rule is not in the skill.
- Nothing says how to run `make` in the background or how long it takes (about 5 minutes).
- `look` "12 screens at most" is not explained for 24 screens.
