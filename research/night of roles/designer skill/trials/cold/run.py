# One cold subject for each trial design: a cheaper leader (Sonnet) is given ONLY that design's catalogue, sheet and look, and a new text. Counted by tools/role_run.py.
import sys, os
sys.path.insert(0, "tools")
from role_run import call_many
D = "research/night of roles/designer skill/trials"
TEXT = {
"A": "A block of ice as big as a fridge. It looks like it will last. Every hour it loses a tenth of what is left. After one hour, a tenth is gone. After seven hours, half. Your hand says it is still cold, still hard. After a day, less than a tenth is left. As small as a shoebox. Two days: a single cube. And nobody saw it go. Each hour took almost nothing. So if a little leaves your savings every month, do not wait to notice. You will notice when it is a cube.",
"B": "Brief: five campers at a lake at night; one of them has been taking the food. The others never see it happen. A lantern goes out. Someone's bag is emptied. They argue, two blame the wrong camper, and that one is sent home. The next night the food goes again.",
"C": "People were asked where their phone time goes. They guessed that of every hundred hours, fifty are for talking to friends. Take one hundred hours. The truth: friends get twelve. Short videos get forty-one. They wanted friends to get sixty. Under one hour in a hundred goes to calling family.\nTABLE OF FACTS (invented for a test): whose answer | group | hours of 100: guessed friends 50, videos 20, rest 30; real friends 12, videos 41, rest 47, of which calling family 0.6; wished friends 60, videos 5, rest 35.",
}
def read(p): return open(p, encoding="utf-8").read()
calls = []
for k, text in TEXT.items():
    words = " ".join(f"{i+1}:{w}" for i, w in enumerate(text.split()))
    system = "You plan one video of a known kind. Use only what is below.\n\n=== LOOK ===\n" + read(f"{D}/{k}/LOOK.md") + "\n=== CATALOGUE ===\n" + read(f"{D}/{k}/CATALOGUE.txt") + "\n=== SHEET ===\n" + read(f"{D}/{k}/SHEET.txt")
    prompt = ("The words, numbered:\n" + words + "\n\nAnswer with the plan only, one line a call in the sheet's form (agent, first word, last word, at most 6 words). "
              "After the plan write `MISSING:` and one line for everything the text needs that the catalogue or sheet cannot do, and `STUCK:` one line for every place where the sheet or catalogue did not tell you what to do.")
    calls.append({"role": "cold " + k, "model": "sonnet", "system": system, "prompt": prompt, "out": f"{D}/cold/{k}.txt"})
r = call_many(calls, run=f"{D}/cold", at_once=3)
print([x.get("ok") for x in r])
