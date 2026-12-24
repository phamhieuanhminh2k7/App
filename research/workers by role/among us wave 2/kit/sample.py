# a hand-written good plan, to try the checks before any worker (not used by any run)
import sys, json; sys.path[:0] = [__file__.replace("\\", "/").rsplit("/", 1)[0]]
import world, script
m = {"rooms": [{"name": n, "col": c, "row": r, "props": p} for n, c, r, p in [("LAB",0,0,["tank","console"]),("MEDBAY",1,0,["bed","bed"]),("NAV",2,0,["screen"]),("POWER",0,1,["reactor"]),("HALL",1,1,["table","plant"]),("SHIELDS",2,1,["wires"]),("ENGINE",0,2,["engine","engine"]),("STORE",1,2,["crate","crate"]),("COMMS",2,2,["console","screen"])]],
     "links": [["LAB","MEDBAY"],["MEDBAY","NAV"],["LAB","POWER"],["MEDBAY","HALL"],["NAV","SHIELDS"],["POWER","HALL"],["HALL","SHIELDS"],["POWER","ENGINE"],["HALL","STORE"],["SHIELDS","COMMS"],["ENGINE","STORE"],["STORE","COMMS"]], "meeting": "HALL"}
names = ["ANA","BEN","CAL","DOT","EVE","FIN","GUS","HAL"]; cols = ["red","blue","green","yellow","purple","orange","pink","cyan"]
c = {"crew": [{"name": n, "colour": x} for n, x in zip(names, cols)], "impostor": "ANA"}
sc = {"map": m, "cast": c, "beats": [{"do":"intro","say":"ANA is the impostor"},{"do":"task","who":"BEN","room":"LAB","say":"The crew does tasks"},{"do":"task","who":"CAL","room":"NAV","say":""},{"do":"task","who":"DOT","room":"ENGINE","say":""},{"do":"task","who":"EVE","room":"COMMS","say":""},
    {"do":"lights","say":"Lights out!"},{"do":"kill","victim":"FIN","room":"MEDBAY","say":"ANA strikes"},{"do":"find","by":"GUS","say":"GUS finds FIN"},{"do":"meeting","say":"Meeting!"},
    {"do":"votes","votes":[["ANA","BEN"],["BEN","ANA"],["CAL","BEN"],["DOT","BEN"],["EVE","BEN"],["GUS","BEN"],["HAL","CAL"]],"say":"They vote"},{"do":"eject","who":"BEN","say":"BEN was not the impostor"},{"do":"calm","say":"ANA is still here"},{"do":"kill","victim":"CAL","room":"ENGINE","say":"A second kill"},{"do":"end","say":"The impostor wins"}]}
