# Proves the placing tool by numbers, without making any sound: (1) no files, (2) files of silence, (3) pieces of the film's OWN voice under the names of the request, as test signals.
# The films of this check go to a working folder and are never kept as results: nobody is meant to hear them.   python tool/test_sound.py
import os, sys, json, shutil, wave
import numpy as np
from scipy.io import wavfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import part as P
sys.stdout.reconfigure(encoding="utf-8"); HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); film = os.path.join(HERE, "combined", "new.mp4"); D = "C:/Users/Quan/kinds-work/part/sound test"; shutil.rmtree(D, ignore_errors=True); os.makedirs(D)
R = {"moments": [{"id": "s1", "at": 5.03, "kind": "a dull heavy hit", "long": .4, "loud": "strong"}, {"id": "s2", "at": 37.73, "kind": "a light tick", "long": .3, "loud": "soft"}, {"id": "s3", "at": 52.33, "kind": "a deep burst", "long": .8, "loud": "middle"}], "music": [{"id": "m1", "from": 7, "to": 50, "kind": "one low held note"}]}
v = P.samples(film); ok = 0
def say(what, good, more=""):
    global ok; ok += bool(good); print("ok   " if good else "WRONG", what, more)
rep, m = P.place_sounds(film, R, [], f"{D}/none.mp4"); say("no file: nothing placed, every row named", not rep["placed"] and sorted(rep["without a file"]) == ["m1", "s1", "s2", "s3"]); say("no file: the film's sound is the same", np.array_equal(P.samples(f"{D}/none.mp4"), v))
wavfile.write(f"{D}/s1 silent.wav", 48000, np.zeros((24000, 2), np.int16)); rep, _ = P.place_sounds(film, R, [f"{D}/s1 silent.wav"], f"{D}/silent.mp4"); say("a silent file is named, not placed", rep["not usable"] and not rep["placed"], rep["not usable"])
cut = lambda a, b, n, g=1.0, lead=0: wavfile.write(f"{D}/{n}.wav", 48000, np.concatenate([np.zeros((lead, 2)), v[int(a * 48000):int(b * 48000)] * g]).astype(np.float32))
cut(26.6, 27.2, "s1 test", .02, 9600); cut(28.0, 28.5, "s2 test", 1.6); cut(26.6, 28.6, "s3 test"); cut(10, 30, "m1 test"); cut(10, 11, "extra"); F = [f"{D}/{x}" for x in sorted(os.listdir(D)) if x.endswith("test.wav") or x == "extra.wav"]
rep, m = P.place_sounds(film, R, F, f"{D}/placed.mp4"); print(json.dumps(rep, indent=1)); B = {x["id"]: x for x in rep["placed"]}
for x in R["moments"]:
    say(f"{x['id']}: loudness as asked", abs(B[x["id"]]["against the voice dB"] - P.LOUD[x["loud"]]) < .5, B[x["id"]]["against the voice dB"]); only = {**R, "music": [], "moments": [x]}; _, mm = P.place_sounds(film, only, F, f"{D}/one.mp4"); a = np.abs(mm).max(1); w = float(np.argmax(a > a.max() * .1)) / 48000; say(f"{x['id']}: begins on its moment", abs(w - x["at"]) < .02, f"{w:.3f} for {x['at']}")
say("music lies under the voice", B["m1"]["under the voice dB"] < -15, B["m1"]["under the voice dB"]); say("music shorter than asked is told, not repeated", "note" in B["m1"]); say("a file without a row is named", rep["files without a row"] == ["extra.wav"]); say("no overload", rep["loudest point dB"] <= -.9, rep["loudest point dB"]); say("the voice between the sounds is untouched", rep["voice untouched where no sound lies"])
y = P.samples(f"{D}/placed.mp4"); say("the film keeps its length", abs(len(y) - len(v)) < 4800, f"{len(y) / 48000:.2f} s"); say("pictures untouched", P.same_outside(film, f"{D}/placed.mp4", [])["outside, the worst picture"] == 0)
bad = P.request_faults({"moments": [{"id": "s1", "at": 5, "kind": "hit", "long": 3, "loud": "loud"}, {"id": "s1", "at": 5.1, "kind": "a hit", "long": .2, "loud": "soft"}], "music": []}, [], 50); say("a poor request is sent back", len(bad) >= 3, bad); shutil.rmtree(D)
print(ok, "checks good")
