# Watching a reference: code first, cheap watchers, tables (stopped 02:10, 25 December 2026, by the usage limit; UNFINISHED)

## Short
- `engine/watch_reference.py` works and imports. Its free check passes (`python tools/test_watch_reference.py`: 18 good).
- **The tables carry most of a video.** On three references, a design made from tables only knew 80 to 87% of the key facts; a design made from stills knew 91 to 95%.
- The blind judge preferred the design from stills both times it was asked. So: near, not equal.
- **Watching is not cheaper than letting Opus look, for a 50-second video.** Two stills a second cost Opus fewer tokens than reading the tables. What the tables bring is that others can read and compare them.
- **Whether the tables can JUDGE our own results is not known.** The function `alike` exists, the test of it never ran.
- After test A the questions were improved. The improved ones were asked on two references, but no design has been made from them.

## The fixed questions
| Question | Who | Stills | Asks |
|---|---|---|---|
| made | Haiku, each stretch | 3 | layers from back to front, size, material, filmed or put in, sizes that mean something |
| text | Haiku, each stretch | 4 | exact words, place, size, letters, how lines are set, stressed word, how it comes |
| move | Haiku, each stretch | 8 | camera, what moves, how, from and to second |
| join | Haiku, each cut | 2 before, 2 after | kind of join, what stays, what is carried over |
| act | Haiku, each stretch with words | 4 | how the picture answers the spoken words |
| repeat | Sonnet, whole video | 1 or 2 per stretch | what is always there, sorts of picture, one-offs, thread, motif, rule of the letters |
| point | Sonnet, whole video | 1 or 2 per stretch | what it is about, hook, first picture, best moments, what is weak |

Code alone gives: cuts, stretches, movement and where, camera (only when sure), drawn in steps or not, colours, ground changes, writing (Windows' reader), loudness, sudden sounds, words with seconds.
A strong model can order a closer look: `python engine/watch_reference.py closer <folder> <from> <to> "question"`. Checked with a stand-in only, never with a real model.

## Test A: do the tables suffice?
Opus designed twice for each reference, by single calls. Sonnet wrote 30 key facts from 4 stills a second and graded.
| Reference | from stills | from tables only | the tables themselves | false statements (stills / tables) | judge preferred |
|---|---|---|---|---|---|
| the owner's example | 92% | 80% | 88% | 3 / 5 | stills |
| words on screen | 95% | 87% | 90% | 2 / 5 | stills |
| map story | 91% | 86% | 92% | not run | not run |

One of the ten false statements in the tables-only designs mattered much: "stressed words are always serif" (the giant studio words are bold and plain).

**What the tables-only design missed or had only partly:**
- The motif: the same IDEA in several forms (crowds of workers all through the owner's example).
- How lines of type are set (every line stretched to the same width).
- The very first picture.
- A ground that changes quickly but not at once (it was called a hard change).
- What stands behind a person: the real room, or something put in.
- Surface detail (fine stripes in the paper).
A question or a measurement was added for each of these. **Whether that closes the gap is not measured.**

**What only code found:** the grey pages of the owner's example show 10 new pictures a second, while the video has 25.
**Stays missed whatever is asked:** what the sound is. Code only measures loudness, sudden sounds and words.

## Test B: the watchers as judge
Not run. `alike` gives a distance per layer: picture, colours, writing, movement, rhythm, answers, sound.
Only tried in the free check, with test patterns and stand-in answers: the same video re-encoded was near, another one far. That says nothing about style. **Do not use it to approve anything yet.**

## Price and time
| | dollars | time |
|---|---|---|
| watching the owner's example, 49 s, first questions | $0.18 (124 Haiku calls $0.12, 2 Sonnet calls $0.06) | code 1 min, watchers 2 min, whole video 15 s |
| the same per minute of video (example, raw short, tutorial) | $0.19 to $0.22 | about 3 min, on a busy PC |
| one Opus design from stills | $0.15 to $0.18 | about 50 s |
| one Opus design from tables | $0.17 to $0.22, plus the watching | not noted |

The improved questions make longer tables (99,000 letters against 86,000 for the example). Not tried: a shorter table, fewer stills, all questions in one call. So the cheapest setting that still passes is NOT known.

## Done and not done
| | state |
|---|---|
| Tables of 6 references (example, words, map, raw short, data, tutorial) | done, first questions |
| Improved questions | asked on example and words; map not |
| Designs from the improved tables | not made |
| Minecraft, our remake of the example, the second videos of a style | code part done, watchers missing or half done |
| Test A on a reference not used to improve the questions | not done |
| Test B | not run |

**Go on with one command, from the app's folder:** `bash research/foundation/watchers/work/go_on.sh`
It skips what is finished. My guess: $3 to $4 and 30 to 45 minutes. It uses Opus for 3 designs and 11 blind looks.
Two runs of mine were stopped from outside at 01:59; what they had finished was whole.

## Decided by me
- Haiku for every question about one stretch: its rows were good on the stills I compared by eye. It was not measured against Sonnet.
- Sonnet for the two whole-video questions. Haiku was not tried there.
- The small listener (`small.en`) for the words: 22 s on a 47 s video, nearly the same words as the larger one (each of the two missed a number the other heard).
- Sonnet as key writer, grader and judge instead of Opus, and three references instead of six: the pace orders of the night.
- No second design from the same stills, so I do not know how much two Opus designs differ by themselves. Part of the gap may be that.

## Needs the owner
Nothing now. After test B: whether "alike by the tables" agrees with his own eye on one of his videos. Only he can say that.

## What is not proven
- That the improved questions help. That `alike` can be trusted. That a video built from a tables-only design looks like its reference.
- The facts and the grades come from Sonnet looking at stills, which favours the design made from stills. The owner has judged nothing.
- The words are heard in English only.
- Camera speed is rough: on test pictures it read about three quarters of the true speed, before the last repair.

## Where things are
- Tool: `engine/watch_reference.py`. Check: `tools/test_watch_reference.py`.
- Test A: `research/foundation/watchers/testA/<name>/` (designs, facts, grades, misses).
- Test code: `research/foundation/watchers/work/` (`testB.py` is written, never run).
- Stills, tables and ledgers: `C:\Users\Quan\raw-work\watchers\<name>\` (outside the app; `tables.txt` first questions, `tables2.txt` improved ones).
