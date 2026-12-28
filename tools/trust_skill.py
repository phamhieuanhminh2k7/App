# On another PC the app itself asks once "Trust the projects in this workspace?". This does the same from a chat, for the workspace of THIS copy of the app
# (where the app is built: the test workspace). Only for projects you know: their instructions and their own code run afterwards.
#   python tools/trust_skill.py --look     -> only says which are trusted here and which are not
#   python tools/trust_skill.py            -> signs those that came from another PC
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine")); sys.stdout.reconfigure(encoding="utf-8")
import places, workspace, flow_skill as FS
print("workspace:", places.SPACE); L = workspace.strangers()
if "--look" not in sys.argv: print("signed now:", ", ".join(workspace.trust_all(L)) or "nothing")
for n in FS.names(): print("trusted    " if FS.read(n)["trusted"] else "NOT trusted", n, "(from another PC)" if n in L else "")
