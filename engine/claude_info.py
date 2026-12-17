# What Claude Code says about itself: the models it offers, the usual one, and how much of the plan is used.
# Asked from Claude Code, never written down here, so a new model is in the menu by itself. No message goes to a model for it.
import os, json, time, datetime, threading, subprocess, uuid
LEVELS = ("low", "medium", "high", "xhigh", "max")
START = [{"value": v, "id": v, "name": v.capitalize(), "about": "", "more": False, "levels": list(LEVELS)} for v in ("opus", "fable", "sonnet", "haiku")]      # only until Claude Code answered for the first time

def environment():
    """the owner's own Claude Code, untouched by the one that may have started this app"""
    return {k: v for k, v in os.environ.items() if not k.upper().startswith("CLAUDE") or k.upper() in ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_GIT_BASH_PATH")}

class Info:
    def __init__(self, file, program, work, tell):
        """work(): the folder to ask in"""
        self.file, self.program, self.work, self.tell = file, program, work, tell; self.guard = threading.Lock(); self.asking = False; self.tried = 0
        try: self.d = json.load(open(file, encoding="utf-8"))
        except (OSError, ValueError): self.d = {}
        self.d = {"models": START, "usual": {"model": "", "effort": ""}, "limits": [], "at": 0, **self.d}
    def state(self): return {"type": "claude", **self.d}
    def keep(self):
        with self.guard:
            os.makedirs(os.path.dirname(self.file), exist_ok=True)
            with open(self.file + ".new", "w", encoding="utf-8") as f: json.dump(self.d, f, ensure_ascii=False)
            os.replace(self.file + ".new", self.file)
        self.tell(self.state())
    def model(self, value):
        """by its value; Claude Code calls one model now by its short name (fable), now by its long one (claude-fable-5-2)"""
        L = self.d["models"]; return None if not value else next((m for m in L if m["value"] == value), None) or next((m for m in L if m["id"] == value), None) or next((m for m in L if m["id"].startswith(f"claude-{value}-") and not m["more"]), None)
    def level(self, value, wanted):
        """the wanted effort, or the next lower one this model knows; nothing if it has none"""
        m = self.model(value or self.d["usual"]["model"]); can = m["levels"] if m else list(LEVELS)
        return next((x for x in reversed(LEVELS[:LEVELS.index(wanted) + 1]) if x in can), "") if wanted in LEVELS else ""
    # ---------- what comes back ----------
    def models(self, L):
        new = [{"value": m["value"], "id": m.get("resolvedModel", m["value"]), "name": m["displayName"], "about": m.get("description", ""), "more": bool(m.get("overflow")), "levels": m.get("supportedEffortLevels") or []} for m in L if m.get("value") and m["value"] != "default"]
        if new: self.d["models"] = new
    def usual(self, s):
        a = s.get("applied") or {}; self.d["usual"] = {"model": next((m["value"] for m in self.d["models"] if m["id"] == a.get("model")), a.get("model") or ""), "effort": a.get("effort") or ""}
    def usage(self, u):
        r = u.get("rate_limits") or {}; out = []
        for x in r.get("limits") or []:
            who = ((x.get("scope") or {}).get("model") or {}).get("display_name"); out.append({"kind": x.get("kind"), "name": "5-hour limit" if x.get("kind") == "session" else f"Week, only {who}" if who else "Week, all models" if x.get("kind") == "weekly_all" else str(x.get("kind")).replace("_", " "), "percent": x.get("percent") or 0, "until": x.get("resets_at"), "level": x.get("severity", "normal")})
        if out: self.d["limits"], self.d["at"], self.d["plan"] = out, time.time(), str(u.get("subscription_type") or "")
    def past(self):
        """a limit whose reset time has come starts again at 0; True if there was one"""
        hit = False
        for x in self.d["limits"]:
            try: over = x.get("until") and datetime.datetime.fromisoformat(str(x["until"]).replace("Z", "+00:00")).timestamp() < time.time()
            except ValueError: over = False
            if over: x.update(percent=0, until=None, level="normal"); hit = True
        return hit
    def live(self, w):
        """Claude Code says with every answer how full the limits are: so the numbers move while it works"""
        for k, kind in (("five_hour", "session"), ("seven_day", "weekly_all")):
            x, y = (w or {}).get(k) or {}, next((l for l in self.d["limits"] if l["kind"] == kind), None)
            if not y or not isinstance(x.get("utilization"), (int, float)): continue
            new, end = round(x["utilization"] * 100), x.get("resetsAt"); was = datetime.datetime.fromisoformat(str(y["until"]).replace("Z", "+00:00")).timestamp() if y.get("until") else 0
            if end and abs(was - end) < 600: new = max(new, y["percent"])    # the two ways of asking round differently: within one limit it only goes up
            y.update(percent=new, until=datetime.datetime.fromtimestamp(end, datetime.timezone.utc).isoformat() if end else y["until"])
        self.tell(self.state())
    def now(self):
        """how much of the 5-hour limit is used, in percent"""
        self.past(); return next((x["percent"] for x in self.d["limits"] if x["kind"] == "session"), None)
    def tick(self, watched):
        """called every few seconds: after a reset, and every ten minutes while somebody looks, the numbers are asked again"""
        if self.past(): self.keep(); self.ask()
        elif watched and time.time() - max(self.d["at"], self.tried) > 600: self.ask()
    # ---------- asking without a conversation ----------
    def ask(self):
        """starts Claude Code for a few seconds, only to ask"""
        with self.guard:
            if self.asking: return
            self.asking = True; self.tried = time.time()
        threading.Thread(target=self._ask, daemon=True).start()
    def _ask(self):
        p = None
        try:
            cmd = [self.program(), "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--permission-prompt-tool", "stdio", "--strict-mcp-config", "--no-session-persistence"]
            p = subprocess.Popen(cmd, cwd=self.work(), env=environment(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); end = threading.Timer(60, p.kill); end.daemon = True; end.start()
            for what, take in (("initialize", lambda r: self.models(r.get("models") or [])), ("get_settings", self.usual), ("get_usage", self.usage)):
                i = uuid.uuid4().hex; p.stdin.write(json.dumps({"type": "control_request", "request_id": i, "request": {"subtype": what}}) + "\n"); p.stdin.flush()
                for l in p.stdout:
                    try: o = json.loads(l).get("response") or {}
                    except (ValueError, AttributeError): continue
                    if isinstance(o, dict) and o.get("request_id") == i:
                        if o.get("subtype") == "success": take(o.get("response") or {})
                        break
            end.cancel(); self.keep()
        except Exception as e: print("claude info:", e.__class__.__name__, e, flush=True)
        finally:
            if p and p.poll() is None: p.kill()
            self.asking = False
