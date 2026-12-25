import sys,os; sys.path.insert(0,"tools"); import mc_film
mc_film.FILM=os.path.join(mc_film.HOME,"mod4","run","film")
fr=[{"cmd":["gamemode spectator @a"]+[f"forceload add {42000+i*60-32} -32 {42000+i*60+32} 32" for i in range(0,8)],"cam":[42000,-50,-10,0,20],"fov":60,"settle":20}]
for i in range(8): fr.append({"cam":[42000+i*60,-52,-14,0,15],"fov":60,"settle":50,"file":f"f{i+1:05d}.png"})
print(mc_film.run(fr,"C:/Users/Quan/mc-film/out/ot/v3/warm",size=(360,640),name="ot3",game="mod4"))
