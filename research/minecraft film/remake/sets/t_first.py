from actors import *
def v(eye, at, fov=65):
    def draw(s, i, t): s.cam(eye, at, .5, fov)
    return draw
for k, (e, a) in enumerate([((5000, G + 40, 450), (5000, G, 505)), ((4996, G + 2, 493), (5001, G + 2.5, 506)), ((5028.5, G + 2, 451), (5028.5, G + 1.5, 460)), ((4966, G + 3, 462), (4960, G + 1, 482)),
                            ((4978, G + 2, 464), (4986, G + 1.5, 478)), ((5014, G + 3, 512), (5030, G, 522)), ((4965, G + 1.5, 502), (4966, G + 4, 526)), ((5046, G + 4, 530), (5018, G + 1, 516))]):
    Shot(k + 1, k + 1, (5000, G + 2, 500), v(e, a), name=f"view{k}")
def rig(s, i, t):
    s.cam((4999.5 + (i % 2) * 1.0, G + 1.7, 494.5 if i < 2 else 505), (5000, G + 1, 500), .5, 70)
    figure(s, "a", (5000, G, 500.5), 180, arms=(70, 20), hold=lambda m: axe(s, "ax", m), off=lambda m: shield(s, "sh", m @ T(.1, 0, .1) @ R("y", 90)))
    figure(s, "b", (5002, G, 500.5), 180 + 90, arms=(80, -20), legs=(30, -30), head=(20, 15), hold=lambda m: axe(s, "ax2", m))
    figure(s, "c", (4998, G, 500.5), 180, hurt=True)
Shot(9, 12, (5000, G + 2, 500), rig)
def things(s, i, t):
    s.cam((4998 + i, G + 2.6, 491.5), (5000.5, G + 1.3, 502), .5, 70)
    shield(s, "s1", T(4995, G + .7, 501) @ R("y", 180)); shield(s, "s2", T(4997, G + 3, 503) @ R("y", 180), BIG_SHIELD)
    axe(s, "x1", T(4999.5, G + .5, 501)); s.item("st", "stick", T(5001, G + 2, 503) @ S(STICK)); s.item("ing", "iron_ingot", T(5002.6, G + .8, 501) @ S(INGOT))
    boat(s, "bo", (5004.5, G, 500), 1, 0, 0, 0); button(s, "b1", (4999.5, G + 2.6, 506)); button(s, "b2", (5005, G + 2.6, 506), BIG_BUTTON)
    cake(s, "c1", (5007.5, G, 501)); s.measure("m", (5003.4, G + 1.1, 500), (5005.5, G + 1.1, 500), "2.0 m", off=(0, .4, 0))
Shot(13, 16, (5000, G + 2, 500), things)
if __name__ == "__main__": trial(Shot.all, OUT + " trial\\first.png")
