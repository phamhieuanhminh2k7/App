import sys; H=sys.argv[1]; sys.path.insert(0,"engine"); sys.path.insert(0,H)
from stills import sheet
sheet("research/workers by role/pictures/trial jobH2 v9.png",[
 ("(a) one Haiku alone: $0.043 making, faults by code 0 first try","a:a_keep.txt"),
 ("(b) the skill's way (Sonnet draws, Haiku places, code walks and films, Sonnet look): $0.061, faults by code 0 -> 0","b:b_placer2.txt,b_drawer1.txt"),
 ("(c) one Sonnet alone: $0.144 making, faults by code 2 -> 0 after 1 repair","c:c_whole2.txt")])
print("sheet done")
