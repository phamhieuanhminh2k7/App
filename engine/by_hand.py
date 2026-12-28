# ORDERS ANSWERED BY HAND (28 December 2026, research/inside the app/who tells whom). Only when the app was started with BY_HAND=1; otherwise nothing here is used.
# Why: Claude Code on this PC was not logged in, so the app could call no model. The orders, the stops, the checks and the records stay the app's; only who carries the question to a model differs.
#   <state>/by hand/<number>/   system.txt, order <n>.md (the text; pictures beside it), answer <n>.txt (written by the helper), order.json (who, model, tools), seen/ (pictures of tools)
#   python engine/by_hand.py tool <folder> <tool> '<json>'   one tool of the agent's workbench, for a helper that has only a command line
# Credits: "worth" is what the app's own call would have cost, by the tokens counted in the helper's transcript WITHOUT what every helper of a session is told besides the order. "real" (with it) stands in helper.json. The first is an estimate.
import base64, glob, json, os, re, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import places
ROOT = os.path.join(places.STATE, "by hand"); LONGEST = 7200; _guard = threading.Lock()
TALKS = os.environ.get("BY_HAND_TALKS", "")                                     # where the helpers' transcripts lie
if os.path.isfile(os.path.join(ROOT, "OFF")): os.environ["BY_HAND"] = "0"          # Claude Code is logged in again: from the next reading of this file on every new talk goes to it; what was begun by hand is ended by hand
def text_of(f):
    with open(f, encoding="utf-8") as h: return h.read()
def put(f, t):
    with open(f + ".part", "w", encoding="utf-8", newline="\n") as h: h.write(t)
    os.replace(f + ".part", f)
def tokens(text): return round(len(text) / 3.6)                                 # measured nowhere: the usual number of letters to a token in English and code
def requests(folder):
    """every request of the helper that worked on this folder: [(model, usage)], out of its transcript"""
    mark, out = os.path.basename(folder), {}
    for f in glob.glob(os.path.join(glob.escape(TALKS), "agent-*.jsonl")) if TALKS else []:
        with open(f, encoding="utf-8", errors="replace") as h: first = h.readline()
        if f"by hand/{mark}/" not in first: continue
        for l in open(f, encoding="utf-8", errors="replace"):
            try: o = json.loads(l)
            except ValueError: continue
            m = o.get("message") if isinstance(o.get("message"), dict) else {}
            if m.get("usage") and m.get("id"): out[m["id"]] = (m.get("model") or "", m["usage"])
    return list(out.values())
class Worker:
    def __init__(self, who, a, server, program, heard):
        import crew
        self.told_who, self.told_model, self.told_effort = who, a["model"], a["effort"]; self.told_system = a["prompt"] + ((crew.LEAN if a.get("bare") else "") if a.get("lean") else crew.ALONE)
        self.a, self.heard, self.worth, self.use, self.asked, self.last, self.over, self.turn, self.thought = a, heard, 0.0, {"new": 0, "read": 0, "out": 0}, 0, "", False, 0, None
        self.past = 0
        with _guard:
            os.makedirs(ROOT, exist_ok=True); n = len(os.listdir(ROOT)) + 1
            while os.path.exists(os.path.join(ROOT, f"{n:04d}")): n += 1
            self.dir = os.path.join(ROOT, f"{n:04d}"); os.makedirs(self.dir)
        put(os.path.join(self.dir, "system.txt"), self.told_system)
    def ask(self, text, pictures=()):
        import record
        t0, before, pictures = time.time(), (self.worth, dict(self.use)), list(pictures); got, bad = "", ""
        try: got = self._ask(text, pictures); return got
        except BaseException as e: bad = repr(e)[:300]; raise
        finally: record.call(self, text, pictures, got, bad, t0, before)
    def _ask(self, text, pictures):
        self.turn += 1; n, names = self.turn, []
        for k, b in enumerate(pictures, 1):
            f = f"order {n} picture {k}.jpg"; names.append(f)
            with open(os.path.join(self.dir, f), "wb") as h: h.write(b)
        put(os.path.join(self.dir, f"order {n}.md"), text + ("\n\nPICTURES THAT BELONG TO THIS ORDER, in this order (files beside it):\n" + "\n".join(names) if names else ""))
        put(os.path.join(self.dir, "order.json"), json.dumps({"who": self.told_who, "model": self.a["model"], "effort": self.a["effort"], "tools": self.a["tools"], "turn": n, "pictures": len(pictures), "t": time.time()}, ensure_ascii=False)); answer = os.path.join(self.dir, f"answer {n}.txt"); t0 = self.asked = time.time()
        while not os.path.isfile(answer):
            if self.over: raise RuntimeError("it stopped")
            if time.time() - t0 > LONGEST: raise RuntimeError("nobody answered this order for two hours")
            time.sleep(.5)
        time.sleep(1.5); said = text_of(answer); self.asked = 0; self.count(text, pictures, said); return said
    def count(self, text, pictures, said):
        import diary
        P = next((p for k, p in diary.PRICE.items() if k in self.a["model"]), (0, 0, 0, 0)); R = requests(self.dir); price = lambda u: (P[0] * (u.get("input_tokens") or 0) + P[1] * (u.get("cache_creation_input_tokens") or 0) + P[2] * (u.get("cache_read_input_tokens") or 0) + P[3] * (u.get("output_tokens") or 0)) / 1e6
        total = lambda u: (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0); real = sum(price(u) for _, u in R); out = sum(u.get("output_tokens") or 0 for _, u in R)
        if self.a["tools"] and R:                                              # an agent with a bench: its own requests, less the baggage that came along in each of them
            bag = total(R[0][1]); worth = real - (P[1] * bag + P[2] * bag * (len(R) - 1)) / 1e6 + P[1] * tokens(self.told_system) / 1e6 + P[2] * tokens(self.told_system) * (len(R) - 1) / 1e6; use = {"new": sum((u.get("cache_creation_input_tokens") or 0) + (u.get("input_tokens") or 0) for _, u in R) - bag, "read": sum(u.get("cache_read_input_tokens") or 0 for _, u in R) - bag * (len(R) - 1), "out": out}
        else:                                                                  # one question, one answer: what the app sends (nothing kept) and what was answered, thinking left out because the helper's cannot be told apart from its handling of files
            new = tokens(text) + 1200 * len(pictures); i = tokens(self.told_system) + self.past + new; o = tokens(said); self.past += new + o;      # a second question of the same talk reads the first again
            worth = self.worth + (P[0] * i + P[3] * o) / 1e6; use = {"new": self.use["new"] + i, "read": self.use["read"], "out": self.use["out"] + o}
        self.worth, self.use = max(worth, self.worth), {k: max(0, v) for k, v in use.items()}
        put(os.path.join(self.dir, "helper.json"), json.dumps({"who": self.told_who, "model": sorted({m for m, _ in R}), "requests": len(R), "real_credits": round(real * 1000, 1), "app_credits": round(self.worth * 1000, 2), "out_tokens_real": out, "in_real": sum(total(u) for _, u in R)}))
    def close(self): self.over = True; put(os.path.join(self.dir, "closed"), "") if os.path.isdir(self.dir) else None
def tool(folder, name, args):
    """one tool of the bench, as engine/tools.py would do it -> its words, and its pictures as files"""
    import bench_piece, record
    o = json.loads(text_of(os.path.join(folder, "order.json")))
    if name not in o["tools"] or name not in bench_piece.NAMES: print(f"there is no such tool; there are: {', '.join(o['tools'])}"); return
    v, agent, worker, _ = record.of(o["who"]); record.line(v, {"what": "tool", "agent": agent, "worker": worker, "tool": name, "asked": args}); r = bench_piece.do(name, args, o["who"]); seen = os.path.join(folder, "seen"); os.makedirs(seen, exist_ok=True); words = []
    for c in r["content"]:
        if c["type"] == "text": print(c["text"]); words.append(c["text"])
        else:
            f = os.path.join(seen, f"{len(os.listdir(seen)) + 1:03d} {name}.jpg")
            with open(f, "wb") as h: h.write(base64.b64decode(c["data"]))
            print("PICTURE (open it with Read):", f.replace("\\", "/"))
    record.line(v, {"what": "told", "agent": agent, "worker": worker, "tool": name, "text": "\n".join(words), "pictures": sum(c["type"] != "text" for c in r["content"]), "refused": bool(r.get("isError"))})
def waiting():
    out = []
    for d in sorted(glob.glob(os.path.join(glob.escape(ROOT), "[0-9]*"))):
        try: o = json.loads(text_of(os.path.join(d, "order.json")))
        except (OSError, ValueError): continue
        if not os.path.isfile(os.path.join(d, f"answer {o['turn']}.txt")) and not os.path.isfile(os.path.join(d, "closed")): out.append((d, o))
    return out
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); do, *a = sys.argv[1:]
    if do == "tool": tool(a[0], a[1], json.loads(a[2]) if len(a) > 2 else {})
    elif do == "wait":                                                          # ends when orders lie there that were not told before
        told_f = os.path.join(ROOT, "told.json"); t0 = time.time(); told = set(json.loads(text_of(told_f))) if os.path.isfile(told_f) else set()
        while time.time() - t0 < float(a[0] if a else 3000):
            N = [(d, o) for d, o in waiting() if f"{os.path.basename(d)}/{o['turn']}" not in told]
            if N:
                time.sleep(2); N = [(d, o) for d, o in waiting() if f"{os.path.basename(d)}/{o['turn']}" not in told]
                for d, o in N: print(os.path.basename(d), "turn", o["turn"], o["model"], o["who"], "tools" if o["tools"] else "", o["pictures"], "pictures")
                put(told_f, json.dumps(sorted(told | {f"{os.path.basename(d)}/{o['turn']}" for d, o in N}))); break
            time.sleep(1)
