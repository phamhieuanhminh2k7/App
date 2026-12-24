import sys, json, re
here="research/night of roles/fresh trials/t1b_habits"; sys.path.insert(0, here)
import kin
def sub(f, a, b):
    p=f"{here}/{f}"; t=open(p,encoding="utf-8").read(); assert a in t, a; open(p,"w",encoding="utf-8",newline="\n").write(t.replace(a,b,1))
sub("stage.py", '"../../kinds by skill/words on screen/tool/paints.py"', '"paints.py"')
sub("flow.py", 's.ask("orchestrator", "opus", msg)', 's.ask("orchestrator", "sonnet", msg)')
sub("flow.py", "ANSWER with ONLY these lines:", """RULES OF THIS KIND:
- One thing per film. Its colour, unit of size, the few real things beside it with TRUE sizes. It never becomes an unrelated object; a callback gives it an earlier form.
- A column is never thinner than a quarter of its height. A neighbour comes in only as the thing grows toward its size.
- Print on the thing, big, what would otherwise be printed large (a number or a word). A word printed on it or acting on it belongs to it alone, not to the words.
- A number that matters: alone first and big. Not / wrong: struck through just after it is heard, on the denying word. Gives up, fails: lean (never take the key word off screen). The biggest moment: a still hold before it, then cut or flood ON the word. But / yet: cut to the other ground. The last thought: the first look comes back, few words, still.
- A new ground only at a turn. Never the same act twice in a row. A state never says the opposite of the voice; it stays at least 1 s. Give nothing away before it is said.

ANSWER with ONLY these lines:""")
sub("flow.py", "Count carefully when the line names a count", "When the line names a count, first list the counted changes to yourself, then answer. On a time word you may act on your word or also later than your moment. Count carefully")
for a in ['"words D: stills"']: sub("flow.py", a, '"fresh trial t1b: stills"')
sub("flow.py", 'f"words D: film {os.path.basename(s.dir)}"', '"fresh trial t1b: film"')
sub("flow.py", 'f"words D: check {os.path.basename(s.dir)}"', '"fresh trial t1b: check"')
script=re.search(r"SCRIPT[^\n]*\n(.*)", open(f"{here}/job.txt",encoding="utf-8").read(), re.S)[1].strip()
T=kin.estimate(script, wpm=156); json.dump(T, open(f"{here}/times.json","w",encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(T["words"]), T["length"], [w["w"] for w in T["words"]][-20:])
