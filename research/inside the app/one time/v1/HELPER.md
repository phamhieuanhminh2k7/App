# For the helpers of video 1
Write YOUR shots of `PLAN.md` in one file `shots_<your letter>.py` in this folder (`research/inside the app/one time/v1/`). Read only: `PLAN.md`, `kit.py`, `things.py` (burst, ring), `props.py`, and as an example of how shots are written
the first 120 lines of `research/minecraft film/remake/camera/shots.py`. Nothing else is needed.
```python
from props import *
SHOTS = {}
def shot(name, a, b, origin, light=(15, 0), tod=6000):
    def deco(fn): fn.scene = lambda: Scene(origin, light); SHOTS[name] = (a, b, fn, tod); return fn
    return deco
YARD, FIELD, POND = X, X + 160, X + 320
@shot("01", 1, 44, (YARD + .5, G + 2, Z))
def s01(f, sc): ...; return cam(eye, at, 560, 45), 45       # f = the number of the picture in the whole video
if __name__ == "__main__":                                   # python shots_a.py 01 02 [full]   without "full": 6 stills of each shot on one sheet
    a = [q for q in sys.argv[1:] if q != "full"]
    for n in a or SHOTS:
        p, q, fn, tod = SHOTS[n]
        if "full" in sys.argv: film("ot1 " + n, p, q, fn, tod)
        else: k = [int(v) for v in np.linspace(p, q, 6)]; film("ot1 " + n, p, q, fn, tod, only=k); sheet(OUT + " try", k, OUT + f" sheet {n}.png")
```
Rules: run from the app's folder with relative paths (`python "research/inside the app/one time/v1/shots_a.py" 01`). A part must be asked for in EVERY picture of its shot (with size 0 when it is not there). All movement is a function of f. `man` yaw: 180 looks to the camera in the north,
0 away, 90 west (right on the picture), -90 east. la/ra = arms forward in degrees (180 = straight up). `sc.mob("pig", "pig")` once a picture is fine, then `sc.at("pig", (x, y, z), yaw)`.
The game (mod4) is shared by three helpers: stills first, look at your sheet (Read the png), repair, then film each shot ONCE with "full" and look at a sheet of the finished one. Never start or stop a game. No git. Nothing that is heard. Edit only your own file; if `props.py` or `kit.py` is wrong, tell me in your last message (or copy the function into your file, corrected).
Judge like a viewer: is the subject big, is the comparison clear at one look, is the lower third filled, is anything cut, does the change fall on its word? At most two rounds of repairs a shot.
Last message, six lines at most: which shots are filmed, what is weak.
