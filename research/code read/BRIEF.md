# Brief for the readers

READ ONLY. The app is `C:\Users\Quan\OneDrive\Tài liệu\Claude\App`. Use paths RELATIVE to it (a twin folder with other accents exists).
Change no code. Start no app, no server, no check, no render. Allowed: reading, searching, `git log`/`git show`/`git blame`, and a
harmless probe (a pure function called with made-up values from a script in Windows' temp folder, with `APP_NOTE` set to a file in that temp folder BEFORE any import
from `engine/`, and `PYTHONDONTWRITEBYTECODE=1`). Never open the voice key file, `cache/app.json`, `cache/phone/link.json`, `skills/.machine`.
Others are changing files now: name functions, not only lines.
Read `CLAUDE.md` and `BACKEND HANDOVER.md` first: do not report again what 4.1 to 4.6 there already say, unless it is wrong now.

Read EVERY file of your area whole, not by searching. Follow a call out of your area when needed. Look for:
1. Contradictions: two truths for one thing (what waits for the user, a video's state, credits, who an agent is), two ways of doing one job, a route called with a shape the other side does not give.
2. Different words for the same thing on screens or in the assistant's texts ("Not yet"/"Not now"/"put aside"; project/skill/workflow; ready/finished/done; credits; stop/pause...): list EVERY place, file:line and the exact text.
3. Checks that prove nothing; claims in `CLAUDE.md` that nothing covers.
4. Dead or doubled code, unused files, exports, routes; who still needs the older engine.
5. What breaks with real use: things that grow without end, a second Windows account, accents in a path, OneDrive, what blocks a thread or holds a lock during slow work, races, files not written atomically, what is lost at a crash in the middle.
6. Known open faults of the real runs that touch your area: still there?

Before you report a finding, try to prove it wrong: look for the guard elsewhere. Write how sure you are: READ (followed the path in code), PROBE (ran something harmless; say what), GUESS.
Notes file: findings ranked, each with where (file, function, line), what is wrong in one plain sentence, what the user would see, sureness, badness (high, medium, low), smallest fix.
Then a WORDS section, then a JOINS section: every route, event, file or shape your area gives to or expects from others, exactly (keys and values), so that the joins can be compared.
Final message: at most 500 words, only your ten worst findings and what a neighbour area should be compared on.
