# The windows of Windows to choose a folder, or files. Prints what was chosen, one a line, or nothing.
# usage: python engine/pick.py folder|files [where to begin]
import sys, tkinter
from tkinter import filedialog
sys.stdout.reconfigure(encoding="utf-8"); root = tkinter.Tk(); root.withdraw(); root.attributes("-topmost", True); root.update()
what, begin = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None
if what == "folder": print(filedialog.askdirectory(parent=root, initialdir=begin, mustexist=True, title="Which folder should Claude work in?") or "")
else: print("\n".join(filedialog.askopenfilenames(parent=root, title="Which files should Claude get?")))
