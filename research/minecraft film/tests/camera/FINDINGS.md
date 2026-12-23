# Camera moves: findings (23 December 2026, plot x = 3000)

I looked at the sheets, not at the clips moving. Smoothness is judged by numbers. Roll, through blocks and most limits were
filmed on the old mod (before 08:39).

## Works
- **All the basic moves**, 60 pictures each: push in, pull out, slide, rise, orbit, turn of the head, zoom, hard cut.
  Code: `paths.py`, used in `moves.py`:
  `shots(move((X+.5,G+4,-17), (X+.5,G+4,-8), mid, mid, 60, smooth))` · `orbit(mid, 13, 3, -90, 30, 60)` ·
  `turn((X+.5,G+3,-12), 35, -35, 15, -10, 60, smooth)`. A cut is only the next frame with another `cam`.
- **Easing**: `linear`, `smooth` (slow start and end), `slow_start`, `slow_end`.
- **Smooth zoom**: `zoom()` + `zoom_finish()`. Film slightly wider, cut each picture to the exact angle.
- **Sideways tilt (roll)**: the game has none. `roll_finish()` turns the pictures afterwards. 12 degrees costs 1.35 times
  enlargement, so film wider (`fov` 86 for a look of about 70).
- **Through blocks**: yes. A close block fills the picture; once inside it, it is not drawn at all, and what is behind appears
  at once (a jump of 2.7 in the check).
- **Sizes**: 1080 x 1920 and 540 x 960 both came out at exactly that size, with true detail.

## The check: `smooth.py`
`python "research/minecraft film/tests/camera/smooth.py" <folder> [--cuts 31]`
"Pace" compares each step with the 3 steps before and after.

| Pace | Meaning |
|---|---|
| 0.90 to 1.13 | every good clip here |
| under 0.55 | the picture before, again (seen: 0.00 to 0.06) |
| over 1.6 | one place skipped (seen: 1.7 to 2.0), three skipped (3.5), or a cut |

- `jerky` (made on purpose) was caught at exactly the planted places: 21, 22 and 41.
- Blind spots: steps so slow that nobody sees them are not judged; a wanted cut must be named with `--cuts`. The
  limits come from one set.

## Settle
- **New mod (after 08:39): 0, 1, 2 and 3 were all clean**, 60 pictures each. For a moving camera the smallest is 0.
- Old mod: 0 and 1 repeated pictures; 2 was clean once and failed in three other clips.
- **Cut of 22 blocks to the other side of the set: complete at settle 0** (8 of 8).
- **Far jump (from another plot)**: after the mod's own 60 ticks the set was complete, but the ground at the horizon was
  still fading in during the first 4 pictures (`arrive horizon sheet.png`). Give the first hidden frame `settle` 40.
  Measured once, on ground that had been made before.

## Limits
- **Field of view 30 to 110.** Anything else is refused and silently becomes **70** (log: `Illegal option value 29 for FOV`).
- **The game shows 1.1 times the `fov` you ask for** (measured later, in the remake): `zoom_finish` should count with it.
- **Pitch** stops at 90 and -90: no upside down.
- **What vanishes with distance** (`vanish sheet.png`): chest between 62 and 66 blocks; pig between 82 and 90; display block
  between 90 and 98, but with `view_range:5f` still there at 108; armor stand and plain blocks still there at 108.
- **Straight up**: clear at 150 above the ground, almost gone in the haze at 190, nothing at 230. Sideways beyond 108 not
  tested (plot rule).

## Does not work / traps
- Zoom by `fov` alone: whole degrees make it stop and jump (`zoom whole degrees.mp4`, kept as the bad example).
- An uncut picture among cut ones is sharper and shows as a jump; `zoom()` now cuts every one.
- Clouds move by the clock. Filming single bad pictures again later puts other clouds in them: film the whole clip again.

## Not tried
Following a moving thing; shake; motion blur; clips longer than 2 seconds; roll above 12 degrees; night, rain; ground never
visited before; settle after big building (only the camera moved here).

## What the tool lacks
- `fov` with decimals: no cutting afterwards.
- Roll in the mod: no loss of sharpness.
- Clouds off or still: single pictures could be filmed again.
- An error when `fov` is outside 30 to 110: now it is silently 70.
