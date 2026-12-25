"""Run by yardstick.py with the tools' own python: faces and the outline of the speaker in every picture. people.py FILM OUT.npz"""
import os, sys, json
sys.path.insert(0, os.path.join("research", "night of roles", "tools for the speaker"))
import common as c, cutout as C, face
import ctypes; k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; me = ctypes.c_void_p(k.GetCurrentProcess()); k.SetProcessAffinityMask(me, ctypes.c_size_t((1 << (os.cpu_count() or 1)) - 1)); k.SetPriorityClass(me, 0x20)   # common.py ties it to six busy processors: it stood still for ten minutes
np, cv2 = c.np, c.cv2; cv2.setNumThreads(2); v = c.Video(sys.argv[1]); s = 640 / max(v.w, v.h); w, h = round(v.w * s), round(v.h * s); look = face.finder(); K = C.Cutter(look); Fs, M = [], []; i = 0
while (f := v.frame(i)) is not None:
    f = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA); q = [b for b in look.find(f)]; Fs.append([[round(b[0] / w, 4), round(b[1] / h, 4), round(b[2] / w, 4), round(b[3] / h, 4), b[4]] for b in q])
    M.append((K.rough(f, q).reshape(h, w) > .5) if q else np.zeros((h, w), bool)); i += 1
np.savez_compressed(sys.argv[2], mask=np.packbits(np.array(M), axis=2), shape=np.array([len(M), h, w]), faces=json.dumps(Fs)); print(len(M))
