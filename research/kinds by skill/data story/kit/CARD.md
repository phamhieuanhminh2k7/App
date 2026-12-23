# story.json: how a data story is written (no drawing code)

The film is a row of POSTERS. A poster is a paper colour, a title of one or two short lines, ONE picture. It begins on a sentence of the script; what moves in it hangs on a WORD the voice says. Code does the rest: subtitles, places, sizes, movement, the source line.

```json
{"source": "Our World in Data, from IEA", "hero": "nor",
 "foot": {"strip": "nor"},
 "beats": [
  {"line": 1, "paper": "night", "title": "New cars in *Norway*",
   "picture": {"kind": "number", "value": "nor.2025", "unit": "%", "note": "of new cars have a plug", "say": "ninety-seven"}},
  {"line": 2, "from": "fourteen years", "paper": "cream", "title": "Not long ago", "picture": {...}},
  {"line": 3, "paper": "cream", "title": "Then it *moved*", "picture": "same"}]}
```

## A beat
- `line`: the sentence line of the script (from 1). `from`: words inside that line, if the poster shall begin later than the line does. Beats stand in the order of the film, at least 0.8 s apart; 2 to 6 s each is right.
- `paper`: `night`, `black`, `slate`, `cream`, `ice`. The paper changes when the story does (belief / truth / another year), not every time.
- `title`: at most two lines of about 22 letters (break with \n). `*words*` between stars get the strong colour: only the hero's. It says what is seen NOW, never the result before it is said.
- `picture`: one of the kinds below, or `"same"`: the picture of the beat before goes on under a new title. ALL its stops and marks are written in the first beat; their words may lie in any of the beats it spans.
- Every line of the script gets its own beat, or its title still stands while the voice has gone on.
- `source`: only if this poster's numbers come from another source than the story's.

## Numbers
Never type a number. Write a REFERENCE into numbers.json: `"nor.2025"` (series nor, year 2025) or `"fact.asked"`. A year that is not in the table cannot be used. Below 20 one decimal is shown (3.7, 1.4); when the voice rounds ("it was one"), add `"digits": 0` to the picture or say it in the `note` ("1.4, about one"). If the table is in percent, say `"unit": "%"` in every picture, columns too.

## Words
`"on": "ninety-seven"` = the exact words of the script, spelled as there, said while the picture stands. The number LANDS on that word (it starts to move before). If the words are said twice in that time add `"nth": 2`. Without `on` it is there from the beginning.

## The kinds of picture
| kind | shows | fields |
|---|---|---|
| `number` | one huge number; with `"unit": "%"` or `"of 100"` a hundred dots stand under it, so many lit | `value`, `on`, or `say` (it is there from the start and lights up once more when this word is said: for the cover), `unit`, `note` (short), `thing`: `dot` (default), or `person` ONLY when people are counted, `"hero": false` for the rival: another colour |
| `hundred` | a hundred people or dots, the lit ones change on words | `steps`: `[{"value": "wrl.1800", "note": "of 100 children died", "on": "..."}, ...]`, `unit`, `thing` |
| `columns` | 1 to 5 standing bars; the old state stays as a dashed line | `bars`: `[{"name": "their guess", "value": ref, "on": "...", "hero": true, "was": ref}]`, `was_word`: "guess", `unit`. At most one hero; `"rival": true` gives a bar the second colour |
| `line` | up to 3 lines over years, drawn by a pen that stops where you say | `hero`: series, `others`: [series], `unit`, `top`: end of the scale, `ticks`: [25, 50], `stops`: `[{"year": 2011}, {"year": 2020, "on": "seventy-five", "keep": true}]` (keep = the number stays there), `marks` |
| `race` | 2 to 7 lying bars that change places | `series`: [...], `hero`, `rival`, `divide`: 1e9, `digits`, `stops` as in line |
| `times` | how many times larger: copies of the small one are stacked | `big`: ref, `small`: ref, `names`: ["China", "United States"], `on`, `divide` |
| `part` | a part of ONE thing, huge (0 to 1) | `value`, `note`, `on` |
| `words` | huge words: a year, "?", two words | `text` ("2001", "?", "5 years"; a new line with \n), `note`, `on`, `hero`; before the `on` word a "?" stands there |

`marks` of a line, each with `on` and, if it shall go, `until` (words):
`{"kind": "band", "from": 2012, "to": 2016, "text": "4 years"}` darkens the rest; `{"kind": "ring", "year": 2012, "series": "gas", "text": "..."}`; `{"kind": "gap", "series": "usa", "year": 2023, "text": "years apart"}` measures from the hero; `{"kind": "guess", "year": 2025, "until": "..."}` a question mark swings while the pen waits (needs at least 1.5 s before the pen goes on).

## The story's own fields
- `foot`: what fills the bottom: `{"strip": "nor"}` = small bars of one series over all its years, with its name (leave it out when half the film is about another series); or `{"people": [ref, ref, ...]}` = a hundred little people, one reference per beat: how many PEOPLE this poster speaks of. Only for stories about people, and only when a little person really is a person: 84 coins are not 84 people.
- `hero`: "coal": the series the strong colour belongs to, all film long. Give it whenever the story is about one series: code then finds every place where the colour means something else.
- `divide`: 1000000000 if the table's numbers are too large to show (tonnes shown as billion tonnes); it holds for every picture, and `top` and `ticks` are then in the divided numbers. Say the unit in a title or note ("billion tonnes"); `unit` is only "%" or, for a line, letters put behind the number. `hold`: seconds the last picture stands after the last word (2.2).
- `allow`: ["5 years", "Q3"]: texts or digits of your own that are not in the table and need not be (a span of years you worked out, for example). Never a percentage: a value is a picture with a reference, not typed words.

## Rules that make it good
1. Beat 1 alone must work as a cover: the finding or a riddle, large. Give its number no `on` but `"say": "ninety-seven"`: it is there at once and lights up on its word.
2. Every number the voice says is seen, landing on its word. A number that is not said does not need to be seen.
3. One idea per poster. The hero (strong colour) is the same thing all through.
4. Two different kinds of picture at least; the main chart appears before the middle and is used for several beats with `"same"`.
5. A riddle before the turn: a guess mark, a "?" or a bar that is not there yet. Not where the subject is grave.
6. What is spoken of is in the picture: when the voice says "Norway needed six years", Norway's line stands there, with a `band` over those years.
7. In a beat longer than 7.5 s something must move on a word later than its first second (a stop, a number, a mark), or it becomes two beats. What moves within the first second of a beat is taken for its beginning.
8. The last poster is the finding, the largest picture of the film.
