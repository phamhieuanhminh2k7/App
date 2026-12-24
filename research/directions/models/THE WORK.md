# What work does an agent of this app really do, and what does each kind demand of a model?

**The answer.** Eleven kinds of work, in three groups.

1. **Small and short** (mark sentences, name what is on a still, choose, short fixed answers): little text in, little out. A mistake is cheap. A cheap model is enough or nearly.
2. **Long writing to a strict form** (the file or the code that draws the whole video): this is **where the money goes: 78 of 100 credits** in our eight paid runs together, and 38 to 86 of 100 inside a single video. A mistake costs a whole round.
3. **Judgement** (script, plan of the shots, judging pictures, taking a reference apart): the text is short, but a wrong answer is not caught by any program.

Two facts about our app that decide a lot:
- **None of the 37 thinking agents in the six built workflows has a tool.** They get text (and sometimes one picture) and give back text. The simplest form of work there is, and the easiest to give to another maker's model.
- **The answer form is our own** (`=== name ===` lines, or a small JSON). A program reads it, and asks once more when it is wrong. No maker's special feature is used.

**How sure.** Lengths and credits: measured, from the app's own logs of eight paid runs on 23 and 24 December (every agent on Sonnet 5.6). The grouping and "what a failure costs": read from the code and the run reports.

## The table

"Text in" is one first question, everything included: instructions, tool card, material, form. 1,000 tokens are about 550 to 750 words. "Out" includes the thinking, which is paid too.

| Kind of work | Agents that do it | Text in (tokens) | Out (tokens) | Pictures in | How strict is the form | What a failure costs |
|---|---|---|---|---|---|---|
| **Write the script** | Writer | 1,600 to 4,800 | 2,200 to 8,700 | no | light: a few named parts, one sentence a line | Cheap to do again (30 to 100 credits), dear if nobody notices: everything after it is built on it |
| **Mark every sentence of a transcript** | Reading (raw footage) | 5,800 to 12,000 | 6,500 to 21,700 | no | strict: one mark for every piece, none left out | A wrong mark: a missing picture, or a sad moment decorated |
| **Plan shots on the seconds of words** | Director, Pathfinder, Allocator, Sound | 3,400 to 7,000 | 1,500 to 11,500 | no | strict: each shot hangs on a word that must exist | Everything drawn from it is drawn again |
| **Write what draws the whole video** (one long file) | Designer, Composer, Film writer, Cast builder, Tutorial writer | 5,600 to 13,200 | 2,900 to 35,000 | no | very strict: a program refuses the file | 100 to 400 credits a round, 2 to 6 rounds |
| **Draw one of 24 shots** (small worker) | Shot artist | 28,000 | 3,800 to 5,200 | no | very strict: one JavaScript function with the right name | About 150 credits a try, times 24 when all are asked |
| **Look at stills and judge** | Picture judge, Shot judge, Last eyes | 2,700 to 16,000 | 150 to 2,900 | 1 to 6 sheets | JSON: which piece, what is wrong, how to repair it | Both ways: a missed fault stays in the film; a false one makes good work be done again |
| **Judge a text or numbers** | First reader, Number judge, Fact judge, Plan judge | 2,200 to 8,000 | 700 to 4,200 | no | the same JSON | A false fact goes out in the owner's name |
| **Take a reference video apart** | (being built: `../from a reference/`) | sheets of stills, transcript, measured cuts | a page of data | many | fixed words from a list | The whole workflow is built for the wrong kind |
| **Choose among existing workflows and skills** | (the builder) | the catalogue and the page above | short | no | a name from a list, with the reason | As above |
| **Call tools in the assistant** | Lead | the talk, plus the state of all videos | 1 or 2 sentences | his files | nine tools; may not act without his words | A yes he did not give. The code refuses it, not only the instructions |
| **Keep to a long instruction exactly** | all of them | 90 to 2,400 words of instruction and card per agent; the ones that draw have the most, 1,400 to 2,400 (the skill files themselves: 950 to 2,550 words) | - | - | - | Rules quietly forgotten. No program sees it |

## Where the credits of the eight runs went

| Kind of work | Credits, all eight | Share |
|---|---|---|
| Writing what draws | 17,793 | 78 % |
| Judging pictures | 3,746 | 16 % |
| Plans | 613 | 3 % |
| Scripts | 416 | 2 % |
| Judging texts and numbers | 346 | 2 % |

(One run, the explainer, is 16,581 of the 22,914. Without it: writing what draws 56 %, judging pictures 31 %, scripts 6 %, plans 4 %, texts 2 %.)

**So a cheaper model matters for two kinds of work only: writing what draws, and judging pictures.** A cheaper script writer saves almost nothing.

## A finding nobody asked for: most of the explainer's price was the same text paid 79 times

In the explainer run the Shot artists were asked 81 times. In 79 of these questions **the first 50,437 of about 52,000 letters were the same**, letter for letter (skill, tool card, cast, the plan). It was paid in full each time, and at the price for keeping it an hour (double the normal price), although it was never read back from the store.

- Paid for this repeated text: about 8,500 of the 16,581 credits.
- If it had been read from the store after the first few: about 650 to 1,100 credits. **The same video, same model, would have cost about 9,000 instead of 16,581.** (My sum from the logged tokens. Not tried. The way to try it: put the common text into the fixed part of the question, which already is read from the store today.)
- The other known waste, everybody asked again for one careless word, was repaired on 24 December (the field `pieces`).

## Limits of this page
- Eight runs, one try each. Raw footage: three runs on Haiku.
- The day's other raw kinds (a day, explains, steps, fault, watch) were not finished when this was written.
- No number exists yet for "how often is an answer refused by the program": the app does not keep that count. It should, before models are compared.

Where from: `cache/*/app/**/logs/*.jsonl` (lines "flow job"), `research/kinds by skill/*/app run/real run.md` and `flow.json`, `research/raw to short/pack/`, `engine/flow_work.py`, `engine/lead.py`.
