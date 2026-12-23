"""A falling block: the clock running / frozen and stepped 1 tick a picture. Where is it on the server and in the picture?"""
from lib import *
S = f"summon falling_block {X+.5} {G+13} 0.5 {{BlockState:{{id:\"minecraft:red_concrete\"}},Time:1,Tags:[\"clock_ck\"]}}"
Q = "data get entity @e[tag=clock_ck,limit=1] Pos[1]"
F = lambda i: f"f{i:05d}.png"

def frames(n, cmd, settle):
    return [{"cmd": cmd(i), "settle": settle, "file": F(i + 1)} for i in range(n)]

which = sys.argv[1:] or ["run", "nostep", "step2", "step3", "step4"]
for w in which:
    if w == "run":
        l, o = film("fall-run", [], frames(14, lambda i: ([S] if i == 0 else []) + [Q, "time query gametime"], 2))
    elif w == "nostep":
        l, o = film("fall-nostep", ["tick freeze"], frames(5, lambda i: ([S] if i == 1 else []) + [Q, "time query gametime"], 4))
    else:
        l, o = film("fall-" + w, ["tick freeze"], frames(32, lambda i: ([S] if i == 0 else []) + [Q, "time query gametime", "tick step 1"], int(w[4:])))
    n = len(os.listdir(o))
    print("\n".join(l[:14]))
    print("server y:", [round(v, 3) for v in numbers(l)])
    print("picture :", [None if not q else round(G + 7 + (640 - q[1]) / 68.2 - .5, 2) for q in (red(pic(o, i + 1)) for i in range(n))])
