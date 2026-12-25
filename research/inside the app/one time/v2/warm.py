import sys,os;sys.path.insert(0,"tools")
import mc_film
mc_film.FILM=os.path.join(mc_film.HOME,"mod4","run","film")
fr=[{"cmd":["gamemode spectator @a","tick unfreeze","tick rate 20"],"cam":[x,-50,0,-90,20],"fov":70,"settle":70} for x in range(41000,41540,50)]
fr.append({"cmd":["forceload add 41000 -40 41240 40","forceload add 41241 -40 41500 40"],"settle":40})
fr.append({"cam":[41000,-50,0,-90,10],"settle":60,"file":"warm.png"})
print(mc_film.run(fr,"C:/Users/Quan/mc-film/out/ot/v2/warm",size=(720,1280),name="ot2w",game="mod4"))
