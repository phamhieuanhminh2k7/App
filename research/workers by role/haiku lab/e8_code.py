"""Small animation functions, run in Node (no browser, no file or network rights) and compared with the right values."""
from lab import *
import random, subprocess, math
def fns(s):
    r = random.Random(s); F = {}
    t0 = r.randrange(1, 4); pts = [[t0, r.randrange(0, 200), r.randrange(0, 200)]]
    for _ in range(3): pts.append([pts[-1][0] + r.choice([1, 2, 3]), r.randrange(0, 900), r.randrange(0, 900)])
    def walk(t):
        if t <= pts[0][0]: return pts[0][1:]
        for (a, x, y), (b, u, v) in zip(pts, pts[1:]):
            if t <= b: k = (t - a) / (b - a); return [x + (u - x) * k, y + (v - y) * k]
        return pts[-1][1:]
    V = r.randrange(20, 90); st = r.randrange(2, 9); d = r.choice([1, 2])
    def bar(t): k = min(1, max(0, (t - st) / d)); return V * 8 * (1 - (1 - k) ** 3)
    a = r.randrange(2, 6); b = a + r.randrange(3, 6); fd = r.choice([0.5, 1])
    def label(t): return 0 if t <= a or t >= b else min(1, (t - a) / fd, (b - t) / fd)
    N = r.randrange(2000, 90000); c0 = r.randrange(1, 4); c1 = c0 + r.choice([2, 4])
    def counter(t): k = min(1, max(0, (t - c0) / (c1 - c0))); return f'{math.floor(N * k):,}'
    base = r.randrange(300, 700); amp = r.randrange(20, 80); h0 = r.randrange(2, 6); hops = r.choice([2, 3, 4]); hl = r.choice([0.5, 1])
    def hop(t): return base - amp * abs(math.sin(math.pi * (t - h0) / hl)) if h0 <= t <= h0 + hops * hl else base
    P = ', '.join(f'at second {p[0]}: x {p[1]}, y {p[2]}' for p in pts)
    F['walk'] = (walk, [p[0] for p in pts], 'walk(t) -> [x, y]', f'a figure walks through these points. {P}.', 'Before the first time it stands at the first point, after the last time at the last point.', 'Between two points x and y change linearly with time.')
    F['bar'] = (bar, [st, st + d], 'bar(t) -> height in pixels (number)', f'a bar grows from nothing to the value {V} (8 pixels for each unit). It starts at second {st} and takes {d} s.', 'Before the start it is 0, after the end it stays at full height. It starts fast and slows down.', f'With k = (t-{st})/{d} held between 0 and 1, height = {V}*8*(1-(1-k)^3).')
    F['label'] = (label, [a, b], 'label(t) -> opacity 0..1 (number)', f'a label is on screen from second {a} to second {b}, fading in and out.', f'It is 0 before {a} and after {b}. Each fade takes {fd} s.', f'opacity = 0 if t<={a} or t>={b}, else the smallest of 1, (t-{a})/{fd}, ({b}-t)/{fd}.')
    F['counter'] = (counter, [c0, c1], 'counter(t) -> string', f'a number counts up from 0 to {N} between second {c0} and second {c1}.', 'Before it shows 0, after it shows the full number. Thousands are separated by a comma, as in 12,345.', 'The value is linear in time, rounded DOWN to a whole number.')
    F['hop'] = (hop, [h0, h0 + hops * hl], 'hop(t) -> y (number; a smaller y is higher on screen)', f'a figure stands at y {base} and from second {h0} hops {hops} times, {hl} s for each hop, {amp} pixels high.', 'Before and after the hops it stands at its y.', f'During the hops y = {base} - {amp}*|sin(pi*(t-{h0})/{hl})|.')
    return F
LEVELS = {'loose order (name and one sentence)': 1, 'medium (+ before and after)': 2, 'exact (+ the formula)': 3}
def order(F, names, level):
    out = 'Write JavaScript. ' + ('One function' if len(names) == 1 else f'{len(names)} separate functions') + ', t is the time in seconds.\n'
    for n in names:
        _, _, sig, one, two, three = F[n]
        out += f'- {sig}: ' + ' '.join([one, two, three][:level]) + '\n'
    return out + 'Answer with the code only, plain function declarations, no other text.'
JS = r'''const vm=require('vm');const d=DATA;const out=d.map(x=>{const r={};let src=x.code;for(const n of Object.keys(x.ts)){try{const c=vm.createContext({Math});vm.runInContext(src,c,{timeout:1000});r[n]=x.ts[n].map(t=>{try{return vm.runInContext(n+'('+t+')',c,{timeout:200})}catch(e){return 'ERR'}})}catch(e){r[n]=null}}return r});process.stdout.write(JSON.stringify(out));'''
def times(marks, s):
    r = random.Random(s + 1)
    core = [marks[0] - 1, marks[-1] + 1]; inner = [marks[0] + (marks[-1] - marks[0]) * k for k in (0.13, 0.31, 0.5, 0.72, 0.93)]
    return [round(x, 3) for x in core], [round(x, 3) for x in inner]
def check(items_res):
    data = []
    for r in items_res:
        m = r['meta']; F = fns(m['s'])
        code = re.sub(r'```[a-zA-Z]*', '', r['text']).replace('export ', '')
        data.append({'code': code, 'ts': {n: sum(times(F[n][1], m['s']), []) for n in m['names']}})
    p = subprocess.run(['node', '--permission', '-'], input=JS.replace('DATA', json.dumps(data)), capture_output=True, text=True, encoding='utf-8')
    got = json.loads(p.stdout)
    whole, ends, each = [], [], []
    def close(a, b):
        if isinstance(b, str): return str(a) == b
        if isinstance(b, list): return isinstance(a, list) and len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
        return isinstance(a, (int, float)) and abs(a - b) <= (0.02 if abs(b) <= 1 else 0.6)
    for r, g in zip(items_res, got):
        m = r['meta']; F = fns(m['s']); w, e = [], []
        for n in m['names']:
            core, inner = times(F[n][1], m['s']); vals = g.get(n) or [None] * 7
            oc = [close(v, F[n][0](t)) for t, v in zip(core + inner, vals)]
            w.append(all(oc)); e.append(all(oc[:2]))
        whole.append(all(w)); ends.append(all(e)); each.append(mean(w))
    return whole, ends, each
KINDS = ['walk', 'bar', 'label', 'counter', 'hop']
N = 8
if __name__ == '__main__':
    items = [{'setting': f'{model}, {lv}', 'model': model, 'prompt': order(fns(s), [k], v), 'meta': {'s': s, 'names': [k], 'k': k, 'lv': v}}
             for model, reps in (('haiku', N), ('sonnet', 5)) for lv, v in LEVELS.items() for k in KINDS for s in range(reps)]
    res = run('e8_code', items)
    whole, ends, _ = check(res)
    table(res, whole, 'E8a one function: all 7 moments right', [('before and after right', ends)])
    print('\n| function | ' + ' | '.join(dict.fromkeys(r['setting'] for r in res)) + ' |')
    for k in KINDS:
        print(f'| {k} | ' + ' | '.join(f'{100*mean([whole[i] for i, r in enumerate(res) if r["setting"] == st and r["meta"]["k"] == k]):.0f}%' for st in dict.fromkeys(r['setting'] for r in res)) + ' |')
    # many functions in one answer
    items = []
    for cnt in (1, 5, 15, 30):
        for s in range(20):
            F = {}; names = []
            for j in range((cnt + 4) // 5):
                G = fns(s * 100 + j)
                for k in KINDS:
                    if len(names) < cnt: nm = f'{k}{j+1}' if cnt > 5 else k; names.append(nm)
            items.append({'setting': f'{cnt} functions in one answer', 'prompt': None, 'meta': {'s': s, 'cnt': cnt, 'names': None}})
    def many(s, cnt):
        F = {}
        for j in range((cnt + 4) // 5):
            G = fns(s * 100 + j)
            for i, k in enumerate(KINDS):
                if len(F) >= cnt: break
                nm = f'{k}{j+1}'; fn, marks, sig, a, b, c = G[k]
                F[nm] = (fn, marks, nm + sig[len(k):], a, b, c)
        if cnt == 1:
            k = KINDS[s % 5]; fn, marks, sig, a, b, c = fns(s * 100)[k]; F = {k + '1': (fn, marks, k + '1' + sig[len(k):], a, b, c)}
        return F
    for it in items:
        m = it['meta']; F = many(m['s'], m['cnt']); m['names'] = list(F); it['prompt'] = order(F, list(F), 3)
    res = run('e8_many', items)
    # score with the matching function set
    base = fns
    def check_many(r):
        global fns
        F = many(r['meta']['s'], r['meta']['cnt']); fns = lambda s: F
        out = check([r]); fns = base; return out
    sc = [check_many(r) for r in res]
    table(res, [x[0][0] for x in sc], 'E8b exact order, many functions at once: every function right', [('single functions right', [x[2][0] for x in sc])])
