# MY judgement (Sonnet, the lead), made on the shuffled sides of experiment.py blind: A, B or t(ie) for each difference.
# Not fully blind: I had seen both plans of script 1 before. Then code unshuffles and counts.
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
IDEA = {1:"B",5:"B",7:"B",11:"t",13:"B",14:"A",17:"B",20:"B",24:"B",28:"A",30:"A",31:"B",32:"A",34:"A",35:"t",40:"t",42:"B",47:"B",52:"A",56:"A",58:"A",60:"t",62:"t",66:"A",70:"B",74:"B",76:"t",78:"A",81:"t",84:"t",86:"t",88:"t",90:"A",92:"A",95:"A",97:"B",101:"t",105:"t"}
WORD = {2:"t",3:"t",4:"t",6:"B",8:"A",9:"A",12:"A",15:"B",18:"B",21:"B",22:"t",25:"t",26:"t",29:"B",33:"B",36:"A",37:"A",38:"B",39:"A",43:"A",45:"t",48:"B",49:"B",51:"t",53:"A",54:"A",57:"B",59:"t",61:"B",63:"t",64:"A",67:"B",68:"B",69:"B",72:"A",73:"B",75:"B",77:"t",79:"B",80:"B",82:"B",83:"B",85:"A",87:"A",93:"A",96:"t",98:"A",99:"A",102:"A",104:"A"}
WAY = {10:"t",16:"t",19:"t",23:"t",27:"A",41:"t",44:"A",46:"t",50:"t",55:"t",65:"t",71:"t",89:"t",91:"t",94:"A",100:"t",103:"t"}
def verdicts():
    items = json.load(open(os.path.join(H, "runs", "differences.json"), encoding="utf-8")); J = {**IDEA, **WORD, **WAY}
    for i in items:
        v = J[i["id"]]; other = "opus" if i["A_is"] == "sonnet" else "sonnet"
        i["better"] = "tie" if v == "t" else i["A_is"] if v == "A" else other
    return items
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    from collections import Counter
    c = {}
    for i in verdicts(): c.setdefault(i["kind"], Counter())[i["better"]] += 1
    for k, v in c.items(): print(k, dict(v), "differ", sum(v.values()))
