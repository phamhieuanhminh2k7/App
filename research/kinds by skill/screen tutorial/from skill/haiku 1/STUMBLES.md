# STUMBLES: skill screen-tutorial, tested by Haiku 5.5 on ORDER 2

Counts: `try` run 6 times. `make` run 4 times. `map` run once.
The film in this folder is the 4th make: length 45.2 s, one fault left (see last section).

## Where the skill was unclear, wrong or silent

1. **Where the files go.** The skill says "run from the app's folder, relative paths". It says nothing about the accents in the folder name. On this PC the Write tool and the shell resolved "Tài liệu" to two different OneDrive folders. My first `map` said `STOPPED: there is no order`, because the order had landed in the other spelling. I could not move the files: the auto-mode permission check blocked the combined move-and-delete, so I rewrote them. Copies of `board.html` and `skill_haiku1.json` may still sit in the other spelling's `from skill/haiku 1/`. A line in the skill about this would have saved time.
2. **`^` placement for typed acts.** The skill says `^` goes before the word where the act falls. For a `type` step it does not say which word that is. I first put `^` on "Type" (fault: act +1.6 s), then on "invoice" (+1.2 s), then on "Search cards" (+0.3 s, clear). The right answer was the last one, found by trial.
3. **Length.** The skill asks for 45 to 60 s, but nothing says how many words that takes. My first order came to 33.5 s and needed lines lengthened.
4. **Long lines on short acts.** `try` said "too long without words" for a 2.3 s line on a 4 s act, and for a 0.9 s line on a 2.8 s act. The fix (more words, or a shorter act) is in the skill, but the numbers that trigger it are not.
5. **Still pictures.** `make` reports "longest time in which nothing on the page moves". The skill never mentions this check. It is not in the traps list and not in the way of working. I could not clear it (see below).
6. **Marks as motion.** The skill names `marks` as boxes on a word. It does not say that a mark appearing mid-line also counts as movement. I used a mark to fill quiet stretches and it cut the fault from 12 s to 8.9 s to 6.9 s, but did not clear it.
7. **`map` output.** `map` listed the named elements (title, count, the input, the buttons, `#grid`) but not the 12 cards. I used `text=Invoice for March` etc., which worked, but the skill's `map` example implies it lists everything clickable.
8. **Grey frames.** The skill warns that three or more grey (`spot`) pictures in a row look gloomy. My film has about 12 grey frames in a row (the "2 cards" and "all twelve" moments). I did not set `"spot": false` anywhere: the skill gives no rule for when to.
9. **Name of the work folder.** The tool writes its work to `C:\Users\Quan\kinds-work\screen tutorial\skill_haiku1\`, outside the app folder. The skill says so, so this is not a fault. I only note it.

## Error messages and whether they helped

- `STOPPED: there is no order <path>`: helped, once I saw the path was wrong. The file was in the other folder spelling.
- `FAULT length 25.9 s` / `33.5 s`: helped. Clear, and it says the number.
- `FAULT step N: the act comes +X s from its word "..."`: helped, and told me which word to move `^` to.
- `FAULT step N: X s, the line Y s: too long without words`: helped, but I had to guess the fix.
- `FAULT longest time in which nothing on the page moves: N s, until M s`: said where but not what to do. Not cleared.
- `NOTE` lines: none appeared.

## Remaining fault in the film

`make` (4th run): length 45.2 s, ok. `FAULT longest time in which nothing on the page moves: 6.9 s, until 21.1 s`. This is around steps 2 to 4 (the "2 cards" and "Only urgent" part). I did not find the fix in the skill. Nobody has watched the film move. It is silent, with estimated seconds. The sheet `film.png` (in `C:\Users\Quan\kinds-work\screen tutorial\skill_haiku1\`) was checked by eye: it reads well. Grey frames appear in a run of about twelve.

## Did it match the skill's order and page rules?

- Page: my own, one HTML file, 15 px letters, no sign-in, no cookie button. The skill did not say the page has to be in the app folder; I placed it beside the order.
- Order: title, start, stage `[520, 580]`, ready `#grid`, `open` with `show: 1`, 7 steps (6 acts and 1 closing look), each with `look: "all"`, a `see` on every act, `good` on the solving step and on the undo.
- Words: about 130 words. I did not count exactly.
- No voice, no sound, no git, no installs. The tool and the skill were not changed.
