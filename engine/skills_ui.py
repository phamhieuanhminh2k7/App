# What the server needs besides the skill file itself: money said in credits (never dollars), the voice key's state for Settings,
# whether a program still runs. Small on purpose: the skill file is engine/skills.py, a run is engine/workflow.py.
import os, re
import credits as C

def cwords(c, free="free"):
    """credits -> '1,300 credits'; 0 -> free; under one -> 'under 1 credit'"""
    c = float(c or 0)
    if c <= 0: return free
    return "under 1 credit" if c < 1 else "1 credit" if round(c) == 1 else f"{round(c):,} credits"
def dwords(dollars, by="default", free="free"): return cwords(C.credits(dollars, by), free)
def nomoney(t):
    """a text from a tool or an older file that still says '$0.30': said in credits"""
    return re.sub(r"\$(\d[\d,]*(?:\.\d+)?)", lambda m: dwords(float(m[1].replace(",", ""))), str(t or "")) if "$" in str(t or "") else str(t or "")
def nomoney_deep(o):
    """the same for a whole answer; what the owner wrote himself (an entry of kind 'you') and names, paths and skill texts are left as they are"""
    if isinstance(o, str): return nomoney(o)
    if isinstance(o, list): return [nomoney_deep(x) for x in o]
    if isinstance(o, dict):
        if o.get("kind") == "you": return o
        return {k: (v if k in ("title", "name", "path", "file", "skill") and isinstance(v, str) else nomoney_deep(v)) for k, v in o.items()}
    return o
def key_state():
    """the path of the voice key file and whether a file is there: never its content"""
    import voice as V
    p = V.key_file(); return {"path": str(p), "there": os.path.isfile(p), "default": os.path.normcase(str(p)) == os.path.normcase(V.DEFAULT_KEY_FILE)}
def alive(pid):
    """a program with this process id is still running (ctypes: os.kill(pid, 0) would send Ctrl+C on Windows)"""
    try:
        import ctypes; k = ctypes.windll.kernel32; h = k.OpenProcess(0x1000, False, int(pid))
        if not h: return False
        code = ctypes.c_ulong(); k.GetExitCodeProcess(h, ctypes.byref(code)); k.CloseHandle(h); return code.value == 259
    except (OSError, ValueError, AttributeError): return False
