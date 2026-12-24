# Takes the real drawings out of our own three test videos and writes each form as a small picture (svg) with a simple face.
# usage: python "design/foundation options/base/art.py"      (from the app's folder)
import json, os, re
B = 'research/night of roles/whole road/'; O = 'design/foundation options/assets/'
dec = json.JSONDecoder()
def first(t):
    i = t.find('{'); d = dec.raw_decode(t[i:])[0]; return d.get('drawings', d)
got = {}
for v in ('v1', 'v2', 'v3'):
    t = open(B + v + '/out/page.html', encoding='utf8').read(); found = {}
    for m in re.finditer(r'"([a-z ]+)":\s*(?=\{"size":)', t):
        try: found[m.group(1)] = dec.raw_decode(t[m.end():])[0]
        except Exception: pass
    if not found:
        try: found = first(open(B + v + '/out/drawer answer.txt', encoding='utf8').read())
        except Exception: found = {}
    got[v] = {k: list(x['forms']) for k, x in found.items()}
    for k, x in found.items():
        for f, parts in x['forms'].items():
            w, h = x['size']; s = ''
            for p in (parts if isinstance(parts, list) else []):
                if not isinstance(p, dict) or 'd' not in p: continue
                s += f'<path d="{p["d"]}" fill="{p.get("fill") or "none"}"' + (f' stroke="#26304a" stroke-width="{p.get("lw", 7)}" stroke-linejoin="round"' if p.get('line') else '') + '/>'
            if x.get('face'):
                a, b, c = x['face']; r = c * .13
                shut = f in ('asleep', 'dead')
                for sx in (-1, 1):
                    ex = a + sx * c * .24
                    s += f'<path d="M{ex-r} {b}q{r} {r} {2*r} 0" fill="none" stroke="#26304a" stroke-width="7" stroke-linecap="round"/>' if shut else f'<circle cx="{ex}" cy="{b}" r="{r}" fill="#fff" stroke="#26304a" stroke-width="5"/><circle cx="{ex}" cy="{b}" r="{r*.5}" fill="#26304a"/>'
                s += f'<path d="M{a-c*.12} {b+c*.24}q{c*.12} {c*.1} {c*.24} 0" fill="none" stroke="#26304a" stroke-width="7" stroke-linecap="round"/>'
            open(O + f'{k} {f}.svg'.replace(' ', '-'), 'w', encoding='utf8').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-8 -8 {w+16} {h+16}">{s}</svg>')
print(json.dumps(got, indent=0))
