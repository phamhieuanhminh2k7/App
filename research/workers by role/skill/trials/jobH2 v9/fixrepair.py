import sys; H=sys.argv[1]; sys.path.insert(0,"tools"); sys.path.insert(0,H)
sys.argv=[sys.argv[0],H,"none","a"]
from flow import *
J=Job("archive"); repair(J,"a",f"{H}/a_fix1.txt",f"{H}/a_fix2.txt"); F,_,_=score(J,f"{H}/a_fix2.txt"); print(len(F)); print(say(F))
