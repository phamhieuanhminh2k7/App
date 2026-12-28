# The windows of Windows to choose a folder, or files. Prints what was chosen, one a line, or nothing.
# usage: python engine/pick.py folder|pile|files|recordings|recording|materials|out|skill|saveskill|key|pack|into [where to begin; for saveskill the file to propose]
import sys, tkinter
from tkinter import filedialog
sys.stdout.reconfigure(encoding="utf-8"); root = tkinter.Tk(); root.withdraw(); root.attributes("-topmost", True); root.update()
what, begin = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None
import os
if what == "key": print(filedialog.askopenfilename(parent=root, initialdir=begin, title="Which file holds the voice key?") or "")
elif what == "skill": print(filedialog.askopenfilename(parent=root, initialdir=begin, title="Which skill file?", filetypes=[("Skill files", "*.skill"), ("All files", "*.*")]) or "")
elif what == "saveskill": print(filedialog.asksaveasfilename(parent=root, initialdir=os.path.dirname(begin or ""), initialfile=os.path.basename(begin or ""), defaultextension=".skill", title="Save a copy of this skill", filetypes=[("Skill files", "*.skill")]) or "")
elif what == "pack": print(filedialog.askopenfilename(parent=root, initialdir=begin, title="Which project file?", filetypes=[("Project files", "*.project.zip"), ("All files", "*.*")]) or "")
elif what == "into": print(filedialog.askdirectory(parent=root, initialdir=begin, title="Where should the project file go?") or "")
elif what == "pile": print(filedialog.askdirectory(parent=root, initialdir=begin, mustexist=True, title="Choose the folder that holds them") or "")
elif what in ("recordings", "recording"):
    F = [("Films", "*.mp4 *.mov *.mkv *.webm *.avi *.m4v")]
    if what == "recording": print(filedialog.askopenfilename(parent=root, initialdir=begin, title="Where does this recording lie now?", filetypes=F) or "")
    else: print("\n".join(filedialog.askopenfilenames(parent=root, title="Which recordings?", filetypes=F)))
elif what == "materials": print("\n".join(filedialog.askopenfilenames(parent=root, title="Which files?", filetypes=[("Pictures, clips, sounds, fonts, texts", "*.png *.jpg *.jpeg *.webp *.gif *.bmp *.mp4 *.mov *.webm *.mkv *.m4v *.avi *.mp3 *.wav *.m4a *.ogg *.flac *.aac *.txt *.md *.json *.csv *.srt *.svg *.ttf *.otf *.woff *.woff2")])))
elif what != "files": print(filedialog.askdirectory(parent=root, initialdir=begin, mustexist=what == "folder", title="Which folder should Claude work in?" if what == "folder" else "Where should finished videos go?") or "")
else: print("\n".join(filedialog.askopenfilenames(parent=root, title="Which files should Claude get?")))
