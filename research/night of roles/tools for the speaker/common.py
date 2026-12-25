# What cutout.py and face.py share: where the programs and models lie, the PC kept easy (6 threads, low priority), the engine's lock for heavy work.
# Nothing is downloaded. MediaPipe and OpenCV are read from a plain folder outside the app (TOOLS_PY), the models from TOOLS_MODELS.
import os, sys, types, ctypes, contextlib
PY_LIB = os.environ.get("TOOLS_PY") or os.path.expanduser(r"~\raw-work\kit\py")
MODELS = os.environ.get("TOOLS_MODELS") or os.path.expanduser(r"~\raw-work\kit\models")
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
THREADS = 6
sys.path.insert(0, PY_LIB); sys.path.append(os.path.join(APP, "engine"))      # last: engine has a cutout.py of its own
for n in ("matplotlib", "matplotlib.pyplot"):                 # MediaPipe imports it only to draw, which is not done here
    sys.modules.setdefault(n, types.ModuleType(n))
os.environ.setdefault("OMP_NUM_THREADS", str(THREADS)); os.environ.setdefault("GLOG_minloglevel", "3")
os.environ.setdefault("OPENCV_FFMPEG_CAPTURE_OPTIONS", "threads;2")

def gently():
    """this process on at most THREADS logical processors, below normal priority"""
    if os.name == "nt":
        k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; h = ctypes.c_void_p(k.GetCurrentProcess())
        k.SetProcessAffinityMask(h, ctypes.c_size_t((1 << THREADS) - 1)); k.SetPriorityClass(h, 0x4000)
gently()
import numpy as np, cv2, safe
cv2.setNumThreads(THREADS)

def turn(what, sort="cut"):
    """one short turn at the engine's lock for heavy work"""
    return safe.heavy(what, sort=sort)                                         # about 1 GB: it may work beside others

class Video:
    """pictures of a video file by number (local files only)"""
    def __init__(self, path):
        if safe.network(path) or not os.path.isfile(path): raise SystemExit(f"no such video: {path}")
        self.cap = cv2.VideoCapture(path); self.path = path
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 25.0; self.count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.w = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)); self.h = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)); self.next = 0
    def frame(self, n):
        if n != self.next:
            if 0 <= n - self.next < 40:
                while self.next < n: self.cap.grab(); self.next += 1
            else: self.cap.set(cv2.CAP_PROP_POS_FRAMES, n)
        ok, f = self.cap.read(); self.next = n + 1
        return f if ok else None

def thumb(f): return cv2.cvtColor(cv2.resize(f, (64, 36), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
def new_view(a, b, over=14.0):
    """is b another camera view than a (both thumbs): a hard change of the whole picture"""
    return a is not None and float(np.abs(a - b).mean()) > over
