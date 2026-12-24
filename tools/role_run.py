#!/usr/bin/env python3
"""One worker = one text in, one text out, through the `claude` program, with every try written to <run>/ledger.jsonl.
  python tools/role_run.py --run R --role NAME --model haiku|sonnet --prompt-file P --out F [--system-file S] [--think] [--effort low] [--timeout 600] [--cache] [--plain]
  python tools/role_run.py --sum R [--video-seconds N]
  from role_run import call, call_many      (call_many([{role, model, prompt, out}, ...], run=R, at_once=6))
The worker has no tools, no MCP, no CLAUDE.md, an empty folder to stand in. See research/workers by role/THE TOOL.md"""
import os, sys, json, time, shutil, argparse, threading, subprocess
from concurrent.futures import ThreadPoolExecutor

SYSTEM = "You are one worker in a team. You have no tools. Do exactly what the message asks and answer with only what it asks for, no preamble and no closing remarks."
_guard = threading.Lock()

def program():
    """the real program, not the small starter file around it (that one spoils quotes on Windows)"""
    found = shutil.which("claude") or ""; exe = os.path.join(os.path.dirname(found), "node_modules", "@anthropic-ai", "claude-code", "bin", "claude.exe")
    return exe if os.path.exists(exe) else found

def _environment(think, cache):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("CLAUDE") or k.upper() in ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_GIT_BASH_PATH")}
    env.update(CLAUDE_CODE_DISABLE_AUTO_MEMORY="1", CLAUDE_CODE_DISABLE_CLAUDE_MDS="1", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1")
    if not think: env["MAX_THINKING_TOKENS"] = "0"
    if not cache: env["DISABLE_PROMPT_CACHING"] = "1"
    return env

def _write(run, line):
    """one line, also when several processes write at once"""
    lock = os.path.join(run, "ledger.lock"); till = time.time() + 30
    with _guard:
        while True:
            try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL)); break
            except OSError:
                if time.time() > till: break
                time.sleep(0.05)
        try:
            with open(os.path.join(run, "ledger.jsonl"), "a", encoding="utf-8", newline="\n") as h: h.write(json.dumps(line, ensure_ascii=False) + "\n")
        finally:
            try: os.remove(lock)
            except OSError: pass

def _once(cmd, text, folder, env, timeout):
    """-> (the program's JSON or None, error or '')"""
    p = subprocess.Popen(cmd, cwd=folder, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    try: out, err = p.communicate(text, timeout=timeout)
    except subprocess.TimeoutExpired:
        if os.name == "nt": subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        else: p.kill()
        p.communicate(); return None, f"timeout after {timeout} s"
    try: d = json.loads(out)
    except ValueError: return None, f"exit {p.returncode}: {(err or out).strip()[:300] or 'no output'}"
    if isinstance(d, list): d = next((x for x in reversed(d) if x.get("type") == "result"), {})
    if d.get("is_error") or p.returncode: return d, f"{d.get('subtype', '')} {str(d.get('result') or d.get('errors') or err).strip()[:300]}".strip() or f"exit {p.returncode}"
    if not str(d.get("result") or "").strip(): return d, "empty answer"
    if d.get("stop_reason") == "max_tokens": return d, "answer cut off (max tokens)"
    return d, ""

def call(run, role, model, prompt, out, system=None, think=False, effort=None, timeout=600, cache=False, plain=False, tries=2):
    """-> {ok, text, out, error, dollars, seconds, try}. `prompt` is the TEXT sent (not a file name). A failed call is tried once more."""
    folder = os.path.join(run, "scratch"); os.makedirs(folder, exist_ok=True)
    cmd = [program(), "-p", "--output-format", "json", "--model", model, "--no-session-persistence"]
    if not plain: cmd += ["--system-prompt", system or SYSTEM, "--tools", "", "--mcp-config", '{"mcpServers":{}}', "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands"]
    if effort: cmd += ["--effort", effort]
    env = _environment(think, cache)
    if plain:                                                                  # the program as it comes, only to measure what the flags save
        for k in ("CLAUDE_CODE_DISABLE_AUTO_MEMORY", "CLAUDE_CODE_DISABLE_CLAUDE_MDS", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "MAX_THINKING_TOKENS"): env.pop(k, None)
    for n in range(1, tries + 1):
        start = time.time()
        try: d, error = _once(cmd, prompt, folder, env, timeout)
        except OSError as e: d, error = None, f"could not start: {e}"
        seconds = round(time.time() - start, 2); d = d or {}; used = d.get("modelUsage") or {}
        total = lambda k: sum(u.get(k, 0) for u in used.values())
        dollars = d.get("total_cost_usd", 0) or 0
        _write(run, {"role": role, "model": model, "model_ids": sorted(used), "in": total("inputTokens"), "out": total("outputTokens"),
                     "cache_written": total("cacheCreationInputTokens"), "cache_read": total("cacheReadInputTokens"), "dollars": dollars,
                     "seconds": seconds, "start": round(start, 2), "try": n, "ok": not error, "error": error, "think": think, "effort": effort, "plain": plain})
        if not error: break
    text = "" if error else d["result"]
    if not error and out:
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as h: h.write(text)
    return {"role": role, "ok": not error, "text": text, "out": out, "error": error, "dollars": dollars, "seconds": seconds, "try": n}

def call_many(jobs, run, at_once=6):
    """jobs: dicts with role, model, prompt, out (and any other argument of call). -> results in the same order; a job that fails does not stop the rest"""
    def one(j):
        try: return call(run, **j)
        except Exception as e: return {"role": j.get("role"), "ok": False, "text": "", "out": j.get("out"), "error": repr(e), "dollars": 0, "seconds": 0, "try": 0}
    with ThreadPoolExecutor(max_workers=at_once) as pool: return list(pool.map(one, jobs))

def summary(run, video_seconds=None):
    with open(os.path.join(run, "ledger.jsonl"), encoding="utf-8") as h: rows = [json.loads(l) for l in h if l.strip()]
    if not rows: return "no calls"
    def line(name, r):
        return (f"  {name:<24} {len(r):>3} calls  ${sum(x['dollars'] for x in r):.4f}  {sum(x['seconds'] for x in r):7.1f} s  in {sum(x['in'] for x in r)}  out {sum(x['out'] for x in r)}"
                f"  cache w {sum(x['cache_written'] for x in r)} r {sum(x['cache_read'] for x in r)}  failed {sum(not x['ok'] for x in r)}")
    dollars = sum(x["dollars"] for x in rows); clock = max(x["start"] + x["seconds"] for x in rows) - min(x["start"] for x in rows)
    say = [f"calls {len(rows)} (failed tries {sum(not x['ok'] for x in rows)})", f"dollars ${dollars:.4f}", f"model work {sum(x['seconds'] for x in rows):.1f} s", f"clock, first to last {clock:.1f} s"]
    if video_seconds: say.append(f"per minute of video ${dollars / video_seconds * 60:.4f} ({video_seconds:g} s of video)")
    for key, title in (("role", "per role"), ("model", "per model")):
        say.append(title)
        for name in dict.fromkeys(x[key] for x in rows): say.append(line(name, [x for x in rows if x[key] == name]))
    return "\n".join(say)

def main():
    a = argparse.ArgumentParser()
    for name in ("run", "role", "model", "prompt-file", "out", "system-file", "sum", "effort"): a.add_argument("--" + name)
    a.add_argument("--video-seconds", type=float); a.add_argument("--timeout", type=int, default=600)
    for name in ("think", "cache", "plain"): a.add_argument("--" + name, action="store_true")
    a = a.parse_args(); sys.stdout.reconfigure(encoding="utf-8")
    if a.sum: print(summary(a.sum, a.video_seconds)); return 0
    if not all((a.run, a.role, a.model, a.prompt_file, a.out)): print("needs --run --role --model --prompt-file --out (or --sum)"); return 2
    read = lambda f: open(f, encoding="utf-8-sig").read()
    r = call(a.run, a.role, a.model, read(a.prompt_file), a.out, system=read(a.system_file) if a.system_file else None,
             think=a.think, effort=a.effort, timeout=a.timeout, cache=a.cache, plain=a.plain)
    print(f"{'ok' if r['ok'] else 'FAILED ' + r['error']}  {r['role']}  ${r['dollars']:.4f}  {r['seconds']} s  try {r['try']}" + (f"  -> {r['out']}" if r["ok"] else ""))
    return 0 if r["ok"] else 1

if __name__ == "__main__": sys.exit(main())
