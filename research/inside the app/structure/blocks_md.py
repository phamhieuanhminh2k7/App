# blocks.md out of the project's skill file: the works with their agents, and inside every box who is there and what passes between them. Free. Run from the app's folder.
#   python "research/inside the app/structure/blocks_md.py" [file.flow] [out.md]
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
why_no_reviewer = {      # {agent id: why its box has no reviewer}; an empty text is shown as "not said yet"
    "words_beside": "code measures every line of words against every face, thing, edge and big word, names the exact fault to the worker, and moves in what reaches over the edge; the Eye sees the finished stills anyway.", "words_collar": "code measures every line of words against every face, thing, edge and big word, names the exact fault to the worker, and moves in what reaches over the edge; the Eye sees the finished stills anyway.", "words_page": "code measures every line of words against every face, thing, edge and big word, names the exact fault to the worker, and moves in what reaches over the edge; the Eye sees the finished stills anyway.",
}
def tables(form):
    """the names of the tables in a step's form: {"cast": [ ... ], "orders": [ ... ]} -> cast, orders"""
    f = str(form or ""); m = f.find("{"); depth = 0; out = []; k = m; quote = False
    if m < 0 or m > 3: return []
    while 0 <= k < len(f):
        c = f[k]
        if c == '"' and f[k - 1] != "\\":
            if not quote and depth == 1 and (n := re.match(r'"([^"]+)"\s*:', f[k:])): out.append(n[1]); k += n.end(); continue
            quote = not quote
        elif not quote:
            if c in "{[": depth += 1
            elif c in "}]":
                depth -= 1
                if not depth: break
        k += 1
    return list(dict.fromkeys(out))
def first(t):
    """the first sentence of an order that says what the work is (not only who one is)"""
    t = " ".join(" ".join(l for l in str(t or "").splitlines() if not l.startswith("#")).split()); S = re.split(r"(?<=[.!?])\s", t); t = S[1] if len(S) > 1 and re.match(r"You are the [\w ]{1,45}\.$", S[0]) else S[0]; return (t if len(t) <= 170 else t[:170].rsplit(" ", 1)[0] + " ...").replace("|", "/")
def box(a, b):
    S = b["steps"]; of = {s["id"]: s for s in S}; T = lambda i: of[i].get("title") or i if i in of and not of[i].get("code") else f"code `{i}`" if i in of else f"`{i}`"; out = ["| Who | Model | One work | Reads | Gives |", "|---|---|---|---|---|"]
    for s in S:
        if s.get("code"): out.append(f"| code `{s['id']}` | none | made by code | {', '.join(T(x) for x in s.get('reads') or []) or 'all before it'} | facts or drawings for the next |"); continue
        r = s.get("role") or "worker"; reads = [T(x) for x in s.get("reads") or []]; h = s.get("hears"); e = s.get("each")
        if h: x = f"{T(h['of'])} (of `{h['table']}` only its own lines)"; reads = [x if q == T(h["of"]) else q for q in reads] if T(h["of"]) in reads else [*reads, x]
        if s.get("sees"): reads.append("pictures")
        kind = {"json": "", "text": "a text", "code": "code"}[s.get("answers", "json")]; g = "table " + ", ".join(f"`{x}`" for x in tables(s.get("form"))) if not kind and tables(s.get("form")) else kind or "a form"
        if isinstance(e, dict): g += f"; one worker for each row of `{e.get('table') or e.get('by')}` from {T(e['of'])}" + (", none when it is empty" if e.get("none") == "skip" else "")
        if s.get("sends"): g += "; faults go back to the one named in `to`"
        out.append(f"| {'**' + (s.get('title') or s['id']) + '**' if r != 'worker' else s.get('title') or s['id']} ({r}) | {(s.get('model') or 'haiku').capitalize()} | {first(s.get('works'))} | {'; '.join(reads) or '-'} | {g} |")
    if not any(s.get("role") == "reviewer" for s in S): out += ["", f"No reviewer: {why_no_reviewer.get(a['id']) or 'not said yet'}"]
    return out
def main(f):
    with open(f, encoding="utf-8-sig") as h: d = json.load(h)
    N = {r["id"]: r.get("name") or r["id"] for r in d.get("resources", [])}; A = d["agents"]; G = {}; blocks = lambda a: [s["block"] for s in a.get("steps") or [] if s.get("block")]
    for a in A: G.setdefault(a.get("work") or "", []).append(a)
    m = lambda a: "a team" if blocks(a) else f"one {a['model'].capitalize()}" if a.get("model") else "code"; W = lambda b: [s for s in b["steps"] if not s.get("code") and (s.get("role") or "worker") == "worker"]
    out = [f"# {d.get('name') or os.path.splitext(os.path.basename(f))[0]}: who is inside every box", "", f"Made by `blocks_md.py` out of the skill file. {sum(bool(blocks(a)) for a in A)} boxes are teams, with {sum(len(W(b)) for a in A for b in blocks(a))} workers to choose from.", "", "| Work | Agents of it |", "|---|---|"]
    out += [f"| {w} | {', '.join(a['name'] + ' (' + m(a) + ')' for a in L)} |" for w, L in G.items() if w] + [f"| {a['name']} | the only one ({m(a)}) |" for a in G.get("", [])]
    for w, L in sorted(G.items(), key=lambda x: not x[0]):
        T = [a for a in L if blocks(a)]
        if T: out += ["", f"## {w or 'Agents that are the only one of their work'}"]
        for a in T:
            gives = [N.get(x, x) for s in a["steps"] for x in s.get("gives") or []]; out += ["", f"### {a['name']}", f"Into the box: {', '.join(N.get(x, x) for x in a.get('reads') or []) or '-'}. Out of it: {', '.join(gives) or '-'}.", ""]
            for b in blocks(a): out += box(a, b)
    return "\n".join(out) + "\n"
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:]; f = a[0] if a else os.path.join("skills", "Talk Short (form 3).flow"); o = a[1] if len(a) > 1 else os.path.join(HERE, "blocks.md")
    if not os.path.isfile(f): raise SystemExit(f"not there yet: {f}")
    t = main(f)
    with open(o, "w", encoding="utf-8", newline="\n") as h: h.write(t)
    print(f"{o}: {len(t)} letters")
