# the drawings of the layers cut (pictures.py), with one change: a label that is a SPOKEN word of its screen appears when the word is heard, not before
import importlib.util
_s = importlib.util.spec_from_file_location("night_base_pictures", "research/night of roles/words B layers/pictures.py"); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)
_label = P.C.label
def label(c, i, x, y, size=54, colour=None, maxw=360):
    if i < len(c.labels) and c.labels[i]:
        try: t = c.s.key(c.labels[i].split()[0])
        except Exception: t = None
        if t is not None and getattr(t, "painted", False) and t.on is not None and c.f < t.on - 1: return
    _label(c, i, x, y, size, colour, maxw)
P.C.label = label
picture = P.picture
