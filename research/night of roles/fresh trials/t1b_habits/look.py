import sys; here="research/night of roles/fresh trials/t1b_habits"; sys.path.insert(0, here); import flow
r=flow.Run("habits"); flow.look(r, sys.argv[1], [float(v) for v in sys.argv[2].split(",")] if len(sys.argv)>2 else None, width=200, cols=6)
