from kit import *
n=[int(v) for v in sys.argv[2:]] if len(sys.argv)>2 else list(range(15,1036,30)); sheet(OUT,n,sys.argv[1],w=200,cols=9)
