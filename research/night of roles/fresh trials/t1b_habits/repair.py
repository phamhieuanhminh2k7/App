# leader's last look, by hand, no model: labels off (they repeat spoken numbers), peak words off the thing, no crossing at "month", fewer lines on screen 4
import sys, json, shutil, os
here="research/night of roles/fresh trials/t1b_habits"; sys.path.insert(0, here); import flow
def main():
    a=f"{here}/runs/habits"; b=f"{here}/runs/habits2"; os.makedirs(b, exist_ok=True)
    for f in ("meta.json","plan.json","carrier.json","layout.json"): shutil.copy(f"{a}/{f}", f"{b}/{f}")
    P=flow.jload(f"{b}/plan.json"); C=flow.jload(f"{b}/carrier.json"); L=flow.jload(f"{b}/layout.json")
    for e in C.values(): e["label"]=""
    for p in P["phrases"]:
        t=p["units"]
        if p["act"].lower().startswith("lift"): p["act"]="-"
        if p["place"]=="full": p["place"]="low"
        if p["place"]=="high": p["place"]="low"
    L["4"]=["Do it again","tomorrow,","on top","of yesterday."]
    flow.jdump(P,f"{b}/plan.json"); flow.jdump(C,f"{b}/carrier.json"); flow.jdump(L,f"{b}/layout.json")
    r=flow.Run("habits2"); r.build()
    with flow.safe.heavy("fresh trial t1b: check"): r.check()
    flow.video(r, f"{here}/habits.mp4")
    flow.look(r, f"{here}/stills4.png", [1.5, 14.8, 20.3, 30.8])
if __name__ == "__main__": main()
