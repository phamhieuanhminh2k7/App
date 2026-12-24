"""python run.py make | python run.py look | python run.py fix  (from this folder's run dir; paths are relative to the app)"""
import sys, os, json, shutil, subprocess
sys.path.insert(0, 'tools'); from role_run import call_many
sys.stdout.reconfigure(encoding='utf-8')
D = 'research/workers by role/skill/trials/job04 v1'
read = lambda f: open(f'{D}/{f}', encoding='utf-8').read()
SHEET = read('sheet.txt')

ORDER = {
'travel': '''YOUR ROLE: "travel". You own ONE thing: when the camera arrives at each year and when it leaves, over the whole 20 seconds.
File form (NN are numbers you choose, in seconds):
{"stops":[{"year":1867,"arrive":0,"leave":NN},{"year":1891,"arrive":NN,"leave":NN}, ...]}
Rules, each is checked by code:
- exactly 5 stops, years 1867,1891,1903,1911,1934 in that order.
- first arrive is 0. last leave is 20.
- each stay (leave - arrive) is 2.0 or more.
- the camera does one thing at a time: the travel between two stops (next arrive - this leave) is 0.6 to 2.5 seconds. Longer distance in years, longer travel.
Do not add other keys. Answer with only the file.''',
'words': '''YOUR ROLE: "words". You own ONE thing: the one short line of text under each year. Code writes the year itself above it.
File form ("XXX" is what you write):
{"labels":[{"year":1867,"line":"XXX"},{"year":1891,"line":"XXX"}, ...]}
Rules, each is checked by code:
- exactly 5 labels, years 1867,1891,1903,1911,1934.
- each line: 3 to 22 characters, at most 4 words, NO digits at all.
- 1867 must contain the words "born" and "Warsaw". 1891 must contain "Paris". 1903 must contain "first" and "Nobel". 1911 must contain "second" and "Nobel" (the word "second", not "2nd"). 1934 must contain "dies" or "death".
- no fact that is not on the sheet (no prize subject, no husband, no discovery, no "first woman").
Answer with only the file.''',
'figure': '''YOUR ROLE: "figure". You own ONE thing: the drawing of one small person (Marie Curie) at five ages, made of flat simple shapes. Code puts her on the time line, scales her and moves her; you draw her standing, inside her own box.
Box: x from -120 (left) to 120 (right), y from -400 (top) to 0 (the ground). UP IS NEGATIVE. The point x=0,y=0 is the ground between her feet. Nothing may leave the box.
The five stages: 1867 a newborn baby (at most 180 high, much smaller than the adult), 1891 age 24, 1903 age 36, 1911 age 44, 1934 age 66 (not taller than 1911; adults are about 300 high).
Shapes, only these four kinds:
circle {"id":"XXX","kind":"circle","part":"XXX","colour":"XXX","x":NN,"y":NN,"r":NN}   (x,y is the centre)
rect {"id":"XXX","kind":"rect","part":"XXX","colour":"XXX","x":NN,"y":NN,"w":NN,"h":NN}   (x,y is the TOP left corner; h goes downward)
line {"id":"XXX","kind":"line","part":"XXX","colour":"XXX","x":NN,"y":NN,"x2":NN,"y2":NN,"width":NN}
poly {"id":"XXX","kind":"poly","part":"XXX","colour":"XXX","pts":[[NN,NN],[NN,NN],[NN,NN]]}
part is one of: "hair","head","body","legs","arm","face","prop". colour is a NAME from the sheet, never a hex.
Shapes are painted in list order: later ones cover earlier ones. So list the hair BEFORE the head, with the hair a bit bigger and higher than the head.
File form:
{"stages":[{"year":1867,"prop_at":NN,"shapes":[ ... ]},{"year":1891,"prop_at":NN,"shapes":[ ... ]}, ... ]}
Rules, each is checked by code:
- 5 stages, years 1867,1891,1903,1911,1934. Each has at least one shape of part "hair", "head", "body", "legs" and "prop".
- the lowest point of her legs (or of the baby's wrapping/legs) is at y between -15 and 0, never floating.
- the head is above the body; the hair touches the head.
- she changes only forward: hair colour hair_young, then maybe hair_mid, then hair_old, never back; 1867 is hair_young, 1934 is hair_old.
- from 1891 on, the body is colour "dress". No stage is drawn the same as the one before.
- "prop" is one small thing she gets at that year (your choice, e.g. a suitcase for Paris, a medal in gold for a Nobel). It appears at the second prop_at. prop_at must lie between that year's "arrive" and "leave minus 1.0" in the travel file below.
- at most 10 shapes per stage. Keep every shape flat and simple.
Answer with only the file.''' }
READS = {'travel': [], 'words': [], 'figure': ['travel']}

def job(role, extra=''):
    msg = ORDER[role] + ''.join(f'\n\nFILE {r}.json (read only):\n{read(r + ".json")}' for r in READS[role]) + extra
    n = len([f for f in os.listdir(f'{D}/calls') if f.startswith(role + '_')])
    open(f'{D}/calls/{role}_{n}.prompt.txt', 'w', encoding='utf-8').write(msg)
    return {'role': role, 'model': 'haiku', 'prompt': msg, 'system': SHEET, 'out': f'{D}/calls/{role}_{n}.out.txt'}

def run(roles, extra={}):
    for r in call_many([job(x, extra.get(x, '')) for x in roles], run=D, at_once=6):
        print(r['role'], 'ok' if r['ok'] else r['error'], f"${r['dollars']:.5f} {r['seconds']} s")
        if r['ok']:
            t = r['text']; open(f"{D}/{r['role']}.json", 'w', encoding='utf-8').write(t[t.find('{'):t.rfind('}') + 1])

def check(tag):
    p = subprocess.run(['node', f'{D}/check.js', D], capture_output=True, text=True, encoding='utf-8')
    print(f'--- check {tag}\n{p.stdout}{p.stderr}'); open(f'{D}/checks.log', 'a', encoding='utf-8').write(f'--- {tag}\n{p.stdout}')
    return [] if p.returncode == 0 else p.stdout.strip().split('\n')

def repair(tag):
    faults = check(f'{tag} first')
    for rnd in (1, 2):
        if not faults: return
        for owner in ('words', 'travel', 'figure'):        # the file others read first
            mine = [f for f in faults if f.startswith(owner + ' |')]
            if not mine: continue
            run([owner], {owner: f'\n\nYOUR FILE as it is now:\n{read(owner + ".json")}\n\nFAULTS found by code (who | second | thing | what):\n' + '\n'.join(mine) + '\nChange only what these need, answer with the whole file.'})
            faults = check(f'{tag} round {rnd} after {owner}')

os.makedirs(f'{D}/calls', exist_ok=True)
if sys.argv[1] == 'make':
    run(['travel', 'words']); run(['figure']); repair('make')

if sys.argv[1] == 'look':
    msg = ('You look once at a finished 20 second animation before the user sees it. Code checks already pass. You get the three files it is made of, not pictures. '
           'How code shows them: background colour paper; one time line at the bottom with a dot per year, spaced by years; at each stop the year (big) and the label line are at the top; '
           'the figure of that stage stands on the line, drawn from its shapes in list order (box: y negative is up, 0 is the ground); its "prop" shapes appear at prop_at; between stops the camera travels and she walks.\n'
           'Say no only for what a viewer would notice as wrong. Answer with only {"ok":true} or {"ok":false,"role":"travel|words|figure","change":"XXX"} (the one worst thing, one role).'
           + ''.join(f'\n\nFILE {r}.json:\n{read(r + ".json")}' for r in ('travel', 'words', 'figure')))
    r = call_many([{'role': 'look', 'model': 'sonnet', 'prompt': msg, 'system': SHEET, 'out': f'{D}/calls/look_{len(os.listdir(D + "/calls"))}.out.txt'}], run=D)[0]
    print(r['text'], f"${r['dollars']:.5f} {r['seconds']} s", r['error'])

if sys.argv[1] == 'lookfix':
    run(['figure'], {'figure': f'\n\nYOUR FILE as it is now:\n{read("figure.json")}\n\nThe reviewer asks: In the 1867 stage, b_body is coloured paper, the same as the background, so the body is invisible. Colour b_body dress, and raise its top to y -82 (height 77) so it meets the head.\nChange only what this needs, answer with the whole file.'})
    repair('lookfix')

if sys.argv[1] == 'fix':
    import time, diff_lib
    NOTE = 'Stay longer on the second Nobel: it is the high point. The camera must stay at 1911 for at least 4.5 seconds.'
    t0 = time.time()
    run(['travel'], {'travel': f'\n\nYOUR FILE as it is now:\n{read("travel.json")}\n\nThe user asks: {NOTE}\nChange only what this needs, keep all the rules, answer with the whole file.'})
    changed = diff_lib.diff(f'{D}/travel.v2.json', f'{D}/travel.json'); print('travel changed:\n' + changed)
    if changed:
        run(['figure'], {'figure': f'\n\nYOUR FILE as it is now:\n{read("figure.json")}\n\nThe travel file above has just changed. These rows changed (old -> new):\n{changed}\nChange only what this needs (prop_at must still lie from "arrive" to "leave minus 1.0" of its year), answer with the whole file.'})
    repair('fix')
    print('seconds', round(time.time() - t0, 1))
