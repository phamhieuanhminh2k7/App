import sys, io, contextlib
sys.path.insert(0, "tools"); sys.path.insert(0, "engine"); sys.path.insert(0, "research/night of roles/fresh trials/t4a/code")
import flow
def build(v):
    r = flow.Run(v); r.build(); return r
if __name__ == "__main__": build(sys.argv[1])
