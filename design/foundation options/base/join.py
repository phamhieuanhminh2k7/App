# Joins every picture into one page (all.html, everything inside it, so the one file can be sent to a phone) and writes OPTIONS.md.
# usage (from the app's folder): python "design/foundation options/base/join.py"
import base64, glob, html, io, json, os
from PIL import Image
O = 'design/foundation options/'; M = json.load(open(O + 'base/options.json', encoding='utf8')); have = [os.path.basename(f)[:-4] for f in glob.glob(O + 'pictures/*.png')]
def data(n):
    im = Image.open(O + f'pictures/{n}.png').convert('RGB'); w = 1600 if 'desktop' in n else 780
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=82, method=6); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
def order(k): return sorted([n for n in have if n.startswith(k + ' ')], key=lambda n: ('phone' in n, 'start' not in n, 'after' in n))
E = html.escape; body = ''; nav = ''; md = ['# Options for the pages of tonight\'s functions (25 December 2026)', '', 'Pictures to flip through: `all.html` (one file, made for the phone). Every picture alone: `pictures/`. The pages behind them: `pages/`.', 'They are material for your own design. Parts of different options can be joined; none is recommended here.', '']
for m in M:
    nav += f'<a href="#m{m["n"]}">{m["n"]}</a>'; body += f'<section id="m{m["n"]}"><h2>{m["n"]}. {E(m["t"])}</h2>'
    md += [f'## {m["n"]}. {m["t"]}', '', '| | What it is | Clicks | Reading | What you no longer see | Pictures |', '|---|---|---|---|---|---|']
    for L, (t, what, clicks, read, lose) in zip('abc', m['o']):
        ns = order(f'{m["n"]}{L}'); body += f'<h3>{m["n"]}{L.upper()}. {E(t)}</h3><p>{E(what)}</p>'
        for n in ns:
            ph = 'phone' in n; body += f'<figure class="{"ph" if ph else "de"}"><img loading="lazy" src="{data(n)}" alt="{E(n)}"><figcaption>{E(n)}</figcaption></figure>'
        md.append(f'| **{m["n"]}{L.upper()} {t}** | {what} | {clicks} | {read} | {lose} | {", ".join(ns)} |')
    body += '</section>'; md.append('')
open(O + 'all.html', 'w', encoding='utf8').write(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Options</title><style>
:root{{color-scheme:dark}}*{{box-sizing:border-box}}body{{margin:0;background:#0e0f11;color:#eceef1;font:17px/1.45 "Segoe UI",system-ui,sans-serif;overflow-x:hidden}}nav{{position:sticky;top:0;z-index:2;display:flex;background:#16181b;border-bottom:1px solid #2b2f35}}nav a{{flex:1;text-align:center;padding:12px 0;color:#a7aeb8;text-decoration:none}}section{{padding:8px 16px 20px;max-width:1100px;margin:0 auto;scroll-margin-top:48px}}h2{{font-size:25px;line-height:1.25;margin:26px 0 6px}}h3{{font-size:19px;margin:30px 0 4px}}p{{margin:0 0 14px;color:#a7aeb8}}figure{{margin:0 0 18px}}img{{display:block;width:100%;height:auto;border:1px solid #2b2f35;border-radius:8px}}.de{{margin-left:-10px;margin-right:-10px}}.ph img{{max-width:390px;margin:0 auto;border-radius:18px}}figcaption{{color:#868e99;font-size:13.5px;text-align:center;padding-top:5px}}</style>
<nav>{nav}</nav>{body}<script>for(const i of document.querySelectorAll(".de img"))i.onclick=()=>{{const w=window.open("");if(w)w.document.write('<title>Picture</title><meta name="viewport" content="width=device-width"><body style="margin:0;background:#0e0f11"><img style="width:1280px" src="'+i.src+'">')}}</script></html>''')
if os.path.exists(O + 'base/tail.md'): md += open(O + 'base/tail.md', encoding='utf8').read().splitlines()
open(O + 'OPTIONS.md', 'w', encoding='utf8').write('\n'.join(md) + '\n'); print(len(have), 'pictures', os.path.getsize(O + 'all.html') // 1024, 'KB')
missing = [n for n in have if not any(n.startswith(f'{m["n"]}{L} ') for m in M for L in 'abc')]; print('not shown:', missing)
