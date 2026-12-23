from common import *
# the outdoor stage stays; rooms stand on their own at small z, in front of nothing else
RX, RZ = 5000, -45
c = RZ + 3                                   # middle of the room
eye = (RX - 2.5, G + 1.9, RZ + 1.3); far = (RX + 1.8, G + 1.0, RZ + 6)
wipe = box(RX - 8, G, RZ - 13, RX + 8, G + 24, RZ + 12, "air", "strict") + box(RX - 8, G - 1, RZ - 13, RX + 8, G - 1, RZ + 12, "grass_block", "strict")
kill = [f"execute positioned {RX} {G} {RZ} run kill @e[type=item,distance=..20]"]
f = [warm(RX, RZ)] + build(env("noon") + wipe + room(RX, RZ, front=True, light="none") + kill)
f += [{"settle": 40}, still(eye, far, 1, 80, 10)]                                   # 1 closed, only the window and furnace
f += build(wipe + room(RX, RZ, front=True, light="torch") + kill) + [{"settle": 30}, still(eye, far, 2, 80)]
f += build(wipe + room(RX, RZ, front=True, light="lantern") + kill) + [{"settle": 30}, still(eye, far, 3, 80)]
f += build(wipe + room(RX, RZ, front=True, light="none") + kill) + [
      {"cmd": ["effect give @a night_vision infinite 0 true"], "settle": 30}, still(eye, far, 4, 80), {"cmd": ["effect clear @a"], "settle": 10}]
f += build(wipe + room(RX, RZ, front=False, light="lantern") + kill) + [{"settle": 30},
      still((RX + 0.5, G + 2.6, RZ - 7), (RX + 0.5, G + 1.6, c), 5, 60)]            # doll's house, noon
f += build(wipe + room(RX, RZ, front=False, roof=False, light="lantern") + kill) + [{"settle": 30},
      still((RX + 0.5, G + 11, RZ - 6), (RX + 0.5, G + 0.5, RZ + 3.5), 6, 55)]      # no roof, from above
f += build(["time set midnight"] + wipe + room(RX, RZ, front=False, light="lantern") + kill) + [{"settle": 40},
      still((RX + 0.5, G + 2.6, RZ - 7), (RX + 0.5, G + 1.6, c), 7, 60)]            # doll's house, night
f += build(wipe + room(RX, RZ, front=False, light="none") + [f"setblock {RX} {G+3} {RZ+2} light[level=15]"] + kill) + [{"settle": 30},
      still((RX + 0.5, G + 2.6, RZ - 7), (RX + 0.5, G + 1.6, c), 8, 60)]            # night, one invisible light block
out, lines = shoot("room", f)
mc_film.sheet(out, HERE + "room sheet.png", range(1, 9))
