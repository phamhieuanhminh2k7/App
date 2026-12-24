Somebody wants a video made. Make it.

The request: `W/K/given/request.txt`. The words are already spoken by a narrator: `W/K/given/voice.wav`; the words are in `script.txt` and the second of every word is in `times.json` beside it. Use this voice from its first second, unchanged, as the only sound. Make no other sound, voice or music.

Work only in `W/K/way 1/`. Deliver `W/K/way 1/video.mp4`: upright, 1080 x 1920, 30 pictures a second, as long as the voice (at most 2 seconds more).

What you may use: what is installed on this PC (Python 3.13 with numpy, Pillow, scipy; Node 26; ffmpeg; Chrome). Download nothing, install nothing, sign in nowhere.

What you must NOT open, list or search: the folder of the app (`...\Claude\App`, which is where you start: also its `.claude/skills`, `resources`, `research`, `engine`, `tools`), other folders beside yours in `W`, and `C:\Users\Quan\kinds-work`, `mc-film`, `raw-work` outside your folder. Do not use the Skill tool. This is a test of what you do with the request alone; if you break this, the test is worth nothing.

The PC is shared. Every heavy program (ffmpeg, Chrome, any drawing of many pictures) runs through
`python "W/tools/heavy.py" "W/K/way 1/lock.jsonl" "<what>" -- <program> <arguments>`
one job at a time. The wait in the line can be 10 to 60 minutes, so put what belongs together (stills AND their sheet; all pictures AND the mp4) into one script and one call. Start such a call in the background and wait until it is told to be finished; do not start it twice, do not stop programs that are not yours. Light work (writing code, one small Pillow picture) needs no lock.

Never load the PC fully: at most 3 browsers or 4 worker processes side by side in one job.

Limits: at most 90 minutes of your own work (waiting in the line does not count). Your first whole film is saved as `video first.mp4`. Then look at it (one still every two seconds; open the pictures) and you have ONE repair round; the result is `video.mp4`. Then stop, also when it is not perfect.

Keep `W/K/way 1/log.md`: the time you began and ended, every thing that broke and why, in one line each. At the end stop every program you started.
Your last message, at most 12 lines: did it finish, what broke, what you see wrong in your own film, what you did not check.
