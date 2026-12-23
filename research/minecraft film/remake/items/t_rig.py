"""A trial of the figure, the shield, the axe, a boat, the label."""
import sys; sys.path.insert(0, "research/minecraft film/remake/items")
from kit import *
from things import *
s = Shot("rig", 1, 8, (0, 0, 0), fov=50)
s.fig("p"); s.fig("q"); s.item("ax", "stone_axe"); s.item("sh", "shield"); s.item("ax2", "stone_axe"); boat(s, "b"); boat(s, "c"); s.measure("m")
s.block("bu", "oak_button", 'face:"floor",facing:"north"')
def draw(f):
    h = s.pose("p", (0, 0, 0), yaw=0, head=(0, 0), ra=(80, 5), la=(20, 10), rl=20, ll=-20, lean=5)
    hold_axe(s, "ax", h["ra"], .85)
    s.pose("q", (-1.5, 0, 0), yaw=-50, crouch=1, head=(20, 10))
    s.spr("sh", (1.6, 1, 0), 1.0); s.spr("ax2", (1.6, 2.4, 0), 1.0)
    put_boat(s, "b", (-1.5, 0, 2), 1, 30); put_boat(s, "c", (1.6, 0, -4), 2, 30)
    s.put("bu", (0, 2.3, 0), 2, rx(90), (.5, .0625, .5))
    s.show_measure("m", (-.8, 3, 0), (.8, 3, 0), "1.65 m")
s.draw = draw
s.cam = lambda f: (orbit((0, 1, 0), 6.5, 1.5, (f - 1) * 45), (0, 1.4, 0))
s.film()
