import sys, json, os
sys.path.insert(0,"tools"); sys.path.insert(0,os.path.dirname(__file__))
sys.stdout.reconfigure(encoding="utf-8")
from role_run import call, call_many
D=os.path.dirname(__file__).replace("\\","/")
order=open(D+"/order.md",encoding="utf-8").read()
render=("""Write one Python module (answer with only the code, standard library only). It turns the data file described below into a picture, as data.
It must define draw(d, t) -> list of shapes for second t (0 to 60) on a 1080x1920 frame. d is the parsed JSON. A shape is a dict: {"kind": "rect"|"circle"|"line"|"text", ...} with pixel numbers and a colour.
Draw: the pitch with its lines and goal, each person as a circle with the shirt number and the name under it (attackers, defenders, keeper, referee in different colours), the ball, the scoreboard, the words on screen, the subtitle of the narrator line, the camera framing (ease between rows over 0.5 s), and the slow replay in its window. No files, no imports of third-party code, no printing.

"""+order)
if __name__=="__main__":
    r=call_many([{"role":"one haiku","model":"haiku","prompt":order,"out":D+"/a/data.json"}],run=D+"/a")
    r+=call_many([{"role":"one sonnet","model":"sonnet","prompt":order,"out":D+"/c/data.json"}],run=D+"/c")
    for x in r: print(x["role"],x["ok"],x["error"],x["dollars"],x["seconds"])
