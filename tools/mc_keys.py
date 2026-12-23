"""Press keys in the Minecraft window (brings it to the front first).

    python tools/mc_keys.py esc f3+p f1

Each argument is one key or a combination, pressed in order.
"""
import ctypes
import ctypes.wintypes as W
import sys
import time

sys.path.insert(0, __file__.rsplit("\\", 1)[0])
from mc_shot import find_window, user32  # noqa: E402

VK = {"esc": 0x1B, "f1": 0x70, "f2": 0x71, "f3": 0x72, "f11": 0x7A, "p": 0x50, "t": 0x54,
      "enter": 0x0D, "alt": 0x12}


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", W.WORD), ("wScan", W.WORD), ("dwFlags", W.DWORD),
                ("time", W.DWORD), ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", W.LONG), ("dy", W.LONG), ("mouseData", W.DWORD), ("dwFlags", W.DWORD),
                ("time", W.DWORD), ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))]


class INPUT(ctypes.Structure):
    class _U(ctypes.Union):
        _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT)]
    _anonymous_ = ("u",)
    _fields_ = [("type", W.DWORD), ("u", _U)]


def key(vk, up=False):
    scan = user32.MapVirtualKeyW(vk, 0)
    i = INPUT(type=1)
    i.ki = KEYBDINPUT(vk, scan, 2 if up else 0, 0, None)
    user32.SendInput(1, ctypes.byref(i), ctypes.sizeof(INPUT))
    time.sleep(0.08)


def front(hwnd):
    key(VK["alt"]); key(VK["alt"], True)  # lets Windows hand over the front
    user32.ShowWindow(hwnd, 9)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.6)
    return user32.GetForegroundWindow() == hwnd


if __name__ == "__main__":
    h, title = find_window()
    if not h:
        sys.exit("no Minecraft window found")
    print("in front:", front(h))
    for combo in sys.argv[1:]:
        ks = [VK[k] for k in combo.lower().split("+")]
        for k in ks:
            key(k)
        for k in reversed(ks):
            key(k, True)
        time.sleep(0.4)
