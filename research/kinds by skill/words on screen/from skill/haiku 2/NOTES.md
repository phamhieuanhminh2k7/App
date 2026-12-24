# Notes, haiku 2

Guessed, because the skill did not say it:
- How "lines" and a row (dots) combine on a poster: a poster with a dots row crashed the tool. I moved the row to a quiet screen.
- Whether the score's "times" path is relative to the score or to the folder: "../times.json" worked.
- The look of the colours: I chose a warm cream, ink brown, tomato, night purple, yellow. Nothing in the skill told me which look fits "warm and a little funny".

Errors met and what I did:
- Tool crash: `AttributeError: 'Thing' object has no attribute 'star'` (a row inside a poster). Fix: non-poster screen for the dots.
- check WRONG: screens ended too soon after a word (gone 4 to 8 frames). Fix: cut screens only at pauses of about 0.25 s or more; long sentences with no pause became one screen.
- check WRONG: "NEARLY" in the accent colour on the yellow ground (contrast 2.1). Fix: ink colour on that line.
- My first heredoc did not write the score; I rewrote it.

Wrong turns: first split at every sentence; it failed the pause rule. Second: a 4-line poster for the row.

Skill weak points: the rule "little words never stand alone" is broken by the timing in the sheet: "HALF AS", "SO", "AND", "AFTERWARDS" stand alone for a moment. The skill does not say how to avoid that besides the screen split. The skill also does not say which line is the hero when there is no repeat.
