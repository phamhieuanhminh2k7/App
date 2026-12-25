from k import *
BO=V(X+20,G,0)
def sh(f,s):
    x=X+20+2.42*f; s.move((x,G+1,0))
    boat(s,(x,G,0),ph=f*.7)
    if "pig" not in s.made:
        s.box("anc","stone",(x,G+.2,0),(.01,.01,.01))
        s.made["pig"]=[f"summon item_display {x} {G+.2} 0 {{Tags:[\"ot2\",\"ot2_pa\"]}}",f"summon pig {x} {G+.2} 0 {{Tags:[\"ot2\",\"ot2_pig\"],NoAI:1b,Silent:1b,Rotation:[-90f,0f]}}","ride @e[tag=ot2_pig,limit=1] mount @e[tag=ot2_pa,limit=1]",
         f"summon item_display {x} {G+.2} 3 {{Tags:[\"ot2\",\"ot2_ca\"]}}",f"summon minecart {x} {G+.2} 3 {{Tags:[\"ot2\",\"ot2_cart\"],NoGravity:1b,Rotation:[0f,0f]}}","ride @e[tag=ot2_cart,limit=1] mount @e[tag=ot2_ca,limit=1]"]
        man(s,"a",(x,G,-2.5),-90,armor=1,more=[f"item replace entity {{me}} armor.{q} with iron_{r}" for q,r in(("chest","chestplate"),("legs","leggings"),("feet","boots"))])
        man(s,"bolt",(x,G,-4.5),-90,skin="minecraft:entity/player/wide/zuri",head=None,more=['item replace entity {me} armor.chest with leather_chestplate[dyed_color=16766720]','item replace entity {me} armor.legs with leather_leggings[dyed_color=1613610]'])
    s.at("pa",(x-1.0,G+.45,0),-90); s.at("ca",(x,G+.2,3),0)
    s.at("a",(x,G,-2.5),-90); s.at("bolt",(x,G,-4.5),-90)
    return cam((x+7.5,G+3.2,-4),(x,G+.8,0),560,55),55
sh.mob=1
film("t1",0,0,sh,only=[12,16,20,21,22,23])
sheet([12,16,20,21,22,23],"t1.png","try",330,6)
