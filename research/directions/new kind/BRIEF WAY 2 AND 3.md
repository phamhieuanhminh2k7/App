Somebody wants a kind of video that the owner's video app has never made. Build the workflow for this kind in a TEST COPY of the app and let the app's agents make this one video with it.

The request: `W/K/given/request.txt`. The words are already spoken by a narrator: `W/K/given/voice.wav`; the words are in `script.txt` and the second of every word is in `times.json` beside it (sentence by sentence). Use this voice from its first second, unchanged, as the only sound. Never call a voice service; make no other sound, voice or music.

Read, in this order: `A/directions/new kind/harness/HOWTO.md` (how to build and run a workflow in the test copy; it names a small working example), then `A/kinds by skill/SKILL-BUILDING SKILL (draft).md` (how a new kind is taken from nothing to a workflow; here ONE film is wanted, within the limits below, so take from it what fits: no three remakes, no helpers of your own).
(`A` is `research` in the folder where you start. Use relative paths there: the full path has accents that break tools.)

THE KNOWLEDGE RULE

Work only in `W/K/way N/` (nothing in the app's folder is changed). Deliver `W/K/way N/video.mp4`: upright, 1080 x 1920, 30 pictures a second, as long as the voice (at most 2 seconds more). The film must be made by the app's run: its agents write what is specific to this video, your code tools draw it. You write the workflow, the agents' texts and the tools; you do NOT write this video's pictures yourself and you never correct a result by hand. The workflow should work for another request of the same kind. Agents: "sonnet" only. No gates.

What you may use: what is installed on this PC (Python 3.13 with numpy, Pillow, scipy; Node 26; ffmpeg; Chrome). Download nothing, install nothing, sign in nowhere, no git.

The PC is shared. Every heavy program (ffmpeg, Chrome, any drawing of many pictures) runs inside the PC's one lock: in a tool `with safe.heavy("<what>", job):`; on the command line `python "W/tools/heavy.py" "W/K/way N/lock.jsonl" "<what>" -- <program> <arguments>` (a program started this way may take the lock itself, it will not wait for its parent). The wait in the line can be 10 to 60 minutes, so put what belongs together into one call and have few steps that need it. Start such calls and the app's run in the background and wait until they are told to be finished; do not start them twice; do not stop programs that are not yours. Light work needs no lock.

Never load the PC fully: at most 3 browsers or 4 worker processes side by side in one job.

Limits: at most 90 minutes of your own work and the agents' (waiting in the line does not count). The first whole film the app gives is saved as `video first.mp4`. Then look at it (one still every two seconds; open the pictures) and you have ONE repair round: change the workflow or a tool or an agent's text, and let the app go on or run again. The result is `video.mp4`. Then stop, also when it is not perfect.

Keep `W/K/way N/log.md`: the time you began and ended, every thing that broke and why, in one line each; which existing parts you used, and what you built new although something like it existed. At the end stop every program you started (`app_copy.py ... stop` if a copy still runs).
Your last message, at most 15 lines: did it finish, the app's credits (all real runs together), what broke, what you see wrong in the film, what you did not check.
