import sys, os
sys.path.insert(0,"tools"); sys.path.insert(0,os.path.dirname(__file__))
from run import render, D
from role_run import call
x=call(D+"/shared","renderer","sonnet",render,D+"/shared/render.py")
print(x["ok"],x["error"],x["dollars"],x["seconds"])
