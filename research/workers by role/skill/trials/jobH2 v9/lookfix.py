import sys, json
H=sys.argv[1]; sys.path.insert(0,"tools"); sys.path.insert(0,H)
from runb import *
old=open(f"{H}/b_placer1.txt",encoding="utf-8").read(); ch=load(f"{H}/b_look1.txt") if False else open(f"{H}/b_look1.txt",encoding="utf-8").read()
place("lookfix", order_placer(J)+f"\n\nYOUR EARLIER ANSWER:\n{old}\n\nA VIEWER WOULD NOTICE:\n{ch}\nChange only what these need; every other row stays letter for letter. If a point is not true, leave it and say so in \"note\". Answer with the whole JSON object.","b_placer2.txt")
F,n,_=score("b_placer2.txt"); print(len(F),n); print(say(F)); print(open(f"{H}/b_placer2.txt",encoding="utf-8").read())
