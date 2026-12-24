import json
def rows(f):
    s = open(f, encoding='utf-8').read(); d = json.loads(s[s.find('{'):s.rfind('}') + 1])
    if 'stops' in d: return {str(x['year']): x for x in d['stops']}
    if 'labels' in d: return {str(x['year']): x for x in d['labels']}
    out = {}
    for g in d['stages']:
        out[f"{g['year']} prop_at"] = g['prop_at']
        for x in g['shapes']: out[f"{g['year']} {x['id']}"] = x
    return out
def diff(a, b):
    a, b = rows(a), rows(b)
    return '\n'.join(f'{k}: {a.get(k)} -> {b.get(k)}' for k in dict.fromkeys([*a, *b]) if a.get(k) != b.get(k))
