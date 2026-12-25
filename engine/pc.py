# How full this PC is, measured: its memory and the memory of its graphics card, and how much of both a program with all it started holds.
# Only what Windows itself gives (no install): kernel32 and psapi for the memory, the performance counters "GPU Adapter Memory" / "GPU Process Memory"
# (pdh.dll, any maker's card) for the graphics memory, the registry for the card's size. Everything in megabytes; None = it cannot be measured here.
import os, ctypes, threading
MB = 1 << 20; NT = os.name == "nt"; _guard = threading.Lock(); _card = []
if NT:
    from ctypes import wintypes as W
    class _Mem(ctypes.Structure): _fields_ = [("size", W.DWORD), ("load", W.DWORD)] + [(k, ctypes.c_ulonglong) for k in ("total", "free", "ptotal", "pfree", "vtotal", "vfree", "ext")]
    class _Entry(ctypes.Structure): _fields_ = [("size", W.DWORD), ("usage", W.DWORD), ("pid", W.DWORD), ("heap", ctypes.c_size_t), ("module", W.DWORD), ("threads", W.DWORD), ("parent", W.DWORD), ("pri", W.LONG), ("flags", W.DWORD), ("exe", W.WCHAR * 260)]
    class _Count(ctypes.Structure): _fields_ = [("cb", W.DWORD), ("faults", W.DWORD)] + [(k, ctypes.c_size_t) for k in ("peak", "now", "a", "b", "c", "d", "e", "f")]
    class _Value(ctypes.Structure): _fields_ = [("status", W.DWORD), ("v", ctypes.c_longlong)]
    class _Item(ctypes.Structure): _fields_ = [("name", W.LPWSTR), ("value", _Value)]
def memory():
    """-> (used, all) of the PC's memory"""
    if not NT: return None
    m = _Mem(size=ctypes.sizeof(_Mem)); return ((m.total - m.free) // MB, m.total // MB) if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)) and m.total else None
def counters(path):
    """one performance counter, all of its lines -> {name: value} or None"""
    if not NT: return None
    try: pdh = ctypes.windll.pdh
    except OSError: return None
    with _guard:
        q, c, n, k = W.HANDLE(), W.HANDLE(), W.DWORD(0), W.DWORD(0)
        if pdh.PdhOpenQueryW(None, 0, ctypes.byref(q)): return None
        try:
            if pdh.PdhAddEnglishCounterW(q, path, 0, ctypes.byref(c)) or pdh.PdhCollectQueryData(q): return None
            pdh.PdhGetFormattedCounterArrayW(c, 0x400, ctypes.byref(n), ctypes.byref(k), None)
            if not n.value: return None
            b = ctypes.create_string_buffer(n.value)
            if pdh.PdhGetFormattedCounterArrayW(c, 0x400, ctypes.byref(n), ctypes.byref(k), b): return None
            L = ctypes.cast(b, ctypes.POINTER(_Item)); out = {}
            for i in range(k.value):
                if L[i].value.status in (0, 1): out[L[i].name] = out.get(L[i].name, 0) + L[i].value.v
            return out
        finally: pdh.PdhCloseQuery(q)
def card():
    """how much memory the largest graphics card of this PC has, or None"""
    if not _card:
        best = 0
        if NT:
            import winreg
            root = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
            for i in range(16):
                try:
                    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, f"{root}\\{i:04d}") as k: v = winreg.QueryValueEx(k, "HardwareInformation.qwMemorySize")[0]; best = max(best, v if isinstance(v, int) else int.from_bytes(v, "little"))
                except OSError: pass
        _card.append(best // MB or None)
    return _card[0]
def graphics():
    """-> (used, all) of the graphics memory; with several cards the fullest one's use against the largest one's size"""
    C, all_ = counters(r"\GPU Adapter Memory(*)\Dedicated Usage"), card(); return (max(C.values()) // MB, all_) if C and all_ else None
def tree(pids):
    """these programs and all they started"""
    if not NT: return set(pids)
    k = ctypes.windll.kernel32; k.CreateToolhelp32Snapshot.restype = W.HANDLE; h = k.CreateToolhelp32Snapshot(2, 0); up, e = {}, _Entry(size=ctypes.sizeof(_Entry))
    if h in (None, W.HANDLE(-1).value): return set(pids)
    try:
        go = k.Process32FirstW(W.HANDLE(h), ctypes.byref(e))
        while go: up.setdefault(e.parent, []).append(e.pid); go = k.Process32NextW(W.HANDLE(h), ctypes.byref(e))
    finally: k.CloseHandle(W.HANDLE(h))
    seen, todo = set(), list(pids)
    while todo:
        p = todo.pop()
        if p and p not in seen: seen.add(p); todo += up.get(p, [])
    return seen
def held(pids):
    """-> (memory, graphics memory) that these programs hold now with all they started"""
    P = tree(pids); ram = 0
    if NT:
        k, ps = ctypes.windll.kernel32, ctypes.windll.psapi; k.OpenProcess.restype = W.HANDLE
        for p in P:
            h = k.OpenProcess(0x1000, False, p)
            if not h: continue
            m = _Count(cb=ctypes.sizeof(_Count))
            if ps.GetProcessMemoryInfo(W.HANDLE(h), ctypes.byref(m), m.cb): ram += m.now
            k.CloseHandle(W.HANDLE(h))
    G = counters(r"\GPU Process Memory(*)\Dedicated Usage") or {}; return ram // MB, sum(v for n, v in G.items() if (x := n.split("_")) and len(x) > 1 and x[1].isdigit() and int(x[1]) in P) // MB
