# The test bench: 12 sets (25 December 2026, 02:28)

Twelve sets are ready, each with raw footage, one finished reference, a card, `facts.json` and sheets of stills.
They lie in `C:\Users\Quan\raw-work\bench\` (3.7 GB, outside the app). The list with files is `READY.md` there. The cards are copied to `cards\` here.
I checked by code that every listed file exists and every card has 7 or 8 "must have" lines. I did not read or judge the cards myself: six Sonnet helpers wrote them from stills.

| Set | Footage | Reference | Licence (footage / reference) | Sound track (footage / reference) |
|---|---|---|---|---|
| set 01 person talking | 1 files, 264 s | nasa why is venus so hot.mp4, 79 s | CC BY-SA 4.0 / Public domain (NASA media) | yes / yes |
| set 02 hands making | 12 files, 121 s | patata tortilla recipe.webm, 159 s | Mixkit Free License / CC BY-SA 4.0 | no / yes |
| set 03 place journey | 1 files, 406 s | gouda cheese market film.webm, 199 s | CC BY 3.0 / CC BY-SA 3.0 | yes / yes |
| set 04 animal no speech | 6 files, 169 s | why yellowstone bison are managed.mp4, 110 s | public domain (U.S. Government work, NPS) / public domain (U.S. Government work, NPS) | yes / yes |
| set 05 screen recording | 4 files, 437 s | inkscape 1.2 is here.webm, 128 s | CC0 / CC BY 3.0 | yes / yes |
| set 06 sport movement | 12 files, 176 s | freeride skateboarding.webm, 121 s | Mixkit Free License / CC BY 3.0 | no / no |
| set 07 product | 11 files, 139 s | bmw vision neue klasse x film.webm, 76 s | Mixkit Stock Video Free License / CC BY 3.0 | no / no |
| set 08 interview two | 1 files, 709 s | down to earth new eyes.mp4, 257 s | Public domain (NASA) / Public domain (NASA) | yes / yes |
| set 09 drawn animation | 1 files, 888 s | sintel official trailer.ogv, 52 s | CC BY 3.0 / CC BY 3.0 | yes / yes |
| set 10 documentary archive | 7 files, 281 s | the eagle has landed opening.mp4, 220 s | public domain (NASA, U.S. Government work) / public domain (NASA, U.S. Government work) | yes / yes |
| set 11 science explained | 4 files, 163 s | nasa 2018 sea ice sixth lowest.mp4, 190 s | Public domain (NASA) / Public domain (NASA) | no / yes |
| set 12 work and machines | 12 files, 199 s | nasa we built orion.mp4, 97 s | Mixkit Stock Video Free License / Public domain (NASA media) | no / yes |

## Which sets to use for what
| Need | Sets |
|---|---|
| Footage and reference share a subject or a maker (best for "make it like this") | 04, 08, 09, 10, 11 (05 shares the program, 03 only the sort of place) |
| Only the manner can be copied, the subject differs | 01, 02, 06, 07, 12 |
| Speech in the footage that matters | 01, 08 (ready subtitles by NASA for 08) |
| Silent footage | 02, 06, 07, 11, 12 |

## Sources
| Source | What happened |
|---|---|
| Mixkit | works; many clips are "Restricted License" (all welding and metal ones seen): not taken |
| NASA library | works, often with subtitle files |
| Wikimedia Commons | works, but its search often says "too busy", and its file host refused two downloads (429) |
| Internet Archive | works with retries; connections are often reset |
| Pexels, Pixabay | refused programs (403); left alone |
| YouTube | not used |

## What is weak about this bench
- Free sources have few admired finished shorts. Most references are institutional or company films; all twelve are wide pictures, so none is a modern upright short with fast words on screen. This bench cannot say whether a result looks like today's best Shorts.
- Mixkit clips (02, 06, 07, 12) are polished stock, not what an ordinary person hands over. 02 shows at least three different pizzas.
- 01: everything is said twice; reference by another maker on another subject. 03: 480p, some of her own cuts possible.
- 04: the reference is more a policy film with much text than a nature film. 05: the footage already has zooms, and its speech is probably not English.
- 06 and 07: the references have no sound; 06 shows road longboarding, not park skating. 07 is cars; its licence rests on Commons' record of a YouTube import.
- 08: three voices, and the footage already switches views. 09: the film is 3D animation, not drawn; its .ogv files can give broken pictures when jumped into, so convert to mp4 first.
- 10: old video look, some clips hold several views. 11: globe pictures only, no camera footage.

## Decided by me
- One helper made two whole sets, instead of one helper per source: a set needs footage and reference that fit each other.
- Set 09's job is "a trailer from the whole film": the only free case found where raw and finished are truly the same work.
- No NC or ND licences, because the app is a product.
- The step that times the words was dropped when the order came to end early.

## Needs the owner
- Five to ten finished shorts he admires, and one real customer's raw footage. Free sources do not have these, and taste cannot be tested without them.

## What is not proven
- Nobody watched any file move or listened to one. All judged on stills, sound levels and subtitle files.
- Words with their seconds were not made for the bench. 08 (both files) and 11 (reference) have NASA's subtitles; the words in card 01 come from a small listener, unchecked. `facts.json` has a sound track field, but its speech field is empty.
- "Not edited" footage and licences are as the source pages state them.
- No workflow has been run on any set yet. The Sonnet helpers' cost in dollars was not measured (about 986,000 tokens together).
- Work ran over the order: READY.md was to exist after 30 minutes and was written only at 02:27, 70 minutes in.

## Where things are
- `cards\`: the 12 cards. `HELPERS.md`: how a set is made. `tools\find.py` searches, `tools\add.py` takes a file with its origin, `tools\finish.py` makes facts and sheets.
- In each set's folder outside the app: `footage\`, `reference\`, `sheets\`, `facts.json`, `sources.jsonl`, `CARD.md`.
