"""Shared bench of the Haiku lab. Run every experiment from the app's folder: python "research/workers by role/haiku lab/eN_x.py" [--rescore]
Raw answers are kept in data/<name>.json, so a check can be changed and scored again for free."""
import sys, os, json, re
sys.path.insert(0, 'tools'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from role_run import call_many
sys.stdout.reconfigure(encoding='utf-8')
LAB = 'research/workers by role/haiku lab'
RESCORE = '--rescore' in sys.argv

def run(name, items, at_once=12):
    """items: dicts {setting, prompt, meta, model?, system?, think?, effort?, cache?}. -> the same with text, ok, dollars, seconds, tin, tout"""
    path = f'{LAB}/data/{name}.json'
    if RESCORE and os.path.exists(path):
        return json.load(open(path, encoding='utf-8'))
    folder = f'{LAB}/runs/{name}'
    os.makedirs(folder, exist_ok=True)
    before = len(open(folder + '/ledger.jsonl', encoding='utf-8').readlines()) if os.path.exists(folder + '/ledger.jsonl') else 0
    jobs = []
    for i, it in enumerate(items):
        j = {'role': f'c{i}', 'model': it.get('model', 'haiku'), 'prompt': it['prompt'], 'out': None, 'timeout': 400}
        for k in ('system', 'think', 'effort', 'cache'):
            if k in it: j[k] = it[k]
        jobs.append(j)
    res = call_many(jobs, run=folder, at_once=at_once)
    rows = [json.loads(l) for l in open(folder + '/ledger.jsonl', encoding='utf-8').readlines()[before:]]
    out = []
    for i, (it, r) in enumerate(zip(items, res)):
        mine = [x for x in rows if x['role'] == f'c{i}']
        last = mine[-1] if mine else {}
        out.append({'setting': it['setting'], 'meta': it.get('meta'), 'model': it.get('model', 'haiku'), 'ok': r['ok'], 'error': r['error'], 'text': r['text'],
                    'dollars': sum(x['dollars'] for x in mine), 'seconds': last.get('seconds', 0),
                    'tin': last.get('in', 0) + last.get('cache_read', 0) + last.get('cache_written', 0), 'tout': last.get('out', 0),
                    'cr': last.get('cache_read', 0), 'cw': last.get('cache_written', 0)})
    os.makedirs(f'{LAB}/data', exist_ok=True)
    json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
    return out

def js(text):
    """the JSON in an answer (fences and words around it allowed), else None"""
    t = text.strip()
    t = re.sub(r'^```[a-zA-Z]*\s*|\s*```$', '', t).strip()
    try: return json.loads(t)
    except ValueError: pass
    starts = [i for i in (t.find('{'), t.find('[')) if i >= 0]
    if not starts: return None
    try: return json.JSONDecoder().raw_decode(t[min(starts):])[0]
    except ValueError: return None

def mean(a): return sum(a) / len(a) if a else 0

def table(results, scores, title, extra=()):
    """scores: per result a number 0..1 or True/False; extra: (name, per-result values)"""
    print(f'\n## {title}')
    print('| setting | n | right |' + ''.join(f' {n} |' for n, _ in extra) + ' $ per call | seconds | tokens out |')
    print('|---|---|---|' + '---|' * (len(extra) + 3))
    for s in dict.fromkeys(r['setting'] for r in results):
        ix = [i for i, r in enumerate(results) if r['setting'] == s]
        line = f'| {s} | {len(ix)} | {100 * mean([float(scores[i]) for i in ix]):.0f}% |'
        for _, v in extra: line += f' {100 * mean([float(v[i]) for i in ix]):.0f}% |'
        print(line + f' {mean([results[i]["dollars"] for i in ix]):.5f} | {mean([results[i]["seconds"] for i in ix]):.1f} | {mean([results[i]["tout"] for i in ix]):.0f} |')
    bad = sum(not r['ok'] for r in results)
    if bad: print('calls that failed:', bad, [r['error'] for r in results if not r['ok']][:2])
    print(f'total ${sum(r["dollars"] for r in results):.4f}, {len(results)} calls')
