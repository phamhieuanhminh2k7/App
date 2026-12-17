# What Claude Code says about itself: the models it offers, the usual one, and how much of the plan is used.
# Asked from Claude Code, never written down here, so a new model is in the menu by itself. No message goes to a model for it.
import os, json, time, threading, subprocess, uuid
LEVELS = ("low", "medium", "high", "xhigh", "max")
START = [{"value": v, "id": v, "name": v.capitalize(), "about": "", "more": False, "levels": list(LEVELS)} for v in ("opus", "fable", "sonnet", "haiku")]      # only until Claude Code answered for the first time

def environment():
    """the owner's own Claude Code, untouched by the one that may have started this app"""
    return {k: v for k, v in os.environ.items() if not k.upper().startswith("CLAUDE") or k.upper() in ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_GIT_BASH_PATH")}

class Info:
    def __init__(self, file, program, work, tell):
        """work(): the folder to ask in"""
        self.file, self.program, self.work, self.tell = file, program, work, tell; self.guard = threading.Lock(); self.asking = False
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
    def model(self, value): return next((m for m in self.d["models"] if m["value"] == value), None)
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
    # ---------- asking without a conversation ----------
    def ask(self):
        """starts Claude Code for a few seconds, only to ask"""
        with self.guard:
            if self.asking: return
            self.asking = True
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
