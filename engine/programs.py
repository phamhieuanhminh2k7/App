# The one way a step of a run starts a program (ffmpeg, node, Chrome, python): run(...). It belongs to the step, and Stop ends it with everything it
# started itself. Library code that starts its own programs deep inside (engine/measure.py, media.py, the kits in research\) is covered too: what a thread
# starts while it works for a step (safe.working_for, set by engine/flow.py) belongs to that step.
import os, sys, time, weakref, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import safe
from flow import Broke
PY = sys.executable.replace("pythonw.exe", "python.exe"); NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
class TooLong(Broke): """it took longer than it may, and was ended"""

def end(p):
    """this program and all it started. It is not waited for: who asks may hold the run's lock"""
    if p.poll() is not None: return
    if os.name != "nt": return p.kill()
    with safe.working_for(None):                                               # the program that ends programs belongs to nobody
        try: subprocess.Popen(["taskkill", "/T", "/F", "/PID", str(p.pid)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=NO_WINDOW)
        except OSError: p.kill()
def halted(job): h = getattr(job, "halt", None); return bool(h and h.is_set())
def belongs(job, p):
    r = weakref.ref(p)                                                         # the program's answer is not kept in memory until the step is over
    def kill(): q = r(); q is not None and end(q)
    job.procs.append(kill)
    if halted(job): kill()                                                     # stopped in the very moment it started
class Program(subprocess.Popen):
    def __init__(self, *a, **k):
        super().__init__(*a, **k); job = safe.job_here(); h = getattr(safe.heavy.held, "by", None)
        if h: h[0].started(self)                                               # heavy work: what its programs hold is measured
        if job is not None: belongs(job, self)
if not issubclass(subprocess.Popen, Program): subprocess.Popen = Program       # subprocess.run and check_output go through it too

def run(cmd, seconds, what="the program", job=None, cwd=APP, env=None, merged=False, binary=False, given=None):
    """-> what subprocess.run gives: returncode, stdout, stderr. merged: both in stdout. given: what it reads (its stdin). env: added to ours; None takes one away. job: the step (else the one this thread works for).
    Raises Stopped when the step was stopped, TooLong in plain words after so many seconds"""
    job = job if job is not None else safe.job_here(); form = {} if binary else {"text": True, "encoding": "utf-8", "errors": "replace"}
    with safe.working_for(job): p = subprocess.Popen([str(x) for x in cmd], cwd=cwd, env={k: v for k, v in {**os.environ, "PYTHONIOENCODING": "utf-8", **(env or {})}.items() if v is not None}, stdin=subprocess.DEVNULL if given is None else subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT if merged else subprocess.PIPE, creationflags=NO_WINDOW, **form)
    if given is not None and not binary: p.stdin.reconfigure(newline="\n")      # word for word, not with the line ends of Windows
    def ended():
        end(p)
        try: p.communicate(timeout=10)
        except (subprocess.TimeoutExpired, ValueError, OSError): pass
    till = time.monotonic() + seconds
    while True:
        try: out, err = p.communicate(given, timeout=1); break
        except subprocess.TimeoutExpired:
            given = None                                                       # it is handed over once
            if halted(job): ended(); job.check()
            if time.monotonic() > till: ended(); raise TooLong(f"{what} did not finish in {f'{round(seconds / 60)} minutes' if seconds >= 120 else f'{seconds} seconds'}, so it was ended") from None
        except BaseException: ended(); raise
    if job is not None: job.check()
    return subprocess.CompletedProcess(cmd, p.returncode, out if out is not None else "", err if err is not None else b"" if binary else "")
