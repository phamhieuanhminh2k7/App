"""One picture every second of the finished video, with its subtitles -> sheet.png"""
import os, shutil, subprocess
here = "research/minecraft film/remake/figure/"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", here + "remake.mp4", "-vf", "select='not(mod(n-15\\,30))',scale=240:-1,tile=9x5", "-frames:v", "1", here + "sheet.png"], check=True)
shutil.copy(here + "sheet.png", r"C:\Users\Quan\mc-film\out\remake figure look\sheet.png")
