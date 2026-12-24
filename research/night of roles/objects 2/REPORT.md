# Second set of grey objects (night of 24 December 2026)

For the owner, in ten lines:
1. `sheet.png` here: in every box the first set on the left, the new one on the right, one blue word.
2. 27 objects, two angles each (54 pictures). People now have faces, hair and clothes.
3. Made with Blender (free 3D program), run without a window on your brother's graphics card. No model calls for drawing, no money.
4. Usually 2 to 5 seconds a picture; all 54 are under 3 minutes of drawing (the wait for the PC's turn was longer).
5. Rights: every download is CC0 (free to sell and hand on) and was checked a second time; the rest we made ourselves.
6. A cheap worker asks by settings: `army-in-rows rows=5 cols=8`, `office-tower floors=20`, `man view=left`, `phone picture=x.png`.
7. They are in the app's database (section `objects`, ids `clay-...`); its check passes. The database grew about 16 MB (now 108 MB).
8. Closer to your example than set 1, by my eye. Nobody else has judged them; never seen moving in a video.
9. Still plain: faces show no feeling, poses are stiff, cloth has few folds, people in big groups are small dark figures.
10. Nothing is installed into Windows and nothing is committed.

## Downloaded (all to `C:\Users\Quan\raw-work\tools\`, 2.4 GB unpacked with the archives)
| What | Download | From | Licence |
|---|---|---|---|
| Blender 4.5.18 LTS portable zip (sha256 equals the official list) | 398 MB | download.blender.org/release/Blender4.5/ | GPL (`copyright.txt`); it binds the program, not the pictures made with it |
| MPFB 2 add-on, build of 24 December (builds the people) | 45 MB | files.makehumancommunity.org/plugins/ | GPL (the program) |
| MakeHuman system assets (clothes, hair, eyes, brows) | 281 MB | files.makehumancommunity.org/asset_packs/ | "CC0" on every row of its page; authors "makehuman_system" |
| 7 used Poly Haven models + 1 left out | 17 MB | api.polyhaven.com | "CC0" on each model's page |
| Globe land shapes: already in the app | - | Natural Earth | "in the public domain" |

- Core assets, their page: "All core assets are shared under Creative Commons, CC0."
- Poly Haven: "Our assets are all licensed as CC0".
- A second checker (a separate Haiku agent, not the finder) opened all 12 licence pages: reached, as above.
- The sentence that the GPL does not bind the pictures is general knowledge: blender.org refused the program that reads pages, so it could not be quoted from the source. Open blender.org/about/license once.
- Poly Haven models by: Nazar Borodavka (glass), Ethan Simon-Law (megaphone), James Ray Cock and Yann Kervran (clock), Miroslav Turura (ladder), John Malcolm (books), Ulan Cabanilla (desk), Josh Dean (bulb).
- Models are only in `raw-work`; the app holds finished pictures and cards.

## Refused (also in `resources/REFUSED.md`)
Old laptop (a name plate on it), five pieces of clothing with the MakeHuman logo, two shoes with a brand's sign or stripes; blender.org's web pages, its extension site and kenney.nl refuse programs and were left.

## The set
People: man, woman, man-casual, woman-casual, man-older, group of three, crowd, army in rows, infinity sign of people.
Things: office tower, house, door, pile of paper, desk with computer, phone, name badge, coins, light bulb, rocket, trophy, brain, globe, magnifying glass, megaphone, alarm clock, ladder, books.

## How a worker asks
`python "research/night of roles/objects 2/ask.py" list` shows every object and its settings.
`... ask.py army-in-rows rows=5 cols=8 view=left out=army.png` returns one line of JSON: file, size, where it stands, corners of a screen or name field. A wrong setting comes back as a plain sentence. The same ask twice is not drawn twice (`asked/`).
Poses: man stand/point/wave, woman stand/point, man-casual stand/hips, woman-casual stand/wave. Check: `python test_ask.py`, 20 ok (draws nothing). Five asks were also drawn and looked at (army, tower, man from the left, phone with a picture, badge).
Not built: a tool in the engine that calls `ask.py` (the engine was not to be changed), so today `res_find` / `res_fetch` give the ready pictures only.
It needs this PC's `raw-work\tools` (Blender and the figures); `python run.py people.py <folder>` rebuilds the figures (about 25 s).

## Speed
54 pictures at 1024: median 3.1 s, 1.8 to 5.3 s (clock, brain, globe are the slowest), 169 s in all. Graphics card (Cycles HIP, 48 samples, denoised), 6 threads at most, under the engine's lock, four pictures a turn. Others held the lock most of the time.

## A library of 100 objects (guess)
About 70 more. Drawing: under 15 minutes. Disk: about 45 MB more in the database. Model work: a thing by code is 5 to 30 lines; a downloaded one is a licence check and a few lines. A few hours of a Sonnet worker, plus looking.

## What still separates these from the example's objects
- Faces are smooth with no expression; eyes are plain.
- Few poses (no sitting, walking, carrying); arms can look stiff.
- Cloth folds come mostly from the garment's drawn texture, not its shape.
- Nothing in the example was measured side by side (only its written description and earlier stills): "closer" is my eye.
- No motion: these are stills; the badge does not flip and the paper does not fall.
- Both sets are in the database, so a search may give the older `grey-...` one. Removing the first set's cards is your choice.

## Files
`things.py` (objects), `kit.py` (clay, forms, downloads), `studio.py` (camera, light, shadow), `people.py` (figures), `run.py` (Blender under the lock), `ask.py`, `test_ask.py`, `set.py`, `cards.py`, `sheet.py`, `contact.py`, `out/`.
Lead's own work (not the product's price): one Sonnet 5.6 worker for about an hour and one Haiku licence check (93 thousand tokens).
