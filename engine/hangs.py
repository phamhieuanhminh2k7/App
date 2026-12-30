# THE APP ITSELF ENDS WHAT HANGS (30 December 2026, his word), so that the agent goes on. Three things, none of them asks the agent for anything:
#   1. nothing waits for input: an agent's command lines read from an empty file (kinds/hands/shell/start.sh), Python from an empty input ends instead of standing there. Two of the three hangs of 29 December were that, ten minutes each.
#   2. a program that stands still is ended: while the agent waits for a command, and everything this command started did nothing at all for STILL seconds (no work of the processor, not one byte read or written), and nothing else the agent
#      has running works for it either (a game that films writes pictures). The program is ended with the number 124, the rest of the command goes on, and `ended by the app.txt` in the agent's folder says which one it was.
#      A pause the agent asked for (sleep, Start-Sleep) is left alone, and so is what runs in the background.
#   3. a model that says nothing for SILENT seconds while no program works is ended too: its step begins again by itself and it goes on in its talk.
import ctypes, os, re, threading, time
STILL, SILENT, LOOK, WORKS = 180, 900, 10, 20 << 20; LOG = "ended by the app.txt"; HERE = os.path.dirname(os.path.abspath(__file__)); SHELL = os.path.join(HERE, "kinds", "hands", "shell")
PAUSE = re.compile(r"\b(start-sleep|wait-process|wait-event)\b", re.I); LETS = ("sleep.exe", "timeout.exe", "conhost.exe")
def env():
    f = lambda n: os.path.join(SHELL, n).replace("\\", "/"); return {"BASH_ENV": f("start.sh"), "APP_NOTHING": f("nothing.txt"), "PYTHON_BASIC_REPL": "1"}
if os.name == "nt":
    from ctypes import wintypes as w
    K = ctypes.WinDLL("kernel32", use_last_error=True)
    class Entry(ctypes.Structure): _fields_ = [("size", w.DWORD), ("use", w.DWORD), ("pid", w.DWORD), ("heap", ctypes.c_size_t), ("module", w.DWORD), ("threads", w.DWORD), ("parent", w.DWORD), ("base", w.LONG), ("flags", w.DWORD), ("name", w.WCHAR * 260)]
    K.CreateToolhelp32Snapshot.restype = w.HANDLE; K.CreateToolhelp32Snapshot.argtypes = [w.DWORD, w.DWORD]; K.Process32FirstW.argtypes = K.Process32NextW.argtypes = [w.HANDLE, ctypes.POINTER(Entry)]; K.OpenProcess.restype = w.HANDLE; K.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
    K.QueryInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD, ctypes.c_void_p]; K.GetProcessTimes.argtypes = [w.HANDLE] + [ctypes.POINTER(ctypes.c_uint64)] * 4; K.GetProcessIoCounters.argtypes = [w.HANDLE, ctypes.c_void_p]; K.TerminateProcess.argtypes = [w.HANDLE, w.UINT]; K.QueryProcessCycleTime.argtypes = [w.HANDLE, ctypes.POINTER(ctypes.c_uint64)]; K.CloseHandle.argtypes = [w.HANDLE]
def inside(job):
    """the numbers of all programs of an agent"""
    a = (ctypes.c_size_t * 4098)(); b = ctypes.cast(a, ctypes.POINTER(ctypes.c_uint32))
    if not K.QueryInformationJobObject(job, 3, a, ctypes.sizeof(a), None) and ctypes.get_last_error() != 234: return []
    return [int(a[1 + k]) for k in range(min(b[1], 4096))]
def family():
    """every program of this PC -> {pid: (parent, name)}"""
    h = K.CreateToolhelp32Snapshot(2, 0); e = Entry(); e.size = ctypes.sizeof(Entry); out = {}; ok = K.Process32FirstW(h, ctypes.byref(e))
    while ok: out[e.pid] = (e.parent, e.name.lower()); ok = K.Process32NextW(h, ctypes.byref(e))
    K.CloseHandle(h); return out
def did(pid):
    """-> (when it began, processor work so far, everything it read, wrote or asked for, bytes written, the same work counted to the last step), or None"""
    h = K.OpenProcess(0x1000, False, pid)
    if not h: return None
    try:
        t = [ctypes.c_uint64() for _ in range(4)]; io = (ctypes.c_uint64 * 6)(); c = ctypes.c_uint64(); K.QueryProcessCycleTime(h, ctypes.byref(c))
        if not K.GetProcessTimes(h, *map(ctypes.byref, t)) or not K.GetProcessIoCounters(h, io): return None
        return t[0].value / 1e7 - 11644473600, t[2].value + t[3].value, tuple(io), io[4], c.value
    finally: K.CloseHandle(h)
def end(pid):
    h = K.OpenProcess(1, False, pid)
    if h: K.TerminateProcess(h, 124); K.CloseHandle(h)
class Watch:
    """beside one agent at work. heard(o): each line of its stream; look(): called every few seconds"""
    def __init__(self, job, root, folder, still=STILL): self.job, self.root, self.folder, self.still = job, root, folder, still; self.asked, self.was, self.since, self.names, self.lock = {}, {}, {}, {}, threading.Lock(); self.wrote = []; self.step = min(LOOK, still / 4)
    def heard(self, o):
        L = (m_ if isinstance(m_ := o.get("message"), dict) else {}).get("content"); now = time.time()
        with self.lock:
            for x in L if isinstance(L, list) else []:
                if o.get("type") == "assistant" and x.get("type") == "tool_use": self.asked[x["id"]] = (now, x.get("name") or "", x.get("input") if isinstance(x.get("input"), dict) else {})
                elif x.get("type") == "tool_result": self.asked.pop(x.get("tool_use_id"), None)
            if o.get("type") == "result": self.asked.clear()
    def busy(self):
        with self.lock: return bool(self.asked)
    def look(self):
        """-> [(name, command)] that it ended now"""
        now = time.time()
        with self.lock: C = [(t, i) for t, n, i in self.asked.values() if n in ("Bash", "PowerShell") and not i.get("run_in_background")]
        if not C or os.name != "nt": self.was, self.since, self.wrote = {}, {}, []; return []
        begun = min(t for t, _ in C) - 2; all_ = family(); mine, other = {}, 0
        for p in inside(self.job):
            if p == self.root or p not in all_ or not (d := did(p)): continue
            if d[0] < begun: other += d[3]
            else: mine[p] = d
        self.wrote = [*(x for x in self.wrote if x[0] > now - self.still - self.step), (now, other)]      # what the rest of its programs wrote: a game that films for this command
        last = [p for p in mine if not any(all_[q][0] == p and all_[q][1] != "conhost.exe" for q in mine)]
        for p, d in mine.items():                                              # one that only waits for what it started is measured coarsely (PowerShell itself is never quite at rest), the last in the row to the last step
            d = d if p in last else d[:3]
            if self.was.get(p) != d: self.since[p] = now; self.was[p] = d
        if not mine or now - begun < self.still or any(now - self.since[p] < self.still for p in mine) or abs(self.wrote[-1][1] - self.wrote[0][1]) > WORKS or now - self.wrote[0][0] < self.still - self.step: return []
        leaf = [p for p in last if all_[p][1] not in LETS]
        if any(all_[p][1] in LETS[:2] for p in mine) or any(PAUSE.search(str(i.get("command"))) for _, i in C): return []      # a pause it asked for
        ended = [(all_[p][1], " ".join(str(C[0][1].get("command") or "").split())[:300]) for p in leaf]; [end(p) for p in leaf]; self.was, self.since, self.wrote = {}, {}, []
        if ended:
            try:
                with open(os.path.join(self.folder, LOG), "a", encoding="utf-8") as f: f.write("".join(f"{time.strftime('%H:%M:%S')}  {n} did nothing at all for {self.still} seconds and was ended. The command: {c}\n" for n, c in ended))
            except OSError: pass
        return ended
