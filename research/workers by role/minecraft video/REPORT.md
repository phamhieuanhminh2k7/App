# Minecraft story, first half: "The Christmas truce, 1914" (24 December 2026)

**What exists:** `picture.mp4`, SILENT, 63.2 s, 1080x1920, 30 a second, filmed in the game. `stills.png` (12 stills).
NOT seen moving by anybody; judged from stills only. Not ready to post until the second half below.

## The story and the lines (Haiku, first try; facts written into the order in `order.py`)
1. In 1914, enemy soldiers stopped a war for one day.
2. British and German soldiers faced each other from their trenches.
3. In places, the trenches were only a few dozen steps apart.
4. Between them lay no man's land, cold, muddy and frosty.
5. On Christmas Eve, German soldiers put small trees with candles on top of their trenches.
6. They sang Silent Night, and British soldiers answered with carols.
7. On Christmas morning, some soldiers climbed out without weapons.
8. They met in the middle and shook hands.
9. They swapped tobacco, chocolate, food, buttons and caps.
10. In some places, they buried their dead together.
11. In a few places, they kicked a ball around.
12. Nobody had ordered it, and it did not happen everywhere.
13. The generals did not like it and made sure it never happened again.
14. The war went on for almost four more years.
15. For one day, they had stopped it themselves.

The facts are from the model's own knowledge as I wrote them; nobody checked them against a source. Read them once before posting.

## The characters (data by Haiku in `skins.json`, painted by `skins.py`)
| who | told apart by | still |
|---|---|---|
| Tom, young British private | khaki, peaked cap, blue scarf | `skin_tom.png` |
| Sergeant, British | moustache, pale stripes on the sleeves | `skin_sarge.png` |
| Karl, young German | field grey, red cap band, glasses | `skin_karl.png` |
| Otto, old German | ginger beard, grey, red cap band | `skin_otto.png` |

Flat front and back of all four: `skins flat.png`. All four showed in the game at the first try.

## Who did what
| step | who |
|---|---|
| lines, skins as data, what each figure does per line | Haiku, one call each, no repair needed |
| places, walking, seconds, camera, light, snow, the set, checks | code (`film.py`) |
| looking at stills and repairing the code | me (Sonnet). Not in the price below |

## Price
| call | model | tokens in / out | dollars | seconds |
|---|---|---|---|---|
| narrator | Haiku | 1,382 / 5,270 | 0.0028 | 21 |
| costumes (skins) | Haiku | 1,681 / 6,009 | 0.0032 | 28 |
| director (actions) | Haiku | 2,285 / 13,579 | 0.0070 | 58 |
| **total, 3 calls** | | | **0.0130** (0.012 a minute of video) | 107 |

Clock: about 70 minutes, mostly writing the code, filming the whole minute twice (15 minutes each) and waiting.
No Sonnet call: Haiku did not break. My own work as the designer is far more than the three calls and is not counted.

## Where Haiku was enough, and where not
- Enough: the lines (all limits kept), four skins with every field and clearly different, a valid action plan.
- Not enough, mended by code: its first line's picture was two far-off figures (code now opens on the handshake of
  line 8); "close" or "medium" on two figures 16 blocks apart (code shows one, then the other); items it chose
  for hands read as sticks or blades (code pockets gifts, turns "paper" into a pouch).
- Its plan is thin: singing, burying and the generals have no action of their own. The checks did not ask for one.

## What the game refused or showed wrong, and the repair (as types)
| type | repair |
|---|---|
| "Could not set the block" (17x: block already there), "No entity was found" (5x: nothing to kill) | harmless, left |
| a frozen-game command while the game was running (first skin line-up) | harmless there; film jobs freeze first |
| camera behind a wall or tree | visibility of head, chest and hips; trees counted as walls |
| two far-apart people in one picture | one picture each; a high view from behind one trench |
| rain instead of snow from a high camera | snowy biome raised to 24 blocks |
| faces too dark at dusk | earlier hour, more unseen light |
| a flat item in a hand reads as a knife | hands emptied after gifts and before the walk home |
| handshake did not read | an unseen loaded crossbow holds both arms forward |
| new skin pack copied while the old game was still closing: half a pack, game switched it off | wait until the game is gone, then copy |
| my own fault: an edit doubled part of `film.py`, later repairs went into the dead copy | found by line numbers, repaired, whole minute filmed again |

## Still wrong in the picture (from stills)
- About 23 s: a sandbag wall fills the lower half of the picture.
- About 55 to 59 s (the walk home): the figures are tiny, not all four can be made out.
- About 13 s: empty ground and a small house; dull.
- Snow is heavy, large flakes pass the lens; ground patches look square.
- Karl's glasses read as a dark bar. The sergeant's stripes read as pale patches.
- Line 6 shows no singing; line 9 shows no cap swap; line 10 shows two crosses, nobody buries; line 13 has no general
  (two soldiers crouch). The ball is a brown cube. Lines 2 and 15 look alike (single close-ups).
- Movement runs 1.5 times real speed (one game tick a picture). Nobody has watched it.

## What the second half needs
1. **Voice** through the app's code (`engine/voice.py`), the narrator's lines from `lines.json`.
2. **Re-time.** Seconds are estimated: words / 2.6, 0.35 s between lines. Write `timing.json` here as
   `[{"t0":..,"t1":..}, ...]`, 15 entries in the same order; `film.py` then moves every shot, walk and camera by
   itself. These numbers move: each line's t0 and t1, the length, the frame numbers. Then film again:
   start `game.py`, run `film.py build`, `film.py draft`, look, `film.py all`, create `run/stop_game`.
   The pack must be in the game first (`python ".../skins.py" mod`, game stopped).
3. **Music and sound effects** from `resources/` (it has a `sounds` folder; nothing chosen or listened to yet):
   quiet winter music, wind, steps in snow at 27-31 s, a soft ball kick at 42-45 s, chimes or a far choir only if
   the database has one with rights. Nothing is to be synthesized.
4. **Mix:** voice on top, music well under it; measure levels, check words by transcript.
5. **Subtitles** from the real word times, a little below the middle (y about 1080 to 1250 of 1920).
6. Before posting: the owner watches it once; the facts are checked once against a source.

## Files
`lines.json`, `skins.json`, `stage.json` (the workers' data) · `order.py`, `skins.py`, `film.py`, `game.py` · `story_pack/` ·
`run/ledger.jsonl` · `test.mp4` / `test.png` (the first 5-second test, older version) · `draft.png`
