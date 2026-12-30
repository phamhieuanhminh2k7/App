# Free check that the app itself ends what hangs in the work of an agent (engine/hangs.py), and nothing else. Real programs, no model, no internet.      python tools/test_hangs.py
import concurrent.futures, os, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(prefix="test_hangs_")
os.environ.update(WORKSPACE=os.path.join(T, "workspace"), APP_NOTE=os.path.join(T, "state", "app.json"), HEAVY_LOCK=os.path.join(T, "heavy.lock")); os.makedirs(os.path.join(T, "state")); os.makedirs(os.environ["WORKSPACE"])
sys.path[:0] = [os.path.join(os.path.dirname(HERE), "engine"), HERE]
import hands, hangs, shutil
good = bad = 0
def t(name, cond, more=""):
    global good, bad
    if cond: good += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, ascii(more)[:900], flush=True)
BASH = next((b for b in (r"C:\Program Files\Git\bin\bash.exe", shutil.which("bash") or "") if os.path.isfile(b)), None); PS = ["powershell", "-NoProfile", "-NonInteractive", "-Command"]; ENV = {**os.environ, **hands.env("claude-sonnet-5-6")}; STILL = 6
# a stand-in for Claude Code: it starts what it is told, with an input that stays open, as Claude Code does
ROOT = "import subprocess, sys, json, time\nP = []\nfor l in sys.stdin:\n    a = json.loads(l); p = subprocess.Popen(a['cmd'], stdin=subprocess.PIPE, stdout=open(a['out'], 'wb'), stderr=subprocess.STDOUT, cwd=a['cwd']); P.append(p)\n    if a['wait']: c = str(p.wait()); open(a['out'] + '.code', 'w').write(c)\n"
class Agent:
    def __init__(s, name):
        import json; s.json, s.d, s.k = json, os.path.join(T, name), 0; os.makedirs(s.d); s.p = subprocess.Popen([sys.executable, "-c", ROOT], stdin=subprocess.PIPE, text=True, env=ENV, creationflags=0x08000000); s.end = hands.tied(s.p); s.w = hangs.Watch(s.end.job, s.p.pid, s.d, STILL)
    def start(s, cmd, wait=True): s.k += 1; o = os.path.join(s.d, f"{s.k}.txt"); s.p.stdin.write(s.json.dumps({"cmd": cmd, "out": o, "cwd": s.d, "wait": wait}) + "\n"); s.p.stdin.flush(); return o
    def asks(s, cmd, tool="Bash", most=30, **more):
        """the agent waits for one command -> (what it wrote, its number or None, what was ended, seconds)"""
        s.w.heard({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "a", "name": tool, "input": {"command": cmd, **more}}]}}); o = s.start([BASH, "-c", cmd] if tool == "Bash" else [*PS, cmd]); t0, E = time.time(), []
        while not os.path.isfile(o + ".code") and time.time() - t0 < most: time.sleep(1); E += s.w.look()
        time.sleep(.1); c = open(o + ".code").read() if os.path.isfile(o + ".code") else None; s.w.heard({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "a"}]}}); return open(o, encoding="utf-8", errors="replace").read(), c, E, time.time() - t0
def input_():
    a = Agent("input"); R = {n: a.asks(c, most=5) for n, c in {"grep without a file": 'grep -n public $nothing; echo went on', "an empty Python call": "python - <<'E'\nE\necho went on", "python -": "python -; echo went on", "cat": "cat; echo went on", "a real one": "python - <<'E'\nprint('from python')\nE\necho piped | cat"}.items()}; a.end()
    no = {n: r for n, r in R.items() if ("went on" not in r[0] if n != "a real one" else r[0].split() != ["from", "python", "piped"]) or r[1] != "0" or r[2]}; t("a command that asks for input finds an end at once and goes on (the hangs of 29 December)", not no, no)
def still():
    a = Agent("still"); o, c, E, s = a.asks("python -c \"import sys; sys.stdin.readline()\"; \"number $LASTEXITCODE\"; 'went on'", "PowerShell"); t("a program that stands still is ended by the app, and the rest of the command goes on", E and E[0][0].startswith("python") and "went on" in o and "number 124" in o and STILL - 1 < s < STILL + 12, (o, c, E, s))
    f = os.path.join(a.d, hangs.LOG); t("  ... the agent finds which one it was", os.path.isfile(f) and "python" in open(f).read() and "stdin.readline" in open(f).read()); a.end()
def server():
    a = Agent("server"); srv = "import socket,time,sys\ns=socket.create_server(('127.0.0.1',0)); open('port','w').write(str(s.getsockname()[1])); c,_=s.accept(); t=time.time(); f=open('film','wb')\nwhile time.time()-t<11: f.write(b'x'*(3<<20)); f.flush(); f.seek(0); time.sleep(.3)\nc.sendall(b'done'); c,_=s.accept(); time.sleep(99)"
    a.start([sys.executable, "-c", srv], False); e = time.time() + 5
    while not os.path.isfile(os.path.join(a.d, "port")) and time.time() < e: time.sleep(.1)
    time.sleep(3); cl = "python -c \"import socket; s=socket.create_connection(('127.0.0.1',int(open('port').read()))); print(s.recv(9))\"; echo went on"; o, c, E, s = a.asks(cl)
    t("who waits for a game that is filming is left alone", "done" in o and not E and s > STILL + 3, (o, c, E, s)); time.sleep(.5); o, c, E, s = a.asks(cl); t("  ... who waits for one that does nothing any more is ended, and the game stays open", E and "went on" in o and "done" not in o and any(hangs.family().get(p, ("", ""))[1].startswith("python") for p in hangs.inside(a.end.job) if p != a.p.pid), (o, c, E, s)); a.end()
def pauses():
    a = Agent("pauses"); o, c, E, s = a.asks("sleep 11; echo went on"); t("a pause the agent asked for is no hang", not E and "went on" in o and s >= 11, (o, E, s)); a.end()
def pauses2(): a = Agent("pauses2"); o, c, E, s = a.asks("Start-Sleep 11; 'went on'", "PowerShell"); t("  ... in PowerShell neither", not E and "went on" in o, (o, E, s)); a.end()
def works(): a = Agent("works"); o, c, E, s = a.asks("python -c \"import time\nt=time.time()\nwhile time.time()-t<11: sum(range(200000)); time.sleep(.5)\nprint('ready')\""); t("a program that works a little, again and again, is left alone", not E and "ready" in o, (o, E, s)); a.end()
def background():
    a = Agent("background"); a.start([sys.executable, "-c", "import time; time.sleep(60)"], False); time.sleep(1); n = len(hangs.inside(a.end.job)); E = []
    for _ in range(STILL + 4): time.sleep(1); E += a.w.look()
    t("nothing is ended while the agent waits for no command", not E and len(hangs.inside(a.end.job)) == n and not a.w.busy(), (E, n)); a.w.heard({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "b", "name": "mcp__editor__voice", "input": {}}]}}); t("the app knows when a tool works", a.w.busy()); a.w.heard({"type": "system", "message": "only words"}); t("a line of the stream whose message is only words disturbs nobody", a.w.busy()); a.end()
import threading
with concurrent.futures.ThreadPoolExecutor(7) as X: L = [X.submit(f) for f in (input_, still, server, pauses, pauses2, works, background)]
for x in L:
    try: x.result()
    except Exception as e: t("a part of this check broke", False, repr(e))
print(f"{good} good, {bad} bad", flush=True); shutil.rmtree(T, ignore_errors=True); os._exit(1 if bad else 0)
