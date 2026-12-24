# How long each part takes (24 December 2026)
Three raw takes. Measured on this PC, held at 7 of its 12 lanes and low priority, each heavy step ALONE: **waiting for the lock is not in these numbers** (it is in the last row). Made by `times.py`; the numbers lie in `raw-work\pack\app\<name>\times.json`. These are films already posted, so packed small; the same minutes straight from a phone are several times larger (a guess: 60 to 130 MB a minute).

| | picot | funk | fiona |
|---|---|---|---|
| Footage | 4:25 wide | 14:43 wide | 8:55 upright |
| Finished short | 61 s | 37 s | 33 s |
| **1 Getting it there** (a sum) | 36 MB | 100 MB | 79 MB |
| upload at 5 / 20 / 50 megabits a second | 58 / 15 / 6 s | 161 / 40 / 16 s | 126 / 32 / 13 s |
| the 480-wide copy instead | 4.3 MB: 7 / 2 / 1 s | 23 MB: 37 / 9 / 4 s | 43 MB: 69 / 17 / 7 s |
| **2 Seeing:** speech to text | 103 s | 253 s | 108 s |
| faces, hands, camera | 46 s | 110 s | 62 s |
| stills for the eyes | not timed | not timed | 9 s |
| **3 Thinking** (Haiku): eyes | 6 s, 4 credits | 12 s, 9 | 13 s, 10 |
| reading | 30 s, 4 | 88 s, 13 | 68 s, 10 |
| what stays | 11 s, 2 | 21 s, 3 | 12 s, 2 |
| **4 The full short:** cut | 52 s | 43 s | 21 s |
| subtitles drawn | 49 s | 31 s | 17 s |
| sound lifted, check | 29 s | 26 s | 16 s |
| *together* | *130 s, 37 MB* | *100 s, 15 MB* | *54 s, 37 MB* |
| **5 The preview, 480 wide:** cut small | 9 s | 17 s | 8 s |
| subtitles laid on | 13 s | 9 s | 6 s |
| *together* | *22 s, 5.3 MB* | *26 s, 4.5 MB* | *14 s, 6.7 MB* |
| Footage in to preview, nothing else running, no upload, without the stills (about 10 s) | 3:40 | 8:30 | 4:40 |
| Footage in to full short | 5:30 | 9:45 | 5:20 |
| What the runs in the app really waited for the lock (cut and film) | 44 minutes | 48 minutes | over 2.5 hours, with seeing and one repair |

## The whole chain on a small copy first (tried on picot and funk)
| | picot | funk |
|---|---|---|
| making the copy (480 wide) | 8 s | 20 s |
| seeing on the copy | 152 s (footage 149) | 343 s (footage 363) |
| words heard, copy / footage | 732 / 717 | 1,832 / 1,820 |
| a face found, share of the pictures, copy / footage | 100% / 100% | 8% / 6% |
| cut small and preview, from the copy | 30 s | 19 s |

- **It works**: the preview from the copy shows the same cut and the same subtitles (looked at side by side on stills). For this the plan of the footage was used; the agents were not asked again on the copy's own words.
- **It saves the upload, not the work.** At 5 megabits a second the user sees something 51 s sooner (picot) or 2 minutes sooner (funk), minus the 8 to 20 s the copy takes on the PC; a phone's own time for it is not known. At 50 megabits a second it saves almost nothing. For fiona the copy is hardly smaller (43 of 79 MB: upright, dark and grainy) and takes 33 s to make: there it is not worth it at this packing. With true phone footage, several times larger, the gain grows with the size.
- **The preview itself saves 40 s to 2 minutes** against the full short: 14 to 26 s instead of 54 to 130.
- **What takes longest is hearing the words**: more than half of everything before the preview. It runs on the processor here. A faster ear (a graphics card, or a paid service) is the one change that would be felt; not tried.

`preview.py` does this by hand; the app has no preview step yet.
