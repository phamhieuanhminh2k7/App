"""Short trial orders for real pages, tried three at a time: python trials.py [name ...]   (run from the app's folder; TUT = another copy of the tool)"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = "research/kinds by skill/screen tutorial/tests/real pages/"; T = os.environ.get("TUT") or "research/kinds by skill/screen tutorial/tool/tutorial.py"
def s(say, do, at=None, see=None, **k): return {"say": say, "do": do, **({"at": at} if at else {}), **({"see": see} if see else {}), **k}
A = {
"wikipedia": dict(start="https://en.wikipedia.org/wiki/Honey_bee", stage=[700, 770], ready="#firstHeading", steps=[
  s("Rest the pointer on *Apidae* and wait a moment.", "hover", "#mwGw", ".mwe-popups", hold=1), s("Open the *contents* here, beside the title.", "click", "#vector-page-titlebar-toc-label", "#vector-toc")]),
"osm": dict(start="https://www.openstreetmap.org/#map=14/48.8566/2.3522", stage=[800, 880], ready="text=Layers", steps=[
  s("Open *Layers* on the right.", "click", "text=Layers", "has=Cycl"), s("Choose the *Transport Map*.", "click", "has=Transport", {"js": "location.hash.includes('layers=T')"}, look="all")]),
"excalidraw": dict(start="https://excalidraw.com/", stage=[700, 770], ready="canvas", steps=[
  s("Press R for the *rectangle*.", "keys", keys="R", see={"js": "document.querySelector('[data-testid=toolbar-rectangle]')?.checked"}, look="all"),
  s("Now ^draw it with the mouse.", "drag", "canvas.interactive", {"js": "JSON.parse(localStorage.getItem('excalidraw')||'[]').length==1"}, point=[.2, .3], by=[220, 130], look="all"),
  s("Double-click inside and ^type a word.", "double", "canvas.interactive", "textarea.excalidraw-wysiwyg", point=[.35, .38], look="all")]),
"tldraw": dict(start="https://www.tldraw.com/", stage=[700, 770], ready="text=tldraw", steps=[
  s("Press R for a *rectangle*.", "keys", keys="R", see={"js": "document.querySelector('[data-testid=\"tools.rectangle\"]')?.getAttribute('aria-pressed')=='true'||document.querySelector('[data-testid=\"tools.rectangle\"]')?.getAttribute('aria-checked')=='true'"}, look="all"),
  s("Now ^draw it with the mouse.", "drag", ".tl-canvas", ".tl-shape", point=[.2, .3], by=[220, 130], look="all")]),
"crontab": dict(start="https://crontab.guru/", stage=[700, 770], ready="#input", steps=[
  s("Type *0 9 * * 1-5* here.", "type", "#input", {"js": "document.querySelector('#hr').innerText.includes('09:00')"}, words="0 9 * * 1-5", look="#hr", mark="#hr", label="in plain words")]),
"contrast": dict(start="https://webaim.org/resources/contrastchecker/", stage=[700, 770], ready="#fcolor", steps=[
  s("Go down to the *colours*.", "scroll", "body", to="#fcolor"), s("Type your *text colour* here.", "type", "#fcolor", {"js": "document.querySelector('#fcolor').value=='AAAAAA' && !document.body.innerText.includes('8.59')"}, words="AAAAAA", enter=True, look="all")]),
"oklch": dict(start="https://oklch.com/", stage=[700, 770], ready="text=OKLCH Color Picker & Converter", steps=[
  s("Paste any old *hex colour* here.", "type", "input[value='#8aab67']", {"js": "location.hash.length>3 && !location.hash.includes('0.7,0.1,130')"}, words="#ff5533", enter=True, look="all")]),
"mdn": dict(start="https://developer.mozilla.org/en-US/docs/Web/CSS/border-radius", stage=[700, 770], ready="text=MDN", steps=[
  s("Click *Try it*.", "click", "text=Try it", {"js": "scrollY>200"}, look="all"), s("And look at the example.", "look")]),
"desmos": dict(start="https://www.desmos.com/calculator", stage=[700, 770], ready="text=Add Item", steps=[
  s("Click the first *line* and type a times x squared.", "type", "text=Expression 1", "has=add slider", words="y=ax^2", clear=False, look="all")]),
"desmos4": dict(start="https://www.desmos.com/fourfunction", stage=[700, 770], ready="text=7", steps=[
  s("Press *seven*.", "click", "text=7", {"js": "document.querySelector('.dcg-mq-root-block')?.innerText.includes('7')"}, look="all")]),
"units": dict(start="https://www.unitconverters.net/", stage=[700, 770], ready="text=Temperature", steps=[
  s("Click *Temperature*.", "click", "text=Temperature", {"js": "document.body.innerText.includes('Kelvin')||[...document.querySelectorAll('option')].some(o=>o.text=='Kelvin')"}, look="all")]),
"regex101": dict(start="https://regex101.com/", stage=[700, 770], ready={"js": "document.querySelector('.cm-content') && !document.querySelector('#app-loading')"}, steps=[
  s("Type the *pattern* here.", "type", ".cm-content", {"js": "document.querySelector('.cm-content').innerText.includes('d+')"}, words="\\d+", clear=False, look="all")]),
"fonts": dict(start="https://fonts.google.com/", stage=[700, 770], ready="has=families", steps=[
  s("Click *Search* and type a name.", "type", "input[type=text], input[type=search]", {"js": "!document.body.innerText.includes('1,961 of 1,961')"}, words="Lora", enter=True, look="all")]),
"svgomg": dict(start="https://jakearchibald.github.io/svgomg/", stage=[700, 770], ready="text=Demo", steps=[
  s("Click *Demo* to load an example.", "click", "text=Demo", {"gone": "text=Paste markup"}, look="all")]),
"caniuse": dict(start="https://caniuse.com/", stage=[700, 770], ready="has=Filter features", steps=[
  s("Type *webp* in the search field.", "type", "input", {"js": "document.body.innerText.includes('Global')"}, words="webp", look="all")]),
"squoosh": dict(start="https://squoosh.app/", stage=[700, 770], ready="text=Paste", steps=[
  s("Go down to the *examples*.", "scroll", "body", by=[0, 300]), s("Click the *first one*.", "click", "button[class*=demo] #1", {"gone": "text=Paste"}, look="all")]),
"json": dict(start="https://jsonformatter.org/", stage=[1000, 1100], ready="text=Upload Data", steps=[
  s("Click the *left* box and paste your data.", "type", ".ace_content", {"js": "document.body.innerText.includes('Ada')"}, words="{\"name\":\"Ada\",\"age\":36}", clear=False, look="all")]),
"time": dict(start="https://www.timeanddate.com/worldclock/converter.html", stage=[700, 770], ready="has=Add locations", steps=[
  s("Type a *city* here.", "type", "input[placeholder*='Search for city']", "has=Japan", words="Tokyo", look="all")]),
}
# second round, after looking at what the first one showed
A.update({
"wikipedia": dict(start="https://en.wikipedia.org/wiki/Honey_bee", stage=[700, 770], ready="#firstHeading", steps=[
  s("Open the *contents* here, beside the title.", "click", "#vector-page-titlebar-toc-label", "#vector-toc"), s("And jump to any *part*.", "click", "#toc-Life_cycle a", {"js": "scrollY>1000"}, look="all")]),
"contrast": dict(start="https://webaim.org/resources/contrastchecker/", stage=[700, 770], ready="#Hex1", steps=[
  s("Go down to the *colours* you want to compare here.", "scroll", "body", by=[0, 420]), s("Type your *text colour* here, a light grey.", "type", "#Hex1", {"js": "document.querySelector('#Hex1').value=='AAAAAA' && /2\\.3\\d/.test(document.body.innerText)"}, words="AAAAAA", enter=True, look="all")]),
"oklch": dict(start="https://oklch.com/#0.7,0.1,130,100", stage=[700, 770], ready="has=OKLCH", steps=[
  s("Paste any old *hex colour* here.", "type", "[aria-label='hex/rgba CSS code']", {"js": "!location.hash.includes('0.7,0.1,130')"}, words="#ff5533", enter=True, look="all")]),
"fonts": dict(start="https://fonts.google.com/", stage=[700, 770], ready="has=families", steps=[
  s("Click *Search* and type a name of a font.", "type", "text=Search", {"js": "!document.body.innerText.includes('1,961 of 1,961')"}, words="Lora", enter=True, look="all")]),
"caniuse": dict(start="https://caniuse.com/", stage=[700, 770], ready="has=Filter features", steps=[
  s("Type *webp* in the search field.", "type", "#feat_search", "has=WebP image format", words="webp", look="all")]),
"squoosh": dict(start="https://squoosh.app/", stage=[700, 770], ready="text=Paste", steps=[
  s("Go down to the *examples*.", "scroll", "text=Paste", by=[0, 300], look="all"), s("Click the *first one*.", "click", "text=2.8MB", {"gone": "text=Paste"}, look="all"), s("And wait for it.", "look", look="all", hold=2)]),
"time": dict(start="https://www.timeanddate.com/worldclock/converter.html", stage=[700, 770], ready="has=Add locations", steps=[
  s("Type a *city* here.", "type", "#addtxt", "has=Tokyo", words="Tokyo", look="all")]),
})# third round
A["excalidraw"]["steps"] = [
  s("Press R for the *rectangle*.", "keys", keys="R", see={"js": "document.querySelector('[data-testid=toolbar-rectangle]').getAttribute('aria-pressed')=='true'"}, look="all"),
  s("Now ^draw it with the mouse, as big as you like.", "drag", "canvas.interactive", {"js": "JSON.parse(localStorage.getItem('excalidraw')||'[]').length==1"}, point=[.2, .3], by=[220, 130], look="all"),
  s("Press Enter and ^type a word.", "keys", keys="Enter", see="textarea.excalidraw-wysiwyg", look="all")]
A["wikipedia"]["steps"] = [s("This article exists in ninety-eight *languages*. Open the list here.", "click", "#p-lang-btn-label", {"js": "[...document.querySelectorAll('input')].some(e=>/language/i.test(e.placeholder)&&e.getBoundingClientRect().width>1)"}, look="all")]

def one(n):
    f = f"{HERE}orders/real pages try {n}.json"; json.dump({"title": n, **A[n]}, open(f, "w", encoding="utf-8"), indent=1)
    r = subprocess.run([sys.executable, T, "try", f], capture_output=True, text=True, encoding="utf-8"); return n, r.stdout + r.stderr[-300:]
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ThreadPoolExecutor(3) as ex:
        for n, o in ex.map(one, sys.argv[1:] or A): print("=====", n); print("\n".join(l[:900] for l in o.splitlines() if not l.startswith("ok ")))
