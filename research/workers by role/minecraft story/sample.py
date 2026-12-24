import sys, json
sys.path.insert(0, "research/workers by role/minecraft story"); sys.path.insert(0, "tools")
import lib
sk = lambda t: {"skin_colour":"#c99a78","hair_colour":"#3a2a1a","hair_style":"short and neat","eye_colour":"#333333","top_colour":t,"top_detail":"white collar and three black buttons","legs_colour":"#333333","shoes_colour":"#111111","mark":"a flat cap"}
d = {"characters":[{"id":i,"name":i,"skin":sk(c)} for i,c in zip(lib.IDS,["#c03028","#2f7d32","#2a4fa0","#222222"])],
"door":{"x":[2999,3000],"z":8},
"sets":["fill 2992 -60 8 3008 -55 8 minecraft:bricks","fill 2999 -60 8 3000 -59 8 minecraft:air",'summon text_display 3000.000 -56.000 7.900 {text:{text:"HALE BANK"},billboard:"center"}'],
"lines":[{"t0":0.3,"t1":3.3,"text":"A boy in red runs to the widow.","about":["pip","mara"]},
{"t0":3.6,"t1":7.0,"text":"Mara in green hurries to the bank door.","about":["mara"]},
{"t0":7.4,"t1":10.6,"text":"Jonas comes to stand behind her.","about":["jonas","mara"]},
{"t0":11.0,"t1":15.0,"text":"Then the banker in black steps out.","about":["hale"]},
{"t0":16.0,"t1":19.5,"text":"He goes back and shuts the bank door.","about":["hale"]}],
"actors":[{"id":"pip","at":[3007.5,0.5],"yaw":90,"moves":[{"t0":0.4,"t1":2.4,"to":[3002.5,0.5]}],"looks":[{"t":2.5,"at":"mara"}]},
{"id":"mara","at":[3001.5,0.5],"yaw":180,"moves":[{"t0":3.6,"t1":6.6,"to":[3000.5,6.5]}],"looks":[{"t":2.6,"at":"pip"}]},
{"id":"jonas","at":[2993.5,4.5],"yaw":-90,"moves":[{"t0":7.4,"t1":10.0,"to":[3000.5,4.5]}],"looks":[{"t":10.1,"yaw":0}]},
{"id":"hale","at":[3000.0,11.5],"yaw":180,"moves":[{"t0":11.0,"t1":13.5,"to":[3000.0,7.3]},{"t0":16.0,"t1":18.0,"to":[3000.0,11.5]}],"looks":[{"t":13.6,"at":"mara"}]}],
"events":[{"t":18.5,"cmd":"fill 2999 -60 8 3000 -59 8 minecraft:dark_oak_planks"}],
"shots":[{"t0":0,"t1":3.4,"from":[3004,-58,-7],"to":None,"look":[3003,-59,0.5],"fov":50},
{"t0":3.4,"t1":7.2,"from":[3006,-58,0],"look":"mara","fov":50},
{"t0":7.2,"t1":10.8,"from":[2997,-58,-4],"look":"jonas","fov":60},
{"t0":10.8,"t1":15.5,"from":[3004,-58,1],"look":"hale","fov":50},
{"t0":15.5,"t1":20,"from":[2996,-58,0],"look":[3000,-59,8],"fov":55}]}
if __name__ == "__main__":
    f = lib.check(d); print(*f, sep="\n"); j = lib.job(d); print(len(j), lib.check_job(j)); print(j[20]["cmd"])
