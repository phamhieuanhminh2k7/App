"""The wardrobe: soldiers of any war by picking words.
  python wardrobe.py make order.txt --to <folder>   builds the units and men of an order      [--look sheet.png] a picture of them
  python wardrobe.py list [word]                    everything that can be picked; with a word only what has it
  python wardrobe.py ready | things [name ..]       fills the studio's data: six men of every uniform, the common things
An order is lines:  unit germans_1916 = ww1_german men=8 seed=3 side=german
                    man CAPTAIN = ww1_german rank=officer face=old beard=moustache hair=brown skin=pale hat=officer state=muddy name="Captain Weber" in=germans_1916"""
import sys, os, re, json, shlex, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
import castlib, dress, medieval as M, uniforms as N
DATA = os.environ.get('STUDIO_DATA', '').replace('\\', '/'); READY = 6
COLOURS = {**N.HAIR, **dict(red='#a3262a', scarlet='#b8322c', blue='#27375c', light_blue='#7c90a6', sky='#71859f', green='#3d6b4f', dark_green='#2f4636', olive='#6a6a45', khaki='#8a7c4e', field_grey='#6f7566', yellow='#d0b054', gold='#cfa13a', orange='#c0702c', purple='#6d3a78', pink='#c08a8a', tan='#b7a47a', butternut='#86694a', steel='#a9b0b5')}
FACES = list(M.FACES) + ['firm', 'panic']; ALL = [*M.FACES, *M.MORE]; MUDDY = dict(mud=5.5, splash=.15, facemud=.10, dirt=1.2)
TAGS = {'cap': 'hat or helmet: on; off with a bare head', 'bare': 'hair: on only with a bare head', 'sword_in': 'hilt in the scabbard: off while the sword is in a hand', 'canteen': 'canteen', 'arrows': 'arrows in the quiver', 'crown': 'the crown', 'crown_piece': 'a lily of the crown', 'crown_broken': 'where the lily is missing'}
KEYS = dict(rank='private and ' + ' '.join(sorted({r for d in N.U.values() for r in d['ranks']})), face=' '.join(N.LOOK), beard=' '.join(N.BEARDS), style='hair: ' + ' '.join(N.STYLES), hair=' '.join(N.HAIR), skin=' '.join(N.SKIN), eyes=' '.join(N.EYES), hat='none ' + ' '.join(dress.HAT), state='clean muddy', size='.9 to 1.1',
            coat='a colour', facing='a colour (collar, cuffs)', legs='a colour', hat_colour='a colour', gloves='a colour', scarf='a colour', cloak='a colour', sash='a colour', plume='a colour', name='"Captain Weber"', like='1 to 6: dressed as that man of the line', side='german, union ..', seed='a number', men='how many', people=' '.join(N.P), weapon='a thing')
KEYS['in'] = 'the unit whose folder he goes to'
KEYS['chest'] = 'bare (no shirt, no armour: skin from the belt up)'


class Wrong(Exception): pass


def pick(word, table, what):
    if word in table: return table[word]
    raise Wrong(f'{what} "{word}" does not exist. There is: {" ".join(table)}.')


def col(w, table, what):
    if re.fullmatch(r'#[0-9a-fA-F]{6}', w): return w.lower()
    return pick(w, {**COLOURS, **table}, what)


def read(path):
    """the jobs of an order: (folder, uniform, number in the line, seed, words)"""
    jobs, units = [], {}
    for ln, raw in enumerate(open(path, encoding='utf-8-sig'), 1):
        line = re.sub(r'(^|\s)#(?![0-9a-fA-F]{6}\b).*', '', raw).strip()
        if not line: continue
        try:
            m = re.fullmatch(r'(unit|man)\s+([\w-]+)\s*=\s*(\S+)\s*(.*)', line)
            if not m: raise Wrong('a line reads: unit NAME = uniform men=8 ..   or   man NAME = uniform rank=officer ..')
            kind, name, uni, rest = m.groups(); pick(uni, N.U, 'The uniform'); name = name.lower(); o = {}
            for w in shlex.split(rest):
                k, _, v = w.partition('='); k = {'cap': 'hat', 'helmet': 'hat', 'hat_color': 'hat_colour', 'trousers': 'legs'}.get(k, k)
                if not v: raise Wrong(f'"{w}" has no value: write {k}=something.')
                pick(k, KEYS, 'The word'); o[k] = v
            for k in ('men', 'seed', 'like'):
                if k in o and not o[k].isdigit(): raise Wrong(f'{k} is a whole number, not "{o[k]}".')
            seed = int(o.get('seed', sum(map(ord, name)) % 997)); wear(uni, 1, seed, o)
            if kind == 'unit': units[name] = uni; jobs += [(f'{name}/{name}_line_{i}', uni, i, seed, o) for i in range(1, int(o.get('men', 6)) + 1)]
            else: jobs.append((name, uni, 0, seed, o))
        except (Wrong, ValueError) as e: raise Wrong(f'line {ln}: {e}')
    out = []
    for f, uni, i, seed, o in jobs:
        if not i:
            home = o.get('in', '').lower() or next((u for u, k in units.items() if k == uni), 'people')
            f = f'{home}/{f}'
        out.append((f, uni, i, seed, o))
    return out


def wear(uni, i, seed, o):
    """all words of one man: uniform, its variation, rank, chance, and last what was picked"""
    u = N.U[uni]; r = np.random.default_rng([seed, i, sum(map(ord, uni))]); ch = lambda l: l[int(r.integers(len(l)))]; P = pick(o.get('people', u['people']), N.P, 'people'); rank = o.get('rank', 'private'); n = i or int(o.get('like', 1))
    L = lambda s, k: s.split()[(n * k + seed) % len(s.split())]                                 # neighbours in the line never get the same
    sp = dict(skin=N.SKIN[L(P['skin'], 1)], hair=N.HAIR[ch(P['hair'].split())], eyes=N.EYES[ch(P['eyes'].split())], beard=u['beards'][(n + seed) % len(u['beards'])], style=ch(['short', 'flat', 'shock', 'messy', 'short']), brow=int(r.integers(1, 3)), tired=round(float(r.uniform(.15, .5)), 2), dirt=round(float(r.uniform(.2, .8)), 2), cap_tilt=(float(r.integers(-3, 3)), 0, float(r.integers(-3, 4))))
    for k, p in (('gaunt', .25), ('age', .2), ('freckles', .15), ('stout', .2), ('long_nose', .2)): sp[k] = int(r.random() < p)
    if castlib.hexc(sp['skin']).mean() < 110: sp['hair'] = N.HAIR[ch(['black', 'black', 'dark'])]; sp['eyes'] = N.EYES['dark']
    sp.update(u['wear']); va = u['vary'][(n - 1) % len(u['vary'])] if rank == 'private' else {}; sp.update(va)
    if rank != 'private': sp.update(pick(rank, {'private': {}, **u['ranks']}, 'For ' + uni + ' the rank')); sp['dirt'] = .25; sp['cap_tilt'] = (0, 0, 0)
    if sp.get('woman'): sp.update(beard='none', gaunt=0, stout=0, brow=1)
    if 'coat_paint' not in sp or not sp.get('plate'):                                            # no two coats have quite the same colour
        j = 1 + float(r.uniform(-.07, .07)); sp['coat'] = re.sub(r'#\w{6}', lambda m: '#%02x%02x%02x' % tuple(int(min(255, v * j)) for v in castlib.hexc(m[0])), sp['coat'], count=1)
    for w in o.get('face', '').split(',') if o.get('face') else []: sp.update(dict(gaunt=0, age=0, freckles=0, stout=0, long_nose=0) | pick(w, N.LOOK, 'The face'))
    for k, t in (('beard', N.BEARDS), ('style', N.STYLES)):
        if k in o: sp[k] = pick(o[k], {x: x for x in t}, 'The ' + k); k == 'style' and sp.update(long=int(o[k] == 'long'))
    for k, t in (('hair', N.HAIR), ('skin', N.SKIN), ('eyes', N.EYES)):
        if k in o: sp[k] = col(o[k], t, 'The colour')
    if 'hat' in o: pick(o['hat'], {'none': 1, **dress.HAT}, 'The hat'); o['hat'] != sp.get('hat') and [sp.pop(k, None) for k in ('hat_col', 'hat_col2')]; sp['hat'] = o['hat']
    for k, q in (('coat', 'coat'), ('facing', 'facing'), ('legs', 'legs'), ('hat_colour', 'hat_col'), ('gloves', 'gloves'), ('scarf', 'scarf'), ('plume', 'plume')):
        if k in o: c = col(o[k], {}, 'The colour'); sp[q] = re.sub(r'#\w{6}', c, sp[q], count=1) if q in ('coat', 'legs') and '#' in sp.get(q, '') else c
    for k in ('cloak', 'sash'):
        if k in o: sp['gear'] = {**sp.get('gear', {}), k: col(o[k], {}, 'The colour')}
    if 'chest' in o: pick(o['chest'], {'bare': 1}, 'The chest'); [sp.pop(k, None) for k in ('over', 'over_skirt', 'shoulder', 'emblem', 'facing', 'sleeve', 'under', 'plate', 'breast')]; sp.update(cut='bare', coat='bare SKIN', sleeves='none', low=8.5, extra=[x for x in sp.get('extra') or [] if x != 'pelt'])
    if sp.get('plate') and sp.get('hat') == 'none': sp['hat'] = None
    pick(o.get('state', 'clean'), {'clean': 1, 'muddy': 1}, 'The state'); return {k: v.replace('SKIN', sp['skin']) if isinstance(v, str) else v for k, v in sp.items()}


def small(ims, pals={}):
    """pictures with one palette of 255 colours and see-through: half the size"""
    H = np.concatenate([im.reshape(-1, 4) for im in ims]); H = H[H[:, 3] > 0][:, :3]; pal = Image.fromarray(np.resize(H, (-(-len(H) // 256), 256, 3))).quantize(255, Image.Quantize.MEDIANCUT); out = []
    for im in ims: q = Image.fromarray(im[..., :3]).quantize(palette=pal, dither=Image.Dither.NONE); a = np.array(q); a[im[..., 3] == 0] = 255; p = Image.fromarray(a); p.putpalette((pal.getpalette() + [0] * 768)[:768]); out.append(p)
    return out


def write(t, d, info, faces=None, states={}):
    os.makedirs(d, exist_ok=True); assert t.PH <= 256, f'{t.name}: the picture of its parts is {t.PH} high, the studio takes 256'
    for s, q in {'': t, **{'__' + k: v for k, v in states.items()}}.items():
        small([q.img['parts']])[0].save(f'{d}/parts{s}.png', transparency=255)
        if faces:
            for ex, im in zip(faces, small([q.faces[e][0] for e in faces])): im.save(f'{d}/skin_{ex}{s}.png', transparency=255)
    t.info = info; j = t.data(); used = {b['tag'] for b in t.boxes if b['tag']}
    if faces: j['faces'] = {e: dict(skin=f'skin_{e}.png', beard_down_px=dress.men.JAW.get(e, 0) if 'beard' in t.bones else 0) for e in faces}; j['states'] = {s: dict(skin=f'skin_<face>__{s}.png', parts=f'parts__{s}.png') for s in states}; j['tags'] = {a: TAGS.get(a, a) for a in sorted(used)}
    json.dump(j, open(d + '/figure.json', 'w', encoding='utf8'), separators=(',', ':'))


def one(job):
    f, uni, i, seed, o, to, look = job; u = N.U[uni]; sp = wear(uni, i, seed, o); name = f.split('/')[-1]; now = o.get('state', 'clean'); faces = FACES if i else ALL; s0 = sum(map(ord, name)) * 7 + seed * 131
    if sp.get('stout'): sp['stout'] = 1
    both = {k: dress.man(name, {**sp, **(MUDDY if k == 'muddy' else {})}, s0, faces) for k in ('clean', 'muddy')}; t = both.pop(now); r = np.random.default_rng(s0)
    info = dict(who=o.get('name') or u['about'].split(':')[0] + (f', line {i}' if i else ', ' + o.get('rank', 'private')), role=f.split('/')[-1].upper() if not i else f.split('/')[0].upper() + ' LINE', side=o.get('side', u['side']), scale=float(o.get('size', round(float(r.uniform(.97, 1.04)) * (.95 if sp.get('woman') else 1), 3))), uniform=uni, state_now=now, weapon=o.get('weapon', u['weapon']))
    write(t, f'{to}/{f}', info, faces, both); return f, len(t.boxes), (picture(t, both) if look else None)


def picture(t, both={}):
    W = Image.new('RGB', (360, 300), (150, 150, 128)); show = ('cap', 'sword_in', 'canteen', 'arrows', 'crown', 'crown_piece') if t.sp.get('hat') not in (None, 'none') else ('bare', 'sword_in', 'canteen', 'arrows')
    for n, (yaw, q, x) in enumerate(((25, t, 0), (205, t, 130))): v = castlib.View(150, 300, 7.6, (0, 18.5, 0), yaw, 8, bg=(150, 150, 128), ss=1); v.draw(q, {'visor': (-62, 0, 0)} if 'visor' in t.bones else None, None, {**q.img, 'skin': q.faces['calm'][0]}, show); W.paste(v.out(), (x, 0))
    v = castlib.View(90, 75, 1.9, (0, 18.5, 0), 20, 5, bg=(150, 150, 128)); v.draw(t, None, None, {**t.img, 'skin': t.faces['calm'][0]}, show); W.paste(v.out(), (275, 110)); return np.array(W)


def sheet(ims, path, cols): h, w = ims[0].shape[:2]; rows = -(-len(ims) // cols); W = np.full((rows * h, cols * w, 3), 120, np.uint8); [W.__setitem__((slice(i // cols * h, i // cols * h + h), slice(i % cols * w, i % cols * w + w)), im) for i, im in enumerate(ims)]; Image.fromarray(W).save(path)


def make(jobs, to, look=None):
    t0 = time.time(); jobs = [(*j, to, bool(look)) for j in jobs]
    if len(jobs) < 3: res = [one(j) for j in jobs]
    else:
        with ProcessPoolExecutor(min(10, len(jobs))) as ex: res = list(ex.map(one, jobs))
    if look: sheet([r[2] for r in res], look, 6)
    return res, time.time() - t0


def listing(word=''):
    wr = lambda head, words: [f'{head}: {" ".join(words)}']; import weapons as W; L = ['UNIFORMS (each lies ready as <uniform>/<uniform>_line_1..6)']; L += [f'  {k}: {u["about"]}. Ranks: private {" ".join(u["ranks"])}. Weapon: {u["weapon"] or "none"}' for k, u in N.U.items()]
    L += ['WORDS of a man or unit, each as word=value'] + ['  ' + ' '.join(k for k, v in KEYS.items() if v == 'a colour') + ' facing (collar and cuffs): a colour'] + [f'  {k}: {v}' for k, v in KEYS.items() if 'a colour' not in v and k not in ('men', 'seed')] + ['  men (how many, of a unit) seed (other chance, other men): a number'] + ['COLOURS: #rrggbb or ' + ' '.join(COLOURS)] + wr('THINGS (hold=.. or thing ..)', [n for n in W.ALL if '_pole' not in n and 'flag' not in n]) + wr('FLAGS (they stand; to hold one write its name with _pole behind: hold=flag_us_1863_pole, eagle_roman_pole)', [n for n in W.ALL if 'flag' in n and '_pole' not in n]); return [l for l in L if word.lower() in l.lower()]


def main(a):
    opt = {a[i][2:]: a[i + 1] for i in range(len(a) - 1) if a[i].startswith('--')}; words = [w for i, w in enumerate(a) if not w.startswith('--') and not (i and a[i - 1].startswith('--'))]; cmd = words[0] if words else ''
    if cmd == 'list': print('\n'.join(listing(words[1] if len(words) > 1 else '')))
    elif cmd == 'make' and len(words) > 1:
        to = opt.get('to', DATA + '/wardrobe').replace('\\', '/'); res, s = make(read(words[1]), to, opt.get('look')); print('\n'.join(f'{r[0]}  ({r[1]} boxes)' for r in res)); print(f'{len(res)} people in {s:.1f} s, in {to}')
    elif cmd == 'ready': res, s = make([(f'{k}/{k}_line_{i}', k, i, 7, {}) for k in (words[1:] or N.NAMES) for i in range(1, READY + 1)], DATA + '/wardrobe', opt.get('look')); print(f'{len(res)} people in {s:.1f} s')
    elif cmd == 'things': import weapons; weapons.write_all(DATA + '/wardrobe/common', words[1:], opt.get('look'))
    else: print(__doc__)


if __name__ == '__main__':
    try: main(sys.argv[1:])
    except Wrong as e: sys.exit(str(e))
