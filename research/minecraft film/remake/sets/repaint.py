from kit import *
c = ["say SETS-BEGIN paint", f"fill 4991 {G} 506 5009 {G + 5} 512 cyan_terracotta replace white_terracotta", f"fill 5021 {G} 450 5035 {G + 5} 462 bricks replace white_terracotta", "say SETS-END paint"]
print(mc_film.run([{"cam": cam((5010, G + 6, 485), (5010, G, 490)), "settle": 40}, {"cmd": c, "settle": 5}], OUT + " trial", name="sets")); mistakes(["paint"])
