# python film.py <data.json> <look.js> <out.mp4>  (from the app's folder)
import os, sys
sys.path[:0] = ["engine", "research/workers by role/among us wave 2/kit"]
import safe, programs, stills
data, look, out = sys.argv[1:4]
rd = lambda f: open(f, encoding="utf-8").read()
page = out + ".page.html"
open(page, "w", encoding="utf-8").write("<!doctype html><meta charset=utf-8><body><canvas id=c width=1080 height=1920></canvas>\n<script>var LOOK=(function(){var module={exports:{}};\n" + rd(look) + "\n;return module.exports})();</script>\n<script>" +
    rd(stills.BASE + "/kit/player.js") + "</script>\n<script>const D=" + rd(data) + ",c=document.getElementById('c'),x=c.getContext('2d');function draw(t){Player.frame(x,D,LOOK,t);return c.toDataURL('image/jpeg',0.92).split(',')[1]}</script>")
with safe.heavy("among us wave 2: the video"):
    r = programs.run(["node", stills.BASE + "/kit/film.mjs", page, out, "60"], 3000, "the video")
print(r.stdout, r.stderr[-2000:]); os.remove(page)
