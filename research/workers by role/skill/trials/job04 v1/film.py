# joins the files into one page that plays the picture (never opened in this run)
import json
r = lambda f: open(f, encoding='utf-8').read()
F = '{' + ','.join(f'"{n}":{r(n + ".json")}' for n in ('travel', 'words', 'figure')) + '}'
open('film.html', 'w', encoding='utf-8', newline='\n').write('<!doctype html><meta charset="utf-8"><canvas id="c" width="1080" height="1920" style="height:95vh"></canvas><script>' + r('stage.js') +
  '</script><script>const F=' + F + ',x=c.getContext("2d");let t0;requestAnimationFrame(function f(n){t0??=n;STAGE.paint(x,STAGE.frame(F,((n-t0)/1000)%STAGE.DUR));requestAnimationFrame(f)})</script>')
