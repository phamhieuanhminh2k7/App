"""The words of the test video with a second for each word, and the tool that finishes a remake.

There is no sound file of the video on this PC, so the seconds are ESTIMATED: the 45.1 seconds are shared out
over the words by their length, with a short breath after each sentence. Everybody uses the same seconds.

    python "research/minecraft film/remake/timing.py"                    writes timing.json and prints the beats
    python "research/minecraft film/remake/timing.py" finish <frames folder> <out.mp4>
        joins f00001.png ... (30 a second) and lays the subtitles over them, one or two words at a time
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LENGTH = 45.1
FPS = 30
FRAMES = round(LENGTH * FPS)  # 1353

BEATS = [
    ("claim", "Realistic crafting recipes would break Minecraft."),
    ("button 1", "One button takes a whole block of oak planks to craft, which is way too much."),
    ("button 2", "If you actually cut the planks into buttons, you would get over 80 of them, or a button this big."),
    ("cake 1", "A cake is only this large."),
    ("cake 2", "But in reality, you need 3,000 L of milk, over 50 kilos of wheat, two sugar, and one egg to craft it,"),
    ("cake 3", "which would make it around this size."),
    ("boat 1", "A boat takes five entire wood blocks to craft,"),
    ("boat 2", "which would make it just a tiny bit bigger than its original size."),
    ("boat 3", "I think you can fit slightly more people in it now."),
    ("tools 1", "Anyways, now for some tools."),
    ("tools 2", "You need six wood blocks and an iron ingot for a shield,"),
    ("tools 3", "and three stone blocks and two sticks for a stone axe."),
    ("tools 4", "I think you can see where this is going."),
    ("end", "Combine these two and you get the largest set of tools ever."),
]


def words():
    out, weights = [], []
    for beat, text in BEATS:
        for w in text.split():
            out.append({"beat": beat, "word": w})
            weights.append(len(w.strip(".,")) + 2 + (4 if w[-1] in ".?!" else 1 if w[-1] == "," else 0))
    total, t = sum(weights), 0.0
    for o, k in zip(out, weights):
        o["start"] = round(t, 2)
        t += LENGTH * k / total
        o["end"] = round(t, 2)
    return out


def beats(ws):
    rows = []
    for beat, text in BEATS:
        mine = [w for w in ws if w["beat"] == beat]
        rows.append({"beat": beat, "start": mine[0]["start"], "end": mine[-1]["end"],
                     "first frame": round(mine[0]["start"] * FPS) + 1, "last frame": round(mine[-1]["end"] * FPS),
                     "words": text})
    return rows


def subtitles(ws):
    """One or two words at a time, as he does it."""
    out, i = [], 0
    while i < len(ws):
        a = ws[i]
        two = i + 1 < len(ws) and a["word"][-1] not in ".?!," and len(a["word"]) + len(ws[i + 1]["word"]) <= 12
        b = ws[i + 1] if two else a
        out.append((a["start"], b["end"], (a["word"] + (" " + b["word"] if two else "")).strip(",")))
        i += 2 if two else 1
    return out


def finish(frames, mp4):
    ws = words()
    ass = os.path.join(frames, "subs.ass")
    with open(ass, "w", encoding="utf-8") as f:
        f.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 720\nPlayResY: 1280\n\n[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, "
                "Outline, Shadow, Alignment, MarginL, MarginR, MarginV\n"
                "Style: s,Consolas,62,&H00FFFFFF,&H00000000,&H80000000,1,1,4,2,2,40,40,470\n\n[Events]\n"
                "Format: Layer, Start, End, Style, Text\n")

        def ts(x):
            return f"{int(x // 3600)}:{int(x // 60 % 60):02d}:{x % 60:05.2f}"
        for a, b, text in subtitles(ws):
            f.write(f"Dialogue: 0,{ts(a)},{ts(b)},s,{text}\n")
    here = os.getcwd()
    os.chdir(frames)  # so that the subtitle file needs no path inside the filter
    try:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", "f%05d.png",
                        "-vf", "ass=subs.ass", "-pix_fmt", "yuv420p", "-crf", "16", "-frames:v", str(FRAMES),
                        "out.mp4"], check=True)
    finally:
        os.chdir(here)
    os.replace(os.path.join(frames, "out.mp4"), mp4)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "finish":
        finish(sys.argv[2], sys.argv[3])
        print(sys.argv[3])
    else:
        ws = words()
        with open(os.path.join(HERE, "timing.json"), "w", encoding="utf-8") as f:
            json.dump({"length": LENGTH, "fps": FPS, "frames": FRAMES, "estimated": True,
                       "beats": beats(ws), "words": ws}, f, indent=1)
        for r in beats(ws):
            print(f'{r["start"]:5.1f}-{r["end"]:5.1f}  f{r["first frame"]:04d}-f{r["last frame"]:04d}  '
                  f'{r["beat"]:9s} {r["words"]}')
