# One picture of a project, drawn in a process of its own (engine/phone_app.py, Posters): the video as it is now, without rendering it.
# usage: python engine/phone_picture.py <project.json> <second, 0 = a third of the way in> <to.png>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import Drawer
dr = Drawer(sys.argv[1]); t = min(max(0.0, float(sys.argv[2]) or dr.total * 0.3), max(0.0, dr.total - 0.05)); dr.media.fetch(dr.needs([t])); dr.frame(t).save(sys.argv[3], compress_level=1)
