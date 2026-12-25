import os, sys, time; sys.path.insert(0, "tools"); import mc_film
mc_film.FILM = os.path.join(mc_film.HOME, "mod4", "run", "film"); o = os.path.join(mc_film.HOME, "out", "ot", "menutest")
for i in (1, 2, 3, 4):
    print(time.strftime("%H:%M:%S"), mc_film.run([{"cam": [40000.5, -57, -9, 0, 5], "fov": 55, "settle": 6, "file": f"f{i:05d}.png"}], o, size=(720, 1280), name="otm", game="mod4", wait=100), flush=True)
    if i < 4: time.sleep(50)
mc_film.sheet(o, o + "/s.png", [1, 2, 3, 4], 240)
