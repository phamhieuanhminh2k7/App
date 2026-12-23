"""Maps many real pages, three at a time: python survey.py [name ...]   (run from the app's folder)"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = "research/kinds by skill/screen tutorial/tests/real pages/"; T = os.environ.get('TUT') or "research/kinds by skill/screen tutorial/tool/tutorial.py"
P = {"wikipedia": "https://en.wikipedia.org/wiki/Honey_bee", "osm": "https://www.openstreetmap.org/#map=14/48.8566/2.3522", "excalidraw": "https://excalidraw.com/", "tldraw": "https://www.tldraw.com/",
 "regex101": "https://regex101.com/", "regexr": "https://regexr.com/", "json": "https://jsonformatter.org/", "contrast": "https://webaim.org/resources/contrastchecker/", "oklch": "https://oklch.com/", "mdn": "https://developer.mozilla.org/en-US/docs/Web/CSS/border-radius",
 "desmos": "https://www.desmos.com/calculator", "desmos4": "https://www.desmos.com/fourfunction", "squoosh": "https://squoosh.app/", "svgomg": "https://jakearchibald.github.io/svgomg/", "crontab": "https://crontab.guru/", "caniuse": "https://caniuse.com/", "units": "https://www.unitconverters.net/", "fonts": "https://fonts.google.com/", "time": "https://www.timeanddate.com/worldclock/converter.html"}
R = {"excalidraw": "canvas", "regexr": ".CodeMirror, .editor", "desmos": ".dcg-expressionitem, .dcg-container", "desmos4": "button, [role=button]", "caniuse": "input", "regex101": "text=Regular Expression", "beewiki": "#firstHeading"}
P["beewiki"] = "https://en.wikipedia.org/wiki/Bee_bread"
def one(n):
    f = f"{HERE}orders/real pages map {n}.json"; json.dump({"title": n, "start": P[n], "stage": [700, 770], **({"ready": R[n]} if n in R else {}), "steps": [{"say": "Look at this page.", "do": "look"}]}, open(f, "w", encoding="utf-8"))
    r = subprocess.run([sys.executable, T, "map", f], capture_output=True, text=True, encoding="utf-8"); return n, r.stdout + r.stderr[-300:]
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ThreadPoolExecutor(3) as ex:
        for n, s in ex.map(one, sys.argv[1:] or P): open(f"{HERE}orders/map {n}.txt", "w", encoding="utf-8").write(s); print("=====", n, len(s.splitlines()), "lines\n" + "\n".join(l[:150] for l in s.splitlines()[:6]))
