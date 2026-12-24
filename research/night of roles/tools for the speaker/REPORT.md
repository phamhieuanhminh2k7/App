# The speaker cut out, and where the face is (24 December 2026, night)

## For the owner, in 10 lines
1. Use the FINE model for the final picture of a stretch that puts something behind him, the QUICK one for drafts.
2. Why fine: much sharper; keeps whole hands the quick one lost; no dark smudges on a black sweater; wide shot works.
3. Its price: about 3 to 3.5 seconds a picture on this PC's graphics card (7 without it). The quick one: 0.15 to 0.3.
4. One video minute, only the stretches the edit needs (about a quarter): fine 20 to 25 minutes, quick 2 minutes.
5. Cheaper mix: fine on every 3rd picture and fill between: about 9 minutes; fine for calm parts, not for fast hands.
6. Fine still fails in places: the laptop blinks in and out, the microphone is cut away, a dark moving hand can vanish.
7. So place the word or crowd behind his head and shoulders, and leave the desk part of the picture as filmed.
8. Faces: now a second small model (YuNet). Close and wide pictures: every face found, wide ones included.
9. Downloaded on your "You can go download it" (25 and 224 MB and a 0.2 MB file), outside the app; delete the folder to undo.
10. Judged from still pictures, nothing watched moving. Nothing is wired into the app yet.

## Fine against quick (20 stills and 2 x 2 seconds of a moving hand; sheets `compare_1..4.jpg`, `motion_*_fine*.jpg`)
| | quick (MediaPipe) | fine (BiRefNet lite) |
|---|---|---|
| hair | good, soft on one side | crisp, a few strands kept or cut |
| white shirt, hands | a hand missing in 3 stills | hands whole, fingers clean |
| black on black | soft dark smear low down | clean edge |
| microphone, laptop | come with him, ragged holes | sometimes kept, sometimes cut away (it picks "the subject") |
| wide shot, two men | dark blobs, one man once | both, with their chairs |
| moving hand, white shirt | vanished about 4 pictures | held in all but 1 |
| moving hand, black sweater | vanished 3 pictures | still vanishes about 8 of 60 pictures; laptop blinks |
| shimmer, every picture (of 1000 still edge dots) | 75 and 38 | 37 and 163 (the 163 is the blinking laptop) |

- Fine every 3rd / 6th, carried from the picture before and after (against fine every picture): differs 0.6% / 1.3% of the
  person on average, worst picture 20% / 19% with the fast white-shirt hand (ghost, see-through hand), 4% / 7% with the
  other. **Every picture for moving hands; every 3rd at most for calm talk; not every 6th.**
- Seconds a picture, at most 6 processor threads: fine 3.0 (stills) to 3.6 (in a row) on the graphics card at 1920x1080
  AND at 960x540 (the model always looks at 1024x1024, so half size saves only writing); 7.3 on the processor alone;
  first picture 11 s plus 5 s to load. Carried pictures 0.2 to 0.3.
- Needed stretches of a one-minute video, about 400 pictures at 30 a second: fine every picture 20 to 24 min (processor
  alone about 50), every 3rd about 9, every 6th about 5, quick 1.5 to 2.5 (half size 0.5 to 1). Worked out, not run whole.
- One "giant word behind him" of 1.5 s is 45 pictures: under 3 minutes fine.

## Downloaded (all into `C:\Users\Quan\raw-work\tools-env\`, never the app's folder)
| File | Size | From | Licence line at the source |
|---|---|---|---|
| `models\birefnet\BiRefNet-general-bb_swin_v1_tiny-epoch_232.onnx` | 224,005,088 B | github.com/ZhengPeng7/BiRefNet releases v1 | "MIT License"; README: "yes, the released weights may be used commercially, provided you comply with the MIT License" |
| `models\yunet\face_detection_yunet_2023mar.onnx` | 232,589 B | github.com/opencv/opencv_zoo | "All files in this directory are licensed under MIT License" |
| `onnxruntime-directml` 1.24.4 (into `venv\`) | 25,112,253 B | pypi.org | "MIT License, Copyright (c) Microsoft Corporation" |

- **To check before selling:** BiRefNet's author says some of its training pictures are non-commercial and that in his own
  assessment (his words: not legal advice) this does not bind users of the model. A risk, however small.
- **Left out:** `u2net_human_seg` (176 MB): the program around it is free, but I found no licence for these weights and the
  people pictures they learned from have their own terms. Unclear, so not fetched.
- The venv uses the PC's other packages (`--system-site-packages`); one package was added to it, nothing system-wide.

## The tools (this folder)
- `face.py VIDEO -o faces.txt [--from --to --step --json]`: a row per half second: view number, faces (x y w h), the
  widest free room. The 49 s example is 99 rows (3.5 KB). A new view number = the picture changed.
- `cutout.py VIDEO --from S --to S -o FOLDER [--model fine] [--every 3] [--width 960] [--masks-only]`: see-through PNGs.
  How: MediaPipe's small person model on a square round each face, the edge drawn along the real picture,
  still parts of the edge kept from the picture before. Faces searched every 8th picture.
- Checks (free): `test_face.py` (16), `test_cutout.py` (12). Proof: `prove.py`, `motion.py NAME FROM TO`, `bench.py`, `compare.py`.
- Both take the engine's heavy lock in short turns, use at most 6 of 12 threads, below normal priority.

## What they stand on, licences
| Thing | Licence | In a product |
|---|---|---|
| MediaPipe 1.5.0 (program) | Apache-2.0 (read in its package) | yes, keep the notice |
| its models: BlazeFace short (230 KB), selfie segmenter (250 KB), face landmarker (3.8 MB) | Apache-2.0 on Google's model cards (from memory, cards not opened tonight) | read the cards once before selling |
| OpenCV 5.1 headless | Apache-2.0 | yes |
| NumPy | BSD | yes |
| FFmpeg on this PC (only to cut the test stills) | a GPL build | do not ship this build |

All were already in `C:\Users\Quan\raw-work\kit\` (put there earlier today, 03:47 to 03:48, by other work; where from, I did
not see). Set `TOOLS_PY` / `TOOLS_MODELS` to point elsewhere. These run with the PC's own Python; the fine model also does (on the processor), and on the graphics card with
`C:\Users\Quan\raw-work\tools-env\venv\Scripts\python.exe`.

## The quick path in more detail
- Cut-out: white shirt good, holes between arm, laptop and table edge; black sweater smears into the black (shows on a
  light page, not on a dark one); wide shot rough, not for effects. Burned-in words of the example stay in any cut-out.
- Motion: head, hair, body steady. Keeping still parts cut the shimmer from about 320 to 75 and 38 (of 1000).
- Seconds a picture: 0.14 to 0.29 at 1920x1080, 0.045 to 0.09 at 960x540 (higher ones may be other agents' load), plus
  writing a see-through PNG 0.074 / 0.023 (813 / 301 KB) or a mask only 0.013 / 0.005 (57 / 17 KB). Write masks only.
  Face table: a minute of video in about 40 s with MediaPipe.
- `--every 2` or `3` saves little with the quick model (the edge work is the cost) and is worse: use every picture.
  Every picture of a whole minute: 6 to 11 min full size (1.5 GB of PNG), 2 to 3 half size.
- MediaPipe faces (now only the fallback): close views 16/16 after asking "are there eyes and a mouth" (before that
  hands and ears were boxed in 6 stills); wide shots almost nothing, only rough "?" head places.

## What they cannot do
Hair strand by strand; a fast or edge-on dark hand; tell the desk things from the man reliably; say who is speaking.
Two people close together were not tested. A giant word or a drawn page with a person can be reported as a "?" head.

## What a server would change later
A big matting model made for video, on a strong card, only for the asked stretches: hair, dark hands and the desk would
hold, and the owner's PC does nothing. My guess, not measured.
