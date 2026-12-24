import json
ORG={"A":"one Sonnet, one call a job","B":"Haiku roles; Sonnet job managers; Sonnet manager of the whole","C":"Haiku roles; Haiku job managers; Sonnet manager of the whole","D":"Haiku roles; no job managers; code joins; Sonnet manager of the whole","E":"Sonnet writes script and picture plan; Haiku draws and marks; code owns time, pauses, subtitles"}
for r in "A B1 B2 C1 C2 D1 D2 E1 E2".split():
    d=json.load(open(f'{r}/run.json')); rows=[json.loads(l) for l in open(f'{r}/ledger.jsonl',encoding='utf-8')]
    out=[f"# {r}: {ORG[r[0]]}","",f"- calls {len(rows)}, ${sum(x['dollars'] for x in rows):.4f}, {d['seconds']} s on the clock (code checks included)",
         f"- faults code found at the end: {d['final']}",f"- tries beyond the first: {d.get('tries')}",f"- manager of the whole: {json.dumps(d.get('boss'),ensure_ascii=False)}"+(" (its repair made things worse and was undone)" if d.get('boss_undone') else "")]
    for f in (1,2,3):
        try: x=json.load(open(f'{r}/fix{f}/fix.json'))
        except OSError: continue
        out.append(f"- fix{f}: {x['calls']} calls, ${x['dollars']}, {x['seconds']} s, looked: {', '.join(x['looked']) or 'code only'}; changed: {', '.join(x['changed']) or 'nothing by a model'}; length {x['length']} s; new faults {len(x['new_faults'])}")
    out+=["","Every call is in ledger.jsonl; prompts and answers in raw/."]
    open(f'{r}/RUN.md','w',encoding='utf-8',newline='\n').write("\n".join(out)+"\n")
