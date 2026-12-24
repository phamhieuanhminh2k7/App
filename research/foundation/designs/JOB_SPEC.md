# How a test job is written (one Python file: `research/foundation/designs/jobs/<id>.py`)

The question of the night: how should cheap Haiku workers be STRUCTURED inside one agent's block, and does the right structure
depend on the sort of job. Ten designs run on every job through ONE runner (`engine/block_design.py`). A job file only holds
data and small pure functions. No model call, no network, no file written. Standard library only (reading a file inside the app's
folder with a RELATIVE path, once, at import, is fine).

The result of every job is ONE JSON object made of small TABLES (lists of rows; every row has a unique `id` or `name`), so that
layers can be made apart and a fix changes one cell. Never one blob. Drawings are SVG fragments (strings) inside a row.

## What the file must define
```python
ID = "captions"; TITLE = "captions for one minute of talk"
PROPERTIES = {"new": "drawn"|"chosen",        # is something new drawn, or chosen/placed from what exists
              "shared": True|False,           # do its pieces share space or time (can they collide)
              "check": "all"|"part"|"eyes",   # can code check the whole result, part of it, or mostly only eyes
              "reading": "short"|"long"}      # what it reads: long = more than about 3,000 words
PREDICT = {"design": "form", "why": "..."}   # written BEFORE any run, from the four properties only
     # designs: one, layers, side, reviewer, tries, form, strongfirst (Sonnet makes the STRONG layer, Haiku the rest), steps (think in words, then write)
INPUT = "..."     # the fixed facts (text). Same for all 20 runs.
GOAL  = "..."     # 2 to 5 sentences: what to make, for whom, what makes it GOOD (not only correct)
RULES = ["...", ...]   # 6 to 12 clear rules. Every rule code can check IS checked in check(). Start the others with "(eyes) ".
FORM  = "..."     # the exact JSON keys, each column explained with units and allowed values
EXAMPLE = "..."   # ONE small filled result (JSON text) for ANOTHER subject. It must obey the rules.
LAYERS = [ {"name": "timing", "keys": ["times"], "order": "what this worker decides"}, ... ]
     # 2 to 4 layers, in working order. Their keys split ALL top-level keys of the result, no overlap.
     # A layer sees everything made before it. (Tables of different layers join by the row's name.)
STRONG = "drawing"  # name of the ONE layer a stronger model (Sonnet) would make first, if only one: the one that decides quality
PIECES = [ {"name": "first half", "order": "make only the rows for lines 1 to 12"}, ... ]
     # 2 to 5 pieces for workers side by side who do not see each other. Each returns the full FORM, holding only its rows.
def join(parts): ...   # {piece name: dict} -> one result. The usual: lists after each other, scalars from the first part.
CHOICE_FORM = "..."; CHOICE_EXAMPLE = "..."
     # the SMALL form for the design "the worker only decides, code writes every number": names, picks from closed lists, words like
     # "big", "left", "after line 3". No number that code could work out. For drawn jobs: pick parts, poses, colours from a small kit
     # that build() owns (write that kit well: it is what the picture will look like).
def build(choice): ...  # -> a full result. Must place without collisions by itself. raise ValueError("plain fault") if a choice is not allowed.
def check(result): ...  # -> [] or a list of {"key": "<top-level key the fault sits in>", "piece": "<piece name or omit>", "text": "<plain sentence:
     # what is wrong, WHERE (row name), the number found and the number allowed>"}. Must never crash on nonsense: a missing key or a wrong type is a fault.
     # At most 12 faults. Checks what the rules say, including collisions, out of frame, too small, off time, words not in the source,
     # missing required things, AND "the point": at least one check that the thing the video is about is really there.
NOTES = [ {"text": "a user's typical note in his plain words", "may": ["times[jar]", ...], "done": lambda before, after: bool}, x3 ]
     # 3 notes: one size/place/time wish, one colour/energy/word wish, one "remove/replace/another". `may` = the path beginnings that
     # may change (paths look like  table[row id].column ); everything else changing is side damage. `may` can also be a function
     # (before) -> list. `done` compares two results. Notes must make sense for ANY good result of this job (refer to what the
     # INPUT names, never to a free invention of the maker).
W, H = 540, 960         # upright, or 960x540
STILLS = [0.5, 2, ...]  # 6 moments in seconds
def svg(result, t): ...  # -> one complete <svg xmlns=...> string of the picture at second t, at W x H. None if the job has no picture.
def text(result): ...    # -> the result as plain readable text for a judge who sees no picture (always write it; short)
GOOD = {...}      # one hand-written correct result (check(GOOD) == [])
BAD = [ ({...}, "word that must be in a fault"), ... ]   # at least 5 broken copies, each found by check()
GOOD_CHOICE = {...}   # check(build(GOOD_CHOICE)) == []
```
## Rules for you, the writer
- Real jobs of a real short video, with real material of the app where named in your order. Input the way the app would hand it.
- Difficulty: a job every design gets right at once tells nothing; aim at one where one bare Haiku call would be right perhaps a third
  to two thirds of the time, because of real demands (spacing, timing with the words, counting), never through traps or vague orders.
- RULES must say every number that check() uses. A fault nobody told the worker about is YOUR fault.
- Be tolerant where a human would be (rounding, 0.05 s, case, ids as numbers).
- svg(): text with font-family Arial, sizes real; the svg must be well-formed XML even if the result holds odd characters (escape text!).
  A drawn fragment that is broken XML is a FAULT in check() (parse it with xml.etree). Forbid scripts, images, links in fragments.
- The picture should look as good as the result deserves: smooth easing, decent background. Judges compare pictures of different designs
  drawn by the SAME svg(), so svg() must not hide differences or repair faults.
- Test: `python research/foundation/designs/try_job.py <id>` (free). It must say OK. Then look at your own pictures once:
  `python research/foundation/designs/stills.py --good <id>` writes `research/foundation/designs/pictures/good/<id>.png` (left column GOOD, right column
  the built GOOD_CHOICE); Read it and repair ugliness.
- Write PREDICT before you see any run, and do not run any model yourself.
- All paths relative to the app's folder. Write files with the shell (relative paths, quoted), not with a full path: the folder
  has a twin with a near-identical name. Touch nothing outside your job files. Do not commit.
