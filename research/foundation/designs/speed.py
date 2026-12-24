import sys,time,threading,subprocess
sys.path.insert(0,'tools'); from role_run import call_many
n=int(sys.argv[1]); low=[1e9]; go=[1]
import ctypes
class M(ctypes.Structure): _fields_=[("l",ctypes.c_ulong),("load",ctypes.c_ulong)]+[(x,ctypes.c_ulonglong) for x in "tp ap tf af tv av ae".split()]
def free():
    m=M(); m.l=ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ap/2**30
f0=free()
def w():
    while go[0]: low[0]=min(low[0],free()); time.sleep(.3)
threading.Thread(target=w).start(); t=time.time()
r=call_many([dict(role='s',model='haiku',prompt=f'Write 12 short lines about the number {i}.',out=None) for i in range(n*3)],run='research/foundation/designs/runs/speed',at_once=n); go[0]=0
print(n,'at once',n*3,'calls',round(time.time()-t,1),'s ok',sum(x['ok'] for x in r),'mean',round(sum(x['seconds'] for x in r)/len(r),1),'free before',round(f0,1),'lowest',round(low[0],1), [x['error'] for x in r if not x['ok']][:2])
